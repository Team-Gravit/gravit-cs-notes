## 데코레이터 동작 원리

**데코레이터(Decorator)**는 함수(또는 클래스)를 인자로 받아 새 함수를 돌려주는 **고차 함수(Higher-Order Function)**이며, `@` 문법은 그 호출 결과를 원래 이름에 다시 할당하는 문법 설탕이다. 로깅·캐싱·인증·재시도처럼 여러 함수에 공통으로 붙는 관심사를 본문과 분리해 재사용하게 해 주며, 원리를 모르면 메타데이터 손실·`self` 전달·비동기 함수·실행 시점에서 미묘한 버그를 만든다.

<br>

### 1. 왜 필요한가 — 복붙의 대안

실행 시간을 재려는 함수마다 `start = time.perf_counter()`와 `print(...)` 두 줄을 복사해 넣으면, 함수가 늘수록 출력 형식 하나를 바꾸려고 모든 함수를 고쳐야 하고 본문의 핵심 로직이 측정 코드에 묻힌다. 데코레이터는 이 공통 부분을 한 곳으로 뽑는다. 바탕은 **함수가 일급 객체**라는 성질이다. 파이썬에서 함수는 **변수에 담고, 인자로 넘기고, 반환하고, 속성을 가질 수 있는 객체**다.

```python
def greet(name):
    return f"안녕, {name}"

say = greet                     # 변수에 담기
print(say("철수"))
print(greet.__name__)           # 'greet' — 함수 객체가 가진 속성

def apply(func, value):         # 함수를 인자로 받기
    return func(value)

def make_multiplier(n):         # 함수를 반환하기
    def multiply(x):
        return x * n            # 바깥 변수 n을 기억 (클로저)
    return multiply

double = make_multiplier(2)
print(double(5))                # 10
```

- 안쪽 함수가 바깥 함수의 지역 변수를 기억하는 것을 **클로저(Closure)**라 하며, `double.__closure__`에서 확인할 수 있음
- 데코레이터는 "함수를 받아 클로저로 감싸서 돌려주는 함수"에 불과함

<br>

### 2. `@` 문법의 정체

```python
def log_call(func):                       # 데코레이터: 함수를 받아
    def wrapper(*args, **kwargs):         # 새 함수를 정의하고
        print(f"호출: {func.__name__}{args}")
        result = func(*args, **kwargs)    # 원래 함수를 실행한 뒤
        print(f"반환: {result}")
        return result
    return wrapper                        # 새 함수를 돌려줌

@log_call
def add(a, b):
    return a + b

def add(a, b):                            # 위 @ 구문은 아래와 사실상 같음
    return a + b
add = log_call(add)

add(2, 3)          # 호출: add(2, 3) / 반환: 5
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-python/unit05/decorator-define-call.png" width="100%">

그림에서 볼 것은 두 가지다. 위쪽 정의 시점에 이름 `add`가 `wrapper`로 바뀌고, 원본은 wrapper의 클로저 셀에 남는다. 아래쪽 호출 시점에는 모든 호출이 wrapper를 거쳐 원본에 닿는다.

> 💡 **흔한 오해**: "데코레이터는 함수를 호출할 때 실행된다" → 실제로 데코레이터 본문(`log_call(add)`)은 **함수가 정의될 때 한 번** 실행된다. 모듈 최상위 함수라면 import 시점이고, 함수 안에 정의한 함수라면 바깥 함수가 실행될 때마다다. 호출 때마다 도는 것은 그 안에서 만들어진 `wrapper`뿐이다. 이 차이(정의 시 1회 vs 호출 시 매번)를 구분해 설명하면 데코레이터를 이해한 것이다.

<br>

### 3. 메타데이터 보존 — functools.wraps

데코레이터를 씌우면 이름이 `wrapper`로 바뀌므로 `__name__`·`__doc__`·시그니처가 사라진다. `functools.wraps`는 원본의 `__module__`·`__name__`·`__qualname__`·`__annotations__`·`__doc__`(3.12부터 `__type_params__` 포함)을 wrapper에 복사하고 `__dict__`를 갱신하며, 원본을 가리키는 `__wrapped__`를 추가한다.

```python
import functools

def log_call(func):
    @functools.wraps(func)                 # func의 메타데이터를 wrapper에 복사
    def wrapper(*args, **kwargs):
        return func(*args, **kwargs)
    return wrapper

@log_call
def add(a, b):
    """두 수를 더한다."""
    return a + b

