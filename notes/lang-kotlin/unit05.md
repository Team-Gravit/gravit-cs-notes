## 확장 함수와 스코프 함수

**확장 함수(Extension Function)**는 이미 만들어진 클래스를 고치지 않고 멤버처럼 호출하는 함수를 바깥에서 추가하는 기능이다. **스코프 함수(Scope Function)**는 객체를 받아 그 컨텍스트 안에서 블록을 실행하는 표준 라이브러리 함수 다섯 개(`let`·`run`·`with`·`apply`·`also`)다. 둘을 잇는 개념이 **수신 객체 지정 람다(lambda with receiver)**이며, 스코프 함수 중 `run`·`with`·`apply`가 이를 받는다. 이 문서는 확장 함수가 정적으로 해석되는 원리, 수신 객체 지정 람다, 스코프 함수의 선택 기준, `inline`이 `return`에 주는 영향을 다룬다.

<br>

### 1. 확장 함수가 필요한 이유와 동작 원리

`String` 같은 라이브러리 클래스는 고칠 수 없어서, 자바에서는 `StringUtils.lastChar(s)`처럼 정적 유틸리티 메서드를 만든다. 확장 함수는 이 정적 메서드를 **호출 문법만 멤버처럼** 바꾼 것이다.

```kotlin
fun String.lastChar(): Char = this[length - 1]   // String이 수신 타입, this가 수신 객체

"kotlin".lastChar()   // 'n' — 컴파일 결과는 StringExtKt.lastChar("kotlin") 정적 호출
```

컴파일하면 **수신 객체를 첫 인자로 받는 정적 메서드**가 되고 클래스는 바뀌지 않는다. 이 한 가지에서 아래 제약이 모두 나온다.

| **할 수 있는 것** | **할 수 없는 것 (이유)** |
| --- | --- |
| 외부 클래스에 호출 문법 추가 | `private`·`protected` 접근 (수신 타입 바깥에 선언된 확장) |
| 제네릭 수신 타입 `fun <T> List<T>.endpoints(): Pair<T, T> = first() to last()` | 필드 추가 (클래스가 안 바뀜) |
| 확장 프로퍼티 (getter·setter만 정의) | 오버라이드 (정적 해석, 2절) |
| 널 가능 수신 타입 | 같은 시그니처의 멤버 덮어쓰기 (3절) |

수신 타입 바깥에 선언된 확장은 그 타입의 `private`·`protected` 멤버에 접근할 수 없다. 그 결과 **확장 함수는 캡슐화를 깨지 않는다**고 볼 수 있고, 내부 상태가 필요한 동작은 확장으로 만들기 어렵다.

**확장 프로퍼티**는 필드가 없어 초기화식(`= 1`)을 쓸 수 없고 getter·setter로 동작만 정의한다. 상태를 저장해야 하면 확장으로는 불가능하므로, 대상 객체를 감싼 **래퍼 클래스**(위임은 unit07 참고)나 객체를 키로 하는 **외부 맵**에 값을 둔다. 코틀린 문서의 예도 외부 맵(`houseNumbers[this]`)을 getter·setter가 읽고 쓰는 방식이다.

**널 가능 수신 타입**은 `this`가 null일 수 있다는 뜻이다. 호출하는 쪽에서 `?.` 없이 바로 부를 수 있어서 `isNullOrBlank()`, `orEmpty()` 같은 표준 함수가 이 방식이다.

```kotlin
fun String?.orDash(): String = if (this.isNullOrBlank()) "-" else this   // 본문에서 this는 null일 수 있다

val name: String? = null
name.orDash()   // "-" — 안전 호출 없이 호출. NPE 없음
```

> ⚠️ 널 가능 수신 확장은 호출부만 봐서는 null이 들어가도 안전한지 알 수 없다. 이름·문서에 null 처리 규칙(`orXxx`, `isNullOrXxx`)을 드러내야 한다.

<br>

### 2. 정적 디스패치와 그 함정

멤버 함수는 **런타임 객체의 실제 타입**으로 호출이 결정되지만(동적 디스패치), 확장 함수는 **컴파일 시점의 변수 선언 타입**으로 결정된다(정적 디스패치). 클래스 바깥에 선언한 확장은 정적 메서드이므로 오버라이드 개념이 없다.

