## 뷰 컨트롤러 생명주기

unit01(앱 생명주기)이 프로세스와 씬 단위의 상태 전이를 다뤘다면, 이 유닛은 **화면 하나(UIViewController)가 생성되어 사라질 때까지 호출되는 콜백**을 다룬다. `viewDidLoad`·`viewWillAppear`·`viewDidAppear`에 어떤 작업을 배치해야 하는지 판단하는 기준이 핵심이다.

<br>

### 1. 뷰 컨트롤러 생명주기가 중요한 이유

UIKit은 화면이 나타나고 사라지는 각 단계를 콜백으로 알려 준다. 잘못된 단계에 작업을 넣으면 중복 실행, 잘못된 레이아웃, 메모리 누수가 발생할 수 있고, 증상은 아래처럼 나타난다.

| **잘못된 배치**                         | **증상**                                                      |
| --------------------------------------- | ------------------------------------------------------------- |
| 목록 로드를 `viewDidLoad`에만 둠        | 상세 화면에서 돌아와도 목록이 갱신되지 않음                   |
| 옵저버 등록을 `viewWillAppear`에 두고 해제 안 함 | 화면을 오갈 때마다 핸들러가 한 번씩 더 실행됨         |
| `viewDidLoad`에서 `view.bounds`로 프레임 계산    | 아직 확정되지 않은 크기로 계산해 레이아웃이 어긋남     |

- "`viewDidLoad`와 `viewWillAppear`의 차이"는 iOS 면접 단골 질문이다. 호출 순서보다 **호출 횟수와 레이아웃 확정 여부**를 기준으로 답한다.
- SwiftUI 프로젝트도 `UIViewControllerRepresentable`이나 기존 UIKit 코드와 섞이므로 이해가 필요하다.

<br>

### 2. 전체 호출 순서

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-ios/unit02/lifecycle-order.png" width="100%">

- `loadView`는 `view` 프로퍼티를 직접 만들거나 스토리보드에서 로드하는 단계다. `viewDidLoad`는 그 직후 인스턴스당 **한 번**만 불리며, 이 시점에는 뷰 계층(서브뷰 구조)은 있지만 아직 화면에 붙지 않아 크기는 확정되지 않았다.
- Appear·Disappear 계열은 **화면이 나타나고 사라질 때마다** 호출된다. 탭 전환, 네비게이션 push/pop 뒤 복귀, 전체 화면(`.fullScreen`) 모달 dismiss 뒤 복귀에서 `viewWillAppear`가 다시 불린다. iOS 13부터 기본인 시트(`.pageSheet`) 모달은 아래 화면이 사라지지 않으므로, 닫아도 아래 화면의 `viewWillAppear`가 불리지 않는다.
- `viewIsAppearing`은 `viewWillAppear` 다음, 레이아웃 콜백 앞에 온다. 같은 `CATransaction` 안에서 불리므로 두 콜백에서 바꾼 내용은 사용자에게 동시에 보인다. `viewWillAppear` 시점에는 트레이트와 지오메트리가 최신이 아니고, `viewIsAppearing`에서는 뷰가 계층에 추가되고 레이아웃된 뒤라 둘 다 정확하다(Apple 문서).
- `viewIsAppearing`은 Xcode 15(iOS 17 SDK)에서 공개 선언됐고, Apple 문서상 iOS 13.0부터 사용할 수 있다(back-deploy). 따라서 iOS 17 미만에서도 호출된다.

목록 → 상세 → 뒤로를 한 번 오갈 때 목록 화면 컨트롤러의 호출 기록은 아래와 같다.

```text
목록 최초 진입  viewDidLoad → viewWillAppear → viewIsAppearing → viewDidAppear
상세 push       (목록) viewWillDisappear → viewDidDisappear
뒤로 pop        (목록) viewWillAppear → viewIsAppearing → viewDidAppear   ← viewDidLoad는 없음
```

목록 컨트롤러는 계속 살아 있으므로 `viewDidLoad`는 1번, `viewWillAppear`는 2번 실행된다.

<br>

### 3. 각 단계의 특징과 배치 기준

