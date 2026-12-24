## 프로토콜 지향 프로그래밍

**프로토콜 지향 프로그래밍(POP, Protocol-Oriented Programming)**은 클래스 상속 대신 **프로토콜 + 확장(extension)**으로 동작을 조합하는 Swift의 핵심 설계 방식이다. 이 유닛에서는 확장 기본 구현이 재사용을 어떻게 대체하는지, 그 뒤에 숨은 **메서드 디스패치** 규칙이 만드는 함정, 프로토콜을 타입으로 쓸 때 필요한 **existential·타입 소거**, 그리고 표준 프로토콜 합성과 의존성 주입 설계를 정리한다.

<br>

### 1. 상속의 한계와 프로토콜의 역할

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-swift/unit04/inheritance-vs-protocol.png" width="100%">

- 클래스 상속은 **단일 상속**이라 여러 능력을 조합하기 어렵다. ①에서 Duck은 Bird와 Fish 중 부모를 하나만 고를 수 있음
- 프로토콜은 "무엇을 할 수 있는가"라는 **요구사항(requirement)**만 정의한다. 값 타입(`struct`), 참조 타입(`class`), 열거형(`enum`) 어디에나 채택할 수 있고 여러 개를 동시에 채택할 수 있어, ②에서는 필요한 능력만 골라 조합함
- 값 타입(`struct`·`enum`)은 상속 자체가 불가능함
- 부모 클래스가 커질수록 자식이 쓰지도 않는 상태와 메서드를 물려받는 **거대 기반 클래스** 문제가 생김

**채택 타입에 따른 차이**

같은 프로토콜을 `struct`가 채택하느냐 `class`가 채택하느냐에 따라 전달 방식이 달라진다. 값 복사와 참조 공유 자체는 unit01에서 다룬다.

| **항목**               | **struct·enum 채택**             | **class 채택**                        |
| ---------------------- | -------------------------------- | ------------------------------------- |
| **대입·전달**          | 값 복사 — 변수마다 독립          | 참조 공유 — 같은 인스턴스를 가리킴    |
| **`mutating` 요구사항** | `mutating`을 붙여 구현해야 함    | `mutating` 없이 구현해도 됨           |
| **공유 가변 상태**     | 생기지 않음 (복사본이 격리됨)    | 한 곳의 변경이 모든 참조에 보임       |

```swift
protocol Counter { var value: Int { get }; mutating func increment() }

struct ValueCounter: Counter {
    var value = 0
    mutating func increment() { value += 1 }
}
final class RefCounter: Counter {
    var value = 0
    func increment() { value += 1 }
}

var a = ValueCounter(); var b = a; b.increment()   // a.value 0, b.value 1
let x = RefCounter();   let y = x; y.increment()   // x.value 1, y.value 1
```

클래스 기반 설계에서 흔한 "다른 곳이 몰래 바꿔 버린 객체" 문제를, 값 타입 + 프로토콜 조합에서는 복사로 격리해 피한다.

> 💡 WWDC 2015 "Protocol-Oriented Programming in Swift"에서 Apple이 제시한 원칙은 "**클래스가 아니라 프로토콜로 시작하라**"다. 표준 라이브러리 자체가 `Equatable`·`Hashable`·`Collection` 같은 프로토콜 계층 위에 구축되어 있다.

<br>

### 2. 확장 기본 구현(Default Implementation)

프로토콜 확장(`extension Protocol`)에 메서드 본문을 작성하면, 채택 타입이 직접 구현하지 않아도 그 구현을 **기본값으로** 사용한다. 상속 없이도 코드를 공유할 수 있는 POP의 핵심 장치다.

```swift
protocol Describable {
    var name: String { get }
    func describe() -> String        // 요구사항
}

extension Describable {
    func describe() -> String {      // 기본 구현
        "이름: \(name)"
    }
}

struct Book: Describable {
    let name: String                 // describe()는 기본 구현 사용
}

struct Movie: Describable {
    let name: String
    func describe() -> String {      // 기본 구현을 덮어씀
        "영화 <\(name)>"
    }
}
```

