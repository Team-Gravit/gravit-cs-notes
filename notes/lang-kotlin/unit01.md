## Null Safety 설계

Kotlin은 **널 가능성(nullability)을 타입 시스템에 포함**시켜 `NullPointerException`을 컴파일 시점에 걸러낸다. 이 문서는 널 가능 타입의 원리, 자바에서 넘어오는 플랫폼 타입, 값이 없는 상황을 표현하는 설계 선택, 나중에 초기화되는 프로퍼티, 컬렉션·제네릭에서의 널 처리를 다룬다.

<br>

### 1. 널 가능 타입과 널 불가 타입

자바에서는 모든 참조 타입이 null이 될 수 있고, 그 사실이 타입에 드러나지 않는다. 그래서 null 검사를 빠뜨린 코드도 컴파일되고, 실행 중 특정 입력에서야 NPE로 터진다. Kotlin은 이 정보를 타입에 올려 **검사를 빠뜨리면 컴파일이 되지 않게** 한다.

- Kotlin의 모든 타입은 기본적으로 **널 불가(non-null)**다
- 널을 담으려면 타입 뒤에 `?`를 붙여 **널 가능(nullable)** 타입으로 선언해야 한다
- `String`과 `String?`은 서로 다른 타입이라, `String?`에는 `String`의 메서드를 직접 호출할 수 없다

```java
// Java: 컴파일 통과, city가 null인 사용자에서 런타임 NPE
String upper = user.getCity().toUpperCase();
```

```kotlin
val a: String = "kotlin"
val b: String? = null

a.length        // OK
b.length        // 컴파일 에러: Only safe (?.) or non-null asserted (!!.) calls are allowed
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-kotlin/unit01/nullable-type-sets.png" width="100%">

그림에서 볼 것: `String`은 `String?`이 담을 수 있는 값의 일부다. 그래서 `String`을 `String?`에 넣는 것은 항상 되고, 반대는 null이 아님을 확인해야 한다. `String`과 `String?`은 서로 다른 타입이다.

> 💡 "Kotlin은 NPE가 없나요?"라는 질문에는 "타입 시스템이 대부분을 막지만 `!!`와 플랫폼 타입 같은 자바 상호운용에서는 여전히 발생할 수 있다"고 답해야 정확하다. `lateinit` 미초기화 접근은 NPE가 아닌 별도 예외다(6장).

<br>

### 2. 널 처리 연산자와 스마트 캐스트

### 2-1. 안전 호출 `?.`과 엘비스 `?:`

| **연산자**  | **좌변이 null일 때**              | **용도**                          |
| ----------- | --------------------------------- | --------------------------------- |
| **`?.`**    | 호출을 건너뛰고 결과 전체가 null  | 체이닝 중간 null 전파             |
| **`?:`**    | 우변 값을 사용                    | 기본값, `return`·`throw` 조기 종료 |

```kotlin
data class Address(val city: String?)
data class User(val name: String, val address: Address?)

fun cityOf(user: User?): String =
    user?.address?.city ?: "UNKNOWN"   // 중간에 하나라도 null이면 기본값

fun requireCity(user: User?): String {
    val city = user?.address?.city
        ?: throw IllegalArgumentException("도시 정보 없음")
    return city.uppercase()   // null이면 위에서 throw되므로 city의 타입은 String
}
```

<br>

### 2-2. 스마트 캐스트(Smart Cast)

`if (x != null)` 같은 검사를 통과하면 그 범위에서 컴파일러가 `x`를 널 불가 타입으로 취급한다. 단, **검사와 사용 사이에 값이 바뀔 수 없다고 보장될 때만** 동작한다.

| **대상**                                   | **스마트 캐스트** |
| ------------------------------------------ | ----------------- |
| `val` 지역 변수, `var` 지역 변수(캡처되어 수정되지 않는 경우) | 가능 |
| 커스텀 getter 없는 같은 모듈의 `val` 프로퍼티 | 가능          |
| `var` 프로퍼티, `open` 프로퍼티, 다른 모듈의 프로퍼티 | **불가** |

```kotlin
class Repo(var cache: String?)

