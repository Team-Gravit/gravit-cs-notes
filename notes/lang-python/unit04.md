## 이터레이터와 제너레이터

수 GB짜리 로그 파일을 `readlines()`로 읽으면 파일 전체가 메모리에 올라가 프로그램이 죽는다. 값을 **필요할 때 하나씩** 꺼내 쓰는 **지연 평가(Lazy Evaluation)**로 풀 수 있고, 그 규약이 **이터레이터(Iterator)**, 규약을 `yield` 한 줄로 구현하게 해 주는 함수가 **제너레이터(Generator)**다. 파이썬의 `for`·컴프리헨션·`asyncio`가 모두 이 프로토콜 위에 서 있다.

<br>

### 1. 이터레이션 프로토콜 — for 문은 어떻게 동작하는가

`for x in obj:`는 내부적으로 아래 코드와 같다.

```python
it = iter(obj)            # obj.__iter__() 호출 → 이터레이터 획득
while True:
    try:
        x = next(it)      # it.__next__() 호출 → 다음 값
    except StopIteration: # 더 이상 값이 없으면 종료
        break
    body                  # for 문의 본문
```

| **용어**                | **조건**                                              | **예시**                          |
| ----------------------- | ----------------------------------------------------- | --------------------------------- |
| **이터러블(Iterable)**  | `__iter__()`가 이터레이터를 반환 (또는 `__getitem__`) | `list`, `dict`, `str`, `range`, 파일 |
| **이터레이터(Iterator)** | `__next__()`가 있고, `__iter__()`가 **자기 자신** 반환 | `iter([1,2])`, 제너레이터 객체, `map` 객체 |

- 리스트는 이터러블이지만 이터레이터가 아니다 — `next([1, 2])`는 `TypeError`
- 이터레이터는 **상태를 가지며 한 번 소진되면 끝**이다. 다시 순회하려면 `iter()`를 새로 호출한다

```python
it = iter([1, 2, 3])
print(next(it), next(it), next(it))   # 1 2 3
next(it)                               # StopIteration 발생
```

<br>

### 2. 이터레이터 클래스 직접 구현

```python
class Countdown:
    def __init__(self, start):
        self.current = start

    def __iter__(self):            # 자기 자신을 반환 → 이터레이터
        return self

    def __next__(self):
        if self.current <= 0:
            raise StopIteration
        self.current -= 1
        return self.current + 1

for n in Countdown(3):
    print(n)                       # 3 2 1
```

> 💡 이터러블과 이터레이터를 분리하려면 `__iter__`가 **새 이터레이터 객체**를 만들어 반환하게 한다. 리스트가 여러 번 순회되는 이유다. 위처럼 `self`를 반환하면 한 번만 순회할 수 있다.

<br>

### 3. 제너레이터 — yield로 만드는 이터레이터

함수 본문에 `yield`가 있으면 호출해도 실행되지 않고 **제너레이터 객체**를 반환한다. `next()`가 호출될 때마다 다음 `yield`까지 실행하고, **지역 변수와 실행 위치를 보존한 채 일시 정지**한다.

```python
def countdown(start):
    print("시작")                  # 첫 next()에서야 실행됨
    while start > 0:
        yield start
        start -= 1
    print("끝")                    # 마지막 next()에서 실행 후 StopIteration

gen = countdown(3)
print(type(gen))                   # <class 'generator'> — 아직 "시작"도 출력 안 됨
print(next(gen))                   # "시작" 출력 후 3
print(next(gen))                   # 2
print(list(gen))                   # "끝" 출력 후 [1]
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-python/unit04/generator-pause-resume.png" width="100%">

그림에서 ②·④의 보라색 상자가 정지 상태다. 호출자가 `next()`를 부를 때마다 이 프레임이 깨어나 다음 `yield`까지 간다.

**제너레이터 표현식**은 리스트 컴프리헨션의 대괄호를 소괄호로 바꾼 형태로, 값을 즉시 만들지 않는다.

```python
squares_list = [x * x for x in range(10**7)]   # 즉시 1천만 개 생성 → 수백 MB
squares_gen  = (x * x for x in range(10**7))   # 제너레이터 객체 하나 → 원소 수와 무관한 일정 크기
print(sum(squares_gen))                        # 하나씩 꺼내 더하므로 메모리 일정
```

<br>

### 4. 지연 평가와 메모리 효율

**대용량 데이터를 상수 메모리로**

```python
with open("app.log", encoding="utf-8") as f:       # 파일 객체 자체가 이터레이터 → 한 줄씩 읽음
    lines = (line.rstrip("\n") for line in f)      # readlines()는 전체를 적재하므로 피한다
    rows = (line.split(",") for line in lines)
    errors = (row for row in rows if row[2] == "ERROR")
    for row in errors:                             # 세 단계가 한 줄씩 흘러감
        print(row)
