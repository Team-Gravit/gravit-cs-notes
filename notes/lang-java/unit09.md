## 고수준 동시성 API

`synchronized`·`volatile`(unit08)만으로 실무 동시성 코드를 작성하면 스레드 생성 비용, 락 경합, 복잡한 대기 로직을 모두 직접 감당해야 한다. `java.util.concurrent` 패키지는 **Executor 프레임워크(스레드 풀)**, **원자 클래스(CAS 기반 무락 연산)**, **동시성 컬렉션**, **동기화 도구**를 제공해 이런 문제를 검증된 방식으로 해결하며, 백엔드 서비스의 스레드 풀 설정은 곧 장애 대응 능력과 직결된다.

<br>

### 1. Executor 프레임워크

### 1-1. 왜 스레드를 직접 만들지 않는가

플랫폼 스레드는 생성마다 OS 스레드와 스택 메모리(Linux x64 기본 1MB, unit01)를 할당하므로 요청마다 `new Thread()`를 하면 **생성 비용과 무제한 스레드 수**가 문제가 된다. **Executor**는 작업 제출과 실행을 분리하고, 크기를 정한 스레드 풀을 쓰면 스레드를 **재사용**하면서 **개수를 제한**한다.

```java
// 안티패턴: 요청마다 스레드 생성 — 부하가 몰리면 스레드 수천 개 → OOM(unable to create native thread)
new Thread(() -> handle(request)).start();

// 개선: 크기가 제한된 풀에 작업 제출
ExecutorService pool = Executors.newFixedThreadPool(16);
Future<Result> future = pool.submit(() -> handle(request));   // Callable → Future
```

| **인터페이스·클래스**          | **역할**                                                              |
| ------------------------------ | --------------------------------------------------------------------- |
| **`Executor`**                  | `execute(Runnable)` 하나. "실행 방식"의 추상화                           |
| **`ExecutorService`**           | `submit`·`invokeAll`·`shutdown` 등 생명주기와 결과(`Future`) 관리          |
| **`ThreadPoolExecutor`**        | 실제 스레드 풀 구현. 코어·최대 크기, 큐, 거부 정책을 직접 설정              |
| **`ScheduledExecutorService`**  | 지연·주기 실행 (`Timer`의 대체)                                          |
| **`ForkJoinPool`**              | 작업 훔치기(work-stealing) 기반. 병렬 스트림·`CompletableFuture` 기본 풀      |

<br>

### 1-2. ThreadPoolExecutor의 동작 순서

```java
ExecutorService pool = new ThreadPoolExecutor(
        8,                                       // corePoolSize
        32,                                      // maximumPoolSize
        60, TimeUnit.SECONDS,                    // 코어 초과 스레드의 유휴 유지 시간
        new ArrayBlockingQueue<>(200),           // 작업 큐 (유한)
        new ThreadPoolExecutor.CallerRunsPolicy() // 거부 정책
);
```

판단 규칙은 세 줄이다. 코어 수 미만이면 스레드를 새로 만들고, 코어 수 이상이면 큐에 넣고, 큐에 못 넣을 때만 max까지 스레드를 만든다. 그것도 안 되면 거부한다. 위 설정에 작업이 계속 들어오고 하나도 끝나지 않는다고 가정하면 아래와 같다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-java/unit09/pool-flow.png" width="100%">

- 그림에서 볼 곳: **③은 큐가 가득 찬 뒤에야** 일어난다. 9번째 작업은 스레드를 만들지 않고 큐로 간다. 232개를 받아 둘 수 있고 233번째부터 거부된다
- 큐가 무한이면 ③은 **영원히 일어나지 않아** `maximumPoolSize`가 무의미하다. 스레드는 코어 수를 넘지 않는다

| **거부 정책**              | **동작**                                                          |
| -------------------------- | ----------------------------------------------------------------- |
| **`AbortPolicy`** (기본)     | `RejectedExecutionException` 던짐                                  |
| **`CallerRunsPolicy`**       | 제출한 스레드가 직접 실행 → 제출 속도가 느려지는 자연스러운 배압        |
| **`DiscardPolicy`**          | 조용히 버림                                                        |
| **`DiscardOldestPolicy`**    | 큐에서 가장 오래된 작업을 버리고 재시도 (문서도 "거의 허용되지 않는다"고 경고) |

