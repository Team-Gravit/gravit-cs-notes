# 출처 기록: operating-system/unit06

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `ed7561d9a138`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 46 · 틀림 1 · 조건 빠짐 2 · 과장 1 · 근거 못 찾음 1 · 빠진 개념 1 · 그림 오류 0 · 흐름 2 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 표준 | [POSIX pthread_mutex_lock](https://pubs.opengroup.org/onlinepubs/9799919799/functions/pthread_mutex_lock.html) (POSIX.1-2024 (Issue 8)) | 119행 |
| 표준 | [JLS 11 Exceptions](https://docs.oracle.com/javase/specs/jls/se21/html/jls-11.html) (Java SE 21) | 185행 |
| 공식 | [clone(2)](https://man7.org/linux/man-pages/man2/clone.2.html) (현재판) | 20행 |
| 공식 | [pthreads(7)](https://man7.org/linux/man-pages/man7/pthreads.7.html) (현재판) | 14행 |
| 공식 | [signal(7)](https://man7.org/linux/man-pages/man7/signal.7.html) (현재판) | 22행 |
| 공식 | [About Processes and Threads](https://learn.microsoft.com/en-us/windows/win32/procthread/about-processes-and-threads) (2025-07-16) | 28행 |
| 공식 | [Python Glossary](https://docs.python.org/3/glossary.html) (Python 3 현재판) | 78행, 136행 |
| 공식 | [Inside look at modern web browser (part 3)](https://developer.chrome.com/blog/inside-browser-part3) | 50행 |
| 공식 | [Inside look at modern web browser (part 1)](https://developer.chrome.com/blog/inside-browser-part1) | 187행, 186행 |
| 공식 | [Virtual Threads (Java 21 Core Libraries)](https://docs.oracle.com/en/java/javase/21/core/virtual-threads.html) (Java 21) | 65행 |
| 공식 | [ThreadPoolExecutor API](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/concurrent/ThreadPoolExecutor.html) (Java 21) | 170행 |
| 공식 | [Java Tutorials: Deadlock](https://docs.oracle.com/javase/tutorial/essential/concurrency/deadlock.html) (JDK 8 기준 튜토리얼) | 162행 |
| 공식 | [What Is Hyper-Threading?](https://www.intel.com/content/www/us/en/gaming/resources/hyper-threading.html) | 82행, 84행 |
| 공식 | [JEP 444: Virtual Threads](https://openjdk.org/jeps/444) | 직접 근거 아님 (열지 못함) |
| 교재 | [OSTEP ch.26 Concurrency: An Introduction](https://pages.cs.wisc.edu/~remzi/OSTEP/threads-intro.pdf) (1.10) | 13행, 16행, 32행, 42행, 92행, 200행, 223행, 224행 |
| 교재 | [OSTEP ch.28 Locks](https://pages.cs.wisc.edu/~remzi/OSTEP/threads-locks.pdf) (1.10) | 128행, 145행, 154행 |
| 교재 | [OSTEP ch.31 Semaphores](https://pages.cs.wisc.edu/~remzi/OSTEP/threads-sema.pdf) (1.10) | 112행, 114행, 117행, 120행 |
| 교재 | [OSTEP ch.32 Common Concurrency Problems](https://pages.cs.wisc.edu/~remzi/OSTEP/threads-bugs.pdf) (1.20) | 145행, 162행 |
| 교재 | [Operating System Concepts ch.4 Threads 공식 슬라이드](https://www.os-book.com/OS9/slide-dir/PDF-dir/ch4.pdf) (9th Edition) | 3행, 61행, 62행, 63행, 73행, 74행, 142행, 175행, 211행, 215행 |

## 고칠 곳

- **119행 조건 빠짐**: 단, robust 뮤텍스는 소유 스레드가 죽으면 에러를 돌려주며
  - 이 문단은 '소유하지 않은 뮤텍스를 풀 때'의 이야기이므로, 단서를 'robust 뮤텍스는 유형과 상관없이 에러를 돌려준다(정의되지 않는 것은 robust가 아닌 NORMAL)'로 바꾸고, 소유자가 죽었을 때 다음 lock이 받는 EOWNERDEAD 이야기는 뺀다.
  - 원문: "The mutex type is PTHREAD_MUTEX_ERRORCHECK or PTHREAD_MUTEX_RECURSIVE, or the mutex is a robust mutex, and the current thread does not own the mutex."
  - 출처: [POSIX pthread_mutex_lock](https://pubs.opengroup.org/onlinepubs/9799919799/functions/pthread_mutex_lock.html)
- **145행 틀림**: 값이 기대한 값일 때만 새 값으로 바꾸고, 실패하면 다시 시도하는 원자 연산이다
  - CAS 자체는 한 번 비교해 바꾸거나 아무것도 하지 않고 결과만 알려 주는 연산이며, 실패했을 때 다시 시도하는 것은 CAS를 감싼 반복문(호출한 코드)이라고 나눠 쓴다.
  - 원문: "if so, update the memory location pointed to by ptr with the new value. If not, do nothing."
  - 출처: [OSTEP ch.28 Locks](https://pages.cs.wisc.edu/~remzi/OSTEP/threads-locks.pdf)
- **162행 과장**: 두 스레드가 서로 상대가 쥔 락을 기다리며 영원히 멈추는 상태다
  - '둘 이상의 스레드가 서로 상대가 쥔 락을 기다리며'로 넓히고, 두 스레드는 뒤의 예시로만 둔다.
  - 원문: "describes a situation where two or more threads are blocked forever, waiting for each other."
  - 출처: [Java Tutorials: Deadlock](https://docs.oracle.com/javase/tutorial/essential/concurrency/deadlock.html)
- **170행 조건 빠짐**: 정해진 개수의 스레드를 미리 만든다
  - 기본 개념은 그대로 두되, Java ThreadPoolExecutor처럼 작업이 들어올 때 정해진 수까지 만들어 재사용하는 구현도 있다고 한 구절 덧붙인다.
  - 원문: "By default, even core threads are initially created and started only when new tasks arrive"
  - 출처: [ThreadPoolExecutor API](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/concurrent/ThreadPoolExecutor.html)

## 빠진 개념

- **스레드 생성과 종료 기다리기(create/join)**: 스레드를 만들어 일을 나눈다고 하지만, 만든 쪽이 결과가 끝났는지 어떻게 아는지가 없다. 생성 직후의 실행 순서가 정해져 있지 않다는 점은 경쟁 조건을 이해하는 바탕이기도 하다.
  - 원문: "Once a thread is created, it may start running right away (depending on the whims of the scheduler); alternately, it may be put in a “ready” but not “running” state and thus not run yet."
  - 출처: [OSTEP ch.26 Concurrency: An Introduction](https://pages.cs.wisc.edu/~remzi/OSTEP/threads-intro.pdf)

## 근거를 찾지 못한 곳

- 226행: I/O 바운드의 기준은 Brian Goetz가 *Java Concurrency in Practice*에서 소개한 추정식이다

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] ERRORCHECK·RECURSIVE와 robust 뮤텍스(유형 무관)는 비소유자의 unlock에 에러를 돌려주고, robust가 아니면 NORMAL은 동작이 정의되지 않으며 DEFAULT는 구현마다 다르다 (https://pubs.opengroup.org/onlinepubs/9799919799/functions/pthread_mutex_lock.html)
  - 원문: "[EPERM] The mutex type is PTHREAD_MUTEX_ERRORCHECK or PTHREAD_MUTEX_RECURSIVE, or the mutex is a robust mutex, and the current thread does not own the mutex. / NORMAL | non-robust | deadlock | undefined behavior / DEFAULT | non-robust | undefined behavior†"
- [supported] CAS는 기대한 값일 때만 바꾸고 아니면 바꾸지 않은 채 결과를 알려 주며, 재시도는 CAS를 감싼 호출 코드의 반복문이다 (https://pages.cs.wisc.edu/~remzi/OSTEP/threads-locks.pdf)
  - 원문: "if so, update the memory location pointed to by ptr with the new value. If not, do nothing. In either case, return the original value at that memory location, thus allowing the code calling compare-and-swap to know whether it succeeded or not."
- [supported] 둘 이상의 스레드가 서로 상대가 쥔 락을 기다리며 영원히 멈추는 상태다(두 스레드는 예시) (https://docs.oracle.com/javase/tutorial/essential/concurrency/deadlock.html)
  - 원문: "Deadlock describes a situation where two or more threads are blocked forever, waiting for each other."
- [supported] 미리 만들되, Java ThreadPoolExecutor처럼 기본적으로 작업이 들어올 때 정해진 수까지 만드는 구현도 있다 (https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/concurrent/ThreadPoolExecutor.html)
  - 원문: "By default, even core threads are initially created and started only when new tasks arrive, but this can be overridden dynamically using method prestartCoreThread() or prestartAllCoreThreads()."
- [supported] pthread_create로 스레드를 만들고 pthread_join으로 종료를 기다려 종료 상태를 받는다 (https://man7.org/linux/man-pages/man3/pthread_create.3.html)
  - 원문: "another thread can call pthread_join(3) to wait for the thread to terminate and fetch its exit status."
- [supported] 실시간 스케줄링이 아니면 생성 직후 만든 쪽과 새 스레드 중 누가 먼저 실행될지 정해져 있지 않다 (https://man7.org/linux/man-pages/man3/pthread_create.3.html)
  - 원문: "it is indeterminate which thread—the caller or the new thread—will next execute."
- [supported] 뮤텍스로 순서를 맞출 때는 조건 변수를 함께 쓴다(unit08 참조) (https://pages.cs.wisc.edu/~remzi/OSTEP/threads-bugs.pdf (처방에 제시된 출처이며 직접 열어 보지 않음))
  - 원문: "using condition variables is an easy and robust way to add this style of synchronization into modern code bases. / When ordering matters between threads, condition variables (or semaphores) can come to the rescue."
