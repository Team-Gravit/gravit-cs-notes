## 최단 경로 알고리즘

그래프에서 **두 정점 사이의 최소 비용 경로**를 찾는 알고리즘. BFS(unit13)는 간선 수가 가장 적은 경로를 찾을 뿐 가중치를 보지 않으므로, 간선마다 비용이 다르면 별도 알고리즘이 필요하다. **가중치 조건**과 **탐색 범위**에 따라 고른다.

<br>

### 1. 알고리즘 선택

| **알고리즘**      | **구하는 범위와 가중치**                          | **시간 복잡도**  |
| ----------------- | ------------------------------------------------- | ---------------- |
| **다익스트라**    | 한 시작점 → 모든 정점. 음수 간선 **불가**         | O((V + E) log V) |
| **벨만-포드**     | 한 시작점 → 모든 정점. 음수 간선 가능, 음수 사이클 **감지** | O(V × E)         |
| **플로이드-워셜** | 모든 쌍. 음수 간선 가능, 음수 사이클 **감지**     | O(V³)            |

- **다익스트라**는 음수 간선 자체를 조건에서 제외하므로 음수 사이클 감지 기능이 없다. 활용: 네비게이션, 지도 경로, 네트워크 경로 최적화
- **벨만-포드**는 V × E가 E log V보다 크지만 음수 간선을 다룰 수 있다. 활용: 금융 거래 네트워크의 차익 거래 탐색, 음수 가중치가 있는 네트워크 경로
- **플로이드-워셜**은 V = 500이면 약 1.25억 번 연산(500³)이라 정점 수가 적을 때 쓴다. 활용: 모든 노드 간 거리, 사회적 거리 계산
- 간선 가중치가 모두 같거나 DAG이면 더 단순하고 빠른 방법이 있다(6절)

<br>

### 2. 공통 연산: 완화(relaxation)

세 알고리즘은 모두 **"u를 거쳐 v로 가는 길이 지금 아는 길보다 짧으면 갱신"** 하는 완화를 반복한다.

```python
if dist[u] + w < dist[v]:
    dist[v] = dist[u] + w
    prev[v] = u          # v에 오는 최단 경로의 직전 정점
```

알고리즘마다 **완화하는 순서**가 다르다. 다익스트라는 가까운 정점부터, 벨만-포드는 모든 간선을 라운드마다, 플로이드-워셜은 경유 정점 k를 하나씩 늘리며 한다.

<br>

### 3. 다익스트라 알고리즘(Dijkstra's Algorithm)

**시작 정점**에서 다른 모든 정점으로의 최단 경로를 찾는다. **탐욕적 방식**으로 가장 가까운 정점부터 차례로 최단 거리를 결정한다.

<br>

### 3-1. 원리와 과정

아직 확정되지 않은 정점 중 현재 거리가 가장 작은 정점 u는 **이미 최단 거리**다. 가중치가 모두 0 이상이라, u를 다른 정점 쪽으로 돌아서 가면 거리가 줄지 않고 늘기만 하기 때문이다.

1. 시작 정점의 거리를 **0**으로, 나머지는 **무한대**로 초기화
2. 확정되지 않은 정점 중 **거리가 가장 작은 정점** u를 선택해 확정 (우선순위 큐로 꺼낸다)
3. u와 **인접한 정점**들을 완화
4. 모든 정점을 확정할 때까지 반복

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/algorithm/unit17/image1.png" width="100%">

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/algorithm/unit17/image2.png" width="100%">

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/algorithm/unit17/image3.png" width="100%">

<br>

### 3-2. 예시

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/algorithm/unit17/dijkstra-example.png" width="100%">

빨간 점선 A→B(4)는 처음 발견한 길이지만 A→C→B(3)가 나오면서 밀려난다. 큐에서 꺼낸 순서대로 거리 배열이 이렇게 변한다.

```
꺼냄   갱신                    dist(A B C D)
(0,A)  B=4, C=1                0 4 1 ∞
(1,C)  B=3(4보다 작음), D=6    0 3 1 6
(3,B)  D=4(6보다 작음)         0 3 1 4
(4,B)  3 < 4 → 오래된 항목, 건너뜀
(4,D)  이웃 없음               0 3 1 4
(6,D)  4 < 6 → 오래된 항목, 건너뜀
```

