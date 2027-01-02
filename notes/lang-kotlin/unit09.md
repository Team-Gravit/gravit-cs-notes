## 자바 상호운용

Kotlin은 JVM 바이트코드로 컴파일되어 **자바 코드와 양방향으로 호출**할 수 있지만, 두 언어의 개념(프로퍼티·널 가능성·최상위 함수·기본 인자·람다)이 1:1로 대응하지 않아 경계에서 변환 규칙을 알아야 한다. 이 문서는 두 방향의 호출 규칙, Spring·JPA·Jackson 같은 자바 프레임워크가 Kotlin 클래스에 요구하는 것, 어노테이션 대상, SAM 변환, 널 어노테이션을 다룬다. 경계에서 필요한 것은 **널 정보(어노테이션)**, **호출 편의(`@Jvm*`)**, **람다 호환(`fun interface`)** 세 가지로 요약된다.

<br>

### 1. 자바를 Kotlin에서 호출하기

| **자바**                      | **Kotlin에서 보이는 모습**        | **비고**                                  |
| ----------------------------- | --------------------------------- | ----------------------------------------- |
| `getName()` / `setName()` 쌍  | `name` 프로퍼티                   | `boolean isActive()`는 `isActive` 그대로  |
| `void` 메서드                 | `Unit` 반환                       | 정적 멤버는 `ClassName.member`            |
| `throws IOException`          | `try/catch`를 강제하지 않음       | Kotlin에는 검사 예외가 없다               |
| `int[]` / `Integer[]`         | `IntArray` / `Array<Int>`         | 가변 인자에는 스프레드 `*` 사용           |
| 널 어노테이션 없는 타입       | 플랫폼 타입 `T!`                  | unit01 참고                               |

<br>

### 2. Kotlin을 자바에서 호출하기

JVM에는 프로퍼티·기본 인자·파일 단위 함수가 없다. 컴파일러가 아래처럼 바꾸고, 어색한 부분은 `@Jvm*` 어노테이션으로 고친다.

| **Kotlin 선언**                  | **자바에서 보이는 형태**                     | **보완**                      |
| -------------------------------- | -------------------------------------------- | ----------------------------- |
| 최상위 함수 (`Utils.kt`)         | `UtilsKt.fn()` — 파일명 + Kt 클래스의 static | `@file:JvmName("Utils")`      |
| `val x` / `var x`                | `getX()` / `setX()`                          | `@JvmField` (필드 직접 노출)  |
| `const val`                      | static 필드 (`Obj.CONST`, 최상위는 `파일명Kt.CONST`) | 불필요               |
| `object Foo { fun bar() }`       | `Foo.INSTANCE.bar()`                         | `@JvmStatic`                  |
| `companion object { fun bar() }` | `Foo.Companion.bar()`                        | `@JvmStatic`                  |
| 기본 인자가 있는 함수            | **전체 인자**를 받는 메서드 하나뿐           | `@JvmOverloads`               |
| 예외를 던지는 함수               | `throws` 없음                                | `@Throws(IOException::class)` |
| 타입 소거 후 시그니처가 같은 오버로드 | 같은 JVM 시그니처 → 컴파일 에러         | `@JvmName("fnForInts")`       |

각 변환의 이유는 JVM의 제약이다.

- **최상위 함수**: JVM에서 함수는 반드시 클래스 안에 있어야 하므로 파일 하나가 `파일명Kt` 클래스가 된다.
- **기본 인자**: JVM 메서드 시그니처에는 기본값이 없다. `@JvmOverloads`는 기본값이 있는 파라미터마다, 그 파라미터와 오른쪽의 기본값 있는 파라미터를 뺀 오버로드를 만든다.
- **예외**: 자바 컴파일러는 `throws` 선언을 보고 `catch` 가능 여부를 판단한다. Kotlin 함수에는 선언이 없어서 `@Throws`가 없으면 자바에서 `IOException`을 잡는 코드가 컴파일 에러다.
- **`const val`**: 컴파일 시점 상수라 static 필드로 나가므로 `Obj.CONST`(최상위는 `파일명Kt.CONST`)로 바로 읽고 어노테이션이 필요 없다.

**`@JvmStatic`이 없을 때와 있을 때**

```kotlin
class Money(val amount: Long) {
    companion object {
        fun zero() = Money(0)              // ① 어노테이션 없음
        @JvmStatic fun one() = Money(1)    // ② @JvmStatic
        @JvmField val KRW = "KRW"          // 자바: Money.KRW (필드)
    }
    @JvmOverloads
    fun format(locale: String = "ko", symbol: Boolean = true): String = TODO()
    // 자바: format(), format("ko"), format("ko", true)
}
```

