## Observation 프레임워크

**Observation**은 iOS 17(Swift 5.9)에서 도입된 관찰 프레임워크로, `@Observable` 매크로 하나로 클래스의 프로퍼티 변화를 추적한다. 기존 `ObservableObject`·`@Published` 조합이 **객체 단위**로 뷰를 갱신했던 것과 달리 **실제로 읽은 프로퍼티 단위**로 갱신하므로 불필요한 `body` 재평가가 줄고, 프로퍼티 래퍼 구성도 단순해진다.

<br>

### 1. 기존 방식의 한계 — ObservableObject

`ObservableObject`는 Combine 기반이다. `@Published` 프로퍼티가 바뀌면 `objectWillChange` 퍼블리셔가 발행되고, 이 객체를 구독하는 **모든 뷰의 body가 재평가**된다.

```swift
final class ProfileViewModel: ObservableObject {
    @Published var name = ""
    @Published var draftMemo = ""      // 타이핑마다 발행
}
// Text(vm.name)만 읽는 뷰도 draftMemo가 바뀌면 재평가된다
```

- 뷰가 어떤 프로퍼티를 읽었는지와 무관하게 **객체 전체가 갱신 단위**다
- `@Published`를 붙인 프로퍼티만 감지된다. `@Published`는 저장 프로퍼티용 래퍼라 계산 프로퍼티 자체는 발행 대상이 아니고, 내부 `@Published` 값이 바뀔 때 객체 단위 알림에 얹혀 갱신될 뿐이다
- 내부 `ObservableObject`의 변경은 바깥 객체의 `objectWillChange`로 전달되지 않는다
- 래퍼가 `@StateObject`·`@ObservedObject`·`@EnvironmentObject`로 나뉘어 소유권 실수가 잦다 (unit02 참고)

<br>

### 2. @Observable의 동작 원리

`@Observable`은 Swift 매크로다. 컴파일 시점에 클래스를 확장해 **모든 저장 프로퍼티의 접근자에 추적 코드를 삽입**한다. `@ObservationIgnored`를 붙인 프로퍼티만 제외된다.

```swift
import Observation

@Observable
final class ProfileViewModel {
    var name = ""
    var draftMemo = ""
    @ObservationIgnored var cache: [String: Data] = [:]   // 추적 제외
}
```

매크로가 만드는 코드를 개념적으로 펼치면 다음과 같다. 실제 확장은 `Observable` 채택을 별도 `extension`으로 붙이고, 레지스트라는 `@ObservationIgnored private let _$observationRegistrar`로 둔다.