- 조건부 확장(`extension Collection where Element: Numeric`)으로 **특정 조건을 만족하는 타입에만** 기능을 추가할 수 있음
- 기본 구현은 **다른 프로토콜의 요구사항을 조합**해 만들 수 있음. 예를 들어 `Comparable`의 `<`만 구현하면 `>`, `<=`, `>=`는 표준 라이브러리 확장이 제공함

> ⚠️ 기본 구현이 "덮어쓰기" 되는지는 그 메서드가 **프로토콜 요구사항으로 선언되어 있느냐**에 달려 있다. 확장에만 있고 프로토콜 본문에 없는 메서드는 동적 디스패치 대상이 아니므로, 다음 절 Greeter 예시의 `g.bye()`처럼 채택 타입이 같은 이름을 구현해도 프로토콜 타입으로 호출하면 확장 구현이 실행된다.

<br>

### 3. 메서드 디스패치

### 3-1. 세 가지 디스패치 방식

**메서드 디스패치(method dispatch)**는 호출할 함수의 실제 주소를 언제, 어떻게 결정하는가의 문제다.

| **방식**                | **적용 대상**                                                         | **결정 시점·특징**                  |
| ----------------------- | --------------------------------------------------------------------- | ----------------------------------- |
| **정적(Static/Direct)** | 값 타입 메서드, `final`·`private` 메서드, **프로토콜 확장 전용 메서드** | 컴파일 시점, 가장 빠름, 인라이닝 가능 |
| **테이블(Table)**       | 클래스의 재정의 가능 메서드(vtable), **프로토콜 요구사항**(witness table) | 런타임 테이블 조회, 포인터 한 번    |
| **메시지(Message)**     | `@objc dynamic` 메서드 (Objective-C 런타임)                           | 런타임 셀렉터 탐색, 가장 느림, 스위즐링 가능 |

- 프로토콜 요구사항은 채택 타입마다 생성되는 **프로토콜 위트니스 테이블(Protocol Witness Table)**로 호출되므로, 프로토콜 타입 변수로 불러도 실제 타입의 구현이 실행됨
- 프로토콜 **확장에만 있는 메서드**는 위트니스 테이블에 항목이 없어서, 3-2 예시처럼 프로토콜 타입 변수로 부르면 변수의 **정적 타입**을 기준으로 호출 대상이 정해짐

<br>

### 3-2. 확장 메서드 디스패치 함정