print(add.__name__, add.__doc__)           # add 두 수를 더한다.
print(add.__wrapped__)                     # 원본 함수에 접근 가능
```

| **속성**                      | **`wraps` 없이**                            | **영향받는 곳**                        |
| ----------------------------- | ------------------------------------------- | -------------------------------------- |
| **`__name__`**                | `wrapper`                                   | 로깅, 트레이스백, 프로파일러           |
| **`__doc__`**                 | `None`                                      | `help()`, Sphinx                       |
| **`__module__`·`__qualname__`** | 데코레이터 모듈, `log_call.<locals>.wrapper` | `pickle`, `multiprocessing`            |
| **`__wrapped__`**             | 없음                                        | `inspect.signature`, 테스트에서 원본 호출 |

> ⚠️ `pickle`은 함수를 값이 아니라 **모듈 + 한정 이름(qualified name)**으로 저장하고, 그 이름으로 다시 찾을 수 있어야 한다. `wraps`가 없으면 wrapper의 이름은 모듈 최상위에서 찾을 수 없는 지역 함수 이름(`log_call.<locals>.wrapper`)이라 실패한다. `wraps`가 있으면 이름이 `add`가 되고, 모듈 최상위의 `add`가 바로 wrapper이므로 찾은 객체가 같다. `multiprocessing`이 함수를 프로세스 사이로 넘길 때 pickle을 쓰므로(unit01 참고) "데코레이터 씌운 함수가 프로세스 풀에서 안 돌아요"는 대부분 이 문제다.

<br>

### 4. 인자를 받는 데코레이터 — 3중 구조

`@retry(times=3)`처럼 괄호가 붙으면 **먼저 `retry(times=3)`이 호출되어 진짜 데코레이터를 반환**하고, 그 반환값이 함수에 적용된다. 그래서 함수 한 겹이 더 필요하다.

```python
import functools, time

def retry(times=3, delay=0.5):                 # 1단계: 설정을 받아 데코레이터를 반환
    def decorator(func):                       # 2단계: 진짜 데코레이터
        @functools.wraps(func)
        def wrapper(*args, **kwargs):          # 3단계: 실제 실행 래퍼
            last_exc = None
            for attempt in range(1, times + 1):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    last_exc = e
                    print(f"{attempt}회 실패: {e}")
                    time.sleep(delay)
            raise last_exc                     # 모두 실패하면 마지막 예외를 다시 던짐
        return wrapper
    return decorator

@retry(times=2, delay=0)                       # fetch = retry(times=2, delay=0)(fetch)
def fetch():
    raise ConnectionError("timeout")
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-python/unit05/decorator-factory-layers.png" width="100%">

> 💡 **흔한 오해**: "`@retry`와 `@retry()`는 같다" → 다르다. 괄호 없는 `@retry`는 `retry(fetch)`를 호출해 `fetch`를 `times` 인자로 넘기고, 이름 `fetch`에는 `decorator`가 붙는다. 이후 `fetch()`는 `decorator()`를 부르게 되어 `func` 인자 누락으로 `TypeError`가 난다. 둘 다 허용하려면 첫 인자가 함수인지 검사하는 분기가 필요하므로, 인자가 있는 데코레이터는 항상 괄호를 붙이기로 정하는 편이 낫다.

<br>

### 5. 데코레이터의 다양한 형태

### 5-1. 클래스 데코레이터와 클래스를 이용한 데코레이터

- **클래스에 적용**: 클래스를 받아 속성을 추가하거나 등록한 뒤 클래스를 돌려줌. `@dataclass`, `@functools.total_ordering`이 대표적
- **클래스로 구현**: `__call__`을 정의한 인스턴스는 함수처럼 호출되므로 상태(호출 횟수 등)를 속성으로 보관하기 편함

```python
class CountCalls:
    def __init__(self, func):
        functools.update_wrapper(self, func)   # wraps가 내부에서 호출하는 함수
        self.func = func
        self.count = 0

    def __call__(self, *args, **kwargs):
        self.count += 1
        return self.func(*args, **kwargs)

@CountCalls
def ping():
    return "pong"

ping(); ping()
print(ping.count)        # 2
```

일반 함수에는 문제없지만 **메서드에 붙이면 `self`가 사라진다**(6-2 참고).

<br>

### 5-2. 여러 데코레이터의 적용 순서

