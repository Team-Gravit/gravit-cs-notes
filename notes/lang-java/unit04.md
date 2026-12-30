## 컬렉션 내부 구조

Java 컬렉션 프레임워크는 `List`·`Set`·`Map`·`Queue` 인터페이스와 구현체들로 이루어져 있다. 같은 인터페이스라도 **구현체마다 내부 자료구조와 시간 복잡도가 다르다**. 키로 값을 찾을 때 배열을 처음부터 훑으면 `O(n)`이고, 정렬해 두고 이진 탐색을 하면 삽입이 `O(n)`이다. `HashMap`은 키에서 배열 인덱스를 바로 계산해 평균 `O(1)`로 찾는다. 그 대가로 해시 충돌과 리사이징을 처리해야 한다.

<br>

### 1. 컬렉션 프레임워크 계층

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-java/unit04/collection-hierarchy.png" width="100%">

- `Map`은 `Collection`을 상속하지 않지만 컬렉션 프레임워크의 일부로 취급한다
- `HashSet`은 내부에 **`HashMap`을 두고** 키만 사용하며, `TreeSet`도 `TreeMap`을 쓴다. `HashMap`을 이해하면 `HashSet`도 함께 이해된다
- `Vector`·`Hashtable`은 모든 메서드에 `synchronized`가 걸린 레거시 구현체다. 동시성이 필요하면 **unit09**의 동시성 컬렉션을 쓴다

<br>

### 2. HashMap 내부 구조

### 2-1. 버킷 배열과 인덱스 계산

`HashMap`은 `Node<K,V>[] table`이라는 **버킷 배열**을 가지며, 키의 해시 값으로 배열 인덱스를 계산해 저장한다. 기본 초기 용량은 **16**, 용량은 항상 **2의 거듭제곱**으로 유지된다.

```java
// HotSpot JDK의 HashMap.hash() 개념 코드
static int hash(Object key) {
    int h;
    return (key == null) ? 0 : (h = key.hashCode()) ^ (h >>> 16);   // 상위 16비트를 하위에 섞음
}
// 인덱스 = (table.length - 1) & hash   → 용량이 2^n이므로 나머지 연산 대신 비트 AND로 계산
```

- 배열 길이가 2의 거듭제곱이면 `(n - 1) & hash`로 나머지를 `hash % n`보다 훨씬 싸게 구하고, 해시가 음수여도 0~n-1 인덱스가 나온다(Java의 `%`는 음수를 낸다)
- 이 방식은 **해시의 하위 비트만** 인덱스에 쓰므로, 상위 비트를 XOR로 섞어 충돌을 줄인다 (사용자 `hashCode`가 나쁠 때의 보완 장치)
- `null` 키는 해시 0으로 항상 0번 버킷에 저장되어 하나만 허용된다

<br>

### 2-2. 해시 충돌 처리 — 체이닝과 트리화

서로 다른 키가 같은 버킷 인덱스를 얻는 것이 **해시 충돌**이다. `HashMap`은 **분리 연결법(Separate Chaining)**으로 같은 버킷의 노드를 연결 리스트로 잇고, Java 8부터는 리스트가 길어지면 **레드-블랙 트리**로 바꾼다.

| **상수**                 | **값** | **동작**                                                         |
| ------------------------ | ------ | ---------------------------------------------------------------- |
| **TREEIFY_THRESHOLD**    | **8**  | 한 버킷에 노드가 8개를 넘으면(9번째 노드를 붙일 때) 트리로 변환 시도 |
| **MIN_TREEIFY_CAPACITY** | **64** | 용량이 64 미만이면 트리화 대신 **리사이징**을 먼저 수행              |
| **UNTREEIFY_THRESHOLD**  | **6**  | 리사이징으로 버킷이 6개 이하로 줄면 다시 연결 리스트로 되돌림        |

- 트리화 덕분에 최악의 조회가 `O(n)`에서 **`O(log n)`**으로 개선된다. 해시가 같은 키를 대량 삽입하는 **해시 플러딩(Hash DoS)** 공격에 대한 대응이기도 하다
- 트리 안에서는 해시 값으로 먼저 정렬하고, 해시가 같으면 `Comparable` 비교를, 그것도 안 되면 클래스 이름·`identityHashCode`로 순서를 정한다. `Comparable`을 구현한 키가 유리하다

