## 스트림과 함수형 인터페이스

Java 8에서 도입된 **람다(Lambda)와 함수형 인터페이스**는 동작(코드)을 값처럼 전달할 수 있게 했고, 그 위에 세워진 **스트림(Stream) API**는 컬렉션 처리를 "어떻게(how)"가 아니라 "무엇을(what)" 중심의 선언형 파이프라인으로 바꾸었다. for 루프는 조건 분기·임시 리스트·누적 변수가 한 덩어리로 섞이지만, 스트림은 필터·변환·집계를 한 줄씩 나눠 읽게 한다.

```java
// for 루프: 임시 리스트와 분기가 뒤섞임
List<String> names = new ArrayList<>();
for (Order o : orders) {
    if (o.paid()) names.add(o.customer());
}
// 스트림: 무엇을 하는지만 나열
List<String> names2 = orders.stream()
        .filter(Order::paid).map(Order::customer).toList();
```

스트림이 **지연 평가**되는 원리와 병렬 스트림이 언제 오히려 느려지는지를 모르면 읽기 쉬운 코드가 성능 문제의 원인이 된다.

<br>

### 1. 함수형 인터페이스와 람다

**함수형 인터페이스(Functional Interface)**는 **추상 메서드가 정확히 하나**인 인터페이스다. 람다식은 이 인터페이스의 인스턴스로 컴파일되며, `@FunctionalInterface`를 붙이면 추상 메서드가 둘 이상일 때 컴파일 오류로 잡아 준다.

| **인터페이스**            | **시그니처**   | **대표 사용처**                 |
| ------------------------- | -------------- | ------------------------------- |
| **`Supplier<T>`**         | `() → T`       | 값 생산: 지연 생성, `orElseGet`  |
| **`Consumer<T>`**         | `T → void`     | 값 소비: `forEach`               |
| **`Function<T, R>`**      | `T → R`        | 값 변환: `map`                   |
| **`Predicate<T>`**        | `T → boolean`  | 조건 판정: `filter`, `removeIf`  |
| **`UnaryOperator<T>`**    | `T → T`        | 같은 타입 변환: `replaceAll`     |
| **`BinaryOperator<T>`**   | `(T, T) → T`   | 두 값을 하나로: `reduce`         |
| **`BiFunction<T, U, R>`** | `(T, U) → R`   | 두 인자 변환: `Map.merge`        |

```java
// 익명 클래스 → 람다 → 메서드 참조
Comparator<String> c1 = new Comparator<>() {
    @Override
    public int compare(String a, String b) {
        return Integer.compare(a.length(), b.length());
    }
};
Comparator<String> c2 =
        (a, b) -> Integer.compare(a.length(), b.length());
Comparator<String> c3 = Comparator.comparingInt(String::length);
```

- 람다가 캡처하는 지역 변수는 **effectively final**(사실상 final)이어야 함. 람다는 값을 복사해 가지며, 스택 프레임이 사라진 뒤에도 실행될 수 있기 때문
- `IntFunction`, `ToIntFunction`, `IntPredicate` 등 **기본형 특화 인터페이스**는 오토박싱 비용을 피하기 위해 존재함
- 람다는 익명 클래스와 달리 `this`가 **바깥 인스턴스**를 가리키며, 컴파일 시 클래스 파일을 따로 만들지 않고 `invokedynamic`으로 런타임에 구현체를 만듦

> 💡 `java.util.function`의 인터페이스는 Checked 예외를 선언하지 않으므로 람다 본문에서 `IOException` 같은 예외를 던지면 컴파일되지 않는다. 람다 안에서 `try-catch`로 감싸 Unchecked 예외로 번역하거나, 예외를 선언한 자체 함수형 인터페이스를 정의해야 한다. Checked/Unchecked 설계 기준은 **unit05** 참고.

<br>

### 2. 스트림 파이프라인 구조

