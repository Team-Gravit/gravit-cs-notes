## 위임과 프로퍼티

**위임(Delegation)**은 "상속 대신 합성"을 언어 문법(`by`)으로 지원하는 Kotlin의 기능이다. 클래스 수준에서는 인터페이스 구현을 다른 객체에 넘기고, 프로퍼티 수준에서는 getter/setter 로직을 별도 객체에 맡긴다. 이 문서는 프로퍼티의 기본 구조, `by` 위임의 두 형태, `lazy`와 표준 위임, 커스텀 위임 프로퍼티를 다룬다.

<br>

### 1. Kotlin 프로퍼티의 구조

Java는 필드를 직접 노출하거나 `getX()`/`setX()`를 관례로 쓴다. Kotlin은 이 둘을 **프로퍼티 하나**로 묶는다.

| **항목**         | **Java 필드**                              | **Kotlin 프로퍼티**                                   |
| ---------------- | ------------------------------------------ | ----------------------------------------------------- |
| **호출 문법**    | 필드는 `obj.x`, 접근자는 `obj.getX()`      | 항상 `obj.x`                                          |
| **저장 공간**    | 필드가 곧 저장 공간                        | **backing field**는 필요할 때만 생성                  |
| **로직 추가**    | 필드 → getter로 바꾸면 호출부도 수정       | 접근자를 추가해도 **호출부는 그대로**                 |

- Kotlin 프로퍼티는 JVM에서 **getter/setter 메서드 쌍**(필요할 때만 private 필드 추가)으로 컴파일된다. 그래서 Java에서는 `getX()`/`setX()`로 보인다 (unit09 참고)
- `val`은 getter만, `var`는 getter와 setter를 자동 생성한다. 접근자를 직접 정의하면 그 본문이 쓰인다
- backing field는 기본 접근자를 쓰거나 접근자 안에서 `field`를 참조할 때만 만들어진다. `field`를 쓰지 않는 접근자만 있으면 저장 공간이 없다
- `private set`으로 setter 가시성만 좁히면 **외부는 읽기만, 내부는 쓰기**가 된다

```kotlin
class Account {
    var balance: Long = 0
        private set                       // 외부에서는 읽기 전용

    val isEmpty: Boolean                  // backing field 없음 — 접근할 때마다 계산
        get() = balance == 0L

    var nickname: String = ""
        set(value) {
            require(value.isNotBlank()) { "닉네임은 비어 있을 수 없음" }
            field = value.trim()          // field = backing field
        }
}
```

> ⚠️ 접근자 안에서 `field` 대신 **프로퍼티 이름**을 쓰면 그것은 저장 값이 아니라 getter/setter 호출이다. `get() = name.trim()`은 getter가 자기 자신을 다시 부르는 무한 재귀가 되어 `StackOverflowError`로 끝난다. 저장 값에 접근하려면 반드시 `field`를 쓴다.

backing field가 없는 **계산 프로퍼티**는 getter가 접근할 때마다 실행된다. 필드 읽기처럼 보이지만 계산 비용이 크면 호출할 때마다 반복되고, 부수 효과(저장·로깅)를 넣으면 읽기만 해도 상태가 바뀐다. 비싼 계산은 한 번만 하도록 `lazy`(5절)로 캐시하고, 부수 효과는 함수로 분리한다.

<br>

### 2. 클래스 위임 — 인터페이스 구현을 넘기기

`class A(b: B) : I by b`는 "인터페이스 `I`의 모든 멤버 호출을 `b`에게 전달하라"는 뜻이다. 컴파일러가 전달 메서드를 생성해 주므로 데코레이터·래퍼의 보일러플레이트가 사라진다.

기능을 덧붙이려고 상속을 쓰면 **부모 구현의 내부 호출 방식에 종속**된다. 아래 `HashSet`의 `addAll`은 `AbstractCollection.addAll`을 물려받은 것이고, 이 구현은 원소마다 `add`를 호출한다.

```kotlin
// 상속: 부모 addAll이 내부에서 add를 부르면 오버라이드한 add도 실행됨
class CountingSet<T> : HashSet<T>() {
    var added = 0
    override fun add(element: T): Boolean { added++; return super.add(element) }
    override fun addAll(elements: Collection<T>): Boolean {
        added += elements.size
        return super.addAll(elements)
    }
}

// 위임: 합성한 inner에 맡기고, 관심 있는 메서드만 오버라이드
class CountingSet<T>(private val inner: MutableSet<T> = HashSet()) : MutableSet<T> by inner {
    var added = 0
    override fun add(element: T): Boolean { added++; return inner.add(element) }
    override fun addAll(elements: Collection<T>): Boolean {
        added += elements.size
        return inner.addAll(elements)
    }
}
```

