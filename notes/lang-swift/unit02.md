## ARC와 순환 참조

Swift는 클래스 인스턴스의 메모리를 **ARC(Automatic Reference Counting, 자동 참조 계수)**로 관리한다. 컴파일러가 `retain`/`release`를 코드에 삽입하고, 참조 카운트가 0이 되면 인스턴스를 바로 해제한다. 대신 서로를 강하게 붙잡는 **순환 참조(Retain Cycle)**는 스스로 끊지 못하므로, `weak`·`unowned`와 클로저 캡처 리스트로 소유 방향을 직접 설계해야 한다.

<br>

### 1. ARC의 동작 원리

ARC가 없던 시절에는 개발자가 `retain`/`release` 호출을 직접 짝 맞춰야 했다. `release`를 빠뜨리면 누수가 생기고, 너무 일찍 하면 해제된 객체에 접근한다. ARC는 이 호출을 컴파일러가 대신 넣어 준다. 카운트 증감 코드는 **컴파일 시점에 삽입**되므로 런타임에 별도의 수집 스레드가 돌지 않는다.

| **단계**                         | **카운트 변화**              |
| -------------------------------- | ---------------------------- |
| 인스턴스 생성                    | 강한 참조 1개 → 카운트 1     |
| 강한 참조가 하나 늘어남          | +1                           |
| 강한 참조가 사라짐               | −1                           |
| 카운트가 0이 되는 순간           | **즉시** `deinit` 호출, 메모리 해제 |

```swift
final class Session {
    let id: Int
    init(id: Int) { self.id = id; print("init \(id)") }
    deinit { print("deinit \(id)") }
}

var a: Session? = Session(id: 1)   // rc = 1
var b = a                          // rc = 2
a = nil                            // rc = 1 → 아직 살아 있음
b = nil                            // rc = 0 → "deinit 1" 출력
```

| **항목**       | **ARC (Swift)**                       | **추적 GC (Java 등)**                |
| -------------- | ------------------------------------- | ------------------------------------ |
| **해제 시점**  | 카운트 0이 되는 **즉시** (결정적)     | GC 실행 시점 (비결정적)              |
| **비용 위치**  | 참조를 복사·해제할 때마다 카운트 증감 | 주기적 힙 탐색, 일시 정지(STW) 가능  |
| **순환 참조**  | **회수 불가** — 개발자가 끊어야 함    | 도달 불가능하면 자동 회수            |

> 💡 "ARC는 GC인가?"에는 "참조 카운팅 기반 자동 메모리 관리이지만, 추적 GC처럼 도달 가능성을 분석하지 않고 컴파일러가 삽입한 코드로 동작하므로 순환 참조를 스스로 해결하지 못한다"고 답한다. 값 타입은 ARC 대상이 아니다(unit01 참고).

<br>

### 2. 순환 참조(Retain Cycle)

두 인스턴스가 **서로를 강한 참조로 붙잡으면** 바깥 참조를 모두 끊어도 카운트가 0이 되지 않는다. Swift에서 메모리 누수가 생기는 가장 흔한 원인이다.

