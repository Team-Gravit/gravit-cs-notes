# 출처 기록: operating-system/unit08

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `14731b003196`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 55 · 틀림 1 · 조건 빠짐 1 · 과장 1 · 근거 못 찾음 2 · 빠진 개념 1 · 그림 오류 1 · 흐름 3 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 표준 | [POSIX pthread_cond_wait](https://pubs.opengroup.org/onlinepubs/9799919799/functions/pthread_cond_wait.html) (Issue 8 (2024)) | 120행, 136행 |
| 표준 | [POSIX pthread_cond_signal / broadcast](https://pubs.opengroup.org/onlinepubs/9799919799/functions/pthread_cond_signal.html) (Issue 8 (2024)) | 121행 |
| 표준 | [POSIX pthread_mutex_lock / unlock](https://pubs.opengroup.org/onlinepubs/9799919799/functions/pthread_mutex_lock.html) (Issue 8 (2024)) | 직접 근거 아님 |
| 표준 | [POSIX sem_wait](https://pubs.opengroup.org/onlinepubs/9799919799/functions/sem_wait.html) (Issue 8 (2024)) | 89행 |
| 표준 | [POSIX pthread_mutexattr_getprotocol](https://pubs.opengroup.org/onlinepubs/9799919799/functions/pthread_mutexattr_getprotocol.html) (Issue 8 (2024)) | 110행, 237행, 247행, 248행 |
| 표준 | [Java Language Specification ch.17 Threads and Locks](https://docs.oracle.com/javase/specs/jls/se21/html/jls-17.html) (Java 21) | 116행 |
| 공식 | [Linux kernel: Generic Mutex Subsystem](https://docs.kernel.org/locking/mutex-design.html) (latest) | 108행 |
| 공식 | [Linux Kernel Memory Barriers](https://docs.kernel.org/core-api/wrappers/memory-barriers.html) (latest) | 78행 |
| 공식 | [ReentrantReadWriteLock (Java SE 21)](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/concurrent/locks/ReentrantReadWriteLock.html) (Java 21) | 185행, 191행 |
| 공식 | [AtomicInteger (Java SE 21)](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/concurrent/atomic/AtomicInteger.html) (Java 21) | 69행 |
| 교재 | [OSTEP ch.26 Concurrency: An Introduction](https://pages.cs.wisc.edu/~remzi/OSTEP/threads-intro.pdf) (1.10) | 9행, 16행, 19행, 25행, 40행 |
| 교재 | [OSTEP ch.28 Locks](https://pages.cs.wisc.edu/~remzi/OSTEP/threads-locks.pdf) (1.10) | 52행, 53행, 54행, 65행, 67행, 69행, 75행, 249행 |
| 교재 | [OSTEP ch.30 Condition Variables](https://pages.cs.wisc.edu/~remzi/OSTEP/threads-cv.pdf) (1.10) | 135행, 171행 |
| 교재 | [OSTEP ch.31 Semaphores](https://pages.cs.wisc.edu/~remzi/OSTEP/threads-sema.pdf) (1.10) | 86행, 87행, 89행, 94행, 95행, 109행, 150행, 151행, 163행, 169행, 179행, 183행, 191행, 197행, 205행 |
| 교재 | [OSTEP ch.32 Common Concurrency Problems](https://pages.cs.wisc.edu/~remzi/OSTEP/threads-bugs.pdf) (2008-26 판) | 207행 |
| 교재 | [Operating System Concepts Study Guide](https://www.os-book.com/OS10/study-guide/Study-Guide.pdf) (OS10 사이트 게시본(장 번호는 이전 판 체계)) | 25행, 101행, 102행, 116행 |
| 교재 | [Operating System Concepts 10th, ch.6 Practice Exercises Solutions](https://www.os-book.com/OS10/practice-exercises/PDF-practice-solu-dir/6.pdf) (10판) | 직접 근거 아님 |
| 교재 | [Operating System Concepts 10th, ch.7 Practice Exercises Solutions](https://www.os-book.com/OS10/practice-exercises/PDF-practice-solu-dir/7.pdf) (10판) | 197행, 257행 |
| 교재 | [Operating System Concepts 10th, ch.6 Review Questions](https://codex.cs.yale.edu/avi/os-book/OS10/review-dir/6-rev.pdf) (10판) | 36행, 41행, 42행 |
| 교재 | [Glenn Reeves, What really happened on Mars? (Pathfinder 비행 소프트웨어 책임자의 1997년 글)](https://www.cs.unc.edu/~anderson/teach/comp790/papers/mars_pathfinder_long_version.html) (1997) | 225행, 231행 |

## 고칠 곳

- **121행 과장**: 기다리는 스레드 하나를 깨운다. broadcast는 모두 깨운다
  - 바로 아래에서 POSIX 함수로 예를 들므로 "기다리는 스레드를 하나 깨운다(POSIX는 적어도 하나를 깨운다고 규정한다)"로 바꾼다.
  - 원문: "at least one of these threads"
  - 출처: [POSIX pthread_cond_signal / broadcast](https://pubs.opengroup.org/onlinepubs/9799919799/functions/pthread_cond_signal.html)
- **231행 틀림**: 오래 실행되지 못하자 워치독 타이머가 시스템을 재설정했다
  - 담당 팀의 설명에는 워치독이 나오지 않으므로 "버스 스케줄 태스크가 버스 관리 태스크의 주기 미완료(마감 위반)를 감지해 시스템을 재설정했다"로 바꾼다.
  - 원문: "declared the error that initiated the reset"
  - 출처: [Glenn Reeves, What really happened on Mars? (Pathfinder 비행 소프트웨어 책임자의 1997년 글)](https://www.cs.unc.edu/~anderson/teach/comp790/papers/mars_pathfinder_long_version.html)
- **249행 조건 빠짐**: 구현은 가장 단순하지만 인터럽트 지연이 생기므로 아주 짧은 구간에만 쓴다
  - 인터럽트를 꺼도 다른 코어의 스레드는 임계 영역에 들어올 수 있으므로 "단일 코어에서만 상호 배제가 되고 커널 내부처럼 특권이 있는 코드에서만 쓴다"는 조건을 덧붙인다.
  - 원문: "Second, the approach does not work on multiprocessors."
  - 출처: [OSTEP ch.28 Locks](https://pages.cs.wisc.edu/~remzi/OSTEP/threads-locks.pdf)
- **그림 operating-system/unit08/cond-while.png**: ①과 ② 사이에 "생산자: 항목을 넣고 signal(count = 1)" 단계가 있어야 한다. 지금은 비어 있던 버퍼에서 B가 항목을 꺼내고, A를 누가 깨웠는지도 나오지 않는다.

## 빠진 개념

- **조건 변수는 신호를 저장하지 않는다(세마포어와의 차이)**: 세마포어의 signal은 값이 남지만 조건 변수의 signal은 기다리는 스레드가 없으면 사라진다. 그래서 count 같은 상태 변수를 락 아래에서 먼저 검사해야 한다. 노트는 둘 다 signal/wait로 설명하면서 이 차이를 말하지 않아, 왜 조건 변수에는 별도의 상태 변수가 필요한지 답이 없다.
  - 원문: "shall have no effect if they determine that there are no threads blocked on"
  - 출처: [POSIX pthread_cond_signal / broadcast](https://pubs.opengroup.org/onlinepubs/9799919799/functions/pthread_cond_signal.html)

## 근거를 찾지 못한 곳

- 41행: 들어가려는 프로세스들 중에서만 다음 진입자를 정하고 이 결정을 무한정 미루지 않는다
- 42행: 진입을 요청한 뒤 다른 프로세스가 먼저 들어갈 수 있는 횟수에 상한이 있다

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] 기존 문장은 두고, 다른 코어의 스레드는 들어올 수 있으므로 단일 코어에서만 상호 배제가 되고 커널처럼 특권 있는 코드에서만 쓸 수 있다는 조건을 덧붙임 (https://pages.cs.wisc.edu/~remzi/OSTEP/threads-locks.pdf (PDF 본문은 직접 읽지 못함. 웹 검색 요약과 검색에 나온 강의 자료로 확인))
  - 원문: "Second, the approach does not work on multiprocessors. ... threads will be able to run on other processors, and thus could enter the critical section. / this approach requires us to allow any calling thread to perform a privileged operation"
- [supported] 기다리는 스레드를 하나 깨운다(POSIX는 적어도 하나를 깨운다고 규정) (https://pubs.opengroup.org/onlinepubs/9799919799/functions/pthread_cond_signal.html)
  - 원문: "unblock at least one of these threads"
- [supported] 버스 스케줄 태스크가 버스 관리 태스크의 주기 미완료(마감 위반)를 감지해 시스템을 재설정했다 (https://www.cs.unc.edu/~anderson/teach/comp790/papers/mars_pathfinder_long_version.html)
  - 원문: "the bc_sched task determined that the bc_dist task had not completed its cycle (a hard deadline in the system)"
- [supported] 조건 변수의 signal은 기다리는 스레드가 없으면 사라지므로, 상태 변수를 락 아래에서 검사한 뒤 기다린다 (https://pubs.opengroup.org/onlinepubs/9799919799/functions/pthread_cond_signal.html)
  - 원문: "shall have no effect if they determine that there are no threads blocked on cond"
- [supported] 단일 코어에서는 스핀 락이 헛돌기 쉽다(unit06 참조) (https://www.os-book.com/OS10/practice-exercises/PDF-practice-solu-dir/6.pdf (처방이 제시한 출처, 직접 열지 않음))
  - 원문: "Spinlocks are not appropriate for single-processor systems because the condition that would break a process out of the spinlock can be obtained only by executing a different process."
