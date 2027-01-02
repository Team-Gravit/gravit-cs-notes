# 출처 기록: data-structure/unit08

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `16ba7dd8bd4c`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 39 · 옛 정보 1 · 조건 빠짐 3 · 과장 1 · 근거 못 찾음 3 · 빠진 개념 0 · 그림 오류 0 · 흐름 4 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 공식 | [OpenJDK TreeMap.java](https://raw.githubusercontent.com/openjdk/jdk/master/src/java.base/share/classes/java/util/TreeMap.java) (master) | 77행, 81행, 85행, 89행, 90행, 91행, 97행 |
| 공식 | [Java SE 21 API: TreeMap](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/TreeMap.html) (Java SE 21) | 161행, 184행, 185행 |
| 공식 | [OpenJDK HashMap.java](https://raw.githubusercontent.com/openjdk/jdk/master/src/java.base/share/classes/java/util/HashMap.java) (master) | 188행 |
| 공식 | [Red-black Trees (rbtree) in Linux](https://docs.kernel.org/core-api/rbtree.html) (현재 커널 문서) | 93행, 97행, 159행 |
| 공식 | [EEVDF Scheduler](https://docs.kernel.org/scheduler/sched-eevdf.html) (현재 커널 문서) | 188행 |
| 공식 | [CFS Scheduler](https://docs.kernel.org/scheduler/sched-design-CFS.html) (현재 커널 문서) | 직접 근거 아님 |
| 교재 | [Performance Analysis of BSTs in System Software (Ben Pfaff)](https://benpfaff.org/papers/libavl.pdf) (SIGMETRICS 2004 확장판) | 3행, 9행, 68행, 83행, 113행, 156행, 157행, 161행, 163행, 177행 |
| 교재 | [Open Data Structures 9.2 RedBlackTree (Pat Morin)](https://opendatastructures.org/ods-java/9_2_RedBlackTree_Simulated_.html) (Java판) | 78행, 79행, 165행 |
| 교재 | [Open Data Structures 7.2 Treap (회전 설명)](https://opendatastructures.org/ods-java/7_2_Treap_Randomized_Binary.html) (Java판) | 26행, 34행, 36행, 126행 |
| 교재 | [Amortized Rotation Cost in AVL Trees (Amani, Lai, Tarjan)](https://arxiv.org/pdf/1506.03528) (arXiv v1, 2015) | 17행, 35행, 38행, 40행, 46행, 59행, 60행, 61행, 62행, 103행, 109행, 111행, 158행 |
| 교재 | [Algorithms 4th ed. 3.3 Balanced Search Trees](https://algs4.cs.princeton.edu/33balanced/) | 직접 근거 아님 (열지 못함) |
| 교재 | [OpenDSA: The AVL Tree](https://opendsa-server.cs.vt.edu/ODSA/Books/Everything/html/AVL.html) | 직접 근거 아님 (열지 못함) |

## 고칠 곳

- **40행 조건 빠짐**: 높이를 다시 계산할 노드도 x와 y 둘뿐이다
  - 회전에 참여한 노드 중에서는 x와 y 둘뿐이고, 회전한 서브트리의 높이가 달라지면 조상 높이도 위로 올라가며 갱신해야 한다(5절)고 범위를 밝힌다.
  - 원문: "Each application of a case in Figure 2 either restores the rank rule or creates a new violation at the parent of the previously violating node."
  - 출처: [Amortized Rotation Cost in AVL Trees (Amani, Lai, Tarjan)](https://arxiv.org/pdf/1506.03528)
- **85행 조건 빠짐**: 부모가 Red일 때 생기는 "Red 연속"(규칙 3)만 고치면 된다
  - 빈 트리의 첫 노드나 재색칠이 루트까지 올라간 경우에는 루트가 Red가 되어 규칙 2가 깨지므로, 삽입 마지막에 루트를 항상 Black으로 칠한다는 단계를 덧붙인다.
  - 원문: "root.color = BLACK;"
  - 출처: [OpenJDK TreeMap.java](https://raw.githubusercontent.com/openjdk/jdk/master/src/java.base/share/classes/java/util/TreeMap.java)
- **163행 과장**: 쓰기는 회전이 적은 Red-Black이 유리하다
  - 최악 회전 수가 적은 것은 삭제이고 삽입은 둘 다 최대 2번이므로, "삭제가 잦으면 Red-Black이 유리한 경향이 있지만 실제 속도는 입력 순서와 작업 비율에 따라 뒤집힐 수 있다"로 낮춘다.
  - 원문: "in two of our experiments red-black performance was better than AVL performance and in the other one it was the reverse"
  - 출처: [Performance Analysis of BSTs in System Software (Ben Pfaff)](https://benpfaff.org/papers/libavl.pdf)
- **188행 조건 빠짐**: 한 버킷에 노드가 너무 많이 몰리면 그 버킷을 트리로 바꿔 최악을 O(log N)으로 줄인다
  - O(log N)은 키의 해시값이 서로 다르거나 키를 비교할 수 있을 때(Comparable)의 보장이며, 테이블이 작으면 트리로 바꾸는 대신 크기를 늘린다는 조건을 짧게 붙이거나 unit09로 넘긴다.
  - 원문: "providing worst-case O(log n) operations when keys either have distinct hashes or are"
  - 출처: [OpenJDK HashMap.java](https://raw.githubusercontent.com/openjdk/jdk/master/src/java.base/share/classes/java/util/HashMap.java)
- **188행 옛 정보**: 리눅스 CFS 스케줄러도 실행 대기 프로세스를 Red-Black 트리로 관리한다
  - CFS는 6.6부터 EEVDF로 넘어가는 중인 이전 스케줄러이므로 "리눅스의 CFS 스케줄러(커널 6.6부터 EEVDF로 전환)는"처럼 버전 조건을 밝힌다.
  - 원문: "The Linux kernel began transitioning to EEVDF in version 6.6"
  - 출처: [EEVDF Scheduler](https://docs.kernel.org/scheduler/sched-eevdf.html)

## 빠진 개념

- 없음

## 근거를 찾지 못한 곳

- 46행: 문헌에 따라 부호를 반대로(오른쪽 - 왼쪽) 정의하기도 하며
- 68행: 최소 노드 수는 `N(h) = N(h-1) + N(h-2) + 1`로
- 81행: 위키백과는 이를 빼고 NIL을 Black으로 본다는 규칙만 둔다

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] 빈 트리의 첫 노드나 재색칠이 올라간 루트는 Red가 되어 규칙 2가 깨지므로, 삽입 마지막에 루트를 항상 Black으로 칠한다 (https://raw.githubusercontent.com/openjdk/jdk/master/src/java.base/share/classes/java/util/TreeMap.java)
  - 원문: "while (x != null && x != root && x.parent.color == RED) { … } root.color = BLACK;"
- [overstated] Red-Black은 삭제 때 회전이 적어 삽입·삭제가 섞인 곳에 맞고 삭제가 잦으면 유리한 경향이 있지만, 실제 속도는 입력 순서와 작업 비율에 따라 뒤집힐 수 있다 (https://benpfaff.org/papers/libavl.pdf (본문은 읽지 못함. 검색 결과 요약으로만 확인))
  - 원문: "in two of our experiments red-black performance was better than AVL performance and in the other one it was the reverse"
- [supported] 리눅스의 CFS 스케줄러(커널 6.6부터 EEVDF로 전환)는 실행 대기 프로세스를 Red-Black 트리로 관리한다 (https://docs.kernel.org/scheduler/sched-eevdf.html)
  - 원문: "The Linux kernel began transitioning to EEVDF in version 6.6 / CFS maintains a time-ordered rbtree, where all runnable tasks are sorted by the p->se.vruntime key." (문서에서 글자로 확인하지 못함)
- [not_supported] 회전에 참여한 노드 중에서는 x와 y 둘뿐이고, 회전한 서브트리의 높이가 달라지면 조상 높이도 갱신한다 (https://arxiv.org/pdf/1506.03528 (처방에 제시된 출처, 직접 열지 않음))
  - 원문: "Each application of a case in Figure 2 either restores the rank rule or creates a new violation at the parent of the previously violating node."
- [supported] 테이블이 작으면 트리로 바꾸는 대신 크기를 늘린다. O(log N)은 키의 해시 값이 서로 다르거나 키를 비교할 수 있을 때의 보장이다 (https://raw.githubusercontent.com/openjdk/jdk/master/src/java.base/share/classes/java/util/HashMap.java)
  - 원문: "Replaces all linked nodes in bin at index for given hash unless table is too small, in which case resizes instead."
- [supported] 삽입의 마지막에는 루트를 항상 Black으로 칠한다 (https://raw.githubusercontent.com/openjdk/jdk/master/src/java.base/share/classes/java/util/TreeMap.java)
  - 원문: "root.color = BLACK;"
- [supported] CFS는 커널 6.6부터 EEVDF로 전환한다 (https://docs.kernel.org/scheduler/sched-eevdf.html)
  - 원문: "The Linux kernel began transitioning to EEVDF in version 6.6 (as a new option in 2024)"
- [supported] HashMap은 테이블이 작으면 트리화 대신 크기를 늘린다 (https://raw.githubusercontent.com/openjdk/jdk/master/src/java.base/share/classes/java/util/HashMap.java)
  - 원문: "Replaces all linked nodes in bin at index for given hash unless table is too small, in which case resizes instead."
