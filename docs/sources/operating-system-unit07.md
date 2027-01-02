# 출처 기록: operating-system/unit07

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `51a79fbc678d`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 42 · 조건 빠짐 2 · 과장 2 · 근거 못 찾음 6 · 빠진 개념 3 · 그림 오류 3 · 흐름 5 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 표준 | [POSIX pthread_mutexattr_getprotocol](https://pubs.opengroup.org/onlinepubs/9799919799/functions/pthread_mutexattr_getprotocol.html) (POSIX.1-2024) | 253행 |
| 공식 | [sched(7) Linux manual page](https://man7.org/linux/man-pages/man7/sched.7.html) | 직접 근거 아님 |
| 공식 | [Linux kernel: RT-mutex implementation design](https://docs.kernel.org/locking/rt-mutex-design.html) | 188행, 242행, 251행, 253행 |
| 공식 | [Linux kernel: EEVDF Scheduler](https://docs.kernel.org/scheduler/sched-eevdf.html) (7.4.0) | 직접 근거 아님 |
| 공식 | [Glenn Reeves(JPL) 이메일: What really happened on Mars](https://www.cs.unc.edu/~anderson/teach/comp790/papers/mars_pathfinder_long_version.html) (1997-12-15) | 255행 |
| 교재 | [OSTEP Ch.7 Scheduling: Introduction](https://pages.cs.wisc.edu/~remzi/OSTEP/cpu-sched.pdf) (1.10) | 18행, 37행, 39행, 50행, 55행, 57행, 67행, 70행, 113행, 114행, 143행, 202행 |
| 교재 | [OSTEP Ch.8 The Multi-Level Feedback Queue](https://pages.cs.wisc.edu/~remzi/OSTEP/cpu-sched-mlfq.pdf) (1.10) | 56행, 68행, 72행, 230행, 231행, 232행 |
| 교재 | [Operating System Concepts 공식 슬라이드 Ch.6 CPU Scheduling](https://codex.cs.yale.edu/avi/os-book/OS9/slide-dir/PDF-dir/ch6.pdf) (9th Edition (2013)) | 3행, 15행, 16행, 19행, 23행, 35행, 36행, 38행, 51행, 59행, 95행, 93행, 115행, 133행, 143행, 161행, 187행, 194행, 196행, 201행, 207행, 216행, 217행, 229행, 233행, 234행, 236행 |

## 고칠 곳

- **217행 조건 빠짐**: 우선순위가 높은 큐는 응답이 빠르지만, 낮은 큐는 기아가 생긴다
  - 기아는 큐 사이를 고정 우선순위로 고를 때 생길 수 있고, 큐마다 CPU 시간 비율(예: 80%/20%)을 나눠 주면 피할 수 있다고 조건을 붙인다.
  - 원문: "Time slice – each queue gets a certain amount of CPU time which it can schedule amongst its processes; i.e., 80% to foreground in RR"
  - 출처: [Operating System Concepts 공식 슬라이드 Ch.6 CPU Scheduling](https://codex.cs.yale.edu/avi/os-book/OS9/slide-dir/PDF-dir/ch6.pdf)
- **229행 과장**: 프로세스는 항상 **가장 높은 큐에서 시작**한다
  - '항상'을 빼고, 새 프로세스를 보통 가장 높은 큐에 넣으며 시작 큐는 설계에서 정하는 값이라고 적는다(그림 문구의 '항상'도 함께).
  - 원문: "method used to determine which queue a process will enter when that process needs service"
  - 출처: [Operating System Concepts 공식 슬라이드 Ch.6 CPU Scheduling](https://codex.cs.yale.edu/avi/os-book/OS9/slide-dir/PDF-dir/ch6.pdf)
- **231행 조건 빠짐**: slice를 다 쓰기 **전에 I/O로 양보**하면 같은 큐에 남는다
  - 이것은 기본 규칙이며, slice 직전에 일부러 양보해 CPU를 독점하는 악용을 막으려고 개선된 MLFQ는 그 큐에서 쓴 CPU 시간을 누적해 할당량을 넘으면 강등한다고 한 문장 덧붙인다.
  - 원문: "Rule 4: Once a job uses up its time allotment at a given level (re- gardless of how many times it has given up the CPU), its priority is reduced (i.e., it moves down one queue)."
  - 출처: [OSTEP Ch.8 The Multi-Level Feedback Queue](https://pages.cs.wisc.edu/~remzi/OSTEP/cpu-sched-mlfq.pdf)
- **242행 과장**: 원인은 **공유 자원(락)** 이다
  - '대표적인 원인은 공유 자원(락)이다'로 낮춘다.
  - 원문: "This happens for several reasons, and most of the time it can’t be helped."
  - 출처: [Linux kernel: RT-mutex implementation design](https://docs.kernel.org/locking/rt-mutex-design.html)
- **그림 operating-system/unit07/image3.png**: 표의 도착 시간을 P2 0→2, P3 0→4로, 셋째·넷째 칸의 경계 숫자를 6→8로 바꿔야 한다. 지금 표대로면 t=0에 P2가 먼저 실행돼야 하고, 막대 숫자대로면 P1은 4, P3은 6만큼 실행돼 실행 시간(6, 4)과 어긋난다. 본문의 P1(4~8) → P3(8~12)과도 다르다.
- **그림 operating-system/unit07/image4.png**: 표의 도착 시간을 P2 0→2, P3 0→4로, P3과 마지막 P1의 경계 숫자를 6→8로 바꿔야 한다. 지금 숫자대로면 P3은 2, P1은 8만큼 실행돼 실행 시간(4, 6)과 어긋난다. 표에 우선순위 값이 없어 실행 순서의 이유도 알 수 없으므로 우선순위 열(P2, P3이 P1보다 높음)을 더해야 한다.
- **그림 operating-system/unit07/image5.png**: 시간 숫자는 맞지만 우선순위 열이 없어 t=6에 왜 P2가 먼저인지 확인할 수 없고, image1의 FCFS와 완전히 같은 그림이 된다. 우선순위 열을 더하고 image4와 같은 값을 써야 한다.

## 빠진 개념

- **SRTF는 도착 시점이 달라도 평균 대기·반환 시간이 최소다**: 5-2에서 도착 시점이 다르면 SJF의 최적 보장이 없다고 했으니, 그럼 무엇이 최적인지가 바로 이어지는 질문인데 5-4에 답이 없다.
  - 원문: "And as before, given our new assumptions, STCF is provably optimal"
  - 출처: [OSTEP Ch.7 Scheduling: Introduction](https://pages.cs.wisc.edu/~remzi/OSTEP/cpu-sched.pdf)
- **RR은 응답 시간은 좋지만 반환 시간은 나쁘다**: 노트의 핵심이 알고리즘마다 우선하는 지표인데, RR의 약점으로 time slice 크기만 적혀 있고 무엇을 희생하는지가 없다.
  - 원문: "RR is indeed one of the worst policies if turnaround time is our metric."
  - 출처: [OSTEP Ch.7 Scheduling: Introduction](https://pages.cs.wisc.edu/~remzi/OSTEP/cpu-sched.pdf)
- **실제 OS의 스케줄러(공정 스케줄링: Linux CFS → EEVDF)**: 여덟 가지 알고리즘을 배운 뒤 실제 운영체제는 무엇을 쓰는지가 자연스럽게 이어지는 질문인데 답이 없다. CPU 시간을 공평하게 나눈다는 생각만 짧게 소개하면 된다.
  - 원문: "Similarly to CFS, EEVDF aims to distribute CPU time equally among all runnable tasks with the same priority."
  - 출처: [Linux kernel: EEVDF Scheduler](https://docs.kernel.org/scheduler/sched-eevdf.html)

## 근거를 찾지 못한 곳

- 57행: 선점형으로 긴 요청이 짧은 요청을 막지 않게
- 59행: 평균과 함께 응답 시간의 편차와 최악 지연(tail latency)을 줄이려 한다
- 133행: 응답률 = (대기 시간 + CPU 사용 시간) / CPU 사용 시간
- 188행: 락 때문에 생기는 우선순위 역전(6번 참고)의 근본 해결책은 아니다
- 255행: 컴퓨터가 7월 5일, 10일, 11일, 14일에 네 번 리셋되었다
- 255행: 7월 21일에 우선순위 상속을 켜는 패치로 해결했다

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] 큐를 고정 우선순위로 고르면 낮은 큐에 기아가 생길 수 있고, 큐마다 CPU 시간 비율(예: 80%/20%)을 나누면 피할 수 있다 (https://codex.cs.yale.edu/avi/os-book/OS9/slide-dir/PDF-dir/ch6.pdf)
  - 원문: "Fixed priority scheduling; (i.e., serve all from foreground then from background). Possibility of starvation. / Time slice – each queue gets a certain amount of CPU time ... 80% to foreground in RR, 20% to background in FCFS"
- [supported] 기본 규칙에서는 남지만, 개선된 MLFQ는 그 큐에서 쓴 CPU 시간을 누적해 할당량을 다 쓰면 강등한다 (https://pages.cs.wisc.edu/~remzi/OSTEP/cpu-sched-mlfq.pdf)
  - 원문: "Rule 4: Once a job uses up its time allotment at a given level (regardless of how many times it has given up the CPU), its priority is reduced"
- [supported] 새 프로세스는 보통 가장 높은 큐에 넣으며 시작 큐는 설계에서 정한다 (그림 문구도 수정) (https://codex.cs.yale.edu/avi/os-book/OS9/slide-dir/PDF-dir/ch6.pdf)
  - 원문: "A new job enters queue Q0 / method used to determine which queue a process will enter when that process needs service"
- [supported] 대표적인 원인은 공유 자원(락)이다 (https://docs.kernel.org/locking/rt-mutex-design.html)
  - 원문: "This happens for several reasons ... Anytime a high priority process wants to use a resource that a lower priority process has (a mutex for example), the high priority process must wait"
- [overstated] 실행 시간을 알고 문맥 교환 비용을 무시하면 SRTF는 도착 시점이 달라도 평균 대기·반환 시간이 최소다 (https://pages.cs.wisc.edu/~remzi/OSTEP/cpu-sched.pdf (처방의 출처. PDF 본문은 직접 읽지 못함))
  - 원문: "And as before, given our new assumptions, STCF is provably optimal / if we knew job lengths, and that jobs only used the CPU, and our only metric was turnaround time, STCF would be a great policy"
- [supported] RR은 응답 시간은 좋지만 반환 시간은 나쁘며, 길이가 비슷한 작업일수록 끝나는 시점이 함께 밀린다 (https://pages.cs.wisc.edu/~remzi/OSTEP/cpu-sched.pdf (PDF 본문은 직접 읽지 못함. 검색 결과의 강의 자료 요약으로 방향만 확인))
  - 원문: "RR is indeed one of the worst policies if turnaround time is our metric ... what RR is doing is stretching out each job as long as it can, by only running each job for a short bit before moving to the next"
- [supported] Linux 일반 스케줄러는 6.6부터 CFS에서 EEVDF로 옮겨 가기 시작했고, EEVDF는 같은 우선순위 작업에 CPU를 공평하게 나누며 lag가 0 이상인 작업 중 가상 마감이 가장 이른 것을 고른다 (https://docs.kernel.org/scheduler/sched-eevdf.html)
  - 원문: "The Linux kernel began transitioning to EEVDF in version 6.6 / EEVDF picks tasks with lag greater or equal to zero and calculates a virtual deadline (VD) for each"
