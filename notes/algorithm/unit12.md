## 위상 정렬(Topological Sort)

**"A를 끝내야 B를 시작할 수 있다"처럼 순서 제약이 있는 작업**을 제약을 어기지 않고 한 줄로 늘어놓는 알고리즘이다. 값의 크기가 아니라 간선(선행 관계)을 기준으로 줄을 세우므로 일반 정렬로는 풀 수 없고, **사이클이 없는 방향 그래프**(DAG)에서만 가능하다.

<br>

### 1. 가능한 그래프의 조건

간선 `u → v`는 "u가 v보다 먼저"라는 뜻이다. 선행이 끝나기 전에 작업을 시작하면 안 되므로, 모든 간선이 앞에서 뒤로 향하게 줄을 세워야 한다.

| **그래프**      | **위상 정렬** | **이유**                                         |
| --------------- | ------------- | ------------------------------------------------ |
| **DAG**         | 가능          | 모든 간선을 앞 → 뒤 방향으로 놓을 수 있다        |
| **사이클 있음** | 불가능        | 1 → 2 → 3 → 1이면 1이 자기보다 먼저여야 한다    |
| **무방향**      | 불가능        | 순서를 나타낼 방향이 없다. 양방향 간선은 사이클과 같다 |

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/algorithm/unit12/dag-vs-cycle.png" width="100%">

<br>

### 2. 진입 차수

- **진입 차수**(Indegree): 특정 노드로 들어오는 간선의 개수 = 아직 끝나지 않은 선행 작업의 수
- **진출 차수**(Outdegree): 특정 노드에서 나가는 간선의 개수

진입 차수가 0인 노드는 기다릴 선행이 없으므로 지금 바로 시작할 수 있다. 위의 사이클 그림에서 모든 노드의 진입 차수가 1인 이유도 같다. 먼저 시작할 노드가 하나도 없다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/algorithm/unit12/image1.png" width="100%">

<br>

### 3. 정렬 과정 (Kahn 알고리즘)

1. 진입 차수가 0인 모든 노드를 큐에 넣는다.
2. 큐에서 노드를 꺼내 결과에 추가한다.
3. 꺼낸 노드의 간선을 제거한다. 연결된 노드의 진입 차수를 1 줄이고, 0이 되면 큐에 넣는다.
4. 큐가 빌 때까지 2~3을 반복한다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/algorithm/unit12/image2.png" width="100%">

간선은 `1→2, 1→5, 2→3, 2→6, 5→6, 3→4, 6→4, 4→7`이고, 초기 진입 차수는 다음과 같다.

```
노드 1: 0, 노드 2: 1, 노드 3: 1, 노드 4: 2
노드 5: 1, 노드 6: 2, 노드 7: 1
```

처음 큐는 `[1]`이다. 한 번 꺼낼 때마다 다음과 같이 변한다.

| **꺼낸 노드** | **새로 진입 차수 0이 된 노드**  | **큐 (꺼낸 뒤)** |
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

### 4. BFS를 이용한 구현

```python
from collections import deque

def topological_sort(graph, n):
    indegree = [0] * (n + 1)

    # 진입 차수 계산
    for i in range(1, n + 1):
        for node in graph[i]:
            indegree[node] += 1

    # 진입 차수가 0인 노드를 큐에 삽입
    queue = deque()
    for i in range(1, n + 1):
        if indegree[i] == 0:
            queue.append(i)

    result = []

    while queue:
        now = queue.popleft()
        result.append(now)

        # 연결된 노드들의 진입 차수 감소
        for next_node in graph[now]:
            indegree[next_node] -= 1
            if indegree[next_node] == 0:
                queue.append(next_node)

    # 사이클 존재 여부 확인
    if len(result) != n:
        return []  # 사이클 존재

    return result
```

사이클 위의 노드는 사이클 안의 선행이 처리되기 전에는 진입 차수가 0이 될 수 없어 큐에 들어가지 못한다. 그래서 `len(result) != n`이면 사이클이 있다.

<br>

### 5. DFS를 이용한 구현

DFS(unit13 참고)에서 **한 노드는 그 노드에서 갈 수 있는 모든 노드의 탐색이 끝난 뒤에야 스택에 쌓인다.** 따라서 후손은 모두 스택의 아래쪽에 있고, 스택을 거꾸로 꺼내면 모든 노드가 자기 후손보다 앞에 나온다. 이것이 위상 순서다.