오버라이드한 멤버는 직접 구현이 쓰이고, 나머지는 컴파일러가 생성한 전달 메서드가 `inner`를 호출한다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-kotlin/unit07/self-call-delegation.png" width="100%">

`HashSet.addAll`은 내부에서 원소마다 `add`를 호출하므로, 상속 방식 `CountingSet`은 개수를 **이중 계산**한다. `addAll(listOf(1, 2, 3))`을 부르면 오버라이드한 `addAll`이 3을 더하고, 부모 `addAll`이 부른 `add`가 3을 더 보태 `added`가 6이 된다. 위임 방식은 3이다. 그림의 **두 번째 칸**이 이유를 보여 준다. 상속은 부모 안의 `this.add()`가 오버라이드를 타지만, 위임은 `inner`가 래퍼의 존재를 모르므로 자기 `add`만 부른다.

> 💡 공식 문서도 같은 규칙을 적는다. 위임 클래스에서 오버라이드한 멤버는 위임 객체의 다른 멤버에서 호출되지 않고, 위임 객체는 자기 구현만 본다. 그래서 위임은 취약한 기반 클래스 문제를 피하지만, 위임 객체의 **자기 호출까지 가로채고 싶다면** 위임이 답이 아니다.

<br>

### 3. 프로퍼티 위임 — 접근자 로직을 객체에 맡기기

프로퍼티 위임은 **접근자 로직의 재사용 수단**이다. 같은 접근자 로직을 여러 프로퍼티에 반복하면 중복이 생긴다. 예를 들어 "값이 바뀔 때마다 로그를 남긴다"를 프로퍼티 10개에 각각 setter로 쓰면 10번 복사해야 한다. `val x: T by delegate`는 이 로직을 **객체 하나**로 빼서 재사용하게 한다. `x`를 읽으면 `delegate.getValue()`가, 쓰면 `setValue()`가 호출된다.

컴파일러는 위임 객체를 숨은 필드에 보관하고, 접근자가 그 객체에 전달하도록 코드를 생성한다. 공식 문서의 형태는 다음과 같다.

