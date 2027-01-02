## 스택과 큐(Stack & Queue)

**스택**(Stack)은 한쪽 끝에서만 넣고 빼는 **LIFO**(Last In First Out) 구조다. 가장 나중에 들어온 데이터가 가장 먼저 나온다. **큐**(Queue)는 한쪽에서 넣고 반대쪽에서 빼는 **FIFO**(First In First Out) 구조다. 가장 먼저 들어온 데이터가 가장 먼저 나온다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/data-structure/unit03/stack-vs-queue.png" alt="스택은 한쪽 끝에서만 push와 pop을 하고, 큐는 rear 쪽에서 enqueue하고 front 쪽에서 dequeue한다." width="100%">

<br>

<a id="why-stack-queue"></a>

### 1. 스택과 큐가 필요한 이유

스택과 큐는 데이터를 저장하는 방식이 아니라 **꺼내는 순서에 대한 규칙**이다. 같은 규칙을 배열로도, 연결 리스트로도 구현할 수 있다. 규칙이 필요한 이유는 "무엇을 먼저 처리해야 하는가"가 문제마다 정해져 있기 때문이다.

| **구조** | **처리 순서가 의미하는 것**       | **쓰이는 곳**                               |
| -------- | --------------------------------- | ------------------------------------------- |
| **스택** | 가장 최근 일부터 거슬러 올라간다  | 함수 호출(콜 스택), 실행 취소, 괄호 짝 검사 |
| **큐**   | 도착한 순서대로 공평하게 처리한다 | 작업 대기열, 프린터 출력, 메시지 버퍼       |

<br>

<a id="stack-operations"></a>

### 2. 스택의 연산

| **연산**      | **설명**                    | **시간 복잡도** |
| ------------- | --------------------------- | --------------- |
| **push()**    | Top에 데이터 삽입           | O(1)            |
| **pop()**     | Top에서 데이터 제거 및 반환 | O(1)            |
| **peek()**    | Top 데이터 조회             | O(1)            |
| **isEmpty()** | 스택이 비었는지 확인        | O(1)            |

모든 연산이 O(1)인 이유는 **Top 한 곳만 건드리기** 때문이다. 배열의 앞쪽에서 넣고 빼면 나머지 원소를 모두 밀어야 하지만(unit01 참고), 스택은 Top 인덱스만 한 칸 움직이면 된다.

<br>

<a id="stack-pointer"></a>

### 3. 배열 스택과 스택 포인터

이 노트에서 **스택 포인터**(SP)는 **Top 원소의 인덱스**다. 비어 있으면 -1이고, push는 SP를 먼저 올린 뒤 그 칸에 값을 쓴다.

```java
private int sp = -1;                // 비어 있으면 -1

public void push(Object o) {
    if (isFull()) return;
    stack[++sp] = o;                // sp를 올린 뒤 그 자리에 저장
}

public Object pop() {
    if (isEmpty()) return null;
    return stack[sp--];             // 값을 읽고 sp를 내림
}
```

값으로 따라가면 다음과 같다.

```
시작           sp=-1  []
push(3)   →  sp=0   [3]
push(7)   →  sp=1   [3, 7]
push(5)   →  sp=2   [3, 7, 5]
pop()     →  5 반환, sp=1   (배열 2번 칸에는 5가 그대로 남음)
push(9)   →  sp=2   [3, 7, 9]  (5가 있던 칸을 덮어씀)
```

SP가 다음에 넣을 빈 칸을 가리키게 정하는 방식도 있다. 이때는 0에서 시작하고, push는 `stack[top++] = o`, pop은 `stack[--top]`이 된다.

> ⚠️ **"pop하면 배열에서 값이 지워진다"는 오해**: pop은 SP만 줄이고, 값은 다음 push가 덮어쓸 때까지 남는다. 지운 것처럼 다루려면 값을 꺼내 둔 뒤 SP를 줄이기 **전에** `stack[sp] = null`을 쓴다. 줄인 뒤에 쓰면 새 Top이 지워진다.

> 💡 Java에서는 레거시 `Stack` 클래스보다 `Deque`를 쓰라고 권장한다(Deque 문서: "This interface should be used in preference to the legacy Stack class."). `Deque<Integer> stack = new ArrayDeque<>()`에서 `push`, `pop`, `peek`를 그대로 쓸 수 있다.

