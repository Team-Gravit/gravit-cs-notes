# 출처 기록: algorithm/unit16

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `c3c40f069396`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 53 · 조건 빠짐 3 · 근거 못 찾음 1 · 빠진 개념 2 · 그림 오류 0 · 흐름 3 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 공식 | [Python heapq 공식 문서](https://docs.python.org/3/library/heapq.html) (Python 3 현재 문서) | 71행 |
| 교재 | [Kleinberg·Tardos Algorithm Design 공식 강의 슬라이드: Greedy Algorithms II (Kevin Wayne)](https://www.cs.princeton.edu/~wayne/kleinberg-tardos/pdf/04GreedyAlgorithmsII.pdf) (쪽 수 83쪽, 판 표기 미확인) | 3행, 5행, 13행, 19행, 21행, 23행, 31행, 36행, 38행, 49행, 50행, 56행, 57행, 58행, 59행, 86행, 89행, 95행, 97행, 142행, 147행, 156행, 165행, 173행 |
| 교재 | [Jeff Erickson, Algorithms, 7장 Minimum Spanning Trees](https://jeffe.cs.illinois.edu/teaching/algorithms/book/07-mst.pdf) (저자 공식 배포본, 판 표기 미확인) | 25행, 35행, 36행, 40행, 61행, 72행, 130행, 133행, 134행 |
| 교재 | [Jeff Erickson, Algorithms, 8장 Shortest Paths](https://jeffe.cs.illinois.edu/teaching/algorithms/book/08-sssp.pdf) (저자 공식 배포본, 판 표기 미확인) | 148행, 150행, 154행 |
| 교재 | [Sedgewick·Wayne Algorithms 4판 슬라이드: 4.3 Minimum Spanning Trees](https://www.cs.princeton.edu/courses/archive/spring13/cos226/lectures/43MinimumSpanningTrees.pdf) (4판, 2013년 봄 강의 배포본) | 25행, 35행, 38행, 46행, 90행, 95행, 130행, 131행, 156행 |
| 교재 | [Kleinberg·Tardos 공식 강의 슬라이드: Union-Find (Kevin Wayne)](https://www.cs.princeton.edu/~wayne/kleinberg-tardos/pdf/UnionFind.pdf) (쪽 수 59쪽, 판 표기 미확인) | 105행, 133행 |
| 교재 | [Princeton COS 226 Minimum Spanning Tree 슬라이드](https://www.cs.princeton.edu/courses/archive/spr02/cs226/lectures/mst-4up.pdf) (2002년 봄) | 129행 |
| 교재 | [Algorithms 4판 booksite 4.3](https://algs4.cs.princeton.edu/43mst/) | 직접 근거 아님 (열지 못함) |

## 고칠 곳

- **35행 조건 빠짐**: Prim: 간선 선택
  - 컷 속성이 쓰이는 곳에 Kruskal의 간선 채택도 넣고, 한쪽 끝점이 속한 컴포넌트와 나머지를 컷으로 보면 채택한 간선이 그 컷의 최소 간선이라고 한 문장으로 설명한다.
  - 원문: "・Suppose Kruskal's algorithm colors the edge e = v–w black. ・Cut = set of vertices connected to v in tree T. ・No crossing edge is black. ・No crossing edge has lower weight. Why?"
  - 출처: [Sedgewick·Wayne Algorithms 4판 슬라이드: 4.3 Minimum Spanning Trees](https://www.cs.princeton.edu/courses/archive/spring13/cos226/lectures/43MinimumSpanningTrees.pdf)
- **131행 조건 빠짐**: 간선이 많은 밀집 그래프 (행렬 O(V²))
  - 밀집 그래프에서 유리한 것은 배열로 구현한 Prim이고, 희소 그래프에서는 힙 Prim도 Kruskal과 같은 O(E log V)라고 구현별로 나누어 적는다.
  - 원문: "・Array implementation optimal for dense graphs. ・Binary heap much faster for sparse graphs."
  - 출처: [Sedgewick·Wayne Algorithms 4판 슬라이드: 4.3 Minimum Spanning Trees](https://www.cs.princeton.edu/courses/archive/spring13/cos226/lectures/43MinimumSpanningTrees.pdf)
- **173행 조건 빠짐**: 코드에서는 `used == n - 1`을 `used == n - K`로 바꾸면 된다
  - 위 코드는 간선을 채택한 뒤에만 개수를 검사해 K=n(0번 반복)이면 멈추지 않고 전부 합쳐지므로, 검사를 반복문 맨 앞으로 옮기거나 K<n 조건을 적는다.
  - 원문: "・Repeat n – k times (until there are exactly k clusters)."
  - 출처: [Kleinberg·Tardos Algorithm Design 공식 강의 슬라이드: Greedy Algorithms II (Kevin Wayne)](https://www.cs.princeton.edu/~wayne/kleinberg-tardos/pdf/04GreedyAlgorithmsII.pdf)

## 빠진 개념

- **배열로 구현한 Prim: 트리 밖 정점마다 트리까지의 최소 간선 값 key[v]를 두고, 매 단계 O(V) 선택과 O(V) 갱신을 해서 O(V²)이 되는 과정**: 5절은 인접 행렬 O(V²)을 밀집 그래프의 선택 근거로 쓰고 6절은 key[v] 갱신식을 쓰지만, 3절 코드는 간선을 힙에 쌓는 방식뿐이라 O(V²)과 key[v]가 어디서 나왔는지 알 수 없다.
  - 원문: "■ V - 1 iterations since each iteration adds 1 vertex."
  - 출처: [Princeton COS 226 Minimum Spanning Tree 슬라이드](https://www.cs.princeton.edu/courses/archive/spr02/cs226/lectures/mst-4up.pdf)
- **코드에서 그래프가 연결되지 않은 경우를 확인하는 방법**: 1절에서 연결되지 않으면 신장 트리가 없다고 했지만 두 코드는 이 경우에도 합을 그대로 돌려준다. Prim은 시작 정점의 컴포넌트 합만, Kruskal은 숲의 합을 돌려주므로 방문 정점 수가 n인지, 채택 간선 수가 n-1인지 확인해야 한다는 답이 필요하다.
  - 원문: "A. Compute minimum spanning forest = MST of each component."
  - 출처: [Sedgewick·Wayne Algorithms 4판 슬라이드: 4.3 Minimum Spanning Trees](https://www.cs.princeton.edu/courses/archive/spring13/cos226/lectures/43MinimumSpanningTrees.pdf)

## 근거를 찾지 못한 곳

- 156행: 가중치에 같은 상수를 더해도 MST는 그대로이기 때문이다

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] Prim의 간선 선택과 Kruskal의 간선 채택 모두에 쓰인다. Kruskal은 한쪽 끝점의 컴포넌트와 나머지를 컷으로 본다 (https://www.cs.princeton.edu/courses/archive/spr02/cs226/lectures/mst-4up.pdf)
  - 원문: "Proof. Identical to proof of correctness for Prim's algorithm except that you let S be the set of nodes in component of F containing v."
- [overstated] 밀집 그래프에서 유리한 것은 배열로 구현한 Prim이다. 희소 그래프에서는 힙 Prim도 Kruskal과 같은 O(E log V)다 (https://www.cs.princeton.edu/courses/archive/spr02/cs226/lectures/mst-4up.pdf)
  - 원문: "Classic Prim is optimal for dense graphs. / Heap implementation far better for sparse graphs."
- [supported] 개수 검사를 반복문 맨 앞으로 옮겨 K=n이면 아무것도 합치지 않고 끝난다 (코드 동작으로 확인. 감사관이 제시한 https://www.cs.princeton.edu/~wayne/kleinberg-tardos/pdf/04GreedyAlgorithmsII.pdf 는 용량 초과로 직접 열지 못함)
  - 원문: "Repeat n – k times (until there are exactly k clusters). ... This procedure is precisely Kruskal's algorithm (except we stop when there are k connected components)."
- [supported] 배열 Prim은 트리 밖 정점마다 트리까지의 최소 간선 값을 두고, 매 단계 O(V) 선택과 O(V) 갱신을 해서 O(V²)이다 (https://www.cs.princeton.edu/courses/archive/spr02/cs226/lectures/mst-4up.pdf)
  - 원문: "Choose next vertex to add to S by minimum dist[w] value. – O(V) time. / For each neighbor w of v, if w is closer to v than to a vertex in S, update dist[w]. – O(V) time. / O(V2) overall."
- [supported] 이미 고른 간선이 가로지르지 않는 컷에서 고르면, 지금까지 고른 간선을 모두 포함한 MST가 계속 존재한다 (https://www.cs.princeton.edu/courses/archive/spr02/cs226/lectures/mst-4up.pdf)
  - 원문: "Invariant: There exists a MST T* containing all of the edges in F. ... e ∉ F by definition of S – T* ∪ { f } - { e } satisfies invariant"
- [supported] 연결되지 않은 그래프에서는 Prim 코드가 시작 컴포넌트의 합을, Kruskal 코드가 숲의 합을 돌려주므로 방문 정점 수 n 또는 채택 간선 수 n-1을 확인해야 한다 (노트의 코드 동작으로 확인(처방이 제시한 spring13 슬라이드는 본문을 직접 확인하지 못함))
  - 원문: "Q. What if graph is not connected? A. Compute minimum spanning forest = MST of each component." (문서에서 글자로 확인하지 못함)
