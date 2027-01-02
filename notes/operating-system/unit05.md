## 프로세스 관리(Process Management)

**프로세스 관리**는 운영체제가 프로세스를 만들고(fork·exec), 끝내고(exit·wait), 서로 데이터를 주고받게(IPC) 하는 일이다. 프로세스는 각자 독립된 메모리 공간을 가지므로, 새 프로세스를 만드는 방법과 프로세스끼리 통신하는 방법을 운영체제가 따로 제공해야 한다.

<br>

<a id="responsibilities"></a>

### 1. 프로세스 관리의 주요 책임

| **책임** | **하는 일** | **자세한 내용** |
| --- | --- | --- |
| **생성·종료** | 프로세스를 만들고 정리한다 | 이 유닛 §2~3 |
| **스케줄링** | 한정된 CPU를 준비 상태 프로세스에 나눠 준다. CPU 이용률·처리량은 높이고 대기·응답 시간은 줄이는 것이 목표 | unit07 |
| **중단·재개** | 프로세스를 멈췄다 다시 실행한다 | unit02 (프로세스 상태) |
| **동기화** | 공유 자원에 대한 접근 순서를 맞춘다 | unit08 |
| **통신** | 프로세스 사이에 데이터·이벤트를 전달한다 | 이 유닛 §4 |

<br>

<a id="process-creation"></a>

### 2. 프로세스 생성 (Process Creation)

<a id="process-tree"></a>

### 2-1. 프로세스 계층 구조

프로세스는 다른 프로세스를 만들 수 있다. 만든 쪽이 **부모**, 만들어진 쪽이 **자식**이고, 이 관계가 이어져 **트리**를 이룬다. 리눅스에서는 PID 1인 init 프로세스가 트리의 뿌리다.

<br>

<a id="fork"></a>

### 2-2. fork() — 프로세스 복제

`fork()`는 호출한 프로세스를 복제해 자식을 만든다. 한 번 호출하면 **두 번 반환**되고, 반환값으로 어느 쪽인지 구분한다.

| **받는 쪽** | **반환값** |
| --- | --- |
| **부모** | 자식의 PID (양수) |
| **자식** | 0 |
| **실패** | -1 (자식이 만들어지지 않음) |

```c
int x = 10;
pid_t pid = fork();
if (pid == 0) {
    x += 1;
    printf("child  x=%d\n", x);   // child  x=11
} else if (pid > 0) {
    printf("parent x=%d\n", x);   // parent x=10  (자식의 x 변경이 보이지 않음)
}
```

fork 직후 두 프로세스는 같은 코드의 같은 지점부터 실행되고, 그 뒤로는 메모리가 서로 독립이다. 한쪽이 `x`를 바꿔도 다른 쪽은 영향받지 않는다.

> 💡 Copy-on-Write(COW): 실제로는 fork 직후 메모리를 통째로 복사하지 않고 부모와 자식이 같은 물리 페이지를 읽기 전용으로 공유한다. 어느 한쪽이 쓰려고 할 때 그 페이지만 복사한다 (unit12 참고). 리눅스의 fork가 이 방식으로 구현되어 있다.

> 💡 **fd도 복제된다**: 부모가 열어 둔 파일 디스크립터도 자식에게 복제된다. 이 성질이 §2-4와 §4-1의 핵심이다.

<br>

<a id="exec"></a>

### 2-3. exec() 계열 — 프로그램 교체

`exec()`는 호출한 프로세스의 코드·데이터·스택·힙을 **새 프로그램으로 덮어쓴다**. 새 프로세스를 만드는 것이 아니라 **프로세스 안의 프로그램만 바꾼다**.

| **유지되는 것** | **바뀌는 것** |
| --- | --- |
| **PID**, 열린 파일 디스크립터(close-on-exec 표시가 없는 것) | 코드, 데이터, 스택, 힙 |

성공하면 호출한 곳으로 **돌아오지 않는다**. 그래서 exec 바로 뒤의 코드는 exec가 실패했을 때만 실행된다.

