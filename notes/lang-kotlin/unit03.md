## 코루틴 예외 처리

코루틴의 예외는 일반 함수처럼 호출자에게 던져지는 것이 아니라 **Job 계층을 따라 부모로 전파**되며, 그 과정에서 형제 코루틴까지 취소시킨다. 이 문서는 전파의 기본 규칙, `SupervisorJob`·`supervisorScope`로 전파를 끊는 방법, `CoroutineExceptionHandler`가 동작하는 조건, `CancellationException`이 특별하게 취급되는 이유, 취소 뒤 정리 작업과 타임아웃을 다룬다.

<br>

### 1. 예외 전파의 기본 규칙

자식 코루틴에서 잡히지 않은 예외가 발생하면 **부모를 취소**하고, 부모는 **나머지 자식(형제)을 모두 취소**한 뒤 자신의 부모로 예외를 올려 보낸다. 이 전파는 **루트 코루틴**(다른 코루틴의 자식이 아닌 코루틴)에 닿을 때까지 이어지며, 루트에서 최종 처리된다. "하나가 실패하면 전부 실패"가 기본 정책이며, 구조화된 동시성(unit02 참고)이 의도한 동작이다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-kotlin/unit03/failure-propagation.png" width="100%">

그림에서 ③을 보면, 일반 `Job`으로 만든 스코프는 자식 하나의 실패로 **스코프 자체가 Cancelled**가 되어 이후 `launch`도 즉시 취소된다.

> ⚠️ 화면이나 서버 컴포넌트처럼 오래 사는 스코프가 이유 없이 "죽어 있는" 버그의 원인은 대부분 이것이다.

<br>

### 2. launch와 async의 예외 노출 방식

| **구분**             | **launch**                                          | **async**                                                  |
| -------------------- | --------------------------------------------------- | ---------------------------------------------------------- |
| **예외 노출 시점**   | 발생 즉시 부모로 전파                               | `await()` 호출 시 호출자에게 던짐                          |
| **부모로의 전파**    | 항상 전파                                           | **일반 Job의 자식이면 await 전에도 부모를 취소**함         |
| **try/catch 위치**   | 코루틴 본문 안                                      | `await()`를 감싸는 곳                                      |
| **루트 코루틴일 때** | `CoroutineExceptionHandler` 또는 기본 핸들러로 전달 | 예외가 `Deferred`에 **보관**됨 (핸들러로 가지 않음)        |

```kotlin
// 안티패턴: await를 try/catch로 감싸도 부모가 이미 취소됨
val scope = CoroutineScope(Job())
scope.launch {
    val d = async { throw IllegalStateException("실패") }
    try { d.await() } catch (e: IllegalStateException) { }
    delay(100)
    println("여기 도달 못 함")   // 취소된 부모의 delay에서 중단
}

// 개선: 예외 격리가 목적이라면 supervisorScope 안에서 async
scope.launch {
    supervisorScope {
        val d = async { throw IllegalStateException("실패") }
        try { d.await() } catch (e: IllegalStateException) { println("격리된 실패") }
        println("정상 진행")
    }
}
```

> 💡 "async의 예외는 await에서 잡으면 된다"는 설명은 **절반만 맞다**. async가 일반 부모의 자식이면 예외는 즉시 부모로도 전파된다. await에서 안전하게 잡으려면 `supervisorScope` 또는 `SupervisorJob` 아래에 두어야 한다.

<br>

### 3. SupervisorJob과 supervisorScope

**SupervisorJob**은 자식의 실패가 **자신과 다른 자식에게 전파되지 않도록** 하는 Job이다. 부모 → 자식 방향의 취소는 그대로 동작하고, 자식 → 부모 방향의 실패 보고만 차단한다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-kotlin/unit03/supervisor-isolation.png" width="100%">

- `SupervisorJob()`: 스코프를 만들 때 컨텍스트에 넣는다. `CoroutineScope(SupervisorJob() + Dispatchers.Default)`가 오래 사는 컴포넌트 스코프의 표준 형태다
- `supervisorScope { }`: `coroutineScope`의 감독 버전. 블록 안 **직접 자식**끼리 실패를 격리한다. 블록 자체가 예외로 실패하면 자식은 모두 취소된다
- 감독 대상의 실패는 부모가 대신 처리해 주지 않으므로, **각 자식이 스스로 예외를 처리**해야 한다

```kotlin
suspend fun loadHome(): HomeData = supervisorScope {
    val banner = async { bannerApi.load() }   // 실패해도 다른 async에 영향 없음
    val feed   = async { feedApi.load() }
    HomeData(
        banner = runCatching { banner.await() }.getOrNull(),
        feed   = feed.await()                 // 핵심 데이터는 실패 시 그대로 던짐
    )
}
```

