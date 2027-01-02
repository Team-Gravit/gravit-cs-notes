# 출처 기록: algorithm/unit05

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `71eb0c6d0b47`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 45 · 틀림 1 · 과장 2 · 근거 못 찾음 5 · 빠진 개념 0 · 그림 오류 0 · 흐름 3 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 공식 | [NIST DADS: bubble sort](https://xlinux.nist.gov/dads/HTML/bubblesort.html) (현재 웹판) | 3행, 13행, 23행, 32행, 99행, 115행, 131행, 150행, 151행, 186행, 187행, 195행 |
| 공식 | [NIST DADS: bidirectional bubble sort](https://xlinux.nist.gov/dads/HTML/bidirectionalBubbleSort.html) (현재 웹판) | 159행, 163행, 169행, 178행 |
| 교재 | [OpenDSA: Bubble Sort](https://opendsax.cs.vt.edu/ODSA/RST/en/Sorting/BubbleSort.rst) (현재 웹판) | 12행, 24행, 31행, 53행, 54행, 55행, 56행, 59행, 92행, 98행, 101행, 105행, 149행 |
| 교재 | [OpenDSA: The Cost of Exchange Sorting](https://opendsax.cs.vt.edu/ODSA/RST/en/Sorting/ExchangeSort.rst) (현재 웹판) | 65행, 82행, 93행, 107행, 153행 |
| 교재 | [OpenDSA: Insertion Sort](https://opendsax.cs.vt.edu/ODSA/RST/en/Sorting/InsertionSort.rst) (현재 웹판) | 201행 |
| 교재 | [OpenDSA: Mergesort](https://opendsax.cs.vt.edu/ODSA/RST/en/Sorting/Mergesort.rst) (현재 웹판) | 84행 |
| 교재 | [OpenDSA: Quicksort](https://opendsax.cs.vt.edu/ODSA/RST/en/Sorting/Quicksort.rst) (현재 웹판) | 84행, 199행 |
| 교재 | [algs4 공식 소스: Insertion.java, Selection.java, Merge.java](https://raw.githubusercontent.com/kevin-wayne/algs4/master/src/main/java/edu/princeton/cs/algs4/Insertion.java) (master) | 67행, 82행, 80행, 94행, 196행, 197행, 198행 |
| 교재 | [Incerpi & Sedgewick, Practical Variations of Shellsort (1987)](https://sedgewick.io/wp-content/themes/sedgewick/papers/1987Practical.pdf) (Information Processing Letters 26(1), 1987) | 15행, 169행, 173행 |
| 교재 | [Algorithms 4th ed: Elementary Sorts](https://algs4.cs.princeton.edu/21elementary/) (4판) | 직접 근거 아님 (열지 못함) |

## 고칠 곳

- **84행 과장**: 이 한계를 넘으려면 멀리 떨어진 원소를 교환해 역전을 한 번에 여러 개 없애야 한다
  - 합병 정렬처럼 교환 없이 다른 배열로 옮겨 담는 방법도 있으므로 '원소를 한 번에 여러 칸 옮겨 역전을 여러 개 없애야 한다'로 바꾸고, 퀵 정렬의 먼 교환은 그 예로 둔다.
  - 원문: "This smaller value is removed from its sublist and placed into the output list."
  - 출처: [OpenDSA: Mergesort](https://opendsax.cs.vt.edu/ODSA/RST/en/Sorting/Mergesort.rst)
- **169행 틀림**: 패스마다 양쪽 끝이 확정되므로 범위가 양쪽에서 줄어든다
  - 한 패스는 한쪽 끝만 확정하고 오른쪽·왼쪽 한 쌍(논문의 1-shake)이 양쪽 끝을 확정하므로 '오른쪽·왼쪽 패스 한 쌍마다 양쪽 끝이 한 칸씩 확정된다'로 고친다.
  - 원문: "a l-shake puts two elements in place"
  - 출처: [Incerpi & Sedgewick, Practical Variations of Shellsort (1987)](https://sedgewick.io/wp-content/themes/sedgewick/papers/1987Practical.pdf)
- **178행 과장**: 비교 횟수에서 상수배 이득을 볼 뿐이다
  - 최악 기준이라는 조건을 붙이고, 7절처럼 가장 작은 값만 맨 뒤에 있는 입력은 조기 종료를 쓸 때 버블 정렬이 n−1패스로 O(n²), 칵테일은 몇 패스로 O(n)이라 차이가 상수배를 넘는다고 적는다.
  - 원문: "Complexity is O(n2) for arbitrary data, but approaches O(n) if the list is nearly in order at the beginning."
  - 출처: [NIST DADS: bidirectional bubble sort](https://xlinux.nist.gov/dads/HTML/bidirectionalBubbleSort.html)

## 빠진 개념

- 없음

## 근거를 찾지 못한 곳

- 3행: 큰 값이 물거품처럼 뒤로 떠오르는 모습에서 이름이 붙었다
- 131행: 다음 패스의 상한을 이 위치로 잡는다
- 151행: | 마지막 교환 위치 | 8 | 마지막 교환 뒤쪽 전체 확정 |
- 178행: 상수배 이득을 볼 뿐이다. 안정 정렬이다
- 199행: | **퀵** (unit09) | O(n log n) / O(n²) | 불안정 |

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] 최악 기준으로는 상수배 이득이다. [2, 3, …, n, 1]처럼 가장 작은 값만 맨 뒤에 있으면, 조기 종료를 쓸 때 버블 정렬은 O(n²), 칵테일 셰이커 정렬은 O(n)이라 차이가 상수배를 넘는다 (https://xlinux.nist.gov/dads/HTML/bidirectionalBubbleSort.html)
  - 원문: "NIST DADS: "Complexity is O(n2) for arbitrary data, but approaches O(n) if the list is nearly in order at the beginning." / Wikipedia Bubble sort: "If the smallest element is at the end of the list, it will take n−1 passes to move it to the beginning." / Wikipedia Cocktail shaker sort: "Typically cocktail sort is less than two times faster than bubble sort."" (문서에서 글자로 확인하지 못함)
- [not_supported] 원소를 한 번에 여러 칸 옮겨 역전을 여러 개 없애야 한다. 퀵 정렬의 먼 교환이 그 예이고, 합병 정렬처럼 교환 없이 다른 배열로 옮겨 담는 방법도 있다 (https://opendsax.cs.vt.edu/ODSA/RST/en/Sorting/Mergesort.rst)
  - 원문: "OpenDSA ExchangeSort: "The crucial bottleneck is that only adjacent records are compared and swapped." / OpenDSA Mergesort: "This smaller value is removed from its sublist and placed into the output list."" (문서에서 글자로 확인하지 못함)
- [supported] 한 패스는 한쪽 끝만 확정하고, 오른쪽·왼쪽 패스 한 쌍마다 양쪽 끝이 한 칸씩 확정된다 (https://sedgewick.io/wp-content/themes/sedgewick/papers/1987Practical.pdf (처방이 제시한 출처. PDF 본문 텍스트는 읽지 못했고, 패스 동작을 따라가 확인함))
  - 원문: ""The up-shake puts the largest element in place while a down-shake moves the smallest element into position." / "a l-shake puts two elements in place"" (문서에서 글자로 확인하지 못함)
- [supported] [2, 3, …, n, 1]에서 조기 종료를 쓰면 버블 정렬은 n−1번의 패스가 필요해 O(n²), 칵테일 셰이커 정렬은 몇 번의 패스로 끝나 O(n) (패스 동작을 따라가 확인함. 거의 정렬된 입력에서 O(n)에 가까워진다는 설명은 https://xlinux.nist.gov/dads/HTML/bidirectionalBubbleSort.html)
  - 원문: "Wikipedia Bubble sort: "If the smallest element is at the end of the list, it will take n−1 passes to move it to the beginning." / Wikipedia Cocktail shaker sort: "which would only need to go through one pass of cocktail sort to become sorted", "However one cocktail sort pass should be counted as two bubble sort passes."" (문서에서 글자로 확인하지 못함)
- [supported] 마지막 교환 직후 a[last+1]은 그 앞까지의 최댓값이고 뒤쪽은 그 값 이상으로 정렬되어 있어, last 뒤쪽이 확정 구간이다 (노트의 안쪽 반복문 불변식과 코드에서 도출함 (외부 출처 없음))
  - 원문: "Wikipedia Bubble sort: "In particular, after every pass, all elements after the last swap are sorted, and do not need to be checked again."" (문서에서 글자로 확인하지 못함)
- [supported] 안정 정렬은 값이 같은 원소의 원래 순서가 정렬 뒤에도 유지되는 정렬이다 (널리 알려진 정의 (따로 조회하지 않음))
  - 원문: "NIST DADS stable: "An algorithm where the relative order upon input of items with equal keys is always preserved in the output."" (문서에서 글자로 확인하지 못함)
