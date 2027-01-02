# 출처 기록: algorithm/unit06

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `0042bf1452dd`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 41 · 조건 빠짐 2 · 과장 1 · 빠진 개념 2 · 그림 오류 0 · 흐름 3 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 공식 | [NIST Dictionary of Algorithms and Data Structures: selection sort](https://xlinux.nist.gov/dads/HTML/selectionSort.html) (현재 게시본) | 93행, 95행, 96행, 108행 |
| 공식 | [Linux Kernel Documentation: UBI File System](https://docs.kernel.org/filesystems/ubifs.html) (현재 게시본) | 110행 |
| 교재 | [Algorithms 4판 공식 강의 슬라이드 2.1 Elementary Sorts (Sedgewick & Wayne, Princeton COS 226)](https://www.cs.princeton.edu/courses/archive/fall25/cos226/lectures/21ElementarySorts.pdf) (2025 가을 (Last updated 9/16/25)) | 3행, 9행, 13행, 15행, 21행, 23행, 45행, 49행, 51행, 61행, 63행, 67행, 69행, 77행, 104행 |
| 교재 | [Algorithms 4판 공식 강의 슬라이드 2.1 Elementary Sorts (안정성·역전 포함판)](https://www.cs.princeton.edu/courses/archive/spring15/cos226/lectures/21ElementarySorts.pdf) (2015 봄) | 78행, 88행, 106행 |
| 교재 | [Data Structures and Algorithm Analysis in C++ (Clifford A. Shaffer) 7.2, 7.6, 7.8](https://people.cs.vt.edu/~shaffer/Book/C++3elatest.pdf) (Edition 3.2 계열, 저자 공식 주소) | 3행, 14행, 17행, 21행, 25행, 27행, 36행, 37행, 41행, 50행, 53행, 62행, 65행, 69행, 79행, 105행, 110행 |
| 교재 | [Algorithms 4판 공식 강의 슬라이드 2.4 Priority Queues](https://www.cs.princeton.edu/courses/archive/spring15/cos226/lectures/24PriorityQueues.pdf) (2015 봄) | 108행 |
| 교재 | [Algorithms 4판 booksite 2.1 Elementary Sorts](https://algs4.cs.princeton.edu/21elementary/) | 직접 근거 아님 (열지 못함) |

## 고칠 곳

- **27행 과장**: **자료 이동 횟수가 미리 정해져 있다**: 회전당 교환이 최대 1번이라 전체 최대 n-1번이다
  - 노트의 구현은 제자리면 교환을 생략해 횟수가 입력에 따라 0~n-1로 달라지므로, 미리 정해진 것은 횟수가 아니라 '상한'이라고 고친다.
  - 원문: "avoid a swap in the case where record i is already in position i."
  - 출처: [Data Structures and Algorithm Analysis in C++ (Clifford A. Shaffer) 7.2, 7.6, 7.8](https://people.cs.vt.edu/~shaffer/Book/C++3elatest.pdf)
- **79행 조건 빠짐**: **교환이 적으니 항상 빠르다** | 시간은 비교가 지배한다
  - '비교와 교환의 단가가 비슷하면 시간은 비교가 지배한다'로 조건을 붙여, 레코드가 커서 교환이 비싼 경우를 말하는 5절 팁과 맞춘다.
  - 원문: "advantageous when the cost to do a swap is high, for example, when the elements"
  - 출처: [Data Structures and Algorithm Analysis in C++ (Clifford A. Shaffer) 7.2, 7.6, 7.8](https://people.cs.vt.edu/~shaffer/Book/C++3elatest.pdf)
- **110행 조건 빠짐**: 쓸 때마다 수명이 닳는 EEPROM·플래시 메모리처럼 **쓰기 비용이 큰 환경**에서 유용하다
  - 플래시는 값 하나를 고쳐 써도 블록 전체를 지워야 하고 마모도 소거 횟수로 세므로, 플래시를 빼고 '큰 레코드를 옮길 때'나 EEPROM 같은 예로 바꾼다.
  - 원문: "The whole eraseblock has to be erased before it becomes possible to re-write its contents."
  - 출처: [Linux Kernel Documentation: UBI File System](https://docs.kernel.org/filesystems/ubifs.html)

## 빠진 개념

- **불변식: 회전 i가 끝나면 앞 i+1칸은 전체에서 가장 작은 i+1개가 정렬된 상태다**: 노트는 확정된 값이 '다시 움직이지 않는다'고만 하고 이유를 말하지 않는다. 앞 구간이 뒤의 모든 값 이하라는 점이 정확성의 근거이고, 마지막 원소가 자동 확정되는 이유도 여기서 나온다.
  - 원문: "smallest i + 1 elements…"
  - 출처: [Algorithms 4판 공식 강의 슬라이드 2.1 Elementary Sorts (Sedgewick & Wayne, Princeton COS 226)](https://www.cs.princeton.edu/courses/archive/fall25/cos226/lectures/21ElementarySorts.pdf)
- **교환 생략 검사(min_idx != i)의 득실**: 노트는 검사를 넣은 구현과 최선 0번만 말해 검사가 늘 이득으로 읽힌다. 매 회전 검사 비용이 아낀 교환보다 클 수 있고, 교환이 비쌀 때 의미가 있다는 점이 바로 이어지는 질문이다.
  - 원문: "swapping in this situation. But it usually takes more time to do the tests than would be saved by"
  - 출처: [Data Structures and Algorithm Analysis in C++ (Clifford A. Shaffer) 7.2, 7.6, 7.8](https://people.cs.vt.edu/~shaffer/Book/C++3elatest.pdf)

## 근거를 찾지 못한 곳

- 없음

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] 비교와 교환의 단가가 비슷하면 시간은 비교가 지배한다 (https://people.cs.vt.edu/~shaffer/Book/C++3elatest.pdf (처방의 인용문 기준, 본문은 직접 읽지 못함))
  - 원문: "This measure is usually closely related to the running time for the algorithm ... However, in some cases records might be so large that their physical movement might take a significant fraction of the total running time."
- [supported] 플래시를 빼고, EEPROM처럼 쓸 때마다 수명이 닳는 저장 장치나 큰 레코드를 옮기는 경우로 바꿈 (https://docs.kernel.org/filesystems/ubifs.html)
  - 원문: "Selection Sort is particularly advantageous when the cost to do a swap is high, for example, when the elements are long strings or other large records." (문서에서 글자로 확인하지 못함)
- [supported] 확정 구간이 회전마다 앞에서부터 늘고, ④회전 뒤에는 마지막 64까지 함께 확정됨 (tools/diagram/src/algorithm/unit06/selection-rounds.svg (④에서 두 칸이 초록으로 늘어남))
  - 원문: "④ 25가 이미 제자리 → 교환 없음 / 초록 = 확정, 보라 = 이번 회전에 밀려난 값" (문서에서 글자로 확인하지 못함)
- [supported] 정렬이 덜 끝날 수 있다 (이미 정렬된 입력은 적게 돌려도 정렬 상태) (논리적 확인(외부 출처 없음))
  - 원문: "at end of iteration i: sorted / smallest i + 1 elements…" (문서에서 글자로 확인하지 못함)
- [supported] 회전 i가 끝나면 앞 i+1칸은 전체에서 가장 작은 i+1개가 정렬된 상태다 (https://www.cs.princeton.edu/courses/archive/fall25/cos226/lectures/21ElementarySorts.pdf (처방의 출처. PDF 본문은 직접 읽지 못했고, 알고리즘 동작에서 바로 따라오는 성질))
  - 원문: "at end of iteration i: sorted / smallest i + 1 elements…"
- [supported] 교환 생략 검사는 매 회전 비용이 들어 아낀 교환보다 클 수 있고, 교환이 비쌀 때 의미가 있다 (https://people.cs.vt.edu/~shaffer/Book/C++3elatest.pdf (처방의 출처, 본문은 직접 읽지 못함))
  - 원문: "One could put in a test to avoid swapping in this situation. But it usually takes more time to do the tests than would be saved by avoiding such swaps."
- [supported] [4, 1, 2, 3]은 회전마다 교환해 3번(n-1) 교환한다 (노트의 코드를 손으로 추적)
  - 원문: "if min_idx != i: arr[i], arr[min_idx] = arr[min_idx], arr[i]" (문서에서 글자로 확인하지 못함)
- [supported] 안정 정렬은 값이 같은 원소의 원래 순서를 유지하는 정렬이고, 역전 쌍은 앞의 값이 뒤의 값보다 큰 쌍이다 (일반적인 정의(외부 출처를 새로 확인하지 않음))
  - 원문: "A sorting algorithm is said to be stable if it does not change the relative ordering of records with identical key values." (문서에서 글자로 확인하지 못함)