```swift
final class Person {
    let name: String
    var apartment: Apartment?
    init(name: String) { self.name = name }
    deinit { print("Person 해제") }
}
final class Apartment {
    let unit: String
    var tenant: Person?          // ← 강한 참조: 순환 발생
    init(unit: String) { self.unit = unit }
    deinit { print("Apartment 해제") }
}

var p: Person? = Person(name: "kim")
var apt: Apartment? = Apartment(unit: "101")
p!.apartment = apt
apt!.tenant = p
p = nil; apt = nil               // 아무것도 출력되지 않음 → 누수
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-swift/unit02/retain-cycle.png" width="100%">

그림에서 두 상자의 `rc`가 모두 1로 남는다. 서로 가리키는 화살표가 상대의 카운트를 1씩 붙잡고 있기 때문이다.

<br>

### 3. 순환을 끊는 도구 — weak와 unowned

**strong(기본)**은 카운트를 +1 하며 대상이 해제되지 않게 막는다. `weak`와 `unowned`는 카운트를 올리지 않는다. 둘의 차이는 **대상이 먼저 사라졌을 때** 나타난다.

| **항목**         | **weak**                                   | **unowned**                                  |
| ---------------- | ------------------------------------------ | -------------------------------------------- |
| **대상 해제 시** | 자동으로 **nil**이 됨                      | 접근하면 **크래시**                          |
| **선언 타입**    | 옵셔널 (`weak var`)                        | 비옵셔널 가능 (`let`도 가능)                 |
| **쓰는 때**      | 상대가 **먼저 사라질 수 있을 때**          | 상대 수명이 **나와 같거나 더 길다고 확신할 때** |
| **예시**         | delegate, 자식 → 부모                      | 신용카드 → 고객 (카드는 고객 없이 존재 불가) |

- `weak`가 옵셔널이어야 하는 이유는 해제 시점에 런타임이 값을 `nil`로 바꾸기 때문이다. 그래서 전통적으로 `var`로만 선언할 수 있었다. 이 제약을 푸는 `weak let`은 SE-0481로 승인되어 Swift 6.3에 구현됐다. 그 이전 버전에서는 `weak var`만 쓴다.
- 위 예시에서 `Apartment.tenant`를 `weak var tenant: Person?`으로 바꾸면 순환이 끊어져 두 `deinit`이 모두 호출된다.

> ⚠️ `unowned`는 "이 참조를 쓸 때 상대가 반드시 살아 있다"는 **개발자의 약속**이다. 깨지면 `Fatal error: Attempted to read an unowned reference but the object was already deallocated`로 즉시 크래시한다. 확신이 없으면 `weak`를 쓰고 옵셔널 바인딩으로 처리한다(unit03 참고).

<br>

### 3-1. weak는 어떻게 nil이 되는가 — 사이드 테이블

Swift 런타임은 객체 헤더에 카운트를 직접 저장한다(inline). 객체는 처음에는 **사이드 테이블 없이** 시작하고, **weak 참조가 처음 만들어지는 순간** 사이드 테이블을 얻는다. 한 번 얻은 사이드 테이블은 사라지지 않는다. weak 변수는 객체가 아니라 이 사이드 테이블을 가리킨다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-swift/unit02/weak-nil-states.png" width="100%">

마지막 strong 참조가 사라지면 객체는 `deinit`되고, 그 뒤 weak 변수를 읽으면 `nil`이 된다. 객체가 `deinit`된 뒤에도 사이드 테이블은 남아 있어서 weak 변수가 "이미 해제됨"을 알 수 있다.

- strong 참조는 헤더의 카운트만 증감하지만, weak 참조는 사이드 테이블 할당과 한 단계 더 거친 접근이 필요하다. 그래서 weak를 남발하기보다 소유 방향이 분명한 곳에만 쓴다.
- unowned는 사이드 테이블을 만들지 않아 가볍지만, 대상이 사라졌을 때 `nil`로 알려 주는 안전장치도 없다.

<br>

### 3-2. delegate 패턴과 weak

UIKit의 delegate가 관례적으로 `weak var delegate`인 이유가 순환 방지다. 뷰 컨트롤러가 객체를 강하게 소유하고 그 객체가 다시 delegate(뷰 컨트롤러)를 강하게 잡으면 순환이 된다.

```swift
protocol DataLoaderDelegate: AnyObject {      // weak를 쓰려면 클래스 전용 프로토콜이어야 함
    func didLoad(_ data: [String])
}

final class DataLoader {
    weak var delegate: DataLoaderDelegate?     // 자식 → 부모는 weak
    func load() { delegate?.didLoad(["a", "b"]) }
}
```

**delegate가 예상보다 일찍 사라질 때.** weak는 소유권을 주지 않으므로 **다른 누군가가 delegate를 강하게 쥐고 있어야** 한다. 아무도 쥐지 않으면 할당 직후 해제되어 `delegate`가 `nil`이 되고, `delegate?.didLoad`는 조용히 아무 일도 하지 않는다.

```swift
let loader = DataLoader()
loader.delegate = Handler()        // 임시 객체: 쥐는 곳이 없어 곧바로 해제 → delegate == nil