<br>

<a id="dynamic-stack"></a>

### 4. 동적 스택

크기를 고정한 배열 스택은 가득 차면 더 넣을 수 없다. 더 넣으려면 더 큰 배열을 만들어 옮겨야 한다.

```java
if (sp == stack.length - 1) {                       // 가득 참
    stack = Arrays.copyOf(stack, stack.length * 2); // 2배 배열로 복사
}
stack[++sp] = o;
```

복사가 일어나는 push 한 번은 O(n)이지만, 용량이 2배씩 늘어나므로 n번 push하는 동안의 복사 횟수는 1 + 2 + 4 + … < 2n이다. 그래서 push의 **평균(분할 상환, amortized) 비용은 O(1)** 이다.

용량을 10칸씩 늘리면 복사 횟수가 10 + 20 + 30 + …으로 n²에 비례한다. push당 평균 O(n)이 되어 이 보장이 깨진다. Java `ArrayList`도 `add`가 amortized constant time이라고 문서에 적혀 있다.

연결 리스트 스택은 크기 제한이 없다. head에서 push와 pop을 하면 배열 복사 없이 O(1)이다(unit02 참고). 대신 노드마다 포인터를 하나 더 저장한다.

<br>

<a id="call-stack-overflow"></a>

### 5. 콜 스택과 스택 오버플로

함수를 호출하면 **인자, 지역변수, 반환 주소**를 담은 프레임이 콜 스택에 push되고, 함수가 return하면 그 프레임이 pop되면서 반환 주소로 돌아간다. 가장 나중에 호출된 함수가 가장 먼저 끝나야 하므로 LIFO 구조가 자연스럽다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/data-structure/unit03/call-stack.png" alt="main 위로 fact(3), fact(2), fact(1) 프레임이 차례로 쌓이고, 기저 조건이 없으면 계속 push된다." width="100%">

그림에서 재귀 호출마다 프레임이 하나씩 쌓이는 것을 보자. 깊이가 n이면 프레임이 n개이므로 재귀의 공간 복잡도는 O(n)이다. 호출이 쌓이다 콜 스택에 할당된 공간을 다 쓰면 **스택 오버플로**가 발생한다. 기저 조건이 없거나 깊이가 너무 깊을 때 생긴다. Python은 이를 막으려고 재귀 깊이 한도를 두고, 넘으면 `RecursionError`를 낸다.

| **해결 방법**        | **설명**                                                  |
| -------------------- | --------------------------------------------------------- |
| **기저 조건 점검**   | 호출마다 입력이 기저 조건에 가까워지는지 확인한다         |
| **반복문으로 변환**  | 프레임을 쌓지 않으므로 호출 깊이 제한이 없다              |
| **명시적 스택 사용** | 직접 만든 스택에 상태를 쌓는다. 힙에 있어 콜 스택 한도와 무관하다 |

**재귀 DFS를 명시적 스택으로 바꾸기**: 시작 노드를 push하고, 스택이 빌 때까지 노드를 pop한다. 이미 방문한 노드면 건너뛰고, 아니면 방문한 뒤 인접 노드를 push한다.

```python
def dfs(graph, start):
    visited, stack = set(), [start]
    while stack:
        node = stack.pop()
        if node in visited:
            continue
        visited.add(node)
        for nxt in reversed(graph[node]):  # 재귀와 같은 방문 순서를 위해 역순으로 push
            stack.append(nxt)
```

> ⚠️ 인접 노드를 push한 순서의 **반대**로 pop되므로, 그냥 push하면 재귀 DFS와 방문 순서가 달라진다. 입력 크기를 예측할 수 없어 재귀 깊이가 위험할 때 이렇게 바꾼다. 탐색 자체는 algorithm unit13을 참고한다.

<br>

<a id="queue-operations"></a>

### 6. 큐의 연산

| **연산**      | **설명**                      | **시간 복잡도** |
| ------------- | ----------------------------- | --------------- |
| **enqueue()** | Rear에 데이터 삽입            | O(1)            |
| **dequeue()** | Front에서 데이터 제거 및 반환 | O(1)            |
| **peek()**    | Front 데이터 조회             | O(1)            |
| **isEmpty()** | 큐가 비었는지 확인            | O(1)            |

