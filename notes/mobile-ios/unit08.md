## 화면 전환과 흐름 제어

화면 전환은 "어떤 화면을 보여줄지"뿐 아니라 **"누가 그 결정을 소유하는가"**의 문제다. UIKit에서는 뷰 컨트롤러가 직접 다음 화면을 push하는 구조가 흐름을 화면에 종속시키기 때문에 **Coordinator 패턴**으로 흐름을 분리하고, SwiftUI에서는 iOS 16+ **`NavigationStack`**과 `NavigationPath`가 내비게이션을 **상태(데이터)**로 표현한다. 딥링크·복귀·테스트 가능성은 모두 이 소유권 설계에서 갈린다.

<br>

### 1. UIKit의 화면 전환 기본

| **방식**                 | **API**                                      | **특징**                                              |
| ------------------------ | -------------------------------------------- | ----------------------------------------------------- |
| **스택 push/pop**        | `UINavigationController.pushViewController`  | 뒤로 가기 내장, 계층적 탐색                           |
| **모달 present/dismiss** | `UIViewController.present(_:animated:)`      | 독립 작업 흐름(로그인·작성), `modalPresentationStyle` |
| **탭 전환**              | `UITabBarController.selectedIndex`           | 병렬 최상위 흐름                                      |
| **컨테이너 교체**        | `addChild`·`removeFromParent`                | 커스텀 컨테이너, 온보딩 → 메인 전환                   |

```swift
// 안티패턴: 화면이 다음 화면을 직접 알고 생성함
final class OrderListVC: UIViewController {
    func didSelect(order: Order) {
        let detail = OrderDetailVC(order: order)              // 의존성 생성까지 떠안음
        navigationController?.pushViewController(detail, animated: true)
    }
}
```

`OrderListVC`가 `OrderDetailVC`의 존재·생성 방법·전환 방식을 모두 알아야 하므로 재사용·테스트가 어렵고, 흐름을 바꾸면 화면 코드를 고쳐야 한다. VC 생명주기는 common-ios unit02에서 다룬다.

<br>

### 2. Coordinator 패턴

**Coordinator**는 화면(뷰 컨트롤러)에서 **흐름 제어 책임을 분리**한 객체다. 화면은 "무슨 일이 일어났는지"만 알리고, 어디로 갈지는 Coordinator가 결정한다.

### 2-1. 구조와 책임

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/mobile-ios/unit08/coordinator-tree.png" width="100%">

`AppCoordinator` 아래에 `AuthCoordinator`, `MainCoordinator`(탭) 같은 자식 Coordinator가 트리를 이루고, `MainCoordinator` 아래에 `OrderCoordinator`·`ProfileCoordinator`가 흐름별로 붙는다. 화살표 방향이 중요하다. 부모가 자식을 쥐므로, 흐름이 끝났을 때 놓는 일도 부모의 몫이다.

이동은 세 걸음이다. ① 화면이 delegate나 closure로 Coordinator에 "무슨 일이 일어났는지" 알린다 ② Coordinator가 다음 화면을 생성하며 필요한 서비스를 주입한다 ③ Coordinator가 push/present한다.

```swift
protocol Coordinator: AnyObject {
    var childCoordinators: [Coordinator] { get set }
    func start()
}

final class OrderCoordinator: Coordinator {
    var childCoordinators: [Coordinator] = []
    private let navigation: UINavigationController
    private let container: DependencyContainer

    init(navigation: UINavigationController, container: DependencyContainer) {
        self.navigation = navigation
        self.container = container
    }

    func start() {
        let list = container.makeOrderListVC()
        list.onSelect = { [weak self] order in self?.showDetail(order) }   // 화면은 이벤트만 알림
        navigation.pushViewController(list, animated: false)
    }

    private func showDetail(_ order: Order) {
        let detail = container.makeOrderDetailVC(order: order)
        detail.onRefund = { [weak self] in self?.showRefund(order) }
        navigation.pushViewController(detail, animated: true)
    }
}
```

