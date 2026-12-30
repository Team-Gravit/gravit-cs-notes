## 제네릭과 타입 소거

**제네릭(Generics)**은 클래스·메서드가 다룰 타입을 매개변수화해 **컴파일 시점에 타입 안전성을 검사**하고 형변환을 없애 주는 기능이다. 그러나 Java 제네릭은 하위 호환을 위해 **타입 소거(Type Erasure)** 방식으로 구현되어 런타임에는 타입 정보가 사라지며, 이 사실이 `new T()` 불가·`instanceof` 제한·와일드카드의 필요성 같은 Java 특유의 제약을 만든다.

<br>

### 1. 제네릭이 해결하는 문제

Java 5 이전에는 컬렉션이 `Object`를 담았기 때문에 꺼낼 때마다 형변환이 필요했고, 잘못된 타입을 넣어도 **런타임에야** `ClassCastException`으로 드러났다.

```java
// 제네릭 이전 (raw type): 컴파일은 통과, 실행 중 실패
List names = new ArrayList();
names.add("kim");
names.add(42);                              // 컴파일됨 (지금은 unchecked 경고만)
String first = (String) names.get(1);       // ClassCastException — 런타임에 발견

// 제네릭: 잘못된 타입은 컴파일 오류
List<String> names = new ArrayList<>();
names.add("kim");
names.add(42);                              // 컴파일 오류 — 작성 시점에 발견
String first = names.get(0);                // 형변환 불필요
```

- 오류 발견 시점을 **런타임 → 컴파일 타임**으로 앞당기는 것이 제네릭의 본질적 가치임
- `List<String>`에서 `List`는 **제네릭 타입**, `String`은 **타입 인자**, 선언부의 `E`는 **타입 매개변수**라고 부름

<br>

### 2. 타입 소거(Type Erasure)

### 2-1. 컴파일러가 하는 일

컴파일러는 제네릭 코드의 타입을 검사한 뒤, 바이트코드에서는 타입 매개변수를 **한정 타입(bound)**으로 바꾸고 필요한 곳에 **형변환을 삽입**한다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-java/unit06/type-erasure.png" width="100%">

```java
// 작성한 코드
public class Box<T> {
    private T value;
    public void set(T value) { this.value = value; }
    public T get() { return value; }
}
Box<String> box = new Box<>();
box.set("a");
String s = box.get();
```

```java
// 소거 후 컴파일러가 실질적으로 만든 코드
public class Box {
    private Object value;
    public void set(Object value) { this.value = value; }
    public Object get() { return value; }
}
Box box = new Box();
box.set("a");
String s = (String) box.get();      // 컴파일러가 형변환 삽입
```

- 소거 덕분에 제네릭 도입 전에 컴파일된 라이브러리와 **이진 호환**이 유지되었고, 타입 인자마다 클래스를 새로 만들지 않아 클래스 수가 늘지 않음
- 반대로 런타임에는 `List<String>`과 `List<Integer>`가 **완전히 같은 타입**이라 3절의 제약이 생김

<br>

### 2-2. 한정 타입 매개변수

타입 매개변수는 경계가 없으면 `Object`의 메서드만 부를 수 있다. `T extends Comparable<T>`처럼 **상한 경계**를 두는 이유는 "T는 최소한 이 타입의 능력을 가진다"고 컴파일러에 알려, 경계 타입의 메서드를 `T`에서 호출하게 하려는 것이다.

```java
static <T> T max(T a, T b) {
    return a.compareTo(b) > 0 ? a : b;     // 컴파일 오류: T에는 compareTo가 없음
}

static <T extends Comparable<T>> T max(T a, T b) {
    return a.compareTo(b) > 0 ? a : b;     // 가능: T는 Comparable이므로
}
```

바이트코드에서 `T`는 **가장 왼쪽 경계의 소거 타입**으로 바뀐다(JLS §4.6). 경계가 없으면 `Object`다.

| **선언**                                   | **소거 후 `T`** | **비고**                                  |
| ------------------------------------------ | --------------- | ----------------------------------------- |
| **`<T>`**                                   | `Object`        | 경계 없음                                 |
| **`<T extends Comparable<T>>`**             | `Comparable`    | 타입 인자 `<T>`도 함께 사라짐              |
| **`<T extends Number & Comparable<T>>`**    | `Number`        | 다중 경계는 **첫 번째만** 소거 결과가 됨    |

