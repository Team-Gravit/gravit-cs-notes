## 값 타입 vs 참조 타입

Swift의 모든 타입은 **값 타입(Value Type)**과 **참조 타입(Reference Type)** 중 하나로 동작하며, `struct`와 `class` 중 무엇을 고르느냐가 복사 비용·소유권·동시성 안전성을 결정한다. 이 유닛에서는 두 타입의 메모리 동작과 "같다"의 의미, 복사 비용을 숨기는 **Copy-on-Write(COW)**, `inout`과 배타적 접근, 동시성에서의 한계, 그리고 선택 기준을 정리한다.

<br>

### 1. 값 타입과 참조 타입의 차이

| **구분** | **해당 타입** | **대입·전달 시** |
| --- | --- | --- |
| **값 타입** | `struct`, `enum`, 튜플, `Int`·`String`·`Array`·`Dictionary` 등 | **값 자체가 복사**됨 |
| **참조 타입** | `class`, `actor`, 클로저 | **주소(참조)만 복사**되어 같은 인스턴스를 공유함 |

```swift
struct PointValue { var x = 0 }
final class PointRef { var x = 0 }

var v1 = PointValue()
var v2 = v1          // 값 복사 → 서로 독립
v2.x = 10
print(v1.x)          // 0

let r1 = PointRef()
let r2 = r1          // 참조 복사 → 같은 인스턴스
r2.x = 10
print(r1.x)          // 10 (r1도 함께 바뀜)
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-swift/unit01/value-vs-reference.png" width="100%">

> 💡 `let`으로 선언한 값 타입은 내부 프로퍼티까지 전부 불변이지만, `let`으로 선언한 참조 타입은 **참조만 고정**될 뿐 내부 프로퍼티는 여전히 바꿀 수 있다. 위 예시에서 `r2`가 `let`인데도 `r2.x = 10`이 가능한 이유다.

<br>

### 1-1. "같다"의 두 가지 의미 — `==`와 `===`

| **연산자** | **묻는 것** | **쓸 수 있는 대상** |
| --- | --- | --- |
| **`==`** | 값이 같은가 | `Equatable`을 채택한 타입 (struct·enum·class 모두) |
| **`===`** | 같은 인스턴스인가 (정체성) | 참조 타입(class·actor) 인스턴스만 |

- 값 타입에는 정체성이 없다. 복사본은 원본과 별개의 값이므로 "값이 같은가"만 의미가 있고, `===`는 쓸 수 없다
- 참조 타입은 두 질문이 갈린다. 서로 다른 인스턴스인데 `==`가 `true`일 수 있고, `===`가 `true`이면 같은 인스턴스를 가리키는 것이다
- `==`는 타입이 정한 규칙이다. `Equatable`을 채택하고 구현하기 전까지 class에는 `==`가 없다
- `Hashable`도 같은 원칙이다. `==`가 `true`인 두 값은 같은 해시를 내야 하므로 `==`와 `hash(into:)`에는 같은 프로퍼티를 쓴다. 어긋나면 `Set`·`Dictionary`에서 같은 값을 찾지 못할 수 있다

```swift
final class User: Equatable {
    let id: Int
    var name: String
    init(id: Int, name: String) { self.id = id; self.name = name }
    static func == (l: User, r: User) -> Bool { l.id == r.id }   // id만 비교하기로 정함
}
let a = User(id: 1, name: "kim"), b = User(id: 1, name: "lee")
a == b      // true  (값 규칙: id가 같다)
a === b     // false (서로 다른 인스턴스)
```

<br>

### 2. 메모리와 성능 관점

### 2-1. 저장 위치와 참조 카운팅

| **구분** | **저장 위치** | **비용** |
| --- | --- | --- |
| **값 타입** | 보통 스택 또는 소유자(컨테이너·구조체) 안에 인라인 | 할당·해제가 빠르고 참조 카운트 불필요 |
| **참조 타입** | 힙 | ARC가 참조 카운트를 원자적으로 증감 (unit02 참고) |

- 값 타입이라도 내부에 참조 타입 프로퍼티가 있으면 복사할 때 그 참조의 카운트가 올라가므로 완전히 "공짜"는 아니다

> ⚠️ 값 타입이 항상 스택에 있는 것은 아니다. 탈출 클로저에 캡처되거나 프로토콜 타입(existential)에 담겨 인라인 버퍼에 들어가지 않는 크기면 힙에 박싱(boxing)된다. "struct = 스택"은 경향일 뿐 보장이 아니다.

<br>

### 2-2. 값 타입의 복사 비용과 Copy-on-Write

배열처럼 큰 값 타입을 대입할 때마다 전체를 복사하면 성능이 무너진다. 표준 라이브러리의 `Array`·`Dictionary`·`Set`·`String`은 **Copy-on-Write(COW, 쓰기 시 복사)**로 이 문제를 해결한다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-swift/unit01/cow-steps.png" width="100%">

- ①에서 변수만 둘이고 버퍼는 하나다. 대입은 버퍼 참조만 공유하므로 O(1)이다
- ②에서 쓰려는 쪽이 "이 버퍼를 나만 쥐고 있는가"를 확인한다. 공유 중이면 그때 복사하고, 혼자 쥐고 있으면 복사 없이 바로 고친다
- 사용자에게는 값 의미론(독립적인 복사본)이 유지되고 실제 복사는 필요한 순간까지 미뤄진다

> 💡 COW는 언어 기능이 아니라 **표준 라이브러리가 `isKnownUniquelyReferenced(_:)`로 구현한 최적화**다. 따라서 직접 만든 `struct`는 자동으로 COW가 되지 않는다. 큰 버퍼를 가진 커스텀 값 타입에 COW가 필요하면 아래처럼 직접 구현해야 한다.

```swift
final class Storage { var data: [Int] = [] }