```swift
protocol Greeter {
    func hello() -> String            // ① 요구사항
}
extension Greeter {
    func hello() -> String { "기본 hello" }
    func bye()   -> String { "기본 bye" }     // ② 확장 전용 (요구사항 아님)
}
struct Korean: Greeter {
    func hello() -> String { "안녕하세요" }
    func bye()   -> String { "안녕히 가세요" }
}

let k = Korean()
let g: Greeter = Korean()
k.hello()   // "안녕하세요"   — 정적 타입 Korean
g.hello()   // "안녕하세요"   — 요구사항 → 위트니스 테이블
k.bye()     // "안녕히 가세요" — 정적 타입 Korean
g.bye()     // "기본 bye"     — 요구사항이 아니므로 Greeter 확장 구현으로 고정!
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-swift/unit04/dispatch-compare.png" width="100%">

두 호출의 차이는 화살표의 색에 있다. ①은 런타임에 테이블에서 구현을 찾고, ②는 컴파일 때 이미 확장 구현으로 정해진다.

> ⚠️ 규칙은 하나다. **채택 타입이 덮어쓸 여지가 있는 메서드는 반드시 프로토콜 본문에 요구사항으로 선언**하고, 확장에는 기본 구현만 둔다. 확장 전용 메서드는 "모든 채택 타입에 동일하게 동작하는 유틸리티"로만 쓴다.

클래스도 같은 원리다. `final`·`private`을 붙이면 vtable을 거치지 않는 정적 디스패치가 된다. `internal` 선언(기본 접근 수준)은 Whole Module Optimization이 켜져 있으면 컴파일러가 모듈 안의 모든 재정의를 찾아 보고 `final`로 추론할 수 있다.

<br>

### 4. 프로토콜을 타입으로 쓸 때

### 4-1. existential 컨테이너

`let g: Greeter`처럼 프로토콜을 **값의 타입**으로 쓰면, 컴파일러는 실제 타입을 모르므로 값을 **existential 컨테이너**에 담는다. 이 컨테이너는 값 버퍼(3워드) + 타입 메타데이터 + 위트니스 테이블 포인터로 구성되며, 값의 크기나 정렬이 버퍼를 넘으면 컨테이너가 소유하는 별도 할당에 담긴다(unit01 참고).

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-swift/unit04/existential-container.png" width="100%">

- ①: 3워드 안에 들어가는 값은 버퍼에 그대로 저장됨. **클래스 인스턴스**는 참조 하나라서 항상 여기에 들어가 박싱이 없음
- ②: 버퍼의 크기나 정렬을 넘는 struct는 별도 할당에 담기고, 버퍼에는 그 포인터가 저장됨 (unit01 참고)
- 값 타입을 담아도 보통 값처럼 복사되어 독립적으로 다뤄진다고 이해하면 됨

| **구분** | **내용**                                                                    |
| -------- | --------------------------------------------------------------------------- |
| **장점** | 서로 다른 타입을 **하나의 배열**(`[any Greeter]`)에 섞어 담고 균일하게 호출 |
| **비용** | 큰 값은 별도 할당, 위트니스 테이블을 거치는 간접 호출, 제네릭 제약에 비해 특수화(specialization) 이점을 얻기 어려움 |

크기가 큰 값을 자주 다룬다면 existential 대신 제네릭 제약(`some`·`<T: P>`)을 쓰는 편이 별도 할당과 간접 호출을 줄이는 데 유리하다 (unit05 참고).

existential은 Swift 5.6부터 `any Greeter`로 명시할 수 있다. SE-0335는 `any` 생략을 Swift 6 이후 언어 모드에서 오류로 만들 계획이었으나, 소스 비호환 변경이 미뤄져 Swift 6 언어 모드에서도 생략이 허용된다. `ExistentialAny` 업커밍 기능 플래그(Swift 5.8)로 미리 강제할 수 있다 (unit05 참고).

<br>

### 4-2. 타입 소거(Type Erasure)

`associatedtype`이나 `Self`를 사용하는 프로토콜은 Swift 5.7 이전에는 값의 타입으로 쓸 수 없었다. 컴파일러는 `Protocol 'X' can only be used as a generic constraint because it has Self or associated type requirements` 오류를 냈다. 이때 구체 타입 정보를 지우고 **하나의 구체 래퍼 타입**으로 감싸는 기법이 타입 소거다. 표준 라이브러리의 `AnyHashable`, `AnySequence`, Combine의 `AnyPublisher`가 대표 사례다.

```swift
protocol Storage {
    associatedtype Item
    func save(_ item: Item)
}

struct MemoryStorage: Storage { func save(_ item: String) { print("메모리:", item) } }
struct DiskStorage: Storage   { func save(_ item: String) { print("디스크:", item) } }

// 타입 소거 래퍼: 구체 타입을 클로저 뒤로 숨긴다
struct AnyStorage<Item>: Storage {
    private let _save: (Item) -> Void
    init<S: Storage>(_ base: S) where S.Item == Item {
        _save = base.save            // 구체 타입 S는 여기서 사라짐
    }
    func save(_ item: Item) { _save(item) }
}