<br>

### 3-3. 구현과 오래된 항목 건너뛰기

```python
import heapq

def dijkstra(graph, start):          # graph[u] = [(v, w), ...]
    dist = {u: float('inf') for u in graph}
    prev = {u: None for u in graph}
    dist[start] = 0
    pq = [(0, start)]
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist[u]:              # 오래된 항목: 이미 더 짧은 거리가 있다
            continue
        for v, w in graph[u]:
            if d + w < dist[v]:      # 완화
                dist[v] = d + w
                prev[v] = u
                heapq.heappush(pq, (dist[v], v))
    return dist, prev
```

파이썬 `heapq`에는 이미 들어간 항목의 값을 줄이는 연산(decrease-key)이 없다. 그래서 거리가 줄 때마다 **새 항목을 추가**하고, 같은 정점의 옛 항목은 큐에 남는다(예시의 (4,B), (6,D)). `d > dist[u]` 검사가 이 옛 항목을 건너뛴다.

- **정확성**: 검사를 빼도 결과는 같다. 옛 항목의 d는 dist[u]보다 크므로 그 d로 한 완화는 이미 시도한 것보다 나쁘다.
- **시간**: 검사를 빼면 정점이 큐에서 나올 때마다 인접 리스트를 다시 훑는다. 한 정점이 여러 번 나올 수 있어 O(V × E)까지 늘어난다.

<br>

### 3-4. 시간 복잡도

| **구현**                      | **최소 정점을 찾는 법**       | **시간 복잡도**  |
| ----------------------------- | ----------------------------- | ---------------- |
| 인접 행렬 + 배열              | 매번 V개를 훑어 최소를 찾는다 | O(V²)            |
| 인접 리스트 + 우선순위 큐     | 힙에서 꺼낸다 (O(log V))      | O((V + E) log V) |

완화에 성공할 때마다 한 번 넣으므로 큐 크기는 간선 수 규모다. 간선이 V²에 가까운 조밀한 그래프에서는 힙의 log 때문에 배열 방식 O(V²)이 더 낫다.

<br>

### 3-5. 음수 간선이 안 되는 이유

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/algorithm/unit17/dijkstra-negative-edge.png" width="100%">

S에서 A(2)가 B(3)보다 가까워 A를 먼저 확정한다. 이후 B에서 B→A(−2)를 완화하면 1이 나오지만 A는 이미 확정이라 되돌리지 않는다. 확정 거리가 줄지 않는다는 3-1의 전제가 음수 간선에서 깨진다.

> ⚠️ 모든 간선에 같은 수를 더해 음수를 없애면 되지 않을까? 안 된다. 간선이 k개인 경로는 k × (더한 수)만큼 늘어나서, 간선 수가 다른 경로끼리의 순위가 바뀐다.

<br>

### 3-6. 확장: 경로 복원

prev를 따라 도착점에서 시작점까지 거슬러 올라가 뒤집는다. 예시에서는 D ← B ← C ← A, 뒤집으면 A→C→B→D.

```python
def path_to(prev, target):
    path = []
    while target is not None:
        path.append(target)
        target = prev[target]
    return path[::-1]
```

<br>

### 4. 벨만-포드 알고리즘(Bellman-Ford Algorithm)

**시작 정점**에서 다른 모든 정점으로의 최단 경로를 찾는다. **음수 가중치**를 처리하고 **음수 사이클**을 감지한다.

<br>

### 4-1. 동작 과정

1. 시작 정점의 거리를 **0**으로, 나머지는 **무한대**로 초기화
2. 모든 간선을 한 번씩 완화 (한 **라운드**)
3. 이 라운드를 **(V − 1)번** 반복
4. 한 번 더 모든 간선을 확인해서 **갱신이 일어나면 음수 사이클이 있다**

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/algorithm/unit17/image4.png" width="100%">

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/algorithm/unit17/image5.png" width="100%">

