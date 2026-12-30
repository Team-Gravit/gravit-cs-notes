## 상태 프로퍼티 래퍼

SwiftUI 뷰는 매 갱신마다 새로 생성되는 값이므로(unit01 참고), 유지돼야 할 상태는 **프로퍼티 래퍼(Property Wrapper)**를 통해 프레임워크 저장소에 맡기고 뷰는 이를 참조만 한다. `@State`·`@Binding`·`@ObservedObject`·`@StateObject`·`@Environment`는 각각 **"누가 소유하는가"와 "값 타입인가 참조 타입인가"**로 역할이 갈리며, 이를 잘못 고르면 값이 사라지거나 객체가 재생성되는 버그가 생길 수 있다.

<br>

### 1. 프로퍼티 래퍼가 필요한 이유

- 구조체인 뷰는 `body` 안에서 자기 프로퍼티를 **수정할 수 없다** (`mutating` 불가)
- 뷰 값은 렌더마다 다시 만들어지므로 일반 저장 프로퍼티는 **값이 유지되지 않는다**
- 래퍼는 실제 값을 **뷰 밖(SwiftUI 관리 저장소)**에 두고, 값이 바뀌면 뷰를 무효화해 `body`를 재평가하도록 연결한다

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/mobile-ios/unit02/wrapper-storage.png" width="100%">

왼쪽의 뷰 구조체는 렌더마다 버려지고, 오른쪽 저장소는 뷰의 정체성에 묶여 남는다. 그림에서 **실선(소유)과 점선(참조)**이 갈리는 지점이 이후 모든 선택의 기준이다.

<br>

### 2. 값 타입 상태 — @State와 @Binding

### 2-1. @State: 뷰가 소유하는 지역 상태

- 뷰 **자신만 사용하는 단순 값**(토글 여부, 입력 텍스트, 선택 인덱스)에 사용한다
- 값은 뷰의 **정체성**에 묶여 보존되며, 정체성이 바뀌면 초기화된다
- 외부에서 접근할 이유가 없으므로 관례적으로 `private`으로 선언한다

```swift
struct LoginForm: View {
    @State private var email = ""
    @State private var isAgreed = false

    var body: some View {
        Form {
            TextField("이메일", text: $email)      // $email → Binding<String>
            AgreementRow(isAgreed: $isAgreed)      // 자식에게 쓰기 권한을 넘김
            Button("로그인") { /* ... */ }
                .disabled(email.isEmpty || !isAgreed)
        }
    }
}
```

<br>

### 2-2. @Binding: 소유하지 않고 읽고 쓰는 참조

- 부모의 `@State`(또는 다른 바인딩)를 **소유 없이 읽고 쓰는** 통로다. `$` 접두사로 `Binding<T>`를 얻는다
- 자식이 값을 바꾸면 **부모의 원본이 바뀌고**, 부모가 재평가되면서 자식도 갱신된다 (단일 진실 공급원)

```swift
struct AgreementRow: View {
    @Binding var isAgreed: Bool          // 소유하지 않음, 초기값 없음

    var body: some View {
        Toggle("약관에 동의합니다", isOn: $isAgreed)
    }
}
```

> 💡 값을 "읽기만" 하는 자식에게는 `@Binding`이 아니라 **일반 `let` 프로퍼티**로 넘긴다. 바인딩은 "자식이 부모 상태를 바꿔야 할 때"만 쓰는 것이 데이터 흐름을 읽기 쉽게 만든다. 이 원칙이 SwiftUI의 **단방향 데이터 흐름**이다.

<br>

### 2-3. 값 타입 상태를 여러 곳이 공유할 때

구조체는 전달할 때 **복사**된다(lang-swift unit01 참고). 그래서 `let`이나 인자로 넘긴 구조체를 자식이 고쳐도 부모 원본은 그대로이고, 두 화면이 각자 복사본을 들고 있으면 둘을 맞출 방법이 없다. 공유가 필요하면 복사 대신 **같은 원본을 가리키게** 만들어야 한다.

