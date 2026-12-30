## UIKit과 SwiftUI 상호운용

현업 iOS 앱 대부분은 UIKit 코드베이스에 SwiftUI를 점진적으로 도입하거나, SwiftUI 앱 안에서 `WKWebView`·`MKMapView` 같은 UIKit 컴포넌트를 써야 한다. **`UIViewRepresentable`(UIKit → SwiftUI 안으로)**과 **`UIHostingController`(SwiftUI → UIKit 안으로)**가 두 세계를 잇는 다리다. 갱신 주기·소유권·레이아웃 방식이 다른 두 프레임워크가 만나는 경계에서 무슨 일이 일어나는지가 핵심이다.

<br>

### 1. 두 방향의 다리

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/mobile-ios/unit05/two-bridges.png" width="100%">

| **방향**            | **도구**                                                  | **대표 용도**                            |
| ------------------- | --------------------------------------------------------- | ---------------------------------------- |
| **UIKit → SwiftUI** | `UIViewRepresentable`, `UIViewControllerRepresentable`    | 웹뷰·지도·카메라·서드파티 UIKit 컴포넌트 |
| **SwiftUI → UIKit** | `UIHostingController`, `UIHostingConfiguration` (iOS 16+) | 기존 UIKit 앱에 SwiftUI 화면·셀 도입     |

<br>

### 2. UIViewRepresentable — UIKit 뷰를 SwiftUI에 넣기

### 2-1. 생명주기 메서드

| **메서드**                            | **호출 시점**                                   | **할 일**                                    |
| ------------------------------------- | ----------------------------------------------- | -------------------------------------------- |
| **`makeCoordinator()`**               | 가장 먼저, `makeUIView`보다 앞                  | 델리게이트·타깃 액션을 받을 브리지 객체 생성 |
| **`makeUIView(context:)`**            | 뷰가 처음 만들어질 때                           | UIView 생성, 델리게이트 연결, 초기 설정      |
| **`updateUIView(_:context:)`**        | 생성 직후, 이후 SwiftUI가 뷰를 갱신할 때마다    | SwiftUI 상태를 UIView에 반영 (멱등하게)      |
| **`sizeThatFits(_:uiView:context:)`** | 레이아웃 중 여러 번, 제안 크기를 바꿔 가며 (iOS 16+) | 제안 크기에 대한 원하는 크기 반환       |
| **`dismantleUIView(_:coordinator:)`** | 제거 직전 (static)                              | 옵저버 해제, 타이머 중지 등 정리             |

```swift
struct SearchTextField: UIViewRepresentable {
    @Binding var text: String

    func makeCoordinator() -> Coordinator { Coordinator(text: $text) }

    func makeUIView(context: Context) -> UITextField {
        let field = UITextField()
        field.addTarget(context.coordinator,
                        action: #selector(Coordinator.changed(_:)),
                        for: .editingChanged)
        return field
    }

    func updateUIView(_ uiView: UITextField, context: Context) {
        if uiView.text != text { uiView.text = text }  // 같으면 대입 안 함 (커서 튐 방지)
    }

    final class Coordinator: NSObject {
        var text: Binding<String>
        init(text: Binding<String>) { self.text = text }
        @objc func changed(_ sender: UITextField) {
            text.wrappedValue = sender.text ?? ""      // UIKit → SwiftUI
        }
    }
}
```

`UIViewControllerRepresentable`은 뷰 컨트롤러 단위(`UIImagePickerController` 등)를 넣을 때 쓰며, 메서드 이름만 `makeUIViewController`·`updateUIViewController`로 바뀌고 구조는 같다.

<br>

### 2-2. Coordinator와 갱신 방향

- UIKit의 델리게이트·타깃 액션은 참조 타입(`NSObject`)이 받아야 한다. 구조체인 Representable은 받을 수 없어서 `Coordinator` 클래스가 대신 받는다
- `Representable`은 값 타입이라 프로퍼티에 둔 값이 갱신 사이에 유지된다고 기대할 수 없다. 유지할 값은 Representable 프로퍼티가 아니라 `Coordinator`나 `@State`에 둔다
- `Coordinator`는 `makeUIView`보다 먼저 만들어지고, 이후 메서드에 `context.coordinator`로 전달된다
- 데이터는 두 갈래다. **SwiftUI → UIKit**은 `updateUIView`, **UIKit → SwiftUI**는 `Coordinator`가 `Binding`·클로저로 전달한다

