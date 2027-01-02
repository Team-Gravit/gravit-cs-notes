## 퀵 정렬(Quick Sort)

**분할 정복** 기반 정렬이다. **피벗(Pivot)** 을 기준으로 배열을 **비균등 분할**하며, 삽입·선택·버블 정렬의 O(n²)를 평균 **O(n log n)** 으로 줄이면서도 합병 정렬과 달리 별도 배열 없이 **제자리**에서 교환만으로 정렬한다. 대신 분할이 한쪽으로 쏠리면 **O(n²)** 으로 느려진다.

<br>

<a id="properties"></a>

### 1. 특징

| **특징** | **내용** | **이유** |
| --- | --- | --- |
| **비균등 분할** | 피벗 기준으로 나눈 두 구간의 크기가 다를 수 있음 | 피벗이 놓이는 위치가 값에 따라 달라진다 |
| **제자리 정렬** | 입력 배열 안에서 교환만 수행 | 추가 배열은 없고 재귀 스택만 쓴다 (§7) |
| **불안정 정렬** | 같은 값의 순서가 바뀔 수 있음 | 멀리 떨어진 칸과 교환하며 같은 값을 뛰어넘는다 (§3) |
| **빠른 속도** | 무작위 데이터에서 합병·힙 정렬보다 약간 빠른 편 | 힙 정렬보다 메모리 접근의 지역성이 좋다고 설명된다 (§10) |

<br>

<a id="divide-conquer-steps"></a>

### 2. 정렬 과정

| **단계** | **하는 일** |
| --- | --- |
| **분할(Divide)** | 피벗을 고르고, 작은 값은 왼쪽·큰 값은 오른쪽으로 보내 피벗 자리를 확정 |
| **정복(Conquer)** | 피벗 양쪽 구간에 같은 과정을 재귀로 반복 |
| **결합(Combine)** | 없음. 분할이 끝난 순간 피벗은 최종 위치라 합칠 일이 없다 |

합병 정렬은 나누기는 쉽고 합칠 때 일하지만(unit08 참고), 퀵 정렬은 **나눌 때 일하고 합치지 않는다**.

<br>

<a id="partition-steps"></a>

### 3. 분할(Partition) 과정

피벗을 맨 앞에 두고, **low**·**high** 두 포인터를 양 끝에서 안쪽으로 움직인다.

1. **high**: 오른쪽 → 왼쪽으로 가다가 피벗보다 **작은** 값에서 멈춘다
2. **low**: 왼쪽 → 오른쪽으로 가다가 피벗보다 **큰** 값에서 멈춘다
3. 아직 만나지 않았으면 두 값을 교환하고 1번으로 돌아간다
4. 만나면 그 칸의 값과 피벗을 교환해 피벗 자리를 확정한다

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/algorithm/unit09/partition-trace.png" alt="low와 high가 값을 교환하며 좁혀 오다 만난 칸의 1을 피벗 5와 바꿔 5의 자리가 확정되는 네 단계" width="100%">

그림 ③에서 low와 high가 만난 칸(1)이 ④에서 피벗과 자리를 바꾼다. 결과의 `[1, 3, 2, 4]`, `[9, 6, 8, 7]`은 각 구간 안에서는 아직 정렬되지 않았다는 점을 보자.

> 💡 피벗이 맨 앞에 있을 때는 **high를 먼저** 움직여야 한다. 그래야 두 포인터가 만나는 칸의 값이 피벗 이하라서, 피벗과 바꿔도 왼쪽이 모두 피벗 이하로 유지된다. low를 먼저 움직이면 만난 칸이 피벗보다 클 수 있다.

**불안정한 이유**: 피벗(2a)이 가장 멀리 있는 작은 값과 자리를 바꾸면서 중간의 같은 값(2b)을 뛰어넘는다.

```
[2a, 2b, 1]  피벗 2a ↔ 1 교환 → [1, 2b, 2a]   # 2a와 2b의 순서가 뒤바뀜
```

<br>

<a id="implementation"></a>

### 4. 구현

```python
def quick_sort(arr, left, right):
    if left >= right:  # 기저 조건
        return

    pivot = partition(arr, left, right)  # 분할
    quick_sort(arr, left, pivot - 1)     # 왼쪽 정렬
    quick_sort(arr, pivot + 1, right)    # 오른쪽 정렬

def partition(arr, left, right):
    pivot = arr[left]  # 첫 원소를 피벗으로 선택
    low, high = left, right

    while low < high:
        while low < high and arr[high] >= pivot:  # 피벗보다 작은 값 찾기
            high -= 1
        while low < high and arr[low] <= pivot:   # 피벗보다 큰 값 찾기
            low += 1
        arr[low], arr[high] = arr[high], arr[low]

    arr[left], arr[low] = arr[low], arr[left]  # 피벗을 최종 위치로
    return low
```

<br>

<a id="pivot-selection"></a>

### 5. 피벗 선택 전략