fun bad(repo: Repo) {
    if (repo.cache != null) {
        // repo.cache.length → 컴파일 에러: 다른 스레드가 사이에 바꿀 수 있음
    }
}

fun good(repo: Repo) {
    val cache = repo.cache ?: return   // 지역 val로 스냅샷
    println(cache.length)
}
```

Kotlin 2.0의 K2 컴파일러는 스마트 캐스트가 적용되는 범위를 넓혔다. 변수를 `if`·`when`·`while` 조건 앞에서 선언하고 검사한 정보가 해당 블록으로 전달되고, 인라인 함수에 넘긴 람다는 제자리에서 호출되는 것으로 취급되며, `catch`·`finally` 블록으로도 스마트 캐스트 정보가 전달된다.

> ⚠️ 프로퍼티를 **지역 `val`에 복사한 뒤 검사**하는 습관이 가장 깔끔한 해결책이다. `!!`로 우회하면 이 보호가 사라진다.

<br>

### 3. 플랫폼 타입(Platform Type)

자바 코드는 널 가능성 정보가 없으므로, Kotlin은 자바에서 온 값을 **플랫폼 타입 `T!`**("`T` 또는 `T?`")로 취급한다. 컴파일러가 null 검사를 강제하지 않고, `T`와 `T?` 중 어느 쪽으로 받을지는 개발자가 정한다.

```kotlin
// Java: public String findName(long id)  // null을 반환할 수도 있음
val name1: String = javaRepo.findName(1)    // 컴파일 통과, null이면 대입 지점에서 즉시 실패
val name2: String? = javaRepo.findName(1)   // 안전: 이후 ?. 로 다룬다
val name3 = javaRepo.findName(1)            // 추론 결과는 String! (플랫폼 타입 그대로)
```

| **타입**          | **null 대입** | **직접 메서드 호출**        |
| ----------------- | ------------- | --------------------------- |
| **`T`**           | 컴파일 에러   | 가능                        |
| **`T?`**          | 허용          | 불가 (`?.` 필요)            |
| **`T!` (플랫폼)** | 허용          | 가능, null이면 **런타임 NPE** |

- `T!`는 IDE와 컴파일러 메시지에만 나타나며 소스에 직접 쓸 수 없음
- 자바 쪽의 `@Nullable`·`@NotNull` 같은 어노테이션이 있으면 Kotlin이 읽어서 일반 널 가능·널 불가 타입으로 바꿈. Kotlin 2.1.0부터 `org.jspecify.annotations`(`@NonNull`·`@Nullable`·`@NullMarked`)의 불일치는 **기본값이 strict라서 경고가 아니라 에러**임 (어노테이션 종류별 처리는 unit09 참고)

> 💡 자바 라이브러리를 호출하는 경계에서는 **반환 타입을 명시적으로 `T?`로 선언**하는 것이 원칙이다. 플랫폼 타입을 그대로 흘려보내면 NPE가 호출 지점이 아니라 한참 뒤에서 터진다.

<br>

### 4. 값이 없는 상황을 어떻게 표현할 것인가

함수가 "결과를 못 줄 수 있다"면 네 가지 중 하나로 알린다. 기준은 **호출자가 이 상황을 정상 흐름으로 다뤄야 하는가**, 그리고 **없는 이유를 알아야 하는가**다.

| **방식**                | **쓰는 상황**                                  | **호출자가 받는 것**      |
| ----------------------- | ---------------------------------------------- | ------------------------- |
| **`T?` (null 반환)**    | 없음이 흔한 정상 결과, 이유가 하나뿐           | `?.`·`?:`로 즉시 처리     |
| **예외**                | 없으면 프로그램 버그·계약 위반                 | 처리할 의무 없음, 위로 전파 |
| **`Result<T>`**         | 실패 원인(예외)을 값으로 들고 다녀야 함        | `getOrNull`·`getOrElse` 등 |
| **sealed class**        | 실패 종류가 여럿이고 호출자가 종류별로 분기    | `when`이 모든 경우를 강제 |

sealed class의 상세는 unit06을 참고한다.

### 4-1. null 반환의 한계 — "없음"과 "실패"가 같은 null이 된다

`T?`는 null 하나로 모든 부재를 표현하므로, 이유가 둘 이상이면 호출자가 구분하지 못한다.

```kotlin
fun findUser(id: Long): User? =
    try { db.select(id) } catch (e: SQLException) { null }  // 위험