> ⚠️ **오해: "`updateUIView`는 처음 한 번만 호출된다"** → 실제로는 처음 한 번만이 아니라 이후 SwiftUI가 뷰를 갱신할 때마다 호출된다(unit01 참고). 매번 무조건 값을 대입하면 `UITextField` 커서가 튀거나 `WKWebView`가 같은 페이지를 다시 로드한다. "달라졌을 때만" 반영하는 멱등한 갱신으로 쓴다.

<br>

### 2-3. 크기는 누가 정하나

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/mobile-ios/unit05/representable-sizing.png" width="100%">

SwiftUI는 부모가 크기를 **제안**하고 자식이 **선택**한다(unit06 참고). SwiftUI가 크기를 제안하면 Representable이 `sizeThatFits`로 크기를 고르며, 반환한 값 중 하나가 실제 크기로 쓰인다. 이 메서드는 한 레이아웃 패스에서 제안 크기를 바꿔 가며 여러 번 불릴 수 있다.

- `nil`을 반환하면 시스템의 기본 크기 알고리즘을 쓴다
- UIKit 쪽 `intrinsicContentSize`는 폭을 입력받지 않고 값 하나만 낸다. 폭에 따라 높이가 달라지는 뷰(여러 줄 레이블)는 폭 제안을 받아 높이를 계산해야 의도대로 나온다
- `center`·`bounds`·`frame`·`transform`은 SwiftUI가 전적으로 제어한다. 직접 설정하면 정의되지 않은 동작이다(Apple 문서). 크기를 바꾸려면 `sizeThatFits`나 SwiftUI 쪽 `.frame`·`.fixedSize`를 쓴다

```swift
func sizeThatFits(_ proposal: ProposedViewSize,
                  uiView: UILabel, context: Context) -> CGSize? {
    guard let width = proposal.width else { return nil }   // 폭 제안이 없으면 기본 알고리즘
    return uiView.sizeThatFits(CGSize(width: width, height: .greatestFiniteMagnitude))
}
```

<br>

### 2-4. 정리 작업과 dismantleUIView

SwiftUI는 뷰를 제거하기 직전에 `dismantleUIView`를 호출해 UIKit 뷰와 Coordinator를 정리할 기회를 준다. 이 메서드는 static이라 인스턴스 값에 접근할 수 없고, UIView와 Coordinator를 인자로 받는다.

| **수단**                 | **호출 시점**                  | **정리에 쓸 수 있나**                       |
| ------------------------ | ------------------------------ | ------------------------------------------- |
| **`dismantleUIView`**    | 뷰가 SwiftUI에서 제거되기 직전 | 가능. 타이머·옵저버·구독을 확실히 끊는 자리 |
| **Coordinator `deinit`** | 마지막 강한 참조가 사라질 때   | 참조가 남아 있으면 영영 오지 않는다         |

`deinit`에 정리를 맡기면 안 되는 이유가 있다. `Timer.scheduledTimer(timeInterval:target:...)`는 타깃(Coordinator)을 invalidate할 때까지 강하게 붙든다. 타이머가 살아 있는 한 Coordinator는 해제되지 않고, `deinit`은 호출되지 않는다.

```swift
static func dismantleUIView(_ uiView: UILabel, coordinator: Coordinator) {
    coordinator.stop()          // timer.invalidate(), NotificationCenter 옵저버 제거
}
```

정리를 빠뜨리면 뷰가 사라진 뒤에도 타이머가 돌고, 화면에 들어올 때마다 옵저버가 하나씩 더 등록되어 같은 이벤트가 중복 처리된다. 해제 여부는 Coordinator의 `deinit`에 로그를 찍어 확인한다.

<br>

### 3. UIHostingController — SwiftUI를 UIKit에 넣기

### 3-1. 붙이는 방법

`UIHostingController<Content: View>`는 SwiftUI 뷰를 루트로 가지는 `UIViewController`다. UIKit 내비게이션에 push하거나, 자식 VC로 추가한 뒤 그 `view`를 서브뷰로 배치한다. 상태를 바꿀 때마다 새 컨트롤러를 만들어 교체하지 말고(화면이 쌓이거나 SwiftUI 상태가 초기화된다), 하나의 HostingController를 두고 `rootView` 또는 관찰 객체(`@Observable`/`ObservableObject`)를 갱신한다.