| **전략** | **정렬된 입력** | **한계** |
| --- | --- | --- |
| **첫/마지막 원소** | 매번 한쪽으로 쏠려 O(n²) | 정렬·역정렬 입력에 취약 |
| **중간 원소** | 균등 분할 | 특정 입력에서는 여전히 쏠릴 수 있음 |
| **3의 중앙값** | 첫·중간·끝의 중앙값이라 균등 분할 | 악의적으로 만든 입력은 못 막음 |
| **전체 중앙값** | 항상 반으로 나뉘는 최적 분할 | 중앙값을 구하는 비용이 분할마다 추가됨 (§9) |
| **무작위** | 입력 순서와 무관하게 기대 O(n log n) | 난수 생성 비용 |

무작위 피벗의 기대 O(n log n)은 값이 대체로 서로 다를 때의 결과다. §4처럼 같은 값을 지나치는 분할은 중복이 많으면 무작위 피벗이어도 O(n²)이 된다 (§8).

무작위 피벗은 분할 전에 구간에서 무작위로 고른 원소를 맨 앞과 교환하면 된다. 그러면 §4의 `partition`을 그대로 쓸 수 있다.

<br>

<a id="time-complexity"></a>

### 6. 시간 복잡도

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/algorithm/unit09/recursion-depth.png" alt="균형 분할은 재귀 깊이가 log n 줄이고 한쪽 분할은 줄마다 피벗 하나만 확정되어 n 줄이 되는 비교" width="100%">

분할은 두 포인터가 구간을 한 번 훑는 일이라 구간 길이에 비례한다. 같은 깊이(한 줄)에 있는 구간 길이를 합치면 n 이하이므로, 한 줄의 분할 비용은 모두 합쳐 O(n)이다. 그림의 ①과 ②는 **줄 수**가 다를 뿐이다.

| **경우** | **시간 복잡도** | **조건** |
| --- | --- | --- |
| **최선/평균** | O(n log n) | 대체로 고른 분할 |
| **최악** | O(n²) | 피벗이 매번 최솟값·최댓값 쪽으로 쏠림 (예: 정렬된 배열 + 첫/끝 피벗) |

- **평균**: 무작위 피벗의 평균 비교 횟수는 약 2n ln n ≈ 1.39 n log₂ n이다
- **정확히 반으로 안 나눠도 된다**: 매번 1:9로 나뉘어도 깊이는 log₍₁₀/₉₎ n = O(log n)이라 전체는 O(n log n)이다
- **최악**: 정렬된 배열에서 첫 원소가 피벗이면 한 번에 원소 하나만 확정된다

```
[1, 2, 3, 4, 5]  피벗 1 → [] 1 [2, 3, 4, 5]
[2, 3, 4, 5]     피벗 2 → [] 2 [3, 4, 5]
[3, 4, 5]        피벗 3 → [] 3 [4, 5]     # (n−1) + (n−2) + … = O(n²)
```

<br>

<a id="space-complexity"></a>

### 7. 공간 복잡도

제자리 정렬이어도 **재귀 호출 스택**은 쓴다. 스택 깊이가 곧 재귀 깊이라서 균형 분할이면 **O(log n)**, 한쪽으로만 분할하면 깊이 n이라 **O(n)** 이다.

**작은 쪽만 재귀, 큰 쪽은 반복문**으로 처리하면 최악에도 O(log n)이 보장된다. 재귀로 내려가는 구간이 항상 절반 이하라서 깊이가 log₂ n을 넘지 못한다.

```python
def quick_sort(arr, left, right):
    while left < right:
        p = partition(arr, left, right)
        if p - left < right - p:          # 작은 쪽만 재귀
            quick_sort(arr, left, p - 1)
            left = p + 1                  # 큰 쪽은 반복문
        else:
            quick_sort(arr, p + 1, right)
            right = p - 1
```

> ⚠️ 반복문 변환(꼬리 재귀 제거)만 해서는 부족하다. **큰 쪽을 반복문으로** 돌려야 깊이가 줄어든다. 작은 쪽을 반복문으로 돌리면 큰 쪽이 재귀가 되어 최악 O(n) 깊이가 그대로다 (unit18 참고).

<br>

<a id="three-way-partition"></a>

### 8. 중복이 많을 때: 3-way 파티션

§4의 분할은 같은 값에서 포인터가 멈추지 않고 지나간다. 모든 값이 같으면 high가 끝까지 내려가 왼쪽 구간이 비고, 오른쪽 n−1개를 다시 정렬하는 일이 n번 반복되어 **O(n²)** 이 된다. 같은 값을 계속 통과시키는 것이 쏠림의 원인이다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/algorithm/unit09/partition-duplicates.png" alt="모든 값이 5일 때 2-way는 n−1개를 다시 정렬하고 3-way는 같은 값을 한 번에 확정하는 비교" width="100%">

**3-way 파티션(Dutch National Flag)** 은 구간을 `< 피벗`, `= 피벗`, `> 피벗` 셋으로 나눠 **같은 값은 재귀에서 빼 버린다**. 포인터 `lt`, `i`, `gt`가 네 구간을 가른다: `[lo, lt)` 작음, `[lt, i)` 같음, `[i, gt]` 미확인, `(gt, hi]` 큼.