```python
@a
@b
def f(): ...      # f = a(b(f))
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-python/unit05/decorator-stack-nesting.png" width="100%">

적용은 함수에 가까운 `b`부터 일어나지만, 호출 때는 가장 나중에 씌운 `a`의 wrapper가 바깥이라 먼저 들어간다. 안쪽부터 바깥으로 나오며 후처리가 실행된다.

> 💡 **흔한 오해**: "위에 쓴 데코레이터가 먼저 적용된다" → 적용은 아래부터, 실행은 위부터다. 그래서 순서가 의미를 바꾼다. 예를 들어 `@lru_cache`를 권한 검사 데코레이터보다 바깥(위)에 두면, 캐시에 적중한 호출은 안쪽의 권한 검사를 건너뛴다.

<br>

### 6. 메서드에 적용할 때 — self는 어디로 가는가

### 6-1. 함수형 데코레이터

```python
class Account:
    @log_call                            # 3절의 함수형 log_call
    def deposit(self, amount):
        ...

acc = Account()
acc.deposit(100)                         # wrapper(acc, 100) → args == (acc, 100)
```

클래스 본문이 끝나면 `Account.__dict__["deposit"]`은 원본이 아니라 **wrapper(일반 함수)**다. 함수는 `__get__`를 가진 디스크립터라서, `acc.deposit`으로 접근할 때 `acc`가 묶인 **바운드 메서드**가 만들어지고, 호출 시 `acc`가 인자 맨 앞에 끼워진다. wrapper는 `*args`로 받으므로 `self`도 그냥 첫 번째 인자로 들어와 `func(*args, **kwargs)`를 거쳐 원본의 `self`가 된다.

| **항목**           | **일반 함수에 적용**            | **인스턴스 메서드에 적용**                  |
| ------------------ | ------------------------------- | ------------------------------------------- |
| **`args`의 내용**  | 호출자가 넘긴 인자 그대로       | 맨 앞에 `self`(클래스 메서드는 `cls`)가 추가 |
| **바인딩 주체**    | 없음                            | wrapper의 `__get__` (함수라서 가능)         |
| **wrapper 작성**   | `*args, **kwargs`               | 같음 — `self`를 몰라도 통과, 필요하면 `args[0]` |

<br>

### 6-2. 클래스형 데코레이터는 왜 self를 잃는가

`CountCalls` 인스턴스는 `__call__`만 있고 `__get__`이 **없는** 일반 객체다. 클래스 속성으로 저장돼도 접근 때 바인딩이 일어나지 않으므로 `acc.deposit(100)`은 `__call__(100)`만 부르고, `acc`는 어디에도 전달되지 않는다. 원본이 `self` 없이 호출돼 필수 인자 누락 `TypeError`가 난다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-python/unit05/method-self-binding.png" width="100%">

해결은 클래스형 데코레이터에 `__get__`을 직접 구현해 함수와 같은 바인딩을 흉내 내는 것이다.

```python
import types

class CountCalls:
    ...                                      # __init__, __call__은 5-1과 같음
    def __get__(self, instance, owner):
        if instance is None:
            return self                      # 클래스에서 접근하면 데코레이터 자신
        return types.MethodType(self, instance)   # instance를 첫 인자로 묶음
