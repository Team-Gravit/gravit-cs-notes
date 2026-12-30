## data·sealed·object

`data class`·`sealed class`·`object`는 Kotlin이 **"값"과 "상태"를 코드로 모델링**하는 세 가지 클래스 종류다. 각각 없으면 손으로 써야 하는 코드와 놓치기 쉬운 버그가 있다.

| **도구**       | **없을 때의 문제**                                                | **해결**                              |
| -------------- | ----------------------------------------------------------------- | ------------------------------------- |
| **data class** | `equals`·`hashCode`·`toString`을 직접 쓰고, 필드를 추가할 때마다 고쳐야 함 | 주 생성자 기준으로 자동 생성          |
| **sealed**     | `isLoading`·`error` 같은 Boolean 플래그 조합이 불가능한 상태를 만듦 | 하위 타입 집합을 컴파일 시점에 고정   |
| **object**     | 자바식 싱글턴은 `private` 생성자·`static` 필드·동기화를 직접 구현   | 선언만으로 스레드 안전한 단일 인스턴스 |

값은 data class, 제한된 상태 집합은 sealed, 단일 인스턴스는 object로 표현하는 것이 Kotlin식 모델링이다.

<br>

### 1. data class — 값을 담는 클래스

- `data` 변경자를 붙이면 컴파일러가 **주 생성자의 프로퍼티를 기준으로** `equals()`·`hashCode()`·`toString()`·`copy()`·`componentN()`을 생성함
- 목적은 **동일성(identity)이 아니라 값(value)으로 비교되는 객체**를 만드는 것 (자바의 롬복·`record`에 해당)
- 제약: 주 생성자에 파라미터가 최소 1개 있어야 하고 모두 `val`/`var`여야 하며, `abstract`·`open`·`sealed`·`inner`가 될 수 없음

```kotlin
data class Point(val x: Int, val y: Int)

val a = Point(1, 2)
val b = Point(1, 2)

a == b                  // true  — equals: 값 비교
a === b                 // false — 참조 비교 (서로 다른 인스턴스)
a.hashCode() == b.hashCode()   // true — HashSet·HashMap 키로 안전
println(a)              // Point(x=1, y=2)
val moved = a.copy(y = 10)     // Point(x=1, y=10) — 원본은 그대로
```

<br>

### 2. data class의 함정

### 2-1. 본문 프로퍼티는 비교에서 제외된다

```kotlin
data class User(val id: Long) {
    var nickname: String = ""      // 주 생성자 밖 → equals·toString·copy 모두 제외
}

val u1 = User(1).apply { nickname = "a" }
val u2 = User(1).apply { nickname = "b" }
u1 == u2                            // true — nickname은 무시됨
u1.copy().nickname                  // ""   — copy는 본문 프로퍼티를 복사하지 않음
```

- 값 비교에 포함할 프로퍼티는 **반드시 주 생성자**에 둔다
- ID처럼 일부 필드만으로 동일성을 정의하려면 `equals`를 직접 오버라이드하거나 data class를 쓰지 않는다. 본문에 `equals`·`hashCode`·`toString`을 직접 쓰면 컴파일러는 그 함수를 생성하지 않고 직접 쓴 것을 사용함

### 2-2. 배열, 가변 프로퍼티, 얕은 복사

| **상황**                         | **결과**                                                  | **대응**                                  |
| -------------------------------- | --------------------------------------------------------- | ----------------------------------------- |
| `ByteArray` 등 **배열** 프로퍼티 | 배열의 `equals`는 참조 비교라 내용이 같아도 `==`가 false   | `List` 사용 또는 `contentEquals`로 직접 구현 |
| `var` 프로퍼티 + 해시 컬렉션 키  | 값을 바꾸면 `hashCode`가 달라져 컬렉션에서 **찾을 수 없음** | data class는 `val`만 사용 (unit08 참고)   |
| `copy()`                         | **얕은 복사** — 가변 컬렉션 프로퍼티는 원본과 복사본이 공유 | 불변 컬렉션 사용 또는 직접 복사           |

### 2-3. 엔티티에는 피하고 DTO에는 쓴다

| **용도**        | **필요한 성질**                                           | **data class**                                              |
| --------------- | --------------------------------------------------------- | ----------------------------------------------------------- |
| **JPA 엔티티**  | **식별자(id)** 로 동일성 판단, 가변 상태, 지연 로딩 프록시 | 부적합 — 모든 생성자 프로퍼티로 `equals`·`hashCode`를 만들어 식별자 개념과 충돌 |
| **DTO·값 객체** | 데이터 전달, 불변, **내용이 같으면 같은 객체**            | 적합 — `val`만으로 불변, 값 비교, `copy`, 로그용 `toString` 자동 |

