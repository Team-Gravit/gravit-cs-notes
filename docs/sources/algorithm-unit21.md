# 출처 기록: algorithm/unit21

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `52cc88a91680`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 38 · 틀림 1 · 조건 빠짐 3 · 과장 1 · 근거 못 찾음 2 · 빠진 개념 2 · 그림 오류 0 · 흐름 4 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 공식 | [CPython Objects/listsort.txt](https://raw.githubusercontent.com/python/cpython/main/Objects/listsort.txt) (main) | 168행 |
| 공식 | [Python documentation: Time complexity of built-in types](https://docs.python.org/3/builtins/time-complexity.html) (3.x 현재판) | 168행 |
| 공식 | [Python documentation: bisect](https://docs.python.org/3/library/bisect.html) (3.x 현재판) | 127행 |
| 공식 | [Python documentation: itertools](https://docs.python.org/3/library/itertools.html) (3.x 현재판) | 직접 근거 아님 |
| 교재 | [Competitive Programmer's Handbook (Antti Laaksonen)](https://cses.fi/book/book.pdf) (저자 공식 PDF, 전체 296쪽) | 3행, 11행, 12행, 13행, 14행, 22행, 26행, 27행, 29행, 31행, 43행, 44행, 49행, 55행, 66행, 69행, 71행, 77행, 83행, 87행, 93행, 121행, 127행, 129행, 166행, 176행, 180행, 184행, 190행, 209행, 210행, 218행, 221행, 225행, 226행, 227행, 228행, 229행 |
| 교재 | [Algorithms, 4th Edition: 1.4 Analysis of Algorithms](https://algs4.cs.princeton.edu/14analysis/) | 직접 근거 아님 (열지 못함) |

## 고칠 곳

- **3행 틀림**: 거의 겹치는 구간의 합을 매번 처음부터 다시 구한다
  - 모든 구간의 합을 매번 처음부터 더하면 O(n³)이고 직전 합에 원소 하나를 더해 가면 O(n²)임을 구분해, 바로 뒤의 '이중 반복문 O(n²)'과 10절 표의 O(n²)에 설명을 맞춘다.
  - 원문: "The time complexity of the algorithm is O(n3), because it consists of three nested loops that go through the input."
  - 출처: [Competitive Programmer's Handbook (Antti Laaksonen)](https://cses.fi/book/book.pdf)
- **12행 조건 빠짐**: | `start`, `end`가 모두 왼쪽에서 오른쪽으로 | 원소가 모두 **양수** |
  - 양수 조건은 구간 합 문제의 전제이므로 '구간을 늘리고 줄일 때 조건이 한 방향으로만 변함 (구간 합이면 원소가 양수)'로 적어, 같은 방향 방식 전체의 조건으로 읽히지 않게 한다.
  - 원문: "consider a problem where we are given an array of n positive integers and a target sum x, and we want to find a subarray whose sum is x"
  - 출처: [Competitive Programmer's Handbook (Antti Laaksonen)](https://cses.fi/book/book.pdf)
- **168행 조건 빠짐**: 해시 셋으로도 O(n²)에 풀 수 있지만
  - 해시 셋 방식의 O(n²)은 평균 기준이라고 '평균'을 붙인다.
  - 원문: "In the worst case, when every key hashes to the same value, each of the _O_(1) operations below instead takes _O_(_n_) time."
  - 출처: [Python documentation: Time complexity of built-in types](https://docs.python.org/3/builtins/time-complexity.html)
- **168행 조건 빠짐**: 정렬 + 투 포인터는 추가 공간 O(1)에 정렬된 이웃 값만 건너뛰면 중복이 처리된다
  - O(1)은 정렬에 드는 공간과 결과 목록을 뺀 값이며, 위 코드의 `nums.sort()`는 최대 O(n) 임시 공간을 쓸 수 있다고 밝힌다.
  - 원문: "timsort can require a temp array containing as many as N//2 pointers"
  - 출처: [CPython Objects/listsort.txt](https://raw.githubusercontent.com/python/cpython/main/Objects/listsort.txt)
- **218행 과장**: 포인터가 되돌아가지 않아 이동 총합이 2n이다
  - 2절과 같이 '이동 총합이 최대 2n'으로 적는다.
  - 원문: "Since both the left and right pointer move O(n) steps during the algorithm, the algorithm works in O(n) time."
  - 출처: [Competitive Programmer's Handbook (Antti Laaksonen)](https://cses.fi/book/book.pdf)

## 빠진 개념

- **윈도우 최솟값·최댓값은 합처럼 빼고 더해 갱신할 수 없고 단조 덱이 필요함**: 5절은 나가는 원소를 빼면 된다고만 설명해, 최솟값이 윈도우에서 빠질 때 어떻게 하는지가 바로 이어지는 질문이 된다. 교재는 이를 독립된 절로 다룬다.
  - 원문: "We maintain a queue where each element is larger than the previous element, and the first element always corresponds to the minimum element inside the window."
  - 출처: [Competitive Programmer's Handbook (Antti Laaksonen)](https://cses.fi/book/book.pdf)
- **누적 합 + 해시 테이블이 음수에서도 되는 이유**: 4절과 10절에서 대안으로 두 번 내세우지만 동작 원리가 없다. 구간 합은 누적 합 두 개의 차이므로 `현재 누적 합 - target`이 앞에 몇 번 나왔는지 조회하면 되고 단조성이 필요 없다는 설명이 빠졌다.
  - 원문: "Since the prefix sum array contains all values of sumq(0,k), we can calculate any value of sumq(a,b) in O(1) time"
  - 출처: [Competitive Programmer's Handbook (Antti Laaksonen)](https://cses.fi/book/book.pdf)

## 근거를 찾지 못한 곳

- 71행: 이 경우 **누적 합 + 해시 테이블** 방식을 사용한다
- 87행: 가변 크기 슬라이딩 윈도우는 같은 방향 투 포인터와 사실상 같은 기법이고

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] 모든 구간의 합을 매번 처음부터 더하면 O(n³), 직전 합에 원소 하나를 더해 가면 O(n²). 10절 표의 설명도 맞춤 (https://cses.fi/book/book.pdf (처방 인용, 원문 직접 확인 못 함))
  - 원문: "The time complexity of the algorithm is O(n3), because it consists of three nested loops ... calculating the sum at the same time when the right end of the subarray moves ... After this change, the time complexity is O(n2)."
- [supported] 구간을 늘리고 줄일 때 조건이 한 방향으로만 변함 (구간 합이면 원소가 양수) (https://cses.fi/book/book.pdf (처방 인용, 원문 직접 확인 못 함))
  - 원문: "we are given an array of n positive integers and a target sum x ... Both pointers can move to one direction only, which ensures that the algorithm works efficiently."
- [supported] 정렬과 결과 목록을 뺀 추가 공간이 O(1)이며, nums.sort()는 최대 O(n) 임시 공간을 쓸 수 있음 (https://raw.githubusercontent.com/python/cpython/main/Objects/listsort.txt)
  - 원문: "timsort can require a temp array containing as many as N//2 pointers"
- [supported] 해시 셋 방식은 평균 O(n²) (https://docs.python.org/3/builtins/time-complexity.html)
  - 원문: "The times listed for dict objects are average-case times ... In the worst case, O(1) operations instead take O(n) time"
- [supported] 해당 문장이 있던 오해 표는 삭제했고, 2절에는 '최대 2n'으로 남아 있음 (https://cses.fi/book/book.pdf (처방 인용, 원문 직접 확인 못 함))
  - 원문: "Since both the left and right pointer move O(n) steps during the algorithm, the algorithm works in O(n) time."
- [supported] 연속 구간의 끝을 한 칸씩 밀며 갱신하고, 폭은 고정이거나 조건에 따라 변함 (처방의 흐름 지적 (노트 5절과의 정합성))
  - 원문: "two pointers move in the same direction to maintain a specific range or "window" of elements ... it isn't required for the subarray to have constant size" (문서에서 글자로 확인하지 못함)
- [supported] 합이 정확히 target인 구간을 찾거나 셀 때로 한정. 'K 이상' 문제는 다른 방법이 필요 (구간 합 = 누적 합의 차라는 정의에서 도출 (외부 원문 확인 안 함))
  - 원문: "At each index i, we can count the number of prefixes with sum equal to prefixSum[i] − x." (문서에서 글자로 확인하지 못함)
- [supported] 윈도우 최솟값·최댓값은 빼고 더해 갱신할 수 없고, 단조 덱을 쓰면 전체 O(n) (https://cp-algorithms.com/data_structures/stack_queue_modification.html)
  - 원문: "we will keep the queue in nondecreasing order (i.e. the smallest value will be stored in the head) ... the complexity of the whole algorithm will be O(n)"
- [supported] 오른쪽 끝마다 '현재 누적 합 - target'의 이전 등장 횟수를 조회하면(누적 합 0을 먼저 넣음) 음수가 있어도 합이 target인 구간을 셀 수 있음 (누적 합 정의에서 도출. 처방은 https://cses.fi/book/book.pdf 를 제시했으나 원문 직접 확인 못 함)
  - 원문: "At each index i, we can count the number of prefixes with sum equal to prefixSum[i] − x. This will ensure that we can remove a prefix from our current prefix to build a subarray with sum x." (문서에서 글자로 확인하지 못함)
- [supported] 교재에 따라 슬라이딩 윈도우는 고정 크기에만 쓰고 가변 구간은 투 포인터라 부름 (https://cses.fi/book/book.pdf (처방 근거, 원문 직접 확인 못 함))
  - 원문: "A sliding window is a constant-size subarray that moves from left to right through the array."
- [supported] [2,3,1,2,4,3], K=7에서 최소 길이가 4, 3, 2로 갱신됨 (노트의 min_subarray_len 코드를 손으로 추적)
  - 원문: "while window_sum >= target: answer = min(answer, end - start + 1)" (문서에서 글자로 확인하지 못함)
