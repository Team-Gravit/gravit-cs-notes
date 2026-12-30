## 동시성 기본

여러 스레드가 **같은 힙 데이터를 동시에 읽고 쓸 때** 생기는 문제와, 이를 막는 언어 차원의 기본 도구인 `synchronized`·`volatile`·`wait/notify`를 다룬다. 두 키워드의 차이는 "락이 있냐 없냐"가 아니라 **원자성·가시성·순서** 중 무엇을 보장하느냐에 있다.

<br>

### 1. 스레드와 공유 상태

Java에서 각 스레드는 **자기만의 스택**을 갖지만 **힙은 공유**한다(unit01). 지역 변수는 안전하고, 힙의 객체 필드·static 변수·컬렉션이 동시성 문제의 대상이 된다.

```java
public class Counter {
    private int count = 0;                // 힙에 있는 공유 상태

    public void increment() { count++; }  // 읽기 → +1 → 쓰기
    public int get() { return count; }
}
// 스레드 2개가 10,000번씩 increment()를 호출하면 20,000보다 작을 수 있음
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-java/unit08/race-condition.png" width="100%">

그림에서 ②가 ③보다 먼저 값을 읽었기 때문에, B의 쓰기가 A의 증가를 덮어쓴다(**경쟁 상태, Race Condition**). 이런 코드 구간이 **임계 영역(Critical Section)**이고, 한 번에 한 스레드만 들어가게 하는 것이 **상호 배제**다.

<br>

### 2. 동시성의 세 가지 보장

| **보장**              | **의미와 깨질 때 증상**                                              | **제공하는 도구**                         |
| --------------------- | -------------------------------------------------------------------- | ----------------------------------------- |
| **원자성(Atomicity)**  | 연산이 중간에 끼어들 수 없는 한 덩어리. 깨지면 `count++` 갱신 유실이나 `check-then-act` 오류 | `synchronized`, `Lock`, `Atomic*`(unit09) |
| **가시성(Visibility)** | 한 스레드가 쓴 값을 다른 스레드가 봄. 깨지면 종료 플래그를 바꿔도 루프가 안 끝남 | `volatile`, `synchronized`, `Lock`        |
| **순서(Ordering)**     | 코드 순서대로 다른 스레드에 보임. 깨지면 참조는 보이는데 필드는 초기화 전 값   | `volatile`, `synchronized`, `final`       |

`synchronized`는 셋을 모두, `volatile`은 **가시성과 순서**만 제공한다. 이 한 문장이 두 키워드 차이의 핵심이다.

<br>

### 3. 메모리 가시성과 Java 메모리 모델

### 3-1. 가시성 문제가 생기는 이유

CPU 코어마다 캐시와 레지스터가 있고, JIT 컴파일러는 성능을 위해 메모리 읽기를 레지스터에 **호이스팅**하거나 명령을 **재배치**한다. 그래서 한 스레드가 쓴 값이 다른 스레드에 언제 보일지 보장이 없다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-java/unit08/visibility.png" width="100%">

```java
// 안티패턴: 종료 플래그가 다른 스레드에 영원히 안 보일 수 있음
public class Worker implements Runnable {
    private boolean running = true;            // volatile 없음

