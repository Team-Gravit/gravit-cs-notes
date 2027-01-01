## equals와 hashCode 계약

`equals()`는 두 객체가 **논리적으로 같은지(동치성)**를, `hashCode()`는 객체를 **해시 기반 자료구조에서 빠르게 찾기 위한 정수**를 정의한다. 두 메서드는 `Object`에 정의된 **규약(contract)**으로 묶여 있어, 하나만 재정의하거나 규약을 어기면 `HashMap`·`HashSet`에서 "분명히 넣었는데 못 찾는" 버그가 생긴다.

| **컬렉션** | **같은 원소 판단 기준** | **절** |
| --- | --- | --- |
| **HashMap · HashSet** | `hashCode()`로 버킷 선택 → `equals()`로 확정 | 4 |
| **TreeMap · TreeSet** | `compareTo()`(또는 `Comparator`)가 0인가 | 8 |
| **둘 다 쓰는 클래스** | 두 기준이 **일치**해야 컬렉션을 바꿔도 결과가 같다 | 8 |

<br>

### 1. 동일성과 동치성, 기본 구현

| **비교 방식** | **연산** | **기준** |
| --- | --- | --- |
| **동일성** | `==` | **같은 객체(같은 참조)**인가 (기본형은 값 비교) |
| **동치성** | `equals()` | **논리적으로 같은 값**인가 |

`Object`의 기본 `equals()`는 같은 참조일 때만 `true`이고(Javadoc: "가장 구별적인 동치 관계"), 기본 `hashCode()`는 **객체마다 따로 정해지는 값**이라 내용과 무관하다. 그래서 필드가 같은 두 객체도 재정의하지 않으면 `equals`가 `false`이고 해시도 다르다. 값 클래스는 둘 다 **내용 기준으로 재정의**한다.

| **클래스** | **equals** | **hashCode** |
| --- | --- | --- |
| **Object** | 같은 참조일 때만 `true` | 객체별 값 (내용과 무관) |
| **String** | 문자 내용이 같으면 `true` | 내용으로 계산: `s[0]*31^(n-1) + … + s[n-1]` |
| **Double 같은 래퍼** | 값이 같으면 `true` | 값에서 계산 |

```java
String a = new String("java");
String b = new String("java");

System.out.println(a == b);        // false — 서로 다른 객체
System.out.println(a.equals(b));   // true  — 내용이 같음
```

> 💡 오토박싱한 같은 값의 `Integer`를 `==`로 비교하면 기본 설정에서 -128~127은 `true`, 그 밖은 `false`가 나오는 현상은 **`Integer` 캐시** 때문이다. 래퍼 타입은 항상 `equals()`로 비교한다.

<br>

### 2. equals() 규약

`Object.equals()`의 Javadoc이 요구하는 조건이다. `null`이 아닌 모든 참조 `x`, `y`, `z`에 대해 성립해야 한다.

| **규약** | **조건** | **위반 시 문제** |
| --- | --- | --- |
| **반사성** | `x.equals(x)`는 `true` | `ArrayList`처럼 `equals`로만 비교하는 컬렉션에서 넣은 객체를 `contains`로 못 찾음 |
| **대칭성** | `x.equals(y)`면 `y.equals(x)` | 비교 순서에 따라 결과가 달라짐 |
| **추이성** | `x~y`, `y~z`면 `x~z` | 상속 계층에서 필드를 추가하면 깨짐 |
| **일관성** | 비교 정보가 안 바뀌면 결과가 항상 같음 | 네트워크·시간 등 외부 상태에 의존하면 위반 |
| **null 처리** | `x.equals(null)`은 `false` | `NullPointerException` 발생 |

**대칭성 위반 예시** — 다른 타입과의 호환을 시도하면 깨진다.

```java
// 안티패턴: String과도 같다고 판단하려다 대칭성 위반
public final class CaseInsensitiveString {
    private final String s;
    public CaseInsensitiveString(String s) { this.s = s; }

    @Override
    public boolean equals(Object o) {
        if (o instanceof CaseInsensitiveString cis) return s.equalsIgnoreCase(cis.s);
        if (o instanceof String str) return s.equalsIgnoreCase(str);   // 문제의 분기
        return false;
    }
}
// cis.equals("java") → true 이지만 "java".equals(cis) → false : 대칭성 위반
```

> ⚠️ **추이성과 상속**: `Point`를 상속한 `ColorPoint`가 색 필드를 추가하고 `equals`를 재정의하면, 둘을 섞어 비교할 때 추이성이 깨진다. 구체 클래스를 상속해 값 필드를 추가하면 규약과 대체 가능성을 함께 지킬 수 없으므로(`getClass()`로 비교하면 규약은 지키지만 `Point` 자리에 `ColorPoint`를 넣었을 때 같다고 보지 않는다) **상속 대신 컴포지션**을 쓰거나 값 클래스를 `final`로 만든다.