```swift
final class ProfileContainerVC: UIViewController {
    private let model = ProfileModel()                   // @Observable 또는 ObservableObject
    private lazy var host = UIHostingController(rootView: ProfileView(model: model))

    override func viewDidLoad() {
        super.viewDidLoad()
        addChild(host)                                   // 자식 VC 계약
        view.addSubview(host.view)
        host.view.translatesAutoresizingMaskIntoConstraints = false
        NSLayoutConstraint.activate([
            host.view.topAnchor.constraint(equalTo: view.topAnchor),
            host.view.leadingAnchor.constraint(equalTo: view.leadingAnchor),
            host.view.trailingAnchor.constraint(equalTo: view.trailingAnchor),
            host.view.bottomAnchor.constraint(equalTo: view.bottomAnchor),
        ])
        host.didMove(toParent: self)
    }

    func update(user: User) { model.user = user }        // SwiftUI가 알아서 재평가
}
```

> ⚠️ 컨트롤러와 뷰를 떼어 놓으면 안 된다. 툴바·키보드 단축키·`UIViewControllerRepresentable` 기반 뷰는 UIKit 뷰 컨트롤러 계층과 연결되어 있어야 동작하므로, `addChild` → `addSubview` → `didMove(toParent:)`를 지켜 붙인다(WWDC22 "Use SwiftUI with UIKit"). 이 계약을 어기면 화면 회전·세이프 에어리어·`viewWillAppear` 전달이 깨진다.

<br>

### 3-2. 크기와 세이프 에어리어

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/mobile-ios/unit05/hosting-sizing.png" width="100%">

방향이 반대다. Auto Layout이 호스팅 뷰의 프레임을 정하면 그 프레임이 SwiftUI의 제안 크기가 된다. 콘텐츠가 바뀌어 필요한 크기가 달라져도 기본 설정에서는 UIKit에 자동으로 반영되지 않으므로, `sizingOptions`(iOS 16+)로 알려 줘야 한다. 기본값은 빈 집합이다.

| **옵션**                | **동작**                                                  | **쓸 곳**                     |
| ----------------------- | --------------------------------------------------------- | ----------------------------- |
| **빈 집합 (기본)**      | 크기 변화를 알리지 않음                                   | 제약으로 프레임을 고정할 때   |
| **`.intrinsicContentSize`** | 콘텐츠의 ideal size가 바뀌면 intrinsic content size를 무효화 | Auto Layout 안의 가변 높이 뷰 |
| **`.preferredContentSize`** | ideal size를 `preferredContentSize`에 반영              | 팝오버·시트                   |

한 번만 크기를 물어볼 때는 `sizeThatFits(in:)`을 쓴다. 세이프 에어리어는 호스팅 콘텐츠에 기본(`.all`)으로 적용된다. 세이프 에어리어가 기본으로 적용되므로 UIKit 쪽 제약과 겹치지 않는지 확인한다. iOS 16.4+ `safeAreaRegions`에서 영역을 빼면(`[]`) SwiftUI 레이아웃에서 그 영역이 제외된다. 커스텀 스크롤 컨테이너처럼 영향받지 않아야 하는 콘텐츠에 쓴다.

<br>

### 3-3. 셀 안의 SwiftUI

| **방식**                                  | **크기와 재사용**                                                   | **제약**                              |
| ----------------------------------------- | ------------------------------------------------------------------- | ------------------------------------- |
| **`UIHostingConfiguration`** (iOS 16+)    | 컨트롤러 없이 셀이 호스팅. self-resizing이 기본 켜져 있고 셀 콘텐츠만 크기에 영향 | 일부 뷰 제약 있음 |
| **셀 안의 `UIHostingController`**         | 기본 `sizingOptions`가 비어 있어 콘텐츠 크기 변화가 intrinsic content size에 자동 반영되지 않으므로 셀 높이가 어긋날 수 있다 | 재사용 때마다 `addChild`·제거를 직접 관리 |

