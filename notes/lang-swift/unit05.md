## 제네릭과 associatedtype

**제네릭(Generics)**은 타입을 매개변수화해 "어떤 타입이든 같은 로직으로 처리"하면서도 컴파일 타임 타입 안전성을 유지하는 기법이며, `associatedtype`은 프로토콜 쪽의 제네릭이다. 이 유닛에서는 제약 조건(`where` 절)으로 제네릭을 유용하게 만드는 방법, 조건부 준수, 연관 타입의 제약·추론, 그리고 Swift 5.7 이후 프로토콜을 다루는 두 가지 방식인 **`some`(불투명 타입)과 `any`(existential)**의 차이를 정리한다.

<br>

### 1. 제네릭이 필요한 이유

```swift
// 안티패턴: 타입마다 같은 함수를 복제하거나, Any로 받아 타입 안전성을 버림
func swapInts(_ a: inout Int, _ b: inout Int) { let t = a; a = b; b = t }
func swapAny(_ a: inout Any, _ b: inout Any) { let t = a; a = b; b = t }   // 호출부에서 캐스팅 지옥

// 개선: 타입 매개변수 T — 호출 시점의 구체 타입으로 특수화되며 안전성 유지
func swapValues<T>(_ a: inout T, _ b: inout T) { let t = a; a = b; b = t }

var x = 1, y = 2
swapValues(&x, &y)             // T = Int 로 추론
```

- `<T>`의 `T`를 **타입 매개변수(type parameter)**라 하며, 호출부의 인자로부터 추론됨
- **제네릭이 `Any`보다 나은 이유**: ① 컴파일 타임 타입 검사가 유지되고 ② 캐스팅이 필요 없으며 ③ 컴파일러가 실제 사용된 타입별로 코드를 생성하는 **특수화(specialization)**를 수행할 수 있어, `Any`·existential처럼 박스와 위트니스 테이블을 거치는 간접 호출을 피할 여지가 있다
- `Array<Element>`, `Dictionary<Key, Value>`, `Optional<Wrapped>` 등 표준 라이브러리의 대표 타입도 제네릭 타입임

<br>

### 2. 제약 조건(Constraints)

아무 제약이 없는 `T`로는 비교·해싱·연산을 할 수 없다. 제약을 걸어 "T가 이런 능력을 가진다"고 알려 주어야 그 능력을 쓸 수 있다.

```swift
// 타입 매개변수 제약: T는 Comparable이어야 <를 쓸 수 있다
func largest<T: Comparable>(_ items: [T]) -> T? {
    items.max()
}

// where 절: 더 복잡한 관계 표현 — 두 컬렉션의 요소 타입이 같고 Equatable일 것
func haveSameElements<A: Collection, B: Collection>(_ a: A, _ b: B) -> Bool
    where A.Element == B.Element, A.Element: Equatable {
    a.count == b.count && zip(a, b).allSatisfy { $0 == $1 }
}
```

| **제약 형태**        | **문법 예시**                  | **의미**                                  |
| -------------------- | ------------------------------ | ----------------------------------------- |
| **프로토콜 준수**    | `<T: Hashable>`                | T는 Hashable을 채택해야 함                |
| **클래스 상속**      | `<T: UIView>`                  | T는 UIView 또는 그 서브클래스             |
| **연관 타입 동일성** | `where A.Element == B.Element` | 두 연관 타입이 같은 구체 타입             |
| **연관 타입 준수**   | `where S.Element: Comparable`  | 연관 타입이 프로토콜을 채택               |
| **구체 타입 고정**   | `where Element == String`      | 조건부 extension에서 `Element`(타입 인자 또는 연관 타입)를 특정 구체 타입으로 고정 |

> 💡 제약은 "제한"이 아니라 "**능력 부여**"로 이해하는 편이 정확하다. 제약이 없으면 `T`로 할 수 있는 일은 저장·전달뿐이고, `Comparable` 제약을 거는 순간 `<`, `max()`, `sorted()` 등이 열린다. 필요한 최소 제약만 거는 것이 재사용성을 높인다.