1. 방문하지 않은 모든 노드에서 DFS를 시작한다.
2. 노드를 방문 처리하고, 방문하지 않은 인접 노드를 재귀로 탐색한다.
3. 더 갈 곳이 없으면 현재 노드를 스택에 넣는다.
4. 스택을 역순으로 꺼낸다.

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

> ⚠️ 위 DFS 코드는 **사이클을 탐지하지 못한다.** 사이클이 있어도 오류 없이 순서가 틀린 결과를 돌려준다. 사이클 탐지는 Kahn 방식의 `len(result) != n`이 해 주고, DFS에서는 "방문 중" 상태인 노드로 되돌아오는 간선을 찾아야 한다.

> ⚠️ DFS는 재귀 깊이가 문제다. 노드가 일직선으로 이어진 체인(1 → 2 → … → V)이면 재귀 깊이가 V까지 늘어난다. Python은 재귀 깊이에 제한이 있어 `RecursionError`가 나고, `sys.setrecursionlimit`을 너무 높이면 인터프리터가 비정상 종료될 수 있다([Python 공식 문서](https://docs.python.org/3/library/sys.html#sys.setrecursionlimit)). 노드 수가 큰 입력은 재귀가 없는 Kahn 방식이나 스택을 직접 쓰는 반복문 DFS로 바꾼다 (unit18 참고).

<br>

### 6. 시간·공간 복잡도

| **방법**     | **시간**   | **추가 공간** |
| ------------ | ---------- | ------------- |
| **BFS 방식** | O(V + E)   | O(V)          |
| **DFS 방식** | O(V + E)   | O(V)          |

모든 노드를 큐(또는 스택)에 한 번씩 넣고 O(V), 모든 간선을 진입 차수 감소(또는 탐색)에 한 번씩 써서 O(E)이다. 두 방식 모두 선형 시간이다([Wikipedia](https://en.wikipedia.org/wiki/Topological_sorting)). 위 표는 그래프를 **인접 리스트**로 저장했을 때의 값이다. 인접 행렬은 한 노드의 이웃을 찾으려면 행 전체를 훑어야 해서 전체가 O(V²)까지 늘어나므로, 간선이 적은 그래프에서는 인접 리스트로 저장한다 (data-structure unit10 참고).

<br>

### 7. 사이클 탐지와 사이클 노드 찾기

"사이클이 있다"만 알려 주면 사용자는 어디를 고쳐야 할지 모른다. Kahn 방식이 끝난 뒤 남은 노드로 사이클 자체를 찾을 수 있다.

- 남은 노드(진입 차수 > 0)는 사이클 위의 노드이거나, 사이클에서 도달할 수 있는 뒤쪽 노드다. 남은 노드 전부가 사이클은 아니다.
- 남은 노드의 진입 차수는 남은 노드에서 오는 간선만 센 값이므로, 남은 노드마다 남은 선행 노드가 최소 하나 있다. 선행 노드를 거꾸로 따라가면 결국 같은 노드를 다시 만나고, 그 구간이 사이클이다.

```python
def find_cycle(graph, n):
    indegree = [0] * (n + 1)
    for u in range(1, n + 1):
        for v in graph[u]:
            indegree[v] += 1

    queue = deque(i for i in range(1, n + 1) if indegree[i] == 0)
    while queue:
        u = queue.popleft()
        for v in graph[u]:
            indegree[v] -= 1
            if indegree[v] == 0:
                queue.append(v)

    left = {i for i in range(1, n + 1) if indegree[i] > 0}
    if not left:
        return []  # 사이클 없음

    pred = {v: [] for v in left}  # 남은 노드끼리의 선행 노드
    for u in left:
        for v in graph[u]:
            if v in left:
                pred[v].append(u)

    node, seen, path = next(iter(left)), {}, []
    while node not in seen:       # 선행 노드를 거슬러 가다 반복되는 노드를 찾는다
        seen[node] = len(path)
        path.append(node)
        node = pred[node][0]
    return path[seen[node]:][::-1]  # 사이클 순서 (예: [3, 4, 2])
```

<br>

### 8. 답이 여러 개인 경우

한 단계에서 **진입 차수가 0인 노드가 여러 개**면 그중 무엇을 먼저 꺼내도 되므로 답이 여러 개다. 그래프 `1 → 2, 3 → 4`의 정답은 1이 2보다, 3이 4보다 앞서는 6가지 전부이다.

```
[1, 2, 3, 4]  [1, 3, 2, 4]  [1, 3, 4, 2]
[3, 1, 2, 4]  [3, 1, 4, 2]  [3, 4, 1, 2]
```

> 💡 답이 **유일한** 경우는 매 단계에서 큐에 노드가 정확히 하나일 때, 즉 정렬 결과의 이웃한 노드가 모두 간선으로 이어져 있을 때뿐이다. 코딩테스트에서 "사전순으로 가장 앞선 순서"를 요구하면 큐 대신 최소 힙을 쓴다 (data-structure unit11 참고).

<br>

### 9. 응용: DAG의 최장 경로와 임계 경로

작업마다 걸리는 시간이 있고 선행이 끝나야 시작할 수 있을 때, 인원 제한 없이 가능한 작업을 병렬로 진행하면 전체 최소 완료 시간은 얼마일까?

1. 위상 순서대로 노드를 처리한다.
2. `finish[v] = max(finish[u]) + cost[v]` (u는 v의 모든 선행). 선행이 없으면 `cost[v]`다. 이 최댓값을 만든 선행 u를 `prev[v]`에 저장한다.
3. `finish`가 가장 큰 노드가 전체 완료 시점이다. 그 노드에서 `prev`를 따라 거슬러 올라가면 경로가 복원된다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/algorithm/unit12/critical-path.png" width="100%">

병렬이므로 선행 시간을 **더하지 않고 가장 늦게 끝나는 것을 기다린다**(max). 그 결과 전체 시간은 가장 긴 경로, 즉 **임계 경로**의 길이이고, 각 작업의 가장 이른 시작 시각은 `finish[v] - cost[v]`다. 임계 경로의 작업이 늦어지면 전체가 늦어진다.

```python
def critical_path(graph, n, cost):
    indegree = [0] * (n + 1)
    for u in range(1, n + 1):
        for v in graph[u]:
            indegree[v] += 1

    finish, prev = [0] * (n + 1), [0] * (n + 1)
    queue = deque()
    for i in range(1, n + 1):
        if indegree[i] == 0:
            finish[i] = cost[i]
            queue.append(i)

    done = 0
    while queue:
        u = queue.popleft()
        done += 1
        for v in graph[u]:
            if finish[u] + cost[v] > finish[v]:   # 더 늦게 끝나는 선행을 기억
                finish[v] = finish[u] + cost[v]
                prev[v] = u
            indegree[v] -= 1
            if indegree[v] == 0:
                queue.append(v)

    if done != n:
        return None  # 사이클

    end = max(range(1, n + 1), key=lambda i: finish[i])
    total, path = finish[end], []
    while end:
        path.append(end)
        end = prev[end]
    return total, path[::-1]
```

**왜 이 DP가 성립하는가.** 위상 순서에서는 v를 처리하는 시점에 v의 선행이 모두 처리되어 있다. 그래서 `finish[u]`가 이미 확정이고, 한 번 계산한 값을 다시 고칠 일이 없다. 전체 비용은 노드와 간선을 한 번씩 보는 O(V + E)다.

**일반 그래프에서는 왜 어려운가.** 사이클이 있으면 처리 순서 자체가 없고, 같은 노드를 두 번 지나지 않는 경로만 인정해야 한다. 해밀턴 경로 문제를 이 문제로 환원할 수 있어(그래프가 해밀턴 경로를 가질 필요충분조건은 최장 경로 길이가 n − 1인 것) NP-hard다. DAG는 사이클이 없어 어떤 경로든 노드가 반복되지 않고 처리 순서도 있어서 선형 시간에 풀린다 ([Wikipedia: Longest path problem](https://en.wikipedia.org/wiki/Longest_path_problem)).

<br>

### 10. 활용 사례와 의존성 변경

간선 `u → v`를 "u가 끝나야 v를 할 수 있다"로 정하면 같은 방식으로 모델링된다.

| **사례**         | **노드**    | **간선 u → v**               |
| ---------------- | ----------- | ---------------------------- |
| **선수과목**     | 과목        | 선수과목 → 후속 과목         |
| **빌드 시스템·모듈 컴파일** | 빌드 대상, 컴파일할 모듈 | 의존되는 대상 → 의존하는 대상 |
| **패키지 설치**  | 패키지      | 라이브러리 → 그것을 쓰는 패키지 |

위상 순서가 곧 수강·빌드·모듈 컴파일·설치 순서다. 사이클이 발견되면 순서를 만들 수 없으므로 실패로 처리하고, 7절의 방법으로 찾은 노드들을 "A → B → C → A 순환 의존"처럼 오류 메시지에 보여 준다.

의존성이 바뀌면 전체를 다시 정렬하면 되고, 비용은 O(V + E)다.
