# 출처 기록: data-structure/unit06

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `9b453b263aba`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 28 · 빠진 개념 2 · 그림 오류 0 · 흐름 3 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 공식 | [heapq — Heap queue algorithm](https://docs.python.org/3/library/heapq.html) (Python 3 현재 문서(3.14 기능 포함)) | 19행, 26행 |
| 공식 | [PriorityQueue (Java SE 25)](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/PriorityQueue.html) (Java SE 25) | 65행 |
| 공식 | [OpenJDK PriorityQueue.java](https://raw.githubusercontent.com/openjdk/jdk/master/src/java.base/share/classes/java/util/PriorityQueue.java) (master) | 26행, 51행 |
| 교재 | [Priority Queues lecture slides (Wayne, Kleinberg-Tardos / Algorithms 4th ed. 2.4)](https://www.cs.princeton.edu/~wayne/kleinberg-tardos/pdf/BinomialHeaps.pdf) (2017-07-25) | 3행, 19행, 27행, 35행, 36행, 37행, 43행, 51행, 55행 |
| 교재 | [COS 226 Lecture: 2.4 Priority Queues (Algorithms, 4th ed.)](https://www.cs.princeton.edu/courses/archive/spring25/cos226/lectures/24PriorityQueues.pdf) (Spring 2025) | 3행, 13행, 25행, 26행, 55행, 65행 |
| 교재 | [Open Data Structures 10.1 BinaryHeap](https://opendatastructures.org/ods-java/10_1_BinaryHeap_Implicit_Bi.html) (Java edition) | 직접 근거 아님 |
| 교재 | [Algorithms 4th ed. 2.4 Priority Queues 웹 페이지](https://algs4.cs.princeton.edu/24pq/) | 직접 근거 아님 (열지 못함) |

## 고칠 곳

- 없음

## 빠진 개념

- **삽입·삭제가 O(log n)인 이유(완전 이진 트리의 높이)**: 6절이 O(log n)을 결론으로만 말한다. 4·5절의 이동이 루트와 잎 사이 한 경로에서만 일어나고 그 길이가 높이 이하라는 연결이 있어야 독자가 복잡도를 설명할 수 있다.
  - 원문: "Each heap op touches nodes only on a path from the root to a leaf;"
  - 출처: [Priority Queues lecture slides (Wayne, Kleinberg-Tardos / Algorithms 4th ed. 2.4)](https://www.cs.princeton.edu/~wayne/kleinberg-tardos/pdf/BinomialHeaps.pdf)
- **완전 이진 트리여야 배열로 빈칸 없이 담기는 이유**: 2절은 완전 이진 트리라서 배열로 효율적이라고만 한다. 마지막 층이 왼쪽부터 채워지므로 층 순서로 담으면 빈칸과 포인터가 필요 없다는 이유가 빠졌고, 삽입을 마지막 위치에 하는 이유도 여기서 나온다.
  - 원문: "the last level is filled from left to right."
  - 출처: [COS 226 Lecture: 2.4 Priority Queues (Algorithms, 4th ed.)](https://www.cs.princeton.edu/courses/archive/spring25/cos226/lectures/24PriorityQueues.pdf)

## 근거를 찾지 못한 곳

- 없음

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] 완전 이진 트리인 힙의 높이는 약 log n이고, 삽입·루트 삭제의 이동은 루트와 잎 사이 한 경로에서만 일어나 O(log n)이다. (https://opendsa-server.cs.vt.edu/ODSA/Books/CS3/html/Heaps.html)
  - 원문: "To be precise, the height of a heap with n nodes is ⌊log n⌋. / the value being inserted can move at most the distance from the bottom of the tree to the top of the tree. / the cost of deleting the maximum element is Θ(log n) in the average and worst cases." (문서에서 글자로 확인하지 못함)
- [supported] 원소 n개가 이미 있으면 O(n)에 힙을 구축(heapify)할 수 있다. (https://opendsa-server.cs.vt.edu/ODSA/Books/CS3/html/Heaps.html)
  - 원문: "so this algorithm takes Θ(n) time in the worst case." (문서에서 글자로 확인하지 못함)
- [supported] 루트가 아닌 값의 탐색·삭제는 위치를 찾는 데 O(n)이 걸린다. (https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/PriorityQueue.html)
  - 원문: "linear time for the remove(Object) and contains(Object) methods"
- [supported] 루트가 인덱스 0일 때 부모 인덱스는 (i - 1) // 2이다. (https://docs.python.org/3/library/heapq.html (자식 공식 2k+1, 2k+2에서 유도한 식))
  - 원문: "Parent(r) = ⌊(r − 1)/2⌋ if r ≠ 0." (문서에서 글자로 확인하지 못함)
