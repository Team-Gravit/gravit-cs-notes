# 출처 기록: operating-system/unit05

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `15ab983fb8ef`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 56 · 틀림 1 · 조건 빠짐 2 · 과장 2 · 근거 못 찾음 1 · 빠진 개념 2 · 그림 오류 0 · 흐름 2 · 인용 불일치 1

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 표준 | [POSIX.1-2024 mq_receive()](https://pubs.opengroup.org/onlinepubs/9799919799/functions/mq_receive.html) (POSIX.1-2024) | 196행 |
| 표준 | [POSIX.1-2024 exec](https://pubs.opengroup.org/onlinepubs/9799919799/functions/exec.html) (POSIX.1-2024) | 62행, 75행 |
| 표준 | [POSIX.1-2024 _exit()](https://pubs.opengroup.org/onlinepubs/9799919799/functions/_exit.html) (POSIX.1-2024) | 23행 |
| 공식 | [fork(2)](https://man7.org/linux/man-pages/man2/fork.2.html) (Linux man-pages 6.20 (2026-06-05)) | 33행, 29행, 48행, 50행, 52행 |
| 공식 | [execve(2)](https://man7.org/linux/man-pages/man2/execve.2.html) (현재판) | 58행, 62행, 64행, 85행 |
| 공식 | [exec(3)](https://man7.org/linux/man-pages/man3/exec.3.html) (현재판) | 70행, 71행, 72행, 73행 |
| 공식 | [wait(2)](https://man7.org/linux/man-pages/man2/wait.2.html) (현재판) | 131행, 132행, 134행, 147행, 149행 |
| 공식 | [signal(7)](https://man7.org/linux/man-pages/man7/signal.7.html) (현재판) | 121행, 147행, 228행, 232행, 233행, 234행, 235행, 236행, 237행, 238행, 239행, 240행, 242행, 244행 |
| 공식 | [pipe(7)](https://man7.org/linux/man-pages/man7/pipe.7.html) (현재판) | 168행, 183행, 184행, 190행 |
| 공식 | [mq_overview(7)](https://man7.org/linux/man-pages/man7/mq_overview.7.html) (현재판) | 196행 |
| 공식 | [_exit(2)](https://man7.org/linux/man-pages/man2/_exit.2.html) (현재판) | 109행, 110행 |
| 공식 | [PR_SET_CHILD_SUBREAPER(2const)](https://man7.org/linux/man-pages/man2/PR_SET_CHILD_SUBREAPER.2const.html) (현재판) | 151행 |
| 공식 | [unix(7)](https://man7.org/linux/man-pages/man7/unix.7.html) (현재판) | 182행, 210행 |
| 공식 | [signal(2)](https://man7.org/linux/man-pages/man2/signal.2.html) (현재판) | 121행, 144행 |
| 공식 | [msgop(2) (msgsnd, msgrcv)](https://man7.org/linux/man-pages/man2/msgop.2.html) (현재판) | 196행 |
| 공식 | [shm_overview(7)](https://man7.org/linux/man-pages/man7/shm_overview.7.html) (현재판) | 162행 |
| 공식 | [sigqueue(3)](https://man7.org/linux/man-pages/man3/sigqueue.3.html) (현재판) | 228행 |
| 공식 | [exit(3)](https://man7.org/linux/man-pages/man3/exit.3.html) (현재판) | 134행 |
| 공식 | [glibc manual: Process Creation Example](https://sourceware.org/glibc/manual/latest/html_node/Process-Creation-Example.html) (latest) | 113행 |
| 공식 | [abort(3)](https://man7.org/linux/man-pages/man3/abort.3.html) (현재판) | 119행 |
| 공식 | [kill(2)](https://man7.org/linux/man-pages/man2/kill.2.html) (현재판) | 136행 |

## 고칠 곳

- **121행 조건 빠짐**: 0으로 나누기(Division by zero, SIGFPE) 등
  - 정수를 0으로 나눌 때의 이야기이며 x86처럼 일부 아키텍처에서만 SIGFPE가 발생한다는 조건을 붙인다.
  - 원문: "On some architectures it will generate a SIGFPE signal."
  - 출처: [signal(2)](https://man7.org/linux/man-pages/man2/signal.2.html)
- **144행 조건 빠짐**: signal(SIGCHLD, on_sigchld);
  - signal()로 핸들러를 등록하면 시스템마다 동작이 달라지므로 예제를 sigaction()으로 바꾼다.
  - 원문: "The only portable use of signal() is to set a signal's disposition to SIG_DFL or SIG_IGN."
  - 출처: [signal(2)](https://man7.org/linux/man-pages/man2/signal.2.html)
- **151행 과장**: 입양자는 입양한 자식이 끝나면 wait로 정리하므로 고아는 좀비를 남기지 않는다
  - init은 자동으로 wait하지만 subreaper는 SIGCHLD를 받아 wait할 수 있게 될 뿐이므로, 입양자가 wait를 호출해야 좀비가 남지 않는다고 고친다.
  - 원문: "and will be able to wait(2) on the process to discover its termination status."
  - 출처: [PR_SET_CHILD_SUBREAPER(2const)](https://man7.org/linux/man-pages/man2/PR_SET_CHILD_SUBREAPER.2const.html)
- **182행 과장**: **부모-자식 같은 관련 프로세스끼리만 쓴다**
  - 유닉스 도메인 소켓으로 fd를 넘기는 예외가 있으므로 '만 쓴다'를 '보통 관련 프로세스끼리 쓴다'로 낮춘다.
  - 원문: "Send or receive a set of open file descriptors from another process."
  - 출처: [unix(7)](https://man7.org/linux/man-pages/man7/unix.7.html)
- **196행 틀림**: 메시지에 타입(우선순위)을 붙여 선택적으로 수신할 수 있다
  - 타입과 우선순위를 나누어, System V 큐는 타입으로 골라 받고 POSIX 큐는 우선순위가 가장 높은 메시지부터 받는다고 고친다.
  - 원문: "The mq_receive() function shall receive the oldest of the highest priority message(s) from the message queue"
  - 출처: [POSIX.1-2024 mq_receive()](https://pubs.opengroup.org/onlinepubs/9799919799/functions/mq_receive.html)

## 빠진 개념

- **부모가 종료 상태를 읽는 방법 (waitpid의 status 인자와 WIFEXITED·WEXITSTATUS·WIFSIGNALED)**: 노트는 좀비가 남는 이유를 부모가 종료 상태를 읽어야 하기 때문이라고 설명하지만, 예제는 모두 NULL을 넘겨서 정상 종료와 시그널 종료를 어떻게 구분하는지 답이 없다.
  - 원문: "returns true if the child terminated normally, that is, by calling exit(3) or _exit(3), or by returning from main()."
  - 출처: [wait(2)](https://man7.org/linux/man-pages/man2/wait.2.html)
- **읽는 쪽이 모두 닫힌 파이프에 쓰면 SIGPIPE**: 쓰기 끝이 모두 닫히면 EOF라는 설명에서 바로 반대 경우의 질문이 이어지는데 답이 없다. 안 쓰는 끝을 닫아야 하는 나머지 이유이기도 하다.
  - 원문: "then a write will cause a SIGPIPE signal to be generated for the calling process." (문서에서 글자로 확인하지 못함)
  - 출처: [pipe(7)](https://man7.org/linux/man-pages/man7/pipe.7.html)

## 근거를 찾지 못한 곳

- 162행: 매핑한 뒤에는 커널을 거치지 않고 읽고 쓰므로 가장 빠르다

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] 핸들러는 동작이 시스템마다 다른 signal() 대신 sigaction()으로 등록 (https://man7.org/linux/man-pages/man2/signal.2.html)
  - 원문: "the behavior of signal() varies across UNIX versions, and has also varied historically across different versions of Linux. Avoid its use: use sigaction(2) instead."
- [supported] System V 큐는 타입으로 골라 받고, POSIX 큐는 우선순위가 가장 높은 메시지부터 받는다. 선택 표는 '경계·타입(우선순위)'로 수정 (https://man7.org/linux/man-pages/man2/msgop.2.html , https://man7.org/linux/man-pages/man7/mq_overview.7.html)
  - 원문: "msgop(2): "If msgtyp is greater than 0, then the first message in the queue of type msgtyp is read" / mq_overview(7): "messages are always delivered to the receiving process highest priority first.""
- [supported] 정수를 0으로 나누기는 x86처럼 일부 아키텍처에서 SIGFPE (https://man7.org/linux/man-pages/man2/signal.2.html)
  - 원문: "signal(2): "On some architectures it will generate a SIGFPE signal." / 리눅스 arch/x86/kernel/traps.c: DO_ERROR_INFO(X86_TRAP_DE, SIGFPE, "divide error", ...)"
- [supported] init은 자동으로 wait하지만, subreaper는 SIGCHLD를 받아 직접 wait해야 좀비가 남지 않는다 (https://man7.org/linux/man-pages/man2/PR_SET_CHILD_SUBREAPER.2const.html (처방의 인용을 따름, 직접 열지 않음))
  - 원문: "wait(2): "init(1) automatically performs a wait to remove the zombies." / PR_SET_CHILD_SUBREAPER: "it is the subreaper process that will receive a SIGCHLD signal and will be able to wait(2) on the process to discover its termination status."" (문서에서 글자로 확인하지 못함)
- [supported] 보통 관련 프로세스끼리 쓴다. 유닉스 도메인 소켓으로 fd를 넘기는 방법도 있다 (https://man7.org/linux/man-pages/man7/unix.7.html (처방의 인용을 따름, 직접 열지 않음))
  - 원문: "pipe(7): "Pipes can be used to create a communication channel between related processes" / unix(7) SCM_RIGHTS: "Send or receive a set of open file descriptors from another process."" (문서에서 글자로 확인하지 못함)
- [supported] 복사 비용이 없어 대체로 빠르다 (처방 2항: 속도 비교 근거를 찾지 못해 표현을 낮춤)
  - 원문: "Oracle System Interface Guide: "The fastest way for processes to communicate is directly, through a shared segment of memory."" (문서에서 글자로 확인하지 못함)
- [supported] 읽기 끝이 모두 닫힌 파이프에 write하면 SIGPIPE가 발생하고, 이를 무시하면 write가 EPIPE로 실패한다 (https://man7.org/linux/man-pages/man7/pipe.7.html (직접 확인))
  - 원문: "a write(2) will cause a SIGPIPE signal to be generated for the calling process. If the calling process is ignoring this signal, then write(2) fails with the error EPIPE."
- [supported] WIFEXITED·WEXITSTATUS로 정상 종료 코드를, WIFSIGNALED·WTERMSIG로 종료시킨 시그널 번호를 읽는다 (https://man7.org/linux/man-pages/man2/wait.2.html (직접 확인))
  - 원문: "WIFEXITED: "returns true if the child terminated normally, that is, by calling exit(3) or _exit(3), or by returning from main()." / WTERMSIG: "returns the number of the signal that caused the child process to terminate.""
- [supported] init은 입양한 좀비를 자동으로 wait한다 (https://man7.org/linux/man-pages/man2/wait.2.html (페이지를 조회했으나 이 문장의 인용은 결과에서 확인하지 못함))
  - 원문: "If a parent process terminates, then its "zombie" children (if any) are adopted by init(1), ... init(1) automatically performs a wait to remove the zombies."
- [overstated] SA_RESTART는 핸들러 때문에 끊긴 시스템 콜을 자동 재시작하게 한다 (일부 호출은 예외) (일반적인 POSIX 지식, 이번 작업에서 문서를 열어 확인하지 않음: https://man7.org/linux/man-pages/man7/signal.7.html)
  - 원문: "sigaction(2): "making certain system calls restartable across signals" / signal(7): "The following interfaces are never restarted after being interrupted by a signal handler"" (문서에서 글자로 확인하지 못함)
- [supported] SIGCHLD는 자식이 끝나거나 중지되는 등 상태가 바뀌면 커널이 부모에게 보낸다 (원래 노트의 '자식의 상태 변화' 설명을 풀어 쓴 것, 별도 문서 확인 없음)
  - 원문: "signal(7): "SIGCHLD P2001 Ign Child stopped, terminated, or continued"" (문서에서 글자로 확인하지 못함)