함수 이름의 접미사로 인자 전달 방식이 갈린다.

| **접미사** | **뜻** |
| --- | --- |
| **l** (list) | 인자를 `NULL`로 끝나는 가변 인자로 나열 |
| **v** (vector) | 인자를 배열로 전달 |
| **p** (path) | 파일 이름에 `/`가 없으면 `PATH`에서 검색 |
| **e** (environment) | 새 프로그램의 환경 변수 `envp`를 직접 지정 (생략하면 호출자의 `environ` 상속) |

`execl`, `execlp`, `execle`, `execv`, `execvp`, `execve`가 POSIX 표준이고, `execvpe`는 GNU 확장이다. 접미사를 조합하면 `execve()`는 인자를 배열(v)로 받고, PATH 검색 없이(p 없음) 환경 변수(e)를 직접 넘기는 함수다.

<br>

<a id="fork-exec"></a>

### 2-4. fork() + exec() — 셸이 명령을 실행하는 방식

셸에 `ls`를 입력하면 셸은 `fork()`로 자신을 복제하고, 자식이 `exec()`로 `ls`가 되고, 부모는 `wait()`로 기다린다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/operating-system/unit05/fork-exec-wait.png" alt="부모 셸이 fork한 뒤 waitpid로 기다리는 동안 자식이 입출력을 설정하고 exec한 뒤 종료하면 부모의 waitpid가 반환한다" width="100%">

그림에서 ②와 ③ 사이에 주목한다. 만들기(fork)와 실행(exec)을 나눠 둔 덕분에, **자식이 프로그램을 바꾸기 전에 자기 상태를 먼저 조정**할 수 있다. 열린 fd는 exec 뒤에도 유지되므로, 자식이 fd를 바꿔 두면 새 프로그램은 그대로 물려받는다. `ls > out.txt`가 이렇게 동작한다.

```c
pid_t pid = fork();
if (pid == 0) {
    int fd = open("out.txt", O_WRONLY | O_CREAT | O_TRUNC, 0644);
    dup2(fd, STDOUT_FILENO);        // 표준 출력을 out.txt로 교체
    close(fd);
    execlp("ls", "ls", "-l", (char *)NULL);
    _exit(127);                     // exec가 실패했을 때만 도달
}
waitpid(pid, NULL, 0);              // 부모: 자식이 끝날 때까지 대기
```

`ls`는 자기 출력이 파일로 가는지 모르고 표준 출력에 쓸 뿐이다. 파이프(`ls | wc -l`)도 같은 원리로, 자식들의 표준 입출력을 파이프에 연결한 뒤 각각 exec한다.

<br>

<a id="process-termination"></a>

### 3. 프로세스 종료 (Process Termination)

<a id="exit-vs-underscore-exit"></a>

### 3-1. 정상 종료: exit() vs _exit()

| **구분** | **exit()** | **_exit()** |
| --- | --- | --- |
| **표준 I/O 버퍼** | flush | flush 안 함 |
| **atexit() 핸들러** | 실행 | 실행 안 함 |
| **쓰는 곳** | 일반적인 종료 | fork 후 자식, exec 실패 시 |

fork한 자식은 부모의 **아직 출력하지 않은 stdio 버퍼 복사본**을 물려받는다. 자식이 `exit()`를 부르면 그 내용이 한 번 더 flush되어 출력이 중복될 수 있고, 부모용으로 등록된 `atexit` 핸들러도 자식에서 돌게 된다. 그래서 exec에 실패한 자식은 `_exit()`로 빠져나간다 (§2-4 코드).

<br>

<a id="abnormal-termination"></a>

### 3-2. 비정상 종료

- **abort()**: 프로세스 강제 종료
- **시그널**: `kill`로 보낸 SIGTERM, SIGKILL 등 (§4-6)
- **예외**: 잘못된 메모리 접근(Segmentation fault, SIGSEGV), 정수를 0으로 나누기(x86처럼 일부 아키텍처에서 SIGFPE) 등

