## 가시성과 불변성

내부 구현이 공개 API에 섞이면 바깥 코드가 그것에 의존해 버리고, 객체를 아무나 바꿀 수 있으면 값이 언제 왜 바뀌었는지 추적할 수 없다. **가시성(Visibility)**은 "누가 볼 수 있는가"를, **불변성(Immutability)**은 "누가 바꿀 수 있는가"를 통제해 이 두 문제를 막고, 둘을 합쳐 캡슐화를 이룬다. 이 문서는 Kotlin 가시성 변경자가 자바와 어떻게 다른지, `val`과 `List`가 왜 불변이 아닌지, 진짜 불변을 얻는 설계를 다룬다.

<br>

### 1. 가시성 변경자 네 가지

Kotlin의 기본 가시성은 **`public`**이다. 자바의 package-private은 없고, 대신 **모듈 단위의 `internal`**이 있다. 모듈은 함께 컴파일되는 단위(Gradle 소스 세트, IntelliJ 모듈 등)다.

| **변경자**    | **보이는 범위**                                                  | **자바와의 차이**                                       |
| ------------- | ---------------------------------------------------------------- | ------------------------------------------------------- |
| **public**    | 어디서나 (기본값)                                                | 자바는 기본이 package-private                           |
| **internal**  | 같은 **모듈** 안                                                 | 자바에 없음. 바이트코드에서는 public                    |
| **protected** | 선언한 클래스와 **하위 클래스** (최상위 선언에는 사용 불가)      | 자바와 달리 **같은 패키지**의 다른 클래스는 접근 불가   |
| **private**   | 클래스 멤버는 그 클래스 안, 최상위 선언은 **같은 파일** 안       | 최상위 private은 자바에 없는 개념                       |

```kotlin
// UserService.kt
private fun normalize(email: String) = email.trim().lowercase()   // 이 파일 안에서만

internal class UserCache            // 같은 모듈만. 다른 모듈에서 쓰면 컴파일 에러

open class Base {
    protected val secret = 42       // 하위 클래스만 (같은 패키지의 외부 클래스는 불가)
    private val hidden = 0          // 이 클래스 안에서만
}
```

**internal은 다른 모듈에서는 보이지 않지만, 자바에서 보면 `internal` 선언은 `public`이 된다.** 컴파일러는 `internal` 멤버의 이름을 맹글링(변형)해 다른 모듈에서 실수로 override하는 일을 막고 같은 시그니처의 오버로딩을 허용한다. 단, 맹글링되는 것은 `internal` 멤버 이름이며, `internal` 클래스의 `public` 멤버 이름은 변형되지 않아 자바에서 그대로 호출된다 (unit09 참고).

**public 함수의 반환 타입은 함수보다 가시성이 낮을 수 없다.** `public` 함수의 반환 타입이 함수 자체보다 가시성이 낮으면 "함수가 그 타입을 노출한다(exposes)"는 컴파일 에러가 난다. 모듈 밖 호출자가 그 타입을 이름 붙일 수 없게 되기 때문이다.

```kotlin
internal class Token(val value: String)

fun issue(): Token = Token("a")             // 에러: public 함수가 internal 타입을 노출
internal fun issueInternal(): Token = Token("a")   // OK: 함수도 internal
```

**protected는 확장 함수로도 열 수 없다.** 확장 함수는 수신 타입 밖에서 선언되므로 수신 객체의 `private`·`protected` 멤버에는 접근하지 못한다. 확장 함수는 수신 타입으로 정적 디스패치된다 (unit05 참고).

가시성은 모듈 경계(`internal`)와 최상위 `private`(파일 경계)로 자바보다 세밀하게 표현할 수 있다.

> 💡 라이브러리를 만들 때는 컴파일러 옵션 `-Xexplicit-api=strict`(명시적 API 모드)를 켜면 **가시성을 생략한 public 선언이 에러**가 되어, 실수로 내부 구현이 공개 API가 되는 것을 막을 수 있다.

> ⚠️ 자바와 달리 Kotlin에서는 바깥 클래스가 안쪽 클래스의 `private` 멤버를 볼 수 없다.

<br>

### 2. 상속과 override — 기본은 닫혀 있다