struct BigValue {
    private var storage = Storage()

    var data: [Int] { storage.data }

    mutating func append(_ x: Int) {
        // 버퍼를 나 혼자만 참조하는지 확인 → 아니면 복사 후 수정
        if !isKnownUniquelyReferenced(&storage) {
            let copy = Storage()
            copy.data = storage.data
            storage = copy
        }
        storage.data.append(x)
    }
}
```

<br>

### 3. 흔한 함정

### 3-1. mutating과 프로퍼티 변경 전파

- 값 타입의 메서드에서 자신의 프로퍼티를 바꾸려면 `mutating` 키워드가 필요하며, `let` 상수에는 호출할 수 없음
- 값 타입을 다른 값 타입의 프로퍼티로 두면, 내부 프로퍼티 하나를 바꿔도 **바깥 구조체 전체가 "변경됨"**으로 취급됨 → `didSet`이 호출되고, SwiftUI의 `@State` 등에서 뷰 갱신이 발생함

```swift
struct Profile { var name: String }
struct AppState {
    var profile = Profile(name: "kim") {
        didSet { print("profile 변경됨") }
    }
}
var state = AppState()
state.profile.name = "lee"   // "profile 변경됨" 출력 — 내부 필드만 바꿔도 전체 변경으로 감지
```

<br>

### 3-2. 루프 안의 복사와 의도치 않은 공유

- `for item in array`는 각 요소의 **복사본**을 꺼내므로, `item`을 수정해도 원본 배열은 바뀌지 않음. 원본을 바꾸려면 인덱스로 접근하거나 `indices`를 순회해야 함
- 참조 타입을 배열에 담아 두면, 배열을 복사해도 요소 인스턴스는 공유되어 **한쪽 수정이 다른 쪽에 반영**됨

> ⚠️ 참조 타입 배열을 복사한 뒤 요소를 수정하면 원본에도 영향이 간다. 깊은 복사(deep copy)가 필요하면 `NSCopying` 채택이나 명시적 복제 메서드를 구현해야 한다. 값 타입과 참조 타입을 섞어 쓸 때 가장 많이 나오는 버그다.

<br>

### 4. inout — 값 타입을 참조처럼 넘기는 것이 아니다

`inout` 매개변수는 값 타입이 참조 타입으로 바뀌는 것이 아니라, **복사해서 넣고 끝나면 되써 넣는** 방식이다. 이를 *copy-in copy-out*(call by value result)이라 한다. 일반 매개변수는 복사본을 읽기만 하지만, `inout`은 함수가 끝날 때 결과를 호출한 변수에 되쓴다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-swift/unit01/inout-copy.png" width="100%">

- 인자가 메모리 주소를 가진 저장 변수이면 컴파일러가 복사를 생략하고 **같은 메모리 위치를 함수 안팎에서 그대로 쓰는 call by reference 최적화**를 적용할 수 있다
- 최적화 적용 여부에 의존하는 코드는 쓰지 않는다. 항상 copy-in copy-out 모델로 생각하고 작성한다

**배타적 접근(exclusivity)** — 두 접근이 아래 세 조건을 모두 만족하면 충돌이고, Swift는 컴파일 타임 또는 런타임에 오류를 낸다.

| **조건** | **충돌 예** |
| --- | --- |
| 둘 다 읽기가 아니고, 둘 다 원자적도 아님 (보통 하나 이상이 쓰기) | `swap(&x, &x)` |
| 같은 메모리 위치에 접근 | `increment(&stepSize)` 안에서 `stepSize`를 읽음 |
| 접근 시간이 겹침 | `inout`은 함수가 끝날 때까지 접근이 지속됨 |

- 같은 변수를 두 `inout` 인자로 넘기면 안 된다. 안에서 원본을 읽는 것도 같은 이유로 금지다. 최적화 여부에 따라 결과가 달라지는 코드를 애초에 막는 규칙이다
- 한 구조체의 **서로 다른 저장 프로퍼티**를 동시에 `inout`으로 넘기는 것은, 그 구조체가 로컬 변수이고 클로저에 캡처되지 않았거나 비탈출(nonescaping) 클로저에만 캡처된 경우 컴파일러가 안전함을 증명할 수 있어 허용된다

<br>

### 5. 동시성과 값 타입

**왜 값 타입이 더 안전한가**: 데이터 경합은 여러 스레드가 같은 메모리에 접근하고 그중 하나 이상이 쓸 때 생긴다(unit07 참고). 값 타입은 스레드에 넘길 때 복사본이 가므로 각 스레드가 자기 복사본만 바꾼다. 공유되는 가변 메모리가 없어 경합이 생길 자리가 없다.

그러나 값 타입이면 항상 안전한 것은 아니다.

| **경우** | **안전한가** | **이유** |
| --- | --- | --- |
| 복사본을 각 스레드에 전달 | 안전 | 공유하는 메모리가 없음 |
| 값 타입 안에 class 프로퍼티 | **위험** | 복사해도 같은 인스턴스를 가리킴 |
| 값 타입 **변수 하나**를 여러 스레드가 공유해 수정 | **위험** | 변수 자체가 공유 메모리라 읽기·쓰기가 겹침 |

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-swift/unit01/struct-inner-reference.png" width="100%">

**Sendable**은 "동시성 경계를 넘겨도 안전한 타입"을 표시하는 프로토콜이다. struct·enum은 조건을 만족하면 암묵적으로 `Sendable`이 되지만 class는 `@MainActor` 같은 전역 액터로 격리하지 않는 한 그렇지 않으므로, 공유 가변 상태는 actor에 가두고 경계를 넘기는 것은 `Sendable` 값으로 한다 (unit07 참고).

<br>

### 6. struct vs class 선택 기준

| **기준** | **struct (값 타입)** | **class (참조 타입)** |
| --- | --- | --- |
| **복사 의미** | **독립적인 복사본** (값 의미론) | 같은 인스턴스를 **공유** (참조 의미론) |
| **상속** | 불가 (프로토콜로 확장) | **가능** (단일 상속) |
| **정체성(identity)** | 없음 — 값이 같으면 같은 것 | **있음** — `===`로 동일 인스턴스 비교 |
| **소멸 시점 훅** | 없음 | `deinit` 사용 가능 |
| **메모리 관리** | 참조 카운팅 불필요 (내부 참조 제외) | ARC 관리, 순환 참조 위험 |
| **동시성** | 모든 멤버가 `Sendable`이고 `public`이 아니면 암묵적으로 `Sendable` | 전역 액터로 격리하지 않으면 암묵적 `Sendable` 아님 (unit07 참고) |
| **Objective-C 연동** | 필요하면 class를 쓰라는 것이 Apple 가이드 | `NSObject` 상속으로 가능 |
| **대표 예시** | 좌표·모델(DTO)·설정값·컬렉션 | 뷰 컨트롤러·네트워크 세션·공유 캐시 |

**선택 가이드**

- 데이터를 **비교·복사**하는 것이 자연스럽고, 인스턴스에 고유한 정체성이 없다면 → `struct` (Apple 문서의 "Choosing Between Structures and Classes"가 안내하는 기본값)
- 여러 곳에서 **같은 인스턴스를 공유하며 상태를 변경**해야 하거나, 생명주기(`deinit`)를 관리해야 하거나, 상속·Objective-C 연동이 필요하다면 → `class`
- 값 타입의 데이터에 참조 타입의 "한 곳에서 관리" 특성이 필요하면 → `class` 안에 `struct` 모델을 두거나, 뷰모델 계층에서 참조 타입으로 감싸는 구조가 일반적임

> 💡 열거형(`enum`)도 값 타입이다. 연관값(associated value)을 가진 열거형은 상태 표현에 적합하며, `indirect`로 재귀 구조도 만들 수 있다. "상태가 몇 가지로 정해져 있다면 struct보다 enum이 먼저"라는 판단 기준을 함께 기억해 두자.

<br>

### 7. 면접·실무 체크포인트

| **질문** | **핵심 답변** |
| --- | --- |
| **struct와 class의 차이는?** | 복사 의미론 vs 참조 의미론, 상속·정체성·`deinit` 유무, ARC 관리 여부 |
| **`==`와 `===`의 차이는?** | `==`는 타입이 정한 값 동등성(`Equatable`), `===`는 참조 타입(class·actor) 인스턴스가 같은 객체인지 |
| **`==`만 바꾸고 `hash(into:)`를 두면?** | 같은 값이 다른 해시를 내면 `Set`·`Dictionary`에서 찾지 못할 수 있다. 둘은 같은 프로퍼티를 쓴다 |
| **Array를 대입하면 전체가 복사되나?** | 아니다. **COW**로 버퍼를 공유하다가 변경 시점에 복사한다 |
| **직접 만든 struct도 COW인가?** | 아니다. `isKnownUniquelyReferenced`로 직접 구현해야 한다 |
| **`inout`은 참조 전달인가?** | 아니다. copy-in copy-out이며, 같은 변수를 두 `inout`으로 넘기면 배타적 접근 위반이다 |
| **값 타입이면 스레드 안전한가?** | 복사본만 쓰면 안전하다. 내부에 class가 있거나 변수 하나를 공유해 수정하면 아니다 |
| **`let` 클래스 인스턴스의 프로퍼티를 바꿀 수 있나?** | 가능하다. `let`은 참조만 고정하며, 값 타입은 내부까지 불변이다 |
| **struct가 항상 스택에 저장되나?** | 아니다. 탈출 클로저 캡처·existential 박싱, struct가 클래스의 프로퍼티인 경우(객체와 함께 힙) 등에서는 힙에 놓인다 |
| **기본 선택은 무엇인가?** | `struct`. 공유 상태·정체성·상속·`deinit`이 필요할 때만 `class` |

- 값 타입은 **예측 가능성**(복사본이 독립이라 다른 곳의 수정에 영향받지 않음)이 장점이고, 참조 타입은 **공유와 생명주기 관리**가 장점임
- 두 타입을 섞을 때는 "참조 타입 프로퍼티가 복사 뒤에도 공유된다"는 점을 항상 의식할 것
- 참조 타입의 메모리 관리와 순환 참조는 **unit02(ARC와 순환 참조)**에서 이어서 다룸
