## 그래프(Graph)

**그래프**는 **정점**(Vertex)과 이들을 잇는 **간선**(Edge)으로 **관계**를 표현하는 자료구조다.
서로 이어지지 않은 여러 부분(연결 성분)으로 이뤄질 수도 있다.

<br>

### 1. 왜 그래프인가

배열·연결리스트는 한 줄로 늘어선 관계만, 트리는 "부모는 하나, 사이클 없음"인 계층만 담는다. 현실의 관계는 이 틀에 안 맞는 경우가 많다.

| **구조** | **표현하는 관계** | **담지 못하는 예** |
| --- | --- | --- |
| **배열·리스트** | 앞뒤 순서 (1:1) | 한 사람이 여러 친구와 연결 |
| **트리** | 부모-자식 계층 | 교차로가 도로로 순환하며 연결 |
| **그래프** | 임의의 정점 쌍 | — |

SNS 친구 관계, 지도의 교차로와 도로, 한 과목이 여러 과목의 선수가 되는 선수과목 관계가 모두 그래프다. 정점 사이의 선후나 비용이 중요하면 간선에 **방향**과 **가중치**를 붙인다.

<br>

### 2. 그래프의 종류

| **종류** | **정의** | **예** |
| --- | --- | --- |
| **무방향** | 간선에 방향이 없다. (A,B)와 (B,A)는 같다 | 친구 관계 |
| **방향** | 간선에 방향이 있다. ⟨A,B⟩와 ⟨B,A⟩는 다르다 | 팔로우, 선수과목 |
| **가중치** | 간선에 비용·거리·시간 같은 값이 있다 | 도로 거리 |
| **연결 / 비연결** | 연결: 어느 두 정점 사이에도 경로가 있다. 비연결: 경로가 없는 쌍이 있다 | 섬처럼 떨어진 고립 정점 |
| **비순환 / DAG** | 비순환: 사이클이 없다. **DAG**: 방향이 있으면서 사이클이 없다 | 작업 의존 관계 |
| **완전** | 서로 다른 모든 정점 쌍에 간선이 있다 (무방향이면 V(V-1)/2개) | — |
| **이분** | 정점을 두 그룹으로 나눠 **모든 간선이 그룹 사이에만** 있다 | 사용자-상품 |

**무방향 그래프**
<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/data-structure/unit10/image1.png" width="100%">

**방향 그래프**
<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/data-structure/unit10/image2.png" width="100%">

**가중치 그래프**
<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/data-structure/unit10/image3.png" width="100%">

**연결 그래프와 비연결 그래프**
<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/data-structure/unit10/image4.png" width="100%">

**비순환 그래프와 유향 비순환 그래프(DAG)**
<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/data-structure/unit10/image5.png" width="100%">

**완전 그래프와 이분 그래프**
<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/data-structure/unit10/image6.png" width="100%">

> ⚠️ 이분 그래프를 완전 그래프와 헷갈리기 쉽다. 이분 그래프는 "같은 그룹 안에는 간선이 없다"만 요구하고, 그룹 사이 간선은 일부만 있어도 된다. 그룹 사이의 모든 쌍을 잇는 것은 **완전 이분 그래프**다. 트리도 이분 그래프다.

<br>

### 3. 표현 방법 — 인접 리스트와 인접 행렬

같은 그래프를 두 방식으로 저장한 모습이다. 리스트에는 간선이 있는 이웃만, 행렬에는 모든 (i, j) 쌍이 들어간다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/data-structure/unit10/graph-representations.png" width="100%">

| **항목** | **인접 리스트** | **인접 행렬** |
| --- | --- | --- |
| **공간** | **O(V+E)** | **O(V²)** |
| **간선 (u,v) 존재 확인** | O(deg(u)) | **O(1)** |
| **u의 이웃 모두 순회** | **O(deg(u))** | O(V) |
| **모든 간선 순회** | **O(V+E)** | O(V²) |