```

> ⚠️ 이 방식은 `count`가 인스턴스별이 아니라 메서드 하나에 하나만 생긴다. 메서드에도 붙일 데코레이터라면 함수형(클로저)이 가장 단순하다.

<br>

### 6-3. staticmethod·classmethod·property와 함께 쓸 때의 순서

| **순서**                                     | **일어나는 일**                                              | **결과**                       |
| -------------------------------------------- | ------------------------------------------------------------ | ------------------------------ |
| **`@property` 위, 내 데코레이터 아래**        | 내 데코레이터가 일반 함수를 받아 wrapper를 돌려주고, 바깥 디스크립터가 그것을 감쌈 | 정상                           |
| **내 데코레이터 위, `@property` 아래**        | `func`이 `property` 객체. `__call__`이 없어 `func(*args)`에서 호출 불가 | 정의 때는 조용, 쓸 때 오동작 |

- `classmethod` 객체도 같은 이유로 호출할 수 없다. `property`는 wrapper가 일반 함수로 저장되어 `obj.x`가 값이 아니라 바운드 메서드를 돌려주고, 그것을 호출해야 비로소 `TypeError`가 난다. `staticmethod` 객체는 3.10부터 호출되지만, wrapper가 일반 함수로 클래스에 저장되므로 인스턴스로 부르면 `self`가 끼어들어 정적 메서드의 의미가 깨진다
- 반대로 올바른 순서에서는 `@classmethod` 아래 wrapper의 `args[0]`이 `cls`다
- 오류가 정의 시점이 아니라 **호출 시점**에 드러나므로 테스트 없이는 놓치기 쉽다

<br>

### 7. 비동기 함수에 적용할 때

`async def` 함수를 호출하면 본문을 실행하지 않고 **코루틴 객체만 즉시 반환**한다. 본문은 그 객체를 `await`할 때 실행된다. 동기 wrapper는 이 객체를 받아 그대로 돌려줄 뿐이다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-python/unit05/sync-wrapper-coroutine.png" width="100%">

| **wrapper가 하려던 일**        | **동기 wrapper에서의 결과**                     | **이유**                                  |
| ------------------------------ | ----------------------------------------------- | ----------------------------------------- |
| **실행 시간 측정**             | 거의 0초                                        | 코루틴 객체를 만드는 시간만 잰다          |
| **`try/except`, retry**        | 예외를 잡지 못해 재시도도 일어나지 않음         | 예외는 `await` 때 발생해 `try` 블록 밖이다 |
| **`finally` 후처리(락 해제 등)** | 본문이 돌기 전에 먼저 실행됨                    | wrapper는 `await` 전에 이미 끝났다        |
| **`inspect.iscoroutinefunction`** | 데코레이트된 함수가 `False`                  | wrapper가 일반 `def`다                    |

올바른 wrapper는 `async def`로 만들고 원본을 `await`한다. 동기·비동기를 모두 지원하려면 **데코레이터 정의 시점에** `inspect.iscoroutinefunction(func)`로 갈라 적절한 wrapper를 돌려준다.

```python
import functools, inspect, time

def timed(func):
    @functools.wraps(func)
    def sync_wrapper(*args, **kwargs):            # 동기 원본용
        start = time.perf_counter()
        try:
            return func(*args, **kwargs)
        finally:
            print(f"{func.__name__}: {time.perf_counter() - start:.3f}s")

    @functools.wraps(func)
    async def async_wrapper(*args, **kwargs):     # 비동기 원본용
        start = time.perf_counter()
        try:
            return await func(*args, **kwargs)    # await로 본문 완료까지 대기
        finally:
            print(f"{func.__name__}: {time.perf_counter() - start:.3f}s")

    return async_wrapper if inspect.iscoroutinefunction(func) else sync_wrapper