> ⚠️ 엔티티를 data class로 만들면 양방향 연관관계에서 `hashCode`·`toString`이 서로를 호출해 무한 재귀가 나거나, 지연 로딩 프록시를 건드려 예상치 못한 쿼리가 나간다. 가변 필드 때문에 컬렉션 키로서의 계약도 깨진다. 엔티티는 일반 클래스, DTO는 data class로 구분한다.

<br>

### 3. 구조 분해 선언과 componentN

구조 분해는 새로운 문법이 아니라 **`componentN()` 호출의 줄임 표현**이다. 컴파일러는 data class의 주 생성자 프로퍼티마다 **선언 순서대로** `component1()`, `component2()`…를 만든다.

```kotlin
val (x, y) = point        // val x = point.component1(); val y = point.component2()
val (_, y2) = point       // 쓰지 않는 값은 _ 로 건너뜀
for ((id, name) in users) { }   // 반복문 변수에도 사용 (Map.Entry도 component1·2 제공)
```

**주의: 이름이 아니라 위치로 매칭된다.** 변수 이름은 프로퍼티 이름과 아무 관계가 없다.

```kotlin
// 처음 선언
data class Range(val start: Int, val end: Int)
val (start, end) = Range(start = 1, end = 5)   // start=1, end=5

// 나중에 누군가 선언 순서를 바꿈 (생성은 이름 있는 인자라 그대로 정상)
data class Range(val end: Int, val start: Int)
val (start, end) = Range(start = 1, end = 5)   // 컴파일은 통과하지만 start=5, end=1로 뒤집힘
```

| **변경**                       | **타입이 서로 다르면** | **타입이 같거나 호환되면**                 |
| ------------------------------ | ---------------------- | ------------------------------------------ |
| 프로퍼티 순서 교환·중간에 추가 | 구조 분해는 통과, 타입이 맞지 않는 곳에 쓸 때 컴파일 에러 | **컴파일 통과, 값만 뒤바뀌는 조용한 버그** |

- 예방: 프로퍼티가 3개 이상이거나 같은 타입이 연속되면 구조 분해 대신 `range.start`처럼 **이름으로 접근**한다
- 새 프로퍼티는 **맨 끝에** 추가하고, 생성자 호출과 `copy`는 이름 있는 인자(`copy(y = 10)`)로 쓴다
- 구조 분해는 `Pair`·`Map.Entry`처럼 **순서가 의미인 값**이나 지역적으로 짧게 쓰는 곳에 적합하다

<br>

### 4. sealed class와 sealed interface — 제한된 계층

**sealed(봉인된)** 클래스·인터페이스는 **하위 타입의 집합이 컴파일 시점에 고정**된 계층이다. 직접 하위 타입은 sealed 타입과 **같은 패키지, 같은 모듈**에 선언해야 한다. Kotlin 1.5부터는 같은 패키지라면 파일이 달라도 된다(이전에는 같은 파일).

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-kotlin/unit06/sealed-hierarchy.png" width="100%">

```kotlin
sealed interface UiState<out T> {
    data object Loading : UiState<Nothing>
    data class Success<T>(val data: T) : UiState<T>
    data class Error(val cause: Throwable) : UiState<Nothing>
}
```

> 💡 sealed 계층은 함수형 언어의 **대수적 데이터 타입(ADT)** 중 "합 타입(sum type)"에 해당한다. "상태는 이 중 하나"를 타입으로 표현하면 불가능한 조합(`isLoading = true`인데 `data != null`)이 애초에 생길 수 없다.

**enum과의 차이**

| **구분**         | **enum class**                     | **sealed class / interface**                                      |
| ---------------- | ---------------------------------- | ----------------------------------------------------------------- |
| **인스턴스**     | 각 상수가 **단일 인스턴스**        | 하위 타입마다 **여러 인스턴스** 생성 가능                         |
| **상태(데이터)** | 모든 상수가 **같은 프로퍼티 집합** | 하위 타입마다 **서로 다른 프로퍼티** 보유 가능                    |
| **적합한 상황**  | 요일·색상처럼 값만 다른 상수 집합  | `Loading / Success(data) / Error(cause)`처럼 **형태가 다른 상태** |

### 4-1. sealed class와 sealed interface 선택

