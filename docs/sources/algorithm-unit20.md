# 출처 기록: algorithm/unit20

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `6f6e2aa71f4f`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 52 · 조건 빠짐 1 · 빠진 개념 1 · 그림 오류 0 · 흐름 2 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 표준 | [C++ Working Draft [alg.binary.search]](https://eel.is/c++draft/alg.binary.search) (C++ 현행 초안) | 173행, 181행 |
| 표준 | [Java Language Specification SE 21, 15.17.2 Division Operator](https://docs.oracle.com/javase/specs/jls/se21/html/jls-15.html) (Java SE 21) | 160행 |
| 공식 | [Python 3 Library: bisect — Array bisection algorithm](https://docs.python.org/3/library/bisect.html) (Python 3 현재판) | 118행, 150행, 151행, 152행, 158행, 173행, 233행, 234행, 245행 |
| 공식 | [Java SE 21 API: java.util.Arrays.binarySearch](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/Arrays.html) (Java SE 21) | 29행, 111행 |
| 공식 | [Python Language Reference: Expressions](https://docs.python.org/3/reference/expressions.html) (Python 3 현재판) | 직접 근거 아님 |
| 공식 | [Python Tutorial: Floating-Point Arithmetic](https://docs.python.org/3/tutorial/floatingpoint.html) (Python 3 현재판) | 209행 |
| 공식 | [Python 3 Library: math (ulp, nextafter)](https://docs.python.org/3/library/math.html) (Python 3 현재판) | 207행 |
| 공식 | [백준 2805 나무 자르기](https://www.acmicpc.net/problem/2805) (현재 게시본) | 35행, 39행, 46행, 62행, 63행, 64행, 65행, 79행, 105행 |
| 공식 | [프로그래머스 입국심사](https://school.programmers.co.kr/learn/courses/30/lessons/43238) (현재 게시본) | 81행, 95행, 102행, 105행 |
| 공식 | [백준 2110 공유기 설치](https://www.acmicpc.net/problem/2110) (현재 게시본) | 80행 |
| 공식 | [백준 10816 숫자 카드 2](https://www.acmicpc.net/problem/10816) (현재 게시본) | 244행 |
| 공식 | [백준 1654 랜선 자르기](https://www.acmicpc.net/problem/1654) (현재 게시본) | 241행 |
| 공식 | [백준 2512 예산](https://www.acmicpc.net/problem/2512) (현재 게시본) | 242행 |
| 교재 | [Competitive Programmer's Handbook (Antti Laaksonen), 3.3 Binary search](https://cses.fi/book/book.pdf) (저자 공식 배포본) | 3행, 9행, 16행, 28행, 29행, 83행, 89행, 113행, 114행, 158행, 166행, 170행, 215행 |
| 교재 | [Applications of Parametric Searching in Geometric Optimization (Agarwal, Sharir, Toledo)](https://www.tau.ac.il/~stoledo/Pubs/soda92.pdf) (SODA 1992) | 3행, 16행, 18행, 223행 |

## 고칠 곳

- **105행 조건 빠짐**: int(약 2.1×10⁹)를 넘으므로 Java·C++에서는 `long`을 쓴다
  - 나무 자르기에는 맞지만 바로 위 입국 심사는 mid가 약 5×10¹⁷까지 가고 심사관이 10만 명이라 `mid / t`의 합이 long도 넘을 수 있으니, 합이 n에 도달하면 바로 멈춘다는 조건을 덧붙인다.
  - 원문: "심사관은 1명 이상 100,000명 이하입니다."
  - 출처: [프로그래머스 입국심사](https://school.programmers.co.kr/learn/courses/30/lessons/43238)

## 빠진 개념

- **답의 범위 양끝(left, right)을 정하는 기준**: 예제마다 left가 0과 1로 다르고 right도 max(trees), max(times)*n으로 다른데 이유가 코드 주석에만 흩어져 있다. 답이 반드시 범위 안에 있어야 하고, 길이로 나누는 판정(랜선 자르기)은 0을 후보에 넣으면 0으로 나누게 된다는 점을 알아야 새 문제에 적용할 수 있다.
  - 원문: "The initial jump length z has to be large enough, for example some value for which we know beforehand that ok(z) is true."
  - 출처: [Competitive Programmer's Handbook (Antti Laaksonen), 3.3 Binary search](https://cses.fi/book/book.pdf)

## 근거를 찾지 못한 곳

- 없음

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] 나무 자르기는 long을 쓴다. 입국 심사는 심사관이 10만 명이면 mid / t의 합이 long도 넘을 수 있으니 합이 n에 도달하면 바로 멈춘다 (https://school.programmers.co.kr/learn/courses/30/lessons/43238)
  - 원문: "심사관 수: 1명 이상 10만(100,000명) 이하 / 대기 인원 n: 1 이상 10억 이하 / 심사 시간: 1분 이상 10억 분 이하 (WebFetch가 요약한 제한사항). long: "a 64-bit two's complement integer" (Oracle Java Tutorial, 최댓값 2^63−1)" (문서에서 글자로 확인하지 못함)
- [supported] 입국 심사 합이 long을 넘을 수 있다는 판단의 근거 제약: 인원 10억 이하, 심사 시간 10억 분 이하, 심사관 10만 명 이하 (https://school.programmers.co.kr/learn/courses/30/lessons/43238)
  - 원문: "대기 인원 n: 1 이상 10억(1,000,000,000) 이하 / 심사 시간(각 심사관): 1분 이상 10억 분 이하 / 심사관 수: 1명 이상 10만(100,000명) 이하" (문서에서 글자로 확인하지 못함)
- [supported] left와 right는 답이 반드시 그 사이에 있도록 잡는다 (https://cp-algorithms.com/num_methods/binary_search.html)
  - 원문: "We will maintain a pair L < R such that A_L ≤ k < A_R. / The implementation maintains the loop invariant f(l)=0, f(r)=1." (문서에서 글자로 확인하지 못함)
- [supported] 후보 길이로 나누어 개수를 세는 판정(랜선 자르기)은 0으로 나누지 않도록 left = 1에서 시작한다 (출처 확인 안 함 (0으로 나눌 수 없다는 점에서 나온 설명))
  - 원문: "Raised when the second argument of a division or modulo operation is zero. (Python 공식 문서, ZeroDivisionError) / 랜선의 길이는 2^31-1보다 작거나 같은 자연수이다. (백준 1654)" (문서에서 글자로 확인하지 못함)
