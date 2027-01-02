# 출처 기록: algorithm/unit09

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `2986cefbcf5b`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 47 · 틀림 1 · 조건 빠짐 2 · 과장 1 · 근거 못 찾음 2 · 빠진 개념 0 · 그림 오류 0 · 흐름 2 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 공식 | [libstdc++ bits/stl_algo.h](https://raw.githubusercontent.com/gcc-mirror/gcc/master/libstdc++-v3/include/bits/stl_algo.h) (master) | 226행, 227행 |
| 공식 | [libc++ __algorithm/sort.h](https://raw.githubusercontent.com/llvm/llvm-project/main/libcxx/include/__algorithm/sort.h) (main) | 227행 |
| 교재 | [COS 226 Lecture 2.3 Quicksort (Sedgewick & Wayne, Algorithms 4/e 공식 슬라이드), Spring 2026](https://www.cs.princeton.edu/courses/archive/spring26/cos226/lectures/23Quicksort.pdf) (Spring 2026) | 3행, 12행, 13행, 14행, 43행, 45행, 89행, 101행, 102행, 104행, 120행, 140행, 172행, 173행, 175행, 181행, 198행, 200행, 208행, 226행, 235행, 236행 |
| 교재 | [COS 226 Lecture 2.3 Quicksort (Sedgewick & Wayne), Fall 2014](https://www.cs.princeton.edu/courses/archive/fall14/cos226/lectures/23Quicksort.pdf) (Fall 2014) | 32행, 37행, 144행 |
| 교재 | [Algorithms (Jeff Erickson) Chapter 1 Recursion](https://jeffe.cs.illinois.edu/teaching/algorithms/book/01-recursion.pdf) (1판) | 3행, 11행, 22행, 23행, 24행, 26행, 87행, 88행, 97행, 105행, 106행, 118행, 198행 |
| 교재 | [COS 226 Lecture 2.4 Priority Queues (Heapsort 포함), Fall 2014](https://www.cs.princeton.edu/courses/archive/fall14/cos226/lectures/24PriorityQueues.pdf) (Fall 2014) | 14행, 210행, 215행 |
| 교재 | [COS 226 Lecture 2.2 Mergesort, Fall 2014](https://www.cs.princeton.edu/courses/archive/fall14/cos226/lectures/22Mergesort.pdf) (Fall 2014) | 209행, 216행 |
| 교재 | [OpenDSA Quicksort 모듈 원본](https://opendsax.cs.vt.edu/ODSA/RST/en/Sorting/Quicksort.rst) (표기 없음) | 85행, 86행 |
| 교재 | [COS 226 Lecture 4: Mergesort, Spring 2002](https://www.cs.princeton.edu/courses/archive/spr02/cs226/lectures/merge.4up.pdf) (Spring 2002) | 218행 |
| 교재 | [The Influence of Caches on the Performance of Sorting (LaMarca & Ladner)](https://www.cs.auckland.ac.nz/courses/compsci703s1c/resources/CachesSorting.pdf) (1997) | 직접 근거 아님 |
| 교재 | [OpenDSA External Sorting](https://opendsa-server.cs.vt.edu/ODSA/Books/Everything/html/ExternalSort.html) (표기 없음) | 218행 (열지 못함) |
| 교재 | [Algorithms 4/e 2.3 Quicksort 웹 페이지](https://algs4.cs.princeton.edu/23quicksort/) (표기 없음) | 직접 근거 아님 (열지 못함) |

## 고칠 곳

- **11행 과장**: 피벗 기준으로 두 구간의 크기가 다름
  - 피벗이 중앙값이면 두 구간이 거의 같으므로 '두 구간의 크기가 다를 수 있음(피벗에 따라 달라짐)'으로 고친다.
  - 원문: "If we could somehow always magically choose the pivot to be the median element"
  - 출처: [Algorithms (Jeff Erickson) Chapter 1 Recursion](https://jeffe.cs.illinois.edu/teaching/algorithms/book/01-recursion.pdf)
- **89행 조건 빠짐**: 입력 순서와 무관하게 기대 O(n log n)
  - 무작위 피벗의 기대 O(n log n)은 값이 대체로 서로 다를 때의 결과이며, §4처럼 같은 값을 지나치는 분할에서는 중복이 많으면 여전히 O(n²)이라는 조건과 §8 참조를 붙인다.
  - 원문: "Quicksort analysis summary (for distinct keys)."
  - 출처: [COS 226 Lecture 2.3 Quicksort (Sedgewick & Wayne, Algorithms 4/e 공식 슬라이드), Spring 2026](https://www.cs.princeton.edu/courses/archive/spring26/cos226/lectures/23Quicksort.pdf)
- **102행 조건 빠짐**: | **최악** | O(n²) | 정렬된 배열 + 첫/끝 피벗 |
  - 조건을 '피벗이 매번 최솟값·최댓값 쪽으로 쏠릴 때'로 쓰고 정렬된 배열 + 첫/끝 피벗은 대표 예로 둔다.
  - 원문: "pivot is always smallest/largest"
  - 출처: [COS 226 Lecture 2.3 Quicksort (Sedgewick & Wayne, Algorithms 4/e 공식 슬라이드), Spring 2026](https://www.cs.princeton.edu/courses/archive/spring26/cos226/lectures/23Quicksort.pdf)
- **226행 틀림**: 기준은 구현마다 달라 libstdc++는 16개 미만이다
  - _S_threshold가 16이고 16개를 넘을 때만 분할을 계속하므로 '16개 이하'로 고친다.
  - 원문: "while (__last - __first > int(_S_threshold))"
  - 출처: [libstdc++ bits/stl_algo.h](https://raw.githubusercontent.com/gcc-mirror/gcc/master/libstdc++-v3/include/bits/stl_algo.h)

## 빠진 개념

- 없음

## 근거를 찾지 못한 곳

- 43행: pivot이 맨 앞에 있을 때는 **high를 먼저** 움직여야 한다
- 218행: 디스크 기반 **외부 정렬**도 합병 정렬이 표준이다

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] 이 결과는 값이 대체로 서로 다를 때의 것이며, §4처럼 같은 값을 지나치는 분할은 중복이 많으면 무작위 피벗이어도 O(n²) (https://www.cs.princeton.edu/courses/archive/spring26/cos226/lectures/23Quicksort.pdf (처방의 출처. 본문은 읽지 못했고, 서로 다른 키 조건은 웹 검색의 Princeton 슬라이드 요약으로 확인. 중복 시 O(n²)은 §4 코드 동작에 근거))
  - 원문: "The expected number of compares performed by randomized quicksort on an array of distinct keys is ∼ 2n ln n (p18) / Bad. Scan past equal keys. [ Θ(n2) compares when all keys equal ] (p37)" (문서에서 글자로 확인하지 못함)
- [supported] 두 구간의 크기가 다를 수 있음 (https://jeffe.cs.illinois.edu/teaching/algorithms/book/01-recursion.pdf (처방의 출처. 직접 열지 않았고, 중앙값 피벗이면 거의 반으로 나뉜다는 노트 §5와의 일관성으로 수정))
  - 원문: "If we could somehow always magically choose the pivot to be the median element of the array A, we would have r = ⌈n/2⌉, the two subproblems would be as close to the same size as possible" (문서에서 글자로 확인하지 못함)
- [supported] 피벗이 매번 최솟값·최댓값 쪽으로 쏠림 (예: 정렬된 배열 + 첫/끝 피벗) (https://www.cs.princeton.edu/courses/archive/spring26/cos226/lectures/23Quicksort.pdf (처방의 출처. 본문은 읽지 못함))
  - 원문: "Worst case. Number of compares is ∼ ½ n². pivot is always smallest/largest" (문서에서 글자로 확인하지 못함)
- [supported] 16개 이하 (https://raw.githubusercontent.com/gcc-mirror/gcc/master/libstdc++-v3/include/bits/stl_algo.h)
  - 원문: "enum { _S_threshold = 16 }; / while (__last - __first > int(_S_threshold))"
- [supported] 분할 전에 구간에서 무작위로 고른 원소를 맨 앞과 교환하면 §4의 partition을 그대로 쓸 수 있다 (노트 §9의 퀵 셀렉트 코드가 같은 방식을 씀 (외부 출처 확인 없음))
  - 원문: "RandPartition(A, p, r) i=Random(p, r) Exchange A[r] and A[i] RETURN Partition(A, p, r)" (문서에서 글자로 확인하지 못함)
- [supported] 분할 비용은 구간 길이에 비례하고, 같은 깊이의 구간 길이 합은 n 이하라서 한 줄의 비용은 O(n) (§4 코드에서 따라 나오는 설명 (외부 출처 확인 없음))
  - 원문: "the sum of values on any level is at most n—deeper levels might be missing some nodes" (문서에서 글자로 확인하지 못함)