다중 경계(`A & B`)에서는 소거 결과가 `A`이므로, `B`의 메서드를 부르는 지점마다 컴파일러가 `B`로의 형변환을 넣어야 한다. 경계 순서(클래스는 맨 앞)가 소거 결과, 곧 메서드 시그니처를 바꾼다는 점도 부작용이다. `Collections.max`가 `<T extends Object & Comparable<? super T>>`로 선언된 것은 첫 경계를 `Object`로 둔 예다.

<br>

### 2-3. 브리지 메서드

제네릭 클래스를 상속하며 타입 인자를 구체화하면, 소거된 시그니처와 재정의한 시그니처가 달라 다형성이 깨진다. 컴파일러는 이를 잇기 위해 **브리지 메서드(bridge method)**를 자동 생성한다.

```java
class StringBox extends Box<String> {
    @Override
    public void set(String value) { ... }          // 소거된 부모의 set(Object)와 시그니처가 다름

    // 컴파일러가 생성하는 브리지 메서드 (synthetic)
    // public void set(Object value) { set((String) value); }
}
```

| **상황**                                 | **보이는 모습**                                              | **이유**                                   |
| ---------------------------------------- | ------------------------------------------------------------ | ------------------------------------------ |
| **리플렉션 `getDeclaredMethods()`**       | `set(Object)`와 `set(String)`이 둘 다 나옴                    | `isBridge()`·`isSynthetic()`로 구별 가능    |
| **raw 타입으로 `set(42)` 호출**           | 브리지의 `(String)` 형변환에서 `ClassCastException`           | 컴파일 때는 unchecked 경고만 나옴           |
| **스택 트레이스**                         | 소스에 없는 메서드 프레임이 끼어 보일 수 있음                  | 브리지가 진짜 메서드로 위임하기 때문        |

<br>

### 3. 런타임 제약 — 소거 때문에 안 되는 것들

| **제약**                                    | **예시**                                    | **이유·우회 방법**                                                  |
| ------------------------------------------- | ------------------------------------------- | ------------------------------------------------------------------- |
| **타입 매개변수로 인스턴스 생성 불가**         | `new T()`, `new T[10]`                       | 런타임에 `T`가 뭔지 모름 → `Class<T>` 또는 `Supplier<T>`를 받아 생성     |
| **기본 타입을 타입 인자로 사용 불가**          | `List<int>`                                  | 소거 후 `Object`여야 하므로 → `List<Integer>` (박싱 비용 발생)          |
| **매개변수화 타입에 `instanceof` 불가**        | `obj instanceof List<String>`                | 런타임에 구분 불가 → `obj instanceof List<?>`로 검사. Java 16부터는 `Collection<String>` 변수처럼 컴파일러가 타입 인자를 보장할 수 있으면 허용 |
| **제네릭 배열 생성 불가**                      | `new List<String>[3]`                        | 배열은 원소 타입을 런타임에 검사하는 *reifiable* 타입만 가능 → 아래 설명 |
| **static 문맥에서 타입 매개변수 사용 불가**     | `static T value;`                            | `T`는 인스턴스마다 다르지만 static은 클래스당 하나                       |
| **소거 후 같은 시그니처로 오버로딩 불가**       | `void f(List<String>)`와 `void f(List<Integer>)` | 둘 다 `f(List)`로 소거되어 충돌 → 아래 설명                         |
| **제네릭 예외 클래스 불가**                    | `class MyEx<T> extends Exception`            | `catch` 절은 런타임 타입 검사가 필요                                    |

```java
// 안티패턴: 컴파일 불가
class Repository<T> {
    T create() { return new T(); }                 // 오류
}

// 개선: 타입 토큰(Class<T>) 또는 팩토리를 주입
class Repository<T> {
    private final Supplier<T> factory;
    Repository(Supplier<T> factory) { this.factory = factory; }
    T create() { return factory.get(); }
}
Repository<User> repo = new Repository<>(User::new);
```

**제네릭 배열**: 배열 생성식의 원소 타입은 런타임에도 완전히 알 수 있는 **reifiable 타입**이어야 한다(JLS §15.10.1). `List<String>`은 아니지만 모든 타입 인자가 비한정 와일드카드인 `List<?>`는 reifiable이라 `new List<?>[3]`은 허용된다. 쓸 때는 `List<String>`으로 형변환(unchecked)하거나, 배열 대신 `List<List<String>>`을 쓴다.