final class Screen {
    let loader = DataLoader()
    let handler = Handler()        // 소유자가 handler를 강하게 보관
    init() { loader.delegate = handler }
}
```

해결은 delegate 객체를 **소유자의 프로퍼티로 보관**하는 것이다. 보통은 delegate가 뷰 컨트롤러 같은 이미 살아 있는 객체이므로 문제가 드러나지 않고, 별도의 헬퍼 객체를 delegate로 쓸 때 자주 생긴다.

> 💡 `weak`는 클래스 인스턴스에만 붙일 수 있으므로 delegate 프로토콜은 `AnyObject`를 상속해 클래스 전용으로 제한해야 한다. 빠뜨리면 `'weak' must not be applied to non-class-bound protocol` 컴파일 오류가 난다.

<br>

### 4. 클로저와 캡처 리스트

### 4-1. 클로저가 만드는 순환

클로저는 클래스처럼 **참조 타입**이고, 본문에서 쓰는 외부 변수를 **캡처(capture)**해 강하게 붙잡는다. 인스턴스가 클로저를 프로퍼티로 저장하고 그 클로저가 `self`를 캡처하면 `self → 클로저 → self` 순환이 생긴다.

```swift
final class Downloader {
    var onComplete: (() -> Void)?
    var progress = 0

    func start() {
        onComplete = {
            self.progress = 100          // self 강한 캡처 → self → onComplete → self 순환
        }
    }
    deinit { print("Downloader 해제") }
}
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-swift/unit02/closure-cycle.png" width="100%">

순환의 조건은 두 가지다. **self가 클로저를 쥐고** 있어야 하고, **클로저가 self를 쥐어야** 한다. 한쪽이 없으면 순환이 아니다.

<br>

### 4-2. escaping과 non-escaping

클로저를 함수 인자로 받을 때 두 종류로 나뉜다.

| **구분**          | **정의**                                        | **self 표기**                          |
| ----------------- | ----------------------------------------------- | -------------------------------------- |
| **non-escaping**  | 함수가 반환되기 **전에** 호출이 끝남 (기본값)    | `self.` 없이 써도 됨                   |
| **escaping** (`@escaping`) | 함수가 반환된 **뒤에** 호출될 수 있음 | `self.`를 직접 쓰거나 캡처 리스트에 `self` 포함 |

non-escaping 클로저는 저장하거나 반환 뒤에 호출할 수 없고, 컴파일러가 이를 오류로 막는다. 그래서 호출이 함수 안에서 끝난다는 것이 보장되고, 어떤 객체도 이 클로저를 오래 쥘 수 없어 `self → 클로저` 경로가 생기지 않는다. 순환 위험이 없으니 `self.`를 생략해도 된다. escaping 클로저는 프로퍼티 등에 저장될 수 있으므로 `self.`를 써서 "여기서 self를 붙잡는다"는 것을 코드에 드러내게 한다.

`DispatchQueue.main.async { ... }`처럼 클로저가 escaping이어도 **self가 그 클로저를 쥐지 않으면** 순환은 없다. 큐가 실행 후 클로저를 버리면 참조도 풀린다. 다만 클로저가 오래 살아남으면 `self`의 해제가 그만큼 미뤄진다. "순환 여부"와 "수명 연장 여부"를 나누어 판단한다.

<br>

### 4-3. 캡처 리스트로 해결

클로저 앞 대괄호 `[weak self]` / `[unowned self]`가 **캡처 리스트(capture list)**로, 캡처 방식을 지정한다.

```swift
func start() {
    onComplete = { [weak self] in
        guard let self else { return }   // Swift 5.7+: 축약 바인딩으로 self 승격
        self.progress = 100
    }
}
```

