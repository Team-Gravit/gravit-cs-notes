## 불변 객체와 값 설계

**불변 객체(Immutable Object)**는 생성 이후 상태가 절대 바뀌지 않는 객체다. 상태가 바뀌지 않으면 동기화 없이 스레드 간에 공유할 수 있고, 해시 컬렉션의 키로 안전하며, 어디서 값이 바뀌었는지 추적할 필요가 없어진다. `final`·`record`·**방어적 복사**는 Java에서 불변성을 구현하는 세 축이고, "값(value)"을 표현하는 클래스를 어떻게 설계할지가 이 유닛의 주제다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-java/unit10/shared-mutable-vs-immutable.png" width="100%">

<br>

### 1. 불변 객체가 중요한 이유

위 그림의 ①은 한 객체를 여럿이 쥐고 있을 때 누군가 쓰면 나머지가 영향을 받는 상황이고, ②는 바꿀 수 없어서 그런 일이 없는 상황이다.

| **이점**               | **이유**                                                                 | **관련 유닛** |
| ---------------------- | ------------------------------------------------------------------------ | ------------- |
| **스레드 안전**         | 읽기만 있으므로 락 없이 공유할 수 있다. 발행 조건은 2절 참고                  | unit08, 09    |
| **안전한 공유·캐싱**     | 같은 인스턴스를 재사용해도 된다 (`Integer` 캐시, `String` 상수 풀)           | unit01        |
| **해시 키로 안전**       | `hashCode`가 변하지 않아 `HashMap`·`HashSet`에서 잃어버리지 않는다            | unit03        |
| **실패 원자성**          | 메서드 도중 예외가 나도 객체가 반쯤 바뀐 상태로 남지 않는다                   | unit05        |
| **추론 용이**            | 받은 시점의 값이 계속 유지되므로 "누가 언제 바꿨나"를 추적하지 않아도 된다      | -             |

단점은 값이 바뀔 때마다 **새 객체**를 만든다는 것이다. 반복문에서 문자열을 `+`로 이어 붙이면 매번 새 `String`이 생기므로, 이럴 때는 `StringBuilder` 같은 **가변 동반 클래스**로 조립한 뒤 불변 객체로 바꾼다.

<br>

### 2. final의 정확한 의미

`final`은 "한 번만 대입할 수 있다"는 뜻이며, 붙는 위치에 따라 의미가 다르다.

| **대상**       | **의미**             | **불변성과의 관계**                                   |
| -------------- | -------------------- | ----------------------------------------------------- |
| **변수·필드**   | 재대입 불가           | **참조가 고정될 뿐, 가리키는 객체는 바뀔 수 있음**         |
| **메서드**      | 하위 클래스에서 재정의 불가 | 불변 클래스의 동작을 하위 클래스가 깨지 못하게 막음   |
| **클래스**      | 상속 불가             | 가변 하위 클래스가 불변 계약을 위반하는 것을 차단         |

```java
final List<String> tags = new ArrayList<>();
tags.add("java");           // 가능: 참조는 final이지만 내용은 가변
tags = new ArrayList<>();   // 컴파일 오류: 재대입 불가
```

> ⚠️ **`final` ≠ 불변**: `final` 필드를 가진 클래스라도 그 필드가 가변 객체(`List`, `Date`, 배열)를 가리키면 클래스는 불변이 아니다. 불변성은 필드 하나가 아니라 **클래스 설계 전체**의 속성이다.

> 💡 JLS 17.5는 `final` 필드에 특별한 보장을 준다. 생성자가 끝난 뒤에야 객체 참조를 볼 수 있는 스레드는 **`final` 필드의 초기화된 값을 반드시 본다**. 그 필드가 가리키는 객체·배열도 `final` 필드만큼은 최신 상태로 보인다. 일반 필드는 이 보장이 없어 초기화 전 값이 보일 수 있다(unit08 DCL 참고). 단 **생성자 안에서 `this`를 다른 스레드가 볼 수 있는 곳에 써 버리면** 보장이 깨진다. 불변 객체가 동기화 없이 공유되는 근거가 이 규칙이다.

<br>

### 3. 불변 클래스 작성 규칙

Effective Java가 정리한 다섯 가지 규칙이다.

1. **상태 변경 메서드(setter)를 제공하지 않는다**
2. **클래스를 확장할 수 없게 한다**: `final class`, 또는 생성자를 `private`으로 하고 정적 팩토리를 제공한다
3. **모든 필드를 `private final`로 선언한다**
4. **가변 컴포넌트를 외부에 노출하지 않는다**: 받을 때와 내줄 때 **방어적 복사**(4절)
5. **변경이 필요하면 새 객체를 반환한다**: `plus`, `withX` 같은 메서드(5절)

