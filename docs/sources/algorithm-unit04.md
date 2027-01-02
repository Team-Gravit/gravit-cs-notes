# 출처 기록: algorithm/unit04

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `86f1729168ed`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 35 · 틀림 1 · 조건 빠짐 1 · 과장 1 · 근거 못 찾음 3 · 빠진 개념 3 · 그림 오류 0 · 흐름 3 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 공식 | [Python Language Reference — Expressions (Shifting operations)](https://docs.python.org/3/reference/expressions.html) (Python 3 현재 문서) | 168행 |
| 공식 | [Python Standard Library — itertools](https://docs.python.org/3/library/itertools.html) (Python 3 현재 문서) | 114행, 131행, 133행, 199행 |
| 교재 | [Jeff Erickson, Algorithms — Chapter 2 Backtracking](https://jeffe.cs.illinois.edu/teaching/algorithms/book/02-backtracking.pdf) (1판 공개본(저자 공식 주소)) | 44행, 70행, 84행, 139행, 202행 |
| 교재 | [Jeff Erickson, Algorithms — Chapter 3 Dynamic Programming (3.8 Subset Sum)](https://jeffe.cs.illinois.edu/teaching/algorithms/book/03-dynprog.pdf) (1판 공개본(저자 공식 주소)) | 103행, 189행 |
| 교재 | [Sedgewick & Wayne, Algorithms — Combinatorial Search 공식 슬라이드](https://www.cs.princeton.edu/courses/archive/fall15/cos226/lectures/67CombinatorialSearch.pdf) (COS 226 Fall 2015) | 3행, 15행, 16행, 24행, 64행, 160행, 200행, 202행 |
| 교재 | [Russell & Norvig, AIMA — Chapter 5 Constraint Satisfaction Problems 공식 슬라이드](https://aima.cs.berkeley.edu/slides-pdf/chapter05.pdf) (2판 기준 슬라이드) | 29행, 175행, 166행, 188행, 217행, 229행 |
| 교재 | [Sartaj Sahni, Data Structures, Algorithms, and Applications — Backtracking And Branch And Bound 공식 슬라이드](https://www.cise.ufl.edu/~sahni/cop3530/slides/lec434.pdf) (COP 3530 Lecture 34) | 44행, 70행, 74행, 96행, 98행, 197행, 198행, 202행 |
| 교재 | [Jeff Erickson, Algorithms — Chapter 6 Depth-First Search](https://jeffe.cs.illinois.edu/teaching/algorithms/book/06-dfs.pdf) (1판 공개본(저자 공식 주소)) | 213행, 219행 |
| 교재 | [Knuth, Estimating the efficiency of backtrack programs](https://www.ams.org/journals/mcom/1975-29-129/S0025-5718-1975-0373371-6/S0025-5718-1975-0373371-6.pdf) (Math. Comp. 29 (1975)) | 직접 근거 아님 (열지 못함) |

## 고칠 곳

- **168행 틀림**: 숫자 d를 쓰면 비트 d를 켜고, 되돌릴 때 끈다
  - 아래 코드의 0b111111111은 비트 0~8만 담으므로 숫자 9(비트 9)는 후보에서 늘 빠지고 비트 0은 늘 남는다. "숫자 d를 쓰면 비트 d − 1을 켠다(1 << (d − 1))"로 고친다.
  - 원문: "A left shift by n bits is defined as multiplication with pow(2,n)."
  - 출처: [Python Language Reference — Expressions (Shifting operations)](https://docs.python.org/3/reference/expressions.html)
- **188행 조건 빠짐**: | **제약 전파** | 선택 직후 다른 칸의 후보를 줄인다
  - 예로 든 "같은 행·열·박스의 후보에서 제거하고 후보가 0이면 실패"는 전방 검사(forward checking)다. 이름을 그렇게 적고, 제약 전파는 줄어든 후보의 영향을 다른 칸으로 반복해서 퍼뜨리는 더 강한 방법이라고 구분한다.
  - 원문: "Constraint propagation repeatedly enforces constraints locally"
  - 출처: [Russell & Norvig, AIMA — Chapter 5 Constraint Satisfaction Problems 공식 슬라이드](https://aima.cs.berkeley.edu/slides-pdf/chapter05.pdf)
- **202행 과장**: 가지치기는 **최악의 경우를 바꾸지 못한다**
  - 바로 위 표의 N-Queen처럼 가지치기가 탐색 공간 자체를 줄이는 문제도 있으므로 "최악의 경우까지 줄여 준다는 보장은 없다"로 낮춘다(인용의 2.5N은 슬라이드의 2.5^N이 평문으로 추출된 것).
  - 원문: "Hypothesis. Running time is about (N ! / 2.5N ) / 43,000 seconds."
  - 출처: [Sedgewick & Wayne, Algorithms — Combinatorial Search 공식 슬라이드](https://www.cs.princeton.edu/courses/archive/fall15/cos226/lectures/67CombinatorialSearch.pdf)

## 빠진 개념

- **해 하나만 찾으면 멈추는 형태**: 2절 틀과 모든 코드가 전체 해를 나열한다. 스도쿠처럼 해 하나면 되는 문제에서 성공을 위로 알려 나머지 탐색을 끝내는 방법이 없다.
  - 원문: "if result ̸= failure then return result"
  - 출처: [Russell & Norvig, AIMA — Chapter 5 Constraint Satisfaction Problems 공식 슬라이드](https://aima.cs.berkeley.edu/slides-pdf/chapter05.pdf)
- **최적화 문제의 한계값 가지치기(분기 한정)**: 10절은 최솟값·최댓값도 모든 해를 비교하면 된다고만 한다. 지금까지의 최선보다 나아질 수 없는 가지를 버리는 방법이 바로 이어지는 질문이다.
  - 원문: "Backtracking and branch and bound perform a systematic search; often taking much less time than taken by a nonsystematic search."
  - 출처: [Sartaj Sahni, Data Structures, Algorithms, and Applications — Backtracking And Branch And Bound 공식 슬라이드](https://www.cise.ufl.edu/~sahni/cop3530/slides/lec434.pdf)
- **백트래킹의 공간 복잡도**: 9절은 시간만 다루고 2절은 BFS보다 메모리가 적다고만 한다. 현재 경로만 보관하므로 트리 깊이에 비례한다는 결론이 없다.
  - 원문: "Space required is O(tree height)."
  - 출처: [Sartaj Sahni, Data Structures, Algorithms, and Applications — Backtracking And Branch And Bound 공식 슬라이드](https://www.cise.ufl.edu/~sahni/cop3530/slides/lec434.pdf)

## 근거를 찾지 못한 곳

- 16행: 재귀 호출 2,057번 | 놓는 도중 충돌하면 그 아래를 전부 생략
- 133행: 재귀 호출이 616,666번에서 352,716번으로 줄었고(직접 실행해 센 값)
- 229행: | **스도쿠** | 빈칸마다 숫자 하나 | 행·열·박스 중복 |

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] 숫자 d를 쓰면 비트 d − 1을 켜고(1 << (d − 1)), 되돌릴 때 끈다 (https://docs.python.org/3/reference/expressions.html (처방의 인용. 0b111111111이 비트 0~8이라는 점에서 도출))
  - 원문: "A left shift by n bits is defined as multiplication with pow(2,n)."
- [supported] 그 방법은 전방 검사(forward checking). 제약 전파는 줄어든 후보의 영향을 다른 칸으로 반복해서 퍼뜨리는 더 강한 방법 (https://aima.cs.berkeley.edu/slides-pdf/chapter05.pdf (처방의 인용. PDF 본문은 직접 읽지 못함))
  - 원문: "Forward checking propagates information from assigned to unassigned variables, but doesn't provide early detection for all failures ... Constraint propagation repeatedly enforces constraints locally"
- [supported] 가지치기가 최악의 경우까지 줄여 준다는 보장은 없다 (https://www.cs.princeton.edu/courses/archive/fall15/cos226/lectures/67CombinatorialSearch.pdf (처방의 인용, 이번에 다시 조회하지 않음))
  - 원문: "Backtracking Takes Exponential Time ...in the worst case. This is just as bad as brute force." (문서에서 글자로 확인하지 못함)
- [supported] 선택지를 고르고 검사한 뒤, 통과하면 상태에 반영하고 재귀한다 (노트의 solve 코드와 일치시킴)
  - 원문: "if value is consistent with assignment given Constraints[csp] then add {var = value} to assignment; result←Recursive-Backtracking(assignment,csp)" (문서에서 글자로 확인하지 못함)
- [supported] 양수 + 오름차순 정렬: s + nums[i] > target이면 바로 반환 (포함/제외 구조에 맞춘 표현) (노트의 subset_sum 구조에서 도출)
  - 원문: "Assume that W1 ≤ W2 ≤ ... ≤ Wn. Overflow: ∑(1≤i≤k) WiXi + W(k+1) > M" (문서에서 글자로 확인하지 못함)
- [supported] 해 하나만 필요하면 성공을 True로 돌려주고 호출한 쪽도 바로 반환한다 (https://aima.cs.berkeley.edu/slides-pdf/chapter05.pdf (처방이 지정, PDF 본문은 직접 읽지 못함))
  - 원문: "if result ≠ failure then return result; remove {var = value} from assignment; return failure"
- [supported] 지금까지의 최선보다 나아질 수 없는 가지를 버리는 분기 한정 (음수 아닌 비용의 최솟값 예) (https://www.cise.ufl.edu/~sahni/cop3530/slides/lec434.pdf (한계 함수와 branch and bound를 다룸. '최선보다 나아질 수 없으면 버린다'는 문장 그대로는 없고 일반 지식에 근거))
  - 원문: "What if we could determine that a branch growing from a given node α does not lead to any improving tour? ... Then we can immediately determine that the branch should be discarded. α is said to be pruned by bound" (문서에서 글자로 확인하지 못함)
- [supported] 백트래킹의 공간은 트리 높이에 비례한다 (결과로 모으는 해 제외) (https://www.cise.ufl.edu/~sahni/cop3530/slides/lec434.pdf ('Space required is O(tree height)' 확인))
  - 원문: "Space required is O(tree height)."
- [supported] 2절 DFS 설명의 근거 링크를 Wikipedia에서 Erickson, Algorithms 2장으로 교체 (https://jeffe.cs.illinois.edu/teaching/algorithms/book/02-backtracking.pdf (원 URL은 응답 없음. 강의 사이트 사본의 검색 요약으로 DFS 순회 설명만 확인))
  - 원문: "The backtracking search for complete solutions is equivalent to a depth-first search of this tree."