```kotlin
open class Shape
class Circle : Shape()

fun Shape.describe() = "도형"
fun Circle.describe() = "원"

val c: Circle = Circle()
val s: Shape = Circle()   // 실제 객체는 Circle
c.describe()              // "원"   — 변수 타입이 Circle이므로 Circle의 확장이 호출된다
s.describe()              // "도형" — 변수 타입이 Shape이므로 Shape용 확장이 고정된다
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-kotlin/unit05/dispatch-compare.png" width="100%">

> ⚠️ 하위 타입마다 다른 동작이 필요하면 확장 함수가 아니라 멤버 함수나 인터페이스로 정의한다. 확장 안에서 `when (this)`로 분기할 수도 있다 (sealed 계층은 unit06 참고).

<br>

### 3. 멤버와의 충돌, 임포트, 멤버 확장

| **상황** | **결과** |
| --- | --- |
| 같은 이름·같은 시그니처의 멤버가 있다 | **멤버가 우선**. 그 호출에서 확장은 선택되지 않음 |
| 같은 이름이지만 파라미터가 다르다 | 시그니처가 맞는 쪽이 선택됨 (확장이 멤버를 **오버로드**) |
| 다른 패키지에 정의됐다 | 임포트해야 보임. 같은 이름이 여럿이면 임포트로 고름 |

라이브러리가 나중에 같은 시그니처의 멤버를 추가하면 소스를 안 고쳐도 다시 컴파일할 때 호출이 멤버로 바뀐다. 클래스 안에 선언한 **멤버 확장**은 그 클래스 안에서만 보이고(밖에서 호출하면 unresolved reference), 수신 객체가 둘 있다. 그 클래스는 **디스패치 수신 객체**, 확장 대상은 **확장 수신 객체**다. 이름이 겹치면 확장 수신 객체가 우선하고, 바깥은 `this@클래스명`으로 가리킨다. 확장 함수에도 일반 함수와 같은 가시성 변경자(`private`·`internal` 등)를 적용할 수 있어 파일·모듈 내부 헬퍼로 제한할 수 있다 (unit08 참고).

```kotlin
class Connection {
    fun Host.getConnectionString() {
        toString()                  // Host.toString() — 확장 수신 객체 우선
        this@Connection.toString()  // Connection.toString()
    }
}
```

<br>

### 4. 수신 객체 지정 람다 — 확장 함수와 같은 원리

함수 타입 `T.() -> R`은 "`T`의 확장 함수처럼 쓰는 람다"다. 호출할 때 `T` 객체(수신 객체)를 넘기면, 람다 안에서 `this`가 그 객체이고 멤버를 `this` 없이 호출할 수 있다. `this`를 쓰는 이유가 확장 함수 본문과 같다.

```kotlin
fun String.shout(): String = this.uppercase() + "!"       // 확장 함수: this = String
val shout: String.() -> String = { this.uppercase() + "!" }  // 수신 객체 지정 람다: this = String

fun build(block: StringBuilder.() -> Unit): String =
    StringBuilder().apply(block).toString()                // block 안에서 this = StringBuilder