> 💡 `HashMap` 소스 주석에 따르면 무작위 해시에서 버킷 크기는 평균 0.5(기본 임계 0.75 기준)인 푸아송 분포를 따른다. 버킷에 노드가 8개일 확률은 0.00000006이고, 그보다 많을 확률은 천만분의 1 미만이다. 트리화가 자주 일어난다면 **키의 `hashCode` 구현이 잘못된 것**이다. `equals`/`hashCode` 규약은 **unit03** 참고.

<br>

### 2-3. 리사이징(Resize)

노드 수가 **용량 × 로드 팩터(기본 0.75)**를 넘으면 배열을 **2배**로 늘리고 노드를 다시 배치한다. 용량 16이면 임계값은 12이고, 13번째 노드를 넣을 때 32로 확장된다.

아래 그림은 정수 키 5, 21, 37로 충돌과 리사이징을 따라간 것이다. 정수의 `hashCode`는 값 자체이고 상위 16비트가 0이라 해시는 그대로다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-java/unit04/hashmap-collision-resize.png" width="100%">

- ①에서 세 키는 모두 5번 버킷에 연결 리스트로 쌓인다
- ②에서는 용량이 2배(비트 하나 추가)가 되었으므로, 노드를 재해싱하지 않고 **새로 추가된 비트(`hash & 16`)만 검사**한다. 0이면 같은 번호에 남고, 아니면 `원래 인덱스 + 기존 용량`(5 + 16 = 21)으로 간다

리사이징은 모든 노드를 순회하므로 **`O(n)`**이고, 큰 맵에서는 순간적인 지연이 생긴다. 저장할 개수를 알면 초기 용량을 지정해 피한다.

```java
// 안티패턴: 10만 건을 넣을 것을 알면서 기본 용량 사용
// 용량 16 → 262,144까지 14번 2배 확장 (131,072 × 0.75 = 98,304 < 100,000이라 262,144가 필요)
Map<String, User> users = new HashMap<>();

// 개선 1: Java 19+ — 예상 개수를 대체로 리사이징 없이 담을 수 있는 용량으로 만들어 줌
Map<String, User> a = HashMap.newHashMap(100_000);

// 개선 2: Java 18 이하 — 예상 개수 / 로드 팩터로 직접 계산 (newHashMap과 같은 식)
Map<String, User> b = new HashMap<>((int) Math.ceil(100_000 / 0.75));
```

> 💡 `new HashMap<>(expectedSize / 0.75 + 1)`처럼 쓰면 `double`이라 `int` 생성자에 넘길 수 없어 컴파일 오류가 난다. 캐스팅이 필요하다. 로드 팩터를 높이면 메모리는 아끼지만 충돌이 늘고, 낮추면 반대다. 0.75는 시간·공간의 절충값이다.

> ⚠️ `HashMap`은 스레드 안전하지 않다. Java 7까지는 여러 스레드가 동시에 리사이징하면 연결 리스트에 순환이 생겨 `get()`이 **무한 루프**에 빠지는 유명한 버그가 있었다. Java 8에서 삽입 방식을 바꿔 순환은 사라졌지만, 여전히 데이터 유실이 발생하므로 동시 접근에는 `ConcurrentHashMap`(unit09)을 써야 한다.

<br>

### 3. 순서·정렬이 필요한 Map/Set

| **구현체 (내부 구조)**                              | **순서 · 조회·삽입**             | **적합한 상황**                              |
| --------------------------------------------------- | -------------------------------- | -------------------------------------------- |
| **HashMap / HashSet** (버킷 배열 + 체이닝·트리)      | 순서 **보장 안 됨** · 평균 `O(1)` | 순서가 무의미한 일반적인 키-값 저장            |
| **LinkedHashMap / LinkedHashSet** (해시 + 이중 연결 리스트) | **삽입 순서**(또는 접근 순서) · 평균 `O(1)` | 순서 유지, LRU 캐시(`accessOrder=true`)       |
| **TreeMap / TreeSet** (레드-블랙 트리)               | **키 정렬 순서** · `O(log n)`     | 범위 검색(`subMap`, `ceilingKey`), 정렬 순회   |

- `TreeMap`은 키가 `Comparable`이거나 생성자에 `Comparator`를 넘겨야 하며, 자연 순서에서는 `null` 키를 허용하지 않는다
- `HashMap`의 순회 순서는 리사이징 후 바뀔 수 있으므로 **순서에 의존하는 코드는 버그**다

<br>

### 4. List 구현체 선택 — ArrayList vs LinkedList