```java
Money.Companion.zero();   // ① Companion 싱글턴 객체를 거쳐 호출
Money.zero();             // ① 컴파일 에러 — static zero()가 없음
Money.one();              // ② 진짜 static 메서드
Money.Companion.one();    // ② 인스턴스 메서드도 남아 있어 호출 가능
```

자바에서 쓰일 공개 API라면 `@JvmStatic`, `@JvmOverloads`, `@file:JvmName`을 기본으로 고려한다.

> ⚠️ **흔한 오해**: "companion object 멤버는 자바의 static과 같다"고 생각하기 쉽다. 실제로는 `Money.Companion` 객체의 **인스턴스 메서드**이고, `@JvmStatic`이 바깥 클래스에 진짜 static 메서드를 추가로 만든다.

<br>

### 3. 자바 프레임워크가 Kotlin 클래스에 요구하는 것

Spring·JPA·Jackson은 리플렉션과 런타임 프록시로 동작한다. Kotlin의 기본값은 이 방식과 세 군데에서 어긋난다.

| **Kotlin의 기본값**       | **프레임워크가 필요로 하는 것**                  | **해결**                  |
| ------------------------- | ------------------------------------------------ | ------------------------- |
| 클래스·멤버가 **final**   | 프록시용 하위 클래스 (트랜잭션·AOP, 지연 로딩)   | **all-open**              |
| 인자 없는 생성자가 없음   | 리플렉션으로 빈 객체를 만든 뒤 필드를 채움 (JPA) | **no-arg**                |
| 같은 이유 (Jackson)       | JSON 필드를 생성자에 연결                        | **jackson-module-kotlin** |

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-kotlin/unit09/final-vs-open.png" width="100%">

그림 ①에서 프록시가 만들어지지 못하는 이유가 `final`이다. **all-open**은 등록한 어노테이션이 붙은 클래스의 클래스·멤버를 컴파일할 때 `open`으로 바꾸는 컴파일러 플러그인이고, `kotlin-spring` 플러그인이 Spring 어노테이션에 이를 적용한다. 프록시 방식 자체는 be-spring unit02를 참고한다.

**no-arg**는 등록한 어노테이션이 붙은 클래스에 자바와 리플렉션만 호출할 수 있는 무인자 생성자를 만들어 주는 플러그인이다. `kotlin-jpa` 플러그인이 `@Entity` 등에 이를 적용한다.

**Jackson**은 기본 생성자가 없으면 역직렬화하지 못한다. `jackson-module-kotlin`은 생성자가 하나인 클래스는 **생성자 파라미터 이름**으로 JSON 필드를 매핑해 기본 생성자 없이 역직렬화하며, `ObjectMapper().registerKotlinModule()`로 등록한다.

> ⚠️ **JPA 엔티티를 data class로 만들지 않는다.** 엔티티의 동일성은 식별자 기준인데 data class는 모든 생성자 프로퍼티로 `equals`·`hashCode`·`toString`을 만들어, 연관 관계에서 지연 로딩이나 무한 재귀를 일으킬 수 있다 (unit06 참고).

<br>

### 4. 어노테이션 사용 지점 대상 (use-site target)

Kotlin 프로퍼티 하나는 **생성자 파라미터 + 필드 + getter(+setter)** 로 컴파일된다. 어노테이션을 프로퍼티에 붙이면 이 중 어디에 붙을지를 컴파일러가 정해야 한다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-kotlin/unit09/annotation-targets.png" width="100%">

대상을 쓰지 않으면 어노테이션의 `@Target`에 맞는 대상 중 **param → property → field 순서**로 하나 이상 고르고(예: 생성자 프로퍼티는 param과 field에 함께 붙을 수 있다), 셋 다 안 맞으면 오류다. 결과는 Kotlin 버전에 따라 다를 수 있다. 프레임워크가 getter를 읽는데 어노테이션이 getter에는 붙지 않으면 "붙였는데 동작하지 않는" 현상이 생긴다. 이럴 때 대상을 직접 쓴다.

| **대상**    | **붙는 곳**       | **쓰는 상황**                              |
| ----------- | ----------------- | ------------------------------------------ |
| `@param:`   | 생성자 파라미터   | 생성자 바인딩 (Jackson 생성자, 생성자 주입) |
| `@field:`   | 백킹 필드         | 필드를 읽는 프레임워크 (JPA 필드 접근 등)  |
| `@get:`     | getter 메서드     | getter를 읽는 프레임워크 (직렬화, 검증 등) |
| `@set:`     | setter 메서드     | setter를 읽는 프레임워크                   |

