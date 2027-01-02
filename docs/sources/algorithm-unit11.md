# 출처 기록: algorithm/unit11

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `c5e7dd38f562`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 47 · 틀림 1 · 조건 빠짐 3 · 과장 1 · 빠진 개념 1 · 그림 오류 0 · 흐름 3 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 공식 | [algs4 LSD.java (공식 소스)](https://raw.githubusercontent.com/kevin-wayne/algs4/master/src/main/java/edu/princeton/cs/algs4/LSD.java) (master) | 123행 |
| 공식 | [The Python Language Reference, 6. Expressions](https://docs.python.org/3/reference/expressions.html) (3.x 현재판) | 30행, 119행 |
| 교재 | [Open Data Structures (Python edition), 11장 Sorting Algorithms](https://opendatastructures.org/ods-python.pdf) (Python pseudocode edition, 326쪽) | 3행, 11행, 25행, 27행, 28행, 52행, 62행, 63행, 71행, 73행, 81행, 101행, 106행, 107행, 109행, 119행, 120행, 137행 |
| 교재 | [Algorithms 4th ed. 공식 슬라이드, 5.1 String Sorts (Sedgewick, Wayne)](https://www.cs.princeton.edu/courses/archive/spring22/cos226/lectures/51StringSorts.pdf) (2022-04-13 갱신본) | 11행, 15행, 26행, 38행, 43행, 44행, 45행, 52행, 54행, 56행, 63행, 95행, 97행, 105행, 121행, 123행, 138행, 139행, 144행, 146행 |
| 교재 | [The influence of caches on the performance of sorting (LaMarca, Ladner)](https://www.osti.gov/biblio/471693-influence-caches-performance-sorting) (1997 학회 논문 초록) | 111행, 129행 |
| 교재 | [algs4 5.1 Radix Sorts 웹 페이지](https://algs4.cs.princeton.edu/51radix/) | 직접 근거 아님 (열지 못함) |
| 교재 | [The Influence of Caches on the Performance of Sorting 전문 PDF](https://courses.cs.washington.edu/courses/csep521/99sp/reading/cachesort.pdf) | 직접 근거 아님 (열지 못함) |

## 고칠 곳

- **119행 조건 빠짐**: 자릿수 값으로 버킷 번호를 만들 수 없음
  - 노트의 Python 코드에서는 -1 % 10 = 9처럼 번호가 만들어져 오류 없이 틀린 순서(예: [-1, 5] → [5, -1])가 나오므로, 문제를 '나머지로 구한 버킷 번호가 실제 크기 순서와 맞지 않음(언어에 따라 음수 인덱스가 되기도 함)'으로 고친다.
  - 원문: "The modulo operator always yields a result with the same sign as its second operand (or zero)"
  - 출처: [The Python Language Reference, 6. Expressions](https://docs.python.org/3/reference/expressions.html)
- **120행 틀림**: 소수점·지수 표현이 자릿수 순서와 맞지 않음
  - IEEE 754는 비트를 부호-크기 정수로 보고 비교해도 순서가 맞게 설계됐으므로, 지수 표현이 아니라 '10진 자릿수로 바로 쪼갤 수 없고, 비트로 볼 때는 부호 때문에 음수 순서가 어긋남'을 문제로 적는다.
  - 원문: "IEEE format is designed to allow the comparison"
  - 출처: [Open Data Structures (Python edition), 11장 Sorting Algorithms](https://opendatastructures.org/ods-python.pdf)
- **121행 조건 빠짐**: 짧은 키를 채워 길이를 맞추거나 MSD 사용
  - 채우는 위치와 값에 따라 순서가 달라지므로, 문자열은 뒤쪽을 어떤 문자보다 작은 값으로 채우고 정수는 앞쪽을 0으로 채운다고 밝힌다.
  - 원문: "Treat strings as if they had an extra char at end (smaller than any char)."
  - 출처: [Algorithms 4th ed. 공식 슬라이드, 5.1 String Sorts (Sedgewick, Wayne)](https://www.cs.princeton.edu/courses/archive/spring22/cos226/lectures/51StringSorts.pdf)
- **137행 조건 빠짐**: | **시간**       | O(d × (n + b))          | O(n log n)
  - 비교 대상에 퀵 정렬이 들어 있으므로 시간 칸을 '병합·힙 O(n log n), 퀵 평균 O(n log n)·최악 O(n²)'로 나눠 적는다.
  - 원문: "this running time is not always guaranteed"
  - 출처: [Open Data Structures (Python edition), 11장 Sorting Algorithms](https://opendatastructures.org/ods-python.pdf)
- **144행 과장**: 이론상 5배 가까이 적지만 7절의 비용 때문에 실제 차이는 줄어든다
  - 같은 조건(32비트 정수 100만 개)에서 10배 빨랐다는 자료도 있고 단위 작업과 비교는 비용이 다르므로, '실제 차이는 구현과 하드웨어에 따라 5배보다 작을 수도 클 수도 있어 측정해야 한다'로 고친다.
  - 원문: "optimized version is 10× faster than Arrays.sort()"
  - 출처: [Algorithms 4th ed. 공식 슬라이드, 5.1 String Sorts (Sedgewick, Wayne)](https://www.cs.princeton.edu/courses/archive/spring22/cos226/lectures/51StringSorts.pdf)

## 빠진 개념

- **키 범위가 n의 거듭제곱(n^c) 이내이면 r = log₂ n으로 O(cn), 즉 선형이 된다는 조건**: 5절이 'O(n)이라고 말해도 되는가'를 묻고 Θ(wn / log n)까지 구했지만, 그래서 언제 선형인지에 대한 답이 없다.
  - 원문: "Corollary 11.1. The radix sort(a,k) method can sort an array a containing"
  - 출처: [Open Data Structures (Python edition), 11장 Sorting Algorithms](https://opendatastructures.org/ods-python.pdf)

## 근거를 찾지 못한 곳

- 없음

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] 나머지로 구한 버킷 번호가 실제 크기 순서와 맞지 않음. Python에서는 -1 % 10 = 9라 [-1, 5]가 [5, -1]이 되고, 언어에 따라 음수 인덱스가 되기도 함 (https://docs.python.org/3/reference/expressions.html (처방에 제시된 출처, 이번에 다시 열지 않음))
  - 원문: "The modulo operator always yields a result with the same sign as its second operand (or zero)"
- [not_supported] 10진 자릿수로 바로 쪼갤 수 없고, 비트로 보면 부호 때문에 음수 순서가 어긋남 (https://stereopsis.com/radix.html)
  - 원문: "the sign bit is set when the value is negative, which means that all negative numbers are bigger than positive ones"
- [supported] 합병·힙 O(n log n), 퀵 평균 O(n log n)·최악 O(n²) (https://opendatastructures.org/ods-python/11_1_Comparison_Based_Sorti.html (퀵 정렬의 기대 시간만 확인, 최악 O(n²)는 이 페이지에 없음))
  - 원문: "Worst case. Number of compares is quadratic. ... Average case. Number of compares is ~ 1.39 N lg N." (문서에서 글자로 확인하지 못함)
- [not_supported] 실제 차이는 구현과 하드웨어에 따라 5배보다 작을 수도 클 수도 있어 측정해야 한다 (https://www.cs.princeton.edu/courses/archive/spring22/cos226/lectures/51StringSorts.pdf (처방에 제시된 출처, PDF 본문은 직접 확인하지 못함))
  - 원문: "optimized version is 10× faster than Arrays.sort()"
- [not_supported] 문자열은 뒤쪽을 어떤 문자보다 작은 값으로, 0 이상의 정수는 앞쪽을 0으로 채움 (https://www.cs.princeton.edu/courses/archive/spring22/cos226/lectures/51StringSorts.pdf (처방에 제시된 출처, PDF 본문은 직접 확인하지 못함))
  - 원문: "Treat strings as if they had an extra char at end (smaller than any char)."
- [supported] 키 범위가 0 ~ n^c − 1(c는 상수)이면 r = log₂ n으로 O(cn) 선형 시간 (https://opendatastructures.org/ods-python/11_2_Counting_Sort_Radix_So.html (Corollary 11.1))
  - 원문: "If we think, instead, of the elements of the array being in the range {0,…,n^c−1}, and take d=⌈log n⌉ we obtain the following version of Theorem 11.8." (문서에서 글자로 확인하지 못함)
- [supported] IEEE 754 값은 부호 비트를 항상 뒤집고 음수였다면 나머지 비트도 뒤집으면 부호 없는 정수 순서가 실수 순서와 맞음 (https://stereopsis.com/radix.html)
  - 원문: "Always flip the sign bit. If the sign bit was set, flip the other bits too."
