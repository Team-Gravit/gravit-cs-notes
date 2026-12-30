## 코루틴 구조화된 동시성

**구조화된 동시성(Structured Concurrency)**은 코루틴을 반드시 어떤 스코프(부모) 안에서 시작하게 해, 부모의 생명주기가 자식의 생명주기를 포함하도록 강제하는 원칙이다. 이 문서는 Job 계층이 어떻게 만들어지고, 취소가 어떻게 전파되며, 어떤 Dispatcher를 선택해야 하는지를 다룬다.

<br>

### 1. 왜 구조화된 동시성인가

- 스레드나 `GlobalScope`처럼 **아무 데서나 시작되는 비동기 작업**은 누가 소유하고 언제 끝나는지 추적할 수 없어, 화면이 닫혀도 계속 돌거나(누수) 예외가 조용히 사라짐
- `GlobalScope.launch`나 호출할 때마다 새로 만드는 `CoroutineScope(Job())`도 같은 문제다. 스코프를 보관하는 소유자가 없어 **취소와 예외 추적이 끊긴다**(만든 Job을 아무도 `cancel()`하지 않고, 실패도 호출한 쪽으로 돌아오지 않음)
- 구조화된 동시성에서는 모든 코루틴이 **부모 Job의 자식**으로 등록되므로 부모가 자식 완료를 기다리고, 부모 취소가 자식에게 전파되며, 자식 실패가 부모에게 보고됨
- 결과적으로 "이 함수가 반환되면 그 안에서 시작된 작업은 모두 끝나 있다"는 **호출 스택과 같은 직관**을 비동기 코드에서도 유지할 수 있음

```kotlin
// 안티패턴: 소유자가 없는 코루틴 → 화면이 사라져도 계속 실행됨
fun loadBad() {
    GlobalScope.launch { repository.fetch() }
}

// 개선: 생명주기를 가진 스코프에 소속시킴 (안드로이드라면 viewModelScope 등)
class UserViewModel(private val scope: CoroutineScope) {
    fun load() = scope.launch { repository.fetch() }
}
```

> 💡 `GlobalScope`는 `@DelicateCoroutinesApi`로 표시되어 있어 사용하면 경고가 뜬다. 앱 전체 수명의 작업이 정말 필요하면 직접 만든 스코프를 싱글톤처럼 소유하게 해 소유자를 명확히 한다(§4-2).

<br>

### 2. Job 계층 구조

**CoroutineContext**는 `Job`, `CoroutineDispatcher`, `CoroutineName`, `CoroutineExceptionHandler` 같은 원소를 담는 맵 형태의 자료구조로, `+`로 합칠 수 있다. **CoroutineScope**는 이 컨텍스트를 들고 있는 껍데기이고, `launch`·`async`는 컨텍스트를 **상속**한 뒤 **새 Job을 만들어 부모 Job의 자식으로 연결**한다. `launch`는 `Job`을, `async`는 결과를 `await()`으로 받는 `Deferred<T>`(Job의 하위 타입)를 반환한다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-kotlin/unit02/job-tree.png" width="100%">

그림에서 볼 것: 바깥 상자가 안쪽 상자를 **포함**한다. 취소는 포함 관계를 따라 아래로만 내려가고, 실패는 위로 올라간다.

### 2-1. Job의 생명주기

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-kotlin/unit02/job-state.png" width="100%">

| **상태**       | **isActive / isCompleted / isCancelled** | **의미**                                    |
| -------------- | ---------------------------------------- | ------------------------------------------- |
| **Active**     | true / false / false                     | 본문 실행 중                                |
| **Completing** | true / false / false                     | 본문은 끝났고 **자식을 기다리는 중**        |
| **Cancelling** | false / false / true                     | 취소 요청됨, `finally` 등 정리 작업 진행 중 |
| **Completed**  | false / true / false                     | 정상 종료                                   |
| **Cancelled**  | false / true / true                      | 취소 또는 실패로 종료                       |

