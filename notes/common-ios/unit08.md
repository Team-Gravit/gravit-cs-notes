## 앱 아키텍처

앱이 커질수록 "네트워크·상태·화면 전환 코드를 어디에 둘 것인가"가 유지보수 비용을 좌우한다. 이 유닛은 iOS에서 가장 널리 쓰이는 **MVC·MVVM·MVVM-C**를 책임 분리 관점에서 비교하고, 어떤 구조든 필요한 **상태의 단일 원본**, **모델 계층 분리(DTO)**, **의존성 주입(DI)**을 정리한다.

<br>

### 1. 아키텍처를 고민하는 이유

- UIKit의 `UIViewController`는 뷰 생명주기(unit02), 사용자 입력, 데이터 로드, 화면 전환을 모두 받을 수 있어 **모든 코드가 뷰 컨트롤러로 모이는 구조**가 되기 쉬움
- 비대해진 뷰 컨트롤러는 규칙이 `UIViewController` 안에 섞여 있어 UIKit 객체(와 예제처럼 네트워크)를 거쳐야만 검증할 수 있으므로, 규칙만 떼어 테스트하기 어려움. 한 화면을 고치면 다른 기능이 깨지는 회귀도 잦음
- 아키텍처의 목적은 패턴 이름을 맞추는 것이 아니라 **역할을 분리해 각 조각을 독립적으로 이해·교체·테스트할 수 있게 만드는 것**임

> 💡 면접에서 "MVVM을 썼다"고 답하면 "왜 MVC가 아니라 MVVM인가", "뷰모델은 어떻게 테스트했는가"가 이어진다. 패턴 이름보다 **어떤 문제를 어떻게 풀었는지**를 답할 수 있어야 한다.

<br>

### 2. MVC — Apple 방식의 MVC와 Massive View Controller

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-ios/unit08/mvc-structure.png" width="100%">

그림에서 볼 점은 View와 Model 사이에 선이 없고 **Controller가 양쪽을 중재**한다는 것이다. UIKit에서 Controller는 곧 `UIViewController`이고, 뷰의 생명주기까지 소유하므로 View와 Controller의 경계가 사실상 없어진다. 남은 로직이 모두 여기로 쏟아지는 것이 **Massive View Controller**다. 화면이 단순하고 수명이 짧은 프로젝트에서는 여전히 가장 빠른 선택이다.

```swift
// 안티패턴: 네트워크·파싱·포맷팅·화면 전환이 모두 뷰 컨트롤러에
final class OrderListViewController: UIViewController {
    override func viewDidLoad() {
        super.viewDidLoad()
        URLSession.shared.dataTask(with: ordersURL) { data, _, _ in
            let orders = (try? JSONDecoder().decode([Order].self, from: data ?? Data())) ?? []
            self.orders = orders.filter { $0.status != .cancelled }      // 규칙이 VC 안에
            DispatchQueue.main.async { self.tableView.reloadData() }
        }.resume()
    }

    func tableView(_ tableView: UITableView, didSelectRowAt indexPath: IndexPath) {
        navigationController?.pushViewController(           // 다음 화면을 직접 생성
            OrderDetailViewController(order: orders[indexPath.row]), animated: true)
    }
}
```

이 코드는 필터링 규칙만 떼어 테스트할 수 없고, 목록 화면이 상세 화면의 존재를 알아야 한다.

<br>

### 3. MVVM — 표현 로직을 ViewModel로

### 3-1. 구조

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-ios/unit08/mvvm-flow.png" width="100%">

| **계층**                  | **맡는 일**                                         | **UIKit** |
| ------------------------- | --------------------------------------------------- | --------- |
| **View (ViewController)** | ViewModel 상태를 관찰해 그리고, 입력을 전달          | 의존       |
| **ViewModel**             | 화면 상태(목록·로딩·오류)와 사용자 액션 처리          | **비의존** |
| **Service (Model)**       | 네트워크·저장소 접근                                 | 비의존     |

ViewModel이 UIKit을 import하지 않으므로 순수 Swift 객체로 단위 테스트할 수 있다. 바인딩 수단(클로저, `Combine`의 `@Published`, `Observation`(iOS 17+))은 프로젝트 선택이며 MVVM의 본질이 아니다.