```python
import random

def quick_sort_3way(arr, lo, hi):
    if lo >= hi:
        return
    pivot = arr[random.randint(lo, hi)]
    lt, i, gt = lo, lo, hi
    while i <= gt:
        if arr[i] < pivot:                       # 작은 값 → 왼쪽 구간 끝과 교환
            arr[lt], arr[i] = arr[i], arr[lt]
            lt += 1
            i += 1
        elif arr[i] > pivot:                     # 큰 값 → 오른쪽 구간 앞과 교환
            arr[i], arr[gt] = arr[gt], arr[i]    # 새로 온 값은 아직 모르므로 i 유지
            gt -= 1
        else:                                    # 같은 값 → 그대로 두고 넘어감
            i += 1
    quick_sort_3way(arr, lo, lt - 1)             # 같은 값 구간 [lt, gt]는 제외
    quick_sort_3way(arr, gt + 1, hi)
```

**선택 기준**

| **데이터** | **선택** |
| --- | --- |
| **값 종류가 적음** (등급, 상태 코드) | 3-way: 같은 값이 한 번에 확정되어 O(n)에 가까워짐 |
| **대부분 서로 다른 값** | 2-way: `=` 구간이 거의 비어 이득은 없고 원소마다 비교만 최대 두 번으로 늘어남 |

> 💡 **Hoare 방식**: 두 포인터가 같은 값에서도 멈추고 교환하는 Hoare 분할은 같은 값이 많아도 쏠림이 덜하다.

<br>

<a id="quick-select"></a>

### 9. 퀵 셀렉트: k번째로 작은 원소

파티션이 끝나면 피벗은 **최종 위치 p**에 있다. 순위 k와 p를 비교해 `k == p`면 피벗이 답, `k < p`면 왼쪽만, `k > p`면 오른쪽만 **한쪽만** 이어서 탐색한다.

```python
def quick_select(arr, k):  # k는 0부터. §4의 partition, §8의 random 사용
    lo, hi = 0, len(arr) - 1
    while True:
        r = random.randint(lo, hi)
        arr[lo], arr[r] = arr[r], arr[lo]  # 무작위 피벗을 맨 앞으로
        p = partition(arr, lo, hi)
        if k == p:
            return arr[p]
        if k < p:
            hi = p - 1
        else:
            lo = p + 1
```

**왜 O(n)인가**: 정렬은 양쪽을 모두 재귀해 줄마다 n이지만, 셀렉트는 한쪽만 본다. 피벗이 대체로 절반쯤 나눈다면 비용이 n + n/2 + n/4 + … ≈ 2n으로 등비수열이라 **평균 O(n)** 이다. 쏠리면 퀵 정렬처럼 최악 O(n²)이다.

최악에도 O(n)을 보장하는 **median of medians** 피벗 선택법이 있지만, 피벗 계산 비용이 커서 실무에서는 보통 **무작위 피벗이 더 빠르다**.

<br>

<a id="sort-comparison"></a>

### 10. 다른 정렬과 비교

| **정렬** | **최악 시간 · 추가 메모리** | **안정성** |
| --- | --- | --- |
| **퀵** | O(n²) · 평균 O(log n), 최악 O(n) | 불안정 |
| **합병** | O(n log n) · O(n) | 안정 |
| **힙** | O(n log n) · O(1) | 불안정 |

**왜 같은 O(n log n)인데 퀵이 보통 더 빠른가**

- **퀵**: 두 포인터가 배열을 양 끝에서 **순차**로 훑는다. 일반적으로 이 접근 패턴이 캐시를 잘 쓴다고 설명된다
- **힙**: 부모-자식 인덱스가 i → 2i+1로 **멀리 건너뛰어** 배열이 크면 캐시 미스가 잦다 (unit10 참고)
- **합병**: 퀵과 달리 항상 중간에서 균등 분할해 최악도 O(n log n)이지만, 병합마다 O(n) 배열로 복사하는 비용이 든다

**합병 정렬이 더 적합한 경우**: 무작위 배열에서는 퀵 정렬이 약간 빠른 편이지만, 안정성이 필요하면 합병 정렬을 고른다.

**임의 접근이 비싼 환경**: 퀵 정렬의 분할은 양쪽 끝의 값을 맞바꾸므로 임의 접근이 싼 배열에 맞다. 연결 리스트에서는 합병 정렬이 상수 추가 공간으로 잘 동작해 보통 더 적합하고, 디스크 기반 **외부 정렬**도 합병 정렬이 표준이다. 합병은 앞에서부터 순차로 읽고 쓰는 방식이라 잘 맞는다 (unit08 참고).

<br>

<a id="practical-optimization"></a>

### 11. 실무 최적화

| **기법** | **내용** |
| --- | --- |
| **작은 구간은 삽입 정렬** | 구간이 작으면 재귀 분할보다 삽입 정렬이 싸다 (unit07 참고). 기준은 구현마다 달라 libstdc++는 16개 이하다 |
| **인트로소트(Introsort)** | 재귀 깊이가 2·⌊log₂ n⌋를 넘으면 힙 정렬로 전환해 최악도 O(n log n). GNU libstdc++와 LLVM libc++의 `std::sort`가 쓴다 |