- `[weak self]`로 캡처하면 클로저 안의 `self`가 옵셔널이 되므로 `guard let self`로 풀어 쓴다. 실행 시점에 이미 해제됐으면 조용히 빠져나간다.
- `[unowned self]`는 언래핑이 필요 없지만 `self`가 먼저 해제되면 크래시한다. 클로저 수명이 `self`와 같거나 더 짧다고 **확실**할 때만 쓴다.
- 캡처 리스트는 값을 **클로저 생성 시점에** 복사한다. `[x]`처럼 값 타입을 넣으면 그 순간의 값이 고정된다.

<br>

### 4-4. lazy var와 저장된 클로저

`lazy var`는 처음 접근할 때 초기화 코드가 실행되어 결과가 프로퍼티에 저장된다. 이때 저장되는 값이 **클로저 자체**이면 4-1과 같은 순환이 생긴다.

```swift
final class Card {
    var title = "card"

    lazy var render: () -> String = { self.title }          // 클로저를 저장 + self 캡처 → 순환
    lazy var safeRender: () -> String = { [weak self] in self?.title ?? "" }
    lazy var upper: String = { self.title.uppercased() }()  // 즉시 실행 후 결과값만 저장 → 순환 없음
}
```

`upper`는 끝에 `()`가 붙어 클로저를 바로 호출하고 결과 문자열만 저장한다. 클로저가 남지 않으니 순환이 없다.

| **회피 방법**                         | **쓰는 때**                                   |
| ------------------------------------- | --------------------------------------------- |
| 캡처 리스트 `[weak self]`             | 클로저를 오래 저장해야 할 때                  |
| 필요한 값만 캡처 `[title = self.title]` | self 전체가 아니라 값 몇 개만 쓸 때          |
| 사용 후 `onComplete = nil`            | 한 번 호출되고 끝나는 콜백                    |
| 클로저 대신 delegate·메서드 호출      | 콜백이 구조적으로 부모에게 돌아가는 경우      |

<br>

### 5. 콜백을 등록하는 API — Timer, NotificationCenter, Combine, Task

Timer와 NotificationCenter는 **등록한 쪽이 아니라 시스템이 타깃이나 클로저를 쥐고**, Combine은 `self`가 보관한 구독이 클로저를 쥔다. 누가 무엇을 쥐는지 보면 대응이 정해진다.

| **API**                      | **누가 무엇을 쥐나**                                   | **대응**                                  |
| ---------------------------- | ------------------------------------------------------ | ----------------------------------------- |
| **Timer** (target 방식)      | 타이머가 `target`을 invalidate 전까지 강하게 쥠        | `invalidate()`                            |
| **Timer** (block 방식)       | RunLoop → 타이머 → 클로저                              | `[weak self]` + `invalidate()`            |
| **NotificationCenter** (block) | 센터가 블록을 `removeObserver` 전까지 강하게 쥠      | `[weak self]` + `removeObserver`          |
| **Combine `sink`**           | `self`가 보관한 `AnyCancellable` → 구독 → 클로저       | 클로저에서 `[weak self]`                  |

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-swift/unit02/timer-chain.png" width="100%">

**Timer는 `weak self`만으로 부족하다.** 타이머를 RunLoop가 쥐므로 타이머 자체가 계속 살아 있다. target 방식은 타이머가 `self`를 강하게 쥐어 `weak`를 쓸 자리가 없고, block 방식에서 `[weak self]`를 쓰면 `self`는 해제되지만 반복 타이머는 RunLoop에 남아 계속 발화한다. 어느 쪽이든 `invalidate()`가 RunLoop의 참조를 끊는 유일한 방법이다.

**invalidate는 `deinit`에서 부르면 늦다.** target 방식에서는 타이머가 `self`를 쥐고 있어 `deinit`이 아예 호출되지 않는다. 화면이 사라지는 시점(예: UIKit의 `viewWillDisappear`)이나 작업을 끝내는 시점에 호출한다.