- **공간 O(V+E)**: 정점마다 리스트 하나(V)에 간선 정보를 담는다. 무방향 간선은 양 끝 리스트에 한 번씩 들어가 합이 2E다. 그림에서 칸이 총 10개(E=5)다.
- **공간 O(V²)**: 간선이 하나도 없어도 V×V칸을 잡는다. 정점이 10만 개면 10¹⁰칸이다.
- 가중치 그래프는 리스트에는 (이웃, 가중치) 쌍을, 행렬에는 1 대신 가중치를 저장한다. 간선 없음은 가중치로 쓰이지 않는 값(무한대 등)으로 표시한다.

```python
n = 5
edges = [(0, 1), (0, 2), (1, 3), (2, 3), (3, 4)]

adj_list = [[] for _ in range(n)]
adj_matrix = [[0] * n for _ in range(n)]
for u, v in edges:
    adj_list[u].append(v)          # 무방향이므로 양쪽에 저장
    adj_list[v].append(u)
    adj_matrix[u][v] = adj_matrix[v][u] = 1
# adj_list = [[1, 2], [0, 3], [0, 3], [1, 2, 4], [3]]
```

**선택 기준**: 간선이 적은(sparse, E ≪ V²) 그래프는 리스트, 간선이 많은(dense, E ≈ V²) 그래프나 "두 정점이 이어졌나"를 자주 묻는 경우는 행렬이 맞다. 도로망·SNS는 정점 수에 비해 간선이 적어 대부분 리스트를 쓴다.

> ⚠️ 인접 행렬이 항상 낫다는 것은 오해다. 조회는 O(1)이지만, 이웃을 찾으려면 한 행 전체(V칸)를 훑어야 하고 공간도 간선 수와 무관하게 V²이다. 탐색 알고리즘이 이웃 순회 위주라서 리스트가 기본이다.

<br>

### 4. 탐색 — DFS와 BFS

그래프를 훑는 대표 방법이 깊이 우선 탐색(DFS, 스택·재귀 사용)과 너비 우선 탐색(BFS, 큐 사용)이다. 정점을 한 번씩 방문하며 각 정점의 이웃 목록을 한 번씩 훑으므로, 저장 방식에 따라 비용이 달라진다. 인접 리스트면 **O(V+E)**, 인접 행렬이면 정점마다 한 행(V칸)을 훑어 **O(V²)** 이다. 두 탐색의 방문 순서 비교와 구현은 algorithm unit13을 참고한다.

<br>

### 5. 사이클 판별

DFS로 판별하는 기준이 무방향과 방향에서 다르다.

| **그래프** | **사이클 신호** | **이유** |
| --- | --- | --- |
| **무방향** | **부모가 아닌**, 이미 방문한 정점을 만남 | 무방향 DFS의 간선은 트리 간선 아니면 되돌아가는 간선뿐이다 |
| **방향** | **방문 중**인 정점을 만남 | 이미 **완료**된 정점으로 가는 간선은 사이클이 아닐 수 있다 |

**무방향**은 부모 말고 이미 방문한 정점을 만나면, 그 정점과 현재 정점이 다른 경로로도 이어져 있다는 뜻이라 사이클이다. 3절의 그래프에서는 2번이 0번(부모는 3)을 만나 0-1-3-2 사이클이 잡힌다. 부모를 제외하는 이유는 방금 건너온 간선을 거꾸로 보고 사이클로 착각하지 않기 위해서다.

**방향**은 방문한 정점을 만나도 사이클이 아닐 수 있어 더 까다롭다. 방향 그래프의 DFS에는 되돌아가는 간선 외에 다른 가지의 정점으로 가는 간선도 있기 때문이다. 그래서 정점 상태를 셋으로 구분한다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/data-structure/unit10/directed-cycle-states.png" width="100%">