| **기준**                  | **sealed class**                                        | **sealed interface**                          |
| ------------------------- | ------------------------------------------------------- | --------------------------------------------- |
| **공통 상태·생성자 로직** | 가능 — 생성자는 `protected`(기본) 또는 `private`만 허용 | 불가 — 생성자·상태 보관 없음                  |
| **상속 개수**             | 하위 타입은 **클래스 하나만** 상속                      | 하위 타입이 **여러 sealed 인터페이스**를 구현 |
| **enum의 구현**           | enum은 클래스를 상속할 수 없어 불가                     | enum도 구현 가능                              |

- 하위 타입들이 **공통 필드나 초기화 로직**을 공유해야 하면 sealed class
- 그렇지 않으면 **sealed interface를 기본**으로 한다. 하위 타입의 상속 자리를 비워 두기 때문이다

**한 타입이 여러 sealed 계층에 속하는 설계.** sealed interface를 쓰면 하위 타입 하나가 여러 계층에 동시에 들어간다.

```kotlin
sealed interface AppError
sealed interface Retryable

data object Timeout : AppError, Retryable
data class NotFound(val id: Long) : AppError

fun retry(e: Retryable) = when (e) {      // 하위 타입이 Timeout 하나뿐이라 분기 하나로 완전
    Timeout -> scheduleRetry()
}

fun show(e: AppError) = when (e) {        // AppError의 하위 타입은 둘
    Timeout -> "시간 초과"
    is NotFound -> "찾을 수 없음"
}
```

- 각 `when`은 **자기 대상 타입의 하위 타입만** 검사한다. `Retryable`은 `Timeout` 하나, `AppError`는 둘
- "에러의 종류"와 "재시도 가능 여부"처럼 **독립된 분류 기준**을 계층으로 나눌 때 쓴다

### 4-2. 라이브러리 설계에서 확장을 막는 것

| **장점**                                           | **단점**                                                         |
| -------------------------------------------------- | ---------------------------------------------------------------- |
| 사용자의 `when`이 `else` 없이 **완전성**을 보장받음 | 사용자가 하위 타입을 **추가할 수 없음**                          |
| 모듈이 컴파일된 뒤 새 구현이 끼어들 수 없음        | 하위 타입을 추가하면 사용자 `when`이 **컴파일 에러**가 됨 (소스 비호환) |

- 사용자가 새 구현을 만들어야 하는 확장점이면 sealed 대신 **일반 interface**나 open 클래스를 쓴다
- 라이브러리가 값의 종류를 **닫아 두고 사용자는 소비만** 하는 모델(결과·상태·이벤트 타입)이면 sealed가 맞다
- 사용자가 새 버전으로 **다시 컴파일**할 때 비로소 추가를 감지한다. 공개 API의 sealed 계층에 하위 타입을 더하는 일은 호환성을 깨는 변경으로 다룬다

<br>

### 5. when의 완전성(exhaustiveness) 검사

- `when`의 대상이 sealed 타입·enum·`Boolean`이면 컴파일러가 **모든 경우가 처리되었는지 검사**함
- 표현식(값을 쓰는) `when`은 처음부터 완전성이 강제되었고, 문장(statement) `when`은 Kotlin 1.6.0에서 경고, **1.7.0부터 누락 시 컴파일 에러**
- `else` 분기를 두면 검사가 꺼진다

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-kotlin/unit06/when-else-compare.png" width="100%">

```kotlin
// ① else 때문에 Error가 스피너로 처리되는 버그가 숨어 있음
fun render(state: UiState<List<Item>>) = when (state) {
    is UiState.Success -> showList(state.data)   // 스마트 캐스트로 data 접근
    else -> showSpinner()
}

// ② 모든 하위 타입을 명시 → Empty를 추가하는 순간 이 when이 컴파일 에러
fun render(state: UiState<List<Item>>) = when (state) {
    UiState.Loading    -> showSpinner()
    is UiState.Success -> showList(state.data)
    is UiState.Error   -> showError(state.cause)
}
```

- 하위 타입이 `object`면 `is` 없이 값 비교로 매칭하고, 데이터가 있는 하위 타입은 `is`로 검사해 스마트 캐스트로 프로퍼티에 접근한다
- `else`는 "나머지"가 정말 같은 처리일 때만 쓴다

<br>

### 6. object의 세 가지 용법

| **형태**             | **문법**                           | **생성 시점**                        | **용도**                                   |
| -------------------- | ---------------------------------- | ------------------------------------ | ------------------------------------------ |
| **object 선언**      | `object Config { ... }`            | **최초 접근 시** (스레드 안전)       | 싱글턴, 상태 없는 유틸리티, sealed 하위 상태 |
| **companion object** | `class A { companion object { } }` | 바깥 클래스가 로딩될 때              | 팩토리 메서드, 상수, 자바의 `static` 대체  |
| **object 표현식**    | `object : Listener { ... }`        | 사용된 자리에서 즉시 생성·초기화     | 익명 클래스 (자바의 익명 내부 클래스)      |

