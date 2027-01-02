# 출처 기록: operating-system/unit09

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `238719490185`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 55 · 조건 빠짐 4 · 과장 1 · 근거 못 찾음 4 · 빠진 개념 3 · 그림 오류 0 · 흐름 3 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 공식 | [The Java Tutorials: Deadlock](https://docs.oracle.com/javase/tutorial/essential/concurrency/deadlock.html) (JDK 8 기준 튜토리얼) | 3행 |
| 공식 | [Linux Kernel: Runtime locking correctness validator](https://docs.kernel.org/locking/lockdep-design.html) (latest) | 직접 근거 아님 |
| 공식 | [ThreadMXBean (Java SE 21 API)](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/lang/management/ThreadMXBean.html) (21) | 직접 근거 아님 (열지 못함) |
| 교재 | [Operating System Concepts 9th Edition, Chapter 7: Deadlocks (저자 공식 슬라이드)](https://www.os-book.com/OS9/slide-dir/PDF-dir/ch7.pdf) (9판, 2013) | 15행, 16행, 18행, 20행, 29행, 30행, 31행, 33행, 41행, 43행, 44행, 50행, 61행, 67행, 69행, 73행, 77행, 78행, 79행, 81행, 89행, 90행, 91행, 96행, 102행, 106행, 107행, 111행, 117행, 118행, 119행, 125행, 126행, 127행, 129행, 138행, 139행, 140행 |
| 교재 | [Operating System Concepts 10th Edition, Chapter 8 Deadlocks Practice Exercises 해답](https://www.os-book.com/OS10/practice-exercises/PDF-practice-solu-dir/8.pdf) (10판) | 73행, 84행, 94행, 96행, 111행, 137행 |
| 교재 | [Operating Systems: Three Easy Pieces, Ch.32 Common Concurrency Problems](https://pages.cs.wisc.edu/~remzi/OSTEP/threads-bugs.pdf) (1.20) | 3행, 11행, 17행, 20행, 28행, 42행, 43행, 46행, 53행, 61행, 96행, 141행 |
| 교재 | [Operating System Concepts 10th Edition, Chapter 8 슬라이드 (PPTX)](https://www.os-book.com/OS10/slide-dir/PPTX-dir/ch8.pptx) (10판) | 직접 근거 아님 (열지 못함) |

## 고칠 곳

- **20행 조건 빠짐**: 네 조건이 갖춰졌다고 해서 데드락이 반드시 생기는 것은 아니다
  - 자원 인스턴스가 여러 개일 때 그렇다는 조건을 붙이고, 그림의 락처럼 인스턴스가 하나씩이면 실제로 순환 대기가 이뤄진 순간 이미 데드락이라고 적어 2-3절 표와 맞춘다.
  - 원문: "if only one instance per resource type, then deadlock"
  - 출처: [Operating System Concepts 9th Edition, Chapter 7: Deadlocks (저자 공식 슬라이드)](https://www.os-book.com/OS9/slide-dir/PDF-dir/ch7.pdf)
- **30행 조건 빠짐**: | 주기적으로 | 이미 생긴 데드락을 찾는다 |
  - 2-3절 표에 요청이 막힐 때마다, CPU 이용률이 떨어질 때도 있으므로 개입 시점을 '데드락이 생긴 뒤(주기적으로 또는 요청이 막힐 때)'처럼 고친다.
  - 원문: "When, and how often, to invoke depends on:"
  - 출처: [Operating System Concepts 9th Edition, Chapter 7: Deadlocks (저자 공식 슬라이드)](https://www.os-book.com/OS9/slide-dir/PDF-dir/ch7.pdf)
- **46행 과장**: 예방이 비효율적인 이유가 이 표의 마지막 열이다
  - 예방 전체를 비효율적이라고 묶지 말고, 방법마다 대가가 다르며 그중 순환 대기를 깨는 락 순서 지정은 실무에서 가장 실용적이고 자주 쓰인다고 적는다.
  - 원문: "Probably the most practical prevention technique"
  - 출처: [Operating Systems: Three Easy Pieces, Ch.32 Common Concurrency Problems](https://pages.cs.wisc.edu/~remzi/OSTEP/threads-bugs.pdf)
- **78행 조건 빠짐**: 자원을 요구하면, 일단 할당했다고 가정하고 안전 상태인지 검사한다
  - 가정 할당 전에 요청이 Need를 넘으면 오류, Available을 넘으면 대기라는 두 검사를 먼저 한다고 한 구절 덧붙인다.
  - 원문: "Otherwise Pi must wait,"
  - 출처: [Operating System Concepts 9th Edition, Chapter 7: Deadlocks (저자 공식 슬라이드)](https://www.os-book.com/OS9/slide-dir/PDF-dir/ch7.pdf)
- **127행 조건 빠짐**: 한 프로세스에서 자원을 회수해 다른 쪽에 준다 | 회수당한 쪽을 골라야 함
  - 대가를 '회수할 대상을 골라야 하고, 회수당한 프로세스는 안전한 상태로 롤백해 다시 시작해야 함'으로 고친다.
  - 원문: "return to some safe state, restart process for that"
  - 출처: [Operating System Concepts 9th Edition, Chapter 7: Deadlocks (저자 공식 슬라이드)](https://www.os-book.com/OS9/slide-dir/PDF-dir/ch7.pdf)

## 빠진 개념

- **데드락 무시: 드물게 생기면 대비하지 않고 재시작 등으로 처리하는 방식**: 해결 방법 표가 네 가지를 전부처럼 보여 주지만 대부분의 범용 운영체제는 무시를 택한다. 예방·회피·탐지 모두 비용이 크다고 배운 뒤 '그럼 실제 OS는 무엇을 쓰나'라는 질문이 바로 이어지는데 답이 없다.
  - 원문: "occur in the system; used by most operating systems,"
  - 출처: [Operating System Concepts 9th Edition, Chapter 7: Deadlocks (저자 공식 슬라이드)](https://www.os-book.com/OS9/slide-dir/PDF-dir/ch7.pdf)
- **trylock 후 양보와 라이브락**: 비선점 깨기(못 얻으면 내놓고 다시 요청)를 코드로 옮기면 trylock이 되고, 서로 잡았다 놓기를 반복하는 라이브락이 생길 수 있다. 노트는 대가로 기아와 롤백만 들어, 막히지 않는데도 진행하지 못하는 경우를 알 수 없다.
  - 원문: "One new problem does arise, however: livelock."
  - 출처: [Operating Systems: Three Easy Pieces, Ch.32 Common Concurrency Problems](https://pages.cs.wisc.edu/~remzi/OSTEP/threads-bugs.pdf)
- **대기 그래프(wait-for graph)**: 인스턴스가 하나씩일 때 탐지가 실제로 사이클을 찾는 대상은 자원 정점을 뺀 프로세스 간 대기 그래프다. 여러 인스턴스의 탐지 방식은 설명하면서 하나씩일 때의 방식은 이름이 빠져 있다.
  - 원문: "Maintain wait-for graph"
  - 출처: [Operating System Concepts 9th Edition, Chapter 7: Deadlocks (저자 공식 슬라이드)](https://www.os-book.com/OS9/slide-dir/PDF-dir/ch7.pdf)

## 근거를 찾지 못한 곳

- 3행: 데드락에 빠진 프로세스는 CPU도 쓰지 않아서, 에러도 없이 요청만 쌓이는
- 41행: 프린터는 스풀링으로 공유처럼 만들 수 있다
- 96행: 프로세스 수가 고정이라고 가정하지만 실제로는 계속 생기고 끝난다
- 119행: 데드락이 쌓이면 일하는 프로세스가 줄어 이용률이 떨어지는 징후를 쓴다

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] 자원 인스턴스가 여러 개이면 반드시 생기는 것은 아니고, 하나씩이면 순환 대기가 실제로 이뤄진 순간 이미 교착 상태다 (https://www.cs.uic.edu/~jbell/CourseNotes/OperatingSystems/7_Deadlocks.html (처방 출처: https://www.os-book.com/OS9/slide-dir/PDF-dir/ch7.pdf))
  - 원문: "if only one instance per resource type, then deadlock / if several instances per resource type, possibility of deadlock"
- [overstated] 방법마다 대가가 다르며, 락 순서 지정은 실무에서 가장 실용적이고 자주 쓰인다 (https://pages.cs.wisc.edu/~remzi/OSTEP/threads-bugs.pdf (처방의 인용문 기준, PDF 본문은 직접 확인하지 못함))
  - 원문: "Probably the most practical prevention technique (and certainly one that is frequently employed) is to write your locking code such that you never induce a circular wait."
- [supported] 대상을 골라야 하고, 회수당한 쪽은 안전한 상태로 롤백해 다시 시작해야 함 (https://www.cs.uic.edu/~jbell/CourseNotes/OperatingSystems/7_Deadlocks.html)
  - 원문: "Selecting a victim – minimize cost / Rollback – return to some safe state, restart process for that state" (문서에서 글자로 확인하지 못함)
- [supported] 교착 상태가 생긴 뒤 (주기적으로 또는 요청이 막힐 때) (https://www.cs.uic.edu/~jbell/CourseNotes/OperatingSystems/7_Deadlocks.html)
  - 원문: "Do deadlock detection after every resource allocation which cannot be immediately granted."
- [supported] 요청이 Need를 넘으면 오류, Available을 넘으면 대기이며, 두 검사를 통과한 뒤 가정 할당하고 안전성을 검사한다 (https://www.cs.uic.edu/~jbell/CourseNotes/OperatingSystems/7_Deadlocks.html)
  - 원문: "If Request_i ≤ Need_i go to step 2. Otherwise, raise error condition ... If Request_i ≤ Available, go to step 3. Otherwise Pi must wait ... Pretend to allocate requested resources to Pi" (문서에서 글자로 확인하지 못함)
- [supported] Windows와 UNIX 같은 범용 운영체제는 교착 상태 무시를 택한다 (https://www.cs.uic.edu/~jbell/CourseNotes/OperatingSystems/7_Deadlocks.html)
  - 원문: "This is the approach that both Windows and UNIX take."
- [supported] trylock 실패 시 가진 락을 풀고 재시도하면 라이브락이 생길 수 있고, 무작위 지연으로 완화한다 (https://pages.cs.wisc.edu/~remzi/OSTEP/threads-bugs.pdf (PDF 본문은 읽지 못했고, 이 자료를 포함한 웹 검색 요약으로 확인))
  - 원문: "One new problem does arise, however: livelock. ... one could add a random delay before looping back and trying the entire thing over again, thus decreasing the odds of repeated interference among competing threads."
- [supported] 인스턴스가 하나씩이면 자원 정점을 뺀 대기 그래프에서 사이클을 찾는다 (https://www.cs.uic.edu/~jbell/CourseNotes/OperatingSystems/7_Deadlocks.html)
  - 원문: "Maintain wait-for graph / Nodes are processes / Pi → Pj if Pi is waiting for Pj / Periodically invoke an algorithm that searches for a cycle in the graph." (문서에서 글자로 확인하지 못함)
- [overstated] 데이터베이스는 교착 상태를 탐지해 트랜잭션을 중단(롤백)하는 방식으로 회복한다 (https://www.postgresql.org/docs/current/explicit-locking.html)
  - 원문: "PostgreSQL automatically detects deadlock situations and resolves them by aborting one of the transactions involved, allowing the other(s) to complete."