```swift
protocol OrderService {
    func fetchOrders() async throws -> [Order]
}

@MainActor
final class OrderListViewModel {
    @Published private(set) var rows: [OrderRow] = []
    @Published private(set) var isLoading = false
    @Published private(set) var errorMessage: String?

    var onSelectOrder: ((Order.ID) -> Void)?   // 화면 전환 "의도"만 밖으로 알림 (§4)

    private let service: OrderService

    init(service: OrderService) {              // 의존성 주입: 구체 타입이 아니라 프로토콜을 받음
        self.service = service
    }

    func load() async {
        isLoading = true
        defer { isLoading = false }
        do {
            let orders = try await service.fetchOrders()
            rows = orders
                .filter { $0.status != .cancelled }
                .map { OrderRow(id: $0.id, title: $0.productName, priceText: $0.price.formatted(.currency(code: "KRW"))) }
        } catch {
            errorMessage = "주문을 불러오지 못했습니다."
        }
    }

    func didSelect(_ row: OrderRow) { onSelectOrder?(row.id) }
}
```

```swift
// ViewController: 관찰과 그리기만 담당
final class OrderListViewController: UIViewController {
    private let viewModel: OrderListViewModel      // init(viewModel:)로 주입
    private var cancellables = Set<AnyCancellable>()

    override func viewDidLoad() {
        super.viewDidLoad()
        viewModel.$rows
            .sink { [weak self] rows in self?.render(rows) }   // 전달된 값을 쓴다 (아래 ⚠️)
            .store(in: &cancellables)
        Task { await viewModel.load() }
    }
}
```

<br>

### 3-2. MVVM의 흔한 함정

| **함정**                  | **문제**                                              | **해결**                                          |
| ------------------------- | ----------------------------------------------------- | ------------------------------------------------- |
| **ViewModel이 UIKit을 앎** | `UIImage`·`UIColor`를 만들면 테스트가 다시 어려워짐     | 이미지 이름·색상 토큰 같은 **값**만 넘기고 변환은 View가 담당 |
| **Massive ViewModel**     | 뷰 컨트롤러 코드가 그대로 옮겨 가 문제가 위치만 바뀜    | 네트워크·저장은 Service, 화면 전환은 Coordinator로 분리 |
| **화면 전환 소유권**       | ViewModel이 `navigationController`를 참조하면 UIKit 의존 | Coordinator에 맡김 → MVVM-C의 등장 배경 |

> ⚠️ `@Published`는 `willSet`에서 값을 발행하므로, sink가 새 값을 받는 시점에 `viewModel.rows`를 읽으면 **아직 이전 값**이다(Apple 문서). sink 안에서는 프로퍼티를 다시 읽지 말고 전달된 값을 써야 한다. 또 발행이 `willSet` 안에서 일어나므로 별도 지정이 없으면 sink는 값을 바꾼 스레드에서 실행될 수 있다. UIKit은 메인 스레드에서 다루는 것이 원칙이므로, ViewModel을 `@MainActor`로 격리해 변경이 메인에서만 일어나게 하거나 격리가 없다면 `receive(on: DispatchQueue.main)`을 둔다(격리는 lang-swift unit07, 네트워크 콜백 스레드는 unit06 참고).

<br>

### 4. MVVM-C — 화면 전환을 Coordinator로

**Coordinator**는 "어떤 화면 다음에 어떤 화면이 오는가"라는 **내비게이션 흐름**을 전담하는 객체다. ViewModel은 "상세로 가고 싶다"는 의도(`onSelectOrder`)만 알리고, 실제 push·present는 Coordinator가 수행한다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-ios/unit08/coordinator-tree.png" width="100%">

```swift
protocol Coordinator: AnyObject {
    var childCoordinators: [Coordinator] { get set }
    var onFinish: (() -> Void)? { get set }     // 흐름이 끝났음을 부모에게 알리는 통로
    func start()
}

final class OrderCoordinator: Coordinator {
    var childCoordinators: [Coordinator] = []
    var onFinish: (() -> Void)?
    private let navigation: UINavigationController
    private let container: DependencyContainer     // init에서 주입

    func start() {
        let viewModel = OrderListViewModel(service: container.orderService)
        viewModel.onSelectOrder = { [weak self] orderID in       // 의도만 전달
            self?.showDetail(orderID: orderID)
        }
        navigation.pushViewController(OrderListViewController(viewModel: viewModel), animated: false)
    }

    private func showDetail(orderID: Order.ID) {
        let viewModel = OrderDetailViewModel(orderID: orderID, service: container.orderService)
        navigation.pushViewController(OrderDetailViewController(viewModel: viewModel), animated: true)
    }
}
```

