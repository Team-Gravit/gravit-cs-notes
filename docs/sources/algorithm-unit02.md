# 출처 기록: algorithm/unit02

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `a56ce730d1ca`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 41 · 조건 빠짐 4 · 과장 1 · 빠진 개념 1 · 그림 오류 1 · 흐름 4 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 공식 | [CPython Objects/listsort.txt](https://raw.githubusercontent.com/python/cpython/main/Objects/listsort.txt) (main) | 127행 |
| 공식 | [Python: Time complexity of operations on built-in types](https://docs.python.org/3/builtins/time-complexity.html) (3.15.3) | 95행, 103행, 113행 |
| 공식 | [Python Sorting Techniques](https://docs.python.org/3/howto/sorting.html) (3.15) | 115행, 117행, 127행 |
| 공식 | [Python Execution model](https://docs.python.org/3/reference/executionmodel.html) (3.15) | 60행 |
| 교재 | [How fast are algorithms reducing the demands on memory? A survey of progress in space complexity](https://arxiv.org/pdf/2511.22084) (arXiv 2511.22084) | 3행, 11행, 15행, 16행, 20행, 28행, 30행, 40행, 43행, 66행, 88행, 144행, 149행, 152행, 180행 |
| 교재 | [Introduction to Algorithms, 3.1 Asymptotic notation (CLRS)](https://www.cs.dartmouth.edu/~ac/Teach/CS19-Winter06/SlidesAndNotes/CLRS-3.1.pdf) (구판 3장 발췌) | 66행, 70행, 71행, 72행, 74행, 80행, 82행 |
| 교재 | [Algorithms 4/e lecture slides: Quicksort (COS 226)](https://www.cs.princeton.edu/courses/archive/spring26/cos226/lectures/23Quicksort.pdf) (Spring 2026) | 18행, 29행, 60행, 125행 |
| 교재 | [Algorithms 4/e lecture slides: Priority Queues and Heapsort (COS 226)](https://www.cs.princeton.edu/courses/archive/spring26/cos226/lectures/24PriorityQueues.pdf) (Spring 2026) | 114행, 125행 |
| 교재 | [Erickson, Algorithms, Ch.3 Dynamic Programming](https://jeffe.cs.illinois.edu/teaching/algorithms/book/03-dynprog.pdf) (1판, 저자 공식 주소) | 31행, 162행, 171행, 178행 |
| 교재 | [Erickson, Algorithms, Ch.5 Basic Graph Algorithms](https://jeffe.cs.illinois.edu/teaching/algorithms/book/05-graphs.pdf) (1판, 저자 공식 주소) | 161행 |
| 교재 | [NIST DADS: in-place sort](https://xlinux.nist.gov/dads/HTML/inplacesort.html) (온라인판) | 18행 |
| 교재 | [Algorithms 4/e: Analysis of Algorithms](https://algs4.cs.princeton.edu/14analysis/) | 직접 근거 아님 (열지 못함) |

## 고칠 곳

- **40행 조건 빠짐**: def reversed_copy(arr):        # 보조 공간 O(n): 새 리스트를 만든다
  - 반환할 결과 리스트를 보조 공간에 넣어 센 값임을 밝히고, 출력을 빼고 세는 정의에서는 O(1)이 된다고 적는다.
  - 원문: "Auxiliary space complexity is the amount of space required during the computation that excludes"
  - 출처: [How fast are algorithms reducing the demands on memory? A survey of progress in space complexity](https://arxiv.org/pdf/2511.22084)
- **88행 과장**: 이 둘은 한쪽을 줄이면 다른 쪽이 늘기 쉬워서 함께 본다.
  - "문제에 따라 한쪽을 줄이면 다른 쪽이 늘 수 있다"로 낮추고, 6절의 피보나치처럼 시간 증가 없이 공간만 줄기도 한다고 맞춘다.
  - 원문: "In our analysis, we find that currently 17% of the problem families in our database have time-"
  - 출처: [How fast are algorithms reducing the demands on memory? A survey of progress in space complexity](https://arxiv.org/pdf/2511.22084)
- **95행 조건 빠짐**: def has_dup_set(arr):          # 시간 O(n), 보조 공간 O(n)
  - 코드 주석과 그림의 "시간 O(n)"을 표처럼 "평균 O(n)"으로 맞추고, 해시 충돌이 몰리면 더 느려진다고 적는다.
  - 원문: "In the worst case, when every key hashes to the same value, each of the _O_(1) operations below instead takes _O_(_n_) time."
  - 출처: [Python: Time complexity of operations on built-in types](https://docs.python.org/3/builtins/time-complexity.html)
- **125행 조건 빠짐**: 평균 O(log n)이며 최악에는 O(n)까지 늘고(unit09 참고)
  - 최악 O(n)은 기본 구현 기준이고, 작은 쪽부터 재귀하고 큰 쪽은 반복으로 처리하면 최악에도 O(log n)으로 묶을 수 있다고 조건을 붙인다.
  - 원문: "recursing on the smaller subarray first"
  - 출처: [Algorithms 4/e lecture slides: Quicksort (COS 226)](https://www.cs.princeton.edu/courses/archive/spring26/cos226/lectures/23Quicksort.pdf)
- **161행 조건 빠짐**: | **재귀를 반복문으로** | 스택 프레임이 쌓이지 않는다 | `sum_loop` |
  - 돌아와서 할 일을 기억해야 하는 재귀(예: DFS)는 반복문으로 바꿔도 직접 만든 스택이 공간을 쓰므로, 그런 기억이 필요 없을 때만 O(1)로 준다고 조건을 붙인다.
  - 원문: "way; the only di erence is that we can actually see the “recursion” stack in the"
  - 출처: [Erickson, Algorithms, Ch.5 Basic Graph Algorithms](https://jeffe.cs.illinois.edu/teaching/algorithms/book/05-graphs.pdf)
- **그림 algorithm/unit02/space-composition.png**: 맨 아래 문구가 본문과 어긋난다. 본문은 입력 배열도 O(n)이라고 하고, 그림 첫 행의 O(1) 보조 공간은 늘지 않는다. "공간 복잡도로 세는 건 입력이 아닌 보조 공간"처럼 세는 대상을 말하는 문구로 바꿔야 한다.

## 빠진 개념

- **출력(결과) 공간을 보조 공간에 넣는지 여부**: 노트는 입력과 보조 공간만 나눈다. 그래서 reversed_copy처럼 반환할 리스트를 만드는 함수가 O(n)인지 O(1)인지 기준이 없다. 결과 배열을 공간 계산에서 빼는 문제를 만나면 바로 헷갈린다.
  - 원문: "These include: input space complexity, output space complexity, auxiliary space complexity, and"
  - 출처: [How fast are algorithms reducing the demands on memory? A survey of progress in space complexity](https://arxiv.org/pdf/2511.22084)

## 근거를 찾지 못한 곳

- 없음

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] 반환할 새 리스트까지 센 값이 O(n)이며, 출력을 빼고 세는 정의에서는 O(1) (https://arxiv.org/pdf/2511.22084 (PDF 본문은 읽지 못해 웹 검색 요약으로 확인))
  - 원문: "Auxiliary space complexity is the amount of space required during the computation that excludes the input and output."
- [supported] 돌아와서 할 일을 기억할 필요가 없을 때만 O(1). DFS처럼 기억해야 하면 직접 만든 스택이 공간을 쓴다 (https://jeffe.cs.illinois.edu/teaching/algorithms/book/05-graphs.pdf (처방이 제시한 출처, 직접 열지 않음))
  - 원문: "This algorithm can be written either recursively or iteratively. It's exactly the same algorithm either way; the only difference is that we can actually see the "recursion" stack in the non-recursive version." (문서에서 글자로 확인하지 못함)
- [supported] 문제에 따라 한쪽을 줄이면 다른 쪽이 늘 수 있다. 피보나치는 반복 횟수를 유지한 채 저장 칸만 줄인다 (https://arxiv.org/pdf/2511.22084 (처방이 제시한 출처, 해당 문장은 직접 확인하지 못함))
  - 원문: "However, some problems may not have one single "best" algorithm for both. Instead, there may be multiple algorithms with a tradeoff in time and space complexity."
- [supported] 평균 O(n). 해시 충돌이 몰리면 셋 연산 하나가 O(n) (https://docs.python.org/3/builtins/time-complexity.html)
  - 원문: "In the worst case, O(1) operations instead take O(n) time, and operations that look up every element degrade accordingly."
- [supported] 최악 O(n)은 기본 구현 기준이고, 작은 쪽만 재귀하고 큰 쪽을 반복 처리하면 최악에도 O(log n) (https://www.cs.princeton.edu/courses/archive/spring26/cos226/lectures/23Quicksort.pdf (직접 열지 않음, 저장소의 notes/algorithm/unit09.md 7절과 일치 확인))
  - 원문: "can guarantee Θ(log n) depth by recursing on the smaller subarray first"
- [not_supported] 셋을 담을 메모리가 부족하고 입력 순서를 바꿔도 될 때 정렬 방식을 고른다 (처방 4절(흐름). 외부 출처 없이 본문의 논리를 바로잡음)
- [supported] 반환할 출력(결과) 공간을 보조 공간에서 빼고 세는 정의가 있다 (https://arxiv.org/pdf/2511.22084 (웹 검색 요약으로 확인))
  - 원문: "Auxiliary space complexity is the amount of space required during the computation that excludes the input and output."
- [supported] Python arr.sort()의 병합용 임시 배열은 최악에 N//2개 포인터다(원래의 O(n) 서술을 확인, 본문에 새 수치는 넣지 않음) (https://raw.githubusercontent.com/python/cpython/main/Objects/listsort.txt)
  - 원문: "timsort can require a temp array containing as many as N//2 pointers, which means as many as 2*N extra bytes on 32-bit boxes."