| **책임**                | **누가**                                                          |
| ----------------------- | ----------------------------------------------------------------- |
| **다음 화면 결정**      | Coordinator (화면은 `onSelect` 같은 클로저·델리게이트만 노출)     |
| **VC 생성·의존성 주입** | Coordinator가 컨테이너에서 VC를 만들며 필요한 서비스를 주입       |
| **흐름 수명**           | 부모가 `childCoordinators`에 넣고, 흐름이 끝나면 제거             |

### 2-2. 수명 관리 — 누수가 드러나는 지점

사용자가 시스템 뒤로 가기(스와이프)로 흐름을 빠져나가면 VC는 pop되지만, Coordinator를 아무도 치우지 않는다.

| **단계**                            | **`childCoordinators`**              |
| ----------------------------------- | ------------------------------------ |
| ① 주문 흐름 진입                    | `[Order#1]`                          |
| ② 뒤로 가기로 이탈 (정리 코드 없음) | `[Order#1]` — 화면은 사라졌지만 남음 |
| ③ 다시 진입                         | `[Order#1, Order#2]`                 |

그래서 pop을 감지해 자식을 제거해야 한다. `UINavigationControllerDelegate`의 `didShow`에서 방금 사라진 VC가 스택에 없는지 본다. 화면의 `deinit`이나 완료 콜백으로 종료를 알리는 방법도 있다. 아래 코드는 감지 방식의 한 가지 예시다. 진행 중인 전환이 없으면 `transitionCoordinator`가 `nil`이라, 애니메이션 없는 pop(`animated: false`)은 이 방식으로 놓칠 수 있다.

```swift
func navigationController(_ nc: UINavigationController, didShow vc: UIViewController, animated: Bool) {
    guard let from = nc.transitionCoordinator?.viewController(forKey: .from),
          !nc.viewControllers.contains(from) else { return }   // push가 아니라 pop
    childDidFinish(for: from)                                  // 해당 흐름의 Coordinator 제거
}
```

> ⚠️ 클로저 캡처는 항상 `[weak self]`다. Coordinator가 VC를, VC의 클로저가 Coordinator를 강하게 쥐면 순환 참조가 된다 (ARC는 lang-swift unit02 참고).

<br>

### 3. Coordinator의 비용과 대안

| **비용**           | **왜 생기나**                                               |
| ------------------ | ----------------------------------------------------------- |
| **보일러플레이트** | 흐름마다 Coordinator 클래스·프로토콜·콜백 연결이 필요       |
| **수명 관리**      | 부모가 자식을 쥐므로 해제 코드를 직접 짜야 한다 (§2-2)      |
| **간접화**         | 이동이 클로저·델리게이트를 거쳐 호출 지점을 따라가기 어렵다 |

이 비용을 치르고 얻는 것은 "이동 규칙을 한 곳에서 바꾼다"는 이점이다. 이점이 비용보다 작으면 과한 설계다.

| **상황**                                        | **선택**                                                              |
| ----------------------------------------------- | --------------------------------------------------------------------- |
| 화면이 적고 선형 흐름, 딥링크 없음              | UIKit은 VC에서 직접 push, SwiftUI는 `NavigationStack` + `@State` 경로 |
| 같은 화면을 여러 진입점에서 재사용, 분기·딥링크 | Coordinator (SwiftUI는 Router, §6)                                    |
| 로그인↔메인 전환만 분리하면 충분                | 루트만 바꾸는 얇은 AppCoordinator 하나 (§4)                           |

<br>

### 4. 첫 화면 결정과 루트 교체

앱을 켰을 때 로그인 여부·온보딩 완료 여부로 첫 화면이 갈린다. 방식은 두 가지다.

