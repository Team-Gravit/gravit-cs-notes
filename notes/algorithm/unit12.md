## 위상 정렬(Topological Sort)

**"A를 끝내야 B를 시작할 수 있다"처럼 순서 제약이 있는 작업**을 제약을 어기지 않고 한 줄로 늘어놓는 알고리즘이다. 값의 크기가 아니라 간선(선행 관계)을 기준으로 줄을 세우므로 일반 정렬로는 풀 수 없고, **사이클이 없는 방향 그래프**(DAG)에서만 가능하다.

<br>

<a id="graph-condition"></a>

### 1. 가능한 그래프의 조건

그래프의 **정점**(Vertex, 노드)은 작업이고, 간선 `u → v`는 "u가 v보다 먼저"라는 뜻이다. 선행이 끝나기 전에 작업을 시작하면 안 되므로, 모든 간선이 앞에서 뒤로 향하게 줄을 세워야 한다.

| **그래프**      | **위상 정렬** | **이유**                                         |
| --------------- | ------------- | ------------------------------------------------ |
| **DAG**         | 가능          | 모든 간선을 앞 → 뒤 방향으로 놓을 수 있다        |
| **사이클 있음** | 불가능        | 1 → 2 → 3 → 1이면 1이 자기보다 먼저여야 한다    |
| **무방향**      | 불가능        | 순서를 나타낼 방향이 없다. 양방향 간선은 사이클과 같다 |

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/algorithm/unit12/dag-vs-cycle.png" alt="정점 1, 2, 3이 한 방향으로 이어진 DAG는 순서를 정할 수 있고, 3에서 1로 돌아오는 사이클은 진입 차수 0인 정점이 없어 순서를 정할 수 없다." width="100%">

<br>

<a id="indegree"></a>

### 2. 진입 차수

- **진입 차수**(Indegree): 특정 정점으로 들어오는 간선의 개수 = 아직 끝나지 않은 선행 작업의 수
- **진출 차수**(Outdegree): 특정 정점에서 나가는 간선의 개수

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/algorithm/unit12/indegree-outdegree.png" alt="간선이 1에서 2, 1에서 3, 2에서 3으로 향하는 그래프에서 정점 1은 진입 0 진출 2, 정점 2는 진입 1 진출 1, 정점 3은 진입 2 진출 0이다." width="100%">

진입 차수가 0인 정점은 기다릴 선행이 없으므로 지금 바로 시작할 수 있다. 1절 사이클 그림은 모든 정점의 진입 차수가 1이라 먼저 시작할 정점이 하나도 없다.

이는 모든 정점이 사이클 위에 있는 경우다. 사이클 밖에 진입 차수 0인 정점이 있으면 일부는 처리되다가 중간에 막히므로, 시작할 정점이 있다고 사이클이 없는 것은 아니다.

<br>

<a id="kahn-process"></a>

### 3. 정렬 과정 (Kahn 알고리즘)

1. 진입 차수가 0인 모든 정점을 큐에 넣는다.
2. 큐에서 정점을 꺼내 결과에 추가한다.
3. 꺼낸 정점의 간선을 제거한다. 연결된 정점의 진입 차수를 1 줄이고, 0이 되면 큐에 넣는다.
4. 큐가 빌 때까지 2~3을 반복한다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/algorithm/unit12/kahn-example.png" alt="정점 일곱 개와 간선 여덟 개로 된 DAG에 시작 시점의 진입 차수를 적었으며, 진입 차수가 0인 정점은 1뿐이다." width="100%">

간선은 `1→2, 1→5, 2→3, 2→6, 5→6, 3→4, 6→4, 4→7`이다. 처음 진입 차수가 0인 정점은 1뿐이라 큐는 `[1]`에서 시작하고, 한 번 꺼낼 때마다 다음과 같이 변한다.