let stores: [AnyStorage<String>] = [AnyStorage(MemoryStorage()), AnyStorage(DiskStorage())]
stores.forEach { $0.save("data") }   // 서로 다른 구현을 같은 배열에 담아 호출
```

타입 소거 래퍼를 쓰면 서로 다른 구현을 같은 배열에 담아 호출할 수 있다.

> 💡 Swift 5.7(SE-0309)부터 연관 타입이 있는 프로토콜도 existential로 쓸 수 있고, 기본 연관 타입을 선언하면 `any Storage<String>`처럼 래퍼 없이 쓴다(unit05 참고). 그래도 구체 타입을 숨기는 API(`AnyPublisher`)나 5.7 이전 지원에서는 타입 소거가 유효하다.

<br>

### 5. class 전용 프로토콜 — AnyObject 제약

`protocol P: AnyObject`로 선언하면 클래스만 채택할 수 있고, `struct`·`enum`이 채택하면 컴파일 오류가 난다.

| **필요한 상황**                      | **AnyObject가 하는 일**                                              |
| ------------------------------------ | -------------------------------------------------------------------- |
| **delegate를 `weak`로 보관**         | `weak`는 클래스 인스턴스에만 쓸 수 있으므로 필요함 (unit02 참고)     |
| **인스턴스 동일성이 의미인 타입**    | 복사되면 안 되는 세션·컨트롤러를 값 타입이 채택하지 못하게 막음      |
| **ARC 최적화**                       | 컴파일러가 값 타입이 올 가능성을 가정하지 않아 retain/release가 단순해짐 |

```swift
protocol ProfileDelegate: AnyObject { func didUpdate() }

final class ProfileScreen {
    weak var delegate: ProfileDelegate?   // AnyObject 제약이 있어야 weak 가능
}
```

> ⚠️ 값 타입도 채택해야 하는 범용 프로토콜에는 `AnyObject`를 걸지 않는다. 채택 가능한 타입이 클래스로 줄어들고, 4-1의 existential도 참조 하나만 담게 된다.

<br>

### 6. 표준 라이브러리 프로토콜과 자동 합성

`Equatable`·`Hashable`·`Comparable`·`Codable`은 조건이 맞으면 컴파일러가 구현을 만들어 준다.

| **프로토콜**   | **자동 합성 조건**                                                            | **직접 구현하는 경우**                       |
| -------------- | ----------------------------------------------------------------------------- | -------------------------------------------- |
| **Equatable**  | struct: 저장 프로퍼티 전부 Equatable. enum: 연관값 전부 Equatable (연관값이 없으면 자동) | 일부 프로퍼티(예: `id`)만 비교하고 싶을 때   |
| **Hashable**   | Equatable과 같은 조건                                                         | `==`를 직접 구현했다면 `hash(into:)`도 맞춰 구현 |
| **Comparable** | **raw value가 없는 enum**만 (연관값은 전부 Comparable). struct는 합성 없음    | struct는 `<`를 직접 구현                     |
| **Codable**    | 저장 프로퍼티 전부 Codable                                                    | 키 이름·구조가 모델과 다를 때                |

<br>

### 6-1. Hashable: `==`와 `hash(into:)`의 일관성

계약은 "**같은 두 값은 `hash(into:)`에 같은 값을 같은 순서로 넣어야** 한다"이고, `hash(into:)`에 넣는 요소는 `==`가 비교하는 요소와 같아야 한다.

```swift
struct User: Hashable {
    let id: Int
    let nickname: String
    static func == (l: User, r: User) -> Bool { l.id == r.id }
    func hash(into h: inout Hasher) { h.combine(id) }   // nickname을 넣으면 계약 위반
}
```

`nickname`까지 `combine`하면 `==`가 true인 두 값의 해시가 달라져, 해시로 버킷을 고르는 `Set`·`Dictionary`에서 같은 값이 중복 삽입되거나 조회가 실패할 수 있다 (data-structure unit09 참고).

<br>

### 7. 설계 선택: 상속 vs 프로토콜, 의존성 주입

### 7-1. 상속 vs 프로토콜

| **기준**                     | **클래스 상속**                          | **프로토콜 + 확장**                        |
| ---------------------------- | ---------------------------------------- | ------------------------------------------ |
| **적용 타입**                | 클래스만                                 | **struct·enum·class 모두**                 |
| **다중 조합**                | 불가 (단일 상속)                         | **여러 프로토콜 동시 채택**                |
| **상태(저장 프로퍼티) 공유** | **가능**                                 | 불가 — 확장은 계산 프로퍼티만 추가 가능    |
| **동작 재정의**              | `override` (vtable)                      | 요구사항만 재정의 가능 (witness table)     |
| **테스트 대역(Mock)**        | 서브클래스 필요, `final`이면 불가        | **프로토콜 채택만으로 가능**               |
| **적합한 경우**              | UIKit 서브클래싱, 공통 상태가 많은 계층  | 의존성 추상화, 값 타입 확장, 능력 조합     |

저장 프로퍼티를 공유해야 하면 프로토콜 확장으로는 불가능하므로, 채택 타입이 공통 구조체를 프로퍼티로 보유하는 **컴포지션**으로 해결한다.

<br>

### 7-2. 네트워크 계층 의존성 주입과 테스트

의존성 주입과 단위 테스트를 고려하면 외부 서비스(네트워크·저장소)는 **프로토콜로 추상화하는 것이 기본 선택**이다(다만 모든 의존성에 적용하지는 않는다 — 7-3). 추상화한 뒤 구현을 **밖에서 주입**하면, 호출하는 쪽은 그대로 두고 구현만 바꿔 끼울 수 있다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-swift/unit04/network-di.png" width="100%">

```swift
protocol UserFetching { func fetchUser(id: Int) async throws -> User }

