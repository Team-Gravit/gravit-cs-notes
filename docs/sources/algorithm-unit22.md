# 출처 기록: algorithm/unit22

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `1938826ed7ec`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 45 · 틀림 2 · 조건 빠짐 1 · 과장 1 · 근거 못 찾음 3 · 빠진 개념 3 · 그림 오류 0 · 흐름 2 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 공식 | [Python documentation: bisect](https://docs.python.org/3/library/bisect.html) (3.15.3) | 48행, 57행, 237행 |
| 공식 | [Python documentation: Built-in Functions, max()](https://docs.python.org/3/library/functions.html) (3.15) | 34행, 229행 |
| 교재 | [Algorithms, Chapter 3: Dynamic Programming (Jeff Erickson)](https://jeffe.cs.illinois.edu/teaching/algorithms/book/03-dynprog.pdf) (저자 공식 사이트 현재판) | 9행, 17행, 145행, 153행, 154행, 155행, 156행, 165행, 167행, 191행, 203행 |
| 교재 | [Kleinberg-Tardos 공식 슬라이드: Dynamic Programming I](https://www.cs.princeton.edu/~wayne/kleinberg-tardos/pdf/06DynamicProgrammingI.pdf) (2021-02-10) | 15행, 72행, 74행, 77행, 92행, 98행, 100행, 127행, 208행 |
| 교재 | [Kleinberg-Tardos 공식 슬라이드: Dynamic Programming II](https://www.cs.princeton.edu/~wayne/kleinberg-tardos/pdf/06DynamicProgrammingII.pdf) (2021-05-19) | 181행, 186행, 187행, 189행, 197행, 210행, 286행 |
| 교재 | [Kleinberg-Tardos 공식 슬라이드: Longest Increasing Subsequence](https://www.cs.princeton.edu/~wayne/kleinberg-tardos/pdf/LongestIncreasingSubsequence.pdf) (저자 공식 사이트 현재판) | 14행, 49행, 54행, 63행, 66행 |
| 교재 | [Algorithms, Chapter 6: Dynamic Programming (Dasgupta, Papadimitriou, Vazirani)](https://people.eecs.berkeley.edu/~vazirani/algorithms/chap6.pdf) (저자 공식 사이트판) | 119행, 169행, 203행, 212행 |
| 교재 | [Competitive Programmer's Handbook, Chapter 7 (Antti Laaksonen)](https://cses.fi/book/book.pdf) (저자 공식 사이트판) | 13행, 16행, 25행, 31행, 39행, 106행, 129행, 137행, 136행 |

## 고칠 곳

- **191행 틀림**: 표만으로는 길이만 알 수 있으므로 `dp[n][m]`에서 거슬러 올라간다.
  - 표 전체가 있으면 해를 복원할 수 있으므로 "마지막 칸의 값 `dp[n][m]`은 길이만 알려 주므로, 표를 거슬러 올라가 수열을 복원한다"로 바꾼다.
  - 원문: "we can reconstruct the shortest edit sequence in O(n+m) additional time"
  - 출처: [Algorithms, Chapter 3: Dynamic Programming (Jeff Erickson)](https://jeffe.cs.illinois.edu/teaching/algorithms/book/03-dynprog.pdf)
- **203행 틀림**: `dp[i][j]`는 바로 위 행 `i-1`만 참조하므로 **두 행(또는 한 행)만 유지**하면
  - 편집 거리·LCS는 위 행뿐 아니라 같은 행의 왼쪽 칸 `dp[i][j-1]`도 읽으므로 "위 행과 현재 행의 왼쪽 칸만 참조하므로"로 고치고, 한 행만 쓸 때는 덮어쓰기 전의 대각선 값을 변수에 따로 보관해야 한다고 덧붙인다.
  - 원문: "Each entry Edit[i, j] depends only on its three neighboring entries"
  - 출처: [Algorithms, Chapter 3: Dynamic Programming (Jeff Erickson)](https://jeffe.cs.illinois.edu/teaching/algorithms/book/03-dynprog.pdf)
- **212행 과장**: W가 매우 크면 사실상 다항 시간이 아니므로
  - W가 클 때만 다항 시간이 아닌 것처럼 읽히므로, "W를 적는 데 필요한 입력 길이는 log W라서 O(nW)는 입력 크기에 대한 다항 시간이 아니며, W가 작을 때만 실용적이다"로 고친다.
  - 원문: "which is reasonable when W is small, but is not polynomial since the input size is proportional to log W rather than W."
  - 출처: [Algorithms, Chapter 6: Dynamic Programming (Dasgupta, Papadimitriou, Vazirani)](https://people.eecs.berkeley.edu/~vazirani/algorithms/chap6.pdf)
- **229행 조건 빠짐**: return max(dp)
  - 빈 배열이면 오류가 나고, 같은 입력에 `[]`를 돌려주는 `lis`와 동작이 다르므로 `max(dp, default=0)`으로 바꾼다.
  - 원문: "If the iterable is empty and default is not provided, a ValueError is raised."
  - 출처: [Python documentation: Built-in Functions, max()](https://docs.python.org/3/library/functions.html)

## 빠진 개념

- **배낭 DP는 무게가 정수여야 한다는 전제**: `dp[w]`는 무게를 배열 인덱스로 쓰므로 무게가 실수면 이 풀이와 O(nW)가 성립하지 않는다. 노트에는 이 전제가 없다.
  - 원문: "Algorithm depends critically on assumption that weights are integral."
  - 출처: [Kleinberg-Tardos 공식 슬라이드: Dynamic Programming I](https://www.cs.princeton.edu/~wayne/kleinberg-tardos/pdf/06DynamicProgrammingI.pdf)
- **경우의 수 DP의 점화식과 초기값 `dp[0] = 1`**: §4 본문에는 최소 개수의 `dp[0] = 0`만 있고, 경우의 수는 §8 코드에서 설명 없이 1로 시작한다. 왜 1인지가 바로 이어지는 질문이다.
  - 원문: "because there is only one way to form an empty sum."
  - 출처: [Competitive Programmer's Handbook, Chapter 7 (Antti Laaksonen)](https://cses.fi/book/book.pdf)
- **Hirschberg 알고리즘의 핵심 아이디어**: 이전 행을 버리면 경로가 사라진다고 한 직후에 선형 공간 복원이 가능하다고만 적어, 어떻게 가능한지가 비어 있다.
  - 원문: "Clever combination of divide-and-conquer and dynamic programming."
  - 출처: [Kleinberg-Tardos 공식 슬라이드: Dynamic Programming II](https://www.cs.princeton.edu/~wayne/kleinberg-tardos/pdf/06DynamicProgrammingII.pdf)

## 근거를 찾지 못한 곳

- 136행: 동전 하나씩 차례로 허용하므로 같은 조합이 한 번만 센다
- 167행: 따라서 삭제·삽입 후보는 대각선보다 작아질 수 없고
- 189행: 불일치 칸을 0으로 리셋한다는 점이 다른 별개 문제다

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] dp[n][m]은 길이만 알려 주므로 표를 거슬러 올라가 수열을 복원한다 (https://jeffe.cs.illinois.edu/teaching/algorithms/book/03-dynprog.pdf (감사관 인용, 직접 열지 않음))
  - 원문: "once we’ve filled in the table, we can reconstruct the shortest edit sequence in O(n+m) additional time. (Erickson p20) / Trace back from Ptr(M,N) and prepend a letter to u whenever Ptr(i, j) = DIAG (Stanford CS262 p2)" (문서에서 글자로 확인하지 못함)
- [not_supported] 편집 거리·LCS는 위 행과 현재 행의 왼쪽 칸을 참조한다. 한 행만 쓰면 대각선 값을 따로 보관해야 한다 (https://jeffe.cs.illinois.edu/teaching/algorithms/book/03-dynprog.pdf (감사관 인용, 직접 열지 않음))
  - 원문: "Each entry Edit[i, j] depends only on its three neighboring entries Edit[i-1, j], Edit[i, j-1], and Edit[i-1, j-1]. (Erickson p18)" (문서에서 글자로 확인하지 못함)
- [supported] 입력 길이가 log W라서 O(nW)는 입력 크기에 대한 다항 시간이 아니며, W가 작을 때만 실용적이다 (https://people.eecs.berkeley.edu/~vazirani/algorithms/chap6.pdf (감사관 인용, 직접 열지 않음))
  - 원문: "they can both be solved in O(nW) time, which is reasonable when W is small, but is not polynomial since the input size is proportional to log W rather than W. (p13)" (문서에서 글자로 확인하지 못함)
- [supported] 해당 함수는 중복이라 뺐고, §2-1에 답은 max(dp, default=0)이며 빈 배열이면 0이라고 적음 (https://docs.python.org/3/library/functions.html (감사관 인용, 직접 열지 않음))
  - 원문: "The default argument specifies an object to return if the provided iterable is empty. If the iterable is empty and default is not provided, a ValueError is raised."
- [supported] 배낭 DP는 w를 배열 인덱스로 쓰므로 무게가 정수라는 전제에서 성립한다 (https://secon.utulsa.edu/cs2123/slides/dpknapsackp.pdf (검색 결과 요약으로 확인))
  - 원문: "Theorem. There exists an algorithm to solve the knapsack problem with n items and maximum weight W in Θ(n W) time and Θ(n W) space. / weights are integers between 1 and W (p2)" (문서에서 글자로 확인하지 못함)
- [supported] 경우의 수 DP는 dp[0] = 1에서 시작한다 (https://git.soi.ch/bibin/cphb/raw/commit/cdca81e407c9e7cb124078c3707dd6e5efafdfbe/chapter07.tex)
  - 원문: "The base cases are f(0)=1, because there is exactly one way to form the sum 0 using an empty set of coins" (문서에서 글자로 확인하지 못함)
- [supported] Hirschberg는 한 문자열을 반으로 나눠 정방향·역방향 값만 구하고 최적 경로가 지나는 지점을 찾아 재귀하며, 시간 O(nm)·선형 공간이다 (https://web.stanford.edu/class/cs262/notes/lecture3.pdf (검색 결과 요약으로 확인))
  - 원문: "we will use a divide and conquer approach to computing the optimal score and the optimal alignment in O(N + M) space and O(MN) time. (p2) / by finding k∗ that maximizes F(M/2, k) + F^r(M/2, N−k), we can find portions of the optimum sequence (p4)" (문서에서 글자로 확인하지 못함)
- [supported] 최장 공통 부분 문자열은 불일치 칸이 0이고 답은 표 전체의 최댓값이다 (https://cryptolab.gtisc.gatech.edu/ladha/CS3510F23/3510L10.pdf)
  - 원문: "T[i, j] = T[i−1, j−1] + 1, if xi = yj; 0, if xi ≠ yj / the maximum suffix over all prefixes is the maximum of the substrings (p1)" (문서에서 글자로 확인하지 못함)