| **꺼낸 정점** | **새로 진입 차수 0이 된 정점**  | **큐 (꺼낸 뒤)** |
| ------------- | ------------------------------- | ---------------- |
| **1**         | 2, 5                            | [2, 5]           |
| **2**         | 3 (6은 2 → 1로 아직 대기)       | [5, 3]           |
| **5**         | 6                               | [3, 6]           |
| **3**         | 없음 (4는 2 → 1)                | [6]              |
| **6**         | 4                               | [4]              |
| **4**         | 7                               | [7]              |
| **7**         | 없음                            | []               |

꺼낸 순서가 곧 결과이므로 **[1, 2, 5, 3, 6, 4, 7]** 이다.

<br>

<a id="bfs-implementation"></a>

### 4. BFS를 이용한 구현

Kahn 알고리즘은 큐를 써서 **BFS 방식**이라고도 부른다. 7절과 9절에서 다시 쓰도록 큐 처리를 `kahn` 함수로 분리했다.

```python
from collections import deque

def kahn(graph, n):
    indegree = [0] * (n + 1)

    # 진입 차수 계산
    for i in range(1, n + 1):
        for node in graph[i]:
            indegree[node] += 1

    # 진입 차수가 0인 정점을 큐에 삽입
    queue = deque(i for i in range(1, n + 1) if indegree[i] == 0)
    result = []

    while queue:
        now = queue.popleft()
        result.append(now)

        # 연결된 정점들의 진입 차수 감소
        for next_node in graph[now]:
            indegree[next_node] -= 1
            if indegree[next_node] == 0:
                queue.append(next_node)

    return result, indegree

def topological_sort(graph, n):
    result, _ = kahn(graph, n)
    return result if len(result) == n else []  # []는 사이클 존재
```

`len(result) != n`이 사이클 판정이 되는 이유는 양쪽으로 확인할 수 있다.

- **사이클이 있으면 개수가 모자란다**: 사이클 위의 정점은 사이클 안의 선행이 처리되기 전에는 진입 차수가 0이 될 수 없어 큐에 들어가지 못한다.
- **개수가 모자라면 사이클이 있다**: 남은 정점마다 남은 선행 정점이 최소 하나 있다. 선행을 거꾸로 따라가면 결국 같은 정점을 다시 만나고, 그 구간이 사이클이다.

<br>

<a id="dfs-implementation"></a>

### 5. DFS를 이용한 구현

DFS(unit13 참고)로 DAG를 탐색하면 **한 정점은 그 정점에서 갈 수 있는 모든 정점의 탐색이 끝난 뒤에야 스택에 쌓인다.** 따라서 후손은 모두 스택의 아래쪽에 있고, 위에서부터 꺼내면 모든 정점이 자기 후손보다 앞에 나온다. 이것이 위상 순서다.

1. 방문하지 않은 모든 정점에서 DFS를 시작한다.
2. 정점을 방문 처리하고, 방문하지 않은 인접 정점을 재귀로 탐색한다.
3. 더 갈 곳이 없으면 현재 정점을 스택에 넣는다.
4. 스택의 위에서부터 꺼낸다. 쌓인 순서의 역순이며, 코드에서는 `stack[::-1]`이다.

```python
def topological_sort_dfs(graph, n):
    visited = [False] * (n + 1)
    stack = []

    def dfs(node):
        visited[node] = True
        for next_node in graph[node]:
            if not visited[next_node]:
                dfs(next_node)
        stack.append(node)

    for i in range(1, n + 1):
        if not visited[i]:
            dfs(i)

    return stack[::-1]
```

> ⚠️ 위 DFS 코드는 **사이클을 탐지하지 못한다.** 사이클이 있어도 오류 없이 순서가 틀린 결과를 돌려준다. Kahn 방식은 `len(result) != n`으로 알 수 있지만, DFS에서는 "방문 중"(재귀가 아직 끝나지 않은) 상태인 정점으로 되돌아오는 간선을 찾아야 한다.