<br>

### 3. hashCode() 규약과 equals와의 연결

| **규약** | **내용** |
| --- | --- |
| **일관성** | `equals`에 쓰이는 정보가 바뀌지 않으면 같은 실행 중에는 항상 같은 값 (실행이 달라지면 달라져도 됨) |
| **equals가 같으면 hashCode도 같아야 함** | `x.equals(y)`가 `true`면 반드시 `x.hashCode() == y.hashCode()` |
| **hashCode가 같아도 equals는 false일 수 있음** | 해시 충돌은 허용됨. 다른 객체가 다른 해시를 낼수록 해시 테이블 성능이 좋아짐 |

핵심은 두 번째 조건이다. 논리적으로 같은 객체가 서로 다른 해시 코드를 내면, 해시 컬렉션은 이들을 대개 **다른 버킷**에 넣고, 같은 버킷이어도 해시 값 비교에서 걸러 같은 객체로 인식할 수 없다.

<br>

### 4. 해시 기반 컬렉션에서의 동작 원리

`HashMap.get(key)`는 두 단계로 키를 찾는다. 그림에서 **해시가 어긋나면 `equals`는 실행조차 되지 않는다**는 점을 보면 "왜 둘 다 재정의해야 하는가"가 자명해진다. (JDK 21 `HashMap.getNode` 기준으로 ③은 해시 값 비교, 그다음 `==`, 마지막에 `equals`다.)

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-java/unit03/hashmap-lookup.png" width="100%">

반대로 `hashCode`가 같아 같은 버킷에 도착해도 `equals`가 `false`이면 다른 키로 판정되므로, 해시는 후보를 좁힐 뿐 동일 여부는 `equals`가 최종 결정한다.

```java
// 안티패턴: equals만 재정의 → HashSet이 중복을 잡지 못함
class Coord {
    final int x, y;
    Coord(int x, int y) { this.x = x; this.y = y; }

    @Override
    public boolean equals(Object o) {
        return o instanceof Coord c && c.x == x && c.y == y;
    }
    // hashCode 미재정의 → Object의 기본 해시가 사용됨
}

Set<Coord> set = new HashSet<>();
set.add(new Coord(1, 2));
set.add(new Coord(1, 2));
System.out.println(set.size());                       // 2 (기대는 1)
System.out.println(set.contains(new Coord(1, 2)));    // false
```

> ⚠️ 위 코드는 컴파일도 되고 예외도 없이 조용히 틀린 결과를 낸다. `equals`만 재정의한 클래스는 IDE와 정적 분석 도구(SpotBugs, Error Prone 등)가 경고하므로 무시하지 말아야 한다. 버킷 구조와 충돌 처리는 **unit04** 참고.

<br>

### 5. 올바른 구현 방법

### 5-1. 직접 구현하는 정석

```java
public final class Coord {
    private final int x;
    private final int y;

    public Coord(int x, int y) { this.x = x; this.y = y; }

    @Override
    public boolean equals(Object o) {
        if (this == o) return true;                       // ① 동일 참조는 즉시 true
        if (!(o instanceof Coord other)) return false;    // ② 타입 검사 + null 처리
        return x == other.x && y == other.y;              // ③ 핵심 필드 비교
    }

    @Override
    public int hashCode() {
        return Objects.hash(x, y);                        // equals에 쓴 필드와 동일한 필드
    }
}
```

`equals`의 매개변수 타입은 반드시 `Object`여야 한다. `equals(Coord o)`로 쓰면 **오버라이딩이 아니라 오버로딩**이 되어 컬렉션이 호출하지 않는다(`@Override`를 붙이면 컴파일러가 잡아 준다). `hashCode`는 `equals`에서 비교한 필드만 써야 두 번째 규약이 지켜진다.

### 5-2. 필드 종류별 비교 방법

| **필드 타입** | **equals에서** | **hashCode에서** |
| --- | --- | --- |
| **int, long 등 정수·참조** | `==` / `Objects.equals` | 값 · `Objects.hashCode` |
| **float, double** | `Double.compare(a, b) == 0` | `Double.hashCode(v)` |
| **배열** | `Arrays.equals` (중첩 배열은 `deepEquals`) | `Arrays.hashCode` (중첩은 `deepHashCode`) |

