## Combine과 데이터 바인딩

검색창에 `abc`를 치면 `a`, `ab`, `abc`로 요청이 3번 나간다. 콜백으로 풀면 타이머, 이전 요청 취소, 중복 제거, 응답 순서 뒤바뀜(`ab` 응답이 `abc` 응답보다 늦게 와서 덮어쓰는 문제)을 변수로 직접 관리해야 한다. delegate나 `NotificationCenter`는 값을 하나씩 받을 뿐 조합하는 도구가 없다. **Combine**은 iOS 13에 도입된 Apple의 선언형 반응형 프레임워크로, 시간에 따라 오는 값의 흐름을 **Publisher → Operator → Subscriber** 파이프라인으로 선언해 이 문제를 푼다. `ObservableObject`·`@Published`도 Combine 위에 있어(unit03 참고) SwiftUI 데이터 바인딩의 내부 원리이기도 하다.

<br>

### 1. 세 가지 구성 요소

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/mobile-ios/unit09/pipeline-subscription.png" width="100%">

그림에서 값은 아래로 흐르지만, **수요(Demand)는 Subscription을 따라 위로** 올라간다. 이 방향이 2절의 핵심이다.

| **구성 요소**  | **역할**                                       | **대표 타입**                                                               |
| -------------- | ---------------------------------------------- | --------------------------------------------------------------------------- |
| **Publisher**  | 값(`Output`)과 완료/에러(`Failure`)를 **발행** | `Just`, `Future`, `PassthroughSubject`, `CurrentValueSubject`, `@Published` |
| **Operator**   | 값을 변환·필터·결합해 **새 Publisher** 반환    | `map`, `filter`, `debounce`, `combineLatest`, `flatMap`, `catch`            |
| **Subscriber** | 값을 **소비**하고 수요를 요청                  | `sink`, `assign(to:on:)`                                                    |

- `Output`과 `Failure`가 **타입으로 고정**된다. 에러가 없으면 `Failure == Never`
- `dataTaskPublisher` 같은 Cold Publisher는 구독 전까지 아무것도 하지 않는다(**지연 실행**, 6절). 단, `Future`는 만들자마자 클로저를 실행한다. `sink`·`assign`이 붙는 순간 구독이 시작되고 요청이 나간다
- 구독 결과 `AnyCancellable`을 **보관하지 않으면 즉시 해제**되어 파이프라인이 사라진다

<br>

### 2. 구독 생명주기와 수요(Demand)

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/mobile-ios/unit09/subscribe-handshake.png" width="100%">

- Subscription이 있는 이유는 ②다. Subscriber가 **요청한 수요만큼만** Publisher가 값을 내보낸다(백프레셔). `sink`는 `.unlimited`를 요청하므로 실무에서 수요를 직접 다룰 일은 드물다
- 종료는 ⑤(`finished`/`failure`) 또는 소비자가 먼저 `cancel()`하는 두 경로다. 종료 후에는 값이 더 오지 않는다
- `AnyCancellable`은 **`deinit` 시 자동 `cancel()`**한다. 뷰모델이 해제되면 `cancellables`도 해제되어 구독이 정리된다

> ⚠️ **오해: "`sink` 안에서 `self.value`를 읽으면 새 값이다."** `@Published`의 `$value`는 **`willSet` 시점**에 발행하므로 `self.value`는 아직 **이전 값**이다. 클로저 매개변수로 받은 값을 써야 한다. `objectWillChange`가 "will"인 이유도 같다(unit02 참고).

<br>

### 3. 연산자로 흐름 만들기 — 디바운스 검색

```swift
protocol SearchAPI { func search(_ q: String) -> AnyPublisher<[Item], Error> }

final class SearchViewModel: ObservableObject {
    @Published var query = ""
    @Published private(set) var results: [Item] = []

    init(api: SearchAPI) {
        $query
            .debounce(for: .milliseconds(300), scheduler: DispatchQueue.main)
            .removeDuplicates()
            .filter { $0.count >= 2 }
            .map { api.search($0).replaceError(with: []) }   // Publisher<Publisher<[Item], Never>, Never>
            .switchToLatest()                                  // 최신 요청만 유지
            .receive(on: DispatchQueue.main)
            .assign(to: &$results)                             // iOS 14+, cancellable 불필요
    }
}
```

`api.search`는 `Failure == Error`이므로 `replaceError(with:)`로 안쪽 Failure를 `Never`로 맞춰야 바깥 스트림(`$query`, `Never`)과 `switchToLatest`로 이어진다. 이 시나리오를 시간순으로 따라가 보자.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/mobile-ios/unit09/debounce-switch-trace.png" width="100%">