호스팅 컨트롤러를 셀에 넣으면 높이가 어긋날 수 있는 것도 이 때문이다. 셀은 콘텐츠의 intrinsic 높이를 바탕으로 크기를 정하는데, 기본 설정에서는 그 값이 자동으로 갱신되지 않는다. 셀 단위는 `UIHostingConfiguration`으로 해결한다(unit07 참고).

```swift
cell.contentConfiguration = UIHostingConfiguration {
    OrderRow(order: order)                               // 재사용 시 configuration만 교체
}
```

<br>

### 4. 혼용 시 주의점

### 4-1. 갱신 주기와 소유권이 다르다

| **항목**        | **UIKit**                        | **SwiftUI**                                |
| --------------- | -------------------------------- | ------------------------------------------ |
| **뷰 수명**     | 개발자가 생성·보관·해제          | 프레임워크가 정체성 기준으로 관리          |
| **갱신 트리거** | 명령형 호출 (`label.text = ...`) | 상태 변경 → body 재평가                    |
| **상태 저장소** | 객체 프로퍼티                    | `@State` 등 프레임워크 저장소 (unit02 참고) |

SwiftUI 뷰에 넘긴 클로저가 뷰 컨트롤러·Coordinator 같은 클래스 인스턴스를 **강하게 붙들면** 순환 참조로 누수가 생길 수 있으므로 `[weak self]`로 캡처한다. SwiftUI 뷰는 구조체라 `weak`로 캡처할 수 없고, UIKit 객체의 클로저가 뷰를 캡처해 두면 오래된 값을 참조할 수 있다.

<br>

### 4-2. 뷰 갱신 중 상태 변경 금지

`updateUIView` 안에서 `Binding`에 값을 쓰면 "Modifying state during view update" 경고와 함께 정의되지 않은 동작이 된다. UIKit → SwiftUI 방향은 반드시 델리게이트·액션 콜백(Coordinator)에서 쓴다. 갱신 중 상태를 꼭 바꿔야 하면 `DispatchQueue.main.async` 또는 `Task { @MainActor in ... }`로 다음 런루프로 미룬다.

> 💡 `Representable`에는 `context.environment`로 환경값이 전달되지만, `UIHostingController`로 UIKit을 한 번 거치면 SwiftUI 환경 체인이 끊긴다. `rootView`에 `.environment(...)`·`.environmentObject(...)`를 다시 붙여 주입한다.

<br>

### 4-3. 내비게이션과 화면 전환의 소유권

내비게이션 바·뒤로 가기·타이틀을 **스택 하나**가 소유하게 하는 것이 원칙이다. 스택이 둘이면 뒤로 갈 대상이 둘이라 바·제스처·타이틀이 따로 움직인다. `UINavigationController`에 push한 호스팅 화면 안에는 `NavigationStack`을 또 만들지 않고, 반대로 `NavigationStack`에서 UIKit 화면으로 이동할 때는 `UIViewControllerRepresentable`로 감싸 `navigationDestination` 목적지로 쓴다. UIKit 방식의 `present`가 필요한 경우에도 `.sheet`·`.fullScreenCover` 같은 SwiftUI 프레젠테이션을 우선 고려한다.

SwiftUI 뷰가 UIKit 내비게이션 컨트롤러를 직접 호출하면 뷰가 특정 UIKit 객체에 묶인다. 화면 전환은 흐름을 소유한 Coordinator에 맡기고, 뷰는 클로저로 이벤트만 내보낸다(unit08 참고).

<br>

### 5. 선택 기준

| **상황**                                    | **권장 접근**                                                   |
| ------------------------------------------- | --------------------------------------------------------------- |
| 기존 UIKit 앱에 새 화면 추가                | 화면 단위로 `UIHostingController`, 흐름은 기존 Coordinator 유지 |
| SwiftUI 앱에서 웹뷰·지도·카메라 필요        | `UIViewRepresentable` + `Coordinator`, 갱신은 멱등하게          |
| 테이블/컬렉션 셀 내부만 SwiftUI로           | `UIHostingConfiguration` (iOS 16+)                              |
| 매우 큰 목록·복잡한 제스처·정밀 스크롤 제어 | UIKit 컴포넌트 유지, SwiftUI는 셀 내용만 담당                   |
| 양쪽에서 같은 모델 공유                     | `@Observable`/`ObservableObject` 객체를 **한 곳이 소유**하고 참조 전달 |