각 화면은 다음 화면의 존재를 모르므로 **재사용과 흐름 변경(A/B 테스트, 딥링크 진입)**이 쉬워진다. 푸시 알림(unit09)·Universal Link(unit07)로 특정 화면에 진입할 때도 Coordinator에 "이 화면으로 가라"고 요청하면 된다.

<br>

### 4-1. 자식 Coordinator의 생명주기

Coordinator는 어떤 화면도 소유하지 않고, ViewController도 Coordinator를 쥐지 않는다. 그래서 **부모가 `childCoordinators`에 보관해 주지 않으면 자식은 만들자마자 해제된다.** 반대로 끝난 뒤에도 보관하고 있으면 계속 살아 있다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-ios/unit08/coordinator-lifecycle.png" width="100%">

| **시점**               | **처리**                                                 | **빠뜨리면**                              |
| ---------------------- | -------------------------------------------------------- | ----------------------------------------- |
| **자식 시작**          | 부모가 배열에 추가한 뒤 `start()`                        | 자식이 바로 해제돼 화면이 동작하지 않음 (조기 해제) |
| **흐름 종료**          | 자식이 `onFinish`를 호출 → 부모가 배열에서 제거          | 끝난 자식이 배열에 남아 누수              |
| **사용자 뒤로 가기**   | `UINavigationControllerDelegate`의 `navigationController(_:didShow:animated:)`에서 스택에서 사라졌는지 확인해 `onFinish` 호출 | 스와이프로 pop돼도 Coordinator는 몰라 누수 |

```swift
final class MainCoordinator: Coordinator {
    var childCoordinators: [Coordinator] = []
    var onFinish: (() -> Void)?

    func showOrders() {
        let child = OrderCoordinator(navigation: navigation, container: container)
        child.onFinish = { [weak self, weak child] in     // 부모·자식 모두 weak로 캡처
            guard let self, let child else { return }
            self.childCoordinators.removeAll { $0 === child }
        }
        childCoordinators.append(child)
        child.start()
    }
}
```

참조 방향은 **부모 → 자식만 강한 참조**다. 자식이 부모를 강하게 쥐거나, 자식이 자기 클로저를 통해 자신을 강하게 쥐면 순환 참조가 생겨 `deinit`이 호출되지 않는다(ARC와 `[weak self]`는 lang-swift unit02 참고).

<br>

### 5. 세 패턴 비교

| **패턴**    | **표현 로직 · 화면 전환 위치**                                         | **테스트 범위 · 보일러플레이트 · 적합한 규모** |
| ----------- | --------------------------------------------------------------------- | --------------------------------------------- |
| **MVC**     | 표현 로직과 화면 전환이 모두 ViewController에 있음                     | 규칙만 떼어 단위 테스트하기 어려움, 보일러플레이트 최소. 프로토타입·화면 수 적은 앱 |
| **MVVM**    | 표현 로직은 UIKit 비의존 ViewModel, 화면 전환은 ViewController(또는 ViewModel이 침범) | 테스트 범위는 ViewModel·Service, 보일러플레이트 중간(바인딩 코드). 대부분의 상용 앱 |
| **MVVM-C**  | 표현 로직은 ViewModel, 화면 전환은 Coordinator                         | 테스트 범위는 ViewModel·Service·흐름(Coordinator), 보일러플레이트 많음(Coordinator 계층). 흐름이 복잡하고 딥링크·A/B 테스트가 많은 앱 |

> 💡 SwiftUI에서는 MVC가 부자연스럽고, MVVM은 `ObservableObject`/`Observable`로 자연스럽게 맞으며, MVVM-C는 `NavigationStack(path:)`(iOS 16+)의 경로를 쥔 라우터 객체로 변형해 적용한다. VIPER·Clean Architecture·TCA도 공통 원리는 같다. **UI 프레임워크에 의존하지 않는 계층을 넓히고 의존 방향을 한쪽(바깥 → 안쪽)으로 고정**하는 것이다.
>
> 선택 기준은 **팀 규모·화면 수·흐름 복잡도·테스트 요구**이며, 과한 계층은 그 자체로 비용이다. 필요 이상으로 계층을 늘리지 않는 것도 아키텍처 판단이다.

<br>

### 6. 앱 전역 상태와 단방향 데이터 흐름

로그인 사용자·설정값처럼 **여러 화면이 읽는 상태**를 화면마다 복사해 들고 있으면 한 곳에서 바꾼 값이 다른 화면에 닿지 않는다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-ios/unit08/shared-state.png" width="100%">

