# 출처 기록: operating-system/unit02

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `ad791dc2a9eb`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 54 · 틀림 2 · 조건 빠짐 5 · 과장 1 · 근거 못 찾음 4 · 빠진 개념 1 · 그림 오류 0 · 흐름 2 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 공식 | [signal(7)](https://man7.org/linux/man-pages/man7/signal.7.html) (Linux man-pages 현재판) | 73행 |
| 공식 | [ps(1)](https://man7.org/linux/man-pages/man1/ps.1.html) (procps-ng 현재판) | 184행 |
| 공식 | [credentials(7)](https://man7.org/linux/man-pages/man7/credentials.7.html) (Linux man-pages 현재판) | 180행, 190행 |
| 공식 | [pstree(1)](https://man7.org/linux/man-pages/man1/pstree.1.html) (psmisc 현재판) | 185행 |
| 공식 | [Linux kernel docs: Page Table Isolation (PTI)](https://docs.kernel.org/arch/x86/pti.html) (최신) | 137행 |
| 공식 | [Linux kernel source: kernel/smpboot.c](https://raw.githubusercontent.com/torvalds/linux/master/kernel/smpboot.c) (master) | 188행 |
| 공식 | [Linux kernel source: init/main.c](https://raw.githubusercontent.com/torvalds/linux/master/init/main.c) (master) | 189행 |
| 공식 | [Chromium: Multi-process Architecture](https://www.chromium.org/developers/design-documents/multi-process-architecture/) (현재 게시본) | 직접 근거 아님 |
| 교재 | [Operating System Concepts 9th ed. 공식 슬라이드 Ch.3 Processes](https://www.os-book.com/OS9/slide-dir/PDF-dir/ch3.pdf) (9판 (2013)) | 11행, 15행, 21행, 56행, 57행, 58행, 79행, 83행, 92행, 100행, 101행, 102행, 103행, 104행, 105행, 129행, 149행, 150행, 151행, 170행, 171행, 172행, 174행, 203행 |
| 교재 | [Operating System Concepts 9th ed. 공식 슬라이드 Ch.1 Introduction](https://www.os-book.com/OS9/slide-dir/PDF-dir/ch1.pdf) (9판 (2013)) | 211행, 212행 |
| 교재 | [OSTEP Ch.4 The Abstraction: The Process](https://pages.cs.wisc.edu/~remzi/OSTEP/cpu-intro.pdf) (1.10) | 3행, 28행, 29행, 30행, 42행, 43행, 59행, 60행, 65행, 66행, 67행, 68행, 71행, 86행, 92행, 98행, 115행, 159행 |
| 교재 | [OSTEP Ch.6 Mechanism: Limited Direct Execution](https://pages.cs.wisc.edu/~remzi/OSTEP/cpu-mechanisms.pdf) (1.10) | 44행, 121행, 122행, 125행, 133행 |
| 교재 | [OSTEP Ch.19 Paging: Faster Translations (TLBs)](https://pages.cs.wisc.edu/~remzi/OSTEP/vm-tlbs.pdf) (1.10) | 27행, 32행, 135행, 137행 |
| 교재 | [OSTEP Ch.26 Concurrency: An Introduction](https://pages.cs.wisc.edu/~remzi/OSTEP/threads-intro.pdf) (1.10) | 125행 |
| 교재 | [Mogul & Borg, The Effect of Context Switches on Cache Performance (WRL TN-16)](http://bitsavers.org/pdf/dec/tech_reports/WRL-TN-16.pdf) (1990년 12월 기술 노트) | 134행, 137행 |
| 교재 | [Mogul & Borg, ACM 판 (노트가 링크한 문서)](https://dl.acm.org/doi/pdf/10.1145/106975.106982) (1991) | 직접 근거 아님 (열지 못함) |

## 고칠 곳

- **15행 틀림**: Chrome 브라우저를 두 개 실행하면 두 개의 독립적인 프로세스가 생성된다.
  - Chrome은 하나만 띄워도 브라우저·렌더러 등 여러 프로세스로 나뉘므로, 창 수와 프로세스 수가 같다는 예시를 '같은 프로그램을 터미널 두 곳에서 실행하면 프로세스가 둘'로 바꾸거나 Chrome이 여러 프로세스로 동작한다고 고친다.
  - 원문: "Google Chrome Browser is multiprocess with 3 different types of processes:"
  - 출처: [Operating System Concepts 9th ed. 공식 슬라이드 Ch.3 Processes](https://www.os-book.com/OS9/slide-dir/PDF-dir/ch3.pdf)
- **44행 조건 빠짐**: PCB, 커널 스택(시스템 콜 실행 시 사용)
  - 커널 스택은 타이머 인터럽트 때도 쓰이므로 '시스템 콜·인터럽트 처리 시 사용'으로 고친다.
  - 원문: "The hardware saves its registers (onto its kernel stack) and enters the kernel"
  - 출처: [OSTEP Ch.6 Mechanism: Limited Direct Execution](https://pages.cs.wisc.edu/~remzi/OSTEP/cpu-mechanisms.pdf)
- **56행 틀림**: | **New (생성)** | 프로세스가 생성된 상태 |
  - New는 생성이 끝난 상태가 아니라 '생성되고 있는 중인 상태'로 고친다. 그래야 전이 표의 'New → Ready: 프로세스 생성 완료'와도 맞는다.
  - 원문: "new: The process is being created"
  - 출처: [Operating System Concepts 9th ed. 공식 슬라이드 Ch.3 Processes](https://www.os-book.com/OS9/slide-dir/PDF-dir/ch3.pdf)
- **86행 조건 빠짐**: Suspended는 메모리에 없으므로 외부(운영체제)가 다시 메모리에 적재해 줘야 실행할 수 있다.
  - 여기의 Suspended는 스왑 아웃된 상태를 가리키는 이론 모델의 용어이며, 작업 제어로 잠시 멈춘 프로세스(ps의 T 상태)도 suspend라고 부르지만 스왑 아웃과는 다르다고 한 구절을 덧붙인다.
  - 원문: "most operating systems provide some kind of method to suspend a process (stop it from running for a while) and then resume it"
  - 출처: [OSTEP Ch.4 The Abstraction: The Process](https://pages.cs.wisc.edu/~remzi/OSTEP/cpu-intro.pdf)
- **125행 과장**: 문맥 교환은 CPU가 **다른 프로세스로 전환될 때만** 발생한다.
  - 같은 프로세스의 스레드 사이를 전환할 때도 문맥 교환이 일어나므로 '다른 프로세스나 스레드로 실행이 넘어갈 때 발생한다(스레드는 unit06 참고)'로 고친다.
  - 원문: "if there are two threads that are running on a single processor, when switching from running one (T1) to running the other (T2), a context switch must take place."
  - 출처: [OSTEP Ch.26 Concurrency: An Introduction](https://pages.cs.wisc.edu/~remzi/OSTEP/threads-intro.pdf)
- **137행 조건 빠짐**: 캐시는 보통 물리 주소로 태그되어 있어 문맥 교환 때마다 통째로 비울 필요가 없다.
  - 인용한 논문은 물리 주소 태그와 '프로세스 ID를 붙인 가상 주소 태그' 두 경우를 함께 들므로, '물리 주소나 프로세스 ID로 태그되어 있으면 비울 필요가 없다'로 조건을 맞춘다.
  - 원문: "Cache tags are either physical addresses or virtual addresses with process-ID tags, so the caches need not be flushed on context switches."
  - 출처: [Mogul & Borg, The Effect of Context Switches on Cache Performance (WRL TN-16)](http://bitsavers.org/pdf/dec/tech_reports/WRL-TN-16.pdf)
- **170행 조건 빠짐**: | **장기 스케줄러** (Job Scheduler) | 디스크의 프로세스를 메모리로 적재할지 결정 |
  - 슬라이드는 단기 스케줄러만 있는 시스템도 있다고 하므로, 세 스케줄러가 모든 운영체제에 다 있는 것은 아니라는 한 문장을 표 아래에 넣는다.
  - 원문: "Sometimes the only scheduler in a system"
  - 출처: [Operating System Concepts 9th ed. 공식 슬라이드 Ch.3 Processes](https://www.os-book.com/OS9/slide-dir/PDF-dir/ch3.pdf)
- **188행 조건 빠짐**: 커널이 부팅 중 직접 만들며 `fork`로 생성되지 않는다
  - 앞에서 'CPU마다 하나씩'이라고 했으므로, 정적으로 준비되는 것은 부팅 CPU의 idle 태스크이고 나머지 CPU의 것은 커널이 내부 함수 fork_idle로 복제해 만든다고 구분하거나 이 문장을 뺀다.
  - 원문: "tsk = fork_idle(cpu);"
  - 출처: [Linux kernel source: kernel/smpboot.c](https://raw.githubusercontent.com/torvalds/linux/master/kernel/smpboot.c)

## 빠진 개념

- **장기·중기 스케줄러가 없는 시스템도 있다는 점**: 세 스케줄러를 나란히 설명하면 지금 쓰는 PC에도 셋이 다 있다고 이해하게 된다. 단기 스케줄러만 있는 시스템이 있다는 사실이 바로 이어지는 질문의 답이다.
  - 원문: "Sometimes the only scheduler in a system"
  - 출처: [Operating System Concepts 9th ed. 공식 슬라이드 Ch.3 Processes](https://www.os-book.com/OS9/slide-dir/PDF-dir/ch3.pdf)

## 근거를 찾지 못한 곳

- 29행: C는 프로그래머가 직접 해제, Java·Python은 가비지 컬렉션이 자동 해제
- 83행: **Suspended Ready**: 메모리에서 디스크로 스왑된 Ready 상태
- 103행: | **메모리 관리 정보** | Base/Limit 레지스터, 페이지 테이블, 세그먼트 테이블 |
- 188행: 이름 `swapper`가 남아 있지만 지금은 스와핑과 관계가 없고

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] 같은 프로그램을 터미널 두 곳에서 실행하면 프로세스가 둘이 된다. Chrome처럼 하나만 띄워도 여러 프로세스로 나뉘어 동작하는 프로그램도 있다 (https://www.chromium.org/developers/design-documents/multi-process-architecture/)
  - 원문: "One program can be several processes / Consider multiple users executing the same program (os-book ch3 p5); We refer to the main process that runs the UI and manages renderer and other processes as the "browser process" (chromium.org)"
- [supported] CPU의 실행이 다른 프로세스나 스레드로 넘어갈 때 발생한다 (https://pages.cs.wisc.edu/~remzi/OSTEP/threads-intro.pdf (처방의 인용 기준, 원문 직접 확인 못함))
  - 원문: "when switching from running one (T1) to running the other (T2), a context switch must take place. The context switch between threads is quite similar to the context switch between processes"
- [supported] 시스템 콜·인터럽트 처리 시 사용 (https://pages.cs.wisc.edu/~remzi/OSTEP/cpu-mechanisms.pdf (처방의 인용 기준, 원문 직접 확인 못함))
  - 원문: "the user registers of the running process are implicitly saved by the hardware, using the kernel stack of that process"
- [supported] 프로세스가 생성되고 있는 중인 상태 (https://www.os-book.com/OS9/slide-dir/PDF-dir/ch3.pdf (처방의 인용 기준, 원문 직접 확인 못함))
  - 원문: "new: The process is being created"
- [overstated] 보통 물리 주소로 태그되며, 물리 주소나 프로세스 ID로 태그되어 있으면 비울 필요가 없다 (http://bitsavers.org/pdf/dec/tech_reports/WRL-TN-16.pdf (처방의 인용 기준, 접속 403으로 직접 확인 못함))
  - 원문: "Cache tags are either physical addresses or virtual addresses with process-ID tags, so the caches need not be flushed on context switches."
- [supported] 세 스케줄러가 모든 운영체제에 다 있는 것은 아니며, 단기 스케줄러만 있는 시스템도 있다 (https://www.os-book.com/OS9/slide-dir/PDF-dir/ch3.pdf (처방의 인용 기준, 원문 직접 확인 못함))
  - 원문: "Short-term scheduler (or CPU scheduler) … Sometimes the only scheduler in a system"
- [overstated] 작업 제어로 잠시 멈춘 프로세스는 ps의 T 상태이며 스왑 아웃과 다르다 (https://man7.org/linux/man-pages/man1/ps.1.html (T 상태 확인). suspend라는 호칭은 https://pages.cs.wisc.edu/~remzi/OSTEP/cpu-intro.pdf (처방의 인용 기준))
  - 원문: "T stopped by job control signal (ps(1)); most operating systems provide some kind of method to suspend a process (stop it from running for a while) and then resume it (OSTEP cpu-intro p3)" (문서에서 글자로 확인하지 못함)
- [supported] 같은 프로세스의 스레드끼리 전환할 때는 주소 공간이 그대로라 페이지 테이블을 바꾸지 않는다 (https://pages.cs.wisc.edu/~remzi/OSTEP/threads-intro.pdf (처방의 인용 기준, 검색에서는 같은 내용의 2차 강의 자료만 확인))
  - 원문: "the address space remains the same (i.e., there is no need to switch which page table we are using)"