val user = findUser(1) ?: createUser(1)   // DB 장애인데 중복 가입 처리
```

DB 연결 실패도 "사용자 없음"으로 보이므로, 장애 상황에서 신규 사용자를 만들어 버리는 버그가 된다. 해결은 **서로 다른 의미를 다른 표현으로 분리**하는 것이다. "찾음·없음·실패"처럼 종류가 여럿이면 sealed 계층으로 결과 타입을 나눈다(unit06 참고). 간단한 경우에는 "없음"만 null로 두고 **인프라 실패는 예외로 던져** 두 가지를 분리해도 된다.

같은 문제가 표준 라이브러리에도 있다. `Map<String, String?>`에서 `map["k"]`가 null이면 키가 없는 것인지 값이 null인 것인지 알 수 없으므로, 구분이 필요하면 `containsKey`를 쓴다.

### 4-2. `first()`/`firstOrNull()` 쌍의 설계 관례

표준 라이브러리는 같은 동작을 두 버전으로 나눠 **호출자가 "없음"의 의미를 고르게** 한다.

| **예외를 던지는 쪽** | **null을 반환하는 쪽** | **고르는 기준**              |
| -------------------- | ---------------------- | ---------------------------- |
| `first()`            | `firstOrNull()`        | 빈 컬렉션이 버그인가, 정상인가 |
| `list[i]`            | `getOrNull(i)`         | 범위 밖이 버그인가, 정상인가 |
| `"12".toInt()`       | `toIntOrNull()`        | 잘못된 입력이 예외 상황인가  |

직접 API를 만든다면 같은 규칙을 따른다. **`findX()`는 예외, `findXOrNull()`은 null**처럼 이름에 의미를 싣고, 호출자가 계약을 고를 수 있도록 두 버전을 함께 제공한다. 한쪽만 제공해야 한다면 "없음이 버그인지"를 기준으로 고른다.

> ⚠️ 이 관례는 이유가 하나뿐일 때만 통한다. 실패 이유가 여럿이면 `OrNull`로 뭉개지 말고 4-1처럼 분리한다.

<br>

### 5. 강제 단언 `!!`을 피해야 하는 이유

`!!`는 "이 값은 절대 null이 아니다"라고 컴파일러에게 단언하고, null이면 그 자리에서 NPE를 던진다. 컴파일러의 보호를 **개발자가 스스로 해제**하는 것이다.

- 널 가능성 검증을 런타임으로 미루므로 컴파일 시점 안전성을 포기함
- `a!!.b!!.c!!`는 어느 지점에서 터졌는지 스택 트레이스만으로 구분하기 어려움
- 리팩터링으로 "절대 null이 아니다"라는 전제가 깨져도 컴파일러가 알려주지 않음

```kotlin
// 안티패턴: 검사와 단언이 분리되어 반복됨
fun sendMail(user: User?) {
    if (user != null && user.address != null) {
        mailer.send(user!!.address!!.city!!)
    }
}