```kotlin
class User(
    @field:NotBlank val name: String,            // 필드에 붙임
    @get:JsonProperty("user_id") val id: Long,   // getter에 붙임
)
```

`@property:`는 Kotlin 전용이라 자바에서는 보이지 않는다. 이 밖에 `@file:`, `@delegate:`, `@receiver:`, `@setparam:` 등이 있다.

<br>

### 5. SAM 변환 — 람다와 함수형 인터페이스

**SAM(Single Abstract Method)** 인터페이스는 추상 메서드가 하나뿐인 인터페이스다. 람다를 SAM 인터페이스 자리에 넘기면 컴파일러가 구현 객체로 바꿔 준다.

| **인터페이스 종류**             | **Kotlin에서 람다 전달** | **자바에서 람다 전달**                   |
| ------------------------------- | ------------------------ | ---------------------------------------- |
| **자바 SAM 인터페이스**         | 가능 (자동 변환)         | 가능                                     |
| **Kotlin `fun interface`**      | 가능                     | 가능                                     |
| **Kotlin 일반 인터페이스**      | **불가** (object 표현식) | 가능 (자바는 추상 메서드 하나면 허용)    |
| **Kotlin 함수 타입 `(A) -> B`** | 가능                     | 가능하지만 `Unit.INSTANCE` 필요          |

- **자바 SAM**: `executor.execute { println("실행") }`처럼 넘기고, 변수에 담을 때는 SAM 생성자 `Runnable { }`로 타입을 밝힌다. 파라미터가 자바 SAM 타입인 Kotlin 함수에도 변환이 적용된다 (Kotlin 1.4부터).
- **Kotlin 인터페이스**: Kotlin 1.4부터 `fun`을 붙인 인터페이스만 SAM 변환 대상이다. Kotlin에는 함수 타입이 있어서 일반 인터페이스는 추상 메서드가 하나여도 변환하지 않는다.
- **함수 타입을 자바에서 호출**: `(Int) -> String`은 `Function1<Integer, String>`으로 보이고, `Unit`을 반환하는 람다는 `return Unit.INSTANCE;`를 써야 한다.

```kotlin
interface Validator { fun validate(s: String): Boolean }      // 일반: object 표현식 필요
fun interface Validator { fun validate(s: String): Boolean }  // fun interface
val v = Validator { it.isNotBlank() }                         // 람다로 생성
```

**함수 타입과 fun interface 선택 기준**

| **상황**                                       | **선택**                      | **이유**                               |
| ---------------------------------------------- | ----------------------------- | -------------------------------------- |
| Kotlin 코드끼리 함수 하나를 넘김               | **함수 타입** `(A) -> B`      | 새 타입이 필요 없고 가장 가볍다        |
| 이름 있는 계약, 전용 확장 함수, 기본 구현 멤버 | **fun interface**             | 새 타입이라 멤버와 확장을 붙일 수 있다 |
| 자바 호출자가 많음                             | **fun interface** 또는 `java.util.function` | `Function1`·`Unit.INSTANCE`를 피한다 |
| 추상 메서드가 둘 이상                          | 일반 인터페이스               | fun interface는 추상 멤버가 정확히 하나 |

**변환된 람다는 런타임에 어떤 객체가 되나**

- 컴파일러가 람다를 구현 객체로 바꾸는 방식(`invokedynamic` 등)은 버전에 따라 달라지는 구현 세부이므로 동작 규칙에는 영향이 없다.
- **동일성에 기대지 않는다**: 람다 식은 객체를 만드는 식이라 같은 모양의 람다를 두 번 쓰면 서로 다른 객체다. 그래서 해제가 필요한 리스너는 변수에 담아 같은 인스턴스로 등록·해제한다.

```kotlin
val l = Runnable { poll() }
emitter.addListener(l); emitter.removeListener(l)       // 같은 인스턴스 → 해제됨
emitter.addListener { poll() }
emitter.removeListener { poll() }                       // 다른 객체 → 해제 안 됨
```

<br>

### 6. 널 어노테이션 처리

자바 코드에 인식되는 널 어노테이션이 있으면 Kotlin은 플랫폼 타입 대신 **일반 널 가능·널 불가 타입**으로 읽어 컴파일 시점 검사를 적용한다.

