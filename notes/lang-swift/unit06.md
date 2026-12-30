## Swift Concurrency

**Swift Concurrency**는 Swift 5.5에서 도입된 언어 수준의 동시성 모델이다. 콜백 대신 **`async`/`await`**로 비동기 코드를 순차 코드처럼 쓰고, **`Task`**와 **구조적 동시성(Structured Concurrency)**으로 작업의 수명·취소·오류를 트리 구조로 관리한다. GCD가 남긴 콜백 지옥과 스레드 폭발 문제를 컴파일러가 이해하는 규칙으로 대체한 것이 핵심이다.

<br>

### 1. 왜 GCD·콜백만으로는 부족한가

| **항목**             | **GCD (DispatchQueue)**                                | **Swift Concurrency**                                |
| -------------------- | ------------------------------------------------------ | ---------------------------------------------------- |
| **비동기 표현**      | 콜백 클로저                                            | **`async`/`await`** — 순차적 흐름                    |
| **오류 전파**        | 콜백 인자로 수동 전달 (누락 가능)                      | **`throws`로 자동 전파** (unit08 참고)               |
| **취소**             | 큐 자체에는 없음. `DispatchWorkItem`만 제한적          | **협력적 취소**가 작업 트리를 따라 전파              |
| **스레드 관리**      | 작업이 블로킹되면 스레드를 더 만듦 → **스레드 폭발**   | 코어 수만큼의 **협력적 스레드 풀**, 블로킹 없이 중단 |
| **데이터 경합 검출** | 런타임 도구(TSan)에 의존                               | **컴파일 타임** 검사 (Swift 6, unit07 참고)          |

`DispatchWorkItem.cancel()`은 아직 시작하지 않은 항목이 실행되지 않게만 한다. 이미 실행을 시작한 항목에는 영향이 없다(Apple 문서).

```swift
// 콜백 중첩: 오류를 단계마다 수동 전달, 취소 불가, 콜백이 어느 스레드에서 오는지 불명확
func loadProfile(done: @escaping (Result<Profile, Error>) -> Void) {
    fetchUser { r in
        switch r {
        case .failure(let e): done(.failure(e))
        case .success(let user):
            fetchAvatar(user.avatarURL) { r2 in
                switch r2 {
                case .failure(let e): done(.failure(e))
                case .success(let img):
                    done(.success(Profile(user: user, avatar: img)))
                }
            }
        }
    }
}

// async/await: 순차 코드처럼 읽히고, 오류는 throws로 전파
func loadProfile() async throws -> Profile {
    let user = try await fetchUser()
    let image = try await fetchAvatar(user.avatarURL)
    return Profile(user: user, avatar: image)
}
```

> 💡 GCD의 `sync`·세마포어로 스레드를 **블로킹**하는 것과 `await`로 **중단(suspend)**하는 것은 완전히 다르다. `await`는 스레드를 반납해 다른 작업이 쓰게 하고, 결과가 준비되면 이어서 실행한다. "await는 스레드를 점유하지 않는다"가 면접의 핵심 문장이다.

<br>

### 2. async/await의 동작 원리

`async` 함수는 **중단 지점(suspension point)**을 가질 수 있는 함수다. 호출할 때 반드시 `await`를 붙여 "여기서 중단될 수 있음"을 표시해야 한다.

| **단계**        | **일어나는 일**                                                                              |
| --------------- | -------------------------------------------------------------------------------------------- |
| **① 중단**      | `await`에서 실제로 중단되면 지역 변수 등 함수 상태를 힙의 **비동기 프레임**에 저장한다                |
| **② 반납**      | 스레드를 풀에 돌려줘 다른 작업이 쓴다                                                        |
| **③ 재개**      | 결과가 준비되면 풀의 스레드에서 이어 실행한다. 이전과 **같은 스레드라는 보장이 없다**. `@MainActor` 코드는 메인 스레드에서 재개된다 |

단계는 Apple WWDC21 "Swift concurrency: Behind the scenes"에서 설명한다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-swift/unit06/await-suspend.png" width="100%">

**기존 콜백 API 연결하기** — `withCheckedContinuation` 계열로 콜백을 `async`로 감싼다. 콜백은 반드시 **정확히 한 번** `resume`을 호출해야 하며, `Checked` 버전은 위반 시 런타임에 경고·크래시로 알려 준다.

```swift
func fetchLegacy() async throws -> Data {
    try await withCheckedThrowingContinuation { cont in
        legacyFetch { data, error in
            if let error { cont.resume(throwing: error) }
            else { cont.resume(returning: data!) }
        }
    }
}
```