```kotlin
class C {
    private val prop$delegate = MyDelegate()
    var prop: Type
        get() = prop$delegate.getValue(this, this::prop)
        set(value: Type) = prop$delegate.setValue(this, this::prop, value)
}
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-kotlin/unit07/property-delegate-flow.png" width="100%">

- `getValue(thisRef, property)`/`setValue(thisRef, property, value)`는 **`operator` 함수**이고, 시그니처만 맞으면 어떤 클래스든 위임 객체가 된다
- `thisRef`는 프로퍼티를 가진 객체(확장 프로퍼티면 확장 대상)이고, 그 타입이나 상위 타입으로 받아야 한다. `property`는 이름·타입을 담은 `KProperty<*>`다. 위임 객체가 프로퍼티 이름을 알 수 있는 이유다

<br>

### 4. 표준 라이브러리의 위임

| **위임**                       | **동작**                                                | **용도**                                |
| ------------------------------ | ------------------------------------------------------- | --------------------------------------- |
| **lazy { }**                   | `val`. 최초 접근 시 한 번 계산하고 캐시                 | 비용 큰 초기화 지연, 순환 의존 회피     |
| **Delegates.observable(init)** | `var`. 값을 **저장한 뒤** 콜백(property, old, new) 호출 | 변경 감지, 로깅, UI 갱신                |
| **Delegates.vetoable(init)**   | `var`. 저장 **전에** 콜백 호출, `false`면 변경 거부     | 유효성 검증                             |
| **Delegates.notNull()**        | `var`. 초기화 전에 읽으면 예외                          | `lateinit`을 못 쓰는 `Int` 등           |
| **Map / MutableMap**           | 프로퍼티 이름을 **키**로 맵에서 읽고 씀                 | 설정·파싱 결과를 객체처럼 접근          |
| **다른 프로퍼티 (`::prop`)**   | 접근을 다른 프로퍼티로 **전달**. `$delegate` 필드를 만들지 않음 | 이름 변경 시 하위 호환(`@Deprecated`)   |

`notNull()`은 `T : Any`로 선언되어 `Int` 같은 타입에도 쓸 수 있다.

### 4-1. observable과 setter 오버라이드

변경 감지는 setter를 직접 쓸 수도 있다. 둘의 차이는 재사용성과 값 변환 가능 여부다.

| **항목**       | **observable 위임**                   | **setter 직접 작성**                   |
| -------------- | ------------------------------------- | -------------------------------------- |
| **보일러플레이트** | 프로퍼티마다 한 줄, 로직은 람다 재사용 | 프로퍼티마다 `field` 관리 코드 작성    |
| **이전 값**    | 콜백 인자 `old`로 제공                | `val old = field`로 직접 보관          |
| **값 변환**    | 저장 후 호출이라 **불가** (거부는 vetoable) | `field = value.trim()`처럼 가능     |

변환이 필요하면 setter, 같은 감지 로직을 여러 프로퍼티에 쓰면 위임이 맞다.

> ⚠️ `observable` 콜백은 값이 **이미 저장된 뒤** 실행되므로, 콜백 안에서 같은 프로퍼티에 다시 대입하면 콜백이 또 호출된다. 조건 없이 대입하면 무한 재귀(`StackOverflowError`)다. 재대입이 꼭 필요하면 `if (new < 0) count = 0`처럼 **다음 호출에서 조건이 거짓**이 되게 하거나, 값을 바꾸려는 목적이면 `vetoable`이나 setter로 옮긴다.

### 4-2. Map 위임

JSON·설정 파싱 결과를 객체처럼 접근할 때 쓴다. `val`은 읽기 전용 `Map`으로, `var`는 `MutableMap`으로 위임할 수 있다.

```kotlin
class Settings(map: Map<String, Any?>) {
    val theme: String by map                         // map["theme"]
    val fontSize: Int by map                         // map["fontSize"]
}
```

| **상황**                        | **결과**                                                              |
| ------------------------------- | --------------------------------------------------------------------- |
| **키가 없음**                   | 접근 시 `NoSuchElementException`. `withDefault`로 만든 맵은 기본값 제공 |
| **값 타입이 선언과 다름**       | 컴파일러는 맵 값 타입을 검증하지 못해 **런타임에야** 드러남           |

<br>

### 5. lazy의 동작 원리와 스레드 안전 모드

`lazy`도 특별한 문법이 아니라 위임 규약을 따르는 객체일 뿐이다. 표준 라이브러리 함수 `lazy`가 `Lazy<T>` 객체를 반환하고, `Lazy<T>`가 `getValue`를 제공해 위임 대상이 된다. 값은 최초 접근 시 람다를 실행해 만들고 이후에는 저장된 값을 돌려준다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-kotlin/unit07/lazy-states.png" width="100%">

그림의 **빨간 화살표**가 핵심이다. 람다가 예외를 던지면 값이 저장되지 않으므로 상태가 "초기화 전"에 머물고, 다음 접근에서 람다를 다시 실행한다. 공식 문서도 초기화가 예외를 던지면 다음 접근 때 재초기화를 시도한다고 명시한다.

| **모드 (`LazyThreadSafetyMode`)** | **여러 스레드가 동시에 첫 접근하면**                         | **선택 기준**                         |
| --------------------------------- | ------------------------------------------------------------ | ------------------------------------- |
| **SYNCHRONIZED** (기본값)         | 락으로 **한 스레드만** 초기화, 모든 스레드가 같은 값을 봄    | 초기화가 **정확히 한 번**이어야 할 때 |
| **PUBLICATION**                   | 여러 스레드가 초기화 람다를 각자 실행할 수 있으나 **계산된 값 중 하나만 채택**되어 모든 스레드가 같은 값을 봄 | 람다가 부수 효과 없고 락을 피할 때    |
| **NONE**                          | 락 없음. 여러 스레드가 접근하면 동작이 정해져 있지 않음      | **한 스레드**에서만 접근이 확실할 때 (안드로이드 UI 등) |

```kotlin
class ReportService(private val repo: ReportRepository) {
    // 필요할 때 한 번만 생성 (기본 SYNCHRONIZED)
    private val template: Template by lazy { Template.compile(repo.loadTemplateSource()) }