| **연산**                          | **ArrayList (동적 배열)**                | **LinkedList (이중 연결 리스트)**             |
| --------------------------------- | ---------------------------------------- | --------------------------------------------- |
| **인덱스 접근 `get(i)`**            | **`O(1)`**                               | `O(n)` — 앞·뒤 중 가까운 쪽에서 순회            |
| **끝에 추가 `add(e)`**              | 분할 상환 `O(1)` (용량 초과 시 복사)        | `O(1)`                                        |
| **중간 삽입·삭제 `add(i, e)`**       | `O(n)` — 뒤 원소 전부 이동                 | `O(n)` — 위치를 찾는 순회 비용 (노드 연결 자체는 `O(1)`) |
| **이터레이터로 순회 중 삭제**         | `O(n)`                                   | **`O(1)`**                                    |
| **메모리**                         | 원소당 참조 1개 + 여유 공간                | 원소당 노드 객체(참조 3개) → **오버헤드 큼**      |
| **캐시 지역성**                     | **연속 메모리라 매우 좋음**                | 노드가 힙에 흩어져 나쁨                          |

```java
// ArrayList의 용량 증가 (OpenJDK 구현): 처음 add 시 10, 이후 약 1.5배씩 확장 (Arrays.copyOf로 복사)
List<Integer> list = new ArrayList<>();       // 내부 배열은 비어 있음 (지연 할당)
for (int i = 0; i < 100; i++) list.add(i);    // 10 → 15 → 22 → 33 → 49 → 73 → 109 순으로 확장

// 크기를 알면 미리 확보
List<Integer> sized = new ArrayList<>(100);
```

- 실무에서는 **거의 항상 `ArrayList`**를 쓴다. `LinkedList`가 이론상 유리한 "중간 삽입·삭제"도 위치를 찾는 순회 비용 때문에 실제로는 `ArrayList`가 빠른 경우가 많다
- 양 끝 삽입·삭제가 핵심인 큐·스택 용도라면 `LinkedList`보다 **`ArrayDeque`**가 빠르고 메모리 효율도 좋다 (`Stack` 클래스는 레거시라 사용하지 않는다)

> 💡 `LinkedList`가 남는 자리는 `ListIterator`로 순회하면서 그 자리에서 삽입·삭제를 반복해야 할 때 정도이고, 그마저도 `ArrayDeque`나 `ArrayList`로 대체되는 경우가 대부분이다. 이론적 복잡도와 캐시 지역성까지 포함한 실제 성능을 구분해 답하면 좋다.

<br>

### 4-1. 불변 리스트와 고정 크기 리스트

```java
List<String> a = Arrays.asList("x", "y");   // 배열을 감싼 고정 크기 리스트: set() 가능, add()/remove() 불가
List<String> b = List.of("x", "y");         // Java 9+ 완전 불변: 모든 변경 연산 불가, null 원소 불가
List<String> c = Collections.unmodifiableList(new ArrayList<>(a)); // 뷰(view): 원본이 바뀌면 함께 바뀜

a.set(0, "z");    // 가능 — 원본 배열도 함께 바뀜
b.add("w");       // UnsupportedOperationException
```

- `List.of`·`Map.of`·`Set.of`는 **불변 컬렉션**으로 반환 값을 방어적으로 노출할 때 유용하다 (**unit10** 참고)
- `Stream.toList()`(Java 16+)도 불변 리스트를 반환하므로 결과를 수정하려면 `Collectors.toCollection(ArrayList::new)`를 쓴다

<br>

### 5. 순회 중 수정과 fail-fast

`ArrayList`·`HashMap` 등의 이터레이터는 **fail-fast**로 동작한다. 컬렉션은 구조 변경 횟수(`modCount`)를 세고, 이터레이터는 만들어질 때의 값을 `expectedModCount`로 기억해 두었다가 `next()`마다 비교한다. 다르면 `ConcurrentModificationException`(CME)을 던진다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-java/unit04/failfast-modcount.png" width="100%">

①은 컬렉션만 `modCount`를 올려 둘이 어긋나는 경우다. ②에서 `Iterator.remove()`는 요소를 지운 뒤 **이터레이터 자신의 `expectedModCount`를 `modCount`에 다시 맞추기** 때문에 예외가 나지 않는다.

```java
// 안티패턴: for-each 순회 중 컬렉션 직접 수정
List<Integer> nums = new ArrayList<>(List.of(1, 2, 3, 4));
for (Integer n : nums) {
    if (n % 2 == 0) nums.remove(n);       // ConcurrentModificationException
}
```