| **상황** | **방법** | **이유** |
| --- | --- | --- |
| 부모-자식이 같은 값을 읽고 씀 | **@Binding** | 복사본이 아니라 부모 저장소를 가리킴 |
| 떨어진 여러 화면이 같은 데이터를 봄 | **참조 타입 객체** (3절) | 인스턴스 하나를 모두가 공유 |

<br>

### 3. 참조 타입 상태 — ObservableObject 계열

상태 모델을 구조체로 둘지 클래스로 둘지는 **"복사돼도 되는가"**로 가른다.

| **질문** | **struct + @State** | **class + @StateObject** |
| --- | --- | --- |
| **복사하면** | 독립된 사본이 생김 | 같은 인스턴스를 공유 |
| **쓰는 곳** | 이 뷰 하나 | 여러 뷰·화면이 같은 데이터를 봄 |
| **담는 것** | 토글·입력값 같은 UI 상태 | 네트워크·저장소 호출, 비동기 작업을 가진 모델 |

뒤쪽에 해당하는 **모델·뷰모델**은 `ObservableObject` 프로토콜을 채택한 클래스로 만든다. (iOS 17+ `@Observable`은 unit03 참고)

<br>

### 3-1. @Published가 바뀌면 뷰가 갱신되는 과정

`@Published` 프로퍼티는 값이 바뀌기 **직전**에 객체의 `objectWillChange`를 발행한다. 이 객체를 `@StateObject`·`@ObservedObject`·`@EnvironmentObject`로 쥔 뷰를 SwiftUI가 구독하고 있다가, 알림이 오면 해당 뷰를 무효화한다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/mobile-ios/unit02/published-update-order.png" width="100%">

그림에서 **알림(①②)이 값 저장(③)보다 먼저** 간다는 점을 본다. 알림 시점에는 옛 값이 남아 있고, SwiftUI는 뷰를 무효화한 뒤 나중에 다시 그린다. 아래 예제의 `CartViewModel`은 `@Published var items`와 `isLoading`을 가진 뷰모델이다.

<br>

### 3-2. @StateObject vs @ObservedObject — 소유권이 갈림

| **항목**          | **@StateObject** (iOS 14+)                     | **@ObservedObject**                              |
| ----------------- | ---------------------------------------------- | ------------------------------------------------ |
| **소유자**        | **이 뷰** — SwiftUI가 생성·보관                | **외부** — 부모나 DI 컨테이너가 생성해 넘김      |
| **생성 시점**     | 저장소가 만들어질 때 **한 번**                 | 직접 만들지 않고 외부에서 받음                   |
| **재평가 시 유지** | 유지됨 (정체성이 바뀌면 새로 생성)             | 넘겨받은 인스턴스를 그대로 사용                  |
| **사용 위치**     | 객체를 처음 만드는 뷰 (화면 루트 등)           | 객체를 전달받는 하위 뷰                          |

```swift
// 안티패턴: 부모가 재평가되면 CartViewModel이 새로 생성되어 items가 사라질 수 있음
struct CartScreen: View {
    @ObservedObject var vm = CartViewModel()   // 뷰 값이 만들어질 때 새 객체가 생길 수 있음
    var body: some View { CartList(vm: vm) }
}
```

```swift
// 개선: 처음 만드는 곳은 @StateObject, 전달받는 곳은 @ObservedObject
struct CartScreen: View {
    @StateObject private var vm = CartViewModel()   // 정체성 수명 동안 한 번만 생성
    var body: some View { CartList(vm: vm) }
}

struct CartList: View {
    @ObservedObject var vm: CartViewModel           // 소유하지 않고 구독만
    var body: some View {
        List(vm.items) { Text($0.name) }
    }
}
```

공식 문서가 보장하는 것은 `@StateObject`의 초기화 식이 컨테이너 수명 동안 처음 한 번만 실행된다는 점이며, `@ObservedObject`에는 그런 보장이 없다. 부모가 재평가돼 `CartScreen` 구조체가 다시 만들어질 때 값을 따라가며 이 차이를 동작으로 설명하면 다음과 같다.