```kotlin
object AppConfig {
    const val TIMEOUT_MS = 3_000L
}

class Order private constructor(val id: Long) {
    companion object {
        fun of(id: Long): Order = Order(id)    // 팩토리: 생성자를 숨기고 이름 있는 생성
    }
}

val listener = object : ClickListener {
    override fun onClick() = println("클릭")   // 사용 지점에서 바로 생성
}
```

- Kotlin 문서는 `object` 선언의 초기화가 스레드 안전하고 최초 접근 시 이뤄진다고 명시한다. JVM은 클래스 초기화를 클래스별 락으로 직렬화한다
- `companion object`는 클래스당 하나이고 이름을 생략하면 `Companion`으로 접근한다. 자바에서 정적 메서드로 보이게 하려면 `@JvmStatic`이 필요하다 (unit09 참고)

### 6-1. 상태 없는 케이스는 class가 아니라 object로

상태가 없는 하위 타입을 `class Loading : UiState`로 만들면 `Loading()`을 부를 때마다 **새 인스턴스**가 생기고, 일반 클래스의 `==`는 참조 비교다.

| **선언**              | **`state == Loading` 비교**    | **`state is Loading` 검사** |
| --------------------- | ------------------------------ | --------------------------- |
| `class Loading`       | 서로 다른 인스턴스라 **false** | true                        |
| `object Loading`      | 인스턴스가 하나라 true         | true                        |
| `data object Loading` | 값 비교로 true (복제돼도 유지) | true                        |

- `is`를 쓰면 결과는 같지만 인스턴스를 매번 만들어 낭비되고, 상태를 `==`로 비교하는 코드(예: StateFlow의 중복 제거, unit04 참고)에서는 **같은 상태가 매번 다른 값**으로 취급된다
- **`data object`(Kotlin 1.9 정식)**: `toString()`이 클래스 이름을 반환하고, 직렬화·리플렉션으로 인스턴스가 복제되어도 `equals`가 타입 기준으로 true를 유지함. 그래서 **`===`가 아닌 `==`로 비교**해야 한다. `copy()`와 `componentN()`은 만들지 않는다

<br>

### 7. 상태 모델링 실전 패턴

- 성공·실패를 예외 대신 `sealed interface Result<out T>`의 `Ok`·`Fail` 값으로 표현하면 호출자가 `when`으로 **둘 다 처리하도록 강제**된다. `Fail`이 든 `AppError`처럼 중첩된 sealed도 완전성 검사 대상이다
- `Boolean` 플래그 여러 개 대신 sealed 하위 타입 하나로 상태를 나타내 **불가능한 상태를 표현 불가능하게** 만든다
- 값을 담는 하위 타입은 `data class`, 값이 없는 하위 타입은 `data object`로 통일하면 `toString`·`equals`가 일관된다
- `Fail : Result<Nothing>`처럼 `Nothing`을 타입 인자로 쓰면 `out` 공변 덕에 모든 `Result<T>`의 하위 타입이 되어 실패 타입을 하나로 재사용할 수 있다

<br>

### 8. 정리 — 면접·실무 체크포인트

| **질문**                              | **핵심 답변**                                                                  |
| ------------------------------------- | ------------------------------------------------------------------------------ |
| data class가 생성하는 것은?           | `equals`·`hashCode`·`toString`·`copy`·`componentN` — **주 생성자 프로퍼티 기준** |
| 구조 분해의 위험은?                   | **선언 순서**로 매칭되어 순서 변경·중간 추가 시 같은 타입이면 조용히 뒤바뀜    |
| 엔티티에 data class를 피하는 이유는?  | 식별자 기반 동일성·지연 로딩과 충돌, 양방향 연관관계에서 재귀. DTO는 불변 값 비교가 맞음 |
| sealed class와 interface의 선택은?    | 공통 상태·생성자가 필요하면 class, 아니면 interface (다중 계층 가능)           |
| `when`에서 `else`를 피하는 이유는?    | 완전성 검사가 꺼져 **새 하위 타입을 컴파일러가 잡지 못함**                     |
| `object`는 언제 초기화되는가?         | **최초 접근 시** 초기화되며, 스레드 안전                                      |
| 상태 없는 케이스는 왜 object인가?     | 인스턴스가 하나라 `==`·`is` 모두 안정적, `data object`는 `toString`도 이름으로 출력 |

- data class의 불변성 설계와 읽기 전용 컬렉션의 함정은 **unit08(가시성과 불변성)** 을 참고할 것
