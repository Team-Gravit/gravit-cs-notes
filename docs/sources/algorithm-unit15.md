# 출처 기록: algorithm/unit15

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `a3c57f8c9e2a`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 55 · 조건 빠짐 1 · 과장 2 · 근거 못 찾음 1 · 빠진 개념 1 · 그림 오류 0 · 흐름 3 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 공식 | [Python functools 문서](https://docs.python.org/3/library/functools.html) (Python 3 현재 문서) | 38행, 75행 |
| 공식 | [Python sys 문서](https://docs.python.org/3/library/sys.html) (Python 3 현재 문서) | 67행 |
| 교재 | [Jeff Erickson, Algorithms, Chapter 3: Dynamic Programming](https://jeffe.cs.illinois.edu/teaching/algorithms/book/03-dynprog.pdf) (1판(2019), 저자 공식 사이트) | 3행, 14행, 17행, 24행, 30행, 34행, 35행, 36행, 39행, 40행, 46행, 48행, 49행, 52행, 64행, 66행, 69행, 79행, 86행, 130행, 134행, 142행, 143행, 152행, 155행 |
| 교재 | [Dasgupta, Papadimitriou, Vazirani, Algorithms, Chapter 6: Dynamic programming](https://people.eecs.berkeley.edu/~vazirani/algorithms/chap6.pdf) (저자 공개 원고(2006)) | 3행, 13행, 18행, 52행, 65행, 67행, 70행, 96행, 97행, 104행, 106행, 116행, 119행, 120행, 121행, 122행, 124행, 135행, 139행, 140행, 143행, 151행 |
| 교재 | [Kleinberg–Tardos 공식 슬라이드: Dynamic Programming I (Kevin Wayne)](https://www.cs.princeton.edu/~wayne/kleinberg-tardos/pdf/06DynamicProgrammingI.pdf) (교재 공식 슬라이드) | 9행, 16행, 64행, 153행 |
| 교재 | [Kleinberg–Tardos 공식 슬라이드: Dynamic Programming II (Kevin Wayne)](https://www.cs.princeton.edu/~wayne/kleinberg-tardos/pdf/06DynamicProgrammingII.pdf) (2021-05-19 갱신) | 143행 |
| 교재 | [Jeff Erickson, Algorithms, Chapter 4: Greedy Algorithms](https://jeffe.cs.illinois.edu/teaching/algorithms/book/04-greedy.pdf) (1판(2019), 저자 공식 사이트) | 154행 |
| 교재 | [Sedgewick–Wayne, Introduction to Programming: Recursion](https://introcs.cs.princeton.edu/java/23recursion/) | 직접 근거 아님 (열지 못함) |

## 고칠 곳

- **3행 조건 빠짐**: 같은 계산을 반복하는 지수 시간 재귀를 상태 수에 비례하는 시간으로 줄이는 것이 목적이다
  - 시간은 상태 수만이 아니라 '상태 수 × 상태당 전이 비용'으로 정해지므로, 도입 문장을 6절과 같은 기준으로 맞춘다.
  - 원문: "entry can take up to O(n) time to compute, so the overall running time is O(nW)."
  - 출처: [Dasgupta, Papadimitriou, Vazirani, Algorithms, Chapter 6: Dynamic programming](https://people.eecs.berkeley.edu/~vazirani/algorithms/chap6.pdf)
- **52행 과장**: "i번째 원소로 **끝나는** LIS 길이"로 상태를 잡아야 점화식이 세워진다
  - '끝나는' 상태만 가능한 것처럼 쓰지 말고, 이어 붙일 수 있는지 판단할 원소를 상태가 알려 줘야 하며 'i번째 원소로 끝나는 길이'가 대표적인 예라고 고친다.
  - 원문: "Our second backtracking algorithm evaluated the function LISfirst(i), which we defined as the length of the longest increasing subsequence of A[i .. n] that begins with A[i]."
  - 출처: [Jeff Erickson, Algorithms, Chapter 3: Dynamic Programming](https://jeffe.cs.illinois.edu/teaching/algorithms/book/03-dynprog.pdf)
- **143행 과장**: 어떤 선택으로 답이 나왔는지 **역추적은 불가능**하다
  - '남은 두 행만으로는 바로 역추적할 수 없다'로 낮추고, 전체 표 없이 복원하는 방법이 전혀 없다고 읽히지 않게 한다.
  - 원문: "There exists an algorithm to find an optimal alignment in O(mn) time and O(m + n) space."
  - 출처: [Kleinberg–Tardos 공식 슬라이드: Dynamic Programming II (Kevin Wayne)](https://www.cs.princeton.edu/~wayne/kleinberg-tardos/pdf/06DynamicProgrammingII.pdf)

## 빠진 개념

- **부분 문제 의존 관계에 순서가 있어야 함(순환이 없는 DAG)**: 노트는 참조 값이 먼저 계산되도록 순서를 정하라고만 하고, 그런 순서가 언제 존재하는지 답하지 않는다. 상태끼리 서로를 참조하면 Top-Down도 Bottom-Up도 계산할 수 없다는 점이 바로 이어지는 질문이다.
  - 원문: "Every dynamic program has an underlying dag structure"
  - 출처: [Dasgupta, Papadimitriou, Vazirani, Algorithms, Chapter 6: Dynamic programming](https://people.eecs.berkeley.edu/~vazirani/algorithms/chap6.pdf)

## 근거를 찾지 못한 곳

- 142행: 전이가 구간 최솟값·최댓값 탐색이면 자료구조(우선순위 큐 등)로 줄일 수 있다

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] 지수 시간 재귀를 줄이는 것이 목적이며, 시간은 상태 수와 상태 하나를 계산하는 비용으로 정해진다 (https://people.eecs.berkeley.edu/~vazirani/algorithms/chap6.pdf)
  - 원문: "To compute the total running time, add up the running times of all possible subproblems, assuming deeper recursive calls are already memoized." (문서에서 글자로 확인하지 못함)
- [supported] 상태가 이어 붙일 수 있는지 판단할 원소를 알려 줘야 하며, 'i번째 원소로 끝나는 길이'는 대표적인 예다 (https://jeffe.cs.illinois.edu/teaching/algorithms/book/03-dynprog.pdf)
  - 원문: "L(j) is the length of the longest path—the longest increasing subsequence—ending at j" (문서에서 글자로 확인하지 못함)
- [supported] 남은 두 행만으로는 바로 역추적할 수 없고, 선택 저장이나 전체 표 유지는 간단한 해결책이다 (https://www.cs.princeton.edu/~wayne/kleinberg-tardos/pdf/06DynamicProgrammingII.pdf)
  - 원문: "By throwing away most of the table, we apparently lose the ability to walk backward through the table to recover the optimal sequence." (문서에서 글자로 확인하지 못함)
- [overstated] 구간이 움직이는 방식에 따라 덱이나 우선순위 큐 같은 자료구조로 줄이는 방법이 흔히 쓰인다 (관행 표현, 교재 근거는 찾지 못함) (https://usaco.guide/gold/sliding (슬라이딩 윈도우의 덱 사용만 확인))
  - 원문: "Remember that when you see this type of pattern, the problem can be easily solved and optimized with monotonic queues in O(n) time." (문서에서 글자로 확인하지 못함)
- [supported] 점화식을 계산할 순서가 있으려면 상태의 의존 관계에 순환이 없어야 한다(DAG) (https://people.eecs.berkeley.edu/~vazirani/algorithms/chap6.pdf (처방이 지정한 출처, 원문 직접 확인 못 함))
  - 원문: "The dependency graph must be acyclic, or the naïve recursive algorithm would never halt." (문서에서 글자로 확인하지 못함)
- [supported] C[20]의 최솟값 항을 되짚으면 C[20]→C[15]→C[10]→C[5]→C[0]이며 매번 5원이다 (노트의 점화식과 C[0]~C[20] 표에서 계산)
  - 원문: "C[20] = min(C[19]+1, C[15]+1, C[4]+1) = min(5, 4, 5) = 4" (문서에서 글자로 확인하지 못함)
- [supported] 최장 단순 경로 문제에는 최적 부분 구조가 없다 (출처 미조회 (일반 알고리즘 지식))
  - 원문: "The Longest Simple Path Problem does not have optimal substructure: the solution to the problem is not a composite of solutions to the subproblems." (문서에서 글자로 확인하지 못함)
- [not_supported] 저장 없는 피보나치 재귀는 상한 O(2^n)의 지수 시간이고, 메모이제이션하면 O(n)번의 덧셈, 저장 표와 호출 스택에 각각 O(n) 공간을 쓴다 (출처 미조회 (노트의 호출 수 식에서 따라 나오는 분석))
  - 원문: "We conclude that MemFibo performs only O(n) additions, an exponential improvement over the naïve recursive algorithm!" (문서에서 글자로 확인하지 못함)
- [supported] 거스름돈 DP의 O(nk)는 금액 값에 비례하는 의사 다항 시간이다 (출처 미조회 (일반 알고리즘 지식))
  - 원문: "It is weakly NP-hard, but may be solved optimally in pseudo-polynomial time by dynamic programming." (문서에서 글자로 확인하지 못함)