```

| **항목**          | **리스트 (즉시 평가)**                | **제너레이터 (지연 평가)**                   |
| ----------------- | ------------------------------------- | -------------------------------------------- |
| **메모리**        | 모든 원소를 동시에 보유 O(n)          | 현재 원소 하나 + 프레임 O(1)                 |
| **첫 결과 시간**  | 전체 생성 후                          | **즉시** (첫 `next()`에 첫 값)               |
| **재사용**        | 여러 번 순회·인덱싱·`len()` 가능      | **한 번만** 순회, `len()`·인덱싱 불가         |
| **무한 시퀀스**   | 불가                                  | 가능 (`itertools.count()` 등)                |
| **디버깅**        | 값이 눈에 보임                        | 소비 전까지 값이 없어 추적이 어려움          |

**소진과 재사용의 함정**

```python
gen = (x for x in range(3))
print(list(gen))       # [0, 1, 2]
print(list(gen))       # []  ← 이미 소진됨, 예외 없이 빈 결과
print(3 in gen)        # False — in 연산도 원소를 소비함
```

> ⚠️ 제너레이터를 두 번 순회하거나 `len()`을 호출하는 것은 가장 흔한 버그다. 여러 번 써야 하면 `list()`로 실체화하거나 제너레이터를 만드는 **함수를 다시 호출**한다. `itertools.tee()`로 분기하는 방법은 6절에서 다룬다.

<br>

### 5. 제너레이터 고급 기능

### 5-1. send·throw·close — 양방향 통신

`yield`는 값을 내보낼 뿐 아니라 **표현식으로서 `send()`로 값을 받을 수도** 있다. 이것이 코루틴(값을 받으며 일시 정지·재개하는 함수)의 원형이다. 제너레이터 바깥에서 안쪽으로 신호를 보내는 통로가 세 개다.

| **메서드**        | **정지 지점에서 일어나는 일**                      | **쓰는 상황**                              |
| ----------------- | -------------------------------------------------- | ------------------------------------------ |
| **`send(값)`**    | `yield` 표현식이 `값`이 되어 재개                  | 외부에서 값을 주입 (누적 평균, 설정 변경)  |
| **`throw(예외)`** | `yield` 자리에서 예외가 발생                       | 제너레이터가 상태를 초기화·종료하도록 신호 |
| **`close()`**     | `GeneratorExit`가 발생 → `finally`·`with` 실행 후 종료 | 소비를 중단하며 자원 정리                  |

```python
def running_average():
    total, count = 0, 0
    while True:
        try:
            value = yield (total / count if count else None)  # send()로 받은 값
            total += value
            count += 1
        except ValueError:                 # throw(ValueError)로 주입한 신호
            total, count = 0, 0            # 통계 초기화 후 계속 실행

avg = running_average()
next(avg)              # 첫 yield까지 실행(프라이밍). 프라이밍 전에는 send(None)만 허용(다른 값을 보내면 오류)
print(avg.send(10))    # 10.0
print(avg.send(20))    # 15.0
avg.throw(ValueError)  # 초기화 신호를 주입. 예외를 잡고 다음 yield(None)까지 진행
print(avg.send(5))     # 5.0
avg.close()            # GeneratorExit 발생 → 정리 후 종료
```

`throw()`는 호출자가 제너레이터의 내부 상태를 직접 건드리지 않고도 "리셋", "취소", "타임아웃" 같은 외부 사건을 제너레이터 안의 `try/except`로 처리하게 한다. 제너레이터가 예외를 잡지 않으면 예외가 그대로 호출자에게 전파되고 제너레이터는 종료된다.

**`close()`와 GeneratorExit** — `GeneratorExit`는 `except`로 잡을 수는 있지만, 잡은 뒤 **다시 `yield`하면 `RuntimeError`**(`generator ignored GeneratorExit`)가 난다.

```python
def stubborn():
    try:
        yield 1
    except GeneratorExit:
        yield 2             # 종료 요청을 무시하고 값을 또 내보냄