struct APIClient: UserFetching {                       // 실제 구현
    func fetchUser(id: Int) async throws -> User { /* URLSession 호출 */ }
}
struct MockFetcher: UserFetching {                     // 테스트 대역
    var result: Result<User, Error>
    func fetchUser(id: Int) async throws -> User { try result.get() }
}

final class ProfileViewModel {
    private let fetcher: any UserFetching
    init(fetcher: any UserFetching) { self.fetcher = fetcher }   // 생성자 주입
}
// 테스트: ProfileViewModel(fetcher: MockFetcher(result: .failure(TestError.timeout)))
```

서버 없이도 실패·지연 같은 경로를 결정적으로 재현할 수 있다.

<br>

### 7-3. 모든 의존성에 프로토콜을 만들어야 하나

| **프로토콜로 추상화**                           | **구체 타입 그대로**                       |
| ----------------------------------------------- | ------------------------------------------ |
| 네트워크·저장소·시간·난수처럼 테스트에서 바꿔야 함 | 구현이 하나뿐이고 바꿀 이유가 없음         |
| 구현이 둘 이상 (실서버/목/샘플)                 | 순수 계산이나 값 모델 (실제 객체로 바로 테스트) |
| 모듈 경계를 넘는 의존                           | 프로토콜 메서드가 구현 하나의 복사본일 뿐  |

> ⚠️ 프로토콜을 늘리면 파일과 간접 호출이 늘고, 타입으로 쓰는 곳마다 4-1의 existential 비용이 따른다. "교체가 필요한가"를 기준으로 삼고, 필요해진 시점에 추출해도 늦지 않다.

<br>

### 8. 면접·실무 체크포인트

| **질문**                                               | **핵심 답변**                                                                        |
| ------------------------------------------------------ | ------------------------------------------------------------------------------------ |
| **POP가 상속보다 나은 점은?**                          | 값 타입 적용, 다중 조합, 기본 구현으로 코드 공유, 값 복사로 공유 가변 상태 격리      |
| **프로토콜 확장 메서드가 재정의되지 않는 경우는?**     | 요구사항이 아닌 확장 전용 메서드를 프로토콜 타입 변수로 호출할 때 (3-2의 `g.bye()`) — 정적 디스패치 |
| **existential의 비용은?**                              | 큰 값의 별도 할당, 위트니스 테이블 간접 호출, 특수화 이점을 얻기 어려움             |
| **프로토콜을 `AnyObject`로 제한하는 때는?**            | `weak` delegate, 인스턴스 동일성이 필요한 타입. 값 타입은 채택 불가                  |
| **타입 소거는 언제 필요한가?**                         | 연관 타입 프로토콜을 균일한 타입으로 다룰 때. 5.7+에서는 `any P<T>`로 대체 가능한 경우가 많음 |
| **`==`와 `hash(into:)`가 어긋나면?**                   | 같은 값이 다른 버킷에 들어가 `Set` 중복 삽입, 조회 실패                              |

프로토콜을 **제약(generic constraint)**으로 쓰면 정적 디스패치·특수화의 이점을, **타입(existential)**으로 쓰면 이질적 값을 담는 유연성을 얻는다. 이 선택은 unit05에서 `some`과 `any`로 이어진다.