**float·double은 `==`로 비교하지 않는다.** `==`는 동치 관계가 아니다. `NaN == NaN`은 `false`라 반사성이 깨지고, `0.0 == -0.0`은 `true`라 `Double.hashCode`(비트 표현 기반)가 서로 다른데 `equals`만 같아지는 위반이 생긴다. `Double.equals`는 비트 표현(`doubleToLongBits`)이 같은지로 판단하고, `Double.compare`도 NaN은 자기 자신과 같게, `-0.0`은 `0.0`보다 작게 정의해 두 경계를 일관되게 처리한다.

| **값 쌍** | **`==`** | **`Double.compare`** |
| --- | --- | --- |
| `NaN`, `NaN` | `false` | `0` (같음, NaN은 모든 값보다 큼) |
| `0.0`, `-0.0` | `true` | 양수 (다름, `0.0`이 더 큼) |

**배열 필드**는 배열 자체의 `equals`·`hashCode`가 `Object`에서 상속받은 **참조 기준**이라는 점이 함정이다. 내용이 같은 배열도 `a.equals(b)`는 `false`이고, 배열을 `HashMap` 키로 쓰면 같은 내용의 새 배열로는 값을 찾을 수 없다. 내용 기준이 필요하면 `Arrays.equals`·`Arrays.hashCode`를 쓰고, 키로는 `List`나 record처럼 내용 기준 타입으로 감싼다.

### 5-3. record — Java 16 이후의 권장 방식

**record(Java 16 정식)**는 모든 컴포넌트를 기준으로 `equals`·`hashCode`·`toString`을 컴파일러가 자동 생성하므로 규약 위반 위험이 사라진다.

```java
public record Coord(int x, int y) { }

Set<Coord> set = new HashSet<>();
set.add(new Coord(1, 2));
set.add(new Coord(1, 2));
System.out.println(set.size());   // 1 — 자동 생성된 equals/hashCode가 값 기준으로 동작
```

값 객체는 record로 정의하는 것이 가장 안전하며, 설계 기준은 **unit10** 참고. JPA 엔티티처럼 **식별자만으로 동치성을 정의해야 하는 경우**에는 Lombok·IDE 자동 생성이든 직접 구현이든 비교 필드를 명시적으로 골라야 한다.

<br>

### 6. 가변 객체와 해시 컬렉션의 함정

`hashCode`에 쓰이는 필드가 **컬렉션에 넣은 뒤 변경**되면, 엔트리는 예전 해시로 저장돼 있고 조회는 새 해시로 하므로(대개 버킷부터 다르다) 못 찾는다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-java/unit03/mutable-key.png" width="100%">

```java
// MutableKey: equals·hashCode가 가변 필드 name만 사용하는 클래스
MutableKey key = new MutableKey("a");   // hashCode는 name.hashCode()
Set<MutableKey> set = new HashSet<>();
set.add(key);
key.name = "b";                          // 해시 값이 바뀜
System.out.println(set.contains(key));   // false — 조회 버킷이 달라짐
set.remove(key);                         // 제거도 안 됨 → 엔트리가 컬렉션에 남아 메모리 누수
```

| **대응** | **내용** |
| --- | --- |
| **키를 불변으로** | `String`, 래퍼 타입, 모든 컴포넌트가 불변인 record가 안전한 이유 |
| **변하지 않는 필드만** | 가변 객체를 써야 하면 `hashCode`에 식별자 필드만 사용 |
| **JPA 엔티티** | DB 식별자가 영속화 전에 `null`이므로 비즈니스 키를 쓰거나 `id`가 있을 때만 비교 |

<br>

### 7. 해시 품질과 성능

### 7-1. 충돌이 몰릴 때 HashMap의 대응

`hashCode`가 상수(예: 항상 `1`)여도 규약상 합법이지만 모든 키가 한 버킷에 몰려 조회가 버킷 안 `equals` 비교로 퇴화한다. Java 8 이후 `HashMap`은 충돌이 심한 버킷을 조건에 따라 레드블랙 트리로 바꿔 완화하지만 이는 최후의 방어선이고, 해시를 고르게 퍼뜨리는 것이 먼저다. 규약을 지키는 것과 좋은 해시 함수는 다른 문제다. (트리화 조건과 버킷 구조는 **unit04** 참고)

### 7-2. 성능 고려와 hashCode 캐싱

`hashCode`는 조회·삽입마다, `equals`는 버킷 안 후보마다 호출된다.

| **상황** | **비용** | **대응** |
| --- | --- | --- |
| **`equals` 필드 비교** | 필드마다 비용이 다름 | 참조 동일(`==`)·기본형·id 같은 **저렴한 비교를 먼저** |
| **`Objects.hash(...)`** | 가변 인자(`Object...`)라 호출마다 배열 생성, 기본형은 박싱 | 조회 빈도가 높은 키는 `31 * result + field`로 직접 조합해 할당을 없앤다 |
| **무거운 필드(컬렉션, 긴 문자열)** | 원소 수·길이에 비례해 매번 계산 | **불변 객체는 해시를 캐싱**, 키에는 식별자 필드만 |