①에서 D는 B를 통해 이미 끝난 정점이라 C→D는 무해하다. ②에서 C→A는 아직 끝나지 않은 A로 돌아가므로 사이클이다. 방향 그래프에 사이클이 있는 것과 DFS에서 조상으로 되돌아가는 간선(back edge)이 생기는 것은 같은 조건이다.

```python
def has_cycle_undirected(adj):
    visited = set()
    def dfs(u, parent):
        visited.add(u)
        for v in adj[u]:
            if v == parent:
                continue
            if v in visited or dfs(v, u):
                return True
        return False
    return any(dfs(s, -1) for s in range(len(adj)) if s not in visited)

def has_cycle_directed(adj):
    WHITE, GRAY, BLACK = 0, 1, 2          # 미방문, 방문 중, 완료
    state = [WHITE] * len(adj)
    def dfs(u):
        state[u] = GRAY
        for v in adj[u]:
            if state[v] == GRAY:
                return True
            if state[v] == WHITE and dfs(v):
                return True
        state[u] = BLACK
        return False
    return any(state[u] == WHITE and dfs(u) for u in range(len(adj)))
```

둘 다 O(V+E)다. 서로 이어지지 않은 부분이 있을 수 있어 모든 정점을 시작점 후보로 돈다.

> 💡 무방향 그래프에서는 연결 성분 하나에 간선이 정점 수 이상이면 사이클이 있다. 트리는 정점 V개에 간선이 V-1개인 연결·비순환 그래프라서 간선이 하나만 더 있어도 사이클이 생긴다 (unit04 참고).

무방향 그래프는 간선을 하나씩 읽으며 두 끝점이 이미 같은 집합인지 보는 Union-Find로도 판별할 수 있다 (data-structure unit12 참고). 이 방식은 방향을 보지 않으므로 방향 그래프에는 위의 DFS 3상태를 쓴다.

**위상 정렬과의 관계**: 위상 정렬은 모든 간선이 앞 정점에서 뒤 정점으로 향하도록 정점을 한 줄로 세우는 것이다. 사이클이 있으면 줄을 세울 수 없으므로 **DAG에서만** 가능하다 (algorithm unit12 참고).

<br>

### 6. 오일러 경로와 회로

- **오일러 경로**: **모든 간선을 정확히 한 번씩** 지나는 경로
- **오일러 회로**: 시작점으로 돌아오는 오일러 경로

| **종류** | **무방향 그래프의 조건** | **이유** |
| --- | --- | --- |
| **회로** | 간선이 있는 정점들이 연결되어 있고, **모든 정점의 차수가 짝수** | 정점을 지날 때마다 들어오는 간선 1개와 나가는 간선 1개를 쓰므로 간선이 쌍으로 소모된다. 회로는 시작점에서 나간 만큼 돌아오므로 시작점도 짝수다 |
| **경로** | 연결되어 있고, **차수가 홀수인 정점이 정확히 2개** (0개면 회로이기도 하다) | 시작점은 나가는 간선이, 끝점은 들어오는 간선이 하나 더 쓰여 이 둘만 홀수다 |

> ⚠️ 오일러(간선 기준)와 해밀턴(정점 기준)을 혼동하기 쉽다. **해밀턴 경로**는 모든 **정점**을 한 번씩 지나는 경로로, 오일러처럼 차수만 세어 판별하는 간단한 조건이 없고 NP-완전 문제다. 오일러는 차수와 연결 여부만 확인하면 되므로 O(V+E)로 판별된다.

<br>

### 7. 그래프와 트리

**트리**는 **연결**되어 있고 **사이클이 없는** 무방향 그래프(정점 V개, 간선 V-1개)라는 특수한 경우다 (unit04 참고). 그래프는 방향·가중치·사이클이 자유롭고 루트 개념이 없다. 가중치 그래프에서 모든 정점을 잇는 트리를 가중치 합이 최소가 되게 고르는 문제가 최소 신장 트리(MST)다 (algorithm unit16 참고).