**종료 상태 읽기**: 부모는 `waitpid()`의 `status` 인자를 매크로로 해석해 자식이 어떻게 끝났는지 구분한다.

```c
int status;
waitpid(pid, &status, 0);
if (WIFEXITED(status))              // 정상 종료(exit, _exit, main의 return)
    printf("code %d\n", WEXITSTATUS(status));
else if (WIFSIGNALED(status))       // 시그널로 종료
    printf("signal %d\n", WTERMSIG(status));
```

<br>

<a id="zombie-orphan"></a>

### 3-3. 좀비 프로세스와 고아 프로세스

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/operating-system/unit05/zombie-orphan.png" alt="좀비는 먼저 끝난 자식을 부모가 wait하지 않은 상태이고, 고아는 부모가 먼저 끝나 init 또는 subreaper에게 입양되는 실행 중인 자식이다" width="100%">

| **구분** | **상황** | **정리는 누가** |
| --- | --- | --- |
| **좀비** | 자식은 끝났는데 부모가 `wait()`를 안 부름 | 부모가 wait하거나, 부모가 종료하면 입양자가 wait |
| **고아** | 부모가 먼저 끝났는데 자식은 실행 중 | 입양자(init 또는 subreaper)가 wait |

**좀비**: 자식이 끝나도 커널은 PID·종료 상태·자원 사용량을 작은 기록으로 남겨 둔다. 부모가 `wait()`로 이 값을 읽어 가야 하기 때문이다. 이 기록이 남은 상태가 좀비이고 `ps`에서 `Z`로 보인다. 메모리와 자원은 이미 반환됐으므로 문제는 **PID와 프로세스 테이블 슬롯을 차지한다**는 점이다. 좀비가 계속 쌓이면 새 프로세스를 만들 수 없게 된다.

> ⚠️ **좀비는 `kill`로 없앨 수 없다**: 이미 종료된 프로세스라 죽일 대상이 없고, 남은 것은 부모가 읽어 가길 기다리는 기록뿐이다. 부모가 wait하거나 부모를 종료시켜야 한다.

**좀비 방지**: 부모가 `wait()`·`waitpid()`로 거두거나, SIGCHLD 핸들러에서 거둔다. SIGCHLD는 자식이 끝나거나 중지되는 등 상태가 바뀌면 커널이 부모에게 보내는 시그널이다(§4-6). 핸들러는 동작이 시스템마다 다른 `signal()` 대신 `sigaction()`으로 등록한다.

```c
void on_sigchld(int sig) {
    while (waitpid(-1, NULL, WNOHANG) > 0) {}   // 끝난 자식을 모두 거둔다
}

struct sigaction sa = {0};
sa.sa_handler = on_sigchld;
sigemptyset(&sa.sa_mask);
sa.sa_flags = SA_RESTART;        // 끊긴 시스템 콜 자동 재시작 (일부 호출은 예외, unit03 참고)
sigaction(SIGCHLD, &sa, NULL);
```

핸들러가 `while`로 반복하는 이유는 표준 시그널이 큐에 쌓이지 않기 때문이다. 자식 둘이 동시에 끝나도 SIGCHLD는 한 번만 올 수 있어서, 한 번에 `waitpid`를 하나만 부르면 좀비가 남는다. `WNOHANG`은 거둘 자식이 없으면 기다리지 않고 바로 돌아오게 한다.

> 💡 `signal(SIGCHLD, SIG_IGN)`은 핸들러 등록이 아니라 **무시 설정**이다. POSIX.1-2001은 SIGCHLD를 `SIG_IGN`으로 두면 자식이 좀비가 되지 않도록 정했다. 대신 종료 상태를 받을 수 없고, 모든 자식이 끝난 뒤의 `wait()`는 `ECHILD`로 실패한다.

**고아**: 부모가 사라진 자식은 init(PID 1)이 입양한다. 리눅스 3.4부터는 `prctl(PR_SET_CHILD_SUBREAPER)`로 지정한 **subreaper** 프로세스가 있으면 가장 가까운 subreaper가 입양한다. init은 자동으로 wait하지만, subreaper는 SIGCHLD를 받아 직접 wait해야 좀비가 남지 않는다.