> ⚠️ DFS는 재귀 깊이가 문제다. 정점이 일직선으로 이어진 체인(1 → 2 → … → V)이면 재귀 깊이가 V까지 늘어난다. Python은 재귀 깊이에 제한이 있어 `RecursionError`가 나고, `sys.setrecursionlimit`을 너무 높이면 인터프리터가 비정상 종료될 수 있다([Python 공식 문서](https://docs.python.org/3/library/sys.html#sys.setrecursionlimit)). 정점 수가 큰 입력은 재귀가 없는 Kahn 방식이나 스택을 직접 쓰는 반복문 DFS로 바꾼다 (unit18 참고).

<br>

<a id="complexity"></a>

### 6. 시간·공간 복잡도

| **방법**     | **시간**   | **추가 공간** |
| ------------ | ---------- | ------------- |
| **BFS 방식** | O(V + E)   | O(V)          |
| **DFS 방식** | O(V + E)   | O(V)          |

모든 정점을 큐(또는 스택)에 한 번씩 넣고 O(V), 모든 간선을 진입 차수 감소(또는 탐색)에 한 번씩 써서 O(E)이다. 두 방식 모두 선형 시간이다([Wikipedia](https://en.wikipedia.org/wiki/Topological_sorting)). 위 표는 그래프를 **인접 리스트**로 저장했을 때의 값이다. 인접 행렬은 한 정점의 이웃을 찾으려면 행 전체를 훑어야 해서 전체가 O(V²)까지 늘어나므로, 간선이 적은 그래프에서는 인접 리스트로 저장한다 (data-structure unit10 참고).

<br>

<a id="cycle-detection"></a>

### 7. 사이클 탐지와 사이클 정점 찾기

"사이클이 있다"만 알려 주면 사용자는 어디를 고쳐야 할지 모른다. Kahn 방식이 끝난 뒤 남은 정점(진입 차수 > 0)으로 사이클 자체를 찾을 수 있다.

남은 정점은 사이클 위의 정점이거나, 사이클에서 도달할 수 있는 뒤쪽 정점이다. **전부가 사이클은 아니다.** 그래서 4절에서 본 대로 남은 선행을 거꾸로 따라가, 반복되는 구간만 잘라 낸다.

```python
def find_cycle(graph, n):
    _, indegree = kahn(graph, n)   # 4절의 함수
    left = {i for i in range(1, n + 1) if indegree[i] > 0}
    if not left:
        return []  # 사이클 없음

    pred = {v: [] for v in left}  # 남은 정점끼리의 선행 정점
    for u in left:
        for v in graph[u]:
            if v in left:
                pred[v].append(u)

    node, seen, path = next(iter(left)), {}, []
    while node not in seen:       # 선행 정점을 거슬러 가다 반복되는 정점을 찾는다
        seen[node] = len(path)
        path.append(node)
        node = pred[node][0]
    return path[seen[node]:][::-1]  # 사이클 순서 (예: [3, 4, 2]는 3→4→2→3)
```

<br>

<a id="multiple-orders"></a>

### 8. 답이 여러 개인 경우

한 단계에서 **진입 차수가 0인 정점이 여러 개**면 그중 무엇을 먼저 꺼내도 되므로 답이 여러 개다. 그래프 `1 → 2, 3 → 4`의 정답은 1이 2보다, 3이 4보다 앞서는 6가지 전부이다.

```
[1, 2, 3, 4]  [1, 3, 2, 4]  [1, 3, 4, 2]
[3, 1, 2, 4]  [3, 1, 4, 2]  [3, 4, 1, 2]
```

> 💡 답이 **유일한** 경우는 매 단계에서 큐에 정점이 정확히 하나일 때, 즉 정렬 결과의 이웃한 정점이 모두 간선으로 이어져 있을 때뿐이다. 이어지지 않은 이웃 둘은 순서를 바꿔도 위상 순서이기 때문이다. 코딩테스트에서 "사전순으로 가장 앞선 순서"를 요구하면 큐 대신 최소 힙을 쓴다 (data-structure unit11 참고).

<br>

<a id="critical-path"></a>

### 9. 응용: DAG의 최장 경로와 임계 경로

작업마다 걸리는 시간이 있고 선행이 끝나야 시작할 수 있을 때, 인원 제한 없이 가능한 작업을 병렬로 진행하면 전체 최소 완료 시간은 얼마일까?

1. 위상 순서대로 정점을 처리한다.
2. `finish[v] = max(finish[u]) + cost[v]` (u는 v의 모든 선행). 선행이 없으면 `cost[v]`다. 이 최댓값을 만든 선행 u를 `prev[v]`에 저장한다.
3. `finish`가 가장 큰 정점이 전체 완료 시점이다. 그 정점에서 `prev`를 따라 거슬러 올라가면 경로가 복원된다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/algorithm/unit12/critical-path.png" alt="설계 3일, 개발 5일, 디자인 2일, 테스트 4일, 배포 1일의 작업 그래프에서 설계, 개발, 테스트, 배포로 이어지는 총 13일 경로가 임계 경로다." width="100%">

병렬이므로 선행 시간을 **더하지 않고 가장 늦게 끝나는 것을 기다린다**(max). 그 결과 전체 시간은 가장 긴 경로, 즉 **임계 경로**의 길이이고, 각 작업의 가장 이른 시작 시각은 `finish[v] - cost[v]`다. 임계 경로의 작업이 늦어지면 전체가 늦어진다.

```python
def critical_path(graph, n, cost):
    order, _ = kahn(graph, n)     # 4절의 함수
    if len(order) != n:
        return None  # 사이클

    finish, prev = cost[:], [0] * (n + 1)   # cost[1..n], 선행이 없으면 finish = cost
    for u in order:
        for v in graph[u]:
            if finish[u] + cost[v] > finish[v]:   # 더 늦게 끝나는 선행을 기억
                finish[v] = finish[u] + cost[v]
                prev[v] = u

    end = max(range(1, n + 1), key=lambda i: finish[i])
    total, path = finish[end], []
    while end:
        path.append(end)
        end = prev[end]
    return total, path[::-1]
```

**왜 이 DP가 성립하는가.** 위상 순서에서는 v를 처리하는 시점에 v의 선행이 모두 처리되어 있다. 그래서 `finish[u]`가 이미 확정이고, 한 번 계산한 값을 다시 고칠 일이 없다. 전체 비용은 정점과 간선을 한 번씩 보는 O(V + E)다.

**일반 그래프에서는 왜 어려운가.** 사이클이 있으면 처리 순서가 없고, 일반 그래프의 최장 (단순) 경로 문제는 NP-hard다. 해밀턴 경로 문제가 이 문제로 환원된다(길이를 간선 수로 셀 때, 해밀턴 경로가 있을 필요충분조건은 최장 경로 길이가 n − 1). DAG는 어떤 경로든 정점이 반복되지 않고 처리 순서가 있어 선형 시간에 풀린다 ([Wikipedia: Longest path problem](https://en.wikipedia.org/wiki/Longest_path_problem)).

<br>

<a id="use-cases"></a>

### 10. 활용 사례와 의존성 변경

간선 `u → v`를 "u가 끝나야 v를 할 수 있다"로 정하면 같은 방식으로 모델링된다.

| **사례**         | **정점**    | **간선 u → v**               |
| ---------------- | ----------- | ---------------------------- |
| **선수과목**     | 과목        | 선수과목 → 후속 과목         |
| **빌드 시스템·모듈 컴파일** | 빌드 대상, 컴파일할 모듈 | 의존되는 대상 → 의존하는 대상 |
| **패키지 설치**  | 패키지      | 라이브러리 → 그것을 쓰는 패키지 |

위상 순서가 곧 수강·빌드·모듈 컴파일·설치 순서다. 사이클이 있으면 모든 의존을 지키는 순서는 만들 수 없다. 이때는 실패로 처리하고(예: Python `graphlib`은 오류를 내고 순환 정점을 알려 준다), 7절의 방법으로 찾은 정점들을 "A → B → C → A 순환 의존"처럼 오류 메시지에 보여 주면 된다.

> 💡 순환을 허용하는 방식도 있다. Node.js의 CommonJS는 순환 `require`에서 아직 다 실행되지 않은 모듈의 `exports`를 돌려준다 (be-nodejs unit04 참고).

의존성이 바뀌면 전체를 다시 정렬하면 되고, 비용은 O(V + E)다.