**자주 하는 실수 — 자식 코루틴에 SupervisorJob을 넘기기**

```kotlin
// 안티패턴: launch의 인자로 SupervisorJob을 넘김
scope.launch(SupervisorJob()) {
    launch { throw RuntimeException() }   // scope와의 계층이 바뀜
}
```

`launch`에 Job을 직접 넘기면 그 Job이 새 코루틴의 부모가 되어 `scope`와의 부모-자식 계층이 바뀐다. 의도한 감독 구조가 되지 않으므로, 감독이 필요한 지점에서는 **스코프 생성 시 SupervisorJob을 넣거나 `supervisorScope`를 사용**한다.

<br>

### 4. CoroutineExceptionHandler

`CoroutineExceptionHandler`는 **잡히지 않은 예외가 최종적으로 도달하는 곳**이다. 핸들러가 호출될 때 코루틴은 이미 예외로 끝난 뒤라서 복구할 수 없고, 로깅·리포팅 같은 **마지막 처리**에만 쓴다.

```kotlin
val handler = CoroutineExceptionHandler { _, e -> log.error("처리되지 않은 예외", e) }

val scope = CoroutineScope(SupervisorJob() + Dispatchers.Default + handler)
scope.launch { throw IllegalStateException("A") }   // handler가 받음, 스코프는 살아 있음
scope.launch { println("B는 정상 실행") }
```

| **위치**                                     | **동작 여부** | **이유**                                                    |
| -------------------------------------------- | ------------- | ----------------------------------------------------------- |
| **루트 코루틴**(스코프에서 직접 launch)      | 동작          | 더 이상 전파할 부모가 없어 핸들러가 최종 처리자가 됨        |
| **supervisorScope 안에서 직접 launch한 코루틴** | 동작          | 자식의 실패가 부모로 전파되지 않아, 스코프에 설치된 핸들러를 루트처럼 사용 |
| **일반 launch의 자식 코루틴**                | **무시됨**    | 예외가 부모로 위임되므로 자식에 붙인 핸들러는 쓰이지 않음   |
| **async 코루틴**                             | 무시됨        | 예외는 `Deferred`에 담겨 `await()`에서 던져짐               |
| **coroutineScope 내부**                      | 무시됨        | `coroutineScope`가 예외를 **다시 던지므로** 호출자가 잡아야 함 |

> ⚠️ 핸들러가 없는 루트 `launch`의 예외는 스레드의 uncaught exception handler로 넘어간다. JVM에서는 콘솔에 출력되고, Android에서는 **앱이 크래시**한다(Android 공식 개발자 블로그 "Exceptions in coroutines"). 오래 사는 스코프에는 `SupervisorJob`과 핸들러를 **함께** 둔다.

<br>

### 5. CancellationException의 특수성

### 5-1. 취소는 예외로 구현되지만 실패가 아니다

코루틴 취소는 중단 지점에서 `CancellationException`을 던지는 방식으로 구현된다(unit02 참고). 라이브러리는 이것을 **정상 종료 신호**로 취급한다. `TimeoutCancellationException`(`withTimeout`)도 하위 타입이라 같은 규칙을 따른다.

| **종료 원인**           | **부모·형제**                   | **핸들러**    |
| ----------------------- | ------------------------------- | ------------- |
| **일반 예외**           | 부모 취소 → 형제 취소           | 호출됨        |
| **CancellationException** | 해당 코루틴만 종료, 부모는 정상 | 호출되지 않음 |

<br>

### 5-2. 흔한 함정 — 취소 예외를 삼키는 catch

`catch (e: Exception)`이나 `runCatching { }`은 `CancellationException`까지 잡는다. 취소 신호가 삼켜지면 Job은 이미 취소 상태인데도 코드가 끝나지 않고 계속 실행되어 **취소가 무력화**된다.

```kotlin
scope.launch {
    while (true) {
        try {
            delay(1000)
            poll()
        } catch (e: CancellationException) {
            throw e                  // 이 절이 없으면 아래 절이 취소를 삼켜 루프가 안 멈춤
        } catch (e: Exception) {
            log.warn("폴링 실패", e)
        }
    }
}
```

`runCatching`도 결과의 예외가 `CancellationException`이면 다시 던지는 확장 함수를 만들어 쓰는 것이 안전하다.

