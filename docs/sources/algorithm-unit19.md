# 출처 기록: algorithm/unit19

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `a29c838b7fbb`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 22 · 조건 빠짐 5 · 근거 못 찾음 1 · 빠진 개념 3 · 그림 오류 0 · 흐름 3 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 표준 | [Java Language Specification 15.18.2](https://docs.oracle.com/javase/specs/jls/se21/html/jls-15.html) (Java SE 21) | 89행 |
| 표준 | [C++ Working Draft [expr.pre]](https://eel.is/c++draft/expr.pre) (작업 초안) | 87행 |
| 공식 | [bisect — Array bisection algorithm](https://docs.python.org/3/library/bisect.html) (Python 3.15) | 125행, 171행, 234행 |
| 공식 | [CPython Lib/bisect.py](https://raw.githubusercontent.com/python/cpython/main/Lib/bisect.py) (main) | 85행, 86행, 96행 |
| 공식 | [java.util.Arrays](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/Arrays.html) (Java SE 21) | 125행, 226행 |
| 공식 | [java.util.Collections](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/Collections.html) (Java SE 21) | 9행 |
| 공식 | [OpenJDK Arrays.java](https://raw.githubusercontent.com/openjdk/jdk/master/src/java.base/share/classes/java/util/Arrays.java) (master) | 직접 근거 아님 |
| 공식 | [Built-in Types](https://docs.python.org/3/library/stdtypes.html) (Python 3) | 89행 |
| 공식 | [백준 1920 수 찾기](https://www.acmicpc.net/problem/1920) (2027-01-02 열람) | 225행 |
| 교재 | [Algorithms 4판 공식 슬라이드 1.4 Analysis of Algorithms (Sedgewick, Wayne)](https://www.cs.princeton.edu/courses/archive/fall15/cos226/lectures/14AnalysisOfAlgorithms.pdf) (Fall 2015) | 3행, 11행, 22행, 23행, 49행, 77행, 89행, 95행, 133행, 139행 |
| 교재 | [Algorithms 4판 공식 슬라이드 3.1 Elementary Symbol Tables](https://www.cs.princeton.edu/courses/archive/fall15/cos226/lectures/31ElementarySymbolTables.pdf) (Fall 2015) | 25행, 168행 |
| 교재 | [Algorithms (Jeff Erickson) 1장 Recursion](https://jeffe.cs.illinois.edu/teaching/algorithms/book/01-recursion.pdf) (저자 공개판) | 219행 |
| 교재 | [Open Data Structures 5.1 ChainedHashTable](https://opendatastructures.org/ods-java/5_1_ChainedHashTable_Hashin.html) (Java판) | 166행 |
| 교재 | [Open Data Structures 1.2 Interfaces](https://opendatastructures.org/ods-java/1_2_Interfaces.html) (Java판) | 직접 근거 아님 |
| 교재 | [Algorithms 4판 공식 사이트 1.4](https://algs4.cs.princeton.edu/14analysis/) | 직접 근거 아님 (열지 못함) |

## 고칠 곳

- **9행 조건 빠짐**: **오름차순(또는 내림차순)으로 정렬**되어 있어야만 동작한다
  - 이 노트의 비교 표와 코드는 오름차순 기준이며, 내림차순이면 `<`와 `>`의 이동 방향을 반대로 바꿔야 한다고 덧붙인다.
  - 원문: "The list must be sorted into ascending order according to the natural ordering of its elements (as by the sort(List) method) prior to making this call. If it is not sorted, the results are undefined."
  - 출처: [java.util.Collections](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/Collections.html)
- **85행 조건 빠짐**: 원소 1개 남은 구간을 검사하지 못함
  - 이 실수 표는 폐구간 `[left, right]` 구현에만 해당한다고 표 앞에 밝힌다. 반개구간에서는 `left < right`가 올바른 조건이다.
  - 원문: "while lo < hi:"
  - 출처: [CPython Lib/bisect.py](https://raw.githubusercontent.com/python/cpython/main/Lib/bisect.py)
- **86행 조건 빠짐**: 범위가 줄지 않아 **무한 루프** 발생 가능
  - `right = mid`가 실수인 것은 폐구간일 때이고, 반개구간에서는 `right = mid`가 올바른 갱신이라고 조건을 붙인다.
  - 원문: "hi = mid"
  - 출처: [CPython Lib/bisect.py](https://raw.githubusercontent.com/python/cpython/main/Lib/bisect.py)
- **87행 조건 빠짐**: `left + right`가 int 최댓값(2³¹ − 1)을 넘으면 음수가 됨
  - 음수가 되는 것은 Java의 동작이고, C++에서 부호 있는 정수의 오버플로는 정의되지 않은 동작이라고 구분한다.
  - 원문: "The behavior of evaluating an arithmetic expression is undefined"
  - 출처: [C++ Working Draft [expr.pre]](https://eel.is/c++draft/expr.pre)
- **225행 조건 빠짐**: 정렬된 배열에서 특정 수 찾기 (백준 1920 「수 찾기」 유형)
  - 백준 1920은 입력이 정렬되어 있다는 보장이 없으므로 먼저 정렬한 뒤 이진 탐색해야 한다고 덧붙인다.
  - 원문: "다음 줄에는 N개의 정수 A[1], A[2], …, A[N]이 주어진다."
  - 출처: [백준 1920 수 찾기](https://www.acmicpc.net/problem/1920)

## 빠진 개념

- **임의 접근이 필요한 이유 (연결 리스트에서는 이득이 줄어든다)**: 전제 조건에 정렬만 있어 '정렬된 연결 리스트에도 쓸 수 있나'라는 바로 이어지는 질문에 답이 없다. mid를 O(1)에 읽을 수 있어야 전체가 O(log n)이 된다.
  - 원문: "If the specified list does not implement the RandomAccess interface and is large, this method will do an iterator-based binary search that performs O(n) link traversals and O(log n) element comparisons."
  - 출처: [java.util.Collections](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/Collections.html)
- **반복문 불변식 (target이 있다면 항상 현재 범위 안에 있다)**: 범위가 비었을 때 값이 없다고 결론 내릴 수 있는 근거이고, 4절의 경계 규칙을 외우지 않고 이해하게 해 준다.
  - 원문: "Invariant. If key appears in array a[], then a[lo] ≤ key ≤ a[hi]."
  - 출처: [Algorithms 4판 공식 슬라이드 1.4 Analysis of Algorithms (Sedgewick, Wayne)](https://www.cs.princeton.edu/courses/archive/fall15/cos226/lectures/14AnalysisOfAlgorithms.pdf)
- **표준 라이브러리에서 값이 없을 때의 반환값**: 9절은 함수 이름만 소개한다. bisect_left는 위치만 주므로 `i != len(a) and a[i] == x`를 확인해야 하고, Java는 -1이 아닌 음수를 돌려줄 수 있어 직접 만든 함수와 다르다.
  - 원문: "Note that this guarantees that the return value will be >= 0 if and only if the key is found."
  - 출처: [java.util.Arrays](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/Arrays.html)

## 근거를 찾지 못한 곳

- 219행: 중복이 없으면 O(log n)이다

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] 폐구간 구현에 섞었을 때의 실수이며, 반개구간에서는 `left < right`가 올바르다 (https://raw.githubusercontent.com/python/cpython/main/Lib/bisect.py)
  - 원문: "hi = len(a) / while lo < hi: (bisect.py)" (문서에서 글자로 확인하지 못함)
- [supported] 폐구간일 때의 실수이며, 반개구간에서는 `right = mid`가 올바른 갱신이다 (https://raw.githubusercontent.com/python/cpython/main/Lib/bisect.py)
  - 원문: "while lo < hi: ... else: hi = mid (bisect.py)" (문서에서 글자로 확인하지 못함)
- [not_supported] 비교 표와 코드는 오름차순 기준이며, 내림차순이면 이동 방향을 반대로 바꿔야 한다 (https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/Collections.html)
  - 원문: "The list must be sorted into ascending order according to the specified comparator ... prior to making this call."
- [supported] Java에서는 합이 음수가 되고, C++에서는 부호 있는 정수 오버플로가 정의되지 않은 동작이다 (https://eel.is/c++draft/expr.pre , https://docs.oracle.com/javase/specs/jls/se21/html/jls-15.html#jls-15.18.2)
  - 원문: "If overflow occurs, then the sign of the result is not the same as the sign of the mathematical sum of the two operand values. (JLS 15.18.2)" (문서에서 글자로 확인하지 못함)
- [supported] 1920은 입력 정렬이 보장되지 않으므로 먼저 정렬한다 (https://www.acmicpc.net/problem/1920)
  - 원문: "다음 줄에는 N개의 정수 A[1], A[2], …, A[N]이 주어진다. / 예제 입력: 4 1 5 2 3" (문서에서 글자로 확인하지 못함)
- [supported] 정렬된 연결 리스트에서는 비교는 O(log n)번이지만 링크 이동이 O(n)이다 (https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/Collections.html)
  - 원문: "this method will do an iterator-based binary search that performs O(n) link traversals and O(log n) element comparisons."
- [supported] 반복문 불변식: 목표 값이 배열에 있다면 항상 현재 범위 안에 있다 (https://www.cs.princeton.edu/courses/archive/fall15/cos226/lectures/14AnalysisOfAlgorithms.pdf (본문 추출 실패, 확인하지 못함. 알고리즘 논리에 근거))
  - 원문: "Invariant. If key appears in array a[], then a[lo] ≤ key ≤ a[hi]."
- [supported] bisect_left는 위치만 주므로 `idx != len(arr) and arr[idx] == x`를 확인해야 한다 (https://docs.python.org/3/library/bisect.html)
  - 원문: "i = bisect_left(a, x) / if i != len(a) and a[i] == x: return i"
- [supported] Java Arrays.binarySearch()는 값이 없으면 `-(삽입 위치) - 1`을 반환한다 (https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/Arrays.html)
  - 원문: "index of the search key, if it is contained in the array; otherwise, (-(insertion point) - 1)."
