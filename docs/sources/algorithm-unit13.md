# 출처 기록: algorithm/unit13

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `56e41a4c0c7d`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 52 · 틀림 2 · 조건 빠짐 2 · 과장 2 · 근거 못 찾음 1 · 빠진 개념 0 · 그림 오류 0 · 흐름 3 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 공식 | [CPython 소스 pycore_ceval.h](https://raw.githubusercontent.com/python/cpython/main/Include/internal/pycore_ceval.h) (main 브랜치) | 78행 |
| 공식 | [Python 3 문서 — Built-in Exceptions](https://docs.python.org/3/library/exceptions.html) (Python 3 현재 문서) | 78행 |
| 공식 | [Python 3 문서 — collections.deque](https://docs.python.org/3/library/collections.html) (Python 3 현재 문서) | 91행 |
| 공식 | [Python 3 튜토리얼 — An Informal Introduction](https://docs.python.org/3/tutorial/introduction.html) (Python 3 현재 문서) | 143행 |
| 교재 | [Jeff Erickson, Algorithms — Ch.5 Basic Graph Algorithms](https://jeffe.cs.illinois.edu/teaching/algorithms/book/05-graphs.pdf) (1판(2019) 저자 공식 PDF) | 3행, 16행, 17행, 20행, 26행, 43행, 50행, 73행, 101행, 120행, 145행, 201행, 218행 |
| 교재 | [Jeff Erickson, Algorithms — Ch.6 Depth-First Search](https://jeffe.cs.illinois.edu/teaching/algorithms/book/06-dfs.pdf) (1판(2019) 저자 공식 PDF) | 32행, 76행, 111행, 120행, 152행, 158행, 159행, 160행, 161행, 163행, 165행, 173행, 174행, 176행, 184행, 193행, 204행 |
| 교재 | [Jeff Erickson, Algorithms — Ch.8 Shortest Paths](https://jeffe.cs.illinois.edu/teaching/algorithms/book/08-sssp.pdf) (1판(2019) 저자 공식 PDF) | 11행, 94행, 99행, 101행, 107행, 112행, 146행, 202행, 203행, 213행 |
| 교재 | [Kleinberg & Tardos, Algorithm Design — 공식 강의 슬라이드 3. Graphs](https://www.cs.princeton.edu/~wayne/kleinberg-tardos/pdf/03Graphs.pdf) (2019-04-01 갱신본) | 217행 |
| 교재 | [Skiena, The Algorithm Design Manual — 저자 슬라이드 Lecture 12](https://www3.cs.stonybrook.edu/~skiena/373/videos/pdf/L12.pdf) (저자 공식 주소본(날짜 표기 미확인)) | 165행, 171행 |
| 교재 | [Poole & Mackworth, Artificial Intelligence 3e — 3.5 Uninformed Search Strategies](https://artint.info/3e/html/ArtInt3e.Ch3.S5.html) (3판 공식 온라인판) | 26행, 205행, 214행, 215행, 216행, 220행 |
| 교재 | [Pat Morin, Open Data Structures — 12.3 Graph Traversal](https://opendatastructures.org/ods-python/12_3_Graph_Traversal.html) (Python판 공식 온라인판) | 직접 근거 아님 |
| 교재 | [Sedgewick & Wayne, Algorithms 4e — 4.1 Undirected Graphs](https://algs4.cs.princeton.edu/41graph/) (4판) | 직접 근거 아님 (열지 못함) |

## 고칠 곳

- **76행 조건 빠짐**: 방문 순서나 종료 시각이 중요하면 재귀 또는 꺼낼 때 처리를 쓴다
  - 방문 순서만 필요하면 꺼낼 때 처리로 충분하지만, 위의 dfs_stack은 이웃을 보기도 전에 정점을 pop해 끝나는 시점을 알 수 없으므로 종료 시각이 필요하면 재귀를 쓰거나 스택에 '종료' 표시를 함께 넣어야 한다고 나눠 적는다.
  - 원문: "assigns v.post (and advances the clock) just before popping v"
  - 출처: [Jeff Erickson, Algorithms — Ch.6 Depth-First Search](https://jeffe.cs.illinois.edu/teaching/algorithms/book/06-dfs.pdf)
- **101행 과장**: BFS는 **넣을 때** 방문 처리해야 한다
  - 꺼낼 때 표시하는 큐 방식(교재의 일반형)도 최단 경로 트리와 O(V+E)를 얻으므로, '반드시'가 아니라 '중복 삽입을 막아 큐를 O(V)로 유지하려고 보통 넣을 때 처리한다'로 바꾼다.
  - 원문: "the breadth-first spanning tree formed by the parent edges contains shortest paths from the start vertex s to every other vertex in its component"
  - 출처: [Jeff Erickson, Algorithms — Ch.5 Basic Graph Algorithms](https://jeffe.cs.illinois.edu/teaching/algorithms/book/05-graphs.pdf)
- **120행 조건 빠짐**: 탐색을 새로 시작하고 그 횟수를 세면 연결 요소의 수가 나온다
  - 이 방법은 무방향 그래프에서만 맞고, 방향 그래프에서는 시작 순서에 따라 횟수가 달라진다는 조건을 한 문장 붙인다.
  - 원문: "may discover any number of “components” between 1 and V , even when the graph is “connected”, depending on the precise structure of the graph and the order in which the wrapper algorithm visits the vertices."
  - 출처: [Jeff Erickson, Algorithms — Ch.6 Depth-First Search](https://jeffe.cs.illinois.edu/teaching/algorithms/book/06-dfs.pdf)
- **152행 과장**: 이 시각으로 DFS가 지나며 만난 모든 간선을 네 가지로 나눈다
  - 트리 간선과 순방향 간선은 시각 관계가 같으므로 '시각과, v를 그 간선으로 처음 발견했는지'로 나눈다고 쓰고, 표의 트리 행에도 d[u] < d[v] < f[v] < f[u]를 적는다.
  - 원문: "In either case, u is a proper ancestor of v in the depth-first forest, and u.pre < v.pre < v.post < u.post."
  - 출처: [Jeff Erickson, Algorithms — Ch.6 Depth-First Search](https://jeffe.cs.illinois.edu/teaching/algorithms/book/06-dfs.pdf)
- **165행 틀림**: u가 끝나기 전에 이 간선을 통해 v도 방문되므로 두 정점은 항상 조상과 자손 관계가 된다
  - v는 이 간선으로 직접 방문될 수도(트리 간선), 다른 경로로 먼저 방문될 수도(후진 간선) 있으므로 '이 간선을 통해'를 빼고 '늦어도 u가 끝나기 전에는 v가 방문되므로'로 고친다.
  - 원문: "then DFS(v) must be called during the execution of DFS(u), either directly or through some intermediate recursive calls."
  - 출처: [Jeff Erickson, Algorithms — Ch.6 Depth-First Search](https://jeffe.cs.illinois.edu/teaching/algorithms/book/06-dfs.pdf)
- **203행 틀림**: 간선 가중치가 없거나 모두 같을 때만 최소 간선 수를 보장한다
  - BFS는 가중치를 보지 않으므로 최소 간선 수는 언제나 구하며, 조건이 붙는 것은 그것이 최단 경로(가중치 합 최소)와 같아지는 경우이므로 '간선 수는 항상 최소지만, 가중치가 없거나 모두 같은 양수일 때만 그것이 최단 경로다'로 고친다. 1절 표의 '(가중치 없을 때)'도 함께 맞춘다.
  - 원문: "In the simplest special case of the shortest path problem, all edges have weight 1, and the length of a path is just the number of edges."
  - 출처: [Jeff Erickson, Algorithms — Ch.8 Shortest Paths](https://jeffe.cs.illinois.edu/teaching/algorithms/book/08-sssp.pdf)

## 빠진 개념

- 없음

## 근거를 찾지 못한 곳

- 202행: 층 단위로 재귀를 쓸 수도 있으나 부자연스럽다

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [overstated] 방문 순서만 필요하면 재귀나 꺼낼 때 처리로 충분하고, 종료 시각이 필요하면 재귀를 쓰거나 스택에 '종료' 표시를 함께 넣는다 (https://jeffe.cs.illinois.edu/teaching/algorithms/book/06-dfs.pdf (처방 제시, 원문 미대조))
  - 원문: "To obtain a DFS postorder, we make a further change to the algorithm: We delay popping a vertex until the entire depth-first search from it is finished." (문서에서 글자로 확인하지 못함)
- [supported] 무방향 그래프에서만 맞고, 방향 그래프에서는 시작 순서에 따라 횟수가 달라진다. 9절 표도 '연결 요소(무방향)'로 맞춤 (https://jeffe.cs.illinois.edu/teaching/algorithms/book/06-dfs.pdf (처방 제시, 원문 미대조))
  - 원문: "When the graph is directed, however, DFSAll may discover any number of “components” between 1 and V, even when the graph is “connected”, depending on the precise structure of the graph and the order in which the wrapper algorithm visits the vertices." (문서에서 글자로 확인하지 못함)
- [supported] 늦어도 u가 끝나기 전에는 v가 방문된다 (https://jeffe.cs.illinois.edu/teaching/algorithms/book/06-dfs.pdf (처방 제시, 원문 미대조))
  - 원문: "If v is new when DFS(u) begins, then DFS(v) must be called during the execution of DFS(u), either directly or through some intermediate recursive calls."
- [overstated] 간선 수는 항상 최소이고, 가중치가 없거나 모두 같은 양수일 때만 그것이 최단 경로다 (https://jeffe.cs.illinois.edu/teaching/algorithms/book/08-sssp.pdf (처방 제시, 원문 미대조))
  - 원문: "In the simplest special case of the shortest path problem, all edges have weight 1, and the length of a path is just the number of edges. This special case can be solved by a species of our generic graph-traversal algorithm called breadth-first search."
- [supported] 보통 넣을 때 처리한다. 꺼낼 때 처리해도 거리를 그때 확정하면 결과는 맞지만 중복이 들어가며, 넣을 때 처리하면 큐가 O(V)를 넘지 않는다 (https://jeffe.cs.illinois.edu/teaching/algorithms/book/05-graphs.pdf (처방 제시, 원문 미대조))
  - 원문: "Each vertex v is Pushed into the queue at most once, during phase dist(v)." (문서에서 글자로 확인하지 못함)
- [supported] 시각과 v를 그 간선으로 처음 발견했는지로 나누며, 트리 행에 d[u] < d[v] < f[v] < f[u]를 적음 (https://jeffe.cs.illinois.edu/teaching/algorithms/book/06-dfs.pdf (처방 제시, 원문 미대조))
  - 원문: "In either case, u is a proper ancestor of v in the depth-first forest, and u.pre < v.pre < v.post < u.post. – If DFS(u) calls DFS(v) directly, then u = v.parent and u→v is called a tree edge. – Otherwise, u→v is called a forward edge."
