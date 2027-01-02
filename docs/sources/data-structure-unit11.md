# 출처 기록: data-structure/unit11

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `5ea78d83a3ca`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 46 · 조건 빠짐 3 · 과장 4 · 근거 못 찾음 3 · 빠진 개념 1 · 그림 오류 0 · 흐름 4 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 표준 | [C++ Working Draft — deque](https://eel.is/c++draft/deque) (현재 초안) | 35행 |
| 공식 | [heapq — Heap queue algorithm](https://docs.python.org/3/library/heapq.html) (Python 3.15.3) | 110행, 141행, 147행, 148행, 173행, 183행, 198행, 200행, 215행, 217행 |
| 공식 | [heapq — Heap queue algorithm (3.13)](https://docs.python.org/3.13/library/heapq.html) (Python 3.13) | 217행 |
| 공식 | [collections — deque objects](https://docs.python.org/3/library/collections.html) (Python 3 현재판) | 7행, 14행, 35행, 45행, 96행 |
| 공식 | [CPython Modules/_collectionsmodule.c](https://raw.githubusercontent.com/python/cpython/3.14/Modules/_collectionsmodule.c) (3.14 브랜치) | 33행 |
| 공식 | [ArrayDeque (Java SE 25)](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/ArrayDeque.html) (Java SE 25) | 24행, 25행, 26행, 35행, 48행 |
| 공식 | [OpenJDK ArrayDeque.java](https://raw.githubusercontent.com/openjdk/jdk/master/src/java.base/share/classes/java/util/ArrayDeque.java) (master) | 32행 |
| 공식 | [Deque (Java SE 25)](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/Deque.html) (Java SE 25) | 3행, 14행, 46행 |
| 공식 | [PriorityQueue (Java SE 25)](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/PriorityQueue.html) (Java SE 25) | 133행, 203행, 210행, 215행 |
| 교재 | [Princeton COS226 Priority Queues 슬라이드 (Algorithms 4판 기반)](https://www.cs.princeton.edu/courses/archive/spring24/cos226/lectures/24PriorityQueues.pdf) (Spring 2024) | 3행, 8행, 109행, 119행, 120행, 121행 |
| 교재 | [Kleinberg–Tardos 공식 슬라이드: Binomial Heaps (이진 힙 포함)](https://www.cs.princeton.edu/~wayne/kleinberg-tardos/pdf/BinomialHeaps.pdf) (Kevin Wayne) | 92행, 135행, 137행 |
| 교재 | [Kleinberg–Tardos 공식 슬라이드: Divide and Conquer I](https://www.cs.princeton.edu/~wayne/kleinberg-tardos/pdf/05DivideAndConquerI.pdf) (2018-03-12) | 156행, 162행, 179행, 181행 |
| 교재 | [Kleinberg–Tardos 공식 슬라이드: Greedy Algorithms II](https://www.cs.princeton.edu/~wayne/kleinberg-tardos/pdf/04GreedyAlgorithmsII.pdf) (Kevin Wayne) | 150행 |
| 교재 | [Streaming Maximum-Minimum Filter Using No More than Three Comparisons per Element](https://arxiv.org/pdf/cs/0610046) (v5 (2007), Nordic J. Computing 13(4)) | 58행, 60행, 61행, 86행, 94행 |
| 교재 | [Algorithms 4판 booksite 2.4](https://algs4.cs.princeton.edu/24pq/) | 직접 근거 아님 (열지 못함) |
| 교재 | [Algorithms 4판 booksite 2.3](https://algs4.cs.princeton.edu/23quicksort/) | 직접 근거 아님 (열지 못함) |

## 고칠 곳

- **14행 조건 빠짐**: 한쪽 끝만 쓰면 스택처럼, 반대쪽 끝을 쓰면 큐처럼 동작하므로
  - 반대쪽 끝만 쓰면 역시 스택이므로, '한쪽 끝에서만 넣고 빼면 스택, 한쪽에서 넣고 반대쪽에서 빼면 큐처럼 동작한다'로 고친다.
  - 원문: "Elements are added at the end of the deque and removed from the beginning."
  - 출처: [Deque (Java SE 25)](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/Deque.html)
- **109행 조건 빠짐**: **부모 ≤ 자식**만 보장 (반정렬)
  - 부모 ≤ 자식은 최소 힙으로 구현했을 때의 성질이고 최대 힙은 반대이므로, '최소 힙 구현 기준'이라는 조건을 붙인다.
  - 원문: "Child’s key no larger than parent’s key."
  - 출처: [Princeton COS226 Priority Queues 슬라이드 (Algorithms 4판 기반)](https://www.cs.princeton.edu/courses/archive/spring24/cos226/lectures/24PriorityQueues.pdf)
- **141행 과장**: 옛 항목은 꺼낼 때 최신 값과 비교해 낡았으면 버린다
  - Python 문서의 방식은 사전으로 옛 항목을 찾아 '삭제됨' 표시를 해 두고 꺼낼 때 그 표시를 보고 버리는 것이므로, 최신 값과 비교하는 방식은 같은 발상의 변형이라고 구분해 적는다.
  - 원문: "So, a possible solution is to mark the entry as removed and add a new entry with the revised priority"
  - 출처: [heapq — Heap queue algorithm](https://docs.python.org/3/library/heapq.html)
- **147행 과장**: 표준 힙으로 구현이 간단하고, 연산이 모두 O(log n)으로 유지된다
  - 유효한 원소 하나를 얻으려면 낡은 항목을 여러 번 꺼낼 수 있으므로, '힙 연산 한 번은 O(log N)(N은 낡은 항목을 포함한 힙 크기)이고 꺼내기는 상각으로 O(log N)'이라고 고친다.
  - 원문: "while pq: priority, count, task = heappop(pq) if task is not REMOVED:"
  - 출처: [heapq — Heap queue algorithm](https://docs.python.org/3/library/heapq.html)
- **215행 과장**: 보장되는 것은 **루트가 최우선**이라는 점뿐이다
  - 힙은 모든 부모-자식 사이의 순서도 보장하므로(5절 표와도 어긋난다), '부모와 자식 사이의 순서만 보장되어 루트가 최우선일 뿐, 전체가 정렬된 것은 아니다'로 고친다.
  - 원문: "Min-heaps are binary trees for which every parent node has a value less than or equal to any of its children."
  - 출처: [heapq — Heap queue algorithm](https://docs.python.org/3/library/heapq.html)
- **215행 과장**: 정렬된 순서가 필요하면 하나씩 꺼내야 한다
  - '하나씩 꺼내거나, 배열로 복사해 따로 정렬한다'로 고친다.
  - 원문: "If you need ordered traversal, consider using `Arrays.sort(pq.toArray())`."
  - 출처: [PriorityQueue (Java SE 25)](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/PriorityQueue.html)
- **217행 조건 빠짐**: `(우선순위, 값)` 튜플이라면 우선순위의 부호만 뒤집어 `(-우선순위, 값)`으로 넣으면 된다
  - 우선순위가 같으면 값끼리 비교하므로 비교할 수 없는 값은 오류가 난다는 조건과, 순번을 끼운 `(-우선순위, 순번, 값)` 형태를 함께 적는다.
  - 원문: "Tuple comparison breaks for (priority, task) pairs if the priorities are equal and the tasks do not have a default comparison order."
  - 출처: [heapq — Heap queue algorithm](https://docs.python.org/3/library/heapq.html)

## 빠진 개념

- **우선순위가 같은 원소의 처리 순서(동점)와 순번 추가**: 우선순위 큐를 배우면 '같은 우선순위면 먼저 온 것이 먼저 나가나?'라는 질문이 바로 이어지는데 답이 없다. 힙은 동점 순서를 보장하지 않으며, 순번을 함께 넣어 해결한다.
  - 원문: "If multiple elements are tied for least value, the head is one of those elements -- ties are broken arbitrarily."
  - 출처: [PriorityQueue (Java SE 25)](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/PriorityQueue.html)

## 근거를 찾지 못한 곳

- 96행: **회문 검사**(양 끝을 번갈아 비교), **0-1 BFS**(algorithm unit13 참고)에 쓰인다
- 150행: decrease-key가 필요한 곳에서도 보통 이 방식으로 우회한다
- 181행: 평균 O(n), 최악 O(n²)

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] '최소 힙 기준' 조건을 붙이고, 최소 힙은 작은 값이, 최대 힙은 그 반대가 높은 우선순위라고 적었다 (https://www.cs.princeton.edu/courses/archive/spring24/cos226/lectures/24PriorityQueues.pdf (처방이 제시한 출처, 직접 열지는 않음))
  - 원문: "Min-heaps are binary trees for which every parent node has a value less than or equal to any of its children. / Max-heaps satisfy the reverse invariant" (문서에서 글자로 확인하지 못함)
- [not_supported] 힙 연산 한 번은 O(log N)(N은 낡은 항목 포함)이고 꺼내기는 분할 상환 O(log N) (https://docs.python.org/3/library/heapq.html)
  - 원문: "This is clearly logarithmic on the total number of items in the tree."
- [supported] 우선순위가 같으면 값끼리 비교해, 비교할 수 없는 값은 오류가 난다. (-우선순위, 순번, 값)을 함께 안내 (https://docs.python.org/3/library/heapq.html)
  - 원문: "Tuple comparison breaks for (priority, task) pairs if the priorities are equal and the tasks do not have a default comparison order. / since no two entry counts are the same, the tuple comparison will never attempt to directly compare two tasks."
- [supported] 한쪽 끝에서만 넣고 빼면 스택, 한쪽에서 넣고 반대쪽에서 빼면 큐 (https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/Deque.html (처방이 제시한 출처, 직접 열지는 않음))
  - 원문: "Elements are added at the end of the deque and removed from the beginning. / When a deque is used as a stack, elements are pushed and popped from the beginning of the deque."
- [supported] Python 문서 방식은 '삭제됨' 표시이고, 최신 값 비교는 그 변형이라고 구분했다 (https://docs.python.org/3/library/heapq.html)
  - 원문: "So, a possible solution is to mark the entry as removed and add a new entry with the revised priority / Finding a task can be done with a dictionary pointing to an entry in the queue."
- [supported] 부모와 자식 사이의 순서만 보장되어 루트가 최우선이며, 전체가 정렬된 것은 아니다 (https://docs.python.org/3/library/heapq.html)
  - 원문: "The interesting property of a min-heap is that its smallest element is always the root, heap[0]."
- [supported] 하나씩 꺼내거나 배열로 복사해 따로 정렬한다 (https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/PriorityQueue.html)
  - 원문: "If you need ordered traversal, consider using Arrays.sort(pq.toArray())."
- [supported] '표준 라이브러리 힙으로 구현할 때는'이라는 조건을 붙였다 (처방의 지적 (별도 문서 확인 없음))
  - 원문: "we cannot remove elements from the priority_queue (although heaps can support that operation in theory) / As a result a vertex can appear multiple times with different distance in the queue at the same time." (문서에서 글자로 확인하지 못함)
- [not_supported] 최신 값 3과 달라 버린다. '이미 처리했는지' 검사는 우선순위를 앞당길 때만 맞는다고 본문에 적었다 (https://docs.python.org/3/library/heapq.html (우선순위를 바꾸면 옛 항목을 무효화하는 방식). 늦추는 경우의 결론은 힙 동작에서 따져 본 것)
  - 원문: "So, a possible solution is to mark the entry as removed and add a new entry with the revised priority"
- [supported] 우선순위가 같은 원소의 순서는 보장되지 않고(Java는 임의 처리), 순번을 끼워 넣으면 넣은 순서가 유지된다 (https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/PriorityQueue.html , https://docs.python.org/3/library/heapq.html)
  - 원문: "ties are broken arbitrarily. / The entry count serves as a tie-breaker so that two tasks with the same priority are returned in the order they were added."
- [supported] [5, 3, 1, 2], k=3에서는 마지막 2가 올 때 5를 앞에서 버려야 최댓값이 3이 된다 (코드 동작을 손으로 추적 (실행하지 않음))
  - 원문: "if dq and dq[0] <= i - k: # 윈도우 밖 인덱스 제거 (Front)" (문서에서 글자로 확인하지 못함)
- [supported] 기존 사실의 근거 보강: 퀵셀렉트는 평균 O(n), 최악 O(n²) (본문은 그대로) (https://en.wikipedia.org/wiki/Quickselect)
  - 원문: "This simple procedure has expected linear performance / worst-case performance is quadratic"
- [supported] 기존 사실의 근거 보강: 0-1 BFS에 덱을 흔히 쓴다 (본문은 그대로) (https://cp-algorithms.com/graph/01_bfs.html)
  - 원문: "The same algorithm is more commonly written with a single deque"
- [supported] 기존 사실의 근거 보강: 덱으로 회문 검사를 한다 (본문은 그대로, 검색 결과 요약만 확인) (https://runestone.academy/ns/books/published/pythonds/BasicDS/PalindromeChecker.html)
  - 원문: "Since we can remove both of them directly, we can compare them and continue only if they match." (문서에서 글자로 확인하지 못함)