```java
public final class Money {
    private final long amount;
    private final Currency currency;

    private Money(long amount, Currency currency) {
        if (amount < 0) throw new IllegalArgumentException("음수: " + amount);
        this.amount = amount;
        this.currency = Objects.requireNonNull(currency);
    }

    public static Money of(long amount, Currency c) { return new Money(amount, c); }

    public Money plus(Money other) {           // 자신을 두고 새 객체 반환
        if (!currency.equals(other.currency))
            throw new IllegalArgumentException("통화 불일치");
        return new Money(amount + other.amount, currency);
    }

    @Override public boolean equals(Object o) {
        return o instanceof Money m && amount == m.amount && currency.equals(m.currency);
    }
    @Override public int hashCode() { return Objects.hash(amount, currency); }
}
```

값 객체는 동치성을 값으로 정의하므로 `equals`·`hashCode`를 반드시 함께 재정의한다(unit03). JDK의 대표적인 불변 클래스는 `String`·`BigDecimal`·`LocalDateTime`·래퍼 타입이다. 반면 `java.util.Date`·`Calendar`는 `setTime`·`set`으로 값이 바뀌는 가변 클래스라 새 코드에서는 `java.time`을 쓴다. `java.time.LocalDate`는 API 문서에 "immutable and thread-safe"로 명시되어 있다.

<br>

### 3-1. 생성 시점 검증

위 `Money`는 검증을 **생성자 한 곳**에서 한다. 불변 객체는 만들어진 뒤 바뀌지 않으므로, 생성 때 통과한 검증이 객체가 사라질 때까지 유효하다.

| **검증 위치**               | **이후 이 객체를 쓰는 코드**                          | **문제**                                      |
| --------------------------- | ----------------------------------------------------- | --------------------------------------------- |
| **생성자·팩토리 (객체 안)**  | 받은 값이 항상 유효하다고 믿고 쓴다                      | 없음. 잘못된 값은 만드는 순간 예외로 끝난다       |
| **호출자가 사용 전 검사**    | 쓰는 곳마다 검사해야 한다                               | 검사를 빠뜨린 경로가 생기고, 잘못된 객체가 퍼진다 |

- 가변 객체는 생성 후 setter로 다시 깨질 수 있어 한 번의 검증이 평생 보장되지 않는다. 불변이라서 "생성 시점 검증"이 성립한다
- 검증은 **방어적 복사 뒤**에 한다. 복사 전의 원본을 검사하면 검사와 복사 사이에 값이 바뀔 수 있다(4절)
- 검증 규칙이 바뀌어도 생성자 한 곳만 고치면 되고, 팩토리에 이름(`Money.of`)을 붙이면 어떤 입력을 받는지도 드러난다

<br>

### 4. 방어적 복사(Defensive Copy)

불변 클래스가 **가변 객체를 필드로 가질 때**, 외부 참조를 그대로 저장하거나 그대로 내주면 외부에서 내부 상태를 바꿀 수 있다. 그래서 **들어올 때와 나갈 때 모두 복사**한다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-java/unit10/defensive-copy.png" width="100%">

그림 ①의 `Order`와 ②의 `Order`가 같은 `src`를 받았는데 결과가 갈린다. 차이는 생성자의 한 줄이다.

```java
// 안티패턴: 참조를 그대로 저장·반환
public Order(List<Item> items) { this.items = items; }
public List<Item> items() { return items; }

// 개선: 들어올 때 복사. 복사본이 불변이라 나갈 때는 그대로 반환
public Order(List<Item> items) { this.items = List.copyOf(items); }
public List<Item> items() { return items; }   // 수정 시도 → UnsupportedOperationException
```

`List.copyOf`로 만든 리스트는 불변이므로 `order.items().add(x)`나 `clear()`를 부르면 `UnsupportedOperationException`이 발생한다. 그래서 접근자에서 다시 복사하지 않고 그대로 반환해도 안전하다.

| **방법**                                  | **원본과 분리**    | **결과**                                      |
| ----------------------------------------- | ------------------ | --------------------------------------------- |
| **`new ArrayList<>(src)`**                | 예                 | 가변. 그대로 내주면 다시 노출됨                   |
| **`Collections.unmodifiableList(src)`**   | **아니오**(뷰)      | 읽기 전용이지만 **원본이 바뀌면 함께 변함**. 내부에서 직접 만든 리스트를 읽기 전용으로 노출할 때 쓰고, 외부에서 받은 원본을 그대로 감싸면 위험함 |
| **`List.copyOf(src)`** / `Set.copyOf` / `Map.copyOf` | 예     | **불변**. 이 표에서 가장 안전. null 원소가 있으면 `NullPointerException` |
| **`array.clone()`**                       | 예                 | 가변(배열은 불변 불가). 들어올 때·나갈 때 모두 필요 |