**오버로딩 충돌**: 두 메서드가 같은 이름이고 서로 재정의 관계가 아닌데 **소거한 시그니처가 같으면** 컴파일러는 이름 충돌(name clash)로 거부한다(JLS §8.4.8.3). 이 규칙은 시그니처만 보므로 반환 타입이 달라도 소용없다. 해결은 메서드 이름을 나누거나(`sumStrings`/`sumIntegers`), 하나의 제네릭 메서드로 합치는 것이다.

> ⚠️ 소거는 "완전한 삭제"가 아니다. 클래스·필드·메서드 선언의 제네릭 시그니처는 클래스 파일의 `Signature` 속성에 남아 리플렉션(`getGenericSuperclass()` 등)으로 읽을 수 있다. Jackson의 `TypeReference<List<User>>() {}`처럼 **익명 하위 클래스를 만들어 부모의 타입 인자를 읽어 내는 기법(슈퍼 타입 토큰)**이 동작하는 이유다. 사라지는 것은 **인스턴스와 지역 변수의 타입 인자**다.

<br>

### 4. 불공변과 와일드카드

### 4-1. 배열은 공변, 제네릭은 불공변

`Integer`가 `Number`의 하위 타입이어도 `List<Integer>`는 `List<Number>`의 하위 타입이 **아니다**(불공변, invariant). 반면 배열은 `Integer[]`가 `Number[]`의 하위 타입이다(공변, covariant).

```java
Number[] nums = new Integer[2];
nums[0] = 3.14;                       // 컴파일 통과, 런타임 ArrayStoreException — 배열은 런타임에 검사

List<Number> list = new ArrayList<Integer>();   // 컴파일 오류 — 제네릭은 컴파일 타임에 차단
```

- 제네릭이 불공변인 이유는 소거 후 런타임 검사가 불가능하므로 **컴파일 타임에 잘못된 삽입을 원천 차단**해야 하기 때문임
- 그러나 불공변만으로는 "`Number`의 모든 하위 타입 리스트를 받는 메서드"를 만들 수 없어 **와일드카드**가 필요함

<br>

### 4-2. 와일드카드 세 가지와 PECS

| **형태**                | **읽기(get)**           | **쓰기(add)**                  |
| ----------------------- | ----------------------- | ------------------------------ |
| **`List<?>`** — 타입 미상 | `Object`로만 받음        | `null` 외 불가                  |
| **`List<? extends T>`** — T 또는 하위 | **`T`로 안전하게 읽음** | `null` 외 불가 (실제 타입을 모르므로) |
| **`List<? super T>`** — T 또는 상위   | `Object`로만 받음        | **`T`(및 하위)를 안전하게 넣음** |

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-java/unit06/wildcard-bounds.png" width="100%">

**PECS(Producer-Extends, Consumer-Super)** — 매개변수가 데이터를 **내주면** `extends`(생산자), **받아들이면** `super`(소비자)를 쓴다. `List<?>`는 타입에 무관한 연산(`size()` 등)에 쓴다.

```java
// 안티패턴: 불공변 때문에 List<Integer>를 넘길 수 없음
static double sum(List<Number> nums) { ... }
List<Integer> ints = List.of(1, 2, 3);
sum(ints);                                   // 컴파일 오류

// 개선: 생산자 → extends
static double sum(List<? extends Number> nums) {
    double total = 0;
    for (Number n : nums) total += n.doubleValue();   // 읽기는 Number로 안전
    return total;
}
sum(ints);                                   // List<Integer> 가능

// 소비자 → super : Integer를 넣을 수 있는 어떤 리스트든 받음
static void fill(List<? super Integer> dst) {
    for (int i = 0; i < 3; i++) dst.add(i);
}
fill(new ArrayList<Number>());               // 가능
fill(new ArrayList<Object>());               // 가능
```

- JDK의 `Collections.copy(List<? super T> dest, List<? extends T> src)`가 PECS의 교과서적 예시임
- 읽고 쓰기를 모두 해야 하면 와일드카드 대신 **타입 매개변수 `<T>`**를 사용함

<br>

### 4-3. `Comparable<T>`가 아니라 `Comparable<? super T>`인 이유

`Comparable<T>`의 `compareTo(T)`는 `T`를 **받아들이는** 소비자이므로 PECS에 따라 `super`가 맞다. 차이는 부모가 `Comparable`을 구현하고 자식은 구현하지 않을 때 드러난다.