```swift
// 매크로 확장 결과(개념)
extension ProfileViewModel: Observable {}

final class ProfileViewModel {
    private let _$observationRegistrar = ObservationRegistrar()
    private var _name = ""
    var name: String {
        get {
            _$observationRegistrar.access(self, keyPath: \.name)
            return _name
        }
        set {                          // 값 비교는 3절 참고
            _$observationRegistrar.withMutation(of: self, keyPath: \.name) {
                _name = newValue
            }
        }
    }
}
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/mobile-ios/unit03/observation-tracking.png" width="100%">

그림에서 ②(읽기가 의존을 등록)와 ③·④(쓰기는 등록된 키만 알림)를 비교해 보자.

- **읽기(access)**가 의존성을 등록하고, **쓰기(withMutation)**가 등록된 관찰자에게 알린다
- `@Published` 같은 표시가 필요 없고, 계산 프로퍼티는 내부에서 읽는 저장 프로퍼티를 통해 자동 추적된다
- SwiftUI 밖에서는 `withObservationTracking(_:onChange:)`로 같은 메커니즘을 직접 쓸 수 있다

> 💡 `withObservationTracking`의 `onChange`는 추적한 프로퍼티가 **처음 바뀔 때 한 번만**, 값이 저장되기 전(willSet 시점)에 호출되고 추적이 해제된다. 계속 관찰하려면 `onChange` 안에서 다시 등록해야 하고, `onChange` 시점에는 새 값이 아직 저장되지 않았으므로 새 값은 `onChange`가 끝난 뒤(예: 비동기로 미룬 재등록에서) 읽는다. 이 특성을 모르면 "첫 변경만 감지된다"는 버그로 보인다.

<br>

### 3. 같은 값을 다시 대입하면

Swift 6.1까지의 setter는 비교 없이 `withMutation`을 불러 같은 값에도 알린다. Swift 6.2부터 매크로가 만드는 setter는 먼저 `shouldNotifyObservers(old, new)`로 값을 비교하고, 같으면 값만 저장한 채 알림 없이 끝난다. (Swift 컴파일러 저장소의 `@Observable` 매크로 구현 기준)

| **프로퍼티 타입**           | **비교 방식**  | **같은 값 대입 시**       |
| --------------------------- | -------------- | ------------------------- |
| **Equatable** (String, Int…) | `!=`           | **알림 없음**             |
| **클래스 참조** (AnyObject) | `!==` (동일성) | 같은 인스턴스면 알림 없음 |
| **그 외** (Equatable 아님)  | 비교 없음      | **항상 알림**             |

- 배열 요소 수정·`append`처럼 **제자리 변경(`_modify`)** 은 값을 비교하지 않고 항상 알린다. 컨테이너 변경을 매번 비교하면 O(1) 연산이 O(N)이 되기 때문이다
- 비교가 없는 타입에서 불필요한 갱신을 막으려면 대입 전에 직접 비교한다

```swift
func select(_ new: Filter) {            // Filter는 Equatable이 아님
    guard new.id != filter.id else { return }
    filter = new
}
```

<br>

### 4. 갱신 범위 비교 — 객체 단위 vs 프로퍼티 단위

| **항목**           | **ObservableObject + @Published**              | **@Observable** (iOS 17+)                      |
| ------------------ | ---------------------------------------------- | ---------------------------------------------- |
| **기반**           | Combine (`objectWillChange`)                   | Observation 프레임워크 (매크로 + 레지스트라)   |
| **갱신 단위**      | **객체** — 어느 프로퍼티든 바뀌면 전체 구독 뷰 | **프로퍼티** — body가 읽은 것만                |
| **중첩 객체**      | 내부 객체의 변경이 바깥 `objectWillChange`로 전달되지 않음 | 내부 객체도 `@Observable`이면 읽은 경로만 추적 |
| **계산 프로퍼티**  | 자체로는 발행 대상이 아님 (`@Published`는 저장 프로퍼티용) | 내부에서 읽는 저장 프로퍼티를 통해 자동 추적 |
| **최소 버전**      | iOS 13                                         | iOS 17                                         |

<br>

### 5. SwiftUI에서의 사용 — 래퍼 대응 관계

| **역할**                      | **ObservableObject 시절**                        | **@Observable**                                   |
| ----------------------------- | ------------------------------------------------ | ------------------------------------------------- |
| 이 뷰가 **소유·생성**         | `@StateObject`                                   | **`@State`**                                      |
| 외부에서 받아 **읽기만**      | `@ObservedObject`                                | **일반 프로퍼티** (`let vm: VM`)                  |
| 외부에서 받아 **바인딩 필요** | `@ObservedObject` + `$vm.x`                      | **`@Bindable var vm`** + `$vm.x`                  |
| 뷰 트리로 **주입**            | `.environmentObject(obj)` / `@EnvironmentObject` | `.environment(obj)` / **`@Environment(VM.self)`** |

```swift
struct ProfileScreen: View {
    @State private var vm = ProfileViewModel()   // 소유: @State
    var body: some View {
        MemoEditor(vm: vm)                       // 일반 프로퍼티로 전달
            .environment(vm)                     // 하위 트리 주입
    }
}

