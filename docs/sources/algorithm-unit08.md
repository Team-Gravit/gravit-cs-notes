# 출처 기록: algorithm/unit08

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `c4da516d660b`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 42 · 조건 빠짐 1 · 과장 2 · 근거 못 찾음 4 · 빠진 개념 2 · 그림 오류 1 · 흐름 4 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 공식 | [java.util.Arrays (Java SE 25 API)](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/Arrays.html) (Java SE 25) | 134행 |
| 공식 | [CPython Objects/listsort.txt](https://raw.githubusercontent.com/python/cpython/main/Objects/listsort.txt) (main) | 134행 |
| 공식 | [Python Sorting Techniques (Sorting HOWTO)](https://docs.python.org/3/howto/sorting.html) (Python 3) | 직접 근거 아님 |
| 공식 | [OpenJDK DualPivotQuicksort.java](https://raw.githubusercontent.com/openjdk/jdk/master/src/java.base/share/classes/java/util/DualPivotQuicksort.java) (master) | 직접 근거 아님 |
| 교재 | [Algorithms, 4th Edition 강의 슬라이드 2.2 Mergesort (Sedgewick, Wayne)](https://www.cs.princeton.edu/courses/archive/fall14/cos226/lectures/22Mergesort.pdf) (Fall 2014) | 3행, 11행, 12행, 13행, 22행, 26행, 36행, 40행, 44행, 57행, 60행, 63행, 65행, 71행, 94행, 109행, 110행, 120행, 133행, 136행, 150행, 159행 |
| 교재 | [Algorithms, 4th Edition 강의 슬라이드 2.3 Quicksort (Sedgewick, Wayne)](https://www.cs.princeton.edu/courses/archive/fall11/cos226/lectures/23Quicksort.pdf) (Fall 2011) | 121행, 132행 |
| 교재 | [Algorithms, 4th Edition 강의 슬라이드 2.4 Priority Queues / Heapsort (Sedgewick, Wayne)](https://www.cs.princeton.edu/courses/archive/fall14/cos226/lectures/24PriorityQueues.pdf) (Fall 2014) | 3행, 122행, 123행, 124행, 126행, 142행 |
| 교재 | [Algorithm Design 공식 슬라이드 5. Divide and Conquer I (Kleinberg-Tardos, Wayne)](https://www.cs.princeton.edu/~wayne/kleinberg-tardos/pdf/05DivideAndConquerI.pdf) (표기 없음) | 14행, 23행, 24행, 52행, 78행, 112행, 152행, 171행 |
| 교재 | [OpenDSA: Implementing Mergesort](https://opendsa-server.cs.vt.edu/ODSA/RST/en/Sorting/MergesortImpl.rst) (표기 없음) | 142행 |
| 교재 | [OpenDSA: External Sorting](https://opendsa-server.cs.vt.edu/ODSA/RST/en/Files/ExternalSort.rst) (표기 없음) | 165행 |
| 교재 | [Algorithms, 4th Edition 2.2 Mergesort 웹 페이지](https://algs4.cs.princeton.edu/22mergesort/) | 직접 근거 아님 (열지 못함) |
| 교재 | [OpenDSA: An Empirical Comparison of Sorting Algorithms](https://opendsa-server.cs.vt.edu/ODSA/RST/en/Sorting/SortingEmpirical.rst) (표기 없음) | 직접 근거 아님 |

## 고칠 곳

- **109행 조건 빠짐**: 이미 정렬된 입력이든 역순이든 분할과 합병을 모두 수행한다
  - §5의 기본 구현 기준임을 밝히고, 합병 전에 `arr[mid] <= arr[mid+1]`이면 건너뛰는 검사를 넣으면 이미 정렬된 입력에서 합병을 생략할 수 있다고 한 문장 덧붙인다.
  - 원문: "Stop if already sorted. ・Is largest item in first half ≤ smallest item in second half? ・Helps for partially-ordered arrays."
  - 출처: [Algorithms, 4th Edition 강의 슬라이드 2.2 Mergesort (Sedgewick, Wayne)](https://www.cs.princeton.edu/courses/archive/fall14/cos226/lectures/22Mergesort.pdf)
- **126행 과장**: 안정성이 필요하거나 최악 시간을 보장해야 하면 합병 정렬이다
  - 최악 시간 보장만 필요하면 힙 정렬도 되므로, 안정성과 최악 O(n log n)이 함께 필요할 때 합병 정렬이고 메모리가 빠듯하며 안정성이 필요 없으면 힙 정렬이라고 나눠 적는다.
  - 원문: "Significance. In-place sorting algorithm with N log N worst-case. ・Mergesort: no, linear extra space. ・Quicksort: no, quadratic time in worst case. ・Heapsort: yes!"
  - 출처: [Algorithms, 4th Edition 강의 슬라이드 2.4 Priority Queues / Heapsort (Sedgewick, Wayne)](https://www.cs.princeton.edu/courses/archive/fall14/cos226/lectures/24PriorityQueues.pdf)
- **134행 과장**: Python과 Java의 정렬은 합병 정렬이다
  - Timsort 자체가 합병 정렬의 한 종류이므로 통째로 오해라고 하지 말고, 오해를 "Python과 Java의 정렬은 모두 이 노트의 기본 합병 정렬 그대로다"로 바꾸고 실제 칸에서 Timsort를 이미 정렬된 구간을 활용하는 합병 정렬로 설명한다.
  - 원문: "This implementation is a stable, adaptive, iterative mergesort that requires far fewer than n lg(n) comparisons when the input array is partially sorted"
  - 출처: [java.util.Arrays (Java SE 25 API)](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/Arrays.html)
- **그림 algorithm/unit08/image1.png**: 3차 분할 행의 앞 네 칸이 27, 38, 3, 43으로 이미 정렬돼 있다. 38, 27, 43, 3으로 바꿔야 한다. 지금은 분할에서 비교·이동이 없다는 §2 표와도, 합병 전이 (38,27), (43,3)인 image2와도 어긋난다.

## 빠진 개념

- **k-way 합병의 동작과 이점**: §9 제목에 k-way 합병이 있는데 본문에 설명이 없다. 조각이 여러 개일 때 가장 작은 값을 어떻게 고르고, 왜 둘씩 합치지 않는지가 바로 이어지는 질문이다.
  - 원문: "Multiway merging can greatly reduce the number of passes required."
  - 출처: [OpenDSA: External Sorting](https://opendsa-server.cs.vt.edu/ODSA/RST/en/Files/ExternalSort.rst)
- **이미 정렬된 구간을 활용하는 합병 정렬(합병 생략 검사, Timsort의 런)**: 노트는 정렬된 입력도 O(n log n)이라고 하면서 실무 정렬로 Timsort를 든다. Timsort가 기본 합병 정렬과 무엇이 다른지, 왜 거의 정렬된 입력에서 빠른지가 빠져 있다.
  - 원문: "If the input array is nearly sorted, the implementation requires approximately n comparisons."
  - 출처: [java.util.Arrays (Java SE 25 API)](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/Arrays.html)

## 근거를 찾지 못한 곳

- 121행: 불안정 · 평균 O(log n), 최악 O(n)
- 124행: **버블 정렬 기본형** (unit05) | O(n²) / O(n²) / O(n²)
- 142행: 양 끝에서 좁혀 오는 퀵 정렬은 임의 접근이 느려 불리하고
- 142행: 힙 정렬은 인덱스로 자식을 찾는 구조라 연결 리스트에서는 사실상 쓸 수 없다

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] 오해를 'Python과 Java의 정렬은 모두 이 노트의 기본 합병 정렬 그대로다'로 바꿨다. Timsort는 이미 정렬된 구간을 활용하는 합병 정렬 계열로 설명했다. (https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/Arrays.html)
  - 원문: "This implementation is a stable, adaptive, iterative mergesort ... The implementation was adapted from Tim Peters's list sort for Python (TimSort). / (int[]) The sorting algorithm is a Dual-Pivot Quicksort" (문서에서 글자로 확인하지 못함)
- [supported] §5의 기본 구현 기준이라고 밝혔다. arr[mid] <= arr[mid+1] 검사를 넣으면 이미 정렬된 입력에서 병합을 생략할 수 있다고 덧붙였다. (https://www.cs.princeton.edu/courses/archive/fall14/cos226/lectures/22Mergesort.pdf (처방의 인용문 기준, 직접 열지 않음))
  - 원문: "Stop if already sorted. Is largest item in first half ≤ smallest item in second half? ... if (!less(a[mid+1], a[mid])) return;"
- [supported] 안정성과 최악 O(n log n)이 함께 필요하면 합병 정렬. 최악 보장이 필요하고 메모리가 빠듯하며 안정성이 불필요하면 힙 정렬. (https://www.cs.princeton.edu/courses/archive/fall14/cos226/lectures/24PriorityQueues.pdf (처방의 인용문 기준, 직접 열지 않음))
  - 원문: "In-place sorting algorithm with N log N worst-case. Mergesort: no, linear extra space. ... Heapsort: yes! ... Not stable."
- [unverifiable] 양 끝에서 좁히는 분할은 한 포인터가 뒤에서 앞으로 가야 하는데, 단일 연결 리스트는 뒤로 갈 수 없어 불리하다. (notes/algorithm/unit09.md의 양 끝 포인터 분할과 단일 연결 리스트 구조에서 추론 (외부 URL 확인 안 함))
- [not_supported] fast의 다음 노드나 다음다음 노드가 없으면 멈춘다. 짝수 길이에서는 slow가 앞쪽 중간에 선다. (길이 2와 5를 손으로 추적해 확인 (외부 URL 없음))
  - 원문: "slow <- head / fast <- head / while fast != null and fast.next != null:" (문서에서 글자로 확인하지 못함)
- [supported] Timsort는 이미 정렬된 구간(런)을 찾아 병합하며, 거의 정렬된 입력에서는 비교가 약 n번이다 (https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/Arrays.html)
  - 원문: "If the input array is nearly sorted, the implementation requires approximately n comparisons."
- [supported] k-way 병합은 k개 조각의 맨 앞 값 중 최솟값을 꺼내고 그 조각에서 다음 값을 읽으며, 디스크를 다시 읽고 쓰는 횟수를 줄인다 (https://opendsa-server.cs.vt.edu/ODSA/RST/en/Files/ExternalSort.rst)
  - 원문: "the B-way merge algorithm simply looks at B values (the front-most value for each input run) and selects the smallest one to output. ... Multiway merging can greatly reduce the number of passes required." (문서에서 글자로 확인하지 못함)
- [supported] k-way 병합의 최솟값 선택에는 힙을 쓸 수 있다 (널리 쓰는 방법. 위 OpenDSA의 병합 설명에는 명시돼 있지 않다)
  - 원문: "The idea is to maintain a min-heap of the k lists, each keyed by their smallest current element." (문서에서 글자로 확인하지 못함)
- [supported] 비교 정렬은 최악의 경우 n log n 차수보다 적게 비교할 수 없어, 합병 정렬의 비교 횟수는 최적 차수다 (https://www.cs.princeton.edu/courses/archive/fall14/cos226/lectures/22Mergesort.pdf (처방에 제시된 출처, 직접 열지 않음))
  - 원문: "Any compare-based sorting algorithm must use at least lg ( N ! ) ~ N lg N compares in the worst-case. ... Optimal algorithm = mergesort."
- [supported] 재귀 합병 정렬 코드는 왼쪽 절반을 모두 병합한 뒤 오른쪽 절반을 처리한다 (노트 §5의 구현 코드)
  - 원문: "merge_sort(arr, tmp, left, mid) / merge_sort(arr, tmp, mid + 1, right) / merge(arr, tmp, left, mid, right)" (문서에서 글자로 확인하지 못함)
