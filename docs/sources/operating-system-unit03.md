# 출처 기록: operating-system/unit03

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `7a09015a6563`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 53 · 틀림 1 · 조건 빠짐 5 · 과장 1 · 빠진 개념 1 · 그림 오류 1 · 흐름 6 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 공식 | [syscall(2)](https://man7.org/linux/man-pages/man2/syscall.2.html) (Linux man-pages (man7.org 현재판)) | 34행, 38행, 39행, 43행 |
| 공식 | [signal(7)](https://man7.org/linux/man-pages/man7/signal.7.html) (Linux man-pages (man7.org 현재판)) | 129행, 130행, 133행, 134행 |
| 공식 | [read(2)](https://man7.org/linux/man-pages/man2/read.2.html) (Linux man-pages (man7.org 현재판)) | 위치 못 찾음·그림, 131행, 135행, 145행, 156행, 160행 |
| 공식 | [errno(3)](https://man7.org/linux/man-pages/man3/errno.3.html) (Linux man-pages (man7.org 현재판)) | 113행, 114행, 115행, 117행, 131행 |
| 공식 | [intro(2)](https://man7.org/linux/man-pages/man2/intro.2.html) (Linux man-pages (man7.org 현재판)) | 3행, 109행 |
| 공식 | [syscalls(2)](https://man7.org/linux/man-pages/man2/syscalls.2.html) (Linux man-pages (man7.org 현재판)) | 16행, 18행, 43행, 70행 |
| 공식 | [malloc(3)](https://man7.org/linux/man-pages/man3/malloc.3.html) (Linux man-pages (man7.org 현재판)) | 100행, 103행 |
| 공식 | [mallopt(3)](https://man7.org/linux/man-pages/man3/mallopt.3.html) (Linux man-pages (man7.org 현재판)) | 100행 |
| 공식 | [vdso(7)](https://man7.org/linux/man-pages/man7/vdso.7.html) (Linux man-pages (man7.org 현재판)) | 96행 |
| 공식 | [exec(3)](https://man7.org/linux/man-pages/man3/exec.3.html) (Linux man-pages (man7.org 현재판)) | 67행, 76행 |
| 공식 | [sleep(3)](https://man7.org/linux/man-pages/man3/sleep.3.html) (Linux man-pages (man7.org 현재판)) | 101행 |
| 공식 | [fork(2)](https://man7.org/linux/man-pages/man2/fork.2.html) (Linux man-pages (man7.org 현재판)) | 75행 |
| 공식 | [mmap(2)](https://man7.org/linux/man-pages/man2/mmap.2.html) (Linux man-pages (man7.org 현재판)) | 73행 |
| 공식 | [setbuf(3)](https://man7.org/linux/man-pages/man3/setbuf.3.html) (Linux man-pages (man7.org 현재판)) | 99행 |
| 공식 | [Seccomp BPF (SECure COMPuting with filters)](https://docs.kernel.org/userspace-api/seccomp_filter.html) (Linux kernel docs 현재판) | 28행 |
| 교재 | [OSTEP ch.6 Mechanism: Limited Direct Execution](https://pages.cs.wisc.edu/~remzi/OSTEP/cpu-mechanisms.pdf) (1.10) | 3행, 15행, 17행, 24행, 26행, 28행, 34행, 57행, 85행, 88행 |
| 교재 | [Study Guide to Accompany Operating System Concepts, 10th Ed.](https://www.os-book.com/OS10/study-guide/Study-Guide.pdf) (10th edition) | 34행, 53행, 54행, 55행, 63행, 68행, 69행, 71행 |
| 교재 | [xv6: a simple, Unix-like teaching operating system](https://pdos.csail.mit.edu/6.1810/2024/xv6/book-riscv-rev4.pdf) (rev4 (2024)) | 25행, 28행, 34행, 41행 |
| 교재 | [Operating System Concepts 10th ed. slides (index)](https://codex.cs.yale.edu/avi/os-book/OS10/slide-dir/index.html) (10th edition) | 직접 근거 아님 (열지 못함) |

## 고칠 곳

- **26행 조건 빠짐**: 한 프로그램이 멈추면 시스템 전체가 멈춘다 | 커널만 CPU 배분을 결정한다
  - 표의 열 제목이 '시스템 콜로 막는 방법'이라 CPU 독점도 시스템 콜이 막는 것으로 읽히므로, 이 행에는 커널이 타이머 인터럽트로 CPU를 되찾는다고 적고 unit04를 참조시킨다.
  - 원문: "The answer turns out to be simple and was discovered by a number of people building computer systems many years ago: a timer interrupt"
  - 출처: [OSTEP ch.6 Mechanism: Limited Direct Execution](https://pages.cs.wisc.edu/~remzi/OSTEP/cpu-mechanisms.pdf)
- **28행 과장**: 사용자 프로그램이 커널에 들어가는 길은 **정해진 입구(시스템 콜 번호)** 하나뿐이다
  - '프로그램이 스스로 커널 서비스를 요청하는 길은 정해진 입구로 제한된다'로 좁히고, 예외와 인터럽트로도 커널에 진입하며 그 입구 역시 커널이 정한다고 덧붙인다.
  - 원문: "A trap may occur while executing in user space if the user program makes a system call (ecall instruction), or does something illegal, or if a device interrupts."
  - 출처: [xv6: a simple, Unix-like teaching operating system](https://pdos.csail.mit.edu/6.1810/2024/xv6/book-riscv-rev4.pdf)
- **67행 조건 빠짐**: `fork()`, `exec` 계열, `wait()`, `exit()`, `getpid()`
  - Linux에서 실제 시스템 콜은 execve()이고 execl·execvp 같은 exec 계열은 그 위의 라이브러리 함수라고 짧게 밝힌다.
  - 원문: "layered on top of execve(2)."
  - 출처: [exec(3)](https://man7.org/linux/man-pages/man3/exec.3.html)
- **96행 조건 빠짐**: 버퍼에 모았다가 한 번에 내려보내 줄인다 | 호출할 때마다 모드 전환
  - Linux의 gettimeofday()나 x86-64의 time()처럼 vDSO로 제공되는 일부 호출은 커널에 들어가지 않고 처리될 수 있으므로 '대부분'이나 '원칙적으로'를 붙인다.
  - 원문: "Now a call to gettimeofday(2) changes from a system call to a normal function call and a few memory accesses."
  - 출처: [vdso(7)](https://man7.org/linux/man-pages/man7/vdso.7.html)
- **100행 조건 빠짐**: glibc는 기본 128 kB 이상의 큰 블록을 `mmap`으로 받는다(`mallopt(3)`으로 조정)
  - 128 kB는 초깃값이고, mmap으로 받은 큰 블록을 해제하면 glibc가 임계값을 자동으로 올릴 수 있다고 적는다.
  - 원문: "Note: Nowadays, glibc uses a dynamic mmap threshold by default."
  - 출처: [mallopt(3)](https://man7.org/linux/man-pages/man3/mallopt.3.html)
- **위치 못 찾음·그림 틀림**: EINTR은 실패가 아니라 다시 하라는 신호
  - EINTR도 -1을 반환하는 실패이지만 데이터를 읽기 전에 시그널로 끊긴 것이라 보통 재시도하면 된다고 고치고, 6-1절 첫 문장의 '실패가 아닌데도'도 함께 맞춘다.
  - 원문: "On error, -1 is returned, and errno is set to indicate the error."
  - 출처: [read(2)](https://man7.org/linux/man-pages/man2/read.2.html)
- **134행 조건 빠짐**: `read`, `write`, `wait` 계열 같은 호출은 자동으로 재시작된다
  - SO_RCVTIMEO 같은 타임아웃을 건 소켓의 입출력은 SA_RESTART여도 재시작되지 않는다는 예외를 덧붙인다.
  - 원문: ""Input" socket interfaces, when a timeout (SO_RCVTIMEO) has been set on the socket using setsockopt(2)"
  - 출처: [signal(7)](https://man7.org/linux/man-pages/man7/signal.7.html)
- **그림 operating-system/unit03/eintr-retry.png**: 맨 아래 문구 'EINTR은 실패가 아니라 다시 하라는 신호'는 ③의 -1 반환, 본문의 '에러는 -1'과 모순된다. '실패지만 재시도하면 되는 경우'로 바꿔야 한다. 또 ③은 SA_RESTART 없이 등록한 핸들러일 때의 결과이므로 그 조건을 표시해야 한다(SA_RESTART면 read는 자동 재시작될 수 있다).

## 빠진 개념

- **커널의 원래 반환값(음수 에러 번호)을 래퍼가 -1과 errno로 바꾸는 과정**: 6절은 '래퍼가 -1을 반환하고 errno에 저장한다'고만 한다. 커널이 무엇을 돌려주고 errno는 누가 채우는지가 바로 이어지는 질문이며, 라이브러리와 커널의 역할 구분도 여기서 분명해진다.
  - 원문: "the wrapper copies the absolute value into the errno variable, and returns -1"
  - 출처: [intro(2)](https://man7.org/linux/man-pages/man2/intro.2.html)

## 근거를 찾지 못한 곳

- 없음

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] CPU 배분은 커널만 결정하며 타이머 인터럽트로 CPU를 되찾는다 (unit04 참고). 표의 열 제목은 '커널이 막는 방법'으로 바꿈. (https://pages.cs.wisc.edu/~remzi/OSTEP/cpu-mechanisms.pdf (처방의 인용에 의존, PDF 본문은 직접 읽지 못함))
  - 원문: "This decision is made by a part of the operating system known as the scheduler / The addition of a timer interrupt gives the OS the ability to run again on a CPU even if processes act in a non-cooperative fashion."
- [supported] 프로그램이 스스로 커널 서비스를 요청하는 길은 정해진 입구로 제한된다. 예외와 인터럽트로도 커널에 들어가며 그 입구도 커널이 정한다. (https://pdos.csail.mit.edu/6.1810/2024/xv6/book-riscv-rev4.pdf (처방의 인용에 의존, 직접 열지 않음))
  - 원문: "enters the kernel at an entry point specified by the kernel / A trap may occur while executing in user space if the user program makes a system call (ecall instruction), or does something illegal, or if a device interrupts."
- [supported] 둘 다 -1을 반환하는 실패지만 다시 시도하면 되는 경우다. EINTR은 데이터를 읽기 전에 시그널에 끊긴 것이다. (https://man7.org/linux/man-pages/man2/read.2.html)
  - 원문: "On error, -1 is returned, and errno is set to indicate the error. / The call was interrupted by a signal before any data was read; see signal(7)."
- [supported] read·write가 시그널에 끊기는 것은 느린 장치에서다. (wait 등 다른 호출도 중단될 수 있어 범위를 read·write로 좁힘) (https://man7.org/linux/man-pages/man7/signal.7.html)
  - 원문: "A "slow" device is one where the I/O call may block for an indefinite time, for example, a terminal, pipe, or socket. / Note that a (local) disk is not a slow device according to this definition;"
- [supported] 타임아웃(SO_RCVTIMEO 등)을 건 소켓 입출력은 SA_RESTART여도 재시작되지 않는다는 예외를 덧붙임. (https://man7.org/linux/man-pages/man7/signal.7.html)
  - 원문: ""Input" socket interfaces, when a timeout (SO_RCVTIMEO) has been set on the socket using setsockopt(2)"
- [supported] Linux의 실제 시스템 콜은 execve()이고 execl()·execvp() 등은 그 위의 라이브러리 함수라고 밝힘. (https://man7.org/linux/man-pages/man3/exec.3.html)
  - 원문: "The functions described in this manual page are layered on top of execve(2)."
- [supported] 원칙적으로 호출할 때마다 전환되며, vDSO가 제공하는 일부 호출(gettimeofday(), x86-64의 time())은 커널에 들어가지 않고 처리될 수 있다. (https://man7.org/linux/man-pages/man7/vdso.7.html)
  - 원문: "Now a call to gettimeofday(2) changes from a system call to a normal function call and a few memory accesses."
- [supported] 128 kB는 초깃값이며, 큰 블록을 해제하면 임계값이 자동으로 올라갈 수 있다. (https://man7.org/linux/man-pages/man3/mallopt.3.html)
  - 원문: "The initial value of the threshold is 128*1024, / the threshold is adjusted upward to the size of the freed block."
- [supported] 저장한 값은 strerror()에 넘기고, perror()는 현재 errno를 읽으므로 실패 직후 바로 부를 때만 쓴다. (처방 4항(흐름). perror()가 현재 errno를 쓴다는 것은 표준 동작이며 perror(3)은 이번에 따로 조회하지 않음)
  - 원문: "Thus, if a failing call is not immediately followed by a call to perror(), the value of errno should be saved." (문서에서 글자로 확인하지 못함)
- [supported] Linux 시스템 콜은 대부분 실패하면 음수 에러 번호를 돌려주고, 래퍼가 부호를 뗀 값을 errno에 저장한 뒤 -1을 반환한다. (https://man7.org/linux/man-pages/man2/intro.2.html)
  - 원문: "On error, most system calls return a negative error number / the wrapper copies the absolute value into the errno variable, and returns -1 as the return value of the wrapper."
- [supported] 시스템 콜의 모드 전환은 문맥 교환과 다르며, 다른 프로세스로 바꿀지는 별도의 결정이다. (https://pages.cs.wisc.edu/~remzi/OSTEP/cpu-mechanisms.pdf (처방의 출처, PDF 본문은 직접 읽지 못함))
  - 원문: "Now that the OS has regained control, whether cooperatively via a system call, or more forcefully via a timer interrupt, a decision has to be made: whether to continue running the currently-running process, or switch to a different one."
- [supported] Linux의 gettimeofday()와 x86-64의 time()은 vDSO로 제공된다. (https://man7.org/linux/man-pages/man7/vdso.7.html)
  - 원문: "One frequently used system call is gettimeofday(2)."
- [supported] execl()·execvp() 같은 exec 계열은 execve() 위의 라이브러리 함수다. (https://man7.org/linux/man-pages/man3/exec.3.html)
  - 원문: "The functions described in this manual page are layered on top of execve(2)."
- [supported] 타임아웃을 건 소켓 입출력은 SA_RESTART여도 EINTR로 끝난다. (https://man7.org/linux/man-pages/man7/signal.7.html)
  - 원문: "never restarted after being interrupted by a signal handler, regardless of the use of SA_RESTART"