> ⚠️ `Executors` 팩토리 메서드는 편하지만 운영 환경에서는 위험하다. `newFixedThreadPool`은 **무한 큐**라 작업이 쌓이면 메모리가 고갈되고, `newCachedThreadPool`은 직접 핸드오프 큐에 **스레드 상한이 없어** 부하 시 스레드가 폭증한다. 운영 코드에서는 `ThreadPoolExecutor`를 직접 생성해 유한 큐와 거부 정책을 명시한다.

**풀 크기 가이드** — CPU 바운드 작업은 코어 수 ± 1, I/O 바운드 작업은 `코어 수 × (1 + 대기 시간 / 계산 시간)`에서 출발해 측정으로 조정한다. 풀은 반드시 `shutdown()`으로 종료하고 `awaitTermination()`으로 완료를 기다린다(§1-4).

<br>

### 1-3. Future — 결과, 예외, 취소

`submit`은 작업을 `Future`로 감싸 돌려주고, 호출 스레드는 `get()`으로 결과를 받는다. 작업은 **다른 스레드**에서 돌기 때문에 `get()`에서 일어날 수 있는 일을 구분해야 한다.

| **`get()`이 던지는 예외**     | **의미**                                              |
| ----------------------------- | ----------------------------------------------------- |
| **`ExecutionException`**       | 작업이 예외를 던졌다. 원래 예외는 `getCause()`            |
| **`TimeoutException`**         | `get(timeout)`의 대기 시간이 지났다 (작업과는 무관)        |
| **`CancellationException`**    | 작업이 취소됐다                                         |
| **`InterruptedException`**     | 기다리던 **호출 스레드**가 인터럽트됐다                    |

작업 안의 예외는 풀 스레드에서 발생해 호출 스레드의 스택으로 던질 수 없다. 그래서 `Future`가 보관했다가 `get()`에서 `ExecutionException`으로 감싸 전달한다. `get()` 자체가 실패한 경우(타임아웃·인터럽트)와 작업이 실패한 경우를 구분하려는 목적도 있다.

```java
Future<Result> f = pool.submit(() -> handle(request));
try {
    Result r = f.get(3, TimeUnit.SECONDS);
} catch (TimeoutException e) {
    f.cancel(true);                       // 타임아웃만으로는 작업이 멈추지 않는다
} catch (ExecutionException e) {
    throw new IllegalStateException(e.getCause());   // 작업 안에서 난 진짜 원인
}
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-java/unit09/future-timeout.png" width="100%">

- 그림에서 볼 곳: ④와 ⑤. `TimeoutException`은 **기다림만 끝낼 뿐** 작업을 취소하지 않는다. 취소는 `cancel`을 호출해야 한다
- `cancel(false)`는 아직 시작 안 한 작업만 막고, 실행 중인 작업은 끝까지 두며, `cancel(true)`는 실행 중인 스레드에 인터럽트를 보낸다. 인터럽트는 요청이라 **작업 코드가 확인해야** 멈춘다(§5)

| **호출**                  | **예외가 났을 때**                                              |
| ------------------------- | --------------------------------------------------------------- |
| **`submit`**                | `Future`에 저장된다. **`get()`을 부르지 않으면 예외가 조용히 사라진다**  |
| **`execute`**               | `run()` 밖으로 전파돼 스레드의 미처리 예외 핸들러가 처리하고, 그 스레드는 종료된다. 풀은 새 스레드로 대체한다 |

여러 작업을 한꺼번에 낼 때는 `invokeAll`과 `invokeAny`를 쓴다.

| **메서드**            | **반환**                                                              |
| --------------------- | --------------------------------------------------------------------- |
| **`invokeAll`**        | **모두 끝나면** `Future` 리스트 반환. 개별 `Future`는 정상·예외 종료 둘 다 가능 |
| **`invokeAny`**        | **예외 없이 끝난 하나**의 결과만 반환하고 나머지는 취소                    |

<br>

### 1-4. 풀 종료

풀의 코어 스레드는 `shutdown` 전까지 살아 있고(`newFixedThreadPool`은 명시적 `shutdown` 전까지 존재), 기본 스레드 팩토리는 **비데몬** 스레드를 만든다. 종료하지 않으면 `main`이 끝나도 JVM이 내려가지 않는다. 서버에서는 배포 때 프로세스가 안 죽어 강제 종료당하는 문제로 나타난다.

둘 다 새 작업은 거부하고, 종료를 기다리지 않고 바로 반환한다. 차이는 이미 들어온 작업의 운명이다.

| **메서드**            | **대기 중 작업**                | **실행 중 작업**              |
| --------------------- | ------------------------------- | ----------------------------- |
| **`shutdown()`**        | **끝까지 실행**                  | 끝까지 실행                    |
| **`shutdownNow()`**     | 실행 안 하고 **리스트로 반환**    | **인터럽트 시도**(best-effort) |

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-java/unit09/shutdown-steps.png" width="100%">

```java
pool.shutdown();                                         // ① 새 작업 차단
try {
    if (!pool.awaitTermination(60, TimeUnit.SECONDS)) {   // ② false면 시간 초과
        pool.shutdownNow();                              // ③ 인터럽트 전송
        if (!pool.awaitTermination(60, TimeUnit.SECONDS)) log.warn("pool did not terminate");
    }
} catch (InterruptedException e) {
    pool.shutdownNow();
    Thread.currentThread().interrupt();
}
```

- `shutdownNow`도 **보장이 없다.** 문서는 인터럽트에 반응하지 않는 작업은 영원히 끝나지 않을 수 있다고 명시한다. 마지막 `awaitTermination`이 `false`면 더 할 수 있는 것이 없으니 로그로 남긴다
- Java 19+의 `ExecutorService.close()`는 `shutdown` 후 종료까지 대기하는 같은 절차다. 대기 중 인터럽트되면 `shutdownNow`처럼 동작한다

<br>

### 1-5. CompletableFuture와 가상 스레드

`Future.get()`은 블로킹만 가능하지만 **`CompletableFuture`(Java 8)**는 완료 시 실행할 후속 작업을 체이닝하고 여러 비동기 결과를 조합할 수 있다.

```java
ExecutorService io = Executors.newFixedThreadPool(32);