g = stubborn(); next(g)
g.close()                   # RuntimeError: generator ignored GeneratorExit
```

`close()`는 "소비자가 더 쓰지 않겠다"는 선언이다. 이때 값을 또 내보내면 받을 곳이 없고 정리도 끝나지 않으므로, 파이썬은 이를 오류로 막는다. 정리 코드(`finally`·`with`)는 `yield` 없이 끝나야 한다.

> 💡 제너레이터가 가비지 컬렉션될 때도 `close()`가 자동 호출되어 `finally`가 실행된다. `GeneratorExit`는 `Exception`이 아니라 `BaseException`을 상속하므로 `except Exception`에는 잡히지 않는다.

<br>

### 5-2. yield from — 제너레이터 위임

`yield from 하위`는 하위 이터러블의 값을 그대로 내보내고, 호출자의 `send`·`throw`·`close`도 하위까지 전달한다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-python/unit04/yield-from-delegation.png" width="100%">

왼쪽 보라색 점선이 호출자 → 안쪽으로 내려가는 신호, 오른쪽 검은 실선이 값과 반환값이 올라오는 길이다. `for`로 직접 중계하면 이 두 길을 모두 손으로 이어야 한다.

| **항목**             | **`for x in sub: yield x`**        | **`yield from sub`**               |
| -------------------- | ---------------------------------- | ---------------------------------- |
| **`send(값)`**       | 바깥이 받고 안쪽으로 전달되지 않음 | 안쪽 `yield`의 결과가 됨           |
| **`throw`·`close`**  | 바깥 제너레이터에서만 발생         | 안쪽 제너레이터까지 전달           |
| **하위의 `return` 값** | `StopIteration`과 함께 버려짐      | 표현식의 결과가 됨                 |

`return 값`은 `StopIteration(값)`의 `value` 속성에 실려 오고, `yield from`이 그 값을 표현식의 결과로 꺼낸다.

```python
def read_header():
    yield "헤더 읽는 중"
    return {"version": 2}              # StopIteration.value로 전달됨

def parse():
    meta = yield from read_header()    # 값은 위로 흘리고, return 값은 meta에 받음
    yield f"버전 {meta['version']}"

print(list(parse()))                   # ['헤더 읽는 중', '버전 2']
```

**재귀 구조(트리 순회)에 쓰기**

```python
def flatten(nested):
    for item in nested:
        if isinstance(item, list):
            yield from flatten(item)   # 하위 리스트의 순회를 위임
        else:
            yield item

print(list(flatten([1, [2, [3, 4]], 5])))   # [1, 2, 3, 4, 5]
```

재귀 호출마다 결과 리스트를 만들어 합치는 대신 값을 하나씩 흘려 보내므로 메모리가 원소 수에 따라 늘지 않고 중첩 깊이에만 비례한다. 단, 재귀이므로 두 가지를 조심한다.

- **재귀 한도**: 중첩 깊이가 재귀 한도(`sys.getrecursionlimit()`로 확인)를 넘으면 `RecursionError`다. 한도를 넘는 깊이가 예상되면 직접 만든 스택으로 반복문으로 바꾼다
- **깊이에 비례하는 비용**: 값 하나가 깊이 d의 `yield from` 사슬을 거쳐 올라오므로 깊이가 깊을수록 거치는 단계가 늘어 느려질 수 있다. 균형 잡힌 트리는 괜찮지만 한쪽으로 치우친 깊은 구조는 느려진다

깊은 구조는 이터레이터를 담은 리스트(스택)를 직접 관리하는 반복문 제너레이터로 바꾸면 두 문제가 모두 사라진다.

> 💡 `async def`/`await`의 코루틴은 이 제너레이터의 일시 정지·재개 메커니즘 위에 만들어졌다. 지금은 값을 만드는 데 제너레이터, 비동기 흐름에 전용 문법 `async`/`await`를 쓴다(unit01 참고).

<br>

### 6. itertools와 내장 지연 함수

표준 라이브러리는 이터레이터를 조합하는 도구를 풍부하게 제공하며, 대부분 **지연 평가**로 동작한다.

| **함수**                          | **역할**                                    | **예시 결과**                          |
| --------------------------------- | ------------------------------------------- | -------------------------------------- |
| **`map`, `filter`, `zip`**        | 변환·선별·묶기 (3.x에서는 모두 지연)         | `zip("ab", [1, 2])` → `('a',1),('b',2)` |
| **`enumerate`**                   | 인덱스 부여                                 | `enumerate("ab", 1)` → `(1,'a'),(2,'b')` |
| **`itertools.count`, `cycle`**    | 무한 수열·무한 반복                          | `count(10, 2)` → 10, 12, 14, …          |
| **`itertools.islice`**            | 이터레이터 슬라이싱 (무한 수열 자르기)       | `islice(count(), 3)` → 0, 1, 2          |
| **`itertools.chain`**             | 여러 이터러블 이어 붙이기                    | `chain([1], [2, 3])` → 1, 2, 3          |
| **`itertools.groupby`**           | **연속된** 같은 키끼리 묶기                  | 로그를 날짜별로 묶을 때                 |
| **`itertools.tee`**               | 이터레이터 하나를 독립된 n개로 복제          | 같은 스트림을 두 번 읽을 때             |
| **`itertools.product`, `permutations`, `combinations`** | 완전 탐색용 조합 생성 | 백트래킹·브루트 포스 문제                |

```python
from itertools import islice, count