- `debounce`는 마지막 입력 후 300ms 동안 새 값이 없을 때만 통과시킨다. 200ms에 `abc`를 마지막으로 쳤으니 500ms에 `abc` 하나만 나가고 `a`·`ab`는 버려진다
- `abc` 응답이 오기 전(1000ms)에 `abcd`가 통과하면 `switchToLatest`가 `abc` 구독을 **취소**한다. 오래된 응답이 새 결과를 덮어쓰는 일이 없다

| **연산자**         | **들어오는 값마다**                           | **적합한 상황**                          |
| ------------------ | --------------------------------------------- | ---------------------------------------- |
| **`flatMap`**      | 새 Publisher를 구독, **이전 것도 계속 유지**  | 항목별 상세 조회처럼 **모두 필요한** 요청 |
| **`switchToLatest`** | 새 Publisher가 오면 **이전 구독을 취소**    | 자동완성처럼 **최신만 의미 있는** 요청   |

`flatMap(maxPublishers:)`의 인자는 **동시에 구독할 Publisher 수의 상한**이다. 타입이 `Subscribers.Demand`라서 `.max(3)`처럼 쓰며, 값이 몰릴 때 요청이 한꺼번에 열려 서버와 메모리에 부하가 쏠리는 것을 제한하려고 둔다.

> 💡 같은 로직을 async/await로 쓰면 디바운스 타이머와 이전 `Task` 취소를 직접 관리해야 한다. "시간 조건 + 중복 제거 + 이전 요청 취소"를 조합으로 선언하는 것이 Combine이 가장 잘하는 일이다.

<br>

### 4. 여러 Publisher 조합

A가 `1, 2`, B가 `10`, A가 `3`, B가 `20` 순서로 발행한다고 하자.

| **연산자**          | **내보내는 시점**                                           | **결과**                  |
| ------------------- | ----------------------------------------------------------- | ------------------------- |
| **`combineLatest`** | 한쪽에 새 값이 올 때마다 **양쪽 최신 값**의 튜플            | `(2,10)` `(3,10)` `(3,20)` |
| **`zip`**           | 양쪽이 짝이 맞을 때만, **오래된 값부터 1:1**로 묶음         | `(1,10)` `(2,20)`         |
| **`merge`**         | **도착 순서대로** 그대로 전달 (`Output`·`Failure`가 같아야) | `1` `2` `10` `3` `20`     |

로그인 폼(이메일·비밀번호 유효성으로 버튼 활성화)에는 **`combineLatest`**가 맞다. 어느 쪽이 바뀌어도 **양쪽 최신 값으로 다시 판정**해야 하기 때문이다. `zip`은 짝을 기다리므로 이메일만 고치는 동안 갱신되지 않고, `merge`는 두 값을 함께 보지 못한다.

**초기값 문제**: Apple 문서대로 `combineLatest`는 **모든 upstream이 최소 한 번 발행하기 전에는 아무것도 내보내지 않는다.** 한쪽이 영영 발행하지 않으면 출력도 완료도 없다. 로그인 폼에서 이메일만 입력하고 비밀번호 필드는 아직 이벤트가 없으면 버튼 판정이 아예 실행되지 않는다. 해결은 **초기값을 가진 Publisher**(`CurrentValueSubject`, `@Published`)를 쓰거나 `prepend("")`로 시작 값을 붙이는 것이다.

<br>

### 5. 에러 전파와 retry

에러가 나면 `completion(.failure)`가 **다운스트림으로 전달되고 파이프라인이 종료**된다. 이후에는 값이 오지 않으므로, UI 스트림은 에러를 **값으로 바꿔 살려야** 한다. 이때 `catch`·`replaceError`를 바깥 스트림에 붙이면 대체 값을 내보낸 뒤 원래 스트림은 끝난다. 입력처럼 계속돼야 하는 스트림은 3절 검색 예제처럼 `flatMap`·`switchToLatest`의 **안쪽 Publisher**에서 처리해 바깥이 끊기지 않게 한다.

| **연산자**          | **하는 일**                                     | **용도**                             |
| ------------------- | ----------------------------------------------- | ------------------------------------ |
| **`mapError`**      | `Failure` 타입만 변환                           | `URLError` → 앱 전용 에러            |
| **`catch`**         | 실패 시 **다른 Publisher로 교체**               | 캐시 값으로 대체                     |
| **`replaceError`**  | 실패를 값 하나로 바꾸고 `Failure`를 `Never`로   | UI 스트림에서 에러 제거              |
| **`retry(n)`**      | upstream을 **다시 구독**, n번 초과하면 실패 전달 | 일시적 연결 실패                     |

