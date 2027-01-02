# 출처 기록: algorithm/unit01

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `bd94386155a5`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 45 · 틀림 1 · 조건 빠짐 3 · 과장 2 · 근거 못 찾음 2 · 빠진 개념 1 · 그림 오류 0 · 흐름 4 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 공식 | [Python 문서: Time complexity of operations on built-in types](https://docs.python.org/3/builtins/time-complexity.html) (Python 3 현재 문서(CPython 기준)) | 61행, 117행, 118행, 119행, 143행, 169행 |
| 공식 | [CPython Objects/listobject.c](https://github.com/python/cpython/blob/3.14/Objects/listobject.c) (3.14) | 162행 |
| 공식 | [Java SE 21 API: ArrayList](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/ArrayList.html) (Java SE 21) | 169행 |
| 공식 | [Java SE 21 API: LinkedList](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/LinkedList.html) (Java SE 21) | 121행 |
| 공식 | [Python 문서: heapq](https://docs.python.org/3/library/heapq.html) (Python 3 현재 문서) | 직접 근거 아님 |
| 교재 | [Algorithm Design (Kleinberg·Tardos) 공식 슬라이드 2. Algorithm Analysis](https://www.cs.princeton.edu/~wayne/kleinberg-tardos/pdf/02AlgorithmAnalysis.pdf) (Pearson-Addison Wesley 2005, Kevin Wayne 슬라이드) | 3행, 5행, 14행, 15행, 41행, 42행, 67행, 83행, 91행, 96행, 97행, 105행 |
| 교재 | [Algorithm Design 공식 슬라이드 Amortized Analysis](https://www.cs.princeton.edu/~wayne/kleinberg-tardos/pdf/AmortizedAnalysis.pdf) (Kevin Wayne 슬라이드) | 151행, 159행, 162행, 166행, 167행 |
| 교재 | [Algorithms, 4th Edition 강의 슬라이드 1.4 Analysis of Algorithms](https://www.cs.princeton.edu/courses/archive/fall11/cos226/lectures/14AnalysisOfAlgorithms.pdf) (2011년 가을판) | 3행, 17행, 31행, 37행, 44행, 47행, 51행, 63행, 66행, 85행, 99행, 107행, 167행 |
| 교재 | [Algorithms, 4th Edition 강의 슬라이드 3.1 Symbol Tables](https://www.cs.princeton.edu/courses/archive/fall11/cos226/lectures/31ElementarySymbolTables.pdf) (2011-10-07) | 103행 |
| 교재 | [Algorithms, 4th Edition 강의 슬라이드 2.3 Quicksort](https://www.cs.princeton.edu/courses/archive/fall11/cos226/lectures/23Quicksort.pdf) (2011년 가을판) | 104행 |
| 교재 | [Algorithm Design 공식 슬라이드 5. Divide and Conquer I](https://www.cs.princeton.edu/~wayne/kleinberg-tardos/pdf/05DivideAndConquerI.pdf) (2018-03-12) | 64행 |
| 교재 | [Algorithm Design 공식 슬라이드 Binary/Binomial Heaps](https://www.cs.princeton.edu/~wayne/kleinberg-tardos/pdf/BinomialHeaps.pdf) (Kevin Wayne 슬라이드) | 62행, 69행 |
| 교재 | [Algorithms, 4th Edition 강의 슬라이드 2.1 Elementary Sorts](https://www.cs.princeton.edu/courses/archive/fall11/cos226/lectures/21ElementarySorts.pdf) (2011년 가을판) | 65행 |
| 교재 | [Algorithms, 4th Edition 책 사이트 1.4](https://algs4.cs.princeton.edu/14analysis/) | 직접 근거 아님 (열지 못함) |

## 고칠 곳

- **3행 틀림**: 초 단위 시간이 CPU·언어·입력 상태에 따라 달라져 알고리즘끼리 공정하게 비교할 수 없기 때문이다
  - 연산 횟수도 입력 상태에 따라 달라지므로(3절의 최선·최악) 이유에서 '입력 상태'를 빼고 CPU·언어·컴파일러 같은 실행 환경만 남긴다.
  - 원문: "System independent effects. • Algorithm. determines exponent b in power law • Input data. System dependent effects. • Hardware: CPU, memory, cache, …"
  - 출처: [Algorithms, 4th Edition 강의 슬라이드 1.4 Analysis of Algorithms](https://www.cs.princeton.edu/courses/archive/fall11/cos226/lectures/14AnalysisOfAlgorithms.pdf)
- **51행 과장**: 같은 O(n)이라도 계수가 10배 크면 n이 작을 때 실제로 더 느릴 수 있다
  - 둘 다 O(n)이고 계수만 10배면 n이 커져도 계속 느리므로, 'n이 작을 때'를 빼거나 O(n²)이 계수가 큰 O(n)보다 작은 n에서 빠를 수 있다는 예로 바꾼다.
  - 원문: "Common mistake. Interpreting big-Oh as an approximate model."
  - 출처: [Algorithms, 4th Edition 강의 슬라이드 1.4 Analysis of Algorithms](https://www.cs.princeton.edu/courses/archive/fall11/cos226/lectures/14AnalysisOfAlgorithms.pdf)
- **103행 조건 빠짐**: 최선 O(1), 평균 O(n)(약 n/2번)
  - N/2는 찾는 값이 있을 때(search hit)의 평균이므로 '값이 있고 위치가 고르게 분포할 때'라는 조건을 붙인다. 값이 없으면 항상 n번이다.
  - 원문: "sequential search (unordered list) N N N / 2 N no equals()"
  - 출처: [Algorithms, 4th Edition 강의 슬라이드 3.1 Symbol Tables](https://www.cs.princeton.edu/courses/archive/fall11/cos226/lectures/31ElementarySymbolTables.pdf)
- **118행 조건 빠짐**: O(1) (`add`, 평균)
  - set.add도 내부 표를 키울 때 O(n)이 들 수 있으므로 '평균·상각'으로 적는다.
  - 원문: "Amortized. An individual operation may occasionally be O(n) when the underlying storage is resized, but this cost is spread over many operations, depending on the history of the container."
  - 출처: [Python 문서: Time complexity of operations on built-in types](https://docs.python.org/3/builtins/time-complexity.html)
- **162행 조건 빠짐**: 크기를 일정 **비율**로 늘리면 복사 비용이 등비수열이라 합이 마지막 항의 2배 수준에 그친다
  - '마지막 항의 2배'는 2배 확장일 때만 맞고 파이썬 list처럼 약 1.125배면 약 9배이므로, '합이 마지막 항의 상수배에 그친다(2배 확장이면 2배)'로 고친다.
  - 원문: "new_allocated = ((size_t)newsize + (newsize >> 3) + 6) & ~(size_t)3;"
  - 출처: [CPython Objects/listobject.c](https://github.com/python/cpython/blob/3.14/Objects/listobject.c)
- **162행 과장**: 일정 **칸 수**만 더하면 매번 전부 복사해야 해서 총 O(n²)이다
  - 매번 복사하는 것은 1칸씩 늘릴 때뿐이므로, 'k칸씩 늘리면 k번마다 전부 복사하고 k가 상수라 총합은 여전히 O(n²)'로 고친다.

## 빠진 개념

- **입력 크기가 두 개일 때의 표기 O(m + n), O(mn)**: 합의 규칙을 '더 큰 쪽만 남긴다'로만 배우면 서로 다른 변수도 하나를 버려도 된다고 오해한다. 그래프 탐색의 O(V + E)를 읽으려면 바로 필요하다.
  - 원문: "Typical usage. In the worst case, breadth-first search takes O(m + n) time to find a shortest path from s to t in a digraph with n nodes and m edges."
  - 출처: [Algorithm Design (Kleinberg·Tardos) 공식 슬라이드 2. Algorithm Analysis](https://www.cs.princeton.edu/~wayne/kleinberg-tardos/pdf/02AlgorithmAnalysis.pdf)

## 근거를 찾지 못한 곳

- 65행: 버블·선택 정렬(unit05, unit06)
- 85행: O(2ⁿ)은 n이 30에 가까워지면, O(n!)은 n이 12쯤만 되어도 어렵다

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] CPU·언어·컴파일러 같은 실행 환경에 따라 달라진다. 입력에 따른 횟수 차이는 3절에서 다룬다 (https://www.cs.princeton.edu/courses/archive/fall11/cos226/lectures/14AnalysisOfAlgorithms.pdf (처방의 인용, 직접 열지 않음))
  - 원문: "System dependent effects. • Hardware: CPU, memory, cache, … • Software: compiler, interpreter, garbage collector, … (p20) / Mathematical model is independent of a particular system (p58)" (문서에서 글자로 확인하지 못함)
- [supported] n²번인 코드는 10n번인 코드보다 n < 10에서 적게 실행한다. 차수가 높아도 작은 입력에서는 빠를 수 있다 (https://www.cs.princeton.edu/courses/archive/fall11/cos226/lectures/14AnalysisOfAlgorithms.pdf (처방의 인용). n < 10은 n² < 10n을 계산한 값)
  - 원문: "Ignore lower order terms. - when N is large, terms are negligible - when N is small, we don't care (p30)" (문서에서 글자로 확인하지 못함)
- [supported] 합이 마지막 복사 비용의 상수배에 그친다(2배 확장이면 2배 이내) (https://github.com/python/cpython/blob/3.14/Objects/listobject.c (처방의 인용, 직접 열지 않음))
  - 원문: "cost of array resizing is now 2 + 4 + 8 + … + N ~ 2N (Princeton 13StacksAndQueues.pdf p17) / This over-allocates proportional to the list size ... enough to give linear-time amortized behavior over a long sequence of appends() (listobject.c)" (문서에서 글자로 확인하지 못함)
- [supported] n/2번은 값이 있고 위치가 고르게 분포할 때의 값이며, 값이 없으면 항상 n번 (https://www.cs.princeton.edu/courses/archive/fall11/cos226/lectures/31ElementarySymbolTables.pdf (처방의 인용, 직접 열지 않음))
  - 원문: "sequential search (unordered list) N N N / 2 N (열: worst case search, insert / average case search hit, insert) (p17)" (문서에서 글자로 확인하지 못함)
- [supported] O(1)(평균·분할 상환) (https://docs.python.org/3/builtins/time-complexity.html)
  - 원문: "Add (s.add(x)) [1] O(1) / [1] Amortized. An individual operation may occasionally be O(n) when the underlying storage is resized / The times listed for dict objects are average-case times" (문서에서 글자로 확인하지 못함)
- [not_supported] k칸씩 늘리면 k번마다 전부 복사하고, k가 상수라 총합은 O(n²) (https://www.cs.princeton.edu/~wayne/kleinberg-tardos/pdf/AmortizedAnalysis.pdf (처방의 출처, 직접 열지 않음))
  - 원문: "push(): increase size of array s[] by 1. ... Inserting first N items takes time proportional to 1 + 2 + … + N ~ N²/2 (Princeton 13StacksAndQueues.pdf p16)" (문서에서 글자로 확인하지 못함)
- [supported] 쓰기 n을 더해 총 n(n+1)/2 (F74의 총 복사량은 그대로 남김) (산술: n(n-1)/2 + n. n = 9이면 45로 그림의 합과 같다)
  - 원문: "Cost model. Number of items written (due to insertion or copy). (AmortizedAnalysis.pdf p40)" (문서에서 글자로 확인하지 못함)
- [supported] 입력이 둘이면 O(m + n), O(mn)처럼 두 변수를 모두 남기며, 그래프 탐색의 O(V + E)도 같다 (https://www.cs.princeton.edu/~wayne/kleinberg-tardos/pdf/02AlgorithmAnalysis.pdf (처방의 출처, PDF 본문은 읽지 못함))
  - 원문: "Typical usage. In the worst case, breadth-first search takes O(m + n) time to find a shortest path from s to t in a digraph with n nodes and m edges. (p23)" (문서에서 글자로 확인하지 못함)
- [supported] 1초에 약 10⁸번, 제한 1초라는 가정에서 n의 한계: O(n) 약 1억, O(n log n) 약 450만, O(n²) 약 1만, O(2ⁿ) 약 26, O(n!) 약 11 (본문에 어림용 가정이라고 명시했고, 한계값은 그 가정에서 직접 계산했다)
  - 원문: "1초에 연산 약 10⁸번, 시간 제한 1초라고 가정해 보자. 실제 속도는 언어와 연산 종류에 따라 다르므로 어림용이다. (노트 본문)" (문서에서 글자로 확인하지 못함)
- [supported] n ≤ 100,000이면 O(n²)은 10¹⁰번(약 100초), O(n log n)은 약 170만 번. 2³⁰ ≈ 10⁹, 12! ≈ 4.8×10⁸ (산술 계산)
  - 원문: "n ≤ 100,000이면 O(n²)은 10¹⁰번(약 100초)이라 탈락이고, O(n log n)은 약 170만 번이라 통과다. (노트 본문)" (문서에서 글자로 확인하지 못함)
