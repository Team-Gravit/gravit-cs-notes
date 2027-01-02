# 출처 기록: algorithm/unit17

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `adfbb474bd18`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 46 · 틀림 1 · 조건 빠짐 3 · 과장 2 · 근거 못 찾음 3 · 빠진 개념 2 · 그림 오류 2 · 흐름 4 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 공식 | [Python 표준 라이브러리 문서: heapq](https://docs.python.org/3/library/heapq.html) (Python 3 현재판 (3.14에서 추가된 함수 포함)) | 99행 |
| 교재 | [Jeff Erickson, Algorithms, Chapter 8: Shortest Paths](https://jeffe.cs.illinois.edu/teaching/algorithms/book/08-sssp.pdf) (1st edition (2019), 저자 공식 사이트) | 3행, 12행, 16행, 18행, 24행, 29행, 32행, 63행, 68행, 69행, 101행, 102행, 111행, 113행, 121행, 129행, 152행, 153행, 161행, 172행, 193행, 228행, 229행 |
| 교재 | [Jeff Erickson, Algorithms, Chapter 9: All-Pairs Shortest Paths](https://jeffe.cs.illinois.edu/teaching/algorithms/book/09-apsp.pdf) (1st edition (2019), 저자 공식 사이트) | 17행, 123행, 205행, 212행, 220행, 221행 |
| 교재 | [Kleinberg-Tardos, Algorithm Design 공식 강의 슬라이드: Greedy Algorithms II (Dijkstra)](https://www.cs.princeton.edu/~wayne/kleinberg-tardos/pdf/04GreedyAlgorithmsII.pdf) (2020-02-25 갱신본) | 15행, 38행, 44행, 위치 못 찾음·그림, 47행, 48행, 110행, 235행 |
| 교재 | [Kleinberg-Tardos, Algorithm Design 공식 강의 슬라이드: Dynamic Programming II (Bellman-Ford-Moore)](https://www.cs.princeton.edu/~wayne/kleinberg-tardos/pdf/06DynamicProgrammingII.pdf) (2021-05-19 갱신본) | 11행, 16행, 159행 |
| 교재 | [algs4 공식 소스 FloydWarshall.java](https://raw.githubusercontent.com/kevin-wayne/algs4/master/src/main/java/edu/princeton/cs/algs4/FloydWarshall.java) (master 브랜치) | 13행, 199행, 210행, 222행 |
| 교재 | [algs4 공식 소스 BellmanFordSP.java](https://raw.githubusercontent.com/kevin-wayne/algs4/master/src/main/java/edu/princeton/cs/algs4/BellmanFordSP.java) (master 브랜치) | 191행 |
| 교재 | [Algorithms 4판 4.4절 Shortest Paths 웹페이지](https://algs4.cs.princeton.edu/44sp/) | 직접 근거 아님 (열지 못함) |

## 고칠 곳

- **12행 조건 빠짐**: 한 시작점 → 모든 정점. 음수 간선 가능, 음수 사이클 **감지**
  - 벨만-포드와 플로이드-워셜의 '음수 간선 가능'은 방향 그래프 기준이며, 무방향 음수 간선은 양방향 간선으로 바꾸면 그 자체가 음수 사이클이 된다고 한 문장 덧붙인다.
  - 원문: "We cannot simply replace every undirected edge with a pair of directed edges, because this would transform any negative edge into a short negative cycle."
  - 출처: [Jeff Erickson, Algorithms, Chapter 8: Shortest Paths](https://jeffe.cs.illinois.edu/teaching/algorithms/book/08-sssp.pdf)
- **44행 과장**: u를 다른 정점 쪽으로 돌아서 가면 거리가 줄지 않고 늘기만 하기 때문이다
  - 가중치 0이면 거리가 같을 수도 있으므로 '아직 확정되지 않은 다른 정점을 거쳐 u로 와도 지금 거리보다 짧아질 수 없기 때문이다'로 고친다.
  - 원문: "The length of P is already ≥ π (v) as soon"
  - 출처: [Kleinberg-Tardos, Algorithm Design 공식 강의 슬라이드: Greedy Algorithms II (Dijkstra)](https://www.cs.princeton.edu/~wayne/kleinberg-tardos/pdf/04GreedyAlgorithmsII.pdf)
- **위치 못 찾음·그림 틀림**: ③ 노드 d 선택. 거리 정보 업데이트
  - d에서 나가는 간선만 완화하면 f는 아직 ∞여야 하므로, ③을 '노드 c 선택'(e=∞, f=7)으로, ④를 '노드 d 선택'(e=5, f=7)으로 두 그림의 순서를 바꾼다.
  - 원문: "More specifically, suppose u is added to S and there is an edge e = (u, v) leaving u. Then, it suffices to update:"
  - 출처: [Kleinberg-Tardos, Algorithm Design 공식 강의 슬라이드: Greedy Algorithms II (Dijkstra)](https://www.cs.princeton.edu/~wayne/kleinberg-tardos/pdf/04GreedyAlgorithmsII.pdf)
- **121행 조건 빠짐**: B→A(−2)를 완화하면 1이 나오지만 A는 이미 확정이라 되돌리지 않는다
  - 이 설명은 확정 정점을 다시 갱신하지 않는 구현에만 맞고, 3-3 코드에는 확정 검사가 없어 이 그래프에서 A=1을 다시 넣어 맞는 답을 낸다고 밝힌 뒤, 그런 구현도 음수 간선에서는 최악 지수 시간이 걸리고 음수 사이클이면 끝나지 않는다고 덧붙인다.
  - 원문: "Dijkstra’s algorithm is an instance of Ford’s general strategy, which implies that it correctly computes shortest paths, provided there are no negative cycles in G."
  - 출처: [Jeff Erickson, Algorithms, Chapter 8: Shortest Paths](https://jeffe.cs.illinois.edu/teaching/algorithms/book/08-sssp.pdf)
- **159행 과장**: 라운드를 한 번 돌 때마다 최단 경로의 간선이 하나씩 확정되어
  - 4-2 예시처럼 간선 순서에 따라 한 라운드에 여러 개가 확정되기도 하므로 '적어도 하나씩 확정되어'로 고친다.
  - 원문: "d[v] ≤ length of shortest path that uses ≤ i edges"
  - 출처: [Kleinberg-Tardos, Algorithm Design 공식 강의 슬라이드: Dynamic Programming II (Bellman-Ford-Moore)](https://www.cs.princeton.edu/~wayne/kleinberg-tardos/pdf/06DynamicProgrammingII.pdf)
- **193행 조건 빠짐**: 음수 사이클이 있으면 사이클을 돌 때마다 거리가 줄어 최단 거리가 정의되지 않는다
  - 최단 거리가 정의되지 않는 것은 시작점에서 음수 사이클을 거쳐 갈 수 있는 정점이며, 사이클과 무관한 정점의 최단 거리는 그대로 존재한다고 범위를 밝힌다.
  - 원문: "there is at least one path from s to t, but there is no path from s to t that touches a negative cycle."
  - 출처: [Jeff Erickson, Algorithms, Chapter 8: Shortest Paths](https://jeffe.cs.illinois.edu/teaching/algorithms/book/08-sssp.pdf)
- **그림 algorithm/unit17/image2.png**: ③과 ④의 내용이 뒤바뀌었다. ③을 '노드 c 선택'(확정 a, b, c / e=∞, f=7)으로, ④를 '노드 d 선택'(확정 a, b, c, d / e=5, f=7)으로 순서를 바꿔야 ②와 ⑤에 이어진다.
- **그림 algorithm/unit17/image3.png**: ⑥에서 f를 선택했다고 하면서 f가 선택된 노드 표시로 바뀌지 않았다. f도 선택된 테두리로 바꾼다. ⑤에서 b-d 간선만 다른 색인데 설명이 없으므로 다른 간선과 같게 한다.

## 빠진 개념

- **벨만-포드 조기 종료: 한 라운드에서 갱신이 없으면 끝낼 수 있다**: image5가 3번째와 4번째 반복 모두 '갱신 없음'이라 왜 계속 도는지 바로 묻게 되는데 답이 없다.
  - 원문: "If d[w] was not updated in iteration i – 1, then no reason to consider edges entering w in iteration i."
  - 출처: [Kleinberg-Tardos, Algorithm Design 공식 강의 슬라이드: Dynamic Programming II (Bellman-Ford-Moore)](https://www.cs.princeton.edu/~wayne/kleinberg-tardos/pdf/06DynamicProgrammingII.pdf)
- **모든 쌍 최단 경로에서 플로이드-워셜과 다익스트라 V번 실행 중 고르는 기준**: 1절이 한 시작점용과 모든 쌍용을 나누므로 '다익스트라를 정점마다 돌리면 안 되나'가 바로 이어진다. 가중치가 0 이상인 희소 그래프에서는 O(VE log V)로 더 빠를 수 있다.
  - 원문: "The most obvious solution to the all-pairs shortest path problem is to run a single-source shortest path algorithm V times, once for each possible source vertex."
  - 출처: [Jeff Erickson, Algorithms, Chapter 9: All-Pairs Shortest Paths](https://jeffe.cs.illinois.edu/teaching/algorithms/book/09-apsp.pdf)

## 근거를 찾지 못한 곳

- 17행: 모든 노드 간 거리, 사회적 거리 계산
- 102행: 한 정점이 여러 번 나올 수 있어 O(V × E)까지 늘어난다
- 222행: 음수 사이클이 있으면 값이 계속 줄어 오버플로가 날 수 있으니 반복문 안에서 확인하기도 한다

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [not_supported] c를 먼저(e=∞, f=7), 그다음 d(e=5, f=7). 그림 대신 값 추적 코드블록에 반영 (https://www.cs.princeton.edu/~wayne/kleinberg-tardos/pdf/04GreedyAlgorithmsII.pdf (처방 인용, 직접 열람 못 함. 그래프 값은 손으로 계산))
  - 원문: "Repeatedly choose unexplored node v ∉ S which minimizes π(v)" (문서에서 글자로 확인하지 못함)
- [supported] 확정 정점을 다시 갱신하지 않는 구현 기준임을 명시. 3-3 코드는 A=1을 다시 넣어 맞는 답을 내지만, 음수 간선에서 최악 지수 시간이 걸리고 음수 사이클에 닿으면 끝나지 않음 (https://jeffe.cs.illinois.edu/teaching/algorithms/book/08-sssp.pdf (처방 출처, 직접 열람 못 함))
  - 원문: "the worst-case running time of Dijkstra is actually exponential / if any negative cycle is reachable from s, then the algorithm never terminates" (문서에서 글자로 확인하지 못함)
- [supported] 방향 그래프 기준. 무방향 음수 간선은 양방향 간선으로 바꾸면 그 자체가 음수 사이클 (https://jeffe.cs.illinois.edu/teaching/algorithms/book/08-sssp.pdf (처방 인용))
  - 원문: "We cannot simply replace every undirected edge with a pair of directed edges, because this would transform any negative edge into a short negative cycle."
- [supported] 아직 확정되지 않은 다른 정점을 거쳐 u로 와도 지금 거리보다 짧아질 수 없다 (https://www.cs.princeton.edu/~wayne/kleinberg-tardos/pdf/04GreedyAlgorithmsII.pdf (처방 인용))
  - 원문: "Consider any other s↝v path P. We show that it is no shorter than π(v)."
- [supported] 적어도 하나씩 확정된다 (https://www.cs.princeton.edu/~wayne/kleinberg-tardos/pdf/06DynamicProgrammingII.pdf (처방 인용))
  - 원문: "After pass i, d[v] ≤ length of a shortest v↝t path using ≤ i edges."
- [supported] 시작점에서 음수 사이클을 거쳐 갈 수 있는 정점만 정의되지 않고, 무관한 정점의 최단 거리는 존재 (https://jeffe.cs.illinois.edu/teaching/algorithms/book/08-sssp.pdf (처방 인용))
  - 원문: "a shortest path from s to t exists if and only if there is at least one path from s to t, but there is no path from s to t that touches a negative cycle."
- [supported] 벨만-포드는 한 라운드에서 갱신이 없으면 조기 종료할 수 있고, 최악 시간 복잡도는 그대로다 (https://people.engr.tamu.edu/andreas-klappenecker/csce411-s17/csce411-graphs6.pdf , https://arxiv.org/pdf/1111.5414 (검색 결과 요약으로 확인))
  - 원문: "One can stop the algorithm if an iteration does not modify distance estimates."
- [supported] 가중치가 0 이상이면 다익스트라를 V번 실행해 O(V × (V + E) log V)에 모든 쌍을 구할 수 있고, 희소 그래프에서는 플로이드-워셜보다 빠를 수 있다 (https://opendsa-server.cs.vt.edu/ODSA/Books/CS3/html/Floyd.html , https://pages.cs.wisc.edu/~vlatakis/Teaching/CS577-Fall2024/All_Pairs_Shortest_Paths_Algorithms.pdf (검색 결과 요약으로 확인. 식은 V × 단일 시작점 복잡도))
  - 원문: "One solution is to run Dijkstra's algorithm for finding the shortest path |V| times" (문서에서 글자로 확인하지 못함)
- [supported] 확정 검사가 없는 다익스트라는 음수 간선에서 최악 지수 시간이 걸린다 (https://jeffe.cs.illinois.edu/teaching/algorithms/book/08-sssp.pdf (처방 출처. 직접 열람하지 못했고 검색으로도 독립 확인하지 못함))
  - 원문: "For graphs without negative cycles, but no other restrictions on edge weights, the worst-case running time of Dijkstra is actually exponential." (문서에서 글자로 확인하지 못함)
- [supported] path_to에 도달할 수 없는 정점을 넣으면 [target]이 나온다 (노트의 path_to 코드 (prev[target]이 None))
  - 원문: "prev = {u: None for u in graph} / while target is not None: path.append(target); target = prev[target]" (문서에서 글자로 확인하지 못함)