> ⚠️ `Completing` 때문에 부모 본문이 끝나도 **자식이 남아 있으면 부모는 완료되지 않는다**. `runBlocking` 안에서 `launch`한 작업을 `join()`하지 않아도 끝날 때까지 기다리는 이유가 이것이다.

<br>

### 3. 컨텍스트 상속과 덮어쓰기

자식의 컨텍스트는 `부모 스코프의 컨텍스트 + launch에 넘긴 인자`이고, 같은 종류의 원소는 인자가 덮어쓴다. 그래서 무엇을 넘기느냐에 따라 결과가 갈린다.

| **넘기는 인자**                | **결과**                                                              |
| ------------------------------ | --------------------------------------------------------------------- |
| **`launch(Dispatchers.IO)`**   | Dispatcher만 교체. 부모 Job·`CoroutineName` 등 나머지는 **그대로 상속** |
| **`launch(CoroutineName(..))`** | 이름만 교체                                                          |
| **`launch(Job())`**            | 새 Job이 **부모가 되어** 스코프와의 연결이 끊김                       |
| **`launch(NonCancellable)`**   | `NonCancellable`도 Job이라 같은 이유로 부모와 연결이 끊김             |

```kotlin
val scope = CoroutineScope(Job() + Dispatchers.Default + CoroutineName("outer"))

scope.launch(Dispatchers.IO) {
    // Job: scope의 자식 / Dispatcher: IO / 이름: outer
}
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-kotlin/unit02/job-detached.png" width="100%">

`launch(Job())`은 공식 문서가 구조화된 동시성을 깨는 패턴이라 경고하는 형태다. 오른쪽 코루틴은 ① 스코프를 취소해도 취소되지 않고, ② 스코프(또는 그 부모)가 끝나기를 기다려 주지 않으며, ③ 실패해도 예외가 스코프 Job으로 보고되지 않는다. 이 코루틴의 소유자는 **방금 만든 새 Job뿐**이라, 그 Job을 직접 보관해 취소하지 않으면 아무도 정리하지 않는다. 실패만 격리하고 싶다면 부모를 바꾸지 말고 `supervisorScope`나 `SupervisorJob`을 쓴다(unit03 참고).

<br>

### 4. 스코프를 만드는 세 가지 방법

| **빌더**                | **호출 스레드·반환 시점**                              | **쓰는 곳**                                  |
| ----------------------- | ------------------------------------------------------ | -------------------------------------------- |
| **`coroutineScope { }`** | suspend 함수. 호출 코루틴을 **중단**하고 자식이 모두 끝나야 반환. 자식 실패 시 나머지를 취소하고 예외를 다시 던짐 | suspend 함수 안의 **병렬 분해** |
| **`runBlocking { }`**   | 일반 함수. **호출 스레드를 막고** 블록과 자식이 끝나야 반환 | `main`, 테스트, suspend를 부르는 non-suspend 콜백 |
| **`CoroutineScope(ctx)`** | 즉시 반환. 아무것도 기다리지 않고 **직접 `cancel()`해야 끝남** | 함수보다 오래 사는 **소유자**(서비스, ViewModel 등)의 필드 |

`withContext(ctx) { }`는 이 셋과 목적이 다르다. 컨텍스트(주로 Dispatcher)만 바꿔 블록을 실행하고 결과를 반환한다. 내부적으로 새 스코프를 만들지만 목적은 병렬 분기가 아니라 **실행 환경 전환**이다. 병렬 분해는 `coroutineScope` 안에서 `async`를 여러 개 띄운 뒤 `awaitAll()`로 모으는 것이 정석이다.

```kotlin
suspend fun loadDashboard(): Dashboard = coroutineScope {
    val profile = async { userApi.profile() }   // 부모: coroutineScope의 Job
    val orders  = async { orderApi.recent() }
    Dashboard(profile.await(), orders.await())  // 하나 실패하면 나머지 취소
}