```java
class Fruit implements Comparable<Fruit> { ... }
class Apple extends Fruit { }              // Comparable<Fruit>을 물려받을 뿐, Comparable<Apple>은 아님

static <T extends Comparable<T>>         T max1(List<T> list) { ... }
static <T extends Comparable<? super T>> T max2(List<T> list) { ... }

List<Apple> apples = ...;
max1(apples);   // 컴파일 오류: Apple은 Comparable<Apple>이 아님
max2(apples);   // 가능: Comparable<Fruit>은 Comparable<? super Apple>에 해당
```

`Collections.sort(List<T>)`가 `<T extends Comparable<? super T>>`로 선언된 것(`Collections` 공식 Javadoc)도 같은 이유다.

<br>

### 5. raw 타입과 힙 오염

### 5-1. raw 타입을 섞으면 일어나는 일

**raw 타입**은 타입 인자 없이 쓴 제네릭 타입(`List`)이다. raw 참조로 호출하면 매개변수 타입이 소거된 채로 취급되어 컴파일러가 타입을 검사하지 못하고, **unchecked 경고**만 낸다. 런타임에는 객체가 `List<String>`인지 알 수 없으므로 오류는 `add`가 아니라 **나중에 꺼내는 지점**에서 터진다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-java/unit06/raw-pollution.png" width="100%">

이처럼 변수가 선언과 다른 타입의 객체를 가리키는 상태를 **힙 오염(Heap Pollution)**이라 한다. raw 타입 혼용, unchecked 형변환, 제네릭 가변 인자에서 발생한다.

> 💡 raw 타입은 제네릭 이전 코드와의 호환을 위해 남아 있을 뿐이며, 새 코드에서는 쓰면 안 된다. unchecked 경고는 "런타임 `ClassCastException` 가능성이 있다"는 뜻이므로, 먼저 코드를 고쳐 경고를 없애는 것이 원칙이다.

<br>

### 5-2. 제네릭 가변 인자

가변 인자 `List<String>...`은 `List<String>[]`이라는 제네릭 배열이고, 소거되면 `List[]`가 된다. 타입 매개변수 `T...`는 `T[]`가 소거되어 `Object[]`(경계가 있으면 그 경계의 배열)다. 배열은 공변이라 다른 타입을 밀어 넣을 수 있다.

```java
static void dangerous(List<String>... lists) {
    Object[] arr = lists;                  // 배열 공변으로 허용
    arr[0] = List.of(42);                  // List<Integer>가 들어감 — 힙 오염
    String s = lists[0].get(0);            // ClassCastException
}
```

가변 인자 배열에 **아무것도 저장하지 않고 외부로 노출하지 않으면** 안전하며, 그 경우 `@SafeVarargs`로 경고를 억제한다(`Arrays.asList`, `List.of`가 그렇게 선언됨). `@SafeVarargs`는 Java 7에 도입되었고, 재정의될 수 없는 가변 인자 메서드·생성자에만 붙일 수 있다.

| **붙일 수 있는 곳**                   | **비고**                          |
| ------------------------------------- | --------------------------------- |
| **`static`·`final` 메서드, 생성자**    | Java 7부터                         |
| **`private` 인스턴스 메서드**          | **Java 9부터** 허용(JEP 213)       |

<br>

### 5-3. `@SuppressWarnings("unchecked")`의 사용 조건과 범위

억제해도 되는 경우는 컴파일러가 증명하지 못하지만 **작성자가 타입 안전을 직접 보장할 수 있을 때**뿐이다. 범위는 Javadoc 지침대로 **효과가 있는 가장 안쪽 요소**에 붙이고, 안전한 이유를 주석으로 남긴다. 클래스 전체에 붙이면 그 안의 다른 경고까지 함께 가려진다.

```java
class Stack<E> {
    private final E[] items;

    @SuppressWarnings("unchecked")      // items는 private이고 E만 저장하며 밖으로 내보내지 않음
    Stack(int n) { items = (E[]) new Object[n]; }
}
```

> ⚠️ 5-1의 `raw.add(42)` 같은 경고는 안전을 보장할 수 없으므로 억제가 아니라 코드 수정 대상이다.

- 함수형 인터페이스(`Function<T, R>` 등)의 시그니처에 와일드카드가 어떻게 쓰이는지는 **unit07**에서 이어짐