<br>

### 2-1. 조건부 extension과 조건부 준수

제네릭 타입은 타입 인자가 조건을 만족할 때만 기능을 열 수 있다. 열리는 대상에 따라 두 가지로 나뉜다.

| **구분**             | **문법**                                      | **조건이 맞을 때 얻는 것**                 |
| -------------------- | --------------------------------------------- | ------------------------------------------ |
| **조건부 extension** | `extension Stack where Element: Numeric`      | 메서드·프로퍼티 추가                       |
| **조건부 준수**      | `extension Stack: Equatable where Element: Equatable` | 프로토콜 채택 (SE-0143)            |

```swift
struct Stack<Element> { var items: [Element] = [] }

extension Stack where Element: Numeric {                // 조건부 extension
    func sum() -> Element { items.reduce(0, +) }
}

extension Stack: Equatable where Element: Equatable {   // 조건부 준수
    static func == (l: Self, r: Self) -> Bool { l.items == r.items }
}
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-swift/unit05/conditional-conformance.png" width="100%">

그림에서 ①과 ②는 같은 `Stack`이 타입 인자에 따라 다르게 판정되는 모습이다. 표준 라이브러리의 `Array<Element>`도 같은 방식으로 `Element: Equatable`일 때만 `Equatable`을 채택한다. 조건부 준수가 없다면 `[[Int]] == [[Int]]`처럼 중첩된 배열 비교가 컴파일되지 않아, 요소 타입마다 `==`를 따로 만들어야 한다(SE-0143). 조건부 준수는 `Equatable`을 요구하는 모든 제네릭 코드(`contains(_:)`, `firstIndex(of:)` 등)에 해당 타입을 넘길 수 있게 하므로, 메서드만 추가하는 조건부 extension보다 쓰임이 넓다.

| **구분** | **규칙** | **이유·대응** |
| -------- | -------- | ------------- |
| **프로토콜 준수** | 타입당 한 번. 조건이 `Wrapped == Int`와 `Wrapped == String`처럼 서로 겹치지 않아도 두 번째 선언은 오류 (SE-0143) | 요소 타입들이 공통으로 따르는 프로토콜을 만들어 그 프로토콜을 조건으로 건다 |
| **메서드 호출** | 제약이 다른 extension에 같은 이름의 메서드를 둘 수 있다 | 어느 쪽이 불리는지는 호출 지점에서 보이는 제약으로 컴파일 시점에 정해진다 |
| **제네릭 안에서** | `func show<T>(_ s: Stack<T>)` 안에서는 `T`가 `Int`인지 알 수 없어 `Element == Int` extension의 메서드를 부를 수 없다 | 호출 대상이 정적 타입 기준으로 정해지기 때문이다 (unit04 참고) |

<br>

### 3. associatedtype — 프로토콜의 제네릭

프로토콜은 `<T>` 문법을 쓰지 않는다. 대신 **`associatedtype`**으로 "채택 타입이 나중에 정할 타입 자리"를 선언한다. 표준 라이브러리의 `IteratorProtocol.Element`, `Collection.Index`가 대표적이다.

```swift
protocol Container {
    associatedtype Item: Equatable          // 연관 타입에도 제약 가능
    var count: Int { get }
    mutating func append(_ item: Item)
    subscript(i: Int) -> Item { get }
}