스트림은 **소스 → 중간 연산(0개 이상) → 최종 연산(1개)**으로 구성된다. 중간 연산은 새 스트림을 반환해 체이닝되고, 최종 연산이 호출되어야 비로소 전체 파이프라인이 실행된다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-java/unit07/stream-pipeline.png" width="100%">

| **분류**                 | **연산 예시**                                                    | **특징**                                     |
| ------------------------ | ---------------------------------------------------------------- | -------------------------------------------- |
| **중간 연산 (무상태)**     | `filter`, `map`, `flatMap`, `peek`, `mapToInt`                    | 원소 하나씩 독립적으로 처리 가능               |
| **중간 연산 (상태 있음)**  | `sorted`, `distinct`, `limit`, `skip`                             | 이전 원소 정보가 필요 → 순차 기준 `sorted`는 전체를 버퍼링, `distinct`는 본 원소를 기억, `limit`·`skip`은 개수만 셈 |
| **최종 연산**             | `collect`, `forEach`, `reduce`, `count`, `findFirst`, `anyMatch`  | 파이프라인 실행을 촉발, 스트림 소비             |
| **단락(short-circuit)**   | `findFirst`, `anyMatch`, `limit`, `allMatch`                      | 결과가 확정되면 나머지 원소를 처리하지 않음     |

```java
record Order(String customer, int amount, boolean paid) {}

List<String> top3 = orders.stream()
        .sorted(Comparator.comparingInt(Order::amount).reversed())
        .map(Order::customer)
        .distinct()
        .limit(3)
        .toList();      // Java 16+: 수정 불가 리스트 반환
```

> ⚠️ **스트림은 일회용**: 최종 연산이 끝난 스트림을 다시 사용하면 `IllegalStateException: stream has already been operated upon or closed`가 발생한다. 여러 번 순회하려면 소스 컬렉션에서 스트림을 다시 만들어야 한다.

<br>

### 3. 지연 평가(Lazy Evaluation)

### 3-1. 최종 연산이 있어야 실행된다

```java
Stream<Integer> s = Stream.of(1, 2, 3)
        .peek(n -> System.out.println("peek " + n))
        .map(n -> n * 2);
System.out.println("파이프라인 구성 완료");   // peek는 아직 0번 출력

List<Integer> result = s.toList();           // 여기서 peek 1, 2, 3 출력
```

- 중간 연산은 "무엇을 할지"만 기록하고, 최종 연산이 호출되면 파이프라인을 **한 번에 융합(fusion)**해 실행함
- 덕분에 `Stream.iterate(1, n -> n + 1)`처럼 **무한 스트림**도 `limit`·`findFirst`와 결합하면 정상 동작함

<br>

### 3-2. 원소 단위 수직 처리와 단락

스트림은 "1단계를 전부 끝내고 2단계로" 가는 것이 아니라, **원소 하나가 파이프라인을 끝까지 통과한 뒤 다음 원소**를 처리한다. 이 순서 덕분에 단락 연산이 불필요한 계산을 건너뛴다.

```java
Stream.of("a", "bb", "ccc", "dddd")
        .filter(w -> { System.out.println("filter " + w); return w.length() >= 2; })
        .map(w -> { System.out.println("map " + w); return w.toUpperCase(); })
        .findFirst();
// 출력: filter a → filter bb → map bb
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-java/unit07/vertical-processing.png" width="100%">

> ⚠️ `sorted()`는 **배리어(barrier)**가 된다(순차 스트림의 `distinct()`는 처음 보는 원소를 바로 넘긴다). 모든 원소를 받아야 정렬할 수 있으므로, `sorted().findFirst()`는 전체를 정렬한 뒤에야 첫 원소를 낸다. 무한 스트림에 `sorted()`를 걸면 끝나지 않으며, 지연 평가의 이점을 살리려면 **결과가 달라지지 않는 범위에서** `filter`·`limit`을 앞쪽에 두어야 한다(`sorted().limit(3)`과 `limit(3).sorted()`는 결과가 다르다).

<br>

### 4. map과 flatMap

| **연산**    | **함수가 돌려주는 것** | **결과**                                  |
| ----------- | ---------------------- | ----------------------------------------- |
| **`map`**    | 값 하나 `R`            | `Stream<R>`, 원소 수 그대로 (1:1)          |
| **`flatMap`**| 스트림 `Stream<R>`     | 펼쳐진 `Stream<R>`, 원소 수 가변 (1:N, 0 가능) |

원소가 이미 컬렉션이거나 "없을 수도 있는 값"이어서 변환 결과가 한 겹 더 감싸질 때, `map`을 쓰면 겹이 그대로 남는다. `flatMap`은 각 결과 스트림의 내용을 하나의 스트림으로 이어 붙여 한 겹을 벗긴다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-java/unit07/map-vs-flatmap.png" width="100%">

```java
List<List<String>> table = List.of(List.of("a", "b"), List.of("c"));

