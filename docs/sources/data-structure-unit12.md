# 출처 기록: data-structure/unit12

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `e46c6a90aecd`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 32 · 조건 빠짐 4 · 과장 2 · 근거 못 찾음 1 · 빠진 개념 2 · 그림 오류 0 · 흐름 3 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 공식 | [Python 표준 라이브러리: sys](https://docs.python.org/3/library/sys.html) (Python 3 현재 문서) | 113행 |
| 공식 | [CPython 소스: pycore_ceval.h](https://raw.githubusercontent.com/python/cpython/3.14/Include/internal/pycore_ceval.h) (3.14 브랜치) | 113행 |
| 교재 | [Kleinberg–Tardos Algorithm Design 공식 강의 슬라이드: Union–Find (Kevin Wayne)](https://www.cs.princeton.edu/~wayne/kleinberg-tardos/pdf/UnionFind.pdf) (현재 게시본) | 11행, 12행, 19행, 25행, 28행, 31행, 40행, 55행, 71행, 73행, 81행, 85행, 111행, 116행, 122행, 126행, 128행, 150행, 156행, 161행, 163행, 199행, 200행, 201행, 204행, 208행, 209행, 214행, 215행 |
| 교재 | [Sedgewick–Wayne Algorithms 1.5 Union–Find 슬라이드 (Princeton COS 226)](https://www.cs.princeton.edu/courses/archive/spring24/cos226/lectures/15UnionFind.pdf) (Spring 2024) | 18행, 14행, 75행 |
| 교재 | [Kleinberg–Tardos 공식 강의 슬라이드: Greedy Algorithms II](https://www.cs.princeton.edu/~wayne/kleinberg-tardos/pdf/04GreedyAlgorithmsII.pdf) (2020-02-25) | 222행, 223행 |
| 교재 | [Tarjan, Westbrook: Amortized Analysis of Algorithms for Set Union with Backtracking (TR-103-87)](https://www.cs.princeton.edu/research/techreps/631) (1987 기술 보고서) | 237행 |
| 교재 | [Jeff Erickson, Algorithms Lecture 11: Disjoint Sets](https://jeffe.cs.illinois.edu/teaching/algorithms/notes/11-unionfind.pdf) (Fa'13 (2018 저작권 표기)) | 161행 |
| 교재 | [Algorithms 4판 공식 사이트 1.5절](https://algs4.cs.princeton.edu/15uf/) | 직접 근거 아님 (열지 못함) |

## 고칠 곳

- **18행 조건 빠짐**: 한쪽 집합 원소의 번호를 모두 수정 (원소 수만큼)
  - `group[x]` 배열만 있으면 바꿀 원소를 찾으려고 배열 전체를 훑어야 하므로 Union이 O(n)이고, 집합별 원소 목록을 따로 둘 때만 원소 수만큼이라고 고친다.
  - 원문: "change all array entries whose value is leader[p] to leader[q] ( ≥ n array accesses)"
  - 출처: [Sedgewick–Wayne Algorithms 1.5 Union–Find 슬라이드 (Princeton COS 226)](https://www.cs.princeton.edu/courses/archive/spring24/cos226/lectures/15UnionFind.pdf)
- **85행 과장**: 바뀌는 노드는 **경로 위(1, 2, 3)** 뿐이다
  - 그림에서 3의 부모는 압축 전부터 루트 4이므로, 부모 값이 실제로 바뀌는 것은 1과 2이고 3은 이미 루트를 가리키고 있었다고 고친다.
- **111행 조건 빠짐**: **루트를 먼저 찾은 뒤** 갱신해야 한다 (한 패스로는 불가)
  - 모든 노드를 루트에 직접 연결하는 완전한 경로 압축일 때만 두 패스가 필요하고, 부모를 조부모로 바꾸는 경로 분할·절반은 한 패스로 같은 점근 복잡도를 낸다고 조건을 붙인다.
  - 원문: "show that two one-pass methods proposed by van Leeuwen and van der Weide are asymptotically optimal"
  - 출처: [Kleinberg–Tardos Algorithm Design 공식 강의 슬라이드: Union–Find (Kevin Wayne)](https://www.cs.princeton.edu/~wayne/kleinberg-tardos/pdf/UnionFind.pdf)
- **161행 조건 빠짐**: 크기·랭크와 경로 압축을 함께 쓰면 연산 m번의 총 시간이 Θ(m·α(n))이다
  - m은 초기화(MAKE-SET) n번까지 포함한 연산 수(m ≥ n)이고, Θ는 최악의 경우 총합이라는 조건을 한 번 밝힌다.
  - 원문: "link-by-size with path compression performs any intermixed sequence of m ≥ n MAKE-SET, UNION, and FIND operations on a set of n elements in O(m α(m, n)) time"
  - 출처: [Kleinberg–Tardos Algorithm Design 공식 강의 슬라이드: Union–Find (Kevin Wayne)](https://www.cs.princeton.edu/~wayne/kleinberg-tardos/pdf/UnionFind.pdf)
- **204행 조건 빠짐**: 물리 우주에 적을 수 있는 어떤 n에서도 **4 이하**이므로
  - 정확한 값은 α의 정의에 따라 조금 달라지므로 '현실적인 n에서는 5를 넘지 않는 아주 작은 값'처럼 단정을 낮춘다.
  - 원문: "One-parameter inverse Ackermann. α(n) = min { k : αk(n) ≤ 3 }. Ex. α(9876!) = 5."
  - 출처: [Kleinberg–Tardos Algorithm Design 공식 강의 슬라이드: Union–Find (Kevin Wayne)](https://www.cs.princeton.edu/~wayne/kleinberg-tardos/pdf/UnionFind.pdf)
- **237행 과장**: 한 번 합쳐진 집합은 되돌릴 수 없다
  - 기본 유니온-파인드는 분리를 지원하지 않지만, 변경 기록을 남겨 가장 최근 Union부터 차례로 취소하는 변형은 있고 임의의 Union을 골라 되돌리지는 못한다고 고친다.
  - 원문: "an extra operation, called deunion, can undo the most recently performed union operation not yet undone."
  - 출처: [Tarjan, Westbrook: Amortized Analysis of Algorithms for Set Union with Backtracking (TR-103-87)](https://www.cs.princeton.edu/research/techreps/631)

## 빠진 개념

- **경로 압축만 쓸 때의 전체 연산 비용 (m번에 O(m log n))**: 7절 표에서 경로 압축만 쓰는 행은 첫 Find가 O(n)일 수 있다는 말뿐이라 총비용을 알 수 없다. 가장 짧은 코드인 이 방식이 실제로 충분히 빠른지가 선택 기준에서 바로 이어지는 질문이다.
  - 원문: "structure, path compression with naïve linking performs any intermixed sequence of m ≥ n MAKE-SET, UNION, and FIND operations on a set of n elements in O(m log n) time."
  - 출처: [Kleinberg–Tardos Algorithm Design 공식 강의 슬라이드: Union–Find (Kevin Wayne)](https://www.cs.princeton.edu/~wayne/kleinberg-tardos/pdf/UnionFind.pdf)
- **랭크 방식에서도 높이가 log₂ n 이하인 이유**: 6절의 증명은 '크기가 최소 두 배'를 근거로 하는데, 랭크 방식에서는 원소가 더 적은 트리가 루트가 될 수도 있어 이 논리가 그대로 통하지 않는다. 랭크 k인 루트는 랭크 k-1인 루트 둘을 합쳐야만 생기므로 원소가 2^k개 이상이라는 설명이 필요하다.
  - 원문: "Pf. A node of rank k is created only by linking two roots of rank k – 1."
  - 출처: [Kleinberg–Tardos Algorithm Design 공식 강의 슬라이드: Union–Find (Kevin Wayne)](https://www.cs.princeton.edu/~wayne/kleinberg-tardos/pdf/UnionFind.pdf)

## 근거를 찾지 못한 곳

- 163행: `parent[x]`가 **음수이면 루트**, 그 **절댓값을 집합 크기**로 쓰는 방식도 있다

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] group[x] 배열만 있으면 배열 전체를 훑어야 해서 O(n). 집합별 원소 목록을 따로 둘 때만 바꿀 원소만 고침 (https://www.cs.princeton.edu/courses/archive/spring24/cos226/lectures/15UnionFind.pdf (처방의 인용문 기준. 직접 본문은 읽지 못함))
  - 원문: "Change all array entries whose value is leader[p] to leader[q]. / for (int i = 0; i < leader.length; i++) ... ( ≥ n array accesses)"
- [supported] 루트에 직접 잇는 완전한 압축은 두 번 훑음. 경로 분할·절반은 한 번만 훑고 최악의 경우 점근 복잡도가 같음 (https://en.wikipedia.org/wiki/Disjoint-set_data_structure)
  - 원문: "The constant memory implementation walks from the query node to the root twice, once to find the root and once to update pointers / one-pass Find algorithms that retain the same worst-case complexity"
- [supported] 기본형은 분리를 지원하지 않음. 가장 최근 Union부터 취소하는 deunion 변형은 있으나 임의의 Union은 되돌리지 못함 (https://www.cs.princeton.edu/research/techreps/631)
  - 원문: "once two sets have been merged, the standard structure does not provide an efficient way to undo the merge." (문서에서 글자로 확인하지 못함)
- [supported] 1, 2, 3이 모두 루트를 직접 가리키지만 부모 값이 실제로 바뀌는 것은 1과 2이고, 3은 이미 4를 가리키고 있었음 (tools/diagram/src/data-structure/unit12/path-compression.svg의 압축 전 그림)
  - 원문: "경로 위 1, 2, 3이 루트 4를 직접 가리킨다" (문서에서 글자로 확인하지 못함)
- [supported] m은 초기화 n번을 포함한 연산 수(m ≥ n)이고, Θ는 최악의 경우 총합 (https://en.wikipedia.org/wiki/Disjoint-set_data_structure)
  - 원문: "reduces the running time for m operations of any type, up to n of which are MakeSet operations"
- [supported] 정의에 따라 값이 조금 다르며 현실적인 n에서는 5를 넘지 않는 아주 작은 값 (https://cp-algorithms.com/data_structures/disjoint_set_union.html (현실적인 n에서 4 이하라고 설명). 정의별 차이는 처방의 Kleinberg-Tardos 인용 기준)
  - 원문: "doesn't exceed $4$ for all reasonable $n$"
- [supported] 경로 압축만 쓰면 연산 m번의 합계는 O(m log n) (https://en.wikipedia.org/wiki/Disjoint-set_data_structure (Θ(n + f·(1 + log_{2+f/n} n)) 상한에서 따름))
  - 원문: "If an implementation uses path compression alone, then a sequence of n MakeSet operations"
- [supported] 랭크 k인 루트의 트리에는 원소가 2^k개 이상이며, 그래서 랭크와 높이는 log₂ n 이하 (https://en.wikipedia.org/wiki/Disjoint-set_data_structure)
  - 원문: "A node u which is root of a subtree with rank r has at least 2^r nodes. / every node has rank ⌊log n⌋ or less."
- [supported] 경로 분할·경로 절반은 한 패스이고 최악의 경우 점근 복잡도가 경로 압축과 같음 (https://en.wikipedia.org/wiki/Disjoint-set_data_structure)
  - 원문: "one-pass Find algorithms that retain the same worst-case complexity"
- [supported] deunion은 아직 취소하지 않은 가장 최근 Union을 되돌림 (https://www.cs.princeton.edu/research/techreps/631)
  - 원문: "Amortized Analysis of Algorithms for Set Union with Backtracking"