struct IntStack: Container {
    // typealias Item = Int  ← append의 매개변수 타입에서 추론되므로 생략 가능
    private var items: [Int] = []
    var count: Int { items.count }
    mutating func append(_ item: Int) { items.append(item) }
    subscript(i: Int) -> Int { items[i] }
}
```

- `Self` 요구사항(예: `Equatable`의 `static func ==(lhs: Self, rhs: Self)`)도 연관 타입처럼 "구체 타입이 정해져야 의미 있는" 요구사항임
- 연관 타입이 있는 프로토콜을 **값의 타입**으로 쓰는 것은 Swift 5.7 전까지 금지되었고, 이를 우회하는 타입 소거 기법은 unit04 참고

연관 타입 선언에는 세 가지를 붙일 수 있고, 각각 채택하는 쪽과 사용하는 쪽에 미치는 영향이 다르다.

| **선언 요소**  | **문법 예시**                                      | **채택 쪽 / 사용 쪽**                                          |
| -------------- | -------------------------------------------------- | -------------------------------------------------------------- |
| **제약**       | `associatedtype Item: Hashable`                    | 채택: Hashable인 타입만 지정 가능 / 사용: `C.Item`에 Hashable 기능을 추가 `where` 없이 사용 |
| **기본값**     | `associatedtype Key: Hashable = String`            | 채택: 지정하지 않으면 기본값 사용                              |
| **where 절**   | `associatedtype Iterator: IteratorProtocol where Iterator.Element == Item` | 연관 타입 사이의 관계를 프로토콜 수준에서 고정 |

```swift
protocol Cache {
    associatedtype Key: Hashable = String   // 기본값
    associatedtype Value
    func value(for key: Key) -> Value?
}
struct ScoreCache: Cache {
    typealias Value = Int                   // Key는 기본값 String
    func value(for key: String) -> Int? { nil }
}
```

**same-type 제약(`A.Item == B.Item`)**은 서로 다른 두 제네릭 값의 연관 타입을 맞춰야 할 때 쓴다. 아래 `merge`는 두 컨테이너의 요소 타입이 같아야 하나의 `[A.Item]`로 합칠 수 있다.

```swift
func merge<A: Container, B: Container>(_ a: A, _ b: B) -> [A.Item]
    where A.Item == B.Item {
    (0..<a.count).map { a[$0] } + (0..<b.count).map { b[$0] }
}
```

제약을 `where A.Item == Int`처럼 구체 타입으로 고정하면 제네릭의 이점이 사라지고 `Int` 컨테이너 전용 함수가 되며, 제약이 여러 개 쌓일수록 시그니처가 읽기 어렵고 호출할 수 있는 타입이 좁아진다. 필요한 관계만 건다.

<br>

### 3-1. 연관 타입 추론과 typealias 명시

채택 타입이 `typealias`를 쓰지 않아도 컴파일러는 **구현한 요구사항의 시그니처에서 연관 타입을 역산**한다(TSPL). `IntStack`에서 `append(_ item: Int)`의 매개변수가 `Item`의 자리이므로 `Item = Int`가 된다. 요구사항이 여러 개면 각각에서 얻은 후보가 모두 일치해야 한다.

| **상황**                                    | **결과**                                                |
| ------------------------------------------- | ------------------------------------------------------- |
| 요구사항들이 같은 타입을 가리킴             | 추론 성공                                               |
| `append(Int)`와 `subscript -> String`       | 후보가 충돌해 프로토콜 준수 실패 (컴파일 오류)          |
| `Item`이 등장하는 구현이 하나도 없음        | 추론할 단서가 없어 실패 (기본값이 있으면 기본값 사용)   |

추론에 기대면 시그니처 변경이 연관 타입을 **조용히** 바꾼다. `append(_ item: Int)`를 `append(_ item: Int64)`로 고치면 `Item`이 `Int64`가 되고, `Item == Int`를 전제한 다른 코드가 컴파일러 오류를 내는 곳은 수정한 곳이 아니라 사용하는 곳이다. `typealias Item = Int`를 명시하면 어긋나는 시점에 채택 선언 바로 그 위치에서 오류가 난다. 그래서 공개 API 타입이나 요구사항이 많은 프로토콜의 채택에서는 연관 타입을 `typealias`로 명시해 두는 편이 안전하다.

<br>

### 3-2. 기본 연관 타입(Primary Associated Type)

Swift 5.7(SE-0346)부터 프로토콜 이름 뒤에 `<...>`로 **기본 연관 타입**을 선언하면, 제네릭 타입처럼 `Container<Int>`로 특정할 수 있다.

```swift
protocol Container<Item> {                // Item을 기본 연관 타입으로 지정
    associatedtype Item: Equatable
    mutating func append(_ item: Item)
}