build { append("a"); append("b") }   // "ab"
```

반대로 일반 람다 `(T) -> R`은 객체를 인자(`it`)로 받는다. 스코프 함수는 이 두 람다 타입과 반환값 두 가지를 조합한 것이다.

<br>

### 5. 스코프 함수 다섯 가지

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-kotlin/unit05/scope-matrix.png" width="100%">

| **함수** | **수신 객체 전달** | **대표 용도** |
| --- | --- | --- |
| **let** | 확장, `it` | 널이 아닐 때만 실행, 결과를 다른 값으로 변환 |
| **run** | 확장, `this` | 객체 설정 + 결과 계산을 한 번에 |
| **with** | 일반 함수(인자로 받음), `this` | 이미 있는 객체로 여러 멤버를 묶어 호출 |
| **apply** | 확장, `this` | 객체 **초기화·설정** (빌더 스타일) |
| **also** | 확장, `it` | 로깅·검증 같은 **부수 효과**를 체인 중간에 삽입 |

```kotlin
// 표준 라이브러리 정의를 단순화한 것 (실제로는 contract 선언이 더 붙는다)
inline fun <T, R> T.let(block: (T) -> R): R = block(this)
inline fun <T, R> T.run(block: T.() -> R): R = block()
inline fun <T> T.apply(block: T.() -> Unit): T { block(); return this }
inline fun <T> T.also(block: (T) -> Unit): T { block(this); return this }
inline fun <T, R> with(receiver: T, block: T.() -> R): R = receiver.block()
```

**선택 기준**

스코프 함수는 새로운 기능을 주지 않고 같은 코드를 더 간결하고 읽기 쉽게 쓰게 해 줄 수 있다(코틀린 문서). 어느 것을 고를지는 성능이 아니라 **의도를 이름으로 드러내는지**로 정한다(`inline`은 6절).

- **널 처리 + 변환**: `user?.let { it.name.uppercase() }` (unit01 참고)
- **생성 후 설정**: `Intent().apply { action = ...; putExtra(...) }` — 이름을 반복하지 않고 설정된 객체를 돌려받음
- **체인 중간 부수 효과**: `.also { log.debug("결과: $it") }` — 객체를 건드리지 않고 통과시키고, `it`을 쓰므로 바깥 `this`와 혼동이 없다
- **여러 멤버 호출 + 결과 계산**: `with(canvas) { drawLine(); width * height }` — 람다가 객체의 멤버를 여러 번 부르면 `this` 계열(`run`·`apply`·`with`)이 간결하다
- **초기화 블록이 값을 계산**: `val config = loadFile().run { parse(this).validated() }`

```kotlin
// 안티패턴: 임시 변수와 반복되는 이름, 널 검사가 뒤섞임
fun buildRequest(url: String?): Request? {
    if (url == null) return null
    val builder = Request.Builder()
    builder.url(url)
    builder.header("Accept", "application/json")
    return builder.build()
}

// 개선: 각 단계의 의도가 함수 이름으로 드러남
fun buildRequest(url: String?): Request? =
    url?.let { u ->
        Request.Builder().apply {      // this로 설정, 자기 자신 반환
            url(u)
            header("Accept", "application/json")
        }.build()
    }
```

**`this`가 가리키는 대상**은 가장 안쪽 수신 객체다. 바깥 수신 객체가 필요하면 클래스 이름 라벨(`this@Outer`)을 쓰거나, 바깥 객체를 `it` 계열(`let`·`also`)로 받아 이름을 붙이는 편이 읽기 쉽다.

```kotlin
class Outer(val label: String) {
    fun show(inner: Item) = inner.apply {
        name = "$name/${this@Outer.label}"   // name은 inner의 것, label은 Outer의 것
    }
}
```

> ⚠️ 스코프 함수는 가독성을 위한 도구다. 세 단계 이상 중첩하거나, 한 블록에서 `this`와 `it`을 섞거나, 단순 대입 한 줄에 `let`을 쓰면 오히려 읽기 어려워진다. 코틀린 공식 문서도 과용하면 읽기 어렵고 오류가 생길 수 있으니 **중첩을 피하고 체인할 때 `this`·`it`이 무엇인지 헷갈리지 않게 조심하라**고 권한다.

<br>

### 6. inline과 return — 스코프 함수가 return을 허용하는 이유

스코프 함수는 모두 `inline`이다. `inline`은 **함수 본문과 넘긴 람다를 호출한 자리에 그대로 복사**하라는 지시다. 람다 객체를 만들고 호출하는 비용이 줄고, 람다 본문이 **바깥 함수 안의 코드가 된다**는 점이 동작을 바꾼다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-kotlin/unit05/return-target.png" width="100%">

```kotlin
fun findName(id: String?): String {
    id?.let { return "찾음 $it" }   // 바깥 findName이 반환된다 (non-local return)
    val n = "abc".let {
        if (it.isEmpty()) return@let 0   // let 식의 값이 0이 될 뿐, 다음 줄로 이어진다
        it.length
    }
    return "없음 $n"
}
```

일반(인라인 아닌) 람다는 별도 함수 객체로 컴파일되어 그 안의 `return`이 바깥 함수를 끝낼 수 없다. 그래서 `return` 단독 사용이 금지되고 `return@라벨`만 허용된다. 인라인되면 람다 본문이 바깥 함수 본문에 들어가므로 `return`이 바깥 함수를 끝낼 수 있다. `return@let`의 라벨은 람다를 받는 함수 이름이 암묵 라벨로 붙는 것이다.

람다를 필드에 저장하거나 다른 함수에 넘겨야 하면 그 람다만 `noinline`으로 인라인에서 빼고, 다른 실행 컨텍스트에서 호출하면 `crossinline`으로 non-local return을 막는다.

`inline`은 람다를 받는 작은 함수에 쓴다. 큰 함수를 인라인하면 생성 코드가 커질 수 있고, 인라인할 람다도 `reified` 타입 파라미터도 없는 함수는 인라인해도 이득이 거의 없어 컴파일러가 경고한다.

<br>

### 7. 수신 객체 지정 람다로 DSL 만들기

`html { body { p("hi") } }` 같은 문법은 **수신 객체 지정 람다를 받는 함수를 중첩**해서 만든다. 각 단계의 구조는 같다.

1. 루트 함수가 `Html.() -> Unit`을 받고, `Html`을 만들어 `apply(init)`으로 람다를 실행한다
2. 수신 객체의 멤버(`body`)가 다시 `Body.() -> Unit`을 받는다
3. 람다 안에서는 가장 안쪽 `this`의 멤버(`p`)를 이름만으로 호출한다

```kotlin
class Body {
    val out = StringBuilder()
    fun p(text: String) { out.append("<p>$text</p>") }
}
class Html {
    val out = StringBuilder()
    fun body(init: Body.() -> Unit) { out.append("<body>").append(Body().apply(init).out).append("</body>") }
}
fun html(init: Html.() -> Unit): String = "<html>${Html().apply(init).out}</html>"