**Front**는 데이터가 나가는 위치, **Rear**는 데이터가 들어오는 위치다. 첫 그림의 rear는 이 뒤쪽 끝을 뜻한다. 7절부터의 배열 구현에서는 rear가 **다음에 넣을 칸**을 가리킨다.

두 인덱스만 움직이고 원소는 옮기지 않으므로 O(1)이다. dequeue마다 원소를 앞으로 당기면 O(n)이 된다.

DFS는 스택, BFS는 큐로 구현한다. BFS는 먼저 발견한 가까운 노드부터 꺼내 레벨 순으로 처리해야 하기 때문이다. 같은 구조에서 큐 대신 스택을 쓰면 가장 최근에 발견한 노드부터 꺼내므로 깊이 우선이 된다(algorithm unit13 참고).

<br>

<a id="linear-queue"></a>

### 7. 선형 큐의 한계

선형 큐는 Front와 Rear를 1씩 늘리기만 하는 배열 큐다. 처음에는 front와 rear가 모두 0이고, **두 값이 같으면 비어 있다**. 크기 5 배열에서 값으로 따라가 보자.

```
A B C D E 삽입   →  front=0, rear=5  (배열 끝)
dequeue 3번      →  front=3, rear=5
```

0~2번 칸이 비어 있지만 Rear가 배열 끝에 있어 삽입할 수 없다. 앞쪽 빈 공간이 재사용되지 않는 것이 선형 큐의 한계다.

<br>

<a id="circular-queue"></a>

### 8. 원형 큐(Circular Queue)

배열의 끝과 처음을 논리적으로 이어서 빈 앞쪽 칸을 재사용한다. 인덱스를 **(index + 1) % size**로 올리면 끝에서 0으로 돌아온다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/data-structure/unit03/circular-queue-trace.png" alt="크기 5 원형 큐에서 한 칸을 비운 채 삽입과 삭제를 하며 rear가 끝에서 0번 칸으로 돌아온다." width="100%">

그림은 아래의 한 칸 비움 방식이다. ③에서 R이 4에서 0으로 돌아오고, ④에서 G가 앞쪽 0번 칸에 들어가는 것을 보자.

문제는 공백과 포화를 구분하는 것이다. 모든 칸을 채우면 포화 상태에서도 front == rear가 되어 공백과 같아 보인다. 대표적인 해결 방법은 두 가지다.

| **방식**       | **공백**      | **포화**                   |
| -------------- | ------------- | -------------------------- |
| **한 칸 비움** | front == rear | (rear + 1) % size == front |
| **count 변수** | count == 0    | count == size              |

한 칸 비움은 변수가 늘지 않는 대신 실제 저장 용량이 size - 1이다. count 변수는 모든 칸을 쓰는 대신 enqueue와 dequeue마다 count를 갱신한다.

크기를 늘리지 않는 기본 구현은 고정 크기지만, 가득 찼을 때 더 큰 배열로 옮기면 늘릴 수 있다. 이때 front부터 큐에 담긴 순서대로 새 배열의 0번 칸부터 옮기고 front = 0, rear = 원소 수로 다시 잡아야 하며, 배열을 칸 번호 그대로 복사하면 끝에서 0번으로 감긴 순서가 끊긴다.

<br>

<a id="linked-queue"></a>

### 9. 연결 리스트 큐

노드를 연결해 만든다. head에서 dequeue, **tail 포인터를 따로 두고** tail에서 enqueue하면 둘 다 O(1)이다. tail이 없으면 enqueue마다 끝까지 따라가야 해 O(n)이 된다. 마지막 노드를 dequeue할 때는 tail도 null로 바꿔야, 제거한 노드를 계속 가리키지 않는다.

| **구현**        | **장점**                             | **단점**                                     |
| --------------- | ------------------------------------ | -------------------------------------------- |
| **배열(원형)**  | 노드 할당이 없고 연속 메모리를 쓴다  | 늘리지 않으면 크기가 고정, 늘릴 땐 복사      |
| **연결 리스트** | 크기 제한이 없고 확장 시 복사가 없다 | 노드마다 포인터를 저장하고 메모리가 흩어진다 |

> 💡 양쪽 끝에서 넣고 뺄 수 있는 **덱**(Deque)은 스택과 큐를 모두 대신할 수 있다. 덱과 꺼내는 순서가 우선순위로 정해지는 우선순위 큐는 unit11을 참고한다.