> ⚠️ 방어적 복사는 **검사보다 먼저** 해야 한다. 매개변수를 검사한 뒤 복사하면, 그 사이에 다른 스레드가 원본을 바꾸는 **TOCTOU(Time-Of-Check to Time-Of-Use)** 문제가 생긴다. "복사 → 복사본 검사" 순서가 원칙이다. 복사는 **얕은 복사**라서 원소 자체가 가변이면 원소도 불변 타입이어야 진짜 불변이다.

<br>

### 4-1. List.of와 List.copyOf

둘 다 null 원소를 거부하는 불변 리스트 팩토리이고, `List.of`는 값을 직접 나열해 상수 리스트를 만들 때, `List.copyOf`는 외부에서 받은 컬렉션을 스냅샷으로 보관할 때 쓴다. `copyOf`의 입력이 이미 불변 리스트면 보통 복사 없이 그대로 쓰므로 불변 객체끼리 주고받아도 복사 비용이 들지 않는다(unit04 참고).

<br>

### 5. 일부만 바꾼 새 객체 — with 패턴

불변 객체의 값을 "바꾼다"는 것은 **바뀐 값을 가진 새 객체를 돌려주는 것**이다. `java.time`이 이 패턴의 표준 예다. API 문서에도 "Returns a copy of this `LocalDate`", "This instance is immutable and unaffected by this method call"로 쓰여 있다.

```java
LocalDate d = LocalDate.of(2026, 1, 31);
LocalDate next = d.plusDays(1);          // 2026-02-01, d는 그대로
LocalDate fixed = d.withDayOfMonth(15);  // 2026-01-15, d는 그대로
```

| **이름 규칙**           | **의미**                              | **예**                          |
| ----------------------- | ------------------------------------- | ------------------------------- |
| **`plusX`·`minusX`**    | 연산 결과를 새 객체로                   | `plusDays`, `Money.plus`        |
| **`withX`**             | 한 필드만 바꾼 복사본                   | `withDayOfMonth`, `withName`    |
| **`setX`는 쓰지 않는다** | 호출자가 "제자리 변경"으로 오해한다      | -                               |

**필드가 많아지면 with 메서드가 문제가 된다.**

```java
public record Period(LocalDate start, LocalDate end) {
    public Period {
        if (start.isAfter(end)) throw new IllegalArgumentException();
    }
    public Period withStart(LocalDate v) { return new Period(v, end); }
    public Period withEnd(LocalDate v)   { return new Period(start, v); }
}

p.withStart(laterStart).withEnd(laterEnd);   // 중간 객체에서 예외 가능
```

| **문제**                              | **이유**                                                     |
| ------------------------------------- | ------------------------------------------------------------ |
| **메서드가 필드 수만큼 늘어난다**       | 각 메서드가 모든 필드를 나열해 생성자를 부르므로 필드 추가 때 전부 고쳐야 한다 |
| **중간 객체가 만들어진다**              | 두 필드를 바꾸면 객체가 두 번 생기고, 중간 상태에도 검증이 돈다      |
| **함께 유효해야 하는 규칙이 깨진다**     | 위 코드에서 `laterStart`가 기존 `end`보다 늦으면 `withStart`에서 예외가 난다 |

**빌더 패턴**은 값을 가변 빌더에 모았다가 `build()`에서 **한 번에** 객체를 만든다. 빌더는 잠깐 쓰고 버리는 가변 객체이고, 결과물만 불변이다. 검증도 `build()` 때 한 번만 돈다.

```java
Period moved = p.toBuilder()          // 기존 값으로 빌더 채움
        .start(laterStart)            // 중간 객체 없음, 검증 아직 안 함
        .end(laterEnd)
        .build();                     // 여기서 한 번 검증
```

<br>

### 5-1. 반환값을 버리는 실수

with 패턴의 함정은 **결과를 받지 않으면 아무 일도 일어나지 않는다**는 것이다. 컴파일은 되고 예외도 없다.

```java
d.plusDays(1);        // 버그: 새 객체를 버렸고 d는 그대로
d = d.plusDays(1);    // 결과를 받아야 한다
```

예방은 `plus`·`with` 같은 이름으로 "새 값을 돌려준다"는 걸 드러내고 `void` setter 모양을 피하는 것이 기본이다. 정적 분석 도구로 반환값 무시를 잡을 수도 있다.

`String.concat`이 같은 문제의 고전적인 예다. 새 문자열을 돌려줄 뿐 원본을 바꾸지 않는다.

<br>

### 6. record — 값 클래스의 표준

**record(Java 16 정식)**는 "데이터를 담는 불변 캐리어"를 선언하는 문법이다. 컴포넌트 필드(`private final`)·생성자·접근자·`equals`·`hashCode`·`toString`을 컴파일러가 만들어 주므로 3절의 규칙 대부분이 자동으로 지켜진다.