CompletableFuture<Order> order = CompletableFuture.supplyAsync(() -> orderApi.get(id), io);
CompletableFuture<User> user   = CompletableFuture.supplyAsync(() -> userApi.get(id), io);

OrderView view = order.thenCombine(user, OrderView::of)     // 두 결과 조합
        .orTimeout(2, TimeUnit.SECONDS)                     // Java 9+: 시간 초과도 예외로 완료
        .exceptionally(ex -> OrderView.fallback())          // 타임아웃까지 포함해 처리
        .join();
```

- `exceptionally`가 `orTimeout`보다 **앞에 있으면** 타임아웃 예외를 잡지 못한다. 시간 제한을 먼저 걸고 예외 처리를 뒤에 둔다
- 실행기를 넘기지 않으면 **`ForkJoinPool.commonPool()`**에서 실행되므로, 블로킹 I/O 작업은 **전용 풀**을 지정한다 (unit07의 병렬 스트림과 같은 이유)

**가상 스레드(Java 21 정식)**는 JVM이 관리하는 경량 스레드다. 블로킹 시 캐리어 스레드를 놓아 주므로 수십만 개를 동시에 만들 수 있다. I/O 대기가 많은 작업은 풀링하지 않고 `Executors.newVirtualThreadPerTaskExecutor()`로 **작업당 스레드 하나**를 쓴다. 이 실행기는 스레드 수가 무제한이므로 동시 호출 수 제한은 `Semaphore`(§4)로 건다.

```java
// Java 21: 요청마다 가상 스레드 — 풀 크기 고민이 사라짐 (CPU 바운드에는 이점 없음)
try (ExecutorService vt = Executors.newVirtualThreadPerTaskExecutor()) {
    List<Future<String>> results = ids.stream()
            .map(id -> vt.submit(() -> httpClient.fetch(id)))
            .toList();
}   // Java 19+ ExecutorService는 AutoCloseable: close()가 shutdown + 대기
```

> ⚠️ Java 21~23에서는 `synchronized` 블록 안에서 블로킹하면 가상 스레드가 캐리어를 붙잡는 **피닝**이 일어난다. **JDK 24(JEP 491)**에서 해결되어 `synchronized` 안 블로킹과 `Object.wait()`는 더는 캐리어를 붙잡지 않는다. 네이티브 프레임(JNI·FFM)은 여전히 붙잡는다.

<br>

### 2. 원자 클래스와 CAS(Compare-And-Swap)

`AtomicInteger`·`AtomicLong`·`AtomicReference` 등은 락 대신 CPU의 **CAS 명령**으로 원자성을 보장한다. CAS는 "메모리 값이 내가 기대한 값이면 새 값으로 바꿔라"를 하드웨어 수준에서 원자적으로 수행한다. `incrementAndGet()`은 이 CAS를 성공할 때까지 반복하는 루프다.

```java
do {
    expected = value;                         // 현재 값 읽기
    next = expected + 1;
} while (!compareAndSet(expected, next));      // 그 사이 값이 바뀌었으면 실패 → 재시도
```

두 스레드가 `value = 5`에서 동시에 증가시키면 아래처럼 진행된다. 증가가 유실되지 않는다.

```
A: expected=5 읽음      B: expected=5 읽음
B: CAS(5→6) 성공  → value=6
A: CAS(5→6) 실패 (현재 6)  → 재시도: expected=6 읽음 → CAS(6→7) 성공 → value=7
```

```java
private final AtomicReference<Config> config = new AtomicReference<>(initial);
public void reload(Config fresh) { config.set(fresh); }                    // 참조 교체 자체는 원자적
public void update(UnaryOperator<Config> fn) { config.updateAndGet(fn); }  // CAS 루프로 안전한 갱신
```

| **항목**            | **락(synchronized·Lock)**                    | **CAS(Atomic*)**                                  |
| ------------------- | -------------------------------------------- | ------------------------------------------------- |
| **방식**            | 비관적: 먼저 잠그고 실행                       | 낙관적: 일단 시도하고 충돌 시 재시도                  |
| **블로킹**          | 대기 스레드는 블로킹(컨텍스트 스위칭)            | **없음** (스핀 재시도)                              |
| **경쟁이 낮을 때**   | 락 획득·해제 오버헤드가 상대적으로 큼              | 재시도가 거의 없어 매우 빠름                         |
| **경쟁이 높을 때**   | 안정적 (대기 후 순차 처리)                      | 재시도 폭증으로 CPU 낭비 → `LongAdder` 고려          |
| **적용 범위**        | 여러 변수·복합 로직                            | **단일 변수**의 갱신                                 |

- **ABA 문제**: 값이 A → B → A로 바뀌면 CAS는 변화를 감지하지 못한다. 참조 타입에서 문제가 되면 `AtomicStampedReference`로 버전을 함께 비교한다
- **`LongAdder`**(Java 8): 여러 셀에 갱신을 분산한다. 문서에 따르면 낮은 경쟁에서는 `AtomicLong`과 비슷하고 **높은 경쟁에서는 처리량이 크게 높지만** 공간을 더 쓴다. `sum()`은 원자적 스냅샷이 아니라서 동시 갱신 중에는 일부가 빠질 수 있다

<br>

### 2-1. 명시적 락 — ReentrantLock

`synchronized`로 부족할 때(타임아웃, 인터럽트 가능 대기, 공정성, 조건 변수 여러 개) `Lock` 인터페이스를 쓴다.

```java
private final ReentrantLock lock = new ReentrantLock();