// 개선: 안전 호출 + 엘비스로 조기 종료
fun sendMail(user: User?) {
    val city = user?.address?.city ?: return
    mailer.send(city)
}
```

| **상황**                              | **대안**                              |
| ------------------------------------- | ------------------------------------- |
| null이면 기본값                       | `?:`                                  |
| null이면 즉시 종료·예외               | `?: return` / `?: throw` (결과는 널 불가 타입) |
| null이 아닐 때만 블록 실행            | `?.let { }`                           |
| 계약상 null일 수 없음을 명시          | `requireNotNull()` / `checkNotNull()` (메시지를 붙일 수 있음) |
| 나중에 초기화되는 프로퍼티            | `lateinit`, `by lazy` (6장)           |

<br>

### 6. 나중에 초기화되는 프로퍼티 — nullable var · lateinit · by lazy

생성자에서 값을 줄 수 없는 프로퍼티는 세 방식으로 선언한다. 기준은 **누가, 언제 값을 채우는가**와 **초기화 전의 null이 의미를 갖는가**다.

| **방식**                | **누가 채우나**                       | **초기화 전 상태**              |
| ----------------------- | ------------------------------------- | ------------------------------- |
| **`var x: T? = null`**  | 외부 코드, 여러 번·해제도 가능        | null이 정상 상태 (아직 없음)    |
| **`lateinit var x: T`** | 프레임워크·콜백이 한 번 주입          | 존재하면 안 됨 (접근 시 예외)   |
| **`val x by lazy { }`** | 자기 자신, 첫 접근 때 한 번           | 외부에서 관찰할 수 없음         |

- **nullable var**: 값이 없는 상태가 도메인에서 의미가 있을 때(로그인 전, 선택 해제, 리소스 해제 후 다시 null). 쓸 때마다 `?.` 처리가 필요하다
- **lateinit**: 생성 직후 DI·`onCreate`·테스트 `setUp` 같은 **정해진 시점에 반드시 채워지는** 값. 사용처마다 null 검사를 하지 않아도 된다
- **by lazy**: 초기화가 비싸거나 필요 없을 수도 있는 값. `val`이라 바뀌지 않고, 초기화 로직이 프로퍼티와 함께 선언된다

**lateinit의 제약과 동작**

- `var` 프로퍼티에만 쓸 수 있고, 타입은 **널 불가이면서 기본 타입(`Int`, `Boolean` 등)이 아니어야** 함. 클래스 프로퍼티는 주 생성자에 선언할 수 없고 커스텀 getter·setter도 둘 수 없음 (지역 변수·최상위 프로퍼티에는 사용 가능)
- 초기화 전에 접근하면 `UninitializedPropertyAccessException`이 발생하고, 메시지에 프로퍼티 이름이 들어 있음
- `::prop.isInitialized`로 확인할 수 있지만, 이 검사가 자주 필요하다면 nullable로 설계하는 편이 맞음

**lateinit은 nullable보다 나은 설계인가**: 절반만 그렇다.

| **관점**         | **lateinit**                                        | **nullable var**              |
| ---------------- | --------------------------------------------------- | ----------------------------- |
| 사용 코드        | 검사 없이 사용 (널 불가 타입)                       | 매번 `?.`·`?:` 필요           |
| 실패 시 오류     | 이름이 명시된 예외 → NPE보다 원인 추적이 쉬움       | 컴파일러가 강제하므로 런타임 실패 없음 |
| 컴파일 보장      | 없음. "채워진다"는 계약을 개발자가 지킴             | 있음                          |

초기화 순서가 코드로 보장되는 경우(프레임워크 생명주기)에만 lateinit이 이득이고, 그렇지 않으면 **런타임 NPE를 더 읽기 쉬운 예외로 바꿨을 뿐**이다.

**by lazy와 멀티스레드**: `lazy { }`는 기본적으로 락을 걸어 초기화 블록을 한 번만 실행하므로 여러 스레드에서 써도 안전하다. 스레드 안전 모드(`SYNCHRONIZED`·`PUBLICATION`·`NONE`)와 초기화 예외 후 재시도 같은 내부 동작은 unit07을 참고한다.

<br>

### 7. 컬렉션과 제네릭에서의 널 처리

**널 가능성이 놓일 수 있는 두 자리**

| **타입**            | **의미**                      | **다루는 법**                        |
| ------------------- | ----------------------------- | ------------------------------------ |
| `List<String?>`     | 리스트는 있고, 원소가 null일 수 있음 | `filterNotNull()`, `mapNotNull { }` |
| `List<String>?`     | 원소는 모두 값, 리스트가 null일 수 있음 | `?.`, `?: emptyList()`              |
| `List<String?>?`    | 둘 다 null일 수 있음          | 바깥부터 `?: emptyList()` 후 안쪽 `filterNotNull()` |

```kotlin
val raw: List<String?>? = fetch()
val clean: List<String> = raw.orEmpty().filterNotNull()
```

`filterNotNull()`의 시그니처는 `fun <T : Any> Iterable<T?>.filterNotNull(): List<T>`다. 컴파일러는 함수 본문이 아니라 **선언된 반환 타입 `List<T>`**를 보고 결과를 널 불가로 취급한다. 변환과 null 제거를 한 번에 하려면 `mapNotNull { }`을 쓴다.

**타입 파라미터 `T`는 null을 허용한다**: 상한이 없으면 `T`의 기본 상한은 `Any?`이므로 `T`에 `String?`도 들어간다. 이러면 null이 "값"과 "없음 표시"로 섞인다.

```kotlin
fun <T> List<T>.firstOrNone(): T? = firstOrNull()
// T가 String?이면 null 반환이 "빈 리스트"인지 "원소가 null"인지 구분 불가