func fill(_ c: inout some Container<Int>) { c.append(1) }   // where 절 없이 Item == Int 제약
let anyContainers: [any Container<String>] = []             // existential에도 적용 가능
```

> ⚠️ `Container<Int>`는 제네릭 타입 인스턴스화가 아니라 **제약의 축약 표현**이다. `where C.Item == Int`를 짧게 쓴 것이므로, `<C: Container<Int>>` 같은 제약 자리나 `some`·`any` 뒤에서 사용한다. 프로토콜은 여전히 타입 매개변수를 갖지 않는다.

<br>

### 4. some과 any

### 4-1. 동작 원리

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-swift/unit05/some-vs-any.png" width="100%">

그림의 ①은 구체 타입(`Circle`)을 컴파일러만 알고 호출자에게 숨기는 경우, ②는 값마다 박스를 만들어 실행 중에 어떤 타입인지 확인하는 경우다. `any Shape` 값은 **값 버퍼, 메타데이터, 프로토콜 위트니스 테이블(PWT)**을 담은 런타임 박스(existential container)이고, 값 버퍼에 들어가지 않는 큰 값은 별도 할당을 가리킨다(Swift ABI 문서 TypeLayout). 그래서 `any P`는 값을 컨테이너에 박싱하며, 컴파일 타임의 구체 타입 정체성이 사라진다. 디스패치 관점의 비용은 unit04를 참고한다.

| **항목**             | **`some P` (불투명 타입)**                           | **`any P` (existential 타입)**                      |
| -------------------- | ---------------------------------------------------- | --------------------------------------------------- |
| **구체 타입**        | **하나로 고정** — 컴파일러는 알고, 호출자에게는 숨김 | 실행 중 **여러 타입**이 올 수 있음                  |
| **타입 정체성**      | 유지됨 (`Self`·연관 타입 관계 추적)                  | 사라짐 — 값을 컨테이너에 박싱                       |
| **호출 방식**        | 구체 타입을 알아 정적 디스패치·특수화 가능           | 위트니스 테이블을 통한 간접 호출, 박스 비용         |
| **이질적 컬렉션**    | 불가 — `[some P]`의 요소는 모두 같은 타입            | **가능** — `[any P]`에 서로 다른 타입 혼합          |
| **도입 버전**        | 반환 위치 5.1 (SE-0244), 매개변수 위치 5.7 (SE-0341) | 5.6 (SE-0335), 모든 프로토콜에 사용 가능 5.7 (SE-0309) |

```swift
// some: 반환 타입을 숨기되 "항상 같은 하나의 타입"임을 컴파일러가 보장
func makeSequence() -> some Sequence<Int> { [1, 2, 3] }     // 실제로는 [Int]

// 매개변수 위치의 some은 제네릭의 축약 표현
func printAll(_ items: some Collection<String>) { items.forEach { print($0) } }
// 위와 동일: func printAll<C: Collection<String>>(_ items: C)