table.stream().map(List::stream);      // Stream<Stream<String>>
table.stream().flatMap(List::stream);  // Stream<String>: a, b, c
```

`Optional`도 같은 문제를 만난다. `map`에 `Optional`을 돌려주는 함수를 넘기면 `Optional<Optional<T>>`가 되어 값을 꺼내려면 두 번 벗겨야 한다. `flatMap`은 한 겹만 남긴다.

```java
Optional<String> city = findUser(id)       // Optional<User>
        .flatMap(User::address)            // address(): Optional<Address>
        .map(Address::city);               // city(): String
```

`flatMap`은 원소마다 새 `Stream`을 만들고, 내용을 옮긴 뒤 그 스트림을 닫는다(Javadoc). 원소당 결과가 한두 개뿐이라면 이 객체 생성이 낭비다. Java 16의 **`mapMulti`**는 결과를 `Consumer`에 직접 넘겨 스트림 생성을 피한다. Javadoc은 "원소당 결과가 적은(0개 포함) 경우"와 "스트림보다 명령형으로 만들기 쉬운 경우"에 `flatMap`보다 낫다고 안내한다.

```java
Stream<String> flat = table.stream()
        .<String>mapMulti((row, sink) -> row.forEach(sink));
```

<br>

### 5. 수집과 그룹핑 — Collectors

`collect`에 넘기는 **컬렉터**가 결과 모양을 정한다.

| **컬렉터**                 | **결과**              | **쓰는 때**                                    |
| -------------------------- | --------------------- | ---------------------------------------------- |
| **`groupingBy(f)`**         | `Map<K, List<T>>`     | 임의의 키로 분류. 실제 등장한 키만 생김           |
| **`partitioningBy(p)`**     | `Map<Boolean, List<T>>` | 참/거짓 **2분할**. `true`·`false` 키가 항상 존재 |
| **`toMap(k, v, merge)`**    | `Map<K, V>`           | 키당 값 하나. 키가 겹치면 `merge`로 합침          |

`partitioningBy`는 빈 쪽도 빈 리스트로 채워져 `get(true)`가 `null`이 아니다. `groupingBy`는 키가 몇 개가 될지 모를 때, `partitioningBy`는 조건 하나로 둘로 나눌 때 쓴다.

**다운스트림 컬렉터**를 두 번째 인자로 주면 그룹별 값이 리스트 대신 집계 결과가 된다. 세 번째 형태 `groupingBy(f, mapFactory, downstream)`의 `mapFactory`로 Map 구현체를 정한다. 인자 하나짜리 `groupingBy`는 Map 구현체를 보장하지 않는다(Javadoc).

```java
// Collectors.* 정적 import 가정
groupingBy(Order::customer, counting());               // Map<String, Long>
groupingBy(Order::customer,
        mapping(Order::amount, toList()));              // Map<String, List<Integer>>
groupingBy(Order::customer, TreeMap::new, counting()); // 키 정렬된 TreeMap
partitioningBy(Order::paid, summingInt(Order::amount)); // 결제 여부별 합계
```

```java
// toMap의 중복 키 → IllegalStateException (Javadoc)
orders.stream().collect(toMap(Order::customer, o -> o));