Kotlin의 클래스와 멤버는 **기본이 final**이라 상속과 override를 허용하려면 `open`을 명시해야 하며, 기본 클래스를 고칠 때 하위 클래스가 깨지지 않도록 **상속을 의도한 곳만 연다**. override하면서 가시성을 쓰지 않으면 **원본과 같은 가시성**을 이어받는다.

<br>

### 3. val과 var — 읽기 전용과 가변

`val`은 **재대입이 불가능한 참조**(자바의 `final`)이고, `var`는 재대입 가능한 참조다. `val`은 "값이 절대 변하지 않는다"가 아니라 "이 이름으로는 다시 대입할 수 없다"는 뜻이라, 참조가 가리키는 객체 내부는 바뀔 수 있다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-kotlin/unit08/val-reference.png" width="100%">

```kotlin
val items = mutableListOf(1, 2, 3)
items.add(4)               // OK — 참조는 그대로, 객체 내부만 변경
// items = mutableListOf() // 컴파일 에러 — 재대입 불가

class Clock {
    val now: Long            // val이지만 접근할 때마다 값이 다름 (커스텀 getter)
        get() = System.currentTimeMillis()
}
```

| **선언**                         | **재대입** | **객체 내부 변경** |
| -------------------------------- | ---------- | ------------------ |
| **val + 가변 객체**              | 불가       | **가능**           |
| **var**                          | 가능       | 객체가 가변이면 가능 |
| **val + 불변 타입 (재귀적으로)** | 불가       | **불가 — 진짜 불변** |

> ⚠️ "`val`을 썼으니 불변이다"는 가장 흔한 오해다. 진짜 불변은 **참조가 `val`이고, 타입이 불변이며, 그 안의 모든 프로퍼티도 재귀적으로 불변**일 때만 성립한다. `val items: MutableList<Item>`은 불변과 거리가 멀다.

<br>

### 4. 읽기 전용 컬렉션이 불변이 아닌 이유

Kotlin의 `List`·`Set`·`Map`은 **변경 메서드가 없는 인터페이스**이고, `MutableList` 등은 이를 상속해 `add`·`remove`·`set`을 추가한 인터페이스다. 런타임 객체는 보통 `java.util.ArrayList` 같은 **가변 자바 컬렉션 그대로**이며, Kotlin은 그 객체를 어느 타입으로 보느냐만 제한한다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-kotlin/unit08/readonly-view.png" width="100%">

```kotlin
val mutable = mutableListOf(1, 2, 3)
val readOnly: List<Int> = mutable          // 같은 객체를 List 타입으로 참조

mutable.add(4)
println(readOnly)                           // [1, 2, 3, 4] — 읽기 전용 참조인데 값이 바뀜

(readOnly as MutableList<Int>).add(5)       // 다운캐스트가 성공함 — 실제 객체가 ArrayList이므로
```

- JVM에서 `listOf(1, 2, 3)`가 돌려주는 객체는 `java.util.Arrays$ArrayList`다. 크기를 바꾸는 `add`는 `UnsupportedOperationException`이 나지만 `set`은 통과한다. "실패하는 가변 컬렉션"이지 진짜 불변 컬렉션은 아니다
- 자바 코드는 `List<E>`를 `java.util.List`로 보므로 제약 없이 `add`를 호출할 수 있다 (unit09 참고)

<br>

### 5. 방어적 복사와 노출 패턴

가변 컬렉션을 내부에 두고 밖으로 내보낼 때는 세 가지 방법이 있다.

```kotlin
// 안티패턴: 내부 가변 리스트를 List 타입으로 그대로 노출 → 캐스트나 참조로 내부가 바뀜
class Cart {
    private val _items = mutableListOf<Item>()
    val items: List<Item> get() = _items        // 같은 객체를 반환
}

// 개선 1: 방어적 복사 — 호출마다 스냅샷을 돌려줌
val items: List<Item> get() = _items.toList()

// 개선 2: 상태 자체를 불변으로 유지 — 변경 시 새 리스트로 교체 (StateFlow와 궁합이 좋음)
class Cart {
    var items: List<Item> = emptyList()
        private set
    fun add(item: Item) { items = items + item }   // + 는 새 리스트를 만든다
}
```