```swift
URLSession.shared.dataTaskPublisher(for: request)
    .retry(2)                                        // 연결 실패(URLError)만 재구독
    .tryMap { out -> Data in                         // HTTP 상태 코드는 URLError가 아니므로 직접 검사
        guard let http = out.response as? HTTPURLResponse, (200..<300).contains(http.statusCode)
        else { throw APIError.badStatus }            // retry 뒤에서 던졌으므로 재시도되지 않음
        return out.data
    }
    .decode(type: [Item].self, decoder: JSONDecoder())
    .mapError { APIError($0) }
    .eraseToAnyPublisher()
```

`retry`는 **자기 upstream의 실패에만** 반응한다. 4xx·디코딩 실패처럼 다시 해도 같은 결과인 에러는 `retry` **뒤쪽** 연산자에서 만들면 재시도 대상에서 빠진다. `retry`를 무작정 쓰면 위험이 세 가지다.

- **간격 인자가 없다.** 실패 즉시 다시 구독하므로 서버가 장애일 때 요청이 몰린다. 간격·백오프는 `catch` 안에서 `delay`를 건 Publisher로 다시 요청하는 식으로 직접 구성하고, 서버가 `Retry-After`를 주면 그 값을 따른다
- **재구독은 요청 재전송이다.** 결제 같은 비멱등 POST는 중복 처리될 수 있어 재시도하지 않는다
- **횟수 상한이 필수다.** 상한 없이 재시도하면 사용자에게 실패를 알릴 시점이 사라진다

<br>

### 6. 구독 공유 — Cold와 Hot

| **구분** | **동작**                                         | **예**                                     |
| -------- | ------------------------------------------------ | ------------------------------------------ |
| **Cold** | **구독할 때마다** upstream 작업을 처음부터 실행  | `dataTaskPublisher`                        |
| **Hot**  | 구독과 무관하게 값을 내보내고, 구독자는 이후 값만 | `PassthroughSubject`                       |

같은 Cold Publisher를 두 곳에서 구독하면 **작업이 구독자 수만큼 반복**된다. 네트워크라면 요청이 중복되고, 응답이 서로 다를 수도 있다. Apple 문서의 `share()` 예제도 `share()` 없이는 구독자 1이 난수 3개를, 구독자 2가 **다른** 난수 3개를 받는다고 설명한다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/mobile-ios/unit09/share-late-subscriber.png" width="100%">

- **`share()`**는 upstream 하나를 여러 구독자가 나눠 쓰게 한다. 문서상 `Multicast`와 `PassthroughSubject`에 암묵적 `autoconnect()`를 합친 것과 같고, 구조체가 아니라 **클래스**라 참조 의미론을 가진다. `PassthroughSubject`는 값을 보관하지 않으므로 **늦게 구독한 쪽은 그 이후 값만** 받는다고 볼 수 있다
- **`multicast`**는 어떤 Subject로 나눌지, 언제 `connect()`할지를 직접 정한다. 모든 구독자가 준비된 뒤 한꺼번에 시작하고 싶을 때 쓴다
- 늦게 온 구독자에게도 **최신 값**이 필요하면 `share()`가 아니라 `CurrentValueSubject`나 `@Published`에 상태로 보관한다

<br>

### 7. Scheduler — 어디서 실행할 것인가

`Scheduler`는 "코드가 언제·어느 스레드에서 실행되는가"를 추상화한 프로토콜이다. `DispatchQueue`, `RunLoop`, `OperationQueue`, `ImmediateScheduler`가 `Scheduler`를 채택한다.

| **연산자**           | **영향 범위**                                             | **용도**                      |
| -------------------- | --------------------------------------------------------- | ----------------------------- |
| **`subscribe(on:)`** | **업스트림**의 구독·수요 요청·취소가 실행될 곳 | 무거운 발행 작업을 백그라운드로 |
| **`receive(on:)`**   | **이후 다운스트림**의 값·완료가 전달될 곳                 | UI 갱신 전 메인으로 복귀      |
| **시간 연산자 인자** | `debounce`·`throttle`·`delay`·`timeout`의 타이머가 도는 곳 | 타이머 스케줄러 지정          |