// 같은 타입의 작업 여러 개는 awaitAll()로 한 번에 모은다
suspend fun loadUsers(ids: List<Long>): List<User> = coroutineScope {
    ids.map { async { userApi.find(it) } }.awaitAll()
}
```

### 4-1. runBlocking을 suspend 코드에서 부르면

`runBlocking`은 blocking 코드와 suspend 라이브러리를 잇는 **브릿지**다. 공식 문서는 suspend 함수 안에서 부르는 것을 중복이자 스레드 기아(thread starvation)를 부를 수 있는 코드로 명시한다. 이유는 두 가지다.

- 중단 대신 **스레드를 붙잡고 기다림**: `Dispatchers.Default`는 코어 수만큼의 스레드뿐이라, 그 안에서 `runBlocking`을 부르는 작업이 코어 수만큼 동시에 돌면 풀의 스레드가 전부 대기에 묶여 다른 코루틴이 실행될 스레드가 없어짐
- 호출한 코루틴의 컨텍스트를 **무시**하고 새 `runBlocking` 코루틴의 컨텍스트에서 실행함

### 4-2. 직접 만든 스코프는 누가 취소하나

`CoroutineScope(ctx)`는 스코프를 **필드로 보관하는 소유자**가 소유자의 수명이 끝날 때 `scope.cancel()`로 닫아야 한다. 공식 문서도 이런 스코프를 `SupervisorJob`과 `CoroutineExceptionHandler`로 만들고, 소유자가 `close()`에서 `cancel()`하는 패턴을 보여 준다. 취소를 잊으면 소유자가 사라진 뒤에도 코루틴이 돌고, 그 코루틴이 소유자를 참조하고 있으면 **메모리 누수**로 이어진다.

```kotlin
class SyncService : AutoCloseable {
    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.Default)
    fun start() = scope.launch { /* 주기 작업 */ }
    override fun close() = scope.cancel()   // 소유자가 끝날 때 반드시 호출
}
```

안드로이드의 `viewModelScope`는 이 패턴을 프레임워크가 대신해 주는 형태다. `SupervisorJob`과 `Dispatchers.Main.immediate`로 구성되고 `ViewModel`이 clear될 때 자동 취소된다(mobile-android unit01 참고).

<br>

### 5. 취소(Cancellation)

### 5-1. 취소는 협력적이다

`job.cancel()`은 코루틴을 강제로 죽이지 않고 **취소 요청 플래그를 세울 뿐**이다. 코루틴이 다음 **중단 지점**에 도달할 때 `CancellationException`이 던져지면서 종료된다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-kotlin/unit02/cancel-timeline.png" width="100%">

- `delay()`, `yield()`, `withContext()`, 채널 송수신 등 `kotlinx.coroutines`의 suspend 함수는 취소를 확인함
- **CPU 집약 루프처럼 중단 지점이 없는 코드는 취소되지 않음** → `ensureActive()`, `isActive`, `yield()`를 주기적으로 호출

```kotlin
// 안티패턴: 중단 지점이 없어 cancel()해도 끝까지 계산함
scope.launch(Dispatchers.Default) {
    var i = 0
    while (i < 1_000_000_000) { i++ }
}