| **단계** | **@ObservedObject로 생성** | **@StateObject로 생성** |
| --- | --- | --- |
| **① 첫 렌더 후 로드 완료** | vm#1, items = [사과, 우유] | vm#1, items = [사과, 우유] |
| **② 부모 재평가로 뷰 재생성** | 초기값 식이 다시 실행되면 vm#2 생성, items = [] | 식은 실행되지 않고 저장소의 vm#1 유지 |
| **③ 화면** | 빈 목록 | 목록 유지 |

> ⚠️ "탭을 바꿨다 오니 목록이 사라졌다", "타이핑할 때마다 네트워크 요청이 다시 나간다"는 `@ObservedObject var vm = X()`에서 나타날 수 있는 증상이다. 객체를 **만드는** 곳은 `@StateObject`, **받는** 곳만 `@ObservedObject`다.

<br>

### 3-3. 프로퍼티 하나만 바뀌어도 관찰하는 뷰는 모두 갱신된다

`ObservableObject`의 알림 단위는 프로퍼티가 아니라 **객체**다. 뷰가 그 프로퍼티를 읽는지와 무관하게, 객체의 `@Published` 중 하나라도 바뀌면 그 객체를 관찰하는 모든 뷰가 재평가된다. 줄이는 방법과 프로퍼티 단위 추적은 unit03을 참고한다.

<br>

### 3-4. 백그라운드 스레드에서 @Published를 바꾸면

UI를 갱신하는 상태는 메인 스레드에서 바꿔야 한다. 백그라운드에서 `@Published`를 대입하면 Xcode에 *"Publishing changes from background threads is not allowed"* 런타임 경고가 뜬다. 해결은 **대입이 메인에서 일어나게 보장**하는 것이다. 뷰모델 클래스를 `@MainActor`로 격리하는 방법은 lang-swift unit07을, Combine 파이프라인의 `receive(on:)`은 unit09를 참고한다.

<br>

### 4. @EnvironmentObject: 뷰 트리를 타고 내려오는 공유 객체

- 여러 계층 아래의 뷰가 같은 객체를 써야 할 때, 매 단계마다 인자로 넘기는 대신 상위에서 `.environmentObject(_:)`로 주입하고 하위에서 `@EnvironmentObject`로 꺼낸다
- 객체는 **타입으로 조회**한다. 상위 뷰에서 반드시 `.environmentObject(_:)`로 주입해야 하며, 누락은 **컴파일 시점에 잡히지 않는다**

```swift
@main
struct ShopApp: App {
    @StateObject private var session = UserSession()
    var body: some Scene {
        WindowGroup {
            RootView().environmentObject(session)
        }
    }
}

struct ProfileBadge: View {
    @EnvironmentObject var session: UserSession    // 타입으로 조회
    var body: some View { Text(session.user.name) }
}
```

<br>

### 4-1. 남용하면 생기는 문제와 명시적 주입과의 비교

`ProfileBadge`의 선언만 봐서는 `UserSession`이 필요하다는 사실이 **생성자에 드러나지 않는다**. 이 암묵적 의존성이 문제의 뿌리다. 또한 환경 객체가 바뀌면 이를 꺼낸 뷰가 모두 무효화되므로, 객체를 크게 만들어 여기저기 꽂을수록 3-3의 재평가 범위도 넓어진다.

| **기준** | **명시적 전달** (`@ObservedObject`·init 인자) | **@EnvironmentObject** |
| --- | --- | --- |
| **의존성** | 시그니처에 드러남 | 숨겨짐 |
| **주입 누락** | 컴파일 오류 | 컴파일 시점에 잡히지 않음 |
| **재사용·테스트** | 인자만 넣으면 됨 | 뷰마다 주입 필요 |
| **적합한 경우** | 1~2단계 아래 | 세션·설정처럼 앱 곳곳이 쓰는 값 |

<br>

### 4-2. 프리뷰·테스트에서 주입 누락 막기

환경 객체를 꺼내는 뷰는 **프리뷰나 테스트 호스트에도 같은 모디파이어로 목 객체를 주입**해야 한다. 앱 루트에서 주입했더라도 프리뷰는 그 루트를 거치지 않기 때문이다.