> ⚠️ 동기 함수 안에서는 `await`를 쓸 수 없다. 동기 세계에서 비동기 세계로 들어가는 문은 **`Task { }`**다. 반대로 비동기 결과를 세마포어로 동기적으로 기다리는 코드는 협력적 스레드 풀을 멈출 수 있다(5-1 참고).

<br>

### 3. Task — 비동기 작업의 단위

`Task`는 비동기 코드가 실행되는 **단위**이자 취소·우선순위·로컬 값을 담는 컨텍스트다. 둘 다 **비구조적(unstructured)** 작업이라 만든 스코프와 수명이 묶이지 않는다.

| **항목**                  | **`Task { }`**                                              | **`Task.detached { }`**                 |
| ------------------------- | ----------------------------------------------------------- | --------------------------------------- |
| **액터 격리 상속**        | **상속함** — `@MainActor` 안에서 만들면 메인 액터에서 실행  | 상속하지 않음                           |
| **우선순위·로컬 값 상속** | **상속함**                                                  | 상속하지 않음 (명시 필요)               |
| **구조적 취소 전파**      | 대상 아님 — 자식 작업이 아니므로 핸들로 직접 취소           | 대상 아님 — 부모가 없음, 핸들로 직접 취소 |
| **용도**                  | 동기 컨텍스트(버튼 탭 등)에서 비동기 진입                   | 현재 컨텍스트와 무관한 작업 (드묾)      |

상속 규칙은 SE-0304에 있다. `Task { }`는 현재 작업의 우선순위와 액터 실행 컨텍스트를 이어받고, detached 작업은 부모가 없어서 어느 것도 받지 않는다. SE-0304는 취소가 구조적 동시성을 따라 아래의 **자식 작업**으로 전파된다고 설명하며, 위(부모)로는 전파되지 않는다. 자식이 아닌 비구조적 작업은 핸들(`Task<Success, Failure>`)을 보관해 `task.cancel()`로 직접 취소해야 한다.

SwiftUI의 `.task {}`나 UIKit에서 뷰가 사라질 때 취소하는 패턴처럼, **누군가는 반드시 취소를 책임**져야 누수와 낭비가 없다. 다음은 입력할 때마다 이전 검색을 취소하는 디바운스다.

```swift
final class SearchViewModel {
    private var searchTask: Task<Void, Never>?

    func search(_ query: String) {
        searchTask?.cancel()               // 이전 검색 취소
        searchTask = Task { [weak self] in
            // sleep이 throw해도 try?가 삼키므로 직접 확인
            try? await Task.sleep(for: .milliseconds(300))
            guard !Task.isCancelled, let self else { return }
            await self.update(await self.api.search(query))
        }
    }
}
```

| **시각 (ms)** | **일어나는 일**                         | **결과**                                  |
| ------------- | --------------------------------------- | ----------------------------------------- |
| 0             | `search("a")` → Task1 시작              | 300ms 대기 중                             |
| 100           | `search("ab")` → Task1 취소, Task2 시작 | Task1: sleep 중단 → `isCancelled`로 종료  |
| 200           | `search("abc")` → Task2 취소, Task3 시작 | Task2도 같은 방식으로 종료               |
| 500           | Task3의 sleep 종료                      | `api.search("abc")` **1회**               |

`isCancelled` 확인이 없으면 Task1·Task2도 sleep 이후 API를 호출해 총 3번 요청한다.

<br>

### 3-1. 협력적 취소(Cooperative Cancellation)

`cancel()`은 작업을 강제로 멈추지 않고 **취소 플래그만 세운다**. 작업 코드가 직접 확인해 멈춰야 한다.

| **확인 방법**                      | **동작**                                                         |
| ---------------------------------- | ---------------------------------------------------------------- |
| **`Task.isCancelled`**             | Bool로 확인. 정리 후 직접 `return`                               |
| **`try Task.checkCancellation()`** | 취소됐으면 `CancellationError`를 던짐                            |
| **취소를 아는 표준 API**           | `Task.sleep`·`URLSession` async API는 취소되면 오류를 던짐       |
| **`withTaskCancellationHandler`**  | 취소 시점에 실행할 정리 작업을 등록                              |

긴 루프에서는 주기적으로 취소를 확인하는 지점을 넣고, 취소 시 정리 작업은 `withTaskCancellationHandler`에 등록한다.