`String`이 대표 사례로, **불변**이라 계산 결과가 영원히 같으므로 한 번 계산한 해시를 저장해 재사용한다. 직접 캐싱할 때의 멀티스레드 가시성 문제는 **unit08** 참고.

> ⚠️ 가변 객체의 해시를 캐싱하면 필드가 바뀐 뒤에도 옛 해시가 남아 6절의 함정과 다른 방식으로 깨진다. 캐싱은 **불변 객체 전용**이다. 불변 설계는 **unit10** 참고.

<br>

### 8. equals와 compareTo — 정렬 컬렉션의 동등성

`TreeSet`·`TreeMap`은 `hashCode`·`equals`를 쓰지 않는다. 원소 비교를 **전부 `compareTo`(또는 `Comparator.compare`)**로 하고, 결과가 `0`이면 같은 원소로 본다. `Set`·`Map`의 계약은 `equals`로 정의돼 있으므로, 두 기준이 어긋난 클래스에서는 컬렉션마다 결과가 달라진다.

| **구분** | **HashSet** | **TreeSet** |
| --- | --- | --- |
| **같다고 보는 기준** | `hashCode` 같고 `equals`가 `true` | `compareTo == 0` |
| **일관되지 않을 때** | `equals`가 다르면 모두 별개 원소 | `compareTo`가 0이면 두 번째 `add`는 **무시** |

대표 사례가 `BigDecimal`이다. `equals`는 값과 **스케일(표현)**이 모두 같아야 `true`지만, `compareTo`는 같은 값의 다른 표현(cohort)을 같다고 본다. 둘의 순서가 **equals와 일관되지 않다**고 Javadoc이 직접 경고한다.

```java
BigDecimal x = new BigDecimal("1.0");
BigDecimal y = new BigDecimal("1.00");

x.equals(y);        // false — 스케일(1 vs 2)이 다름
x.compareTo(y);     // 0     — 수치는 같음

new HashSet<>(List.of(x, y)).size();   // 2 — equals 기준: 서로 다른 원소
new TreeSet<>(List.of(x, y)).size();   // 1 — compareTo 기준: 같은 원소
```

**직접 `Comparable`을 구현할 때**는 다음을 지킨다.

| **방법** | **내용** |
| --- | --- |
| **같은 필드로 비교** | `compareTo`와 `equals`·`hashCode`가 같은 필드를 쓰면 `compareTo == 0`과 `equals`가 일치 |
| **정렬 기준만 다르면 Comparator** | 이름 정렬 같은 다른 순서는 자연 순서 대신 `Comparator`로 분리 |
| **일관성이 불가능하면 문서화** | 수치 표현처럼 불가피하면 Javadoc에 "Note: this class has a natural ordering that is inconsistent with equals."를 명시 (`Comparable` 문서의 권장 문구) |

```java
public record Version(int major, int minor) implements Comparable<Version> {
    @Override
    public int compareTo(Version o) {
        int c = Integer.compare(major, o.major);   // equals가 쓰는 필드와 동일
        return c != 0 ? c : Integer.compare(minor, o.minor);
    }
}
```

> 💡 일관성은 "권장이지 필수가 아니다"(`Comparable` Javadoc). 어겨도 컬렉션 동작은 정의돼 있지만 `Set`의 일반 계약이 깨진다. `BigDecimal`을 `SortedSet`·`SortedMap`의 키로 쓸 때는 특히 주의한다.

<br>

### 9. 면접·실무 체크포인트

| **질문** | **핵심 답변** |
| --- | --- |
| **왜 둘을 함께 재정의하는가?** | 해시 컬렉션은 `hashCode`로 버킷을 찾고 `equals`로 확정. 하나만 바꾸면 같은 객체를 못 찾음 |
| **`hashCode`가 같으면 `equals`도 같은가?** | 아니다. 충돌 허용. **`equals`가 같으면 `hashCode`가 같아야** 함 |
| **`double`·배열 필드는?** | `Double.compare`, `Arrays.equals`·`Arrays.hashCode`. 배열 자체의 `equals`는 참조 비교 |
| **`TreeSet`과 `HashSet`의 같음 기준은?** | `compareTo == 0` vs `hashCode`+`equals`. 대표 예가 `BigDecimal("1.0")`과 `("1.00")` |
| **가장 안전한 구현은?** | 값 객체는 **record**. 키는 불변으로 |

해시 충돌 처리와 버킷 구조는 **unit04**, 불변 값 객체 설계는 **unit10**에서 이어진다.
