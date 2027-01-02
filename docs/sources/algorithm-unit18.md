# 출처 기록: algorithm/unit18

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `f6d549750881`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 45 · 조건 빠짐 3 · 빠진 개념 1 · 그림 오류 1 · 흐름 2 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 표준 | [Java Virtual Machine Specification SE 21, Chapter 2](https://docs.oracle.com/javase/specs/jvms/se21/html/jvms-2.html) (SE 21) | 29행, 39행 |
| 공식 | [Python sys module: getrecursionlimit / setrecursionlimit](https://docs.python.org/3/library/sys.html) (Python 3 현재판) | 41행 |
| 공식 | [CPython source: pycore_ceval.h](https://raw.githubusercontent.com/python/cpython/main/Include/internal/pycore_ceval.h) (main) | 41행 |
| 공식 | [Python built-in exceptions: RecursionError](https://docs.python.org/3/library/exceptions.html) (Python 3 현재판) | 23행 |
| 공식 | [Java SE 21 API: StackOverflowError](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/lang/StackOverflowError.html) (21) | 23행 |
| 공식 | [What's New In Python 3.14](https://docs.python.org/3/whatsnew/3.14.html) (3.14) | 63행 |
| 공식 | [Guido van Rossum, Tail Recursion Elimination](https://neopythonic.blogspot.com/2009/04/tail-recursion-elimination.html) (2009-04-22) | 63행 |
| 공식 | [GCC Optimize Options](https://gcc.gnu.org/onlinedocs/gcc/Optimize-Options.html) (현재판) | 54행 |
| 교재 | [Jeff Erickson, Algorithms, Chapter 1 Recursion](https://jeffe.cs.illinois.edu/teaching/algorithms/book/01-recursion.pdf) (1판(2019), 저자 공식 PDF) | 3행, 9행, 13행, 14행, 23행, 95행, 96행, 97행, 109행, 110행, 112행, 114행, 120행, 130행, 136행, 143행, 147행, 161행, 174행, 176행, 202행 |
| 교재 | [Jeff Erickson, Algorithms, Chapter 3 Dynamic Programming](https://jeffe.cs.illinois.edu/teaching/algorithms/book/03-dynprog.pdf) (1판(2019), 저자 공식 PDF) | 85행, 182행, 193행, 200행 |
| 교재 | [MIT 6.046J Introduction to Algorithms, Lecture 2 (Demaine, Leiserson)](https://ocw.mit.edu/courses/6-046j-introduction-to-algorithms-sma-5503-fall-2005/18167c95317e5340225edcc885d0add4_lec2.pdf) (Fall 2005) | 111행, 124행, 153행, 158행, 165행, 169행, 170행, 171행, 172행, 176행 |
| 교재 | [Princeton introcs 2.3 Recursion](https://introcs.cs.princeton.edu/java/23recursion/) | 직접 근거 아님 (열지 못함) |

## 고칠 곳

- **112행 조건 빠짐**: 지수를 절반으로 축소         | T(n)=T(n/2)+O(1) → **O(log n)**
  - O(log n)은 곱셈 횟수 기준이며 곱셈 한 번을 O(1)로 볼 때의 시간이고, Python의 큰 정수처럼 자릿수가 커지면 곱셈 비용도 커진다는 조건을 짧게 덧붙인다.
  - 원문: "time in terms of the number of multiplications."
  - 출처: [Jeff Erickson, Algorithms, Chapter 1 Recursion](https://jeffe.cs.illinois.edu/teaching/algorithms/book/01-recursion.pdf)
- **161행 조건 빠짐**: **한 단계의 일** `f(n)`을 비교해 점화식을 푼다
  - f(n)은 모든 단계의 일이 아니라 재귀 트리의 맨 위(루트) 단계에서 하는 일이고 i번째 단계의 일은 a^i·f(n/b^i)이므로, '맨 위 단계의 일 f(n)'으로 고친다.
  - 원문: "The root of the recursion tree for T (n) has value f (n) and r children,"
  - 출처: [Jeff Erickson, Algorithms, Chapter 1 Recursion](https://jeffe.cs.illinois.edu/teaching/algorithms/book/01-recursion.pdf)
- **165행 조건 빠짐**: ③번 경우는 `a·f(n/b) ≤ k·f(n)` (k < 1)인 **정칙 조건**이 필요하다
  - ①과 ③은 단순히 더 작거나 큰 것이 아니라 n^ε(ε>0)배 이상 차이 나야 적용된다는 조건을 더하고, 적용되지 않는 예로 4T(n/2)+n²/log n을 든다.
  - 원문: "f (n) grows polynomially slower than nlogba"
  - 출처: [MIT 6.046J Introduction to Algorithms, Lecture 2 (Demaine, Leiserson)](https://ocw.mit.edu/courses/6-046j-introduction-to-algorithms-sma-5503-fall-2005/18167c95317e5340225edcc885d0add4_lec2.pdf)
- **그림 algorithm/unit18/master-theorem-cases.png**: ①의 '잎이 더 크다'와 ③의 'f(n)이 더 크다'에 n^ε배 이상이라는 조건이 없다. 4T(n/2)+n²/log n은 잎이 더 크지만 마스터 정리를 적용할 수 없으므로 ①과 ③에 '다항식 배(n^ε) 이상'을 넣어야 한다.

## 빠진 개념

- **재귀가 맞다는 것을 확인하는 방법(귀납적 사고): 기저가 맞고, 더 작은 입력의 답이 맞다고 가정했을 때 현재 단계가 맞으면 전체가 맞다**: 노트는 호출 스택을 펼쳐 보이기만 한다. 하노이처럼 호출을 다 따라갈 수 없는 재귀를 어떻게 설계하고 믿을 수 있는지가 바로 이어지는 질문인데 답이 없다.
  - 원문: "Our only task is to reduce the problem instance we’re"
  - 출처: [Jeff Erickson, Algorithms, Chapter 1 Recursion](https://jeffe.cs.illinois.edu/teaching/algorithms/book/01-recursion.pdf)

## 근거를 찾지 못한 곳

- 없음

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] 잎 전체의 일 n^(log_b a)와 맨 위(루트) 단계의 일 f(n)을 비교해 점화식을 푼다 (https://jeffe.cs.illinois.edu/teaching/algorithms/book/01-recursion.pdf (처방의 출처. PDF 본문은 직접 읽지 못함))
  - 원문: "the sum is dominated by the value at the root of the recursion tree. / the sum is dominated by the number of leaves in the recursion tree."
- [supported] ①과 ③은 n^ε(ε>0)배 이상 차이가 나야 하며, 4T(n/2)+n²/log n은 적용할 수 없다. ③은 정칙 조건도 필요하다 (https://ocw.mit.edu/courses/6-046j-design-and-analysis-of-algorithms-spring-2015/7c15f31b5a1aa1991313d1b4544cc137_MIT6_046JS15_Recitation1.pdf (검색 결과 요약으로 확인))
  - 원문: "n^(log_b a) polynomially less than f(n), and af(n/b) ≤ cf(n) for some constant c < 1 and all sufficiently large n: T(n) = Θ(f(n))"
- [supported] 같은 식을 유지하되, 곱셈 한 번을 O(1)로 본 곱셈 횟수 기준이며 큰 정수는 곱셈 비용도 커진다는 조건을 추가 (https://jeffe.cs.illinois.edu/teaching/algorithms/book/01-recursion.pdf (처방의 출처. PDF 본문은 직접 읽지 못함))
  - 원문: "we can't know how much time a single multiplication requires, so we're forced to analyze the running time in terms of the number of multiplications."
- [supported] 재귀의 정확성은 기저가 맞고, 더 작은 입력의 답이 맞다고 가정했을 때 현재 단계가 맞으면 성립한다 (귀납적 사고) (https://courses.grainger.illinois.edu/cs473/sp2017/notes/01-recursion.pdf (Erickson 강의 노트, 검색 결과 요약으로 확인))
  - 원문: "Our algorithm is trivially correct when n = 0. For any n ≥ 1, ... the Inductive Hypothesis implies that our recursive algorithm correctly moves the top n−1 disks) so our algorithm is correct."
- [supported] 4T(n/2)+n²/log n은 f(n)과 n²의 차이가 다항식 배가 아니어서 마스터 정리의 세 경우에 해당하지 않는다 (https://ocw.mit.edu/courses/6-046j-design-and-analysis-of-algorithms-spring-2015/7c15f31b5a1aa1991313d1b4544cc137_MIT6_046JS15_Recitation1.pdf (같은 구조의 예를 검색 결과 요약으로 확인))
  - 원문: "If n^(log_b a) is greater, but not polynomially greater, than f(n), the Master Theorem cannot be used to determine a precise bound. (e.g. T(n) = 2T(n/2) + Θ(n/log(n)))"