**fail-fast는 최선의 노력(best-effort)이다.** `ArrayList` 문서는 동기화 없는 동시 수정에서 fail-fast를 보장할 수 없고, 프로그램의 정확성을 이 예외에 의존하면 안 되며 **버그를 찾는 용도로만** 써야 한다고 밝힌다. 예외가 나지 않고 조용히 틀리는 경우도 있다. 예를 들어 리스트의 끝에서 두 번째 원소를 for-each 중에 지우면 `hasNext()`(`cursor != size`)가 먼저 `false`가 되어 예외 없이 마지막 원소를 건너뛴다.

순회 중 수정이 필요할 때는 목적에 따라 고른다.

| **방법**                  | **동작**                                                         | **선택 기준**                                  |
| ------------------------- | ---------------------------------------------------------------- | ---------------------------------------------- |
| **`Iterator.remove()`**   | 현재 원소를 지우고 `expectedModCount`를 동기화                     | 순회하며 조건부 삭제, 단일 스레드               |
| **`removeIf(조건)`**      | `ArrayList`는 조건을 한 번 훑고 남길 원소를 한꺼번에 당겨 채움      | 조건만 있으면 가장 간단하고 빠름                 |
| **새 컬렉션에 모으기**     | 원본은 그대로, 필터링한 결과를 새로 만듦 (`stream().filter()` 등)   | 원본을 보존해야 하거나 변환까지 함께 할 때        |
| **`CopyOnWriteArrayList`** | 쓸 때마다 배열 전체를 복사, 이터레이터는 생성 시점의 스냅샷         | 읽기가 쓰기보다 훨씬 많은 멀티스레드 (**unit09**) |

- `ArrayList`에서 `Iterator.remove()`를 원소마다 부르면 뒤 원소를 매번 당기므로 `O(n²)`이 될 수 있고, `removeIf`는 한 번에 처리한다
- 값만 바꾸는 `list.set(i, x)`는 구조 변경이 아니어서 `modCount`가 변하지 않아 순회 중에도 안전하다
- `CopyOnWriteArrayList`의 이터레이터는 `remove`·`set`·`add`를 지원하지 않고 `UnsupportedOperationException`을 던지며, 순회 중 일어난 변경은 이터레이터에 보이지 않는다. 쓰기 비용이 크므로 쓰기가 잦으면 맞지 않는다
- `ConcurrentHashMap`의 이터레이터는 약한 일관성(weakly consistent)이라 CME를 던지지 않는다 (**unit09**)

<br>

### 6. PriorityQueue — 배열로 구현한 이진 힙

`PriorityQueue`는 FIFO 큐가 아니라 **우선순위가 가장 높은(비교 결과 가장 작은) 원소를 먼저 꺼내는 큐**다. 문서상 priority heap 기반이며, 내부적으로는 `Object[]` 배열에 이진 힙을 저장한다. 인덱스 `i`의 자식은 `2i+1`, `2i+2`이고 부모는 `(i-1)/2`다. 힙 자체의 원리는 **data-structure unit06**을 참고한다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-java/unit04/priorityqueue-heap.png" width="100%">

| **연산**                    | **동작**                                                    | **시간 복잡도**            |
| --------------------------- | ----------------------------------------------------------- | -------------------------- |
| **`offer(e)`**              | 배열 맨 끝에 넣고 부모보다 작으면 올려 보냄(**sift-up**)       | `O(log n)`                 |
| **`poll()`**                | 루트를 꺼내고 마지막 원소를 루트에 놓은 뒤 내려 보냄(**sift-down**) | `O(log n)`                 |
| **`peek()`**                | 루트(`queue[0]`)만 읽음                                      | `O(1)`                     |
| **`remove(Object)`·`contains`** | 배열을 선형 탐색                                          | `O(n)`                     |
| **`PriorityQueue(Collection)`** | 일반 컬렉션은 배열로 복사한 뒤 한 번에 힙으로 만듦(heapify). `SortedSet`·`PriorityQueue`는 기존 순서를 그대로 사용 | `O(n)`                     |

위 그림의 5, 3, 8, 1, 4를 차례로 넣으면 `offer(1)`이 맨 끝(인덱스 3)에서 부모 5, 다시 부모 3과 자리를 바꿔 루트로 올라간다. 이어 `poll()`을 하면 루트 1이 나가고 마지막 원소 4가 루트로 올라간 뒤, 더 작은 자식 3과 바꾸며 내려간다.