```java
public record Money(long amount, Currency currency) {
    public Money {                           // 컴팩트 생성자: 검증·정규화
        if (amount < 0) throw new IllegalArgumentException("음수");
        Objects.requireNonNull(currency);
    }
    public Money plus(Money other) {
        if (!currency.equals(other.currency))
            throw new IllegalArgumentException("통화 불일치");
        return new Money(amount + other.amount, currency);
    }
}
```

| **항목**           | **내용**                                                              |
| ------------------ | --------------------------------------------------------------------- |
| **자동 생성**       | 정식 생성자, 컴포넌트명과 같은 접근자(`amount()`), `equals`/`hashCode`/`toString` |
| **불변성**          | 컴포넌트는 `private final`이고 **인스턴스 필드는 추가할 수 없다**(static은 가능)   |
| **상속**            | 암묵적으로 `final`. 다른 클래스는 못 상속하지만 **인터페이스 구현은 가능**        |
| **컴팩트 생성자**    | 매개변수 선언 없이 검증·정규화만 쓰고, 필드 대입은 끝에서 자동으로 수행됨         |
| **얕은 불변**       | 컴포넌트가 가변 객체면 그 변경은 막지 못하므로 **방어적 복사가 필요**             |

```java
public record Order(String id, List<Item> items) {
    public Order {
        items = List.copyOf(items);   // 매개변수를 불변 복사본으로 교체
    }
    // items() 접근자는 불변 리스트를 반환하므로 재정의할 필요가 없다
}
```

컴팩트 생성자에서 불변 복사본으로 교체하면 자동 생성된 접근자가 곧바로 안전해지므로 접근자를 재정의할 필요가 없다.

record는 값 의미론을 강제하므로 식별자로 동일성을 판단하고 상태가 변하는 JPA 엔티티 같은 객체에는 맞지 않는다. DTO·값 객체·좌표·복합 키·API 응답 모델에 적합하다.

**sealed 인터페이스(Java 17)**와 결합하면 "정해진 형태 중 하나"를 표현하는 합 타입이 되고, `switch` 패턴 매칭(Java 21)에서 모든 경우를 컴파일러가 검사한다.

```java
public sealed interface PaymentResult permits Approved, Declined {}
public record Approved(String txId) implements PaymentResult {}
public record Declined(String reason) implements PaymentResult {}

String describe(PaymentResult r) {
    return switch (r) {              // case가 빠지면 컴파일 오류
        case Approved a -> "승인 " + a.txId();
        case Declined d -> "거절: " + d.reason();
    };
}
```

<br>

### 7. 값 설계의 판단 기준

| **상황**                                                | **선택**                                  | **이유**                              |
| ------------------------------------------------------- | ----------------------------------------- | ------------------------------------- |
| **값 자체가 의미**(금액, 좌표, 기간, 이메일)              | **record** 또는 불변 클래스                 | 동치성이 값 기준, 공유·캐싱 안전          |
| **식별자로 구분되고 상태가 변함**(회원, 주문)             | 가변 엔티티 클래스                          | 같은 식별자면 값이 달라도 같은 객체        |
| **대량 반복 갱신**(문자열 조립, 대형 배열 누적)            | 가변 동반 클래스 후 불변으로 변환            | 객체 생성 비용 회피                       |
| **컬렉션을 외부에 반환**                                  | `List.copyOf` 또는 `Stream.toList()`        | 호출자가 내부 상태를 못 바꿈              |
| **여러 스레드가 공유하는 설정·스냅샷**                    | 불변 객체 + `volatile`/`AtomicReference` 교체 | 읽기에 락이 필요 없고 교체만 원자적       |

**흔한 실수**

- 접근자에서 내부 배열·컬렉션을 그대로 반환해 캡슐화가 깨진다
- "`setter`만 없으면 불변"이라고 생각해 가변 필드 참조 노출을 놓친다
- 불변 객체에 `withX()` 대신 편의상 setter를 추가해 불변 계약을 깬다
- record에 Lombok `@Data` 같은 가변 스타일을 섞으려 한다

> 💡 "불변 객체는 매번 새로 만들어서 느리지 않나요?"에는 두 가지로 답한다. 첫째, 작고 수명이 짧은 객체는 대부분 Young 영역에서 금방 회수된다(unit02 참고). 둘째, HotSpot의 탈출 분석은 메서드 밖으로 나가지 않는 객체의 할당을 제거할 수 있다(unit01 참고). 병목이 프로파일링으로 확인된 지점에서만 가변 동반 클래스를 쓴다.

<br>

`equals`/`hashCode` 규약은 **unit03**, 불변 객체가 동시성 문제를 없애는 원리는 **unit08**·**unit09**, 불변 컬렉션 구현체는 **unit04**와 함께 볼 것.
