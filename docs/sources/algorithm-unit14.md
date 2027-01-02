# 출처 기록: algorithm/unit14

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `b6f36415b121`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 34 · 조건 빠짐 1 · 과장 1 · 근거 못 찾음 1 · 빠진 개념 2 · 그림 오류 0 · 흐름 2 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 표준 | [ITU-T T.81 (JPEG)](https://www.w3.org/Graphics/JPEG/itu-t81.pdf) (CCITT Rec. T.81 (1992 E)) | 173행 |
| 표준 | [RFC 1951 DEFLATE](https://www.rfc-editor.org/rfc/rfc1951.txt) (1.3 (1996)) | 173행 |
| 공식 | [Python heapq 문서](https://docs.python.org/3/library/heapq.html) (Python 3 현재 문서) | 113행, 112행 |
| 교재 | [Kleinberg-Tardos Algorithm Design 공식 슬라이드: 4. Greedy Algorithms I (Kevin Wayne)](https://www.cs.princeton.edu/~wayne/kleinberg-tardos/pdf/04GreedyAlgorithmsI.pdf) (2005 Pearson-Addison Wesley 교재 슬라이드) | 5행, 22행, 40행, 41행, 42행, 66행, 73행, 74행, 77행, 79행, 104행, 119행, 137행, 138행, 141행 |
| 교재 | [Jeff Erickson, Algorithms, Chapter 4 Greedy Algorithms](https://jeffe.cs.illinois.edu/teaching/algorithms/book/04-greedy.pdf) (저자 공식 사이트 배포본) | 13행, 14행, 20행, 42행, 43행, 147행, 149행, 151행, 163행, 168행, 169행, 171행 |
| 교재 | [Kleinberg-Tardos 공식 슬라이드: 6. Dynamic Programming I](https://www.cs.princeton.edu/~wayne/kleinberg-tardos/pdf/06DynamicProgrammingI.pdf) (Last updated on 2/10/21) | 190행 |
| 교재 | [CLRS 4판 Selected Solutions, Chapter 15 Greedy Algorithms](https://mitp-content-server.mit.edu/books/content/sectbyfn/books_pres_0/11599/selected_solutions.pdf) (4판) | 104행, 182행, 181행 |
| 교재 | [Kozen & Zaks, Optimal Bounds for the Change-Making Problem](https://www.cs.cornell.edu/~kozen/Papers/change.pdf) (원 논문 저자 배포본) | 77행 |
| 교재 | [Dantzig, Notes on Linear Programming (RM-1832)](https://www.rand.org/content/dam/rand/pubs/research_memoranda/2008/RM1832.pdf) | 직접 근거 아님 (열지 못함) |

## 고칠 곳

- **66행 조건 빠짐**: count += amount // c   # 큰 동전부터 최대한
  - 1원이 없는 체계에서는 금액이 남을 수 있으므로(예: 1265원이면 5원이 남는데도 개수를 반환) 반복 뒤 amount가 0이 아니면 거슬러 줄 수 없다고 처리하거나, 그런 전제를 한 줄로 적는다.
  - 원문: "It may not even lead to a feasible solution if c1 > 1: 7, 8, 9."
  - 출처: [Kleinberg-Tardos Algorithm Design 공식 슬라이드: 4. Greedy Algorithms I (Kevin Wayne)](https://www.cs.princeton.edu/~wayne/kleinberg-tardos/pdf/04GreedyAlgorithmsI.pdf)
- **173행 과장**: 다만 허프만 알고리즘으로 매번 만들기보다 미리 정해 둔 코드를 쓰는 경우가 많다
  - 빈도 비교를 빼고, DEFLATE는 고정 코드 블록과 블록마다 코드를 담는 동적 블록을 모두 지원하고 JPEG는 기본 표 없이 응용이 표를 고른다고 적는다.
  - 원문: "No default values for Huffman tables are specified, so that applications may choose tables appropriate for their own environments."
  - 출처: [ITU-T T.81 (JPEG)](https://www.w3.org/Graphics/JPEG/itu-t81.pdf)

## 빠진 개념

- **교환 논증 외의 그리디 증명 방법(구조적 한계, 앞서 나가기)**: 노트는 증명 방법으로 교환 논증만 소개하고 §7에서도 그것만 권하지만, §4의 회의실 증명은 하한(최대 동시 회의 수)에 도달함을 보이는 구조적 증명이다. 독자는 §4 증명이 §1의 어느 방법인지 알 수 없다.
  - 원문: "Structural. Discover a simple “structural” bound asserting that every possible solution must have a certain value. Then show that your algorithm always achieves this bound."
  - 출처: [Kleinberg-Tardos Algorithm Design 공식 슬라이드: 4. Greedy Algorithms I (Kevin Wayne)](https://www.cs.princeton.edu/~wayne/kleinberg-tardos/pdf/04GreedyAlgorithmsI.pdf)
- **활동 선택에서 종료 시간순이 최적인 교환 논증**: §4는 시작순의 반례만 보이고 종료순이 왜 맞는지는 표의 한 구절뿐이다. §1의 교환 논증을 가장 단순하게 적용하는 예이기도 하다.
  - 원문: "Since f finishes before g does, f cannot conflict with any class in the set"
  - 출처: [Jeff Erickson, Algorithms, Chapter 4 Greedy Algorithms](https://jeffe.cs.illinois.edu/teaching/algorithms/book/04-greedy.pdf)

## 근거를 찾지 못한 곳

- 181행: 가능 (일부만 담기 가능) | 무게당 가치 순 그리디 (최적)

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] 반복 뒤 amount가 0이 아니면 None을 반환한다. 나머지를 채울 동전이 없으면 해가 있어도 그리디가 못 찾을 수 있다 (7·8·9원으로 15원) (https://www.cs.princeton.edu/~wayne/kleinberg-tardos/pdf/04GreedyAlgorithmsI.pdf (처방의 원문 인용 기준. PDF 텍스트는 직접 읽지 못했고, 15원 예시는 계산으로 확인))
  - 원문: "It may not even lead to a feasible solution if c1 > 1: 7, 8, 9. Cashier's algorithm: 15¢ = 9 + ?. Optimal: 15¢ = 7 + 8."
- [supported] DEFLATE는 고정 허프만 블록과 동적 허프만 블록을 모두 지원한다 (https://www.rfc-editor.org/rfc/rfc1951 (3.2.3절, 직접 조회))
  - 원문: "01 - compressed with fixed Huffman codes / 10 - compressed with dynamic Huffman codes"
- [supported] JPEG는 기본 허프만 표를 정하지 않아 응용이 표를 고른다 (https://www.w3.org/Graphics/JPEG/itu-t81.pdf (처방의 원문 인용 기준, 직접 열지 않음))
  - 원문: "No default values for Huffman tables are specified, so that applications may choose tables appropriate for their own environments."
- [overstated] 속성이 성립하지 않는 문제에서는 반례가 나온다. 아직 증명하지 못했다고 그리디가 틀린 것은 아니지만 맞다고 믿을 근거도 없다 (처방 §4의 논리 지적 (외부 출처 없음))
  - 원문: "Greedy algorithms have the advantage of being relatively simple to state, but often are incorrect. Always prove correctness." (문서에서 글자로 확인하지 못함)
- [supported] 그리디의 최적성 증명에는 교환 논증 외에 앞서 나가기(stays ahead)와 구조적 한계(structural bound) 방법이 있고, §4의 회의실 증명은 구조적 한계에 해당한다 (https://courses.cs.washington.edu/courses/cse421/17au/Greedy.pdf 등 Kleinberg–Tardos 계열 강의 자료 (검색 결과 요약으로만 확인))
  - 원문: "Structural. Discover a simple "structural" bound asserting that every possible solution must have a certain value. Then show that your algorithm always achieves this bound." (문서에서 글자로 확인하지 못함)
- [supported] 활동 선택에서 최적해의 첫 회의를 종료가 가장 빠른 회의로 바꿔도 겹치지 않고 개수가 같다 (교환 논증) (https://jeffe.cs.illinois.edu/teaching/algorithms/book/04-greedy.pdf (처방 지정 출처, 본문은 읽지 못함). 같은 논증은 다른 대학 강의 자료의 검색 결과 요약으로 확인)
  - 원문: "Since f finishes before g does, f cannot conflict with any class in the set X \ {g}. ... Since X′ has the same size as X, it is also maximal." (문서에서 글자로 확인하지 못함)
- [supported] 허프만에서 합친 트리의 비용에 두 빈도의 합을 더하면 원래 트리의 비용이 되므로, 작은 문제의 최적이 원래 문제의 최적이 된다 (비용식 Σ(빈도 × 깊이)에서 직접 유도 (외부 조회 없음))
  - 원문: "cost(T) = cost(T′) + f[1] + f[2]. This equation implies that minimizing the cost of T is equivalent to minimizing the cost of T′" (문서에서 글자로 확인하지 못함)