**왜 V − 1번이면 충분한가**: 사이클이 없는 최단 경로는 정점을 중복하지 않으므로 간선이 최대 V − 1개다. 라운드를 한 번 돌 때마다 최단 경로의 간선이 하나씩 확정되어, V − 1라운드면 모든 최단 거리가 나온다. 그런데도 V번째에 갱신이 일어난다면 간선 V개짜리 경로가 더 짧다는 뜻이고, 이는 같은 정점을 도는 음수 사이클이 있을 때만 가능하다.

시간 복잡도는 **O(V × E)**: 라운드 V − 1번 × 라운드당 간선 E개.

<br>

### 4-2. 예시와 구현

다익스트라가 틀리는 3-5의 그래프를 간선 순서 S→A, S→B, B→A로 돌려 본다.

```
라운드 1: S→A  A = 2
          S→B  B = 3
          B→A  3 + (−2) = 1 < 2 → A = 1
라운드 2: 갱신 없음 (V − 1 = 2라운드 끝)  A = 1
```

```python
def bellman_ford(n, edges, start):   # edges = [(u, v, w), ...]
    INF = float('inf')
    dist = [INF] * n
    dist[start] = 0
    for _ in range(n - 1):
        for u, v, w in edges:
            if dist[u] != INF and dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
    for u, v, w in edges:            # V번째 라운드: 갱신되면 음수 사이클
        if dist[u] != INF and dist[u] + w < dist[v]:
            return None
    return dist
```

`dist[u] != INF` 검사는 아직 닿지 못한 정점에서 완화하지 않기 위한 것이다. 이 방식은 **시작점에서 도달할 수 있는** 음수 사이클만 찾는다.

> ⚠️ 음수 사이클이 있으면 사이클을 돌 때마다 거리가 줄어 최단 거리가 정의되지 않는다. 감지는 "최단 거리가 없다"를 알려 줄 뿐 거리 값을 주지는 않는다.

<br>

### 5. 플로이드-워셜 알고리즘(Floyd-Warshall Algorithm)

**모든 정점 쌍** 간의 최단 경로를 찾는다. **동적 계획법**으로, "경유 정점을 0번부터 k번까지만 쓸 때의 최단 거리"를 k를 늘려 가며 채운다.

```python
for k in range(n):                   # 경유 정점
    for i in range(n):
        for j in range(n):
            if dist[i][k] + dist[k][j] < dist[i][j]:
                dist[i][j] = dist[i][k] + dist[k][j]
```

1. 각 정점 간 거리를 **인접 행렬**로 표현
2. 자신에게 가는 거리는 **0**, 직접 연결되지 않은 쌍은 **무한대**로 초기화
3. 모든 정점 **k**에 대해, 모든 쌍 **(i, j)** 확인
4. **i → k → j** 경로가 기존 **i → j** 경로보다 짧으면 갱신

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/algorithm/unit17/image6.png" width="100%">

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/algorithm/unit17/image7.png" width="100%">

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/algorithm/unit17/image8.png" width="100%">

- **k가 가장 바깥 반복문인 이유**: k번째 라운드가 끝나면 dist[i][j]는 "경유 정점이 0~k뿐일 때의 최단 거리"다. 이 정의가 이전 라운드 값에서만 이어지려면 k가 바깥에 있어야 한다.
- **시간 복잡도 O(V³)**: 반복문 세 겹이 각각 V번이다.
- **음수 사이클 감지**: 끝난 뒤 **대각선 dist[i][i]가 음수**인 정점이 있으면 i를 지나 i로 돌아오는 음수 경로가 있다는 뜻이다. 음수 사이클이 있으면 값이 계속 줄어 오버플로가 날 수 있으니 반복문 안에서 확인하기도 한다.

<br>

### 6. 특수한 그래프에서는 더 단순한 방법

- **가중치가 모두 같다**: BFS로 충분하다 (unit13 참고). O(V + E)
- **DAG**: 위상 순서대로 정점을 처리하며 나가는 간선을 완화하면 O(V + E)에 구할 수 있다 (unit12 참고). 사이클이 없으므로 음수 사이클도 생기지 않는다.

<br>

### 7. 출발지와 목적지가 하나일 때

- **조기 종료**: 가중치가 0 이상인 다익스트라는 목적지를 큐에서 꺼내는 순간 거리가 확정이므로 거기서 멈춘다.
