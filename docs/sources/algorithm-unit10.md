# 출처 기록: algorithm/unit10

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `e55ece1fe862`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 46 · 조건 빠짐 4 · 과장 1 · 근거 못 찾음 3 · 빠진 개념 1 · 그림 오류 0 · 흐름 3 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 공식 | [heapq — Heap queue algorithm (Python 3 공식 문서)](https://docs.python.org/3/library/heapq.html) (Python 3 현재 문서(3.14 추가 사항 포함)) | 62행, 64행, 70행 |
| 공식 | [Built-in Exceptions (Python 3 공식 문서)](https://docs.python.org/3/library/exceptions.html) (Python 3 현재 문서) | 185행 |
| 교재 | [Algorithms, 4th ed. 공식 강의 슬라이드 2.4 Priority Queues (Sedgewick & Wayne)](https://www.cs.princeton.edu/courses/archive/spring22/cos226/lectures/24PriorityQueues.pdf) (2022-02-17) | 3행, 12행, 13행, 14행, 20행, 29행, 31행, 43행, 51행, 52행, 56행, 60행, 70행, 74행, 84행, 107행, 111행, 114행, 122행, 124행, 138행, 145행, 155행, 156행, 158행, 161행, 165행, 175행, 177행, 186행, 189행, 191행 |
| 교재 | [Algorithms, 4th ed. 공식 강의 슬라이드 2.3 Quicksort (Sedgewick & Wayne)](https://www.cs.princeton.edu/courses/archive/spring22/cos226/lectures/23Quicksort.pdf) (Spring 2022) | 174행 |
| 교재 | [Open Data Structures (Java) 11.1 Comparison-Based Sorting](https://opendatastructures.org/ods-java/11_1_Comparison_Based_Sorti.html) (온라인판) | 61행, 129행 |
| 교재 | [Open Data Structures (Java) 10.1 BinaryHeap](https://opendatastructures.org/ods-java/10_1_BinaryHeap_Implicit_Bi.html) (온라인판) | 20행, 24행, 28행, 31행, 37행, 41행, 187행, 188행 |
| 교재 | [On the Best Case of Heapsort (Bollobás, Fenner, Frieze) 초록](https://digitalcommons.memphis.edu/facpubs/5330) (1996) | 123행, 144행 |
| 교재 | [The Analysis of Heapsort (Schaffer, Sedgewick) TR-330-91 초록](https://www.cs.princeton.edu/research/techreps/940) (1991) | 직접 근거 아님 |
| 교재 | [Algorithms, 4th ed. booksite 2.4 Priority Queues](https://algs4.cs.princeton.edu/24pq/) | 직접 근거 아님 (열지 못함) |

## 고칠 곳

- **31행 조건 빠짐**: 노드 수가 n일 때 마지막 노드의 부모는 `n//2 − 1`이다
  - 바로 위 표가 0-based와 1-based를 함께 보여 주므로 "0-based에서 마지막 노드의 부모는 n//2 − 1(1-based면 n//2)"로 기준을 밝힌다.
  - 원문: "are at 2*k and 2*k+1"
  - 출처: [Algorithms, 4th ed. 공식 강의 슬라이드 2.4 Priority Queues (Sedgewick & Wayne)](https://www.cs.princeton.edu/courses/archive/spring22/cos226/lectures/24PriorityQueues.pdf)
- **64행 조건 빠짐**: Python의 `heapq`는 최소 힙이라(`heappop`이 가장 작은 값을 꺼낸다)
  - heapq의 기본 함수(heappush·heappop)는 최소 힙이고, Python 3.14부터는 heapify_max·heappop_max 같은 최대 힙 함수도 있다고 버전 조건을 붙인다.
  - 원문: "Pop and return the largest item from the max-heap"
  - 출처: [heapq — Heap queue algorithm (Python 3 공식 문서)](https://docs.python.org/3/library/heapq.html)
- **70행 조건 빠짐**: **Sift-down**(구현에서는 `heapify`)
  - 이 노트의 heapify는 노드 하나를 내리는 O(log n) 함수이고, 3절에 나온 heapq의 heapify는 리스트 전체를 힙으로 만드는 O(n) 함수라 이름만 같다고 한 문장으로 구분한다.
  - 원문: "into a min-heap, in-place, in linear time."
  - 출처: [heapq — Heap queue algorithm (Python 3 공식 문서)](https://docs.python.org/3/library/heapq.html)
- **155행 과장**: 입력에 관계없이 성능이 일정해 예측 가능
  - 값이 모두 같으면 O(n)이라는 7절과 어긋나므로 "입력이 나빠도 O(n log n)을 넘지 않아 최악 시간을 예측할 수 있다"로 바꾼다.
  - 원문: "heap ✔ 3 n 2 n log2 n 2 n log2 n"
  - 출처: [Algorithms, 4th ed. 공식 강의 슬라이드 2.4 Priority Queues (Sedgewick & Wayne)](https://www.cs.princeton.edu/courses/archive/spring22/cos226/lectures/24PriorityQueues.pdf)
- **185행 조건 빠짐**: 정렬이 끝난 칸을 자식으로 읽어 결과가 깨진다
  - 6절 코드에서 범위 확인을 빼면 구축 중 잎에 닿을 때 배열 밖을 읽어 IndexError가 먼저 날 수 있으므로(예: [4,10,3,5,1]에서 4가 3번에 오면 7번을 읽음) "배열 밖을 읽어 IndexError가 나거나, 확정된 칸을 자식으로 읽는다"로 적는다.
  - 원문: "Raised when a sequence subscript is out of range."
  - 출처: [Built-in Exceptions (Python 3 공식 문서)](https://docs.python.org/3/library/exceptions.html)

## 빠진 개념

- **원소를 하나씩 삽입해 힙을 만드는 방식(O(n log n))과 아래에서 위로 만드는 방식(O(n))의 차이**: 노트는 구축이 O(n)이라고만 하는데, 3절에서 언급한 heapq 예제는 하나씩 넣는 방식이다. O(n)이 거꾸로 sift-down하는 방식에만 해당한다는 점을 모르면 모든 힙 구축이 O(n)이라고 오해할 수 있다.
  - 원문: "Top-down heap construction: ≤ n log2 n compares (and exchanges)."
  - 출처: [Algorithms, 4th ed. 공식 강의 슬라이드 2.4 Priority Queues (Sedgewick & Wayne)](https://www.cs.princeton.edu/courses/archive/spring22/cos226/lectures/24PriorityQueues.pdf)

## 근거를 찾지 못한 곳

- 41행: 추가 정보가 없으면 마지막 노드를 루트에서 경로를 계산해 찾아야 한다 (O(log n))
- 165행: 위키백과는 잘 구현된 퀵 정렬이 보통 힙 정렬보다 2~3배 빠르다고 적는다
- 177행: 실제 수행 속도는 퀵 정렬이 가장 빠르고, 병합 정렬은 보통, 힙 정렬은 상대적으로 느린 편이다

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] 0-based에서 n//2−1번, 1-based면 n//2번 (https://www.cs.princeton.edu/courses/archive/spring22/cos226/lectures/24PriorityQueues.pdf (처방의 출처, PDF 본문은 직접 읽지 못함))
  - 원문: "Parent of key at index k is at index k/2. (PDF p18, "Indices start at 1" p16) / "the last element in a 0-based array is at index count-1; find the parent of that element" (Wikipedia Heapsort)" (문서에서 글자로 확인하지 못함)
- [supported] 기본 함수 heappush·heappop은 최소 힙이며, 3.14부터 heapify_max·heappop_max 최대 힙 함수가 있음 (https://docs.python.org/3/library/heapq.html)
  - 원문: "Pop and return the smallest item from the heap, maintaining the min-heap invariant. / heapify_max, heappop_max: "Added in version 3.14.""
- [supported] 이 노트의 heapify는 노드 하나를 내리는 O(log n) 함수이고, heapq.heapify는 리스트 전체를 힙으로 만드는 O(n) 함수라고 구분함 (https://docs.python.org/3/library/heapq.html)
  - 원문: "Transform list x into a min-heap, in-place, in linear time."
- [supported] 입력이 나빠도 O(n log n)을 넘지 않아 최악 시간을 예측할 수 있음 (https://www.cs.princeton.edu/courses/archive/spring22/cos226/lectures/24PriorityQueues.pdf (처방의 출처, PDF 본문은 직접 읽지 못함))
  - 원문: "In-place sorting algorithm with Θ(n log n) worst-case."
- [supported] 배열 밖을 읽어 IndexError가 나거나, 확정된 칸을 자식으로 읽는다 (https://docs.python.org/3/library/exceptions.html (처방의 출처. 6절 코드를 [4,10,3,5,1]로 따라가 7번 인덱스를 읽는 것을 확인))
  - 원문: "Raised when a sequence subscript is out of range."
- [supported] 부모가 자식보다 크거나 같다는 규칙 (노트 2절의 최대 힙 정의와 맞춤)
  - 원문: "Child's key no larger than parent's key." (문서에서 글자로 확인하지 못함)
- [supported] Python 3.14부터 heapq에 heapify_max, heappop_max 같은 최대 힙 함수가 있다 (https://docs.python.org/3/library/heapq.html)
  - 원문: "heapq.heapify_max(x) Transform list x into a max-heap, in-place, in linear time. Added in version 3.14."
- [supported] heapq.heapify는 리스트를 최소 힙으로 바꾸며 선형 시간이다 (https://docs.python.org/3/library/heapq.html)
  - 원문: "Transform list x into a min-heap, in-place, in linear time."
- [supported] 하나씩 삽입해 힙을 만들면 최악 O(n log n)이고, 아래에서 위로 sift-down하면 O(n)이다 (https://en.wikipedia.org/wiki/Binary_heap)
  - 원문: "performs n insertions at O(log n) cost each (Wikipedia) / Bottom-up heap construction. Makes ≤ 2 n compares (and ≤ n exchanges). (프린스턴 PDF p40)" (문서에서 글자로 확인하지 못함)
- [supported] 인트로 정렬은 퀵 정렬의 재귀가 너무 깊어지면 힙 정렬로 바꾼다 (https://en.wikipedia.org/wiki/Introsort)
  - 원문: "it switches to heapsort when the recursion depth exceeds a level based on (the logarithm of) the number of elements"
- [unverifiable] 포인터 기반 힙의 마지막 노드는 노드 수의 이진수를 따라 O(log n)에 찾을 수 있다 (F22 근거 확인, 검색 결과 요약으로 확인) (https://cs226fa21.github.io/notes/23-heapsort/step11.html)
- [supported] 힙 정렬은 안쪽 반복에서 하는 일이 퀵 정렬보다 많다 (직접 확인하지 못함, 처방의 지시) (https://www.cs.princeton.edu/courses/archive/spring22/cos226/lectures/24PriorityQueues.pdf)
  - 원문: "Inner loop longer than quicksort's."