| **항목**           | **`window.rootViewController` 교체**           | **modal 표시**                                  |
| ------------------ | ---------------------------------------------- | ----------------------------------------------- |
| **이전 화면 계층** | 참조가 끊기면 해제                             | 아래에 그대로 살아 있음                         |
| **되돌아가기**     | 없음 (새 루트가 기준)                          | dismiss하면 아래 화면이 다시 드러남             |
| **맞는 경우**      | 로그인↔메인, 온보딩 완료 같은 **앱 모드 전환** | 글 작성·결제처럼 **돌아올 곳이 있는 독립 작업** |

로그인 화면을 modal로 올리면 그 아래에 로그인 전 화면이 계속 살아 있다. 모드 전환에는 루트 교체가 맞다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/mobile-ios/unit08/root-swap.png" width="100%">

③을 보면, 루트를 바꿨는데도 `AppCoordinator`가 인증 흐름 Coordinator를 계속 쥐면 이전 계층이 해제되지 않는다. 교체 전에 자식을 제거하고, 해제됐는지 확인한다.

1. 교체 직전에 `childCoordinators`에서 이전 흐름의 Coordinator를 뺀다
2. 이전 VC·Coordinator의 `deinit`에 로그를 찍어 교체 직후 호출되는지 본다
3. 호출되지 않으면 Xcode의 Memory Graph로 누가 쥐고 있는지 따라간다

`rootViewController`에 값을 대입하는 것만으로는 전환 애니메이션이 없다. `UIView.transition`으로 감싸 교차 디졸브를 준다.

```swift
UIView.transition(with: window, duration: 0.3, options: .transitionCrossDissolve) {
    window.rootViewController = newRoot
}
```

SwiftUI는 상태가 곧 루트다. `WindowGroup { switch session.state { case .loggedOut: LoginFlow(); case .loggedIn: MainTabView() } }`처럼 세션 상태로 분기하면, 분기가 바뀔 때 이전 분기 뷰의 `@State`가 사라진다 (정체성은 unit01 참고).

<br>

### 5. SwiftUI의 내비게이션 — NavigationStack (iOS 16+)

### 5-1. NavigationView에서 NavigationStack으로

`NavigationView` + `NavigationLink(destination:)`는 목적지 뷰를 링크에 직접 넣는 구조라 경로를 값으로 다룰 수 없다. 공식 문서는 `NavigationView`를 deprecated로 표시하고 `NavigationStack`·`NavigationSplitView`를 쓰라고 안내한다. `NavigationView`는 iOS 13+, `NavigationStack`은 iOS 16+부터 쓸 수 있다.

`NavigationStack`은 **경로(path)를 데이터로 표현**한다. `NavigationPath`를 `@State`로 두고 `NavigationStack(path:)`에 바인딩하며, 값 타입별 목적지는 `navigationDestination(for:)`로 선언한다.

```swift
struct OrderFlow: View {
    @State private var path = NavigationPath()          // 스택 = 데이터

    var body: some View {
        NavigationStack(path: $path) {
            OrderListView()                              // 루트
                .navigationDestination(for: Order.self) { OrderDetailView(order: $0) }
                .navigationDestination(for: RefundRequest.self) { RefundView(request: $0) }
        }
    }
}

NavigationLink("상세", value: order)   // 링크는 목적지 뷰가 아니라 "값"만 push
path.append(order)                     // push
path.removeLast()                      // pop
path = NavigationPath()                // 루트로
```

| **항목**            | **NavigationView**                | **NavigationStack**                                                   |
| ------------------- | --------------------------------- | --------------------------------------------------------------------- |
| **스택 표현**       | 뷰 계층 안에 암묵적               | 경로를 **데이터**로 명시 (타입이 하나면 배열, 섞이면 `NavigationPath`) |
| **프로그래밍 전환** | 링크마다 `isActive` 바인딩        | `path.append`·`removeLast`                                            |
| **목적지 결정**     | 링크마다 목적지 뷰 지정           | `navigationDestination(for:)`에서 타입별 한 번                        |
| **상태 복원**       | 저장할 경로 값이 없음             | 값이 `Codable`이면 `path.codable`(옵셔널)을 직렬화                    |