`async`/`await` 자체는 Xcode 13.2부터 iOS 13까지 백포트되어 쓸 수 있다(배포 대상 OS에 따라 다름). `Task.sleep(for:)`와 `Clock` API는 **iOS 16+**다(Apple 문서). 더 낮은 OS를 지원하면 `Task.sleep(nanoseconds:)`를 쓴다. `Task`·`TaskPriority`·`AsyncStream` 같은 기본 동시성 타입은 **iOS 13+**로 표기돼 있다(Apple 문서).

> ⚠️ 취소를 확인하지 않는 `Task`는 `cancel()`을 호출해도 끝까지 실행된다. "취소했으니 멈췄겠지"는 가장 흔한 오해다.

<br>

### 3-2. 우선순위와 priority inversion

`TaskPriority`에는 `high`·`medium`·`low`·`userInitiated`·`utility`·`background`가 있다. 우선순위가 실제 스케줄링에 어떻게 반영되는지는 **executor 구현이 정한다**(Apple 문서). 자식 작업은 부모의 우선순위를 상속하고, `Task { }`도 현재 우선순위를 이어받는다. `Task.detached`는 상속하지 않는다.

낮은 우선순위 작업이 높은 우선순위 작업을 막는 **priority inversion**은 런타임이 우선순위를 **일시 상승(escalation)**시켜 완화한다. 액터에서 낮은 작업이 실행 중일 때 더 높은 작업이 큐에 들어오면 실행 중인 작업이 올라가고, 높은 작업이 다른 `Task`의 `value`를 기다리면 그 Task가 올라간다(Apple 문서).

실무에서는 UI 입력에서 시작한 `Task`가 우선순위를 그대로 상속하게 두고, 사전 로딩·동기화처럼 **일부러 늦춰도 되는 작업**만 `Task(priority: .utility)` 등으로 낮춘다.

<br>

### 4. 구조적 동시성(Structured Concurrency)

구조적 동시성은 **자식 작업이 부모 스코프를 벗어나 살아남을 수 없다**는 규칙이다. 함수가 반환될 때 모든 자식은 완료·취소되어 있고, 자식의 오류는 부모로, 부모의 취소는 자식으로 전파된다. 작업 트리가 코드 블록 구조와 일치해 추론이 쉬워진다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-swift/unit06/structured-tree.png" width="100%">

| **도구**         | **자식 수**                | **결과 수집**                                |
| ---------------- | -------------------------- | -------------------------------------------- |
| **`async let`**  | 컴파일 시점에 고정         | `await`에서 변수별로 받음                    |
| **`TaskGroup`**  | 런타임에 결정              | `for await`로 **완료 순서대로** 받음         |

<br>

### 4-1. async let — 고정 개수 병렬

```swift
func loadDashboard() async throws -> Dashboard {
    async let user    = fetchUser()     // 즉시 자식 작업 시작
    async let notices = fetchNotices()  // 동시에 시작
    async let banner  = fetchBanner()
    return try await Dashboard(
        user: user, notices: notices, banner: banner)
}
```

선언 시점에 자식 작업이 시작되고, `await`에서 결과를 모은다. `await`에서 받은 오류가 함수 밖으로 던져지면 아직 끝나지 않은 나머지는 **자동 취소**된다.

<br>

### 4-2. TaskGroup — 동적 개수 병렬

```swift
func downloadAll(_ urls: [URL]) async throws -> [URL: Data] {
    try await withThrowingTaskGroup(of: (URL, Data).self) { group in
        for url in urls {
            group.addTask { (url, try await download(url)) }
        }
        var result: [URL: Data] = [:]
        for try await (url, data) in group {  // 완료 순서대로
            result[url] = data
        }
        return result                         // 도달 = 모든 자식 완료
    }
}
```

결과는 완료 순으로 도착하므로 순서가 필요하면 인덱스나 키를 함께 반환한다. 하나가 throw하면 `for try await`가 그 오류를 받아 그룹 밖으로 던지고, 이때 나머지 자식이 취소된다. 개별 실패를 허용하려면 자식 안에서 오류를 잡아 `Result`로 반환한다(unit08 참고).

> 💡 `Task {}`를 반복문에서 여러 개 만들지 않고 TaskGroup을 쓰는 이유는 **수명과 취소 보장**이다. 비구조적 `Task` 여러 개는 부모가 취소돼도 살아남고 오류가 사라진다. `async let`·`TaskGroup`을 기본으로 쓰고, `Task {}`는 동기 → 비동기 진입점에서만 쓴다.