해법은 상태의 **단일 진실 공급원(Single Source of Truth)**을 한 곳에 두고, 화면은 값을 복사하지 않고 **구독**하는 것이다. 상태 변경은 그 저장소의 메서드로만 하게 해 변경 주체가 흩어지지 않게 한다.

| **방식**                  | **특징**                                              | **한계**                                        |
| ------------------------- | ----------------------------------------------------- | ----------------------------------------------- |
| **주입된 공유 저장소**    | DI로 전달해 테스트에서 교체 가능, 변경은 구독으로 전파 | 누구나 호출할 수 있어 변경 경로가 늘어나기 쉬움 |
| **싱글턴 직접 참조**      | 가장 간단                                              | 숨은 의존성이라 테스트에서 교체 불가 (§8)       |
| **단방향 흐름 저장소**    | 변경 경로가 Action 하나로 고정                          | 보일러플레이트와 학습 비용                      |

```swift
@MainActor
final class SessionStore {
    @Published private(set) var user: User?          // 읽기만 공개

    func signIn(_ user: User) { self.user = user }
    func updateNickname(_ name: String) { user?.nickname = name }
    func signOut() { user = nil }
}

// 화면 ViewModel은 복사본을 쥐지 않고 구독한다
sessionStore.$user
    .map { $0?.nickname ?? "게스트" }
    .assign(to: &$nickname)
```

**단방향 데이터 흐름**(Redux, TCA)은 이 규칙을 구조로 강제한다. TCA는 State·Action·Reducer·Store로 구성된다.

1. View는 상태를 직접 바꾸지 않고 **Action**을 Store에 보낸다
2. **Reducer**가 (현재 State, Action)으로 다음 State를 계산한다. 네트워크 같은 부수 효과는 Redux에서는 미들웨어가 처리하고, TCA에서는 Reducer가 `Effect`로 반환해 Store가 실행한다
3. 바뀐 State가 View로 흘러 화면이 갱신된다

상태가 바뀌는 경로가 하나라서 "누가 언제 바꿨는가"를 추적하기 쉽고, Action 순서만으로 상태를 재현·테스트할 수 있다. 대신 단순한 변경에도 Action과 Reducer를 정의해야 하고 팀이 패턴을 익혀야 하며, TCA는 외부 라이브러리에 의존한다. 화면 간 공유 상태와 상호작용이 복잡할 때 이 비용을 치를 가치가 생긴다.

<br>

### 7. 네트워크 모델과 화면 모델 분리

한 모델이 서버 JSON, 앱 규칙, 화면 표시를 모두 맡으면 셋 중 하나가 바뀔 때마다 모든 곳이 흔들린다. 그래서 바뀌는 이유가 다른 것끼리 모델을 나눈다(디코딩 자체는 unit06 참고).

| **모델**                | **역할**                               | **바뀌는 이유**              |
| ----------------------- | -------------------------------------- | ---------------------------- |
| **DTO** (`OrderDTO`)    | 서버 JSON과 1:1, `Decodable`            | 서버 스키마(필드명·타입) 변경 |
| **도메인** (`Order`)    | 앱이 이해하는 의미(상태 enum, 금액)      | 앱의 업무 규칙 변경          |
| **화면** (`OrderRow`)   | 화면에 그릴 문자열·값                    | UI 요구 변경                 |

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-ios/unit08/dto-change-scope.png" width="100%">

서버 필드명이 바뀌면 분리하지 않은 구조는 응답 모델을 쓰는 모든 ViewModel·테스트를 고쳐야 하지만, 분리한 구조는 **DTO와 변환 코드만** 고치면 된다.

```swift
struct OrderDTO: Decodable {                  // 서버 스키마를 그대로 반영
    let id: Int
    let productName: String
    let price: Int
    let status: String
}

extension OrderDTO {
    func toDomain() -> Order {                // 변환은 이 한 곳에 모은다
        Order(id: id, productName: productName, price: price,
              status: Order.Status(rawValue: status) ?? .unknown)   // 모르는 상태값은 여기서 흡수
    }
}
```

매핑 코드가 늘어나는 비용은 아래 기준으로 조절한다.