// 병합 함수 지정 (또는 groupingBy 사용)
orders.stream().collect(toMap(Order::customer, o -> o,
        (a, b) -> a.amount() >= b.amount() ? a : b));
```

<br>

### 6. Optional

메서드가 "결과 없음"을 `null`로 돌려주면 호출자가 확인을 잊는 순간 `NullPointerException`이 난다. `Optional`은 "값이 없을 수 있다"를 **반환 타입에 드러내** 호출자가 비어 있는 경우를 처리하게 만든다. Javadoc도 `Optional`을 "'결과 없음'을 표현할 명확한 필요가 있고 `null`이 오류를 낳기 쉬운" **반환 타입** 용도로 설계했다고 밝힌다.

| **꺼내는 방법**                | **값이 없을 때**                          |
| ------------------------------ | ----------------------------------------- |
| **`orElse(v)`**                 | `v` 반환. `v`는 **값이 있어도 항상 평가**됨 |
| **`orElseGet(supplier)`**       | 그때서야 `supplier` 호출 → 비싼 계산에 적합 |
| **`orElseThrow()`** (Java 10)   | `NoSuchElementException`                  |
| **`orElseThrow(supplier)`**     | 지정한 예외                               |
| **`ifPresentOrElse(a, b)`** (Java 9) | 값 있으면 `a`, 없으면 `b` 실행        |

`orElse(expensive())`는 값이 있어도 `expensive()`를 실행하므로 DB 조회·객체 생성이 낭비되거나 부수 효과가 난다. 이때 `orElseGet(() -> expensive())`를 쓴다.

| **안티패턴**                     | **문제**                                                    | **대신**                  |
| -------------------------------- | ----------------------------------------------------------- | ------------------------- |
| **`get()` 바로 호출**             | 비어 있으면 `NoSuchElementException`. Javadoc도 `orElseThrow()`를 권장 | `orElseThrow()`           |
| **`isPresent()` 후 `get()`**      | `if (x != null) x`와 구조가 같아 안전성이 늘지 않고 체이닝도 못 함 | `map`·`flatMap`·`orElse`  |
| **`Optional` 변수가 `null`**      | Javadoc: `Optional` 변수는 절대 `null`이면 안 됨             | `Optional.empty()`        |
| **`== Optional.empty()` 비교**    | 싱글톤이라는 보장이 없음(Javadoc)                            | `isEmpty()` (Java 11)     |

**반환 타입 외에는 쓰지 않는 이유**

| **자리**       | **문제**                                                               |
| -------------- | ---------------------------------------------------------------------- |
| **필드**        | 값마다 래퍼 객체가 하나 더 생기고, 필드 자체가 `null`일 위험은 그대로      |
| **파라미터**    | 호출자가 `Optional.of`/`empty`로 감싸야 하고 `Optional` 자체에 `null`을 넘길 수 있음 → 오버로딩이나 `null` 불허가 단순 |
| **컬렉션 원소** | 없는 값은 원소로 넣지 않으면 됨. 꺼낼 때마다 한 번 더 열어야 함             |

<br>

### 7. 흔한 함정

```java
// 안티패턴: 람다 안에서 외부 상태 변경 (부수 효과) — 병렬화 시 즉시 깨짐
List<String> result = new ArrayList<>();
names.stream().filter(n -> n.startsWith("k")).forEach(result::add);

// 개선: 결과는 collect(또는 toList)로 만든다
List<String> result2 = names.stream()
        .filter(n -> n.startsWith("k")).toList();