// 개선: 루프 안에서 취소 여부 확인 (취소 시 예외를 던짐)
scope.launch(Dispatchers.Default) {
    var i = 0
    while (i < 1_000_000_000) { ensureActive(); i++ }
}
```

### 5-2. 취소·실패의 전파 규칙

| **상황**                      | **부모**                  | **형제·자식**               |
| ----------------------------- | ------------------------- | --------------------------- |
| **부모 `cancel()`**           | -                         | 자식 전부 취소              |
| **자식 `cancel()`**           | 영향 없음                 | 형제 영향 없음, 자기 자식은 취소 |
| **자식 예외 실패** (일반 Job) | 취소됨                    | 형제도 취소                 |
| **`withTimeout` 만료** (`launch` 자식 안) | 영향 없음 (아래 5-3) | 블록의 자식은 취소          |

예외 정책의 상세는 unit03을 참고하고, 여기서는 C가 예외로 실패할 때 §2 그림의 Job 상태가 어떻게 바뀌는지만 따라가 본다.

```
isActive / isCancelled   A     B     C     D
시작                    T/F   T/F   T/F   T/F
① C가 예외로 실패       T/F   T/F   F/T   T/F
② B로 보고 → B·D 취소   T/F   F/T   F/T   F/T
③ 실패가 A까지 올라감   F/T   F/T   F/T   F/T
```

여기서 C 대신 `C.cancel()`만 호출하면 ①에서 멈춘다. 예외가 없는 취소는 정상 종료로 취급되어 B·D·A의 상태는 그대로다.

### 5-3. 정리 작업과 타임아웃

취소는 예외로 구현되므로 `try/finally`와 `use { }`가 그대로 실행된다. **자원 정리는 이 둘로 쓰는 것이 원칙**이다. 단 취소된 코루틴에서 `delay`처럼 취소를 확인하는 suspend 함수를 부르면 즉시 `CancellationException`이 나므로, 정리에 suspend가 필요할 때만 `withContext(NonCancellable)`로 감싼다.

```kotlin
scope.launch {
    val conn = pool.acquire()
    try {
        repeat(100) { delay(100); conn.send(it) }
    } finally {
        withContext(NonCancellable) {   // 정리에만, 짧게
            withTimeout(1_000) { conn.closeGracefully() }
        }
    }
}
```

`NonCancellable` 블록 안은 취소가 **무시되는 구간**이다. 블록을 크게 잡으면 취소나 타임아웃이 와도 그 안에서는 멈추지 않아 종료가 늦어지고, 정리 중 멈춘 호출이 있으면 코루틴이 끝나지 않는다. 그래서 위처럼 정리에 필요한 부분만 감싸고 `withTimeout`으로 상한을 둔다. `launch(NonCancellable)`처럼 빌더에 넘기는 것은 §3의 이유로 쓰지 않는다.

네트워크 호출에 시간 제한을 걸 때는 `Thread.sleep` 기반 타이머 대신 `withTimeout`을 쓰는 것이 구조화된 동시성에 맞다. 타임아웃이 코루틴 취소로 구현되어 자식 정리와 `finally`가 그대로 동작하기 때문이다. `withTimeout(ms) { }`가 던지는 `TimeoutCancellationException`은 `CancellationException`의 하위 타입이라 **실패가 아닌 취소로 취급**된다. 그래서 `launch`(자식) 안에서 만료되면 그 자식만 취소로 끝나고 부모는 실패하지 않는다. 타임아웃을 부모까지 실패시키는 방법은 unit03 참고.

> 💡 취소 예외를 `catch (e: Exception)`으로 삼키면 코루틴이 바로 끝나지 않고 계속 실행된다(unit03 참고).

<br>

### 6. Dispatcher 선택

**Dispatcher**는 코루틴이 **어떤 스레드(풀)에서 실행될지** 결정하는 컨텍스트 원소다.

| **Dispatcher**             | **스레드 풀**                                          | **용도와 주의**                                          |
| -------------------------- | ------------------------------------------------------ | -------------------------------------------------------- |
| **Dispatchers.Default**    | CPU 코어 수만큼 (최소 2)                               | **CPU 집약** 작업. 블로킹 I/O를 넣으면 풀이 막혀 전체가 멈춤 |
| **Dispatchers.IO**         | 상한 64 또는 코어 수 중 큰 값                          | **블로킹 I/O**(파일, JDBC, 동기 HTTP). Default와 스레드를 공유해 전환 비용이 낮음 |
| **Dispatchers.Main**       | UI 스레드 (Android·JavaFX 등 플랫폼 의존)              | UI 갱신. 서버 환경에는 없음, 오래 걸리는 작업 금지        |
| **Dispatchers.Unconfined** | 호출 스레드에서 시작, 재개는 재개시킨 스레드           | 실행 스레드가 예측 불가해 일반 코드에서 비권장            |
| **limitedParallelism(n)**  | 기존 디스패처 위에 병렬도 상한을 씌운 뷰               | 새 스레드가 아니라 **동시 실행 수만 제한**                |

```kotlin
// 커넥션 풀 크기에 맞춰 병렬도를 제한
val dbDispatcher = Dispatchers.IO.limitedParallelism(10)

