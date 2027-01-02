# 출처 기록: operating-system/unit10

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `9ba371696167`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 38 · 틀림 2 · 옛 정보 1 · 조건 빠짐 3 · 과장 1 · 근거 못 찾음 1 · 빠진 개념 2 · 그림 오류 0 · 흐름 4 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 표준 | [JVM Specification SE 21, §2.5.2 Java Virtual Machine Stacks](https://docs.oracle.com/javase/specs/jvms/se21/html/jvms-2.html) (SE 21) | 73행 |
| 공식 | [getrlimit(2) — Linux manual page](https://man7.org/linux/man-pages/man2/getrlimit.2.html) (현재 웹판) | 73행 |
| 공식 | [malloc(3) — Linux manual page](https://man7.org/linux/man-pages/man3/malloc.3.html) (현재 웹판) | 74행 |
| 공식 | [pthreads(7) — Linux manual page](https://man7.org/linux/man-pages/man7/pthreads.7.html) (현재 웹판) | 직접 근거 아님 |
| 교재 | [OSTEP Ch.17 Free-Space Management](https://pages.cs.wisc.edu/~remzi/OSTEP/vm-freespace.pdf) (1.10) | 54행, 56행, 109행, 111행, 131행, 132행 |
| 교재 | [OSTEP Ch.16 Segmentation](https://pages.cs.wisc.edu/~remzi/OSTEP/vm-segmentation.pdf) (1.10) | 142행 |
| 교재 | [OSTEP Ch.15 Mechanism: Address Translation](https://pages.cs.wisc.edu/~remzi/OSTEP/vm-mechanism.pdf) (2008–23) | 98행, 142행 |
| 교재 | [OSTEP Ch.13 The Abstraction: Address Spaces](https://pages.cs.wisc.edu/~remzi/OSTEP/vm-intro.pdf) (1.10) | 36행, 40행, 42행, 45행, 88행 |
| 교재 | [OSTEP Ch.14 Interlude: Memory API](https://pages.cs.wisc.edu/~remzi/OSTEP/vm-api.pdf) (1.10) | 53행, 54행, 57행 |
| 교재 | [OSTEP Ch.21 Beyond Physical Memory: Mechanisms](https://pages.cs.wisc.edu/~remzi/OSTEP/vm-beyondphys.pdf) (1.10) | 직접 근거 아님 |
| 교재 | [Operating System Concepts 공식 슬라이드 Ch.8 Main Memory](https://www.os-book.com/OS9/slide-dir/PDF-dir/ch8.pdf) (9판 (2013)) | 21행, 84행, 85행, 86행, 94행, 99행, 110행, 117행, 118행, 119행, 121행, 138행, 139행, 142행, 150행, 154행 |
| 교재 | [Operating System Concepts 공식 슬라이드 Ch.3 Processes](https://www.os-book.com/OS9/slide-dir/PDF-dir/ch3.pdf) (9판 (2013)) | 32행, 41행, 43행 |
| 교재 | [Operating System Concepts 공식 슬라이드 Ch.1 Introduction](https://www.os-book.com/OS9/slide-dir/PDF-dir/ch1.pdf) (9판 (2013)) | 17행, 22행, 23행, 24행 |
| 교재 | [OSTEP Ch.26 Concurrency: An Introduction](https://pages.cs.wisc.edu/~remzi/OSTEP/threads-intro.pdf) (1.10) | 65행 |
| 교재 | [Operating System Concepts 공식 슬라이드 Ch.9 Main Memory](https://www.os-book.com/OS10/slide-dir/PPTX-dir/ch9.pptx) (10판) | 직접 근거 아님 (열지 못함) |

## 고칠 곳

- **57행 틀림**: | **한계에 닿으면** | 스택 오버플로 | 메모리 부족, 누수 |
  - 누수는 한계에 닿은 결과가 아니라 한계에 닿게 만드는 원인이므로 힙 칸을 '메모리 부족(할당 실패)'으로 바꾸고 누수는 §2-3에서 원인으로만 설명한다.
  - 원문: "slowly leaking memory even- tually leads one to run out of memory"
  - 출처: [OSTEP Ch.14 Interlude: Memory API](https://pages.cs.wisc.edu/~remzi/OSTEP/vm-api.pdf)
- **65행 과장**: 스레드들은 코드·데이터·힙을 공유하고 스택만 스레드마다 따로 가진다
  - '메모리 영역 중에서는 스택만 따로 가진다(레지스터와 PC도 스레드마다 따로다)'처럼 범위를 메모리 영역으로 한정한다.
  - 원문: "Each thread has its own private set of registers it uses for computation"
  - 출처: [OSTEP Ch.26 Concurrency: An Introduction](https://pages.cs.wisc.edu/~remzi/OSTEP/threads-intro.pdf)
- **73행 조건 빠짐**: 스택 오버플로, 프로세스 비정상 종료
  - C 같은 네이티브 프로그램은 보통 SIGSEGV로 종료되고 Java는 해당 스레드에 StackOverflowError가 던져진다고 환경을 구분한다.
  - 원문: "If the computation in a thread requires a larger Java Virtual Machine stack than is permitted, the Java Virtual Machine throws a `StackOverflowError`."
  - 출처: [JVM Specification SE 21, §2.5.2 Java Virtual Machine Stacks](https://docs.oracle.com/javase/specs/jvms/se21/html/jvms-2.html)
- **74행 조건 빠짐**: 물리 메모리 부족 → 스와핑 증가로 느려짐 → 끝내 할당 실패
  - 마지막 단계를 '할당 실패 또는 운영체제의 강제 종료(Linux의 OOM killer)'로 넓힌다.
  - 원문: "In case it turns out that the system is out of memory, one or more processes will be killed by the OOM killer."
  - 출처: [malloc(3) — Linux manual page](https://man7.org/linux/man-pages/man3/malloc.3.html)
- **110행 조건 빠짐**: 전체를 훑어야 한다. 아주 작은 조각이 남는다
  - '빈 공간 목록이 크기순으로 정렬돼 있지 않으면 전체를 훑어야 한다'로 조건을 붙인다.
  - 원문: "Best-fit: Allocate the smallest hole that is big enough; must search entire list, unless ordered by size"
  - 출처: [Operating System Concepts 공식 슬라이드 Ch.8 Main Memory](https://www.os-book.com/OS9/slide-dir/PDF-dir/ch8.pdf)
- **142행 틀림**: 세그먼테이션이 내부 단편화를 해결한다는 말은 오해다
  - 세그먼테이션은 고정 칸에서 생기는 내부 단편화는 피하지만 외부 단편화가 생긴다고 고치고, 해결 방법 표의 '해결하지 못함'도 '내부(대신 외부 단편화가 생김)'로 맞춘다.
  - 원문: "to try to better utilize physical memory and avoid internal fragmentation. Our first attempt will be a slight generalization of base and bounds known as segmentation"
  - 출처: [OSTEP Ch.15 Mechanism: Address Translation](https://pages.cs.wisc.edu/~remzi/OSTEP/vm-mechanism.pdf)
- **150행 옛 정보**: 당장 쓰지 않는 프로세스를 디스크의 스왑 공간으로 내보내고(swap out)
  - 프로세스를 통째로 내보내는 것은 전통적인 방식이고, 현대 운영체제는 주로 페이지 단위로 내보낸다는 한 문장을 더한다(자세한 것은 unit11 참고).
  - 원문: "Standard swapping not used in modern operating systems"
  - 출처: [Operating System Concepts 공식 슬라이드 Ch.8 Main Memory](https://www.os-book.com/OS9/slide-dir/PDF-dir/ch8.pdf)

## 빠진 개념

- **메모리 보호 (베이스·한계 레지스터로 다른 프로세스 영역 접근 막기)**: 여러 프로세스를 한 메모리에 나눠 넣는다고 하면 서로의 영역을 건드리지 못하게 하는 방법이 바로 궁금해지는데 답이 없다. 실행 타임 바인딩이 하드웨어를 요구하는 이유도 함께 설명된다.
  - 원문: "CPU must check every memory access generated in user mode to be sure it is between base and limit for that user"
  - 출처: [Operating System Concepts 공식 슬라이드 Ch.8 Main Memory](https://www.os-book.com/OS9/slide-dir/PDF-dir/ch8.pdf)
- **빈 공간(hole)이 생기고 합쳐지는 과정 (종료 시 반환, 인접 빈 공간 병합)**: 배치 전략이 빈 공간이 이미 여러 개인 상태에서 시작해, 왜 조각이 생기는지와 이웃한 조각은 합쳐진다는 점이 빠져 있다. 병합으로도 떨어진 조각은 못 합치므로 압축이 필요하다는 흐름이 이어진다.
  - 원문: "Process exiting frees its partition, adjacent free partitions combined"
  - 출처: [Operating System Concepts 공식 슬라이드 Ch.8 Main Memory](https://www.os-book.com/OS9/slide-dir/PDF-dir/ch8.pdf)

## 근거를 찾지 못한 곳

- 54행: | **할당 방식** | 스택 포인터만 이동 |

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] 힙이 한계에 닿으면 메모리 부족(할당 실패). 누수는 한계에 닿게 만드는 원인 (https://pages.cs.wisc.edu/~remzi/OSTEP/vm-api.pdf (처방 인용, 직접 열지 않음))
  - 원문: "slowly leaking memory eventually leads one to run out of memory (OSTEP vm-api p6)" (문서에서 글자로 확인하지 못함)
- [overstated] 세그먼테이션은 고정 칸의 내부 단편화는 피하지만 외부 단편화가 생긴다 (https://pages.cs.wisc.edu/~remzi/OSTEP/vm-mechanism.pdf (처방 인용, 직접 열지 않음))
  - 원문: "avoiding the huge potential waste of memory between logical segments / if we have a large but sparsely-used heap all in one logical segment, the entire heap must still reside in memory (OSTEP vm-segmentation p10)" (문서에서 글자로 확인하지 못함)
- [supported] 프로세스 단위는 전통적 방식이고 현대 운영체제는 주로 페이지 단위로 내보낸다 (https://www.os-book.com/OS9/slide-dir/PDF-dir/ch8.pdf (처방 인용, PDF 본문 읽지 못함))
  - 원문: "Standard swapping not used in modern operating systems / But modified version common (ch8 p18)" (문서에서 글자로 확인하지 못함)
- [supported] 메모리 영역 중에서는 스택만 따로 가진다. 레지스터와 PC도 스레드마다 따로다 (https://pages.cs.wisc.edu/~remzi/OSTEP/threads-intro.pdf (처방 인용, 직접 열지 않음))
  - 원문: "Instead of a single stack in the address space, there will be one per thread (OSTEP threads-intro p2)" (문서에서 글자로 확인하지 못함)
- [supported] C 같은 네이티브 프로그램은 보통 SIGSEGV로 종료하고, Java는 해당 스레드에 StackOverflowError가 던져진다 (https://man7.org/linux/man-pages/man2/getrlimit.2.html (직접 확인), https://docs.oracle.com/javase/specs/jvms/se21/html/jvms-2.html (처방 인용))
  - 원문: "Upon reaching this limit, a SIGSEGV signal is generated. (getrlimit(2), RLIMIT_STACK)" (문서에서 글자로 확인하지 못함)
- [supported] 할당 실패 또는 운영체제의 강제 종료(Linux의 OOM killer) (https://man7.org/linux/man-pages/man3/malloc.3.html (처방 인용, 직접 열지 않음))
  - 원문: "In case it turns out that the system is out of memory, one or more processes will be killed by the OOM killer. (malloc(3))" (문서에서 글자로 확인하지 못함)
- [supported] 빈 공간 목록이 크기순으로 정렬돼 있지 않으면 전체를 훑어야 한다 (Worst Fit도 같음) (https://www.os-book.com/OS9/slide-dir/PDF-dir/ch8.pdf (처방 인용, PDF 본문 읽지 못함))
  - 원문: "Best-fit: ... must search entire list, unless ordered by size / Worst-fit: Allocate the largest hole; must also search entire list (ch8 p24)" (문서에서 글자로 확인하지 못함)
- [supported] 메모리 위치 순서로 100, 83, 88, 88, 174KB (값은 같고 순서만 맞춤) (노트 예시의 계산)
  - 원문: "노트 예시: 빈 공간 100, 500, 200, 300, 600KB / 요청 212, 417, 112, 426KB" (문서에서 글자로 확인하지 못함)
- [supported] 베이스 레지스터(시작 물리 주소)와 한계 레지스터(크기)로 접근마다 검사하고, 벗어나면 트랩이 걸리며, 레지스터는 커널 모드에서만 바꾼다 (https://www.os-book.com/OS9/slide-dir/PDF-dir/ch8.pdf (처방 지정, 본문 읽지 못함). 웹 검색 요약의 대학 강의 자료로 대조)
  - 원문: "Base register contains value of smallest physical address / Limit register contains range of logical addresses – each logical address must be less than the limit register (ch8 p21)" (문서에서 글자로 확인하지 못함)
- [supported] 프로세스가 끝나면 그 자리는 빈 공간이 되고 인접한 빈 공간과 합친다 (https://www.os-book.com/OS9/slide-dir/PDF-dir/ch8.pdf (본문 읽지 못함). 웹 검색 요약의 대학 강의 자료로 대조)
  - 원문: "Process exiting frees its partition, adjacent free partitions combined (ch8 p23)" (문서에서 글자로 확인하지 못함)
- [supported] 일반적으로 First Fit과 Best Fit이 속도와 공간 활용에서 Worst Fit보다 낫다 (https://www.os-book.com/OS9/slide-dir/PDF-dir/ch8.pdf (본문 읽지 못함). 웹 검색 요약으로 대조)
  - 원문: "First-fit and best-fit better than worst-fit in terms of speed and storage utilization (ch8 p24)" (문서에서 글자로 확인하지 못함)
- [supported] GC 언어에서도 메모리 누수가 생기며, 자세한 이유는 lang-java unit02로 참조 (https://pages.cs.wisc.edu/~remzi/OSTEP/vm-api.pdf (처방 인용, 직접 열지 않음))
  - 원문: "if you still have a reference to some chunk of memory, no garbage collector will ever free it, and thus memory leaks remain a problem even in more modern languages (OSTEP vm-api p6)" (문서에서 글자로 확인하지 못함)