```swift
Just(url)                                                    // request를 받는 즉시 발행
    .subscribe(on: DispatchQueue.global(qos: .userInitiated))  // 수요 요청이 백그라운드에서 → Just의 발행도 거기서
    .map { decodeThumbnail(at: $0) }                         // 위 발행의 스레드에서 실행
    .receive(on: DispatchQueue.main)                         // 여기부터 메인
    .sink { [weak self] image in self?.imageView.image = image }
    .store(in: &cancellables)
```

`subscribe(on:)`은 호출 지점 위쪽(업스트림)으로 가는 구독·요청·취소의 실행 컨텍스트를 바꾼다. 반면 `receive(on:)`은 **호출 지점 이후** 다운스트림의 값·완료 전달 컨텍스트를 바꾼다. 여러 번 쓰면 각 호출이 다음 `receive(on:)` 전까지의 구간을 정한다고 볼 수 있다.

> ⚠️ **오해: "`subscribe(on:)`을 어디에 두든 이후 모든 연산자가 그 스레드에서 돈다."** Apple 문서에 따르면 `subscribe(on:)`은 **구독·취소·수요 요청**의 실행 컨텍스트를 바꾼다. 값이 어느 스레드로 전달될지는 `subscribe(on:)`이 보장하지 않는다. 위 `Just`는 요청을 받는 즉시 발행하므로 값도 그 스레드에서 나오지만, 자체 큐에서 발행하는 Publisher는 값이 그 큐에서 온다. 값이 어느 스레드에서 오든 UI 갱신 앞에는 `receive(on:)`을 둔다.

`URLSession`은 `delegateQueue`가 `nil`이면 세션이 만든 **별도 직렬 큐**에서 delegate·completion handler 콜백을 실행한다. 그래서 `dataTaskPublisher`의 값도 메인 스레드라는 보장이 없고, UI를 갱신하기 전에는 `receive(on: .main)`을 둔다.

> ⚠️ `RunLoop.main`과 `DispatchQueue.main`은 다르다. `RunLoop.main` 스케줄러는 **스크롤 등 UI 트래킹 모드 중에는 이벤트를 전달하지 않아** 스크롤이 끝날 때까지 갱신이 지연된다. UI 바인딩에는 `DispatchQueue.main`을 쓴다.

<br>

### 8. 데이터 바인딩 패턴

| **구분**           | **`PassthroughSubject`**      | **`CurrentValueSubject`**           |
| ------------------ | ----------------------------- | ----------------------------------- |
| **값 보관**        | 하지 않음                     | **현재 값 보관** (`value`)          |
| **구독 직후**      | 이후 값부터                   | **마지막 값을 즉시 전달**           |
| **선택 기준**      | **이벤트** (버튼 탭, 화면 이동 신호) | **상태** (입력값, 로딩 여부)    |

SwiftUI에서는 `@Published` + `Binding`(unit02 참고)이 이 역할을 대신하므로 Subject를 직접 다루는 일은 UIKit + MVVM에서 주로 생긴다.

```swift
final class LoginViewModel {
    private let email = CurrentValueSubject<String, Never>("")      // 초기값 → combineLatest가 바로 동작
    private let password = CurrentValueSubject<String, Never>("")
    @Published private(set) var isSubmitEnabled = false

    init() {
        Publishers.CombineLatest(email, password)
            .map { email, pw in email.contains("@") && pw.count >= 8 }
            .removeDuplicates()
            .assign(to: &$isSubmitEnabled)
    }
    func emailChanged(_ v: String) { email.send(v) }
    func passwordChanged(_ v: String) { password.send(v) }
}

// 뷰 컨트롤러
viewModel.$isSubmitEnabled
    .receive(on: DispatchQueue.main)
    .assign(to: \.isEnabled, on: submitButton)    // 대상(submitButton)을 강하게 참조
    .store(in: &cancellables)
```

**Subject 남용의 단점**: Subject를 `public`으로 열면 **누구나 `send`로 값을 쓸 수 있어** 캡슐화가 깨진다. 값을 바꾸는 곳이 여러 군데로 흩어져 변경 출처를 추적하기 어렵고, 외부에서 `send(completion:)`을 호출해 스트림을 끝내 버릴 수도 있다. 위 코드처럼 Subject는 `private`으로 두고 메서드나 `eraseToAnyPublisher()`로 읽기·쓰기 경로를 나눠 노출한다.