`toList()`·`toMap()`은 항상 새 컬렉션을 만들어 원본과의 연결을 끊는다. `_items`/`items` 쌍은 "내부는 가변, 외부는 읽기 전용"을 나타내는 관용구지만, 같은 객체를 반환하면 읽기 전용 참조도 내부 변경을 그대로 관찰한다.

> 💡 "`List`와 `MutableList`의 차이는?"에는 "인터페이스 차이일 뿐 **런타임 객체는 같을 수 있으며**, 진짜 불변이 필요하면 방어적 복사나 `kotlinx.collections.immutable`을 써야 한다"까지 답해야 완전하다.

<br>

### 6. 진짜 불변 컬렉션 — kotlinx.collections.immutable

JetBrains의 별도 라이브러리(`kotlinx.collections.immutable`)가 `ImmutableList`(변경 메서드가 없고 **구현체도 불변**)와 `PersistentList`(변경 시 **새 컬렉션을 반환**)를 제공한다. `persistentListOf()`, `toPersistentList()`로 만들고, `add`·`remove`는 원본을 그대로 둔 채 새 컬렉션을 돌려준다. 라이브러리 README는 반환된 컬렉션이 원본과 저장소를 **공유할 수 있다**고 설명한다. `MutableList`를 구현하지 않으므로 다운캐스트로 뚫을 수도 없다. `PersistentList`는 0.3 버전부터 분기 계수 32의 비트 매핑 트라이로 구현되어 끝에 추가하거나 마지막 원소를 제거하는 연산이 O(1)이다 (내부 구현은 라이브러리 버전에 따라 바뀔 수 있다).

```kotlin
val base = persistentListOf(1, 2, 3)
val next = base.add(4)          // 새 컬렉션 반환, base는 [1, 2, 3] 그대로
```

| **선택지**                       | **변경 가능성**                          | **적합한 상황**                    |
| -------------------------------- | ---------------------------------------- | ---------------------------------- |
| **List (읽기 전용 참조)**        | 다른 참조·자바·캐스트로 **변경 가능**    | 모듈 내부에서 규약을 지킬 수 있을 때 |
| **toList() 방어적 복사**         | 복사본은 원본과 독립 (매번 전체 복사)    | 외부에 스냅샷을 넘길 때            |
| **PersistentList**               | 구현체 자체가 불변 (원본과 저장소를 공유할 수 있음) | 상태를 자주 갱신하는 UI 상태       |
| **Collections.unmodifiableList** | 변경 시 예외, 원본 변경은 그대로 반영    | 자바 API와의 경계                  |

> 💡 Compose 컴파일러는 `List`·`Set`·`Map` 인터페이스가 정말 불변인지 알 수 없어 unstable로 표시하고, `ImmutableList`로 바꾸면 stable로 다룰 수 있다. 다만 Android 문서는 Kotlin 2.0.20부터 기본인 strong skipping에서는 같은 인스턴스를 넘기면 일반 `List`도 건너뛰므로, 바꾸기 전에 인스턴스를 유지하는 방법과 측정을 먼저 보라고 안내한다 (mobile-android unit04 참고).

<br>

### 7. 불변 객체 설계 원칙

| **원칙**                                | **이유**                                                    |
| --------------------------------------- | ----------------------------------------------------------- |
| **모든 프로퍼티를 `val`로, 타입도 불변** | 객체 생성 뒤 상태가 바뀔 틈을 없앰                          |
| **외부 가변 컬렉션은 복사해서 저장**    | 호출자가 나중에 원본을 바꿔도 영향받지 않게 함              |
| **변경은 새 객체 생성으로**             | 상태 변화가 명시되어 변경 지점을 추적하기 쉬움              |

변경이 필요하면 `data class`의 `copy()`로 일부만 바꾼 새 객체를 만든다 (unit06 참고). `const val`은 컴파일 타임 상수(기본 타입·String, 최상위 또는 object 안)로 인라인되고, `val`은 런타임에 결정되는 읽기 전용 값이다.

**copy()는 얕은 복사다.** 프로퍼티가 가리키는 참조만 복사하므로, 프로퍼티가 `MutableList`이면 원본과 복사본이 **같은 리스트**를 공유한다. `var` 프로퍼티는 복사본마다 따로 바뀌지만, 불변이라는 약속은 깨진다. 그래서 불변 객체의 프로퍼티는 `val` + 불변 컬렉션으로 두거나, 생성 시점에 복사해 저장한다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-kotlin/unit08/copy-shallow.png" width="100%">

