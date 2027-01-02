# 출처 기록: algorithm/unit03

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `da72bc286bc5`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 40 · 틀림 1 · 조건 빠짐 2 · 과장 3 · 근거 못 찾음 1 · 빠진 개념 3 · 그림 오류 0 · 흐름 3 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 공식 | [Python 3 documentation: itertools](https://docs.python.org/3/library/itertools.html) (Python 3 현재판) | 28행, 29행, 30행, 33행, 35행, 76행, 81행, 82행, 83행, 150행, 154행, 211행 |
| 공식 | [Python 3 documentation: Built-in Types](https://docs.python.org/3/library/stdtypes.html) (Python 3 현재판) | 109행, 139행 |
| 공식 | [NIST Dictionary of Algorithms and Data Structures: brute force](https://xlinux.nist.gov/dads/HTML/bruteforce.html) (2013-12-02 수정) | 18행 |
| 공식 | [The Java Tutorials: Primitive Data Types](https://docs.oracle.com/javase/tutorial/java/nutsandbolts/datatypes.html) (JDK 8 기준 튜토리얼) | 139행 |
| 공식 | [Python 3 documentation: random](https://docs.python.org/3/library/random.html) (Python 3 현재판) | 197행 |
| 교재 | [Competitive Programmer's Handbook (Antti Laaksonen)](https://cses.fi/book/book.pdf) (cses.fi 배포본, 296쪽) | 3행, 13행, 14행, 16행, 31행, 35행, 90행, 99행, 126행, 132행, 138행, 149행, 173행, 180행, 189행, 209행 |
| 교재 | [Algorithms, Chapter 2 Backtracking (Jeff Erickson)](https://jeffe.cs.illinois.edu/teaching/algorithms/book/02-backtracking.pdf) (저자 공식 배포본) | 126행, 133행, 134행 |
| 교재 | [Princeton COS 226: Combinatorial Search (Sedgewick, Wayne)](https://www.cs.princeton.edu/courses/archive/spring12/cos226/lectures/67CombinatorialSearch.pdf) (2012 봄 학기) | 12행, 50행, 69행, 74행, 151행, 167행 |
| 교재 | [Algorithms 4판 강의 자료: Combinatorial Search](https://algs4.cs.princeton.edu/lectures/keynote/67CombinatorialSearch.pdf) | 직접 근거 아님 (열지 못함) |

## 고칠 곳

- **14행 조건 빠짐**: 최적 부분 구조가 있을 때
  - DP는 경우의 수 세기에도 쓰이므로 '작은 부분 문제의 답으로 전체 답을 만들 수 있을 때(최적화 문제라면 최적 부분 구조)'로 고친다.
  - 원문: "Counting the number of solutions: We want to calculate the total num- ber of possible solutions."
  - 출처: [Competitive Programmer's Handbook (Antti Laaksonen)](https://cses.fi/book/book.pdf)
- **16행 과장**: 병목은 후보 수이고, 입력이 커질수록 후보가 지수·팩토리얼로 늘어난다(조합 폭발)
  - '부분집합·순열을 나열하면 지수·팩토리얼로 늘고, 모든 구간이나 세 수의 조합처럼 고르는 개수가 고정되면 n², n³ 같은 다항식으로 는다'로 나누어 적고 §7의 시간 행도 맞춘다.
  - 원문: "The time complexity of the algorithm is O(n3), because it consists of three nested loops that go through the input."
  - 출처: [Competitive Programmer's Handbook (Antti Laaksonen)](https://cses.fi/book/book.pdf)
- **18행 과장**: 브루트 포스와 완전 탐색(exhaustive search)은 같은 방법을 가리키는 두 이름이다
  - '엄밀히는 완전 탐색이 브루트 포스의 한 종류지만, 이 노트에서는 모든 후보를 검사한다는 같은 뜻으로 쓴다'로 고친다.
  - 원문: "An algorithm that inefficiently solves a problem, often by trying every one of a wide range of possible solutions."
  - 출처: [NIST Dictionary of Algorithms and Data Structures: brute force](https://xlinux.nist.gov/dads/HTML/bruteforce.html)
- **132행 틀림**: 반복문 한 겹
  - 바로 위 코드도 마스크 반복문 안에서 비트를 도는 두 겹이므로 '마스크 반복문 + 비트 확인 반복문'으로 고친다.
  - 원문: "for (int b = 0; b < (1<<n); b++) { vector<int> subset; for (int i = 0; i < n; i++) { if (b&(1<<i)) subset.push_back(i); } }"
  - 출처: [Competitive Programmer's Handbook (Antti Laaksonen)](https://cses.fi/book/book.pdf)
- **167행 과장**: 격자 경로 문제는 선택을 나열하는 것이 아니라 **상태**(현재 위치, 방문한 칸)를 따라 움직인다
  - 격자 경로도 칸마다 방향을 고르는 나열로 완전 탐색할 수 있다고 적고, 도달 여부나 상태별 답만 필요할 때 방문 배열·메모이제이션으로 중복을 없앤다고 조건을 나눈다.
  - 원문: "Boggle paths in a grid yes"
  - 출처: [Princeton COS 226: Combinatorial Search (Sedgewick, Wayne)](https://www.cs.princeton.edu/courses/archive/spring12/cos226/lectures/67CombinatorialSearch.pdf)
- **211행 조건 빠짐**: 후보를 하나씩 검사하고 버리면 반복문은 O(1), 재귀는 O(호출 깊이)다
  - '후보 하나를 담는 공간을 빼면'이라는 조건을 붙인다. §4의 all_subsets처럼 후보를 리스트로 만들면 반복문도 O(n)을 쓴다.
  - 원문: "Before product() runs, it completely consumes the input iterables, keeping pools of values in memory to generate the products."
  - 출처: [Python 3 documentation: itertools](https://docs.python.org/3/library/itertools.html)

## 빠진 개념

- **중복 조합(순서 X, 중복 O)**: §2가 순서와 중복을 기준으로 모델을 나누는데 네 조합 중 순서 X·중복 O 칸만 없다. 독자가 바로 묻게 되는 빈칸이고 itertools도 독립 함수로 제공한다.
  - 원문: "The number of subsequence returned is `(n + r - 1)! / r! / (n - 1)!` when `n > 0`."
  - 출처: [Python 3 documentation: itertools](https://docs.python.org/3/library/itertools.html)
- **후보 수가 시간 안에 도는지 판단하는 기준**: §2에서 시간 안에 돌 수 있는지 확인하라고 하지만 비교할 기준이 없다. 그래서 §4의 2,100만과 10억이 각각 가능한지 판단할 수 없다.
  - 원문: "The starting point for estimations is the fact that a modern computer can perform some hundreds of millions of operations in a second."
  - 출처: [Competitive Programmer's Handbook (Antti Laaksonen)](https://cses.fi/book/book.pdf)
- **중간에서 만나기(meet in the middle)**: §4가 N=30 근처의 한계만 말하고 끝난다. 부분집합 합에서 탐색 공간을 2^N에서 2^(N/2)로 줄이는 대표 방법이라 §5에 바로 이어진다.
  - 원문: "Meet in the middle is a technique where the search space is divided into two parts of about equal size."
  - 출처: [Competitive Programmer's Handbook (Antti Laaksonen)](https://cses.fi/book/book.pdf)

## 근거를 찾지 못한 곳

- 173행: 빠르지만 틀렸을지 모르는 풀이와 같은 입력으로 결과를 비교하면 오류를 찾을 수 있다(스트레스 테스트)

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] 부분집합·순열은 지수·팩토리얼로, 모든 구간이나 세 수의 조합처럼 고르는 개수가 고정되면 n², n³ 같은 다항식으로 늘어난다 (https://cses.fi/book/book.pdf (처방이 제시한 출처, PDF 본문은 직접 읽지 못함))
  - 원문: "It is possible to go through all triplets of the input elements in O(n3) time. / O(2n) ... iterates through all subsets ... O(n!) ... iterates through all permutations ... All the above time complexities except O(2n) and O(n!) are polynomial."
- [supported] 엄밀히는 완전 탐색이 브루트 포스의 한 종류지만, 이 노트에서는 같은 뜻으로 쓴다 (https://xlinux.nist.gov/dads/HTML/bruteforce.html (처방이 제시한 출처, 직접 열지 않음))
  - 원문: "Specialization (... is a kind of me.) exhaustive search, brute force string search"
- [supported] 격자 경로도 칸마다 방향을 고르는 나열로 완전 탐색할 수 있다. 도달 여부나 위치별 답만 필요하고 답이 현재 위치만으로 정해지면 방문 배열·메모이제이션으로 중복을 없앤다 (https://www.cs.princeton.edu/courses/archive/spring12/cos226/lectures/67CombinatorialSearch.pdf (처방이 제시한 출처, 직접 열지 않음))
  - 원문: "Enumerating all paths on a grid. Goal. Enumerate all simple paths on a grid of adjacent sites. / Boggle — paths in a grid (Exhaustive search: summary)" (문서에서 글자로 확인하지 못함)
- [not_supported] 부분 문제 답으로 전체 답을 만들 수 있을 때(최적화 문제라면 최적 부분 구조) (https://cses.fi/book/book.pdf (처방이 제시한 출처, PDF 본문은 직접 읽지 못함))
  - 원문: "The idea in dynamic programming is to formulate the problem recursively so that the solution to the problem can be calculated from solutions to smaller subproblems."
- [supported] 마스크 반복문 + 비트 확인 반복문 (https://cses.fi/book/book.pdf (처방이 제시한 출처, 노트의 코드 구조와도 일치))
  - 원문: "for (int b = 0; b < (1<<n); b++) { vector<int> subset; for (int i = 0; i < n; i++) { if (b&(1<<i)) subset.push_back(i); } }"
- [not_supported] 후보 하나를 담는 공간을 뺀 추가 메모리가 그렇다. all_subsets처럼 후보를 리스트로 만들면 반복문도 O(N)을 쓴다 (https://docs.python.org/3/library/itertools.html)
  - 원문: "Superior memory performance is kept by processing elements one at a time rather than bringing the whole iterable into memory all at once."
- [supported] 중복 조합의 후보 수는 (n+r−1)! / (r!(n−1)!)이고 itertools.combinations_with_replacement('abc', 2)는 6개를 만든다 (https://docs.python.org/3/library/itertools.html)
  - 원문: "The number of subsequence returned is (n + r - 1)! / r! / (n - 1)! when n > 0. / combinations_with_replacement('ABC', 2) → AA AB AC BB BC CC"
- [supported] 1초에 약 10^8번(보수적 추정), 빠르면 5·10^8번. n≤10이면 O(n!), n≤20이면 O(2^n·n)이 가능한 범위(어림값) (https://usaco.guide/bronze/time-comp)
  - 원문: "A conservative estimate for the number of operations the grading server can handle per second is 10^8 / but it could be closer to 5⋅10^8 given good constant factors" (문서에서 글자로 확인하지 못함)
- [supported] 중간에서 만나기로 부분집합 합을 O(N·2^(N/2))에 푼다 (https://usaco.guide/gold/meet-in-the-middle)
  - 원문: "Time Complexity: O(N⋅2^{N/2}) / This can be done using simple binary search."
- [not_supported] 중간에서 만나기의 메모리는 O(2^(N/2)) (절반의 부분집합 합 2^(N/2)개를 저장하는 데서 직접 도출)
  - 원문: "The first search generates all subsets of A and stores their sums to a list SA. Correspondingly, the second search creates a list SB from B." (문서에서 글자로 확인하지 못함)