```swift
#Preview {
    ProfileBadge()
        .environmentObject(UserSession.sample)   // 프리뷰 전용 목 객체
}
```

뷰모델 자체의 테스트는 SwiftUI가 필요 없다. 의존성을 `init` 인자로 받게 해 두면 가짜 구현을 넣어 호출하면 된다.

<br>

### 5. @Environment: 시스템·커스텀 환경값

`@Environment`는 주로 **키 경로(KeyPath)로 식별되는 값**을 뷰 트리에서 읽는다. 다크 모드, 동적 타입, `dismiss` 같은 시스템 값이 대표적이며, 커스텀 키도 정의할 수 있다.

```swift
struct DetailView: View {
    @Environment(\.dismiss) private var dismiss
    @Environment(\.colorScheme) private var scheme

    var body: some View {
        Button(scheme == .dark ? "닫기(다크)" : "닫기") { dismiss() }
    }
}
```

- 환경값은 **상위에서 하위로만** 흐르며, `.environment(\.key, value)`로 하위 트리 전체에 덮어쓸 수 있다
- iOS 17+에서는 `@Observable` 객체도 `@Environment(Type.self)`로 주입·조회한다 (unit03 참고)

<br>

### 6. 선택 기준 요약

| **상황**                                        | **래퍼**                | **이유**                                    |
| ----------------------------------------------- | ----------------------- | ------------------------------------------- |
| 뷰 내부에서만 쓰는 단순 값                      | **@State**              | 값 타입, 뷰가 소유                          |
| 부모 상태를 자식이 **수정**해야 함              | **@Binding**            | 소유 없이 읽고 쓰기, 단일 진실 공급원 유지  |
| 자식이 값을 **읽기만** 함                       | 일반 `let`              | 바인딩 불필요, 흐름 단순화                  |
| 참조 객체를 **이 뷰에서 처음 생성**             | **@StateObject**        | 정체성 수명 동안 한 번만 생성               |
| 참조 객체를 **외부에서 받아** 구독              | **@ObservedObject**     | 소유하지 않음, 재생성 방지                  |
| 깊은 하위 뷰 여러 곳에서 같은 객체 공유         | **@EnvironmentObject**  | 프로퍼티 드릴링 제거                        |
| 다크 모드·dismiss 등 시스템/환경 값             | **@Environment**        | 키 경로 기반 조회                           |

> 💡 판단 순서는 **① 복사돼도 되는가(값 타입인가 참조 타입인가) → ② 이 뷰가 소유하는가 전달받는가 → ③ 몇 단계나 내려가는가**다. 이 세 질문에 답하면 래퍼가 하나로 결정된다.

<br>

### 7. 흔한 실수 모음

| **실수** | **증상** | **해결** |
| --- | --- | --- |
| **`@State`에 일반 클래스 인스턴스를 담기** | 프로퍼티를 바꿔도 화면이 안 바뀜 (`@State`는 값이 교체될 때만 감지) | `ObservableObject` + `@StateObject`. iOS 17+ `@Observable`이면 `@State`가 정답 |
| **`@Binding`에 초기값 주기** | `@Binding var isOn: Bool = false`처럼 일반 값을 주면 컴파일 오류 | 외부에서 주입. 고정값이 필요하면 `Binding.constant(_:)` (값이 바뀌지 않는 고정 바인딩. 문서는 프리뷰에서 유용하다고 예시함) |
| **`@ObservedObject`를 `init`·초기값으로 생성** | 뷰가 다시 만들어질 때 객체가 새로 생겨 상태가 사라질 수 있음 | `@StateObject`로 바꾸거나 외부에서 생성해 넘김 |
| **`@EnvironmentObject` 주입 누락** | 프리뷰·테스트에서 주입이 빠져도 컴파일 시점에는 드러나지 않음 | 4-2처럼 목 객체 주입 |
| **뷰모델에 UI 상태까지 몰아넣기** | 토글 하나에도 객체 구독 뷰 전체 재평가 | UI 상태는 `@State`, 뷰모델은 도메인 상태만 |