**Combine은 `self`가 구독을 보관하므로 `sink` 클로저에서 `[weak self]`가 필요하다.** `self`가 `AnyCancellable`을 보관하는데 클로저가 `self`를 강하게 캡처하면 `self → cancellables → 구독 → 클로저 → self` 순환이 된다(구독 수명과 `AnyCancellable` 보관은 mobile-ios unit09 참고).

<br>

### 6. Task와 self 캡처

`Task { ... }`는 실행이 끝나면 클로저를 곧바로 해제한다. 그래서 `self`를 강하게 잡아도 **Task가 끝나는 순간 순환이 풀리고**, 짧은 Task에는 `[weak self]`가 거의 필요 없다. 순환이 문제 되는 경우는 **Task를 프로퍼티로 저장하고 오래 도는 작업**(반복 폴링, `for await` 등)이다. Task가 끝나지 않으면 `self → task → self`가 유지되어 `deinit`이 호출되지 않는다.

```swift
final class Poller {
    private var task: Task<Void, Never>?

    func start() {
        task = Task { [weak self] in
            while !Task.isCancelled {
                try? await Task.sleep(nanoseconds: 5_000_000_000)
                guard let self else { return }   // 매 반복마다 살아 있는지 확인
                await self.refresh()
            }
        }
    }
    func stop() { task?.cancel() }
    deinit { task?.cancel() }
    func refresh() async { /* ... */ }
}
```

`[weak self]`로 순환을 끊어야 `deinit`이 호출되고, 그 안에서 `cancel()`로 남은 작업을 멈출 수 있다. 취소의 동작 방식은 unit06을 참고한다.

> 💡 `guard let self`는 그 아래 범위 동안 `self`를 강하게 쥔다. 위 코드는 `sleep` **뒤에** 풀어서, 긴 대기 중에는 `self`를 쥐지 않도록 했다.

<br>

### 7. 누수 진단과 예방 습관

- **`deinit`에 로그**를 남겨 화면을 닫았을 때 실제로 해제되는지 확인하는 것이 가장 빠른 검증이다.
- Xcode **Memory Graph Debugger**로 살아 있는 인스턴스와 그것을 붙잡는 참조 경로를 본다.
- Instruments의 **Leaks**·**Allocations**로 장시간 사용 중 누수를 추적한다.
- 설계 단계에서 **소유자를 하나만** 정하고 나머지 방향은 `weak`로 둔다. 부모 → 자식은 strong, 자식 → 부모는 weak.

<br>

### 8. 면접·실무 체크포인트

| **질문**                                    | **핵심 답변**                                                                                   |
| ------------------------------------------- | ----------------------------------------------------------------------------------------------- |
| **ARC와 GC의 차이는?**                      | 컴파일러가 삽입한 카운트 증감으로 즉시·결정적 해제. 순환 참조는 스스로 못 끊음                  |
| **weak와 unowned의 차이는?**                | 둘 다 카운트 미증가. weak는 해제 시 nil(옵셔널), unowned는 크래시(비옵셔널 가능)                |
| **weak는 어떻게 nil이 되나?**               | weak 참조가 생기면 객체가 사이드 테이블을 얻고, weak 변수는 그것을 가리킴. 객체가 해제되면 읽을 때 nil |
| **delegate를 weak로 두는 이유는?**          | 부모가 자식을 강하게 소유하므로 자식 → 부모까지 강하면 순환. delegate를 쥐는 소유자는 따로 있어야 함 |
| **모든 클로저에 [weak self]가 필요한가?**   | 아니다. self가 클로저를 쥐지 않으면(non-escaping, 즉시 실행·폐기) 순환이 없음                    |
| **Timer는 weak self로 충분한가?**           | 아니다. RunLoop가 타이머를 쥐므로 `invalidate()`가 필요. `deinit`이 아니라 화면 이탈 시점에 호출 |
| **Task에서 self 캡처는?**                   | Task가 끝나면 풀림. 저장된 장기 Task면 `[weak self]` + 취소                                      |

옵셔널이 된 `weak self`를 안전하게 다루는 방법은 unit03(옵셔널 처리 전략)에서 이어진다.
