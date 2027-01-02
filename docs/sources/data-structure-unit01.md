# 출처 기록: data-structure/unit01

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `4033e363b337`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 49 · 틀림 1 · 조건 빠짐 3 · 과장 4 · 빠진 개념 2 · 그림 오류 0 · 흐름 3 · 인용 불일치 1

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 표준 | [Java Language Specification SE 25, Chapter 10 Arrays](https://docs.oracle.com/javase/specs/jls/se25/html/jls-10.html) (Java SE 25) | 22행, 98행, 148행, 153행, 159행, 165행, 175행, 181행, 192행 |
| 표준 | [Java Virtual Machine Specification SE 25, Chapter 2](https://docs.oracle.com/javase/specs/jvms/se25/html/jvms-2.html) (Java SE 25) | 152행 |
| 표준 | [ISO/IEC 9899:2024 working draft N3220](https://www.open-std.org/jtc1/sc22/wg14/www/docs/n3220.pdf) (C23 (N3220)) | 3행, 14행, 23행, 31행, 137행, 166행 |
| 공식 | [ArrayList (Java SE 25 API)](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/ArrayList.html) (Java SE 25) | 109행, 113행, 169행 |
| 공식 | [Arrays (Java SE 25 API)](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/Arrays.html) (Java SE 25) | 직접 근거 아님 |
| 공식 | [Collections (Java SE 25 API)](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/Collections.html) (Java SE 25) | 72행, 76행, 77행, 190행 |
| 공식 | [TreeMap (Java SE 25 API)](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/TreeMap.html) (Java SE 25) | 73행 |
| 공식 | [Python Design and History FAQ: How are lists implemented in CPython?](https://docs.python.org/3/faq/design.html) (Python 3 현재 문서) | 19행, 35행, 86행, 109행, 123행 |
| 공식 | [Python: Time complexity of operations on built-in types](https://docs.python.org/3/builtins/time-complexity.html) (Python 3 현재 문서) | 3행, 44행, 61행, 71행, 87행, 88행, 89행, 191행, 193행 |
| 공식 | [Python bisect module](https://docs.python.org/3/library/bisect.html) (Python 3 현재 문서) | 78행 |
| 공식 | [Julia Manual: Performance Tips](https://docs.julialang.org/en/v1/manual/performance-tips/) (v1 현재 문서) | 138행 |
| 공식 | [Julia Manual: Noteworthy Differences from other Languages](https://docs.julialang.org/en/v1/manual/noteworthy-differences/) (v1 현재 문서) | 13행 |
| 공식 | [MATLAB Array Indexing](https://www.mathworks.com/help/matlab/math/array-indexing.html) (현재 문서) | 직접 근거 아님 |
| 교재 | [Open Data Structures (Java), 2.1 ArrayStack](https://opendatastructures.org/ods-java/2_1_ArrayStack_Fast_Stack_O.html) (Java edition) | 24행, 25행, 40행, 46행, 52행, 98행, 113행 |
| 교재 | [CS:APP 3e 공식 강의 슬라이드: The Memory Hierarchy](https://www.cs.cmu.edu/afs/cs/academic/class/15213-f15/www/lectures/11-memory-hierarchy.pdf) (3판, 2015 가을) | 127행 |
| 교재 | [CS:APP 3e 공식 강의 슬라이드: Cache Memories](https://www.cs.cmu.edu/afs/cs/academic/class/15213-f15/www/lectures/12-cache-memories.pdf) (3판, 2015 가을) | 20행, 119행, 140행, 143행 |
| 교재 | [Algorithms 4e: Analysis of Algorithms](https://algs4.cs.princeton.edu/14analysis/) (4판) | 직접 근거 아님 (열지 못함) |
| 교재 | [Computer Science: An Interdisciplinary Approach, 4.1 Performance](https://introcs.cs.princeton.edu/java/41analysis/) (미상) | 직접 근거 아님 (열지 못함) |

## 고칠 곳

- **13행 조건 빠짐**: **0**부터 시작하는 인덱스로 구분한다
  - C, Java, Python 등은 0부터 시작하지만 9절에 나오는 Julia처럼 1부터 시작하는 언어도 있다고 조건을 붙인다.
  - 원문: "In Julia, indexing of arrays, strings, etc. is 1-based not 0-based."
  - 출처: [Julia Manual: Noteworthy Differences from other Languages](https://docs.julialang.org/en/v1/manual/noteworthy-differences/)
- **22행 과장**: 원소 외 저장 공간이 없다 | 다음 원소를 가리키는 링크가 필요 없다
  - '원소마다 링크를 저장할 공간이 들지 않는다'로 바꿔, Java 배열의 길이처럼 배열 전체에 한 번 붙는 정보까지 없다고 읽히지 않게 한다.
  - 원문: "The public final field length, which contains the number of components of the array."
  - 출처: [Java Language Specification SE 25, Chapter 10 Arrays](https://docs.oracle.com/javase/specs/jls/se25/html/jls-10.html)
- **23행 조건 빠짐**: 크기 고정               | 연속 공간이어야 해서 뒤쪽을 늘릴 수 없다 (7절)
  - 바로 뒤 메모리가 비어 있다는 보장이 없어 일반적으로 늘릴 수 없다고 쓰고, C의 동적 할당은 realloc이 같은 자리에서 늘릴 수도 있음을 7절에 짧게 덧붙인다.
  - 원문: "The realloc function returns a pointer to the new object (which may have the same value as a pointer to the old object), or a null pointer if the new object has not been allocated."
  - 출처: [ISO/IEC 9899:2024 working draft N3220](https://www.open-std.org/jtc1/sc22/wg14/www/docs/n3220.pdf)
- **113행 조건 빠짐**: n개를 넣는 동안 복사한 원소는 1 + 2 + 4 + … + n/2 < n개다
  - 이 식은 용량 1에서 시작하고 n이 2의 거듭제곱일 때만 맞으므로(n=5면 1+2+4=7번 복사) 그 조건을 적거나 '복사 합계는 2n보다 작다'로 바꾼다.
- **123행 과장**: for num in arr:   # 순서대로 읽으면 캐시 적중이 이어진다
  - Python list에서 연속인 것은 참조뿐이고 정수 객체는 흩어질 수 있으므로, 예시를 값이 직접 이어지는 C나 Java의 int 배열로 바꾼다.
  - 원문: "The implementation uses a contiguous array of references to other objects, and keeps a pointer to this array and the array’s length in a list head structure."
  - 출처: [Python Design and History FAQ: How are lists implemented in CPython?](https://docs.python.org/3/faq/design.html)
- **127행 틀림**: 인접한 데이터를 가까운 시간에 쓰면 캐시를 잘 쓰는 성질을 **공간 지역성**이라 한다
  - 공간 지역성은 '가까운 주소의 데이터가 가까운 시간 안에 함께 쓰이는 경향'이라고 정의하고, 캐시를 잘 쓰는 것은 그 결과로 적는다.
  - 원문: "Items with nearby addresses tend to be referenced close together in time" (문서에서 글자로 확인하지 못함)
  - 출처: [CS:APP 3e 공식 강의 슬라이드: The Memory Hierarchy](https://www.cs.cmu.edu/afs/cs/academic/class/15213-f15/www/lectures/11-memory-hierarchy.pdf)
- **152행 과장**: 한 행 안은 연속이지만 **행끼리 이어진다는 보장은 없다**
  - '한 행 안은 보통 연속으로 놓이지만'으로 낮춰, 행 안의 연속도 명세가 보장하는 것이 아니라 일반적인 JVM 구현임을 드러낸다.
  - 원문: "The Java Virtual Machine does not mandate any particular internal structure for objects."
  - 출처: [Java Virtual Machine Specification SE 25, Chapter 2](https://docs.oracle.com/javase/specs/jvms/se25/html/jvms-2.html)
- **191행 과장**: 빈 칸이 있는 배열의 끝에 넣으면 O(1)이다. 앞·중간에 넣을 때만 O(n)
  - '만'을 빼고, 가득 찬 동적 배열은 끝에 넣을 때도 복사 때문에 그 한 번은 O(n)이라고 맞춘다.
  - 원문: "An individual operation may occasionally be O(n) when the underlying storage is resized, but this cost is spread over many operations, depending on the history of the container."
  - 출처: [Python: Time complexity of operations on built-in types](https://docs.python.org/3/builtins/time-complexity.html)

## 빠진 개념

- **동적 배열의 크기(size)와 용량(capacity) 구분**: 3절 그림과 7절이 '용량'을 쓰고 4절은 '크기 4로 갱신'이라고 하지만 둘의 차이를 설명하지 않는다. 언제 복사가 일어나는지와 빈 칸이 왜 생기는지가 이 구분에서 나온다.
  - 원문: "The capacity is the size of the array used to store the elements in the list. It is always at least as large as the list size."
  - 출처: [ArrayList (Java SE 25 API)](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/ArrayList.html)
- **행 우선 2차원 배열의 주소 계산(시작 주소 + (i × 열 수 + j) × 원소 크기)**: 2절에서 1차원 주소 공식을 배운 뒤 9절에서 1차원으로 펴서 저장한다고 하면 a[i][j]를 어떻게 O(1)에 찾는지가 바로 이어지는 질문이다. 안쪽 i 순회가 N개씩 건너뛰는 이유도 이 식으로 설명된다.
  - 원문: "Then i is adjusted according to the type of x, which conceptually entails multiplying i by the size of the object to which the pointer points, namely an array of five int objects."
  - 출처: [ISO/IEC 9899:2024 working draft N3220](https://www.open-std.org/jtc1/sc22/wg14/www/docs/n3220.pdf)

## 근거를 찾지 못한 곳

- 없음

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] C, Java, Python 등은 0부터, Julia처럼 1부터 시작하는 언어도 있음 (10절 유효 인덱스에도 '0부터인 언어에서' 조건 추가) (https://docs.julialang.org/en/v1/manual/noteworthy-differences/)
  - 원문: "In Julia, indexing of arrays, strings, etc. is 1-based not 0-based."
- [overstated] Java int 배열 예시로 교체. Python list는 연속인 것이 참조뿐이라 객체는 흩어질 수 있음 (https://docs.python.org/3/faq/design.html (감사관 인용, 직접 열지 않음))
  - 원문: "The implementation uses a contiguous array of references to other objects"
- [not_supported] 원소마다 드는 링크 공간이 없다 (https://docs.oracle.com/javase/specs/jls/se25/html/jls-10.html (감사관 인용, 직접 열지 않음))
- [overstated] 바로 뒤 메모리가 비었다는 보장이 없어 일반적으로 못 늘림. C의 realloc은 가능하면 같은 자리에서 늘림 (https://en.cppreference.com/w/c/memory/realloc.html)
  - 원문: "expanding or contracting the existing area pointed to by ptr, if possible."
- [not_supported] 용량 1에서 2배씩 늘리면 복사 합계는 2n보다 작음 (https://opendatastructures.org/ods-java/2_1_ArrayStack_Fast_Stack_O.html (감사관 인용, 직접 열지 않음))
  - 원문: "the total time spent during all calls to resize() is O(m)" (문서에서 글자로 확인하지 못함)
- [supported] 가까운 주소의 데이터가 가까운 시간 안에 함께 쓰이는 경향이 공간 지역성이며, 캐시를 잘 쓰는 것은 그 결과 (https://www.cs.cornell.edu/courses/cs3410/2026sp/notes/caches.html)
  - 원문: "it is likely to access nearby values in memory"
- [not_supported] 한 행 안은 보통 연속으로 놓임 (https://docs.oracle.com/javase/specs/jvms/se25/html/jvms-2.html (감사관 인용, 직접 열지 않음))
  - 원문: "The Java Virtual Machine does not mandate any particular internal structure for objects."
- [supported] '만'이 있던 표를 삭제하고, 가득 찬 동적 배열의 끝 삽입은 그 한 번이 O(n)이라고 명시 (https://docs.python.org/3/builtins/time-complexity.html (감사관 인용, 직접 열지 않음))
  - 원문: "An individual operation may occasionally be O(n) when the underlying storage is resized, but this cost is spread over many operations"
- [supported] 크기(size)는 실제 원소 수, 용량(capacity)은 잡아 둔 칸 수이며 용량은 크기 이상 (https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/ArrayList.html)
  - 원문: "The capacity is the size of the array used to store the elements in the list. It is always at least as large as the list size."
- [not_supported] 행 우선 2차원 배열의 a[i][j] 주소는 시작 주소 + (i × 열 수 + j) × 원소 크기 (https://en.cppreference.com/w/c/language/array.html (행 우선 배치만 확인, 식은 그 배치와 1차원 주소식에서 도출))
  - 원문: "with row-major layout"
- [supported] C의 realloc은 가능하면 기존 영역을 늘리고, 아니면 새 블록을 할당해 복사 (https://en.cppreference.com/w/c/memory/realloc.html)
  - 원문: "allocating a new memory block of size new_size bytes, copying memory area with size equal the lesser of the new and the old sizes, and freeing the old block."