```

retry·예외 처리도 같은 구조다. `try: return await func(...)`로 감싸야 예외가 `try` 안에서 발생한다(비동기 모델은 unit01 참고).

<br>

### 8. 직접 만들 때의 실수와 테스트

### 8-1. 흔한 실수

| **실수**                  | **서비스에서 생기는 일**                                                  | **예방·발견**                                  |
| ------------------------- | ------------------------------------------------------------------------- | ---------------------------------------------- |
| **`return` 누락**         | 호출자가 항상 `None`을 받음. 예외 없이 지나가 뒤쪽 코드에서 터짐          | wrapper는 `return func(...)`로 끝내고 반환값 단언 테스트를 둠 |
| **`except`로 예외 삼킴**  | 쓰기 실패(결제·저장)가 흔적 없이 사라지고 호출자는 `None`을 정상 응답으로 처리 | 로깅 후 `raise`. 삼켜야 하면 실패를 반환값·로그로 드러냄 |
| **괄호 유무 혼동**        | `@retry`만 쓰면 호출 시 `TypeError`(4절)                                  | 인자 있는 데코레이터는 항상 괄호               |
| **`wraps` 생략**          | 로그·트레이스백이 전부 `wrapper`, pickle 실패(3절)                        | 모든 wrapper에 `@functools.wraps`              |
| **순서 실수**             | 캐시가 권한 검사보다 바깥이면 적중 시 검사를 건너뜀(5-2절)                | 매번 실행돼야 하는 검사를 바깥(위)에 둠        |

예외 삼킴과 반환 누락은 증상이 함수 밖에서 나타나서 찾기 어렵다. `f.__wrapped__(...)`로 원본을 직접 호출해 데코레이터 유무에 따라 결과가 달라지는지 비교하면 원인이 wrapper인지 원본인지 바로 갈린다.

<br>

### 8-2. 단위 테스트와 컨텍스트 매니저

테스트에서 로깅·캐시 같은 부수 효과를 빼고 원본만 검증하려면 `__wrapped__`를 쓴다. `wraps`를 쓴 데코레이터에만 있고, 데코레이터를 겹쳐 쓰면 한 겹씩만 벗겨진다.

```python
assert add.__wrapped__(2, 3) == 5      # wrapper를 건너뛰고 원본만 호출
```

| **상황**                                   | **선택**         | **이유**                                  |
| ------------------------------------------ | ---------------- | ----------------------------------------- |
| **모든 호출에 같은 전후 처리, 인자·반환값 필요** | **데코레이터**   | wrapper가 `args`와 결과를 본다            |
| **함수의 일부 구간만 감쌈(락, 트랜잭션 블록)** | **컨텍스트 매니저** | 범위가 함수 전체가 아니고 지역 변수를 쓴다 |

> 💡 컨텍스트 매니저의 동작은 unit08에서 다룬다. 데코레이터는 "함수 단위", `with`는 "코드 구간 단위"로 구분하면 된다.

<br>

### 9. 표준 라이브러리의 데코레이터

| **데코레이터**                    | **역할**                                          | **주의점**                                                         |
| --------------------------------- | ------------------------------------------------- | ------------------------------------------------------------------ |
| **`functools.lru_cache`, `cache`** | 인자를 키로 반환값 메모이제이션 (DP·재귀 최적화)  | 인자가 **해시 가능**해야 함. 메서드에 쓰면 `self`가 캐시에 들어가 캐시가 비워지기 전까지 인스턴스가 해제되지 않음. 모듈 함수로 빼거나 `cached_property` 권장 |
| **`functools.cached_property`**   | 처음 접근 시 계산해 인스턴스에 저장               | 인스턴스 `__dict__`가 필요 (`__dict__` 없는 `__slots__`와 충돌)     |
| **`functools.singledispatch`**    | 첫 인자 타입별로 구현을 분기 (함수 오버로딩 흉내) | 타입 힌트로 등록 가능(unit07 참고)                                  |
| **`contextlib.contextmanager`**   | 제너레이터를 컨텍스트 매니저로 변환               | unit08 참고                                                         |
| **`staticmethod`, `classmethod`, `property`** | 메서드 종류 지정 (디스크립터)         | 순서는 6-3 참고, 개념은 unit06 참고                                 |
| **`dataclasses.dataclass`**       | `__init__`·`__repr__`·`__eq__` 자동 생성          | `frozen=True`로 불변화 가능(unit03 참고)                            |
| **`typing.overload`**             | 타입 검사기용 오버로드 시그니처 표시              | 검사기에 알리는 표시이며 마지막 실제 구현이 이름에 남음(unit07 참고) |
| **`warnings.deprecated`** (3.13+) | 폐기 예정 표시용 | 경고 동작의 세부는 공식 문서 참고 |

```python
from functools import lru_cache

@lru_cache(maxsize=None)
def fib(n):
    return n if n < 2 else fib(n - 1) + fib(n - 2)

print(fib(80))                # 캐시 없이는 지수 시간, 캐시로 선형 시간
print(fib.cache_info())       # hits, misses, maxsize, currsize
```

<br>

### 10. 면접·실무 체크포인트

| **질문**                                      | **핵심 답변**                                                                  |
| --------------------------------------------- | ------------------------------------------------------------------------------ |
| **`@f`는 정확히 무엇인가?**                   | `g = f(g)`의 문법 설탕. 본문은 정의 시 1회, wrapper는 호출 시 매번 실행        |
| **인자 있는 데코레이터 구조는?**              | 팩토리 → 데코레이터 → wrapper의 3중 함수. `@d(x)`는 `d(x)(f)`                  |
| **메서드에 적용하면 `self`는?**               | wrapper도 함수라 `__get__`로 바인딩되어 `self`가 `args[0]`으로 들어옴          |
| **클래스형 데코레이터가 메서드에서 깨지는 이유?** | `__call__`만 있고 `__get__`이 없어 바인딩이 일어나지 않음. `__get__` 구현으로 해결 |
| **`async def`에 동기 데코레이터를 쓰면?**     | 코루틴 객체만 반환되어 시간 측정·`try/except`·retry가 본문 실행 전에 끝남      |
| **클로저와의 관계는?**                        | wrapper가 원본을 클로저 셀에 보관. 클로저 변수를 wrapper 안에서 재대입하려면 `nonlocal` 필요 |
