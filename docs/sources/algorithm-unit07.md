# 출처 기록: algorithm/unit07

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `9cde6a1977b2`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 30 · 조건 빠짐 3 · 과장 1 · 근거 못 찾음 3 · 빠진 개념 1 · 그림 오류 2 · 흐름 2 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 표준 | [Java Language Specification 10.4 Array Access](https://docs.oracle.com/javase/specs/jls/se21/html/jls-10.html) (Java SE 21) | 103행 |
| 공식 | [CPython Objects/listsort.txt](https://raw.githubusercontent.com/python/cpython/main/Objects/listsort.txt) (main) | 116행 |
| 공식 | [OpenJDK DualPivotQuicksort.java](https://raw.githubusercontent.com/openjdk/jdk/master/src/java.base/share/classes/java/util/DualPivotQuicksort.java) (master) | 167행 |
| 공식 | [PostgreSQL tuplesort.c](https://raw.githubusercontent.com/postgres/postgres/master/src/backend/utils/sort/tuplesort.c) (master) | 134행 |
| 공식 | [The Python Language Reference 6. Expressions](https://docs.python.org/3/reference/expressions.html) (3.x 현재판) | 103행 |
| 공식 | [Python Standard Library: Built-in Types](https://docs.python.org/3/library/stdtypes.html) (3.x 현재판) | 103행 |
| 공식 | [NIST DADS: on-line algorithm](https://xlinux.nist.gov/dads/HTML/online.html) | 직접 근거 아님 (열지 못함) |
| 교재 | [Algorithms 4/e 공식 슬라이드 2.1 Elementary Sorts (Princeton COS226 Spring 2013)](https://www.cs.princeton.edu/courses/archive/spr13/cos226/lectures/21ElementarySorts.pdf) (Spring 2013) | 3행, 13행, 14행, 84행, 87행, 89행, 92행, 149행 |
| 교재 | [Algorithms 4/e 공식 슬라이드 2.1 Elementary Sorts (Princeton COS226 Spring 2024)](https://www.cs.princeton.edu/courses/archive/spring24/cos226/lectures/21ElementarySorts.pdf) (2023-09-19 갱신) | 16행, 83행, 85행, 90행, 91행, 116행 |
| 교재 | [Elementary Sorts 슬라이드 (Princeton COS226 Spring 2004)](https://www.cs.princeton.edu/courses/archive/spr04/cos226/lectures/sort1.4up.pdf) (Spring 2004) | 27행, 35행, 38행, 105행, 107행, 114행 |
| 교재 | [Algorithms 4/e 공식 슬라이드 2.2 Mergesort](https://www.cs.princeton.edu/courses/archive/spr13/cos226/lectures/22Mergesort.pdf) (Spring 2013) | 11행, 12행, 102행, 113행, 163행, 164행 |
| 교재 | [Algorithms 4/e 공식 슬라이드 2.3 Quicksort](https://www.cs.princeton.edu/courses/archive/spr13/cos226/lectures/23Quicksort.pdf) (Spring 2013) | 165행, 167행 |
| 교재 | [Open Data Structures (Java) 3.2 DLList](https://opendatastructures.org/ods-java/3_2_DLList_Doubly_Linked_Li.html) (Java edition) | 140행 |
| 교재 | [Algorithms 4/e 공식 사이트 2.1 Elementary Sorts](https://algs4.cs.princeton.edu/21elementary/) | 직접 근거 아님 (열지 못함) |

## 고칠 곳

- **107행 조건 빠짐**: 대신 센티넬을 넣을 한 칸이 필요하다
  - 추가 한 칸은 별도 값을 넣을 때만 필요하고, 배열의 최솟값을 먼저 맨 앞으로 옮겨 센티넬로 쓰면 추가 칸이 없어도 된다고 고친다(옮기는 방식에 따라 안정성이 깨질 수 있음).
  - 원문: "put smallest element into position to act as "sentinel""
  - 출처: [Elementary Sorts 슬라이드 (Princeton COS226 Spring 2004)](https://www.cs.princeton.edu/courses/archive/spr04/cos226/lectures/sort1.4up.pdf)
- **134행 과장**: 병합·퀵 정렬은 전체 구간을 나누고 합치는 구조라 데이터가 다 모인 뒤에야 시작할 수 있다
  - 병합 정렬은 입력을 받으면서 정렬된 런을 미리 만들 수 있으므로, '시작할 수 없다'가 아니라 '전체가 정렬된 결과는 데이터가 다 모인 뒤에야 나온다'로 고치고 streaming-insert.png의 같은 문구도 맞춘다.
  - 원문: "If we do exceed workMem, we begin to emit tuples into sorted runs in temporary tapes."
  - 출처: [PostgreSQL tuplesort.c](https://raw.githubusercontent.com/postgres/postgres/master/src/backend/utils/sort/tuplesort.c)
- **140행 조건 빠짐**: 배열에서 비싼 **이동**이 연결 리스트에서는 링크 두 개를 바꾸는 **O(1)** 이 된다
  - 링크 두 개는 단일 연결 리스트에 노드를 끼울 때의 수이고, 이중 연결 리스트는 prev까지 네 개를 바꾸지만 여전히 O(1)이라고 조건을 단다.
  - 원문: "u.next.prev = u;"
  - 출처: [Open Data Structures (Java) 3.2 DLList](https://opendatastructures.org/ods-java/3_2_DLList_Doubly_Linked_Li.html)
- **164행 조건 빠짐**: | **병합 정렬** | O(n log n) 고정   | O (unit08) |
  - '기본 구현 기준'을 붙인다. 두 구간이 이미 순서대로면 병합을 건너뛰는 구현은 정렬된 입력에서 더 빠르다.
  - 원문: "Stop if already sorted. ・Is biggest item in first half ≤ smallest item in second half? ・Helps for partially-ordered arrays."
  - 출처: [Algorithms 4/e 공식 슬라이드 2.2 Mergesort](https://www.cs.princeton.edu/courses/archive/spr13/cos226/lectures/22Mergesort.pdf)
- **그림 algorithm/unit07/image4.png**: 2단계 설명 "22를 정렬된 [12, 22 25, 64]의 모든 원소와"는 "11을 정렬된 [12, 22, 25, 64]의 모든 원소와"로 바뀌어야 한다. 삽입할 값이 11이고, 22와 25 사이의 쉼표도 빠져 있다.
- **그림 algorithm/unit07/streaming-insert.png**: 배열 상태는 모두 맞다. 아래 문구 "병합·퀵 정렬: 전부 모인 뒤에야 시작"은 병합 정렬에 지나친 단정이므로 "전부 모인 뒤에야 전체 정렬 완성" 정도로 바뀌어야 한다.

## 빠진 개념

- **작은 구간의 기준 크기 예시**: 8절이 '작은 배열에서 빠르다', '작은 구간만'이라고 하지만 작다는 것이 어느 정도인지 바로 이어지는 질문에 답이 없다.
  - 원문: "Cutoff to insertion sort for ≈ 10 items."
  - 출처: [Algorithms 4/e 공식 슬라이드 2.3 Quicksort](https://www.cs.princeton.edu/courses/archive/spr13/cos226/lectures/23Quicksort.pdf)

## 근거를 찾지 못한 곳

- 14행: 앞에서부터 하나씩 처리하므로 값이 들어오는 대로 정렬할 수 있다
- 149행: 단순 구현은 매번 끝까지 탐색해 **O(n²)**
- 149행: 끝에서부터 거꾸로 탐색하면 1번 비교로 끝나 **O(n)**

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] 합병 정렬은 입력을 받으면서 정렬된 조각을 미리 만들 수 있지만, 합병·퀵 정렬 모두 전체가 정렬된 결과는 데이터가 다 모인 뒤에 나온다 (https://raw.githubusercontent.com/postgres/postgres/master/src/backend/utils/sort/tuplesort.c)
  - 원문: "If we do exceed workMem, we begin to emit tuples into sorted runs in temporary tapes. / After the end of the input is reached, we dump out remaining tuples in memory into"
- [supported] 별도 값을 넣을 때만 한 칸이 필요하고, 배열의 최솟값을 맨 앞으로 옮겨 쓰면 필요 없다(옮기는 방식에 따라 안정성이 깨질 수 있음). 센티넬 조건도 '모든 key보다 작은'에서 '크지 않은'으로 맞춤 (https://www.cs.princeton.edu/courses/archive/spr04/cos226/lectures/sort1.4up.pdf)
  - 원문: "put smallest element into position to act as "sentinel" / with sentinel, no need to worry about end of array"
- [overstated] 단일 연결 리스트는 두 개, 이중 연결 리스트는 prev까지 네 개(끝에 넣을 때는 더 적음)이며 둘 다 O(1) (https://opendatastructures.org/ods-java/3_2_DLList_Doubly_Linked_Li.html)
  - 원문: "u.prev = w.prev; u.next = w; u.next.prev = u; u.prev.next = u;"
- [supported] 기본 구현 기준. 두 구간이 이미 순서대로면 병합을 건너뛰는 구현은 정렬된 입력에서 더 빠름 (https://www.cs.princeton.edu/courses/archive/spr13/cos226/lectures/22Mergesort.pdf)
  - 원문: "Stop if already sorted. Is biggest item in first half ≤ smallest item in second half? Helps for partially-ordered arrays."
- [supported] 작은 구간의 기준 크기 예: Princeton 알고리즘 강의는 퀵 정렬에서 10개 안팎을 삽입 정렬 전환 기준으로 듦 (검색 요약으로 확인) (https://www.cs.princeton.edu/courses/archive/spring18/cos226/lectures/23Quicksort.pdf)
  - 원문: "Cutoff to insertion sort for ≈ 10 items."
- [supported] 이진 삽입 정렬은 key보다 큰 첫 위치(upper bound)에 넣어야 안정적 (unit20 참조) (https://www.cs.princeton.edu/courses/archive/spring24/cos226/lectures/21ElementarySorts.pdf)
  - 원문: "binary search for first key > K"
- [supported] 정렬 과정 5단계: 작거나 같은 원소가 끝까지 없으면 맨 앞에 삽입 (노트의 구현 코드(j = -1이면 arr[0]에 삽입))
  - 원문: "while j >= 0 and arr[j] > key: ... arr[j + 1] = key" (문서에서 글자로 확인하지 못함)