// any: 서로 다른 구체 타입을 한 배열에 담을 때
let shapes: [any Shape] = [Circle(), Square()]
```

> 💡 SwiftUI의 `var body: some View`가 대표 사례다. 구체 타입(`VStack<TupleView<...>>`)이 수십 줄이라 적을 수 없지만 "항상 같은 하나의 타입"이므로 `some`으로 숨긴다. `body`에는 `@ViewBuilder`가 이미 적용되어 `if` 분기로 다른 뷰를 써도 하나의 타입으로 묶인다. `@ViewBuilder`가 없는 함수나 프로퍼티에서 분기마다 다른 뷰를 `return`하면 "하나의 타입" 조건이 깨져 컴파일 오류가 나고, `@ViewBuilder`나 `AnyView`(타입 소거)가 필요해진다.

<br>

### 4-2. 선택 기준과 함정

| **상황**                                         | **선택**               | **이유**                                      |
| ------------------------------------------------ | ---------------------- | --------------------------------------------- |
| 한 함수 안에서 타입이 하나로 정해짐              | `some` 또는 제네릭     | 타입 관계가 보존되고 박스가 없음              |
| 서로 다른 타입을 한 컬렉션에 담음                | `any`                  | 이질적 타입은 박스가 있어야 보관 가능         |
| 런타임에 구현을 교체해 프로퍼티에 저장 (의존성 주입) | `any` (`let repository: any UserRepository`) | 저장 시점에 구체 타입이 정해지지 않음 |

- **`any` → `some` 전달**: Swift 5.7의 **암묵적 existential 열기(SE-0352)** 덕분에 `any P` 값을 `some P` 매개변수 함수에 그대로 넘길 수 있다. `some P` 매개변수도 제네릭이므로 같은 규칙이 적용된다. "`any`로 보관하다가 처리 함수에서는 `some`으로 받는" 조합이 실무 관용구다.
- **`any` 키워드 필수화는 보류**: `any`는 5.6(SE-0335)에서 도입되었고, 생략을 오류로 만드는 변경은 "미래 언어 모드"로 계획되었다. 언어 조정 그룹(Language Steering Group)이 SE-0335의 소스 비호환 변경을 "미래 언어 버전으로 미룬다"고 결정해, Swift 6 언어 모드에서도 `any` 생략은 허용된다(연관 타입·`Self` 요구사항이 있는 프로토콜은 6.0 컴파일러까지 오류, 6.1부터 경고). `-enable-upcoming-feature ExistentialAny`(5.8 구현)로 강제할 수 있으므로, 처음부터 `any`를 명시해 두면 나중에 필수화되어도 코드를 고칠 일이 없다.

> ⚠️ `any P` 값끼리는 `==`로 비교할 수 없다. `Equatable`은 `Self` 요구사항이라 서로 다른 구체 타입이 섞일 수 있는 existential에서는 성립하지 않기 때문이다(SE-0309). 비교가 필요하면 제네릭(`some`)으로 받거나 `AnyHashable` 같은 타입 소거 래퍼를 쓴다.

<br>

### 5. 면접·실무 체크포인트

| **질문**                                         | **핵심 답변**                                                                       |
| ------------------------------------------------ | ----------------------------------------------------------------------------------- |
| **제네릭이 Any보다 나은 이유는?**                | 컴파일 타임 타입 검사 유지, 캐스팅 불필요, 최적화 시 특수화로 간접 호출을 피할 여지         |
| **조건부 준수란?**                               | 타입 인자가 조건을 만족할 때만 프로토콜을 채택. `Array: Equatable where Element: Equatable` |
| **associatedtype이 무엇인가?**                   | 프로토콜의 타입 자리표시자. typealias·기본값·추론으로 확정                          |
| **연관 타입 추론은 어떻게 동작하나?**            | 구현한 요구사항 시그니처에서 역산. 후보가 충돌하면 실패, 공개 API는 typealias 명시  |
| **some과 any의 차이는?**                         | `some`은 하나의 숨겨진 구체 타입(정적), `any`는 여러 타입을 담는 박스(동적)         |
| **`[any Equatable]` 요소를 비교할 수 있나?**     | 없다. `Self` 요구사항은 existential에서 성립하지 않음                               |
| **where 절은 언제 쓰나?**                        | 연관 타입 간 동일성·준수 등 `<T: P>`로 표현 못 하는 관계                            |
| **기본 연관 타입이란?**                          | `protocol P<Item>` 선언으로 `some P<Int>`·`any P<Int>` 축약 제약을 가능하게 하는 5.7 기능 |

**`some`이 기본, `any`는 이질성이 필요할 때** — 이 판단은 unit04의 디스패치·existential 비용과 직결된다.