fun <T : Any> List<T>.firstOrNone(): T? = firstOrNull()   // 원소는 null 불가
```

`T : Any`는 **null을 "없음"의 표시로 쓰는 API**(위처럼 `T?`를 반환하거나, null을 센티널로 쓰는 캐시·레지스트리)에서 모호함을 없애기 위해 쓴다. 단순히 값을 담아 나르기만 하는 컨테이너(`Box<T>`)는 null이 들어와도 문제가 없으므로 제한하지 않는다.

<br>

### 8. 안전 캐스트 `as?`

`as`는 실패 시 `ClassCastException`을 던지지만, **`as?`는 실패 시 null**을 돌려준다. `is` 검사를 통과하면 스마트 캐스트가 적용되므로 대부분의 경우 `as`보다 `is`가 안전하다.

```kotlin
fun describe(value: Any?): String {
    val text = value as? String ?: return "문자열이 아님"
    return "길이 ${text.length}"
}
```

`as?`는 `?:`보다 우선순위가 높아 `(value as? String) ?: return ...`으로 해석된다.

<br>

### 9. 정리 — 면접·실무 체크포인트

| **질문**                                | **핵심 답변**                                                        |
| --------------------------------------- | -------------------------------------------------------------------- |
| 플랫폼 타입이란?                        | 자바에서 온 널 정보 없는 `T!`. 경계에서 `T?`로 받는 것이 원칙        |
| null 반환·예외·sealed 중 선택 기준은?   | 없음이 정상인가, 실패 이유가 여럿인가                                |
| nullable·`lateinit`·`by lazy` 선택 기준은? | null이 정상 상태 / 정해진 시점에 주입 / 첫 접근 시 자기 초기화    |

Kotlin의 널 안전성은 **타입 시스템**의 기능이며, 자바 경계(플랫폼 타입)와 `!!`가 그 보호막의 구멍이다. `lateinit`처럼 검사를 개발자 계약으로 넘기는 곳과 함께, 코드 리뷰에서 먼저 볼 지점이다.

자바 상호운용 시 널 어노테이션 처리는 **unit09(자바 상호운용)**를 참고한다.