    public void run() {
        while (running) { /* 작업 */ }         // JIT가 값을 고정하면 무한 루프
    }
    public void stop() { running = false; }
}
// 개선: private volatile boolean running = true;
```

> ⚠️ 이 코드는 로컬에서 "잘 되는 것처럼" 보일 수 있다. 가시성 버그는 JIT 최적화가 적용된 뒤, 특정 하드웨어에서 간헐적으로 나타나므로 테스트로 잡기 어렵다. "지금까지 문제없었다"는 근거가 되지 못한다.

<br>

### 3-2. happens-before 규칙

**Java 메모리 모델(JMM)**은 "어떤 쓰기가 어떤 읽기에 보이는가"를 **happens-before** 관계로 정의한다. A가 B보다 happens-before이면 A의 결과는 B에게 보인다(JLS §17.4.5).

| **규칙**             | **내용**                                                              |
| -------------------- | --------------------------------------------------------------------- |
| **프로그램 순서**      | 한 스레드 안에서는 코드 순서대로 (단일 스레드 관점의 결과만 보장)          |
| **모니터 락**         | `synchronized` 블록의 unlock은 이후 같은 락의 lock보다 먼저              |
| **volatile**         | volatile 쓰기는 이후 같은 변수의 읽기보다 먼저                           |
| **스레드 시작·종료**   | `start()`는 그 스레드의 모든 동작보다 먼저, 스레드의 모든 동작은 `join()` 반환보다 먼저 |
| **전이성**            | A → B, B → C 이면 A → C                                               |

volatile 쓰기 **이전의 모든 쓰기**(일반 변수 포함)도 그 변수를 읽은 스레드에게 보인다. 그래서 volatile 변수 하나가 다른 데이터의 "발행(publish)" 신호가 될 수 있다.

<br>

### 4. synchronized — 동작 원리와 사용 형태

모든 Java 객체는 **모니터(내재 락)**를 하나씩 갖는다. `synchronized`는 모니터를 획득한 스레드만 블록을 실행하게 하고, 같은 스레드는 **재진입(reentrant)**할 수 있다.

| **형태**                    | **락 객체**    | **비고**                                           |
| --------------------------- | -------------- | -------------------------------------------------- |
| **인스턴스 메서드에 선언**    | `this`         | 같은 객체의 synchronized 메서드끼리 배타적            |
| **static 메서드에 선언**      | `클래스.class` | 인스턴스 락과 **별개**라 둘은 동시에 실행 가능          |
| **블록 `synchronized (obj)`** | 지정한 객체    | 임계 영역 최소화. `private final Object lock` 권장   |

```java
public class BankAccount {
    private long balance;

    public synchronized void deposit(long amount) {   // 락: this
        balance += amount;
    }

    public void withdraw(long amount) {
        synchronized (this) { balance -= amount; }     // 블록 단위
    }
}
```

- 락 객체로 `String` 리터럴이나 `Integer`처럼 **공유될 수 있는 객체**를 쓰면 무관한 코드와 같은 락을 잡아 데드락·성능 저하가 생긴다
- 가시성은 `synchronized`가 락을 풀 때 캐시를 메모리로 밀어내고, 획득할 때 캐시를 무효화하는 것으로 이해할 수 있다. 실제 구현은 메모리 배리어 명령이며, 형식적 보장은 §3-2의 happens-before다
- HotSpot은 상황별로 락 구현을 바꾼다. 경쟁이 없을 때는 **경량 락(CAS 기반)**을 쓰고, 경쟁이 생기면 OS 뮤텍스를 쓰는 **중량 락**으로 전환한다. 경쟁이 심하면 스레드가 블로킹되어 컨텍스트 스위칭 비용이 든다
- 편향 락은 JDK 15부터 기본 비활성화되었다(JEP 374)

<br>

### 4-1. wait / notify

**wait/notify 규칙**: 조건이 될 때까지 `wait()`으로 락을 놓고 대기하고, 다른 스레드가 `notify()`/`notifyAll()`로 깨운다. 호출하는 스레드가 그 객체의 모니터를 **소유하지 않으면** `IllegalMonitorStateException`이 발생한다.

```java
public class BoundedBuffer<T> {
    private final Queue<T> queue = new ArrayDeque<>();
    private final int capacity;
    public BoundedBuffer(int capacity) { this.capacity = capacity; }

    public synchronized void put(T item) throws InterruptedException {
        while (queue.size() == capacity) wait();   // if가 아닌 while
        queue.add(item);
        notifyAll();
    }