뒤로 가기 버튼이나 스와이프로 pop돼도 스택이 바인딩된 경로에서 해당 값을 제거한다 (공식 문서). 그래서 SwiftUI는 경로 상태와 화면이 자동으로 맞는다. UIKit은 §2-2처럼 델리게이트에서 직접 맞춘다.

> ⚠️ `navigationDestination(for:)`는 **`NavigationStack` 안의 뷰**에 붙여야 한다. 같은 스택에 타입별로 여러 개를 달 수 있다 (공식 문서).
>
> 공식 문서는 이 모디파이어를 `List`·`LazyVStack` 같은 **지연 컨테이너 안에 두지 말라**고 한다. 화면에 보이는 행만 만들어지므로 스택이 목적지를 못 볼 수 있다. 컨테이너 바깥(스택 루트 근처)에 모은다.

### 5-2. 경로 값 추적과 모달

경로가 데이터이므로 push·pop은 배열 변화로 추적된다. 아래는 §6의 `[OrderRoute]` 경로 기준이다.

| **동작**                      | **path**                   | **보이는 화면** |
| ----------------------------- | -------------------------- | --------------- |
| 시작                          | `[]`                       | 목록            |
| `append(.detail(orderID: 7))` | `[.detail(7)]`             | 상세            |
| `append(.refund(orderID: 7))` | `[.detail(7), .refund(7)]` | 환불            |
| `removeLast()` 또는 뒤로 가기 | `[.detail(7)]`             | 상세            |

모달도 상태다. `.sheet(item: $editingOrder)`·`.fullScreenCover(item:)`은 옵셔널 `Identifiable` 값이 `nil`이 아닐 때 표시되므로 "무엇을 보여줄지"까지 표현된다. 시트 안에 별도 `NavigationStack`을 두면 독립 흐름이 되고, 닫기는 `@Environment(\.dismiss)`다 (unit02 참고).

<br>

### 6. SwiftUI에서의 Coordinator — Router 객체

`NavigationPath`를 뷰의 `@State`에 두면 뷰가 흐름을 소유한다. 흐름을 분리하려면 **경로를 소유하는 관찰 가능한 Router**를 만들어 주입한다. 경로 타입이 하나면 `NavigationPath` 대신 `enum` 배열을 쓸 수 있다. 값은 객체가 아니라 **ID**를 담아야 URL·저장 값에서 다시 만들 수 있다.

```swift
enum OrderRoute: Hashable, Codable {
    case detail(orderID: Int)
    case refund(orderID: Int)
}

@Observable                                   // iOS 17+, 이전에는 ObservableObject (unit03 참고)
final class OrderRouter {
    var path: [OrderRoute] = []
    func showDetail(_ id: Int) { path.append(.detail(orderID: id)) }
    func popToRoot() { path.removeAll() }

    func handle(deepLink url: URL) {          // gravit://orders/7/refund
        guard let routes = DeepLink.routes(from: url) else { return }   // §7
        path = routes
    }
}

struct OrderFlowView: View {
    @State private var router = OrderRouter()

    var body: some View {
        NavigationStack(path: $router.path) {
            OrderListView()
                .navigationDestination(for: OrderRoute.self) { route in
                    switch route {
                    case .detail(let id): OrderDetailView(orderID: id)
                    case .refund(let id): RefundView(orderID: id)
                    }
                }
        }
        .environment(router)                  // 하위 뷰는 @Environment(OrderRouter.self)로 접근
        .onOpenURL { router.handle(deepLink: $0) }
    }
}
```

- 화면은 `router.showDetail(id)`만 호출하고 **다음 뷰가 무엇인지 모른다** — UIKit Coordinator와 같은 원칙
- 경로가 `enum` 배열이므로 **화면 없이 단위 테스트**할 수 있다
- `UIHostingController`로 UIKit 스택에 올린 SwiftUI 화면은 **UIKit 쪽 Coordinator가 흐름을 소유**하게 하고, SwiftUI 안에 `NavigationStack`을 또 두지 않는 편이 안전하다. 경로 소유자가 둘이 되기 때문이다 (공식 규칙이 아니라 설계 권고, unit05 참고)