struct MemoEditor: View {
    @Bindable var vm: ProfileViewModel           // $vm.draftMemo 사용
    var body: some View { TextEditor(text: $vm.draftMemo) }
}
```

> ⚠️ `@Observable` 객체를 `@State`가 아닌 **일반 프로퍼티에 담아 뷰 안에서 생성**하면(`let vm = VM()`), 뷰 값이 재생성될 때마다 객체가 새로 만들어진다. 이 실수는 `@ObservedObject var vm = X()`와 같은 실수다 (unit02 참고). 생성하는 곳은 반드시 `@State`, 전달받는 곳은 일반 프로퍼티다.

<br>

### 6. 모델 설계 — struct와 class, 행 단위 갱신

`@Observable`은 class에만 쓸 수 있다. 설계상 이렇게 이해할 수 있다. 값 타입은 복사될 때마다 별개의 값이 되어, 여러 뷰가 함께 의존을 등록할 "같은 객체"가 없기 때문이다. 그래서 모델을 struct로 둘지 class로 둘지는 설계 선택이 된다.

| **구분**          | **struct 모델**                        | **@Observable class**                    |
| ----------------- | -------------------------------------- | ---------------------------------------- |
| **의미론**        | 복사 — 대입하면 독립된 스냅샷          | 참조 — 같은 인스턴스를 여러 곳이 공유    |
| **프로퍼티 수정** | 소유한 컨테이너의 변경으로 기록        | 그 프로퍼티만 알림                       |
| **위험**          | 복사본끼리 동기화되지 않음             | 어디서든 변경 가능 — `@MainActor` 격리 필요 |
| **어울리는 곳**   | 서버 응답 DTO, 편집 전 스냅샷, 불변 값 | 화면 상태, 식별성과 수명이 있는 엔티티   |

<br>

### 6-1. 리스트 행 단위로 갱신 범위 좁히기

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/mobile-ios/unit03/row-update-scope.png" width="100%">

①에서는 `items[1].title`을 고쳐도 배열이 바뀐 것으로 기록되어 `items`를 읽는 목록 뷰가 다시 평가될 수 있다. ②처럼 하려면 **요소를 class로 만들고, 행 뷰를 분리해 요소 객체를 넘기며, `title`을 행의 body 안에서 읽어야** 한다.

```swift
@Observable
final class TodoItem: Identifiable {
    let id = UUID()
    var title: String
    init(title: String) { self.title = title }
}

@Observable
final class TodoListModel {
    var items: [TodoItem] = []        // 추가·삭제만 이 프로퍼티의 변경
}