    public synchronized T take() throws InterruptedException {
        while (queue.isEmpty()) wait();
        T item = queue.poll();
        notifyAll();
        return item;
    }
}
```

**왜 synchronized 안에서만 부르는가**: 조건 확인과 `wait()` 진입 사이에 락이 없으면, 그 틈에 다른 스레드가 상태를 바꾸고 `notify()`를 보내도 기다리는 스레드가 없어 신호가 사라진다(**lost wakeup**).

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-java/unit08/lost-wakeup.png" width="100%">

`synchronized` 안에서는 ①~③이 락으로 묶이므로, 생산자는 소비자가 `wait()`으로 락을 놓은 뒤에야 ②를 실행한다.

**왜 while로 재검사하는가**

| **이유**               | **설명**                                                                 |
| ---------------------- | ------------------------------------------------------------------------ |
| **가짜 깨어남**         | 스레드는 notify·인터럽트·타임아웃 없이도 깨어날 수 있다. API 문서가 조건 재검사를 요구한다 |
| **깨어난 뒤 조건 변동**  | 깨어난 스레드는 모니터를 다시 얻어야 실행되는데, 그 사이 다른 스레드가 조건을 소비했을 수 있다 |
| **notifyAll 공유 대기실** | `notifyAll()`은 생산자·소비자를 모두 깨운다. 자기 조건이 아니면 다시 `wait()`해야 한다 |

> ⚠️ `wait()`은 **그 객체의 락만** 놓는다. 다른 객체의 락은 쥔 채 대기하므로 데드락 원인이 된다. `Thread.sleep()`은 락을 전혀 놓지 않는다.

> 💡 실무에서는 `BlockingQueue`·`CountDownLatch` 같은 고수준 API(unit09)를 쓰고, `wait()` 중 인터럽트 처리는 unit09 §5를 참고한다.

<br>

### 5. 스레드 생명주기와 BLOCKED·WAITING

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-java/unit08/thread-states.png" width="100%">

| **상태**           | **들어가는 때**                                                    | **나오는 때**            |
| ------------------ | ------------------------------------------------------------------ | ------------------------ |
| **NEW**            | `Thread` 생성 후 `start()` 전                                       | `start()` 호출            |
| **RUNNABLE**       | 실행 중이거나 CPU를 기다림(JVM 관점)                                 | 아래 대기 상태나 종료      |
| **BLOCKED**        | `synchronized` 진입 또는 `wait()` 후 재진입에서 **모니터 락**을 기다림  | 락 획득                  |
| **WAITING**        | 시간 제한 없는 `Object.wait()`, `Thread.join()`, `LockSupport.park`   | 다른 스레드의 신호        |
| **TIMED_WAITING**  | `sleep(ms)`, 시간 제한 있는 `wait`·`join`·`parkNanos`                | 신호 또는 시간 만료        |
| **TERMINATED**     | `run()` 종료                                                        | -                        |

**BLOCKED와 WAITING의 차이**: BLOCKED는 **락이 풀리기를** 기다리고, WAITING은 **다른 스레드가 특정 동작(notify·종료)을 하기를** 기다린다. `wait()`에서 깨어난 스레드도 락을 다시 얻기 전까지는 BLOCKED다.

스레드 덤프에 BLOCKED가 많다면 같은 모니터를 두고 줄을 서 있다는 뜻이므로, 그 락을 쥔 스레드가 락을 오래 쥔 채 I/O나 `sleep`을 하는지 먼저 본다(`sleep`은 락을 놓지 않는다). BLOCKED가 영영 풀리지 않는 데드락은 (operating-system unit09 참고)다.

> ⚠️ 스레드를 밖에서 강제로 끝내는 `Thread.stop()`은 JDK 20부터 `UnsupportedOperationException`을 던진다(deprecated for removal). 종료 시 스레드가 쥔 모니터가 모두 풀려, 불일치 상태의 객체가 다른 스레드에 노출되기 때문이다. 대안은 스레드가 스스로 확인하고 끝나는 **협력적 종료**(위의 `volatile` 플래그, 인터럽트는 unit09 §5)다.

<br>

### 6. volatile

`volatile` 쓰기는 이후 같은 변수를 읽는 스레드에게 반드시 보이고(happens-before), 그 앞의 쓰기도 함께 보인다. 락이 없어 블로킹이 없지만 **복합 연산의 원자성은 보장하지 않는다**.

```java
// 안티패턴: count++는 volatile이어도 세 단계
private volatile int count;
public void increment() { count++; }          // 갱신 유실

// 개선 1: synchronized
public synchronized void increment() { count++; }