**생성자를 숨기고 팩토리 함수로 만든다.** 생성자를 `private`으로 막고 `companion object`의 팩토리 함수만 공개하면, 객체가 만들어지는 경로를 한 곳으로 좁힐 수 있다. 입력 검증과 방어적 복사를 모든 생성에 강제하고 싶을 때, 또는 구현 클래스를 숨기고 인터페이스만 반환하고 싶을 때 쓴다.

```kotlin
class Order private constructor(
    val id: Long,
    val lines: List<OrderLine>            // 외부에서 준 리스트를 그대로 갖지 않음
) {
    companion object {
        const val MAX_LINES = 100
        fun create(id: Long, lines: List<OrderLine>): Order {
            require(lines.size <= MAX_LINES)       // 검증을 한 곳에 모음
            return Order(id, lines.toList())       // 방어적 복사
        }
    }
    fun withLine(line: OrderLine) = Order(id, lines + line)   // 변경 대신 새 객체
}
```

**data class의 private 생성자는 copy()로 뚫릴 수 있다.** 과거에는 생성자가 `private`이어도 생성된 `copy()`가 `public`이어서, `copy()`를 호출하면 검증을 거치지 않고 객체를 만들 수 있었다. Kotlin은 `copy()`의 가시성을 기본 생성자와 맞추는 방향으로 2.0.20부터 단계적으로 바꾸고 있다. 버전에 따라 기본 동작이 달라지므로 `@ConsistentCopyVisibility`를 붙여 `copy()`도 생성자와 같은 가시성을 갖게 명시하는 편이 안전하다. 정말 `copy()`가 필요 없다면 일반 클래스로 만드는 방법도 있다.

```kotlin
@ConsistentCopyVisibility
data class Token private constructor(val value: String) {
    companion object { fun create(value: String) = Token(value) }   // copy()도 private
}
```

**불변 객체의 이점**: `val`은 객체까지 불변이면 동기화 없이 스레드 간에 안전하게 공유할 수 있고, 가변 객체나 `var`를 공유할 때는 동기화나 스레드 안전한 타입이 필요하다. 불변 객체는 동기화가 필요 없어 코루틴·Flow의 상태 전달에 쓰기 좋고(unit04 참고), `equals`/`hashCode`가 변하지 않아 컬렉션 키·캐시 키로도 안전하다.

> ⚠️ 불변 객체는 변경마다 새 인스턴스를 만들므로, 수만 건을 반복 갱신하는 핫 루프에서는 할당 비용이 눈에 띌 수 있다. 이런 구간은 지역 범위에서만 `MutableList`로 작업한 뒤 `toList()`로 봉인해 내보내는 **"내부는 가변, 경계는 불변"** 전략이 현실적이다.

<br>

### 8. 정리 — 면접·실무 체크포인트

| **질문**                              | **핵심 답변**                                                                     |
| ------------------------------------- | --------------------------------------------------------------------------------- |
| 기본 가시성과 `internal`은?           | **public**. `internal`은 모듈 경계이고 바이트코드에서는 public이며 멤버 이름이 변형됨 |
| `protected`가 자바와 다른 점은?       | **같은 패키지에서 접근 불가**, 하위 클래스만 가능                                 |
| 클래스는 왜 기본이 final인가?         | 상속은 의도한 곳만 `open`으로 열어 기본 클래스 변경이 하위 클래스를 깨지 않게 함  |
| `val`은 불변인가?                     | **재대입 불가일 뿐**. 객체 내부 변경과 커스텀 getter로 값이 바뀔 수 있음          |
| `List`는 불변 컬렉션인가?             | **아니다**. 읽기 전용 인터페이스이며 런타임 객체는 가변. 자바·캐스트로 변경 가능  |
| 진짜 불변이 필요하면?                 | 방어적 복사(`toList()`) 또는 `kotlinx.collections.immutable`의 `PersistentList`   |
| `copy()`로 만든 객체도 불변인가?      | 프로퍼티가 가변 컬렉션이면 **같은 객체를 공유**하므로 아님 (얕은 복사)            |
| 불변성은 `val`만으로 얻나?            | 아니다. **타입·컬렉션·복사 전략**을 함께 설계해야 함                              |