```

- 기본형 처리는 `mapToInt`·`IntStream`으로 박싱을 피함. `Stream<Integer>`의 `reduce(0, Integer::sum)`은 원소마다 언박싱·박싱이 일어남
- 단순 반복은 for 문이 더 명확하다. 스트림은 **변환·필터·집계가 연쇄되는 로직**에 가치가 있으며, 디버깅이 어렵고 스택 트레이스가 길어지는 점을 고려함

<br>

### 8. 병렬 스트림의 함정

`parallel()` 한 줄로 병렬화되지만, 내부 동작을 모르면 **느려지거나 다른 작업까지 마비**시킬 수 있다. 소스를 `Spliterator`로 쪼개 청크마다 작업을 만들고, 각 청크의 부분 결과를 합쳐 최종 결과를 만든다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-java/unit07/parallel-split.png" width="100%">

워커는 `ForkJoinPool.commonPool()` 소속이며 호출 스레드도 작업에 참여한다. commonPool 크기는 시스템 프로퍼티 `java.util.concurrent.ForkJoinPool.common.parallelism`이 없으면 `max(1, CPU 코어 수 - 1)`(JDK 소스)이고 JVM 전체가 하나를 공유한다. `CompletableFuture`의 Executor 없는 `*Async` 메서드도 같은 풀을 쓴다(JDK 24까지는 commonPool 병렬도가 2 미만이면 작업마다 새 스레드를 만들었다).

| **함정**                       | **설명**                                                           | **대응**                                  |
| ------------------------------ | ------------------------------------------------------------------ | ----------------------------------------- |
| **공용 풀 공유**                | 병렬 스트림과 기본 `CompletableFuture`가 **하나의 풀**을 씀(JDK 24까지는 병렬도 2 이상일 때). 한 작업이 점유하면 다른 곳이 지연 | 오래 걸리거나 막히는 작업은 전용 `ExecutorService`(unit09) |
| **블로킹 I/O**                  | 워커가 DB·HTTP 대기에 묶이면 코어 수만큼밖에 없는 풀이 **고갈**       | 병렬 스트림은 **CPU 연산 전용**             |
| **분할이 어려운 소스**           | `LinkedList`·`Stream.iterate`·`BufferedReader.lines()`는 크기를 모르거나 순차 접근이라 분할 비용이 큼 | `ArrayList`·배열·`IntStream.range`          |
| **작은 데이터·가벼운 연산**      | 분할·스레드 전달·결합 오버헤드가 이득보다 큼                          | 원소 수 × 원소당 비용이 클 때만. 순차와 **직접 측정해 비교** |
| **순서 의존 연산**              | `limit`·`findFirst`·`forEachOrdered`는 순서 유지 비용 발생            | 순서가 무의미하면 `unordered()`·`findAny`   |
| **스레드 안전하지 않은 부수 효과** | `forEach`로 `ArrayList`에 추가 → 유실·예외                          | `collect` 사용                             |
| **결합 법칙 위반 `reduce`**      | `(a, b) -> a - b`처럼 순서에 따라 결과가 달라지는 누적은 병렬 시 **틀린 답** | 항등원·결합 법칙을 만족하는 연산만           |

```java
// 안티패턴: 병렬 스트림 안의 블로킹 호출 — commonPool 고갈
List<Profile> profiles = userIds.parallelStream()
        .map(id -> httpClient.fetchProfile(id))     // 네트워크 대기
        .toList();

// 개선: I/O는 전용 스레드 풀로 (unit09)
ExecutorService io = Executors.newFixedThreadPool(32);
userIds.stream()
        .map(id -> CompletableFuture.supplyAsync(
                () -> httpClient.fetchProfile(id), io))
        .toList();
```

> 💡 병렬 스트림의 사용 조건은 "**분할이 쉬운 소스 + CPU 바운드 연산 + 충분한 데이터 + 부수 효과 없음**"이다. 하나라도 빠지면 순차 스트림이 낫다.

<br>

### 9. 연결되는 유닛

- 병렬 실행에 쓰이는 `ForkJoinPool`·`CompletableFuture`와 스레드 풀 설계는 **unit09**, 람다가 캡처한 값을 여러 스레드가 볼 때의 가시성 문제는 **unit08** 참고