public boolean transfer(Account to, long amount) throws InterruptedException {
    if (!lock.tryLock(500, TimeUnit.MILLISECONDS)) return false;   // 데드락 대신 포기
    try {
        ...
        return true;
    } finally {
        lock.unlock();                                              // 반드시 finally에서 해제
    }
}
```

- `ReadWriteLock`은 읽기끼리는 동시 허용, 쓰기는 배타 — 읽기가 압도적으로 많을 때 유리
- `synchronized`는 블록을 벗어나면 자동 해제되지만 `Lock`은 **`unlock()`을 빠뜨리면 영원히 잠긴다**. 단순한 상호 배제라면 `synchronized`가 더 안전하다

> ⚠️ 데드락은 두 스레드가 서로 다른 순서로 락 두 개를 잡을 때 생긴다(operating-system unit09 참고). 예방책은 **모든 코드가 같은 순서로 락을 획득**하는 것이고, 어려우면 `tryLock(timeout)`으로 대기에 상한을 둔다. `jstack` 스레드 덤프에는 JVM이 감지한 데드락과 각 스레드가 기다리는 락이 표시된다.

<br>

### 3. 동시성 컬렉션

| **컬렉션**                       | **내부 방식**                                                | **쓸 때**                                              |
| -------------------------------- | ------------------------------------------------------------ | ------------------------------------------------------ |
| **`ConcurrentHashMap`**          | 빈 버킷은 CAS, 비어 있지 않으면 버킷 첫 노드에 `synchronized` (Java 8+) | `HashMap` 대체. 읽기는 락 없음, `null` 키·값 불가         |
| **`CopyOnWriteArrayList`**       | 쓰기마다 **배열 전체 복사**, 읽기는 스냅샷                      | 읽기 압도적·쓰기 드문 리스너 목록. 쓰기 많으면 최악        |
| **`ConcurrentLinkedQueue`**      | CAS 기반 무락 큐                                              | 비블로킹, 크기 제한 없음, `size()`는 O(n)                 |
| **`BlockingQueue`** 구현체        | `put`/`take`가 가득·비면 대기. `ArrayBlockingQueue`(유한), `LinkedBlockingQueue`(상한 선택), `PriorityBlockingQueue`(무한, 우선순위 순) | **생산자-소비자** 패턴의 표준. 스레드 풀의 작업 큐로도 쓴다 |
| **`ConcurrentSkipListMap`**      | 스킵 리스트                                                   | 정렬된 동시성 맵 (`TreeMap` 대체)                        |

```java
// 안티패턴: 검사 후 행동(check-then-act) — 두 연산 사이에 다른 스레드가 끼어듦
Map<String, Integer> counts = new ConcurrentHashMap<>();
if (!counts.containsKey(word)) counts.put(word, 1);
else counts.put(word, counts.get(word) + 1);           // 갱신 유실