| **콜백 (호출 횟수 · 크기 확정)**       | **적합한 작업**                                                       | **부적합한 작업**                              |
| -------------------------------------- | --------------------------------------------------------------------- | ---------------------------------------------- |
| **viewDidLoad**<br>1회 · 아니오        | 서브뷰 추가, 제약 조건 설정, 델리게이트·데이터소스 연결, 최초 데이터 요청 | 프레임 값 계산, 매번 갱신해야 하는 데이터 로드 |
| **viewWillAppear**<br>매번 · 아니오    | 트레이트·크기와 무관한 데이터 재요청(결과로 뷰를 고치는 작업은 `viewIsAppearing`), 옵저버 등록, 네비게이션 바 스타일, 전환 코디네이터가 필요한 alongside 애니메이션 | 크기에 의존하는 계산, 일반 애니메이션 시작, 무거운 네트워크 요청 |
| **viewIsAppearing**<br>매번 · **예**   | 크기·트레이트(다크 모드 등)에 의존하는 뷰 갱신, 초기 스크롤 위치        | 전환 애니메이션 시작                           |
| **viewDidLayoutSubviews**<br>레이아웃마다 · **예** | `cornerRadius`·그라데이션 레이어 프레임 갱신                | 데이터 로드, 제약 조건 추가                    |
| **viewDidAppear**<br>매번 · 예         | 애니메이션 시작, 포커스·키보드 올리기, 화면 노출 로그                   | 초기 UI 구성                                   |
| **viewWillDisappear**<br>매번 · 예     | 키보드 내리기, 편집 내용 임시 저장                                     | 화면 해제로 오해하고 리소스 삭제               |
| **viewDidDisappear**<br>매번 · 예      | 옵저버 해제, 타이머 정지, 재생 중단                                     | 화면이 실제로 해제됐다고 가정하는 작업         |

> 💡 `viewDidLoad`에서 `view.bounds`나 `frame`을 읽어 계산하는 코드는 대표적인 함정이다. 이 시점의 크기는 스토리보드 기본값일 수 있고 아직 화면 크기에 맞춰지기 전이다. 크기는 `viewIsAppearing` 이후에야 정확하다. 오토 레이아웃 제약 조건은 크기와 무관하므로 `viewDidLoad`에서 설정해도 된다.

<br>

### 4. 흔한 함정과 개선

### 4-1. 옵저버 중복 등록

`viewWillAppear`에서 옵저버를 등록하고 해제하지 않으면, 화면이 해제되지 않은 채 오갈 때마다 옵저버가 쌓인다. 목록 → 상세 → 뒤로를 세 번 반복하면 목록 컨트롤러는 계속 살아 있으므로 다음과 같이 된다.

| **방문**   | **등록된 옵저버 수** | **알림 1회당 `refresh` 호출** |
| ---------- | -------------------- | ----------------------------- |
| 첫 진입    | 1                    | 1                             |
| 1번째 복귀 | 2                    | 2                             |
| 2번째 복귀 | 3                    | 3                             |
| 3번째 복귀 | 4                    | 4                             |

위 표는 `viewWillAppear`에서 `addObserver`만 호출한 경우다. 아래처럼 해제를 짝으로 두면 화면을 오가도 옵저버는 1개로 유지된다. 다만 스와이프로 뒤로 가다 취소하면 `viewDidDisappear` 없이 `viewWillAppear`가 다시 불리므로, 등록 직전에 `removeObserver`를 한 번 더 호출하면 이때도 중복되지 않는다.

```swift
// 개선: 등록과 해제를 대칭으로 배치
override func viewWillAppear(_ animated: Bool) {
    super.viewWillAppear(animated)
    NotificationCenter.default.addObserver(
        self, selector: #selector(refresh),
        name: .cartDidChange, object: nil
    )
}

override func viewDidDisappear(_ animated: Bool) {
    super.viewDidDisappear(animated)
    NotificationCenter.default.removeObserver(self, name: .cartDidChange, object: nil)
}
```

- 등록·해제는 **짝이 맞는 콜백**에 둔다: `viewWillAppear` ↔ `viewDidDisappear`. Apple 문서도 `viewWillAppear`에서 등록하고 `viewDidDisappear`에서 해제하는 패턴을 균형 잡힌 콜백의 예로 든다.
- `viewDidLoad` ↔ `deinit` 짝도 가능하다. selector 기반 옵저버는 iOS 9 이상이면 `deinit`에서 직접 해제하지 않아도 된다. 시스템이 다음 발송 때 정리한다(Apple 문서). 다만 이 경우 화면이 보이지 않는 동안에도 알림을 받는다.
- 클로저 기반 `addObserver(forName:object:queue:using:)`는 반환된 토큰을 보관했다가 `removeObserver(_:)`에 넘겨 해제한다.

<br>

### 4-2. 매번 갱신해야 할 데이터를 viewDidLoad에 배치

상세 화면에서 돌아왔을 때 목록이 갱신되지 않는 문제는 대부분 로드 코드가 `viewDidLoad`에만 있기 때문이다. 반대로 `viewWillAppear`에 무거운 요청을 넣으면 탭을 오갈 때마다 요청이 반복된다.