html { body { p("hi") } }   // <html><body><p>hi</p></body></html>
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-kotlin/unit05/dsl-receiver-nesting.png" width="100%">

중첩된 람다에서는 바깥 수신 객체의 멤버도 암묵적으로 보여서, `body { body { } }`처럼 엉뚱한 곳에서 `body`를 부를 수 있다. 이를 막는 `@DslMarker` 어노테이션이 있다는 점만 알아 두면 된다.

<br>

### 8. 자주 하는 실수

- **`x?.let { } ?: run { }`으로 if-else 흉내**: `let` 람다가 **null을 반환하면** `x`가 null이 아니어도 `run`이 실행된다. 분기는 `if (x != null) ... else ...`로 쓴다
- **`apply` 반환값 오해**: `val x = obj.apply { }`의 `x`는 계산 결과가 아니라 `obj` 자신이다. 결과가 필요하면 `run`
- **`also`에서 객체 수정**: `also`는 부수 효과용이다. 수정은 `apply`
- **확장으로 다형성 흉내**: 상위 타입 변수로 부르면 상위 타입 확장이 선택된다 (2절)

<br>

### 9. 정리 — 면접·실무 체크포인트

| **질문** | **핵심 답변** |
| --- | --- |
| 확장 함수는 어떻게 컴파일되는가? | 수신 객체를 첫 인자로 받는 **정적 메서드**. 클래스는 안 바뀌어 필드 추가 불가, 바깥에 선언된 확장은 private 접근 불가 |
| 멤버와 이름이 같으면? | 같은 시그니처면 **멤버 우선**, 시그니처가 다르면 확장이 오버로드 |
| 상위 타입 변수로 하위 확장을 부르면? | **선언 타입 기준(정적 디스패치)**이라 상위 확장이 호출됨 |
| 수신 객체 지정 람다란? | `T.() -> R` 타입의 람다. 확장 함수처럼 `this`가 `T` 객체. `run`·`apply`·`with`·DSL의 기반 |
| `let`·`also` 와 `run`·`apply`의 차이는? | 일반 람다(`it`) vs 수신 객체 지정 람다(`this`). 반환값은 `let`·`run`은 람다 결과, `also`·`apply`는 객체 자신 |
| `let` 안의 `return`은 어디로 가는가? | 인라인이라 **바깥 함수**가 반환된다. 람다만 끝내려면 `return@let` |
| 스코프 함수를 쓰지 말아야 할 때는? | 중첩이 깊어 `this`가 모호할 때, 단순 대입 한 줄일 때, if-else를 흉내 낼 때 |