// 개선 2: 원자 클래스 (unit09)
private final AtomicInteger count = new AtomicInteger();
public void increment() { count.incrementAndGet(); }
```

**volatile이 적합한 경우**

- 한 스레드만 쓰고 여러 스레드가 읽는 **상태 플래그** (`running`, `shutdownRequested`)
- 이전 값에 의존하지 않는 **단순 대입** (설정 값 교체 등)
- 64비트 `long`·`double`의 **찢어진 읽기** 방지: JMM은 일반 `long`/`double` 쓰기를 32비트 두 번으로 나누는 것을 허용하지만, volatile 읽기·쓰기는 항상 원자적이다(JLS §17.7)

**DCL 싱글턴 — volatile이 필요한 전형적인 예**

```java
public class Config {
    private static volatile Config instance;

    public static Config getInstance() {
        if (instance == null) {                    // ① 락 없이 1차 검사
            synchronized (Config.class) {
                if (instance == null) {            // ② 락 안에서 2차 검사
                    instance = new Config();
                }
            }
        }
        return instance;
    }
}
```

`new Config()`는 메모리 할당, 생성자 실행, 참조 대입의 세 단계이고 JIT가 순서를 바꿀 수 있다. volatile이 없으면 다른 스레드가 **생성자가 끝나기 전의 참조**를 보고 초기화 안 된 필드를 읽을 수 있다. 더 간단한 대안은 static 홀더 클래스 관용구(unit01)나 enum 싱글턴이다.

<br>

### 7. synchronized vs volatile 비교와 선택

| **항목**        | **synchronized**                         | **volatile**                         |
| --------------- | ---------------------------------------- | ------------------------------------ |
| **원자성**      | **보장** (블록 전체)                       | 단일 읽기/쓰기만. `++`은 **미보장**     |
| **가시성**      | 보장                                     | 보장                                 |
| **순서 보장**   | 락 해제 → 이후 같은 락 획득 사이            | 쓰기 → 이후 같은 변수 읽기 사이         |
| **블로킹**      | 경쟁 시 스레드 대기                        | **없음**                             |
| **비용**        | 락 획득·해제, 경쟁 시 컨텍스트 스위칭        | 메모리 배리어·최적화 제한 비용만 들어 락보다 훨씬 가볍다 |
| **적용 대상**   | 메서드·블록                               | 필드                                 |
| **적합한 상황** | 여러 변수의 일관성, 읽고-수정하고-쓰기       | 단일 플래그·설정 값 발행                |

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-java/unit08/tool-choice.png" width="100%">

> 💡 **가상 스레드와 pinning**: JDK 21~23에서는 `synchronized` 안에서 블로킹하면 가상 스레드가 캐리어 스레드에 고정(pinning)되어 확장성이 떨어졌고, 그래서 `ReentrantLock`이 권장되었다. JDK 24(JEP 491)부터는 가상 스레드가 `synchronized` 안에서도 언마운트되어 이 제약이 거의 사라졌다. 네이티브 메서드(JNI·FFM) 프레임은 여전히 고정시킨다.

<br>

### 8. 면접·실무 체크포인트

| **질문**                                        | **핵심 답변**                                                              |
| ----------------------------------------------- | -------------------------------------------------------------------------- |
| **synchronized와 volatile의 차이는?**            | synchronized는 원자성·가시성·순서 모두, volatile은 가시성·순서만. 락이 없어 블로킹 없음 |
| **가시성 문제는 왜 생기는가?**                    | CPU 캐시·레지스터·JIT 재배치 때문. happens-before가 성립해야 쓰기가 보인다고 보장됨 |
| **DCL에 volatile이 필요한 이유는?**              | 생성의 세 단계가 재배치되어 생성자 완료 전 참조가 노출될 수 있음                 |
| **BLOCKED와 WAITING의 차이는?**                  | BLOCKED는 모니터 락을, WAITING은 다른 스레드의 신호를 기다림                    |
| **wait()를 왜 synchronized 안에서, while로 부르나?** | 확인과 대기를 묶어 신호 유실을 막고, 가짜 깨어남·조건 변동에 대비해 재검사           |

- `ReentrantLock`·`Atomic*`·동시성 컬렉션·스레드 풀·`Future`·인터럽트는 **unit09**, 공유 상태를 없애는 불변 설계는 **unit10**에서 이어진다