suspend fun findUser(id: Long): User = withContext(dbDispatcher) {
    jdbcTemplate.queryForObject(...)   // 블로킹: IO 스레드 1개 점유
}
```

위 `queryForObject`는 호출 동안 스레드를 점유하는 블로킹 호출이다. `limitedParallelism(10)` 덕분에 동시에 실행되는 블로킹 작업이 **10개로 제한**된다.

`Dispatchers.IO`의 상한은 `kotlinx.coroutines.io.parallelism` 시스템 프로퍼티로 바꿀 수 있고 기본은 64와 코어 수 중 큰 값이다. 한편 `Dispatchers.IO.limitedParallelism(n)`으로 만든 뷰는 IO의 상한에 **제한받지 않아** n이 64를 넘어도 된다. 그래서 IO 상한을 무작정 올리기보다, 커넥션이나 파일 핸들 같은 **자원의 실제 한계에 맞춘 뷰**를 만드는 것이 올바른 접근이다.

<br>

### 7. 자주 하는 오해

| **오해**                                | **실제**                                                                    |
| --------------------------------------- | --------------------------------------------------------------------------- |
| `cancel()`을 부르면 코루틴이 바로 죽는다 | 요청만 세우고 **중단 지점에서** 멈춘다. 중단 지점이 없는 루프는 계속 돈다   |
| `launch(Dispatchers.IO)`는 부모와 분리된다 | Dispatcher만 덮어쓰고 **부모 Job은 그대로**다. 분리되는 것은 `Job()`을 넘길 때다 |
| `withContext`가 새 스레드를 만든다      | 풀의 기존 스레드로 전환할 뿐이다. Default↔IO는 스레드를 공유해 전환이 싸다   |
| `launch(Job())`이 안전한 격리 방법이다  | 부모가 바뀌어 취소·대기·실패 보고가 모두 끊긴다. 격리는 `SupervisorJob`으로    |
| `runBlocking`은 어디서든 안전한 브릿지다 | `main`, 테스트, suspend를 불러야 하는 non-suspend 콜백에서만. suspend 코드 안에서는 스레드 기아의 원인이 된다 |

<br>

### 8. 정리 — 면접·실무 체크포인트

| **질문**                                           | **핵심 답변**                                                                    |
| -------------------------------------------------- | -------------------------------------------------------------------------------- |
| 구조화된 동시성이란?                               | 모든 코루틴이 **부모 스코프에 소속**되어 완료 대기·취소 전파·실패 보고가 자동인 원칙 |
| `coroutineScope`, `runBlocking`, `CoroutineScope(..)`의 차이는? | 중단하며 자식을 기다림 / **스레드를 막고** 기다림 / 기다리지 않고 소유자가 `cancel()` |
| 자식에게 Dispatcher만 넘기면?                      | 그 원소만 덮어쓰고 Job 등은 상속. `Job()`을 넘기면 부모가 바뀌어 연결이 끊김      |
| `viewModelScope`의 구성은?                         | `SupervisorJob` + `Dispatchers.Main.immediate`, ViewModel clear 시 자동 취소(mobile-android unit01 참고) |
| `cancel()`을 호출했는데 안 멈추는 이유는?          | 취소는 **협력적**이라 중단 지점이 없으면 감지 못 함 → `ensureActive()`·`yield()`   |
| 취소 중 정리에서 suspend를 쓰려면?                 | `withContext(NonCancellable)`을 **정리에만 짧게**, `withTimeout`으로 상한          |
| `withTimeout`의 예외는 일반 취소와 어떻게 다른가?  | 하위 타입이라 취소로 취급돼, `launch`(자식) 안에서 만료되면 그 자식만 취소되고 부모는 안 죽음(unit03 참고) |
| Default와 IO는 어떻게 고르는가?                    | **CPU 계산은 Default, 블로킹 I/O는 IO**. 자원 한계는 `limitedParallelism`으로      |

- 예외가 계층을 타고 전파되는 방식과 `SupervisorJob`의 동작은 **unit03(코루틴 예외 처리)**을 참고할 것