**순회 순서는 정렬된 순서가 아니다.** 힙은 "부모 ≤ 자식"만 지키고 형제 사이의 순서는 정하지 않는다. `for-each`·`iterator()`·`toString()`은 배열을 앞에서부터 읽으므로 `[1, 3, 8, 5, 4]`가 나온다. 문서도 이터레이터가 어떤 순서로도 순회한다고 보장하지 않는다고 밝힌다. 정렬된 순서가 필요하면 큐를 비우며 `poll()`을 반복한다(`O(n log n)`).

```java
PriorityQueue<Integer> pq = new PriorityQueue<>(List.of(5, 3, 8, 1, 4));
while (!pq.isEmpty()) System.out.print(pq.poll() + " ");   // 1 3 4 5 8 — 큐가 비워짐

// 우선순위 기준: 기본은 Comparable의 자연 순서(작은 값 우선). 반대는 Comparator로 지정
PriorityQueue<Task> byDeadline = new PriorityQueue<>(Comparator.comparingInt(Task::deadline));
PriorityQueue<Integer> maxHeap = new PriorityQueue<>(Comparator.reverseOrder());
```

- 우선순위가 같은 원소의 순서는 **임의**다(문서에 "ties are broken arbitrarily"). 넣은 순서(FIFO)를 지키려면 순번 필드를 비교 기준에 추가한다
- `null`은 넣을 수 없고, `Comparable`도 `Comparator`도 없는 객체를 넣으면 `ClassCastException`이 날 수 있다

> ⚠️ 큐에 들어간 뒤 **비교 기준 필드를 바꾸면** 힙이 알지 못한다. sift-up·sift-down은 `offer`/`poll`/`remove`처럼 큐를 변경하는 연산(과 생성 시 heapify) 안에서만 실행되므로 원소의 필드를 바꾸는 것만으로는 재정렬되지 않아 배열 위치가 그대로이기 때문에, 이후 `poll()`이 잘못된 순서로 꺼내거나 최솟값이 아닌 원소를 줄 수 있다. 우선순위를 바꾸려면 `remove(Object)`(`O(n)`)로 뺀 뒤 값을 바꿔 다시 `offer`하거나, 비교 기준 필드를 불변으로 두고 새 원소를 넣는다.

`PriorityQueue`와 `TreeSet`/`TreeMap`은 둘 다 "가장 작은 것"을 꺼낼 수 있지만 쓰임이 다르다.

| **기준**         | **PriorityQueue**                       | **TreeSet / TreeMap**                        |
| ---------------- | --------------------------------------- | -------------------------------------------- |
| **구조**         | 배열 기반 이진 힙                        | 레드-블랙 트리                                |
| **정렬 순회**     | 불가 (비우면서 `poll`)                   | **가능** (항상 정렬 상태)                      |
| **중복**         | 비교 결과가 같아도 모두 보관              | 비교 결과가 같으면 같은 원소로 보고 하나만 유지 |
| **임의 원소 삭제** | `O(n)`                                  | `O(log n)`                                   |

최솟값·최댓값만 반복해서 꺼내는 작업(다익스트라, 작업 스케줄링, Top-K)은 `PriorityQueue`가 더 가볍고, 정렬 순회·범위 검색·임의 삭제가 필요하면 `TreeSet`/`TreeMap`을 쓴다.

<br>

### 7. 정리 — 구현체 선택 기준

| **요구 사항**                                     | **선택**                          | **이유**                                       |
| ------------------------------------------------- | --------------------------------- | ---------------------------------------------- |
| **키로 빠르게 찾기, 순서 무관**                     | `HashMap` / `HashSet`             | 평균 `O(1)`, 초기 용량 지정으로 리사이징 회피       |
| **삽입 순서 유지, LRU 캐시**                        | `LinkedHashMap`                   | 해시 + 연결 리스트, `removeEldestEntry`           |
| **정렬·범위 검색**                                  | `TreeMap` / `TreeSet`             | 레드-블랙 트리, `O(log n)`                        |
| **인덱스 접근·순회 위주 리스트**                     | `ArrayList`                       | 연속 메모리, 캐시 지역성                          |
| **양 끝 삽입·삭제(스택·큐)**                         | `ArrayDeque`                      | 순환 배열, `LinkedList`·`Stack`보다 빠름          |
| **우선순위 기반 꺼내기**                             | `PriorityQueue`                   | 배열 이진 힙, `offer`·`poll` `O(log n)`           |
| **멀티스레드 공유**                                  | `ConcurrentHashMap` 등 (unit09)   | `HashMap`은 동시 수정 시 데이터 유실               |