<br>

### 5. 코드는 어디서 실행되나 — 격리와 executor

GCD는 코드가 **큐를 골라** 실행 위치를 정한다(`queue.async`). Swift Concurrency는 큐 대신 **격리(isolation)**가 실행 위치를 정하고, 실제 스레드는 런타임이 정한다.

| **코드**                                          | **실행되는 곳**                                                     |
| ------------------------------------------------- | ------------------------------------------------------------------- |
| **`@MainActor` 격리 코드**                        | 메인 스레드. 풀과 별개라 풀에서 넘어올 때 컨텍스트 전환이 든다      |
| **다른 `actor` 격리 코드**                        | 그 액터의 직렬 실행. 한 시점에 작업 하나만 활성(unit07 참고)        |
| **`Task { }`**                                    | 만든 곳의 액터 컨텍스트를 상속. 격리가 없으면 전역 협력 풀          |
| **`Task.detached`, 격리 없는 `async` 함수(5.7~)** | 전역 협력 풀                                                        |

메인 스레드가 풀의 스레드와 **별개**라서(WWDC21), 메인 액터와 다른 액터 사이를 오가는 호출마다 컨텍스트 전환이 든다. 반복문 안에서 오가면 이 비용이 쌓이고, 컨텍스트 전환에 쓰는 시간이 크다면 메인 액터 작업을 배열 단위로 묶어 호출하라고 세션이 권한다.

`await` 전후로 **같은 스레드라는 보장이 없으므로**, 스레드 identity에 의존하는 코드(스레드 로컬, 스레드 단위 락)는 쓰지 않는다.

**기본값의 변화** — Swift 5.7(SE-0338) 이후 격리되지 않은(`nonisolated`) `async` 함수는 호출자의 액터가 아니라 **전역 협력 풀**에서 실행된다. 그래서 UI 갱신은 `@MainActor`로 격리해야 한다(unit07 참고). Swift 6.2의 SE-0461은 업커밍 기능 플래그 `NonisolatedNonsendingByDefault`를 **켠 모듈**에서 이 기본값을 뒤집는다. 격리 없는 `async` 함수가 **호출자의 액터에서 이어서 실행**되고(`nonisolated(nonsending)`), 풀에서 실행하려면 `@concurrent`를 명시한다. 플래그를 켜지 않은 모듈은 5.7 동작 그대로다.

<br>

### 5-1. 협력적 스레드 풀과 블로킹

런타임은 **CPU 코어 수만큼만** 스레드를 만든다(WWDC21). GCD는 작업이 블로킹되면 스레드를 더 만들어 진행을 보장하지만, Swift Concurrency는 **스레드가 블로킹되지 않고 항상 진행한다는 계약**을 전제로 스레드를 늘리지 않는다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-swift/unit06/pool-blocking.png" width="100%">

| **블로킹 종류**                | **안전 여부**                                                     |
| ------------------------------ | ----------------------------------------------------------------- |
| **세마포어·조건 변수 대기**    | **위험** — 의존 관계를 런타임에 숨겨 스레드가 영원히 막힐 수 있음 |
| **짧고 명확한 임계 구역의 락** | 허용 — 진행 계약을 깨지 않지만 올바른 사용은 개발자 책임          |
| **`Thread.sleep`**             | 스레드 하나를 그 시간 동안 점유 → 대신 `Task.sleep` 사용          |

동기 함수가 `semaphore.wait()`로 어떤 `Task`의 결과를 기다리는데 그 `Task`를 돌릴 스레드가 풀에 남아 있지 않으면 서로를 기다리며 멈춘다. 이런 코드가 코어 수만큼 동시에 생기면 앱 전체의 비동기 작업이 멈출 수 있다. WWDC21 세션은 이런 안전하지 않은 블로킹을 잡도록 디버그용 환경 변수를 Xcode 스킴의 Run 인자에 설정해 테스트하라고 안내한다.

<br>

### 6. AsyncSequence와 AsyncStream

`AsyncSequence`는 **`for await`로 값을 하나씩 비동기로 받는** 시퀀스다. 다음 값이 아직 없으면 `await`에서 중단한 채 기다린다(TaskGroup 수집의 `for try await`도 같은 문법이다).