first_five_even = list(islice((n for n in count() if n % 2 == 0), 5))
print(first_five_even)     # [0, 2, 4, 6, 8] — 무한 수열에서 5개만 안전하게 추출
```

**groupby의 함정 — 정렬하지 않으면 같은 키가 여러 그룹으로 쪼개진다**

`groupby`는 SQL의 `GROUP BY`와 달리 키가 **바뀔 때마다** 새 그룹을 만든다. 같은 키가 떨어져 있으면 따로 센다.

```python
from itertools import groupby

print([(k, list(g)) for k, g in groupby("AABAB")])
# [('A', ['A', 'A']), ('B', ['B']), ('A', ['A']), ('B', ['B'])]  ← A가 두 번 나옴

for k, g in groupby(sorted("AABAB")):      # 같은 키 함수로 먼저 정렬
    print(k, len(list(g)))                 # A 3 / B 2
```

각 그룹 `g`도 원본 이터레이터를 공유하는 이터레이터다. `groupby`가 다음 그룹으로 넘어가면 이전 그룹은 비어 버리므로, 그룹은 **넘어가기 전에** `list(g)`로 소비해 두어야 한다.

**tee의 함정 — 복제본 사이의 속도 차이만큼 메모리가 쌓인다**

`tee`는 원본에서 읽은 값 중 **아직 안 읽은 복제본이 있는 값**을 버퍼에 보관한다. 한 복제본이 많이 앞서가면 그 차이만큼 버퍼가 커진다. 파이썬 공식 문서도 한 이터레이터가 데이터 대부분을 먼저 소비한 뒤 다른 이터레이터가 시작되면 `list()`가 더 빠르다고 안내한다.

| **상황**                                        | **선택**                 |
| ----------------------------------------------- | ------------------------ |
| 두 복제본을 번갈아 비슷한 속도로 소비           | `tee` (버퍼가 작게 유지) |
| 한쪽을 먼저 끝까지 소비한 뒤 다른 쪽을 시작     | `list()`                 |
| 데이터가 메모리에 들어가고 인덱싱·재순회도 필요 | `list()`                 |

> ⚠️ **정렬·역순·`len`은 지연 불가**: `sorted()`는 전체를 읽어 리스트로 만들고, `reversed()`는 시퀀스(또는 `__reversed__`)가 필요해 제너레이터에 쓰면 `TypeError`다. `len()`도 마찬가지다. 파이프라인의 마지막 단계에서만 사용한다.

<br>

### 7. 정리

- `for`는 `iter()`로 이터레이터를 얻고 `StopIteration`까지 `next()`를 반복하는 문법이다. 이터레이터는 상태를 가지며 한 번만 순회된다
- 제너레이터는 `yield`로 프레임을 정지·재개하며 이터레이터 프로토콜을 자동 구현한다. 메모리 O(1)의 대가로 재사용·`len()`이 불가능하다
- `send`·`throw`·`close`는 바깥에서 안쪽으로 값·예외·종료를 보내고, `yield from`은 이 신호와 `return` 값을 하위 제너레이터까지 중계한다
- 대용량 스트림은 리스트 대신 제너레이터 체인을 기본으로 하고, `groupby`는 정렬 후에, `tee`는 복제본 간 속도 차이가 작을 때만 쓴다