// 개선: 원자적 복합 연산 사용
counts.merge(word, 1, Integer::sum);                   // 또는 compute / computeIfAbsent
```

- `Collections.synchronizedMap()`은 모든 메서드를 하나의 락으로 동기화하므로 읽기도 서로 기다리고, 순회할 때는 호출자가 직접 동기화해야 한다
- 동시성 컬렉션의 이터레이터는 **약한 일관성(weakly consistent)**이다. 순회 중 수정돼도 `ConcurrentModificationException`을 던지지 않고(fail-fast는 unit04), 생성 시점의 원소를 한 번씩 순회하되 이후 변경은 반영될 수도 있고 아닐 수도 있다
- `ConcurrentHashMap`의 `size()`·`isEmpty()`는 동시 갱신 중에는 모니터링용 추정값이며 프로그램 제어에 쓰면 안 된다. 컬렉션 내부 구조는 **unit04** 참고

> 💡 `ConcurrentHashMap`이 `null`을 허용하지 않는 이유는 `get(key)`가 `null`을 반환했을 때 "키가 없음"과 "값이 `null`"을 구분하려고 `containsKey`를 다시 부르면 그 사이 상태가 바뀔 수 있기 때문이다. 동시성 컬렉션에서는 이런 **두 연산의 조합이 원자적이지 않다**는 점을 항상 의식한다.

<br>

### 4. 동기화 도구(Synchronizer)

| **도구**                | **용도**                                                 | **재사용**                       |
| ----------------------- | -------------------------------------------------------- | -------------------------------- |
| **`CountDownLatch`**     | N개의 이벤트가 끝날 때까지 대기 (서비스 초기화 대기, 테스트에서 동시 출발) | 불가. 카운트를 되돌릴 수 없음       |
| **`CyclicBarrier`**      | N개 스레드가 모두 지점에 도달하면 함께 진행 (단계별 병렬 계산)    | 가능. 라운드마다 자동 리셋         |
| **`Semaphore`**          | 동시에 자원을 쓸 수 있는 스레드 수 제한 (DB 커넥션·외부 API)     | 해당 없음 (permit을 빌리고 반납)   |
| **`Phaser`**             | 단계가 동적으로 바뀌는 배리어 (참여 스레드 수가 변하는 작업)      | 가능                             |

**래치가 일회용인 이유**: `CountDownLatch`는 카운트가 **줄기만 하고** 0이 되면 대기 스레드를 모두 풀어 준다. 문서도 "one-shot, 카운트를 리셋할 수 없다"고 하고 리셋이 필요하면 `CyclicBarrier`를 쓰라고 한다. 래치에서 `countDown`하는 쪽과 `await`하는 쪽은 **서로 다른 주체**여도 된다(작업 스레드가 줄이고 메인이 기다림). 배리어는 도착한 **모든 스레드가 서로를 기다린다**.

| **상황**                                           | **선택**                                    |
| -------------------------------------------------- | ------------------------------------------- |
| 한 번만 일어나는 "모두 끝날 때까지"/"출발 신호"          | `CountDownLatch`                            |
| **같은 N개 스레드가 라운드를 반복**하며 매번 서로 기다림 | `CyclicBarrier` (반복 작업의 기본 선택)        |
| 반복하지만 호출자가 라운드마다 한 번만 기다리면 됨        | 라운드마다 **새 래치**를 만들어도 된다          |

`Semaphore`로 외부 API 동시 호출을 제한할 때 핵심은 **permit을 어떤 경로로든 반납**하는 것이다.

```java
Semaphore limiter = new Semaphore(10);                    // 외부 API 동시 호출 10개로 제한