```swift
override func viewDidLoad() {
    super.viewDidLoad()
    configureLayout()            // 1회성: 서브뷰·제약 조건
    viewModel.loadInitial()      // 최초 1회 로드
}

override func viewWillAppear(_ animated: Bool) {
    super.viewWillAppear(animated)
    viewModel.refreshIfStale()   // 마지막 로드 후 일정 시간 지났을 때만 갱신
}
```

<br>

### 4-3. 크기에 의존하는 레이어 설정

```swift
override func viewDidLayoutSubviews() {
    super.viewDidLayoutSubviews()
    // 그라데이션 레이어는 오토 레이아웃 대상이 아니므로 직접 프레임을 맞춘다
    gradientLayer.frame = headerView.bounds
}
```

> ⚠️ `viewDidLayoutSubviews`는 뷰 컨트롤러 뷰의 bounds가 바뀌어 서브뷰를 다시 배치한 뒤마다 호출되므로(Apple 문서) 회전·키보드 등으로 **여러 번** 불린다. 서브뷰 추가나 네트워크 호출은 중복 실행되므로, 프레임 갱신처럼 **멱등한(여러 번 실행해도 결과가 같은) 작업만** 배치한다.

<br>

### 5. 앱 생명주기와의 관계

뷰 컨트롤러의 appear 콜백은 **뷰가 뷰 계층에 들어가고 나올 때** 호출된다. 앱이 백그라운드로 가도 화면의 뷰는 보통 계층에 그대로 있으므로 일반적으로 `viewWillDisappear`가 불리지 않고, 복귀해도 `viewWillAppear`·`viewDidAppear`가 다시 불리지 않는다(문서화된 보장은 아니다). 앱·씬의 상태 전이(unit01)와 뷰 컨트롤러 생명주기는 서로 다른 축이다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-ios/unit02/foreground-return.png" width="100%">

복귀 시점에 해야 할 일(토큰 갱신, 서버 데이터 재조회 등)은 앱 상태 알림을 구독해 처리한다.

```swift
override func viewWillAppear(_ animated: Bool) {
    super.viewWillAppear(animated)
    NotificationCenter.default.addObserver(
        self, selector: #selector(appWillEnterForeground),
        name: UIApplication.willEnterForegroundNotification, object: nil
    )
}

override func viewDidDisappear(_ animated: Bool) {
    super.viewDidDisappear(animated)
    NotificationCenter.default.removeObserver(
        self, name: UIApplication.willEnterForegroundNotification, object: nil
    )
}

@objc private func appWillEnterForeground() {
    viewModel.refreshIfStale()
}
```

- 알림은 앱 전체에 발송되므로, **현재 화면이 아닌** 컨트롤러도 옵저버가 살아 있으면 알림을 받아 보이지 않는 화면 뒤에서 네트워크 요청이나 UI 갱신을 한다. 위 코드처럼 `viewWillAppear` ↔ `viewDidDisappear`로 구독 구간을 화면에 보이는 동안으로 한정하면 이 문제가 생기지 않는다. 앱이 백그라운드로 가도 `viewDidDisappear`는 일반적으로 불리지 않으므로 구독은 유지된다.
- `viewDidLoad`에서 구독했다면 핸들러 안에서 `isViewLoaded && view.window != nil`로 화면이 보이는지 확인한 뒤 작업한다.
- 백그라운드 전환 자체의 처리와 씬 단위 알림은 unit01을 참고한다.

<br>

### 6. 컨테이너 뷰 컨트롤러와 자식 생명주기

`UINavigationController`·`UITabBarController`처럼 다른 뷰 컨트롤러를 담는 컨테이너는 자식의 Appear 콜백을 **대신 전달**한다. 직접 컨테이너를 만들 때는 아래 순서를 지켜야 자식이 올바른 콜백을 받는다.

```swift
func embed(_ child: UIViewController, in container: UIView) {
    addChild(child)                       // 1. 부모-자식 관계 등록
    container.addSubview(child.view)      // 2. 뷰 계층에 추가
    child.view.frame = container.bounds
    child.didMove(toParent: self)         // 3. 이동 완료 통보
}

func remove(_ child: UIViewController) {
    child.willMove(toParent: nil)         // 1. 제거 예고
    child.view.removeFromSuperview()      // 2. 뷰 계층에서 제거
    child.removeFromParent()              // 3. 관계 해제
}
```

| **단계**                  | **왜 이 순서인가**                                                                     |
| ------------------------- | -------------------------------------------------------------------------------------- |
| 1. `addChild`             | 부모-자식 관계를 먼저 만들어야, 뒤이어 뷰가 계층에 들어갈 때 부모가 자식에게 콜백을 전달할 수 있다. 자식에게 `willMove(toParent:)`도 자동으로 보낸다 |
| 2. `addSubview`           | 관계가 있는 상태에서 뷰를 넣어야 부모가 appear 콜백을 제대로 전달한다                         |
| 3. `didMove(toParent:)`   | 크기까지 맞춘 뒤 "이동 끝"을 알려, 자식이 부모 크기에 의존한 작업을 시작할 수 있게 한다 |