<br>

<a id="ipc"></a>

### 4. 프로세스 간 통신 (IPC: Inter-Process Communication)

프로세스는 독립된 주소 공간을 가지므로 변수를 직접 공유할 수 없다. 데이터를 주고받는 IPC는 크게 두 방식으로 나뉜다. 시그널은 데이터 교환이 아니라 알림 수단이라 §4-6에서 따로 다룬다.

| **구분** | **메시지 전달** | **공유 메모리** |
| --- | --- | --- |
| **종류** | 파이프, FIFO, 메시지 큐, 소켓 | 공유 메모리 |
| **데이터 경로** | 항상 커널을 거침 (송신·수신 때 복사) | 같은 물리 메모리를 두 주소 공간에 매핑 |
| **비용** | 복사와 시스템 콜 | 매핑 뒤에는 커널을 안 거침 |
| **동기화** | 커널이 버퍼·순서를 관리해 부담이 작음 | 직접 해야 함 |

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/operating-system/unit05/ipc-copy-vs-shared.png" alt="메시지 전달은 커널 버퍼를 거쳐 두 번 복사하고, 공유 메모리는 두 프로세스가 같은 영역을 직접 읽고 쓴다" width="100%">

<br>

<a id="pipe"></a>

### 4-1. 파이프 (Pipe)

`pipe(fd)`는 커널 안에 버퍼를 만들고 `fd[0]`(읽기 끝)과 `fd[1]`(쓰기 끝)을 돌려준다. 한 방향으로만 데이터가 흐르는 채널이다.

