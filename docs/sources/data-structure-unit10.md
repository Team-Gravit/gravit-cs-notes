# 출처 기록: data-structure/unit10

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `54ad853d3646`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 36 · 조건 빠짐 2 · 근거 못 찾음 4 · 빠진 개념 3 · 그림 오류 3 · 흐름 3 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 공식 | [NIST Dictionary of Algorithms and Data Structures: graph, complete graph, bipartite graph, undirected graph, Hamiltonian path, sparse graph](https://xlinux.nist.gov/dads/HTML/graph.html) (2027-01-02 열람) | 3행 |
| 교재 | [Jeff Erickson, Algorithms, Ch. 5 Basic Graph Algorithms](https://jeffe.cs.illinois.edu/teaching/algorithms/book/05-graphs.pdf) (저자 공식 사이트 공개판) | 26행, 27행, 29행, 64행, 65행, 66행, 67행, 69행, 70행, 71행, 83행, 86행, 88행, 94행, 121행, 147행, 169행 |
| 교재 | [Jeff Erickson, Algorithms, Ch. 6 Depth-First Search](https://jeffe.cs.illinois.edu/teaching/algorithms/book/06-dfs.pdf) (저자 공식 사이트 공개판) | 30행, 104행, 105행, 109행, 113행, 129행, 143행, 149행 |
| 교재 | [Jeff Erickson, Algorithms, Ch. 12 NP-Hardness](https://jeffe.cs.illinois.edu/teaching/algorithms/book/12-nphard.pdf) (저자 공식 사이트 공개판) | 163행 |
| 교재 | [Lehman, Leighton, Meyer, Mathematics for Computer Science](https://courses.csail.mit.edu/6.042/spring18/mcs.pdf) (2018-06-06) | 4행, 28행, 31행, 32행, 52행, 145행, 156행, 160행, 161행, 163행, 169행 |
| 교재 | [Sedgewick & Wayne, Algorithms 4/e, 4.1 Undirected Graphs](https://algs4.cs.princeton.edu/41graph/) | 직접 근거 아님 (열지 못함) |

## 고칠 곳

- **29행 조건 빠짐**: 연결: 어느 두 정점 사이에도 경로가 있다. 비연결: 경로가 없는 쌍이 있다
  - 이 정의가 무방향 그래프 기준임을 밝히고, 방향 그래프에서는 양방향으로 모두 도달할 수 있으면 강한 연결, 방향을 무시했을 때만 이어지면 약한 연결로 구분한다고 한 줄 덧붙인다.
  - 원문: "A directed graph is strongly connected if every vertex is reachable from every other vertex."
  - 출처: [Jeff Erickson, Algorithms, Ch. 5 Basic Graph Algorithms](https://jeffe.cs.illinois.edu/teaching/algorithms/book/05-graphs.pdf)
- **121행 조건 빠짐**:             if v == parent:
  - 부모 정점 번호로 건너뛰면 같은 두 정점을 잇는 평행 간선의 사이클을 놓치므로, 코드가 평행 간선이 없는 단순 그래프를 가정한다고 주석 한 줄을 단다.
  - 원문: "Graphs without loops and parallel edges are often called simple graphs; non-simple graphs are sometimes called multigraphs."
  - 출처: [Jeff Erickson, Algorithms, Ch. 5 Basic Graph Algorithms](https://jeffe.cs.illinois.edu/teaching/algorithms/book/05-graphs.pdf)
- **그림 data-structure/unit10/image4.png**: 제목은 '연결 그래프와 비연결 그래프'인데 비연결 예가 없다. 비연결 예는 image5에 있으므로 이 그림의 제목을 '연결 그래프'로 바꾸거나 두 예를 나란히 그려야 한다.
- **그림 data-structure/unit10/image5.png**: 제목에 있는 DAG가 그림에 없다. 이 그림은 비연결(이면서 비순환) 그래프 예이므로 제목을 그렇게 고치고, DAG 제목은 image6에 붙여야 한다.
- **그림 data-structure/unit10/image6.png**: 제목 '완전 그래프와 이분 그래프'와 내용이 전혀 다르다. 독자가 홀수 사이클이 있는 DAG를 이분 그래프로 배우게 된다. 제목을 'DAG'로 고치고, 완전 그래프와 이분 그래프를 그린 그림을 새로 넣어야 한다.

## 빠진 개념

- **기본 용어: 인접, 차수(무방향 차수, 방향의 진입·진출 차수), 경로, 사이클**: 3절의 deg(u), 5절의 사이클, 6절의 차수 조건이 모두 이 용어에 기대는데 정의가 없다. 차수의 합이 2E라는 사실은 인접 리스트 칸 수 2E의 이유이기도 하다.
  - 원문: "The degree of a node is its number of neighbors."
  - 출처: [Jeff Erickson, Algorithms, Ch. 5 Basic Graph Algorithms](https://jeffe.cs.illinois.edu/teaching/algorithms/book/05-graphs.pdf)
- **방향 그래프의 강한 연결과 약한 연결**: 연결을 '어느 두 정점 사이에도 경로'로 정의하면 A→B만 있는 방향 그래프가 연결인지 바로 묻게 되는데 답이 없다.
  - 원문: "A directed graph is strongly connected if and only if every pair of vertices is strongly connected."
  - 출처: [Jeff Erickson, Algorithms, Ch. 6 Depth-First Search](https://jeffe.cs.illinois.edu/teaching/algorithms/book/06-dfs.pdf)
- **방향 그래프의 오일러 회로 조건(모든 정점의 진입 차수 = 진출 차수)**: 6절 표가 무방향 조건이라고 한정해 두어 방향 그래프는 어떤지 이어서 묻게 된다. 들어온 만큼 나간다는 같은 이유로 바로 설명된다.
  - 원문: "if the in-degree of every vertex equals its out-degree in a finite, weakly connected digraph, then the digraph has an Euler tour."
  - 출처: [Lehman, Leighton, Meyer, Mathematics for Computer Science](https://courses.csail.mit.edu/6.042/spring18/mcs.pdf)

## 근거를 찾지 못한 곳

- 71행: 간선 없음은 가중치로 쓰이지 않는 값(무한대 등)으로 표시한다.
- 86행: 도로망·SNS는 정점 수에 비해 간선이 적어 대부분 리스트를 쓴다.
- 104행: 무방향 DFS의 간선은 트리 간선 아니면 되돌아가는 간선뿐이다
- 147행: 두 끝점이 이미 같은 집합인지 보는 Union-Find로도 판별할 수 있다

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] 이 정의는 무방향 기준. 방향 그래프는 모든 정점이 방향을 따라 서로 도달하면 강한 연결, 방향을 무시해야 이어지면 약한 연결 (https://jeffe.cs.illinois.edu/teaching/algorithms/book/05-graphs.pdf (처방 제시, 파일 크기 때문에 직접 확인 못 함) / 약한 연결의 정의는 https://classes.csail.mit.edu/6.042/spring18/cp7w.pdf 에서 확인)
  - 원문: "An undirected graph is connected if every vertex is reachable from every other vertex. / A directed graph is strongly connected if every vertex is reachable from every other vertex. / A digraph is weakly connected if there is a "path" between any two vertices that may follow edges backwards or forwards."
- [supported] 평행 간선이 없는 단순 그래프를 가정하며, 부모 번호로 건너뛰면 평행 간선의 사이클을 놓친다는 주석 추가 (https://jeffe.cs.illinois.edu/teaching/algorithms/book/05-graphs.pdf (처방 제시, 직접 확인 못 함. 코드 동작상으로도 성립))
  - 원문: "if (w == u) continue; // skip the back edge / // does this graph have two parallel edges? / // edge occurs twice" (문서에서 글자로 확인하지 못함)
- [supported] 인접, 차수(진입·진출), 경로, 사이클의 정의와 무방향 그래프의 차수 합 2E (https://jeffe.cs.illinois.edu/teaching/algorithms/book/05-graphs.pdf (처방 제시, 직접 확인 못 함))
  - 원문: "we say that u and v are adjacent. The degree of a node is its number of neighbors. / The in-degree of a vertex is its number of predecessors; the out-degree is its number of successors. / a cycle is a closed walk that enters and leaves each vertex at most once. / we counted each edge twice, as every edge is incident to two vertices." (문서에서 글자로 확인하지 못함)
- [supported] 강한 연결과 약한 연결의 구분 (https://jeffe.cs.illinois.edu/teaching/algorithms/book/06-dfs.pdf (처방 제시, 본문 텍스트를 읽지 못함). 약한 연결은 https://classes.csail.mit.edu/6.042/spring18/cp7w.pdf 에서 확인)
  - 원문: "A directed graph is strongly connected if and only if every pair of vertices is strongly connected. / A digraph is weakly connected if there is a "path" between any two vertices that may follow edges backwards or forwards."
- [supported] 방향 그래프의 오일러 회로 조건: 간선 있는 정점들이 약하게 연결되고 모든 정점의 진입 차수 = 진출 차수 (https://classes.csail.mit.edu/6.042/spring18/cp7w.pdf (Problem 3, 확인함))
  - 원문: "if a graph has an Euler tour, then the in-degree of each vertex equals its out-degree. / if the in-degree of every vertex equals its out-degree in a finite, weakly connected digraph, then the digraph has an Euler tour."
- [supported] 오일러 경로는 정점을 여러 번 지나도 된다 (오일러 경로 정의(간선만 한 번씩)에서 바로 따라 나옴. 별도 출처 확인 안 함)
  - 원문: "An Euler path is a path that uses every edge of a graph exactly once. / the path P enters v the same number of times that it leaves v (say s times)." (문서에서 글자로 확인하지 못함)