- `addChild` 없이 `view`만 추가하면 부모가 이벤트를 전달할 자식으로 인식하지 못한다. 뷰가 화면에 붙을 때 `viewWillAppear`가 불리더라도 부모의 콜백 순서와 맞는다는 보장이 없고, 회전·크기 변화(`viewWillTransition`)는 전달되지 않는다. 부모의 자식 목록에도 없어서 별도로 강한 참조를 두지 않으면 컨트롤러가 먼저 해제될 수 있다.
- `UIPageViewController`처럼 자식이 자주 교체되는 구조에서 이 규칙을 어기면 메모리 누수와 콜백 누락이 함께 생긴다.
- 제거는 역순이다. `willMove(toParent: nil)`로 예고하고, 뷰를 뺀 다음, `removeFromParent()`로 관계를 끊는다.

<br>

### 7. deinit이 호출되지 않는 경우 — 순환 참조

`deinit`은 뷰 컨트롤러를 가리키는 참조가 모두 해제되었을 때만 호출된다. 그래서 뷰 컨트롤러가 pop된 뒤에도 `deinit`이 찍히지 않으면 **강한 참조 순환**을 의심한다. 가장 흔한 원인은 클로저가 `self`를 강하게 붙잡는 경우다.

```swift
// 안티패턴: viewModel → onUpdate 클로저 → self → viewModel 순환
viewModel.onUpdate = {
    self.tableView.reloadData()
}

// 개선: 약한 참조로 순환 차단
viewModel.onUpdate = { [weak self] in
    self?.tableView.reloadData()
}
```

`[weak self]`는 `self`가 먼저 해제되면 `nil`이 되어 `self?` 호출을 건너뛰고, `[unowned self]`는 해제된 뒤 접근하면 런타임 오류로 앱이 종료된다. `viewModel.onUpdate`처럼 `self`가 아닌 객체가 클로저를 쥐면 화면이 닫힌 뒤에도 클로저가 호출될 수 있으므로 `weak`가 안전하고, 수명이 함께 끝난다는 보장이 없으면 `unowned`를 쓰지 않는다(상세는 lang-swift unit02 참고).

- 반복 타이머(`repeats: true`)는 `invalidate()`할 때까지 타겟을 강하게 보유하므로, `viewDidDisappear`처럼 화면을 벗어나는 시점에 `invalidate()`하지 않으면 뷰 컨트롤러가 해제되지 않는다.
- 델리게이트 프로퍼티는 `weak var delegate: SomeDelegate?`로 선언해 부모와 자식이 서로를 강하게 잡지 않도록 한다.
- Xcode의 Memory Graph Debugger로 해제되지 않은 인스턴스와 참조 경로를 확인할 수 있고, `deinit`에 `print`를 넣어 두면 화면을 닫았는데 로그가 찍히지 않는 경우를 바로 알아챈다.

<br>

### 8. 면접·실무 체크포인트

| **질문**                                    | **핵심 답변**                                                                     |
| ------------------------------------------- | --------------------------------------------------------------------------------- |
| **viewDidLoad vs viewWillAppear 차이는?**    | 호출 횟수(1회 vs 매번)와 용도(초기 구성 vs 복귀 시 데이터 재요청)                           |
| **viewDidLoad에서 frame을 읽으면 안 되는 이유는?** | 뷰 계층은 만들어졌어도 아직 화면에 붙기 전이라 크기가 부정확함. `viewIsAppearing` 이후에 읽어야 함 |
| **애니메이션은 어디서 시작하는가?**          | `viewDidAppear`. 그 전에는 화면 전환 애니메이션과 겹침                             |
| **옵저버 등록·해제 위치는?**                | `viewWillAppear` ↔ `viewDidDisappear`로 대칭 배치                                  |
| **포그라운드 복귀 시 viewWillAppear가 불리나?** | 일반적으로 불리지 않음. appear 콜백은 뷰 계층 변화에 반응하므로 앱 상태 알림을 구독해 처리    |
| **`weak`와 `unowned`는?**                   | `weak`는 해제 시 `nil`, `unowned`는 해제 뒤 접근하면 크래시. 수명 보장이 없으면 `weak` |
| **deinit이 안 불리면?**                     | 클로저·타이머·델리게이트의 강한 참조 순환을 의심하고 Memory Graph로 확인           |

- 앱 전체가 백그라운드로 내려갈 때의 처리는 **unit01**, 메모리 경고 시 뷰 컨트롤러가 해야 할 일은 **unit03**, 셀 단위 재사용 생명주기는 **unit04**를 참고한다.