<br>

### 7. 딥링크 설계

푸시 알림·Universal Link를 누르면 특정 화면으로 바로 가야 한다. 진입점은 여러 개지만 처리는 **"입구가 URL을 받아 `[Route]`로 바꾸고 Router가 연다"**로 모은다. 알림 payload 자체는 common-ios unit09에서 다룬다.

| **링크 종류**       | **콜드 스타트 (종료 상태)**                          | **실행 중·일시 중단**                             |
| ------------------- | ---------------------------------------------------- | ------------------------------------------------- |
| **Universal Link**  | `willConnectTo`의 `connectionOptions.userActivities` | `scene(_:continue:)`                              |
| **커스텀 URL 스킴** | `connectionOptions.urlContexts`                      | `scene(_:openURLContexts:)`                       |
| **알림 탭**         | `connectionOptions.notificationResponse`             | `UNUserNotificationCenterDelegate`의 `didReceive` |

Universal Link는 `NSUserActivityTypeBrowsingWeb` 타입의 `NSUserActivity`로 오고, URL은 `webpageURL`에 있다. SwiftUI 앱은 `.onOpenURL`·`.onContinueUserActivity`로 받는다.

URL을 경로로 바꾸는 함수는 순수 함수로 두면 테스트하기 쉽다.

```swift
enum DeepLink {   // gravit://orders/7/refund → [.detail(7), .refund(7)]
    static func routes(from url: URL) -> [OrderRoute]? {
        guard url.scheme == "gravit", url.host == "orders",
              let id = url.pathComponents.dropFirst().first.flatMap(Int.init) else { return nil }
        var routes: [OrderRoute] = [.detail(orderID: id)]
        if url.pathComponents.last == "refund" { routes.append(.refund(orderID: id)) }
        return routes
    }
}
```

> ⚠️ 공식 문서는 Universal Link가 앱으로 들어오는 공격 경로가 될 수 있으니 **URL 파라미터를 검증하고 잘못된 URL은 버리라**고 한다. 링크만으로 삭제 같은 파괴적 동작이나 민감 정보 접근을 열지 않는다.

**콜드 스타트와 기존 스택**은 처리 정책이 다르다.

| **상황**             | **처리**                                                                                                                                                  |
| -------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **콜드 스타트**      | 쌓인 스택이 없다. 루트 구성(로그인 판단)이 끝난 뒤 `path`를 한 번에 설정한다                                                                              |
| **이미 스택이 있음** | 모달을 닫고 탭을 맞춘 뒤 `path = routes`로 **교체**하면 현재 위치와 무관하게 결과가 같다. 위에 쌓으면 뒤로 가기 깊이가 사용자 위치마다 달라진다 |

**로그인이 필요하거나 초기화가 안 끝난 경우**에는 링크를 잠시 보관했다가 조건이 갖춰지면 실행한다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/mobile-ios/unit08/deeplink-pending.png" width="100%">

```swift
@Observable final class AppRouter {
    var path: [OrderRoute] = []
    var isReady = false, isLoggedIn = false              // 루트 구성·로그인 판단 결과
    private var pending: (routes: [OrderRoute], savedAt: Date)?

    func open(_ routes: [OrderRoute]) {
        guard isReady, isLoggedIn else { pending = (routes, .now); return }   // 최신 링크 하나만 보관
        path = routes
    }
    func flushPending() {                                // 로그인·초기화 완료 시 호출
        defer { pending = nil }                          // 한 번만 소비
        guard let p = pending, Date.now.timeIntervalSince(p.savedAt) < 300 else { return }  // 5분은 예시 값
        path = p.routes
    }
}
```