struct TodoRow: View {
    let item: TodoItem                // 읽기만 하므로 일반 프로퍼티
    var body: some View {
        Text(item.title)              // 이 행만 title에 의존
    }
}
```

- 목록 뷰는 `ForEach(model.items) { TodoRow(item: $0) }`로 행에 객체만 건넨다
- `model.items.append(x)` 같은 추가·삭제는 `items` 프로퍼티 자체의 변경이므로 추적된다. `items`를 읽는 목록 뷰만 다시 평가되고, 기존 행은 각자 읽은 `title`에만 의존한다
- 트레이드오프: 요소가 참조 타입이라 복사본이 없고, 변경 이력·되돌리기를 값 비교로 할 수 없다. 모든 행이 한 객체를 공유하므로 변경 지점도 추적해야 한다
- 행 뷰가 struct 값을 받으면 부모가 재평가될 때 행도 새 값으로 다시 만들어진다 (unit01 참고)

<br>

### 7. 흔한 함정

**body 밖에서 읽은 값**: 의존성은 **body 평가 중에 읽은 프로퍼티**에만 등록된다. `onAppear`나 버튼 액션 안에서만 읽은 프로퍼티는 뷰를 갱신시키지 않는다. body에서 읽지 않은 값이 바뀌었는데 화면이 안 바뀐다면 버그가 아니라 **의도된 동작**이다.

**스레드**: `@Observable`은 프로퍼티 값에 대한 스레드 안전성을 보장하지 않는다. UI에 바인딩되는 모델은 `@MainActor @Observable final class FeedViewModel`처럼 메인 액터로 격리해 백그라운드 대입을 막는다.

<br>

### 8. 불필요한 body 재평가 찾기

먼저 body 코드에서 의심 프로퍼티를 이 뷰의 body가 읽는지 점검하고, 갱신 빈도와 원인은 Instruments의 SwiftUI 템플릿으로 확인한다.

- 원인 그래프의 엣지는 변경된 프로퍼티를 **하나만** 보여 주므로, 수정 후 다시 기록해 같은 뷰가 다른 프로퍼티 때문에 갱신되는지 확인한다
- 흔한 원인: 객체의 다른 프로퍼티 변경에도 갱신되는 `ObservableObject` (→ `@Observable`로 이전), 상위 뷰 body에서 여러 값을 몰아 읽는 구조 (unit01 참고)

<br>

### 9. UIKit과 Observation

UIKit에서는 버전마다 자동으로 되는 범위가 다르다.

| **버전**    | **자동 추적**                      | **해야 할 일**                                                      |
| ----------- | ---------------------------------- | ------------------------------------------------------------------- |
| **iOS 26+** | `updateProperties()`·`layoutSubviews()` 등 | 갱신 메서드 안에서 `@Observable` 프로퍼티를 읽기만 하면 된다 |
| **iOS 18**  | 기본 꺼짐                          | Info.plist에 `UIObservationTrackingEnabled`=true, `viewWillLayoutSubviews()`에서 읽기 |
| **iOS 17**  | Apple 문서는 iOS 18부터의 자동 경로만 설명 | 한 가지 방법: `withObservationTracking`으로 직접 등록·재등록·UI 갱신 |

- `updateProperties()`는 텍스트·색상처럼 **레이아웃에 영향 없는 속성** 갱신용이고, 트레이트 갱신 뒤 `layoutSubviews()`보다 먼저 실행된다. 바뀐 프로퍼티가 없으면 UIKit이 호출을 건너뛸 수 있다
- 추적된 프로퍼티가 바뀌면 해당 뷰가 무효화되어 갱신 메서드가 다시 실행되므로 `setNeedsLayout()`을 수동 호출할 필요가 없다
- 셀은 `configurationUpdateHandler` 안에서 읽은 프로퍼티도 추적된다

```swift
final class ProfileCell: UITableViewCell {
    var vm: ProfileViewModel?
    override func updateProperties() {      // iOS 26+
        super.updateProperties()
        textLabel?.text = vm?.name          // name이 바뀌면 자동 재호출
    }
}
```

iOS 17에서는 한 가지 방법으로 직접 구현할 수 있다. `onChange`가 willSet 시점에 한 번만 불리므로, 비동기로 미룬 재등록에서 다시 등록하며 새 값을 읽는다.

```swift
func observe() {
    withObservationTracking {
        nameLabel.text = vm.name            // 읽은 프로퍼티가 추적됨
    } onChange: { [weak self] in
        DispatchQueue.main.async { self?.observe() }   // 재등록 + 갱신
    }
}
```

<br>

### 10. 변화를 스트림으로 받기 — Observations와 Combine

Swift 6.2(SE-0475)는 `Observations`를 추가했다. `@Observable` 프로퍼티 변화를 **AsyncSequence**로 받는다.

```swift
let names = Observations { vm.name }
for await name in names {              // 첫 반복에서 현재 값을 받는다
    print(name)
}
```

`withObservationTracking`은 신호만 주고 한 번 호출 후 해제되므로 다시 읽고 재등록해야 하지만, `Observations`는 `for await`로 값을 받는다. 같은 isolation의 다음 suspension까지 변경을 묶어 중간 값은 생략될 수 있다. 대입마다 값을 발행하고 `debounce`·`combineLatest` 같은 연산자 체인이 필요하면 Combine을 쓴다 (unit09 참고).

<br>

### 11. 마이그레이션 체크리스트

- 5절의 대응표대로 `ObservableObject`·`@Published`를 지우고 `@Observable`을 붙인다. `objectWillChange`를 직접 구독하던 코드는 `withObservationTracking`이나 `Observations`로 바꾼다
- 신규 프로젝트(iOS 17+)는 `@Observable`을 기본으로 한다. 배포 최소 버전이 iOS 16 이하이면 두 방식이 섞이므로 모델 계층의 표준을 먼저 정한다
- 뷰 정체성과 재평가 원리는 unit01, 기존 래퍼의 소유권 규칙은 unit02, Combine 기반 바인딩은 unit09를 참고한다