public Response call(Request req) throws InterruptedException {
    limiter.acquire();                                    // try 밖: 획득 실패(인터럽트) 시 release하면 안 됨
    try { return externalApi.send(req); }
    finally { limiter.release(); }                        // 예외가 나도 반납
}
```

> ⚠️ `release()`가 빠지면 예외가 날 때마다 permit이 하나씩 **새어 나간다.** 10번 누수되면 permit이 0이 되어 이후 모든 호출이 `acquire()`에서 영원히 대기한다. 예외도 없이 요청 스레드만 줄줄이 묶이므로 원인 찾기가 어렵다. 대기 상한이 필요하면 `tryAcquire(timeout)`을 쓴다.

<br>

### 5. 인터럽트와 ThreadLocal

**인터럽트**는 스레드를 강제 종료하는 것이 아니라 "멈춰 달라"는 **협력적 신호**다(`shutdownNow`와 `cancel(true)`가 보내는 것이 이것이다). `sleep`·`wait`·`BlockingQueue.take` 등은 인터럽트되면 `InterruptedException`을 던지고 **인터럽트 상태를 지운다**. 블로킹 호출이 없는 계산 루프는 **스스로 확인해야** 멈춘다.

```java
// 계산 중심 작업: 주기적으로 인터럽트 상태 확인
while (!Thread.currentThread().isInterrupted() && hasNext()) {
    process(next());
}

// 안티패턴: InterruptedException을 삼킴 — 반복 작업이면 풀이 종료(shutdownNow)해도 계속 돎
try { Thread.sleep(1000); } catch (InterruptedException e) { }

// 개선: 상태를 복원해 상위 코드·풀이 종료 의사를 알 수 있게 함
try {
    Thread.sleep(1000);
} catch (InterruptedException e) {
    Thread.currentThread().interrupt();
    return;
}
```

> 💡 `synchronized` 진입을 기다리는 스레드는 인터럽트로 깨어나지 않는다. 인터럽트에 반응하는 대기가 필요하면 `lockInterruptibly()`나 `tryLock(timeout)`(§2-1)을 쓴다.

**ThreadLocal**은 스레드마다 독립된 값을 갖는 변수로, 요청 컨텍스트(인증 정보, 트랜잭션, 로깅 MDC)를 전달할 때 쓴다.

- 스레드 풀에서는 스레드가 재사용되므로 **`remove()`하지 않으면 다음 요청이 이전 값을 읽거나** 메모리 누수(unit02)가 생긴다. `try-finally`로 반드시 정리한다
- 가상 스레드는 수가 매우 많아 `ThreadLocal`이 메모리 부담이 되므로, 부모→자식 전달과 불변성을 갖춘 **`ScopedValue`**가 대안이다. Java 21에서는 프리뷰(JEP 446)였고 **Java 25(JEP 506)**에서 정식이 되었다

<br>

### 6. 면접·실무 체크포인트

| **질문**                                                  | **핵심 답변**                                                                                       |
| --------------------------------------------------------- | --------------------------------------------------------------------------------------------------- |
| **`get(timeout)`이 `TimeoutException`이면 작업은?**         | 계속 실행된다. `cancel(true)`로 인터럽트를 보내고, 작업이 인터럽트를 확인해야 멈춘다                    |
| **작업 안의 예외는 어디로 가는가?**                           | `submit`은 `Future`에 저장돼 `get()`에서 `ExecutionException`. `execute`는 스레드 핸들러로 전파         |
| **풀은 어떻게 종료하는가?**                                   | `shutdown` → `awaitTermination` → 시간 초과면 `shutdownNow` → 다시 대기. 방치하면 비데몬 스레드로 JVM이 안 내려감 |
| **`CountDownLatch`와 `CyclicBarrier`의 차이는?**             | 래치는 일회용 이벤트 카운트 대기, 배리어는 같은 스레드들이 라운드마다 집결하는 재사용 도구                  |
| **`Semaphore`를 쓸 때 주의점은?**                            | `acquire` 뒤 `try-finally`로 `release`. 누수되면 permit이 고갈돼 모든 호출이 영구 대기                   |
| **가상 스레드는 언제 유리한가?**                              | I/O 대기가 많은 작업. CPU 바운드에는 이점 없음. Java 21~23은 `synchronized` 안 블로킹이 피닝, 24부터 해결 |

- 공유 가변 상태를 아예 없애는 접근(불변 객체·record)은 **unit10**에서 이어진다