> 💡 "`catch (e: Exception)`을 코루틴 안에서 쓰면 안 되는 이유는?"은 대표 질문이다. 답은 "**취소 신호를 삼켜 구조화된 동시성이 깨지기 때문**이며, `CancellationException`은 반드시 재전파해야 한다"이다.

<br>

### 5-3. 취소된 뒤의 정리 작업

취소된 코루틴의 Job은 Cancelling 상태(`isActive = false`)이고, 이 상태에서 `delay` 같은 취소 가능한 suspend 함수를 부르면 `CancellationException`이 던져진다. 그래서 `finally` 안의 suspend 정리 코드는 끊길 수 있으며, 이때만 `withContext(NonCancellable)`로 감싼다. 동작 원리와 정리 방식 선택은 unit02(4-2. 취소 전파 규칙과 정리 작업)를 참고한다.

<br>

### 6. 타임아웃 — withTimeout과 TimeoutCancellationException

| **함수**               | **시간 초과 시**                                 | **쓰는 경우**                     |
| ---------------------- | ------------------------------------------------ | --------------------------------- |
| **withTimeout**        | `TimeoutCancellationException`을 던짐            | 초과를 예외로 다루고 싶을 때      |
| **withTimeoutOrNull**  | 예외 없이 `null`을 반환                          | 초과를 값(`null`)으로 처리할 때   |

`TimeoutCancellationException`은 `CancellationException`의 하위 타입이다. `withTimeout`을 잡지 않아도 **부모는 취소되지 않고**, 그 코루틴이 취소로 조용히 끝난다. 공식 문서도 `coroutineScope { launch { withTimeout(...) } }`가 정상 종료하는 예를 든다. 타임아웃이 부모까지 실패시켜야 하면 `withTimeoutOrNull(...) ?: error("Timed out!")`처럼 **직접 일반 예외로 바꾼다**.

`withTimeout`은 블록을 취소할 뿐이라 **블록이 취소에 협조해야** 멈춘다. 취소 확인이 없는 CPU 루프나 블로킹 호출은 시간이 지나도 계속 실행된다(unit02 4-1 참고).

<br>

### 7. 예외 처리 전략 선택 기준

| **상황**                                       | **권장 도구**                                | **이유**                                       |
| ---------------------------------------------- | -------------------------------------------- | ---------------------------------------------- |
| 특정 suspend 호출 하나의 실패를 복구           | 본문 안 `try/catch`                          | 가장 좁은 범위에서 처리, 취소 예외는 재전파    |
| 병렬 작업 중 하나라도 실패하면 전체 실패       | `coroutineScope` + `async`                   | **기본 전파 규칙**이 원하는 동작과 일치        |
| 병렬 작업을 **독립적으로** 실패시키고 싶음     | `supervisorScope` + `async` + 개별 `try`     | 실패 격리, 부분 결과 수집 가능                 |
| 오래 사는 컴포넌트 스코프                      | `SupervisorJob` + `CoroutineExceptionHandler` | 하나의 실패로 스코프가 죽지 않고 예외는 로깅됨 |
| 시간 제한                                      | `withTimeout` / `withTimeoutOrNull`          | 타임아웃도 취소로 처리, 블록이 협조해야 멈춤   |
| 취소 뒤 suspend 정리                           | `finally` + `withContext(NonCancellable)`    | 취소 상태를 무시하고 정리 완료, 시간 상한 필수 |

여러 자식이 동시에 실패하면 첫 예외가 대표가 되고 나머지는 `suppressed`에 붙으므로, 로그에서 `e.suppressed`를 함께 확인한다.

<br>

### 8. 정리 — 면접·실무 체크포인트

- 예외는 **자식 → 부모 → 형제 취소** 순으로 전파되고, `async`도 일반 부모 아래에서는 await 전에 부모를 취소한다
- `SupervisorJob`·`supervisorScope`는 **자식 → 부모 방향만** 막으며, `launch(SupervisorJob())`은 계층을 바꾸는 실수다
- `CoroutineExceptionHandler`는 **루트 코루틴 또는 `supervisorScope` 안에서 직접 launch한 코루틴**에서만 동작하는 복구 불가능한 최종 처리자다
- `CancellationException`은 정상 종료 신호라 삼키지 않고 재전파하며, 취소 뒤 suspend 정리는 `NonCancellable` + `withTimeout`으로 감싼다
- `withTimeout`은 `TimeoutCancellationException`, `withTimeoutOrNull`은 `null`이며, 취소에 협조하지 않는 블록은 멈추지 않는다
- Job 계층과 취소의 기초는 **unit02**, Flow의 `catch` 연산자와 예외 투명성은 **unit04(Flow)**를 참고한다
