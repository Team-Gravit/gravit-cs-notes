# 출처 기록: algorithm/unit12

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `493df9414b3e`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 41 · 조건 빠짐 1 · 과장 1 · 근거 못 찾음 1 · 빠진 개념 0 · 그림 오류 0 · 흐름 4 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 공식 | [Python 표준 라이브러리 graphlib](https://docs.python.org/3/library/graphlib.html) (Python 3 현재 문서) | 3행, 9행, 26행, 195행, 202행 |
| 공식 | [Python 표준 라이브러리 sys](https://docs.python.org/3/library/sys.html) (Python 3 현재 문서) | 136행 |
| 공식 | [Debian Policy Manual, Ch.7 Declaring relationships between packages](https://www.debian.org/doc/debian-policy/ch-relationships.html) (현재 문서) | 271행 |
| 공식 | [Node.js Modules: CommonJS modules — Cycles](https://nodejs.org/api/modules.html) (현재 문서) | 직접 근거 아님 |
| 교재 | [Jeff Erickson, Algorithms, Ch.6 Depth-First Search](https://jeffe.cs.illinois.edu/teaching/algorithms/book/06-dfs.pdf) (저자 공식 배포본(1판)) | 9행, 13행, 14행, 15행, 131행, 134행, 145행, 257행 |
| 교재 | [Jeff Erickson, Algorithms, Ch.5 Basic Graph Algorithms](https://jeffe.cs.illinois.edu/teaching/algorithms/book/05-graphs.pdf) (저자 공식 배포본(1판)) | 23행, 24행, 44행, 45행, 147행 |
| 교재 | [Jeff Erickson, Algorithms, Ch.12 NP-Hardness](https://jeffe.cs.illinois.edu/teaching/algorithms/book/12-nphard.pdf) (저자 공식 배포본(1판)) | 257행 |
| 교재 | [algs4 TopologicalX.java](https://raw.githubusercontent.com/kevin-wayne/algs4/master/src/main/java/edu/princeton/cs/algs4/TopologicalX.java) (master) | 34행, 35행, 36행, 53행, 55행, 60행, 91행, 102행, 144행 |
| 교재 | [algs4 DirectedCycleX.java](https://raw.githubusercontent.com/kevin-wayne/algs4/master/src/main/java/edu/princeton/cs/algs4/DirectedCycleX.java) (master) | 155행, 156행, 188행 |
| 교재 | [algs4 CPM.java](https://raw.githubusercontent.com/kevin-wayne/algs4/master/src/main/java/edu/princeton/cs/algs4/CPM.java) (master) | 211행, 216행, 255행 |
| 교재 | [Sedgewick & Wayne, 4.2 Directed Graphs (공식 슬라이드)](https://www.cs.princeton.edu/courses/archive/spring19/cos226/lectures/42DirectedGraphs.pdf) (2019-04-07) | 3행, 108행, 112행 |
| 교재 | [algs4 booksite 4.2 Directed Graphs](https://algs4.cs.princeton.edu/42digraph/) | 직접 근거 아님 (열지 못함) |

## 고칠 곳

- **26행 조건 빠짐**: 위의 사이클 그림에서 모든 노드의 진입 차수가 1인 이유도 같다. 먼저 시작할 노드가 하나도 없다.
  - 이 그림은 모든 노드가 사이클 위에 있는 경우이고, 사이클 밖에 진입 차수 0인 노드가 있으면 일부는 처리되다가 중간에 막힌다고 한 문장 덧붙여 '진입 차수 0인 노드가 있으면 사이클이 없다'는 오해를 막는다.
  - 원문: "If any cycle is detected, CycleError will be raised, but get_ready() can still be used to obtain as many nodes as possible until cycles block more progress."
  - 출처: [Python 표준 라이브러리 graphlib](https://docs.python.org/3/library/graphlib.html)
- **271행 과장**: 사이클이 발견되면 순서를 만들 수 없으므로 실패로 처리하고
  - 모든 의존을 지키는 순서는 만들 수 없으므로 보통 오류로 알리지만, Debian 패키지 설치처럼 순환의 한 곳을 끊고 진행하는 도구도 있다고 고친다(Node.js의 CommonJS도 순환 require를 허용한다).
  - 원문: "If there is a circular dependency among packages being installed or removed, installation or removal order honoring the dependency order is impossible, requiring the dependency loop be broken at some point and the dependency requirements violated for at least one package."
  - 출처: [Debian Policy Manual, Ch.7 Declaring relationships between packages](https://www.debian.org/doc/debian-policy/ch-relationships.html)

## 빠진 개념

- 없음

## 근거를 찾지 못한 곳

- 202행: 정렬 결과의 이웃한 노드가 모두 간선으로 이어져 있을 때뿐이다.

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [overstated] 모든 의존을 지키는 순서는 만들 수 없어 보통 실패로 처리하고 순환 정점을 보여 준다. Debian 패키지 설치는 순환의 한 곳을 끊고 진행하며, Node.js CommonJS는 순환 require에서 아직 다 실행되지 않은 모듈의 exports를 돌려준다 (https://www.debian.org/doc/debian-policy/ch-relationships.html , https://nodejs.org/api/modules.html#cycles)
  - 원문: "Debian: "installation or removal order honoring the dependency order is impossible, requiring the dependency loop be broken at some point" / "However, unlike with Depends, Pre-Depends does not permit circular dependencies to be broken. If a circular dependency is encountered while attempting to honor Pre-Depends, the installation will be aborted." / Node.js: "an unfinished copy of the a.js exports object is returned to the b.js module.""
- [supported] 모든 정점이 사이클 위에 있는 경우라고 밝히고, 사이클 밖에 진입 차수 0인 정점이 있으면 일부가 처리되다 중간에 막힌다고 덧붙임 (https://docs.python.org/3/library/graphlib.html)
  - 원문: ""If any cycle is detected, CycleError will be raised, but get_ready() can still be used to obtain as many nodes as possible until cycles block more progress." / "Initially it returns all nodes with no predecessors""
- [overstated] Debian 패키지 설치는 순환 의존이 있으면 순환의 한 곳을 끊고 진행한다 (https://www.debian.org/doc/debian-policy/ch-relationships.html)
  - 원문: ""requiring the dependency loop be broken at some point and the dependency requirements violated for at least one package." / "However, unlike with Depends, Pre-Depends does not permit circular dependencies to be broken. If a circular dependency is encountered while attempting to honor Pre-Depends, the installation will be aborted.""
- [supported] Node.js CommonJS는 순환 require에서 완성되지 않은 exports를 돌려준다 (https://nodejs.org/api/modules.html#cycles)
  - 원문: ""When there are circular require() calls, a module might not have finished executing when it is returned." / "In order to prevent an infinite loop, an unfinished copy of the a.js exports object is returned to the b.js module.""