| **상황**                                          | **선택**                                           | **이유**                              |
| ------------------------------------------------- | -------------------------------------------------- | ------------------------------------- |
| 서버를 통제하지 못하거나 여러 화면이 같은 응답을 씀 | DTO 분리                                           | 서버 변경이 변환 한 곳에서 멈춤        |
| 응답이 곧 화면이고 한 화면만 쓰는 소규모 앱        | DTO와 도메인을 합침                                 | 변환 코드가 이득보다 큼               |
| 매핑이 많아짐                                     | 화면 모델은 필요한 필드만, 변환은 `toDomain()`처럼 한 곳에 | 보일러플레이트를 한 지점에 가둠       |

<br>

### 8. 의존성 주입과 테스트 용이성

### 8-1. 주입 방식

의존성 주입은 객체가 필요한 협력자를 **직접 만들거나 싱글턴으로 찾지 않고 외부에서 받는** 기법이다. 테스트에서 실제 네트워크·DB 대신 가짜 구현을 끼워 넣는 것이 핵심 목적이다.

| **방식**                 | **형태**                          | **장단점**                                              |
| ------------------------ | --------------------------------- | ------------------------------------------------------- |
| **생성자 주입**          | `init(service: OrderService)`      | 의존성이 명시적·불변, 누락 시 컴파일 오류. 생성 지점 인자가 늘어남 |
| **프로퍼티 주입**        | `var service: OrderService!`      | 스토리보드·시스템 생성 객체에 적용 가능. 주입 전 접근 시 크래시(`!` 선언)하므로 생성자 주입을 쓸 수 없을 때만 사용 |
| **컨테이너(조립 루트)**  | `DependencyContainer`가 생성 담당  | 조립 지점이 한 곳. 서비스 로케이터처럼 남용하기 쉬움     |

- 싱글턴(`Service.shared`)을 코드 곳곳에서 직접 참조하면 **숨은 의존성**이 되어 테스트에서 교체할 수 없음. 싱글턴을 쓰더라도 **주입 경로를 통해 전달**하면 해결됨
- 프로토콜로 추상화하는 대상은 **외부 세계와 닿는 경계**(네트워크·저장소·시간·난수)에 집중하고, 순수 계산 로직까지 감싸지는 않음

<br>

### 8-2. 테스트 예시

```swift
struct StubOrderService: OrderService {
    var result: Result<[Order], Error>
    func fetchOrders() async throws -> [Order] { try result.get() }
}

@MainActor
final class OrderListViewModelTests: XCTestCase {
    func test_취소된_주문은_목록에서_제외된다() async {
        let orders = [
            Order(id: 1, productName: "A", price: 1000, status: .paid),
            Order(id: 2, productName: "B", price: 2000, status: .cancelled)
        ]
        let sut = OrderListViewModel(service: StubOrderService(result: .success(orders)))

        await sut.load()

        XCTAssertEqual(sut.rows.map(\.id), [1])
    }
}
```

`StubOrderService(result: .failure(...))`를 주입하면 오류 메시지 처리도 같은 방식으로 검증된다. ViewModel 테스트는 서버나 시뮬레이터 UI 없이 필터 규칙·오류 처리·포맷팅을 검증한다. `URLSession` 자체를 테스트해야 할 때는 `URLProtocol`을 서브클래싱해 응답을 가로챈다(unit06 참고).

<br>

### 9. 면접·실무 체크포인트

- **아키텍처 선택 기준**: 팀 규모·화면 수·흐름 복잡도·테스트 요구. 과한 계층은 그 자체로 비용
- **MVC → MVVM**: Massive View Controller의 원인은 VC가 생명주기·입력·데이터·전환을 모두 받는 구조. ViewModel은 UIKit 비의존이어야 테스트 가능
- **Coordinator의 이유와 비용**: 화면 전환 소유권 분리로 딥링크·푸시 진입이 단순해지지만, 자식의 보관·제거(`onFinish`)를 직접 관리해야 함
- **공유 상태**: 원본은 한 곳에 두고 화면은 구독. 단방향 흐름은 변경 경로를 하나로 만드는 대신 보일러플레이트가 늘어남
- **모델 분리**: 바뀌는 이유가 다른 DTO·도메인·화면 모델을 나눠 서버 변경을 변환 지점에서 막되, 소규모 앱에서는 합쳐도 됨
- **DI**: 협력자를 외부에서 받아 테스트에서 교체. 생성자 주입이 기본이고, 추상화 대상은 외부 경계만
- 화면 전환의 진입점이 되는 푸시 알림 처리는 **unit09**, 링크 진입은 **unit07**을 참고할 것