| **어노테이션 계열**                         | **Kotlin의 처리**                                     |
| ------------------------------------------- | ----------------------------------------------------- |
| **JetBrains** (`org.jetbrains.annotations`) | 인식                                                  |
| **JSpecify** (`org.jspecify.annotations`)   | `@NullMarked` 범위는 널 불가 기본. 위반은 기본이 **오류(strict)** |
| **JSR-305** (`javax.annotation`)            | 기본은 경고 (`-Xjsr305=warn`). `-Xjsr305=strict`로 오류 승격 |
| **Android** (`androidx.annotation` 등)      | 인식                                                  |
| **기타**                                    | FindBugs, Eclipse, Lombok `@NonNull`, RxJava 3, Vert.x도 인식 |

JSpecify를 strict로 처리하는 것은 Kotlin 2.1부터다. JSR-305의 `strict`는 공식 문서가 실험적 기능으로 분류한다.

```java
@NullMarked
public class UserRepository {
    public User find(long id) { ... }               // 반환값 널 불가로 해석
    public @Nullable User findOrNull(long id) { ... }
}
```

```kotlin
val u1: User = repo.find(1)          // OK — 플랫폼 타입이 아니라 User로 읽힘
val u2: User = repo.findOrNull(1)    // 컴파일 에러 — User?를 User에 대입
val u3 = repo.findOrNull(1)?.name    // 안전 호출 필요
```

반대 방향도 있다. Kotlin 함수의 널 불가 파라미터에 자바가 null을 넘기면 타입 시스템이 막을 수 없다. 그래서 Kotlin은 널 불가 파라미터를 받는 **공개 함수에 런타임 null 검사**를 넣어, 자바가 null을 넘기면 즉시 `NullPointerException`이 나고 문제가 경계에서 드러난다.

> ⚠️ Spring Framework는 5에서 JSR-305 메타 어노테이션 기반의 자체 널 어노테이션(`org.springframework.lang`)을 도입했고, **7에서 이를 deprecated 처리하고 JSpecify로 이전**했다. Spring 7 이전의 JSR-305 기반 어노테이션은 Kotlin에서 기본이 경고라 오류로 받으려면 `-Xjsr305=strict`가 필요하다. 자바 라이브러리의 반환값이 `T!`로 보이면 어노테이션이 인식되지 않은 것이다.

<br>

### 7. 제네릭 가변성과 와일드카드

자바에는 선언 지점 변성이 없고 사용 지점 와일드카드만 있다. 그래서 Kotlin의 `List<out T>`는 **파라미터 위치에서 `List<? extends T>`** 로 변환되고(`T`가 `String`처럼 final 타입이면 와일드카드 없음), 반환 타입은 와일드카드 없이 내보낸다. 번거로우면 `@JvmSuppressWildcards`로 제거하고(`List<@JvmSuppressWildcards Item>` → 자바 `List<Item>`), 필요하면 `@JvmWildcard`로 강제한다.

<br>

### 8. suspend 함수를 자바에 노출하기

`suspend fun`은 자바에서 **마지막 파라미터로 `Continuation`이 추가된 메서드**로 보인다. `suspend fun load(): User`는 `Object load(Continuation<? super User> c)`가 된다. 자바 호출자가 `Continuation`을 직접 구현하는 것은 비현실적이므로, 자바 협업 라이브러리는 suspend 함수를 Kotlin 전용으로 두고 자바에는 **`CompletableFuture`나 블로킹 래퍼**처럼 언어별 진입점을 분리해 제공하는 것이 관례다.

```kotlin
class UserService(private val scope: CoroutineScope) {
    suspend fun load(id: Long): User = TODO()

    fun loadAsync(id: Long): CompletableFuture<User> =
        scope.future { load(id) }                   // kotlinx-coroutines-jdk8
    fun loadBlocking(id: Long): User =
        runBlocking { load(id) }                    // 호출 스레드 점유 — 요청 스레드에서는 지양
}
```

<br>

### 9. 정리

프록시가 안 만들어지면 all-open, 객체 생성이 안 되면 no-arg·jackson-module-kotlin, 어노테이션이 안 먹으면 `@field:`·`@get:`, 자바에서 호출이 불편하면 `@Jvm*`, `catch`가 컴파일 에러면 `@Throws`, 결과가 `T!`이면 널 어노테이션 설정을 확인한다. 플랫폼 타입의 위험과 처리는 **unit01(Null Safety 설계)**, `internal`의 이름 맹글링은 **unit08(가시성과 불변성)**, data class의 동작은 **unit06**을 참고한다.