```c
int fd[2];
char buf[16];
pipe(fd);
if (fork() == 0) {                  // 자식: 쓰는 쪽
    close(fd[0]);
    write(fd[1], "hi", 2);
    _exit(0);
}
close(fd[1]);                       // 부모: 읽는 쪽
read(fd[0], buf, sizeof buf);
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/operating-system/unit05/pipe-ends.png" alt="fork 직후에는 부모와 자식이 파이프의 두 끝을 모두 가지며, 안 쓰는 끝을 닫으면 자식에서 부모로 가는 한 방향만 남는다" width="100%">

- **보통 부모-자식 같은 관련 프로세스끼리 쓴다**: 파이프는 이름이 없어서 다른 프로세스가 `open`할 수 없고, `fork`로 fd를 상속해 공유하기 때문이다 (유닉스 도메인 소켓으로 fd를 넘겨주는 방법도 있다).
- **안 쓰는 끝은 닫는다**: 쓰기 끝이 모두 닫혀야 읽는 쪽이 EOF를 받는다. 반대로 읽기 끝이 모두 닫힌 파이프에 write하면 SIGPIPE가 발생하고, 이를 무시하면 write가 `EPIPE`로 실패한다.
- **버퍼가 차면 write가, 비면 read가 블록된다**: 리눅스 기본 용량은 64KiB(4KiB 페이지 기준)다. 이 블로킹이 읽고 쓰는 속도를 자연스럽게 맞춘다.

<br>

<a id="fifo"></a>

### 4-2. 명명된 파이프 (FIFO)

이름을 파일 시스템에 두는 파이프다 (`mkfifo()` 또는 `mkfifo` 명령). 이름으로 `open`할 수 있어 **관련 없는 프로세스끼리**도 통신한다. 한 방향 채널이라는 점은 파이프와 같다.

<br>

<a id="message-queue"></a>

### 4-3. 메시지 큐 (Message Queue)

커널이 관리하는 메시지 큐에 **구조화된 메시지** 단위로 넣고 꺼낸다. System V 큐는 메시지에 붙인 타입으로 골라 받을 수 있고, POSIX 큐는 우선순위가 가장 높은 메시지부터 받는다. 커널이 버퍼를 맡으므로 송신자와 수신자가 동시에 실행 중일 필요가 없다. 큐 자체에는 방향이 없어서 접근 권한이 있는 프로세스는 누구든 보내고 받을 수 있다.

<br>

<a id="shared-memory"></a>

### 4-4. 공유 메모리 (Shared Memory)

같은 물리 메모리를 매핑해 쓰므로 복사 비용이 없어 대체로 빠르고, 큰 데이터를 자주 주고받을 때 유리하다. 반면 동시에 쓰면 데이터가 깨질 수 있으므로 락이나 세마포어로 접근을 조율해야 한다 (unit08 참고).

<br>

<a id="socket"></a>

### 4-5. 소켓 (Socket)

같은 머신이든 다른 머신이든 양방향으로 통신하는 방식이다.

- **유닉스 도메인 소켓**(`AF_UNIX`): 같은 머신 안에서 효율적으로 통신하는 소켓이다. 경로 이름으로 주소를 잡고, 한 연결에서 양방향으로 주고받는다.
- **인터넷 소켓**(TCP/UDP): IP·포트로 주소를 잡아 **다른 머신과** 통신한다 (network unit09, unit10 참고).

**상황별 선택**

| **상황** | **선택** | **이유** |
| --- | --- | --- |
| 부모-자식, 한 방향 스트림 | 파이프 | fork로 fd를 물려받아 설정이 가장 간단 |
| 관련 없는 프로세스, 한 방향 | FIFO | 파일 이름으로 찾아 연결 |
| 구조화된 메시지, 비동기 | 메시지 큐 | 경계와 타입(우선순위)을 커널이 관리 |
| 같은 머신, 대용량·고빈도 | 공유 메모리 | 복사 없음. 동기화는 직접 |
| 같은 머신, 양방향·다수 클라이언트 | 유닉스 도메인 소켓 | 연결 하나로 양방향 |
| 다른 머신 | 인터넷 소켓 | 다른 방식은 한 커널 안에서만 동작 |

<br>

<a id="signal"></a>

### 4-6. 시그널 (Signal)

프로세스에 이벤트가 생겼음을 알리는 비동기 알림이다. `kill`로 보내는 시그널은 **번호 하나만** 전달하고, `sigqueue()`를 써도 정수나 포인터 값 하나를 더 실을 뿐이다. 그래서 데이터 교환이 아니라 종료 요청·상태 변화 같은 알림에 쓴다. 같은 표준 시그널이 처리 전에 여러 번 오면 한 번으로 합쳐진다.

| **시그널 (번호)** | **의미** | **기본 동작** |
| --- | --- | --- |
| **SIGHUP** (1) | 터미널 연결 종료 | 종료 |
| **SIGINT** (2) | 인터럽트 (Ctrl+C) | 종료 |
| **SIGQUIT** (3) | Quit (Ctrl+\\) | 종료 + 코어 덤프 |
| **SIGKILL** (9) | 강제 종료 | 종료 |
| **SIGSEGV** (11) | 잘못된 메모리 접근 | 종료 + 코어 덤프 |
| **SIGTERM** (15) | 종료 요청 | 종료 |
| **SIGCHLD** (17) | 자식의 상태 변화 | 무시 |
| **SIGCONT** (18) | 중지된 프로세스 재개 | 재개 |
| **SIGSTOP** (19) | 프로세스 중지 | 중지 |

> ⚠️ 번호는 x86·ARM 리눅스 기준이다. SIGCHLD·SIGCONT·SIGSTOP의 번호는 아키텍처마다 달라서 Alpha/SPARC에서는 20·19·17이다. 코드에서는 번호 대신 `SIGCHLD` 같은 이름을 쓴다.

**SIGTERM vs SIGKILL**: SIGTERM은 프로세스가 핸들러로 받아 정리 작업(파일 닫기, 임시 파일 삭제) 후 스스로 종료할 수 있다. **SIGKILL과 SIGSTOP은 잡거나, 막거나, 무시할 수 없다.** 그래서 SIGKILL을 받은 프로세스는 정리 기회 없이 즉시 종료되므로 SIGTERM이 통하지 않을 때의 마지막 수단이다.