| **타입**                | **값이 오는 방식**                                          | **쓰는 곳**                                       |
| ----------------------- | ----------------------------------------------------------- | ------------------------------------------------- |
| **`Sequence`**          | 이미 있는 값을 동기로 `next()` 호출                         | 배열·범위 등 메모리에 있는 값                     |
| **`AsyncSequence`**     | 소비자가 `await next()`로 **당겨 옴(pull)**                 | 시간에 걸쳐 도착하는 값                           |
| **Combine `Publisher`** | 발행자가 구독자에게 **밀어 줌(push)**, `Demand`로 개수 요청 | `@Published` 바인딩 등 (mobile-ios unit09 참고)   |

`AsyncStream`은 콜백·delegate 기반 이벤트를 `AsyncSequence`로 바꾸는 도구다. 클로저가 받은 **continuation**으로 값을 넣는다.

```swift
let stream = AsyncStream<Location> { cont in
    manager.onUpdate = { cont.yield($0) }     // 값을 스트림에 넣음
    manager.onStop   = { cont.finish() }      // 루프를 정상 종료
    cont.onTermination = { @Sendable _ in     // finish 또는 취소 시
        manager.stopUpdating()                // 원본 해제
    }
    manager.startUpdating()
}
for await loc in stream { show(loc) }
```

| **API**             | **역할**                                                                         |
| ------------------- | -------------------------------------------------------------------------------- |
| **`yield(_:)`**     | 값을 넣어 `for await`를 깨움. 기다리는 쪽이 없으면 버퍼에 넣으려 시도하고(정책에 따라 버려질 수 있음), 호출은 즉시 반환 |
| **`finish()`**      | `next()`가 `nil`을 반환하게 해 루프를 끝냄                                       |
| **`onTermination`** | 스트림이 끝날 때(정상 종료 또는 소비자 취소) 호출됨. 리소스 정리용               |

`yield`는 `YieldResult`를 반환하지만 `@discardableResult`라서 무시해도 경고가 없다. 반환값으로 yield의 성공·실패를 확인할 수 있다.

**소비자가 느릴 때** — 기본 버퍼는 제한이 없어(`Int.max`) 값이 계속 쌓인다. `bufferingPolicy`로 **오래된 값 N개 유지**(`.bufferingOldest`)나 **최신 값 N개 유지**(`.bufferingNewest`)를 고르면 넘치는 값이 버려진다. 위치·센서처럼 최신값만 의미 있으면 `.bufferingNewest(1)`이 맞다.

**Continuation 보관** — `AsyncStream.Continuation`은 일반 continuation과 달리 **escape할 수 있어** 프로퍼티에 저장해 두고 나중에 `yield`할 수 있다. `AsyncStream.makeStream(of:bufferingPolicy:)`로 stream과 continuation을 함께 받는 형태도 쓴다.

**취소** — `for await`를 돌리던 Task가 취소되면 반복이 중단되고 `onTermination`이 호출된다. 구독을 푸는 코드(delegate 해제, observer 제거)는 여기에 둔다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-swift/unit06/stream-cancel.png" width="100%">

> ⚠️ `onTermination`에 정리 코드를 넣지 않으면 루프가 끝난 뒤에도 콜백이 계속 `yield`를 호출하며 원본 리소스가 살아 있다. 에러로 끝나야 하는 스트림은 `AsyncThrowingStream`을 쓴다.

<br>

### 7. 면접·실무 체크포인트

| **질문**                                 | **핵심 답변**                                                                                    |
| ---------------------------------------- | ------------------------------------------------------------------------------------------------ |
| **await는 스레드를 블로킹하나?**         | 아니다. 상태를 저장하고 스레드를 반납한 뒤, 재개 시 다른 스레드에서 이어질 수 있다               |
| **cancel()하면 즉시 멈추나?**            | 아니다. 협력적 취소 — 작업이 `isCancelled`·`checkCancellation`으로 스스로 멈춰야 한다            |
| **스레드 풀에서 블로킹하면?**            | 스레드가 코어 수만큼뿐이고 대체되지 않아, 전부 막히면 재개할 작업이 못 돌아 전체가 멈춘다        |

- Swift Concurrency의 세 축은 **`async`/`await`(중단)**, **`Task`(단위·취소)**, **구조적 동시성(수명 트리)**이다.
- 실무 원칙은 협력적 스레드 풀 위에서 **블로킹 금지**, 취소는 **협력적**, 병렬은 **구조적 도구 우선**이다.

`Task`에 넘기는 클로저가 어떤 값을 캡처할 수 있는지(`Sendable`)와 여러 작업이 같은 상태에 접근할 때의 안전성은 **unit07(actor와 데이터 격리)**에서 이어서 다룬다.