| **보관 방식의 위험** | **대응**                                      |
| -------------------- | --------------------------------------------- |
| **오래된 링크**      | 보관 시각을 저장해 일정 시간이 지나면 버린다  |
| **중복 처리**        | 꺼내는 즉시 `nil`로 비워 한 번만 실행한다     |
| **다른 계정 로그인** | 로그아웃·계정 전환 시 보관분을 지운다         |
| **보관 중 앱 종료**  | 메모리에만 있으므로 사라진다. 유실을 허용한다 |

<br>

### 8. 세션 만료와 책임 분리

토큰이 만료되면 앱 어디서든 로그인 화면으로 돌려보내야 한다. 이때 네트워크 계층이 화면을 직접 바꾸면 하위 계층이 UI를 알게 되어 재사용·테스트가 깨진다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/mobile-ios/unit08/session-expired.png" width="100%">

| **계층**     | **맡는 일**                                                   |
| ------------ | ------------------------------------------------------------- |
| **네트워크** | 401 판별, 토큰 갱신 시도, 실패하면 **만료 이벤트만 발행**     |
| **전환**     | 이벤트 구독, 루트를 로그인 흐름으로 교체 (§4), 자식 흐름 정리 |

```swift
// 네트워크 계층: UI를 모른다
extension Notification.Name { static let sessionExpired = Notification.Name("sessionExpired") }
NotificationCenter.default.post(name: .sessionExpired, object: nil)

// 전환 계층 (AppCoordinator)
NotificationCenter.default.addObserver(forName: .sessionExpired, object: nil, queue: .main) { [weak self] _ in
    guard let self, !self.isShowingLogin else { return }   // 동시 요청이 여러 번 401이어도 한 번만
    self.isShowingLogin = true                             // 로그인 성공 시 false로 되돌린다
    self.showAuth()                                        // 토큰 삭제, childCoordinators 비우기, 루트 교체
}
```

이벤트 전달은 `NotificationCenter` 대신 Combine publisher로도 할 수 있다 (unit09 참고). 만료 전에 가려던 화면은 §7의 `pending`으로 보관했다가 재로그인 뒤 연다.

<br>

### 9. 흐름 설계 체크리스트와 흔한 오해

- **소유권은 한 곳에**: 한 흐름의 경로는 UIKit Coordinator 또는 SwiftUI Router 중 하나만 소유한다
- **화면은 이벤트만 방출**: 클로저·델리게이트·Router 호출까지만, 목적지 생성은 하지 않는다
- **모달은 독립 흐름**: 자체 스택(또는 자식 Coordinator)을 가지며 완료·취소 결과만 부모에 돌려준다
- **딥링크는 경로 조립**: URL → 경로 배열 변환을 Router에 두고 콜드·웜 진입 양쪽에서 재사용한다

| **오해**                                        | **실제**                                                                         |
| ----------------------------------------------- | -------------------------------------------------------------------------------- |
| **Coordinator는 MVVM을 대체한다**               | ViewModel은 화면 상태·로직, Coordinator는 화면 간 이동. 역할이 달라 함께 쓴다    |
| **NavigationStack은 NavigationView의 새 이름**  | 스택이 뷰 구조에서 경로 데이터로 바뀌어 프로그래밍 전환·복원 설계가 달라진다 (§5) |
| **루트를 교체하면 이전 화면은 저절로 사라진다** | 다른 객체가 쥔 참조가 남으면 해제되지 않는다 (§4)                                |
| **Coordinator는 화면이 많아지면 무조건 필요**   | 이동 규칙이 재사용·분기될 때 이점이 비용을 넘는다 (§3)                           |

> 💡 UIKit·SwiftUI 모두 핵심은 **"화면은 흐름을 모른다"**와 **"내비게이션은 상태다"**이다. 경로를 값으로 보면 딥링크·복원·테스트가 같은 코드 경로를 탄다. 상태 래퍼와 환경 주입은 unit02·unit03, 상호운용 경계는 unit05를 참고할 것.