**메모리 함정**: `assign(to:on:)`은 **대상 객체를 강하게 참조**한다. `self`를 대상으로 쓰고 `cancellables`를 `self`가 보관하면 순환 참조가 생기므로 `assign(to: &$published)`나 `sink { [weak self] ... }`를 쓴다. `sink` 클로저에서 `self`를 강하게 캡처하고 `cancellables`를 `self`가 보관해도 같은 순환이 생기므로 `[weak self]`를 쓴다.

<br>

### 9. async/await와의 선택

Combine과 Swift 5.5+ async/await는 역할이 겹치는 부분이 많다. async/await는 Swift 5.5 언어 기능으로 기본 지원은 iOS 15+이고, Xcode 13.2부터 Swift 동시성 런타임이 **iOS 13까지 백포트**된다. "한 번 요청하고 한 번 응답받는" 작업을 동기 코드처럼 쓰게 하므로, 겹쳐 보여도 **모델이 다르다**.

| **항목**           | **Combine**                                      | **async/await**                                     |
| ------------------ | ------------------------------------------------ | --------------------------------------------------- |
| **모델**           | **여러 값**이 시간에 따라 흐르는 스트림          | **하나의 값**을 기다리는 호출 (`AsyncSequence`로 스트림도 가능) |
| **에러 처리**      | `Failure` 타입, `catch`·`retry`                  | `throws`·`do/catch`                                 |
| **취소**           | `AnyCancellable.cancel()`                        | `Task.cancel()` + 협력적 취소 확인                  |
| **결합·시간 연산** | `combineLatest`·`debounce` 등 **풍부**           | 직접 구현 (AsyncAlgorithms 패키지로 보완)           |

```swift
// 단발 요청에 Combine: 보관·취소·에러 매핑이 장황
func loadProfile() {
    api.profilePublisher().receive(on: DispatchQueue.main)
        .sink(receiveCompletion: { [weak self] c in if case .failure(let e) = c { self?.error = e } },
              receiveValue: { [weak self] p in self?.profile = p })
        .store(in: &cancellables)
}

// 단발 요청은 async/await: 순차적이고 에러가 자연스럽다
@MainActor
func loadProfile() async {
    do { profile = try await api.fetchProfile() } catch { self.error = error }
}
```

- 두 세계는 연결된다: `publisher.values`(iOS 15+)로 Publisher를 `AsyncSequence`로 소비하고, `Future { promise in Task { ... } }`로 async 함수를 Publisher로 감쌀 수 있다
- 모델 관찰은 Combine 없이도 된다. iOS 17+ `@Observable`(unit03 참고)은 `ObservableObject`가 `objectWillChange` Publisher를 쓰는 것과 달리 Observation 프레임워크로 변경을 추적하고, Swift 6.2의 `Observations`(iOS 26+)는 `@Observable` 모델의 변경을 `AsyncSequence`로 준다. 다만 디바운스·결합 같은 스트림 연산은 여전히 Combine의 몫이다

> 💡 **"값이 여러 번, 시간 조건과 결합이 필요하면 Combine, 요청-응답 한 번이면 async/await."** 네트워크·저장소 계층은 async/await로, UI 입력 스트림(디바운스·결합)에만 Combine을 두는 절충이 흔하다.

<br>

### 10. 면접·실무 체크포인트

| **질문**                                    | **핵심 답변**                                                                  |
| ------------------------------------------- | ------------------------------------------------------------------------------ |
| **Subscription이 왜 있는가?**               | Subscriber가 **요청한 수요만큼만** 값이 흐르게 하는 백프레셔 통로, 취소 통로     |
| **`subscribe(on:)`과 `receive(on:)`의 차이?** | 전자는 **upstream의 구독·수요·취소**, 후자는 **이후 다운스트림**의 전달 스케줄러 |
| **`share()`는 언제, 늦게 구독하면?**        | Cold 요청이 구독자 수만큼 반복될 때. 늦은 구독자는 **이후 값만** 받는 것으로 봄           |
| **`combineLatest` vs `zip` vs `merge`?**    | 양쪽 최신값 튜플 / 짝 맞춤 / 도착 순서. 첫 값은 **모두 발행해야** 나옴          |
| **`flatMap` vs `switchToLatest`?**          | 이전 구독 **유지** vs **취소**. `maxPublishers`는 동시 구독 수 상한             |
| **`retry`의 위험은?**                       | 간격 없는 즉시 재구독, 비멱등 요청 중복, 상한 없는 반복                         |
| **Combine 대신 async/await를 택하는 기준?** | 단발 요청·순차 로직은 async/await, 다중 값·시간 연산·결합은 Combine             |

상태 래퍼와의 관계는 unit02, Observation과의 관계는 unit03을 참고할 것.