    // 한 스레드에서만 접근이 확실하면 락 비용 제거
    private val cache by lazy(LazyThreadSafetyMode.NONE) { HashMap<String, Report>() }
}
```

> ⚠️ 예외가 나면 다시 실행되므로, 실패할 수 있는 외부 호출(네트워크·파일)을 `lazy` 안에 두면 **접근할 때마다 같은 실패를 반복**한다. 초기화에 실패 처리가 필요하면 `lazy` 밖에서 결과를 받아 두는 편이 낫다.

**`lateinit`과의 차이**: `lateinit`은 `var`에만 쓰고 **외부에서 초기화**한다. 기본 타입은 쓸 수 없고(미초기화를 `null`로 표시하기 때문), 커스텀 getter/setter도 둘 수 없다. 초기화 전에 읽으면 `UninitializedPropertyAccessException`이 난다. `lazy`는 `val` 전용이고 **프로퍼티가 스스로 초기화**한다. 둘의 선택 기준은 unit01(Null Safety 설계)을 참고한다.

<br>

### 6. 커스텀 위임 프로퍼티 만들기

### 6-1. ReadOnlyProperty · ReadWriteProperty 인터페이스

`getValue`/`setValue` 시그니처를 강제해 주는 표준 인터페이스를 구현하면 시그니처 실수를 컴파일러가 잡아 준다.

```kotlin
// 값이 바뀔 때만 저장하고 변경 이력을 남기는 위임
class Audited<T>(private var value: T, private val log: MutableList<String>) : ReadWriteProperty<Any?, T> {
    override fun getValue(thisRef: Any?, property: KProperty<*>): T = value

    override fun setValue(thisRef: Any?, property: KProperty<*>, newValue: T) {
        if (value != newValue) {
            log += "${property.name}: $value → $newValue"
            value = newValue
        }
    }
}

class Profile(log: MutableList<String>) {
    var email: String by Audited("", log)
    var age: Int by Audited(0, log)
}
```

```
log = []
p.email = "a@x.com"   → log: ["email:  → a@x.com"]
p.email = "a@x.com"   → 값이 같아 기록 없음
p.age = 30            → log: ["email:  → a@x.com", "age: 0 → 30"]
```

- 위임 객체가 `property.name`을 받으므로 **하나의 클래스가 프로퍼티마다 다르게** 동작할 수 있다 (환경 변수·DB 컬럼처럼 이름 기반 저장소 매핑)
- 읽기 전용은 `ReadOnlyProperty { thisRef, prop -> ... }`처럼 람다로 만들 수 있다

### 6-2. provideDelegate — 위임 생성 시점에 개입하기

`operator fun provideDelegate(thisRef, property)`를 정의하면 프로퍼티가 **초기화될 때 한 번** 호출되어, 위임 객체를 만들기 전에 이름 검증이나 등록을 할 수 있다.

```kotlin
class Config(private val source: Map<String, String>) {
    val dbUrl: String by required()            // 키 "dbUrl"이 없으면 객체 생성 시점에 실패

    private fun required() = PropertyDelegateProvider { _: Config, prop ->
        val v = source[prop.name] ?: error("설정 키 없음: ${prop.name}")
        ReadOnlyProperty<Config, String> { _, _ -> v }
    }
}
```

<br>

### 7. 정리 — 면접·실무 체크포인트

| **질문**                                 | **핵심 답변**                                                                   |
| ---------------------------------------- | ------------------------------------------------------------------------------- |
| 위임 객체의 자기 호출이 래퍼를 거치는가? | **거치지 않음**. 위임 객체는 래퍼를 모른다 (상속은 거침)                        |
| 프로퍼티 위임은 어떻게 컴파일되는가?     | `$delegate` 필드 + 접근자가 `getValue`/`setValue`를 호출                        |
| getter에서 `field` 대신 이름을 쓰면?     | getter 자기 호출 → `StackOverflowError`                                         |
| observable 콜백에서 같은 프로퍼티를 바꾸면? | 저장 후 호출이라 콜백이 다시 실행됨. 조건 없으면 무한 재귀                   |
| `lazy`의 기본 모드와 예외 시 동작은?     | **SYNCHRONIZED**. 예외 시 값이 저장되지 않아 **다음 접근 때 재실행**            |
| `lateinit`과 `lazy`의 차이는?            | `lateinit`은 `var`·외부 초기화·기본 타입 불가, `lazy`는 `val`·자기 초기화       |
| Map 위임에서 키가 없으면?                | `NoSuchElementException` (`withDefault`로 기본값)                               |

위임은 합성을 문법으로 지원하는 장치이고, 프로퍼티 위임은 접근자 로직의 재사용 수단이다. `val`의 의미와 읽기 전용이 불변과 다른 이유는 **unit08(가시성과 불변성)**을 참고한다.
