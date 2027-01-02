# 출처 기록: data-structure/unit03

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `8647637434dd`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 46 · 조건 빠짐 3 · 과장 1 · 근거 못 찾음 1 · 빠진 개념 2 · 그림 오류 0 · 흐름 3 · 인용 불일치 1

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 표준 | [JVM Specification SE 25, 2.5.2 / 2.6](https://docs.oracle.com/javase/specs/jvms/se25/html/jvms-2.html) (Java SE 25) | 89행, 93행 |
| 공식 | [Java SE 25 API: ArrayDeque](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/ArrayDeque.html) (Java SE 25) | 66행, 164행 |
| 공식 | [Java SE 25 API: Deque](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/Deque.html) (Java SE 25) | 3행, 66행, 125행, 177행 |
| 공식 | [Java SE 25 API: ArrayList](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/ArrayList.html) (Java SE 25) | 81행 |
| 공식 | [Java SE 25 API: Stack](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/Stack.html) (Java SE 25) | 직접 근거 아님 |
| 공식 | [Python 3 Built-in Exceptions: RecursionError](https://docs.python.org/3/library/exceptions.html) (Python 3 현재판) | 93행 |
| 공식 | [Python 3 sys: getrecursionlimit / setrecursionlimit](https://docs.python.org/3/library/sys.html) (Python 3 현재판) | 93행 |
| 교재 | [OpenDSA CS3: Queues](https://opendsa-server.cs.vt.edu/ODSA/Books/CS3/html/Queue.html) (CS3) | 149행, 155행, 159행, 160행, 162행 |
| 교재 | [OpenDSA CS3: Array-Based Stack](https://opendsa-server.cs.vt.edu/ODSA/Books/CS3/html/StackArray.html) (CS3) | 3행, 37행, 44행, 49행, 60행, 61행, 64행, 115행 |
| 교재 | [OpenDSA CS3: Linked Stacks](https://opendsa-server.cs.vt.edu/ODSA/Books/CS3/html/StackLinked.html) (CS3) | 11행, 26행, 27행, 28행, 29행, 83행, 175행 |
| 교재 | [OpenDSA CS3: Implementing Recursion](https://opendsa-server.cs.vt.edu/ODSA/Books/CS3/html/StackRecur.html) (CS3) | 15행, 89행, 99행 |
| 교재 | [OpenDSA CS3: Graph Traversals](https://opendsa-server.cs.vt.edu/ODSA/Books/CS3/html/GraphTraversal.html) (CS3) | 18행, 130행 |
| 교재 | [Open Data Structures (Java) 2.3 ArrayQueue](https://opendatastructures.org/ods-java/2_3_ArrayQueue_Array_Based_.html) (Java판) | 123행, 124행, 128행, 143행 |
| 교재 | [Open Data Structures (Java) 2.1 ArrayStack](https://opendatastructures.org/ods-java/2_1_ArrayStack_Fast_Stack_O.html) (Java판) | 31행, 76행, 81행 |
| 교재 | [Open Data Structures (Java) 3.1 SLList](https://opendatastructures.org/ods-java/3_1_SLList_Singly_Linked_Li.html) (Java판) | 83행, 170행 |
| 교재 | [Algorithms 4e, 1.3 Bags, Queues, and Stacks](https://algs4.cs.princeton.edu/13stacks/) (4e) | 직접 근거 아님 (열지 못함) |

## 고칠 곳

- **37행 조건 빠짐**: **스택 포인터**(SP)는 **Top 원소의 인덱스**다. 비어 있으면 -1이고
  - 이 노트가 택한 방식이라고 밝히고, 다음에 넣을 빈 칸을 가리켜 0에서 시작하는 방식도 있으며 그때는 push가 stack[top++], pop이 stack[--top]이 된다고 한 문장 덧붙인다.
  - 원문: "private int top; // First free position at top"
  - 출처: [OpenDSA CS3: Array-Based Stack](https://opendsa-server.cs.vt.edu/ODSA/Books/CS3/html/StackArray.html)
- **64행 조건 빠짐**: 지운 것처럼 다루려면 `stack[sp] = null`로 직접 덮어쓴다
  - 노트의 정의에서 SP는 Top의 인덱스이므로 pop으로 SP를 줄인 뒤 stack[sp] = null을 실행하면 남아 있어야 할 새 Top이 지워진다. 값을 꺼내 둔 뒤 SP를 줄이기 전에 null을 쓰거나, 줄인 뒤라면 stack[sp + 1] = null이라고 시점을 밝힌다.
- **155행 과장**: 이를 푸는 방법이 두 가지다
  - 비었는지를 불리언 변수로 기록하는 방법도 있으므로 "대표적인 방법은 두 가지다"로 낮춘다.
  - 원문: "keep an explicit count of the number of elements in the queue, or at least a Boolean variable"
  - 출처: [OpenDSA CS3: Queues](https://opendsa-server.cs.vt.edu/ODSA/Books/CS3/html/Queue.html)
- **164행 조건 빠짐**: **단점**: 배열 기반이라 크기가 고정이다
  - 크기를 늘리지 않는 기본 구현일 때의 단점이라고 조건을 붙이고, 4절처럼 더 큰 배열로 옮기면 늘릴 수 있다고 적는다. 9절 표의 "크기가 고정이다"와 4절의 "크기 제한이 없는 구현은 연결리스트 스택이다"도 같은 기준으로 맞춘다.
  - 원문: "Array deques have no capacity restrictions; they grow as necessary to support usage."
  - 출처: [Java SE 25 API: ArrayDeque](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/ArrayDeque.html)

## 빠진 개념

- **원형 큐의 크기 늘리기: front부터 논리 순서대로 새 배열에 옮기고 인덱스를 다시 잡기**: 4절에서 배열 스택은 늘렸는데 8절은 원형 큐를 고정 크기로만 끝내, 큐도 늘릴 수 있는지와 단순 복사로는 왜 순서가 깨지는지가 바로 이어지는 질문으로 남는다.
  - 원문: "b[k] = a[(j+k) % a.length];"
  - 출처: [Open Data Structures (Java) 2.3 ArrayQueue](https://opendatastructures.org/ods-java/2_3_ArrayQueue_Array_Based_.html)
- **연결리스트 큐에서 마지막 노드를 dequeue할 때 tail도 null로 바꾸기**: 9절이 tail 포인터를 두라고만 하여, 큐가 비는 순간 tail이 이미 제거한 노드를 계속 가리키는 경우를 놓치게 된다.
  - 원문: "A special case occurs when the last element is being removed, in which case tail is set to null" (문서에서 글자로 확인하지 못함)
  - 출처: [Open Data Structures (Java) 3.1 SLList](https://opendatastructures.org/ods-java/3_1_SLList_Singly_Linked_Li.html)

## 근거를 찾지 못한 곳

- 81행: 용량을 2배가 아니라 10칸씩 늘리면 복사가 너무 자주 일어나 이 보장이 깨진다

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] 값을 꺼내 둔 뒤 SP를 줄이기 전에 stack[sp] = null을 쓴다. 줄인 뒤에 쓰면 새 Top이 지워진다 (https://opendsa-server.cs.vt.edu/ODSA/Books/CS3/html/StackArray.html (SP 정의 방식 확인). 새 Top이 지워진다는 결론은 노트의 SP 정의에서 따라 나옴)
  - 원문: "Optimization: set S[t] to null before decrementing t. / Object temp = S[top]; // facilitates garbage collection S[top] = null; top = top – 1;" (문서에서 글자로 확인하지 못함)
- [supported] 크기를 늘리지 않는 기본 구현일 때 고정이며, 더 큰 배열로 옮기면 늘릴 수 있다 (https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/ArrayDeque.html)
  - 원문: "Resizable-array implementation of the Deque interface. Array deques have no capacity restrictions; they grow as necessary to support usage."
- [supported] 이 노트가 택한 방식이라고 밝히고, 다음 빈 칸을 가리키는 방식(stack[top++], stack[--top])도 있다고 덧붙임 (https://opendsa-server.cs.vt.edu/ODSA/Books/CS3/html/StackArray.html)
  - 원문: "private int top; // First free position at top"
- [supported] 대표적인 해결 방법은 두 가지다 (https://opendsa-server.cs.vt.edu/ODSA/Books/CS3/html/Queue.html)
  - 원문: "One obvious solution is to keep an explicit count of the number of elements in the queue ... Another solution is to make the array be of size n+1, and only allow n elements to be stored."
- [supported] pop한 노드가 이미 방문한 노드면 건너뛰고, 아니면 방문한 뒤 인접 노드를 push한다 (노트 5절의 Python 코드 (설명을 코드의 순서에 맞춤))
  - 원문: "v = S.pop() / if v is not labeled as discovered then / label v as discovered / for all edges from v to w in G.adjacentEdges(v) do / S.push(w)" (문서에서 글자로 확인하지 못함)
- [supported] 원형 큐를 늘릴 때는 front부터 논리 순서대로 새 배열의 0번 칸부터 옮기고 front = 0, rear = 원소 수로 다시 잡는다 (https://opendatastructures.org/ods-java/2_3_ArrayQueue_Array_Based_.html)
  - 원문: "for (int k = 0; k < n; k++) b[k] = a[(j+k) % a.length]; a = b; j = 0;"
- [supported] 연결 리스트 큐에서 마지막 노드를 dequeue할 때 tail도 null로 바꾼다 (문서를 직접 열어 pop()의 'if (--n == 0) tail = null' 확인) (https://opendatastructures.org/ods-java/3_1_SLList_Singly_Linked_Li.html)
  - 원문: "A special case occurs when the last element is being removed, in which case tail is set to null." (문서에서 글자로 확인하지 못함)
- [supported] 다음 빈 칸을 가리키는 SP 방식은 0에서 시작하고 push는 stack[top++], pop은 stack[--top] (https://opendsa-server.cs.vt.edu/ODSA/Books/CS3/html/StackArray.html)
  - 원문: "top = 0; / stackArray[top++] = it; / return stackArray[--top];"
- [supported] 용량을 10칸씩 늘리면 복사 횟수가 10 + 20 + 30 + …으로 n²에 비례해 push당 평균 O(n) (외부 문서 확인 없음. 등차수열 합 계산)
  - 원문: "What if instead of doubling the array, we increase the array by a fixed amount (call it k) each time. Is the amortized run-time still O(1)? No! ... total_cost(n) = O(n) + O(n²) = O(n²), amortized O(n)!" (문서에서 글자로 확인하지 못함)
