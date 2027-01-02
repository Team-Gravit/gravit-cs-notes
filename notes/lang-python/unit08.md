## 예외와 컨텍스트 매니저

파이썬은 오류를 **예외(Exception) 객체를 던지고 잡는 방식**으로 처리하며, 파일·락·커넥션처럼 반드시 되돌려줘야 하는 자원은 **컨텍스트 매니저(Context Manager)**와 `with` 문으로 해제를 보장한다. 예외가 어디서 어떻게 전파되는지, `finally`와 `__exit__`가 어떤 순서로 실행되는지를 알아야 자원 누수·예외 삼킴 같은 실무 버그를 막을 수 있다.

<br>

### 1. 예외 처리의 기본 구조

```python
try:
    f = open("data.txt")
    value = int(f.readline())
except FileNotFoundError:
    print("파일이 없습니다")            # 구체적 예외부터 위에
except ValueError as e:
    print(f"숫자가 아님: {e}")          # e는 블록이 끝나면 자동으로 삭제됨
else:
    print(value)                        # 예외가 없을 때만 실행 (try 본문을 최소화)
finally:
    print("항상 실행")                  # 예외 여부·return 여부와 무관하게 실행
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-python/unit08/try-flow.png" width="100%">

그림에서 볼 점은 **`finally`가 모든 경로의 합류 지점**이라는 것이다. `except`가 일치하지 않아 예외가 위로 전파될 때도 `finally`를 먼저 거친다. `try` 안에서 `return`을 만나도 마찬가지다.

```python
def f():
    try:
        print("try")
        return "A"
    finally:
        print("finally")

print(f())
```

```
try
finally
A
```

- `except` 절은 **위에서 아래로 첫 번째 일치**를 택한다
- `try` 본문에는 **예외가 날 수 있는 최소한의 코드**만 두고 나머지는 `else`로 옮기면 어떤 줄이 어떤 예외를 내는지 명확해진다

> ⚠️ `finally` 안의 `return`·`break`·`continue`는 진행 중이던 예외를 **버린다**(공식 문서: "the saved exception is discarded"). 예를 들어 `try: 1/0` 뒤 `finally: return 42`는 `ZeroDivisionError` 없이 42를 반환한다. 3.14부터는 컴파일러가 이 패턴에 `SyntaxWarning`을 낸다(PEP 765). `finally`는 정리 작업만 수행해야 한다.

<br>

### 2. 예외 계층과 잡는 범위

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-python/unit08/exception-hierarchy.png" width="100%">

`SystemExit`·`KeyboardInterrupt`·`GeneratorExit`는 `Exception`이 아니라 `BaseException`에 직접 붙어 있다. `SystemExit`와 `KeyboardInterrupt`는 `except Exception:`이 **실수로 삼키지 않게** 하려고 공식 문서가 이렇게 둔 것이다. `GeneratorExit`는 공식 문서가 "기술적으로 오류가 아니라서" `BaseException`에 직접 상속한다고 밝힌 예외로, 제너레이터가 닫힐 때(`close()`) 일어나는 신호다(unit04 참고).

| **작성 방식**                     | **평가**       | **이유**                                                                  |
| --------------------------------- | -------------- | ------------------------------------------------------------------------- |
| **`except FileNotFoundError:`**   | **권장**       | 처리 방법을 아는 예외만 잡음                                              |
| **`except (KeyError, IndexError):`** | 권장        | 같은 방식으로 처리할 예외를 튜플로 묶음                                   |
| **`except Exception:`**           | 조건부         | 최상위(요청 핸들러·워커 루프)에서 로깅 후 계속할 때만                     |
| **`except:` (bare)**              | **금지**       | `KeyboardInterrupt`·`SystemExit`까지 삼켜 Ctrl+C·종료가 안 됨              |
| **`except Exception: pass`**      | **금지**       | 오류를 숨겨 원인 추적 불가. 최소한 로그를 남길 것(4절)                     |

### 2-1. 튜플로 묶을까, 상위 클래스로 잡을까

| **방식**                    | **잡히는 범위**                                   | **고르는 기준**                                       |
| --------------------------- | ------------------------------------------------- | ----------------------------------------------------- |
| **개별 `except`**           | 명시한 예외와 그 하위                             | 예외마다 처리가 다를 때                               |
| **`except (A, B)`**         | A, B와 각각의 하위. 나열한 것만                   | 같은 처리를 할 예외가 정해져 있을 때                  |
| **`except 상위클래스`**     | 상위와 **모든 하위**(나중에 추가된 하위 포함)     | 하위 전체가 정말 같은 처리일 때 (`LookupError` 등)    |

상위 클래스로 잡으면 코드를 쓸 때 떠올리지 않은 예외까지 같은 처리로 흘러든다. `except OSError`는 `FileNotFoundError`뿐 아니라 `PermissionError`·`TimeoutError`도 잡으므로, 구분이 필요하면 구체적인 것을 **위에** 둔다. 순서가 중요한 이유는 첫 일치에서 탐색이 끝나기 때문이다. 상위 클래스를 먼저 쓰면 아래의 하위 `except`는 **영원히 실행되지 않는다**.

```python
try:
    open(path)
except FileNotFoundError:     # 구체적인 것이 위
    create_default()
except OSError as e:          # 그 밖의 OS 오류
    log.error("열기 실패: %s", e)
```

사용자 정의 예외는 **`Exception`을 상속한 뿌리 클래스 하나**를 두고 그 아래로 계층을 만든다. 호출자는 세부 예외를 몰라도 뿌리 예외로 도메인 오류 전체를 처리할 수 있고, 라이브러리 내부 변경이 호출자 코드를 깨지 않는다.

예를 들어 `AppError(Exception)` 아래에 `NotFoundError(AppError)`를 두고, 예외 객체에 `resource`·`key` 같은 구조화된 속성을 실어 핸들러가 쓰게 한다.

<br>

### 3. 예외 연쇄와 재전파

```python
def load_config(path):
    try:
        with open(path) as f:
            return parse(f.read())
    except OSError as e:
        raise AppError(f"설정 로드 실패: {path}") from e   # 명시적 연쇄 → __cause__

def retry_wrapper():
    try:
        risky()
    except TimeoutError:
        log.warning("타임아웃, 재전파")
        raise                                   # 처리 중인 예외를 그대로 재전파
```

| **형태**                  | **트레이스백 표시**                                                   | **용도**                                            |
| ------------------------- | --------------------------------------------------------------------- | --------------------------------------------------- |
| **`raise`**               | 원본 그대로                                                           | 로깅·정리 후 같은 예외 재전파                       |
| **`raise New() from e`**  | "The above exception was the direct cause of…" (`__cause__`)          | 저수준 예외를 도메인 예외로 **번역**                |
| **`raise New()` (except 안)** | "During handling…, another exception occurred" (`__context__`)    | 암묵적 연쇄 — 실수로 생기는 경우가 많음             |
| **`raise New() from None`** | 원본 숨김(`__context__`에는 남음)                                   | 내부 구현을 노출하고 싶지 않을 때 (원인 추적은 어려워짐) |

> ⚠️ **`raise e` vs `raise`**: 인자 없는 `raise`는 "지금 처리 중인 예외를 다시 던진다"고 정의되어 의도가 분명하다. `raise e`도 원래 발생 지점은 트레이스백에 남지만, 새 `raise` 문이라 그 줄이 하나 더 찍힐 수 있다. 같은 예외를 다시 던질 때는 인자 없는 `raise`를 쓴다.

**3.11 예외 그룹**: 동시에 여러 예외가 발생하는 `asyncio.TaskGroup`·병렬 작업을 위해 `ExceptionGroup`과 `except*` 문법이 추가되었다. 그룹 안의 예외를 타입별로 나누어 처리할 수 있으며, `e.add_note()`로 예외에 부가 정보를 덧붙일 수도 있다.

<br>

### 4. 잡은 예외 기록하기

예외를 잡고 넘어가는 순간 호출 경로는 사라진다. 서비스에서는 사후에 재현하기 어려우므로 **로그의 트레이스백이 사실상 유일한 단서**다. `"division by zero"` 같은 메시지만으로는 어느 줄, 어떤 호출 경로에서 났는지 알 수 없다.

```python
import logging
log = logging.getLogger(__name__)

def handle(request):
    try:
        process(request)
    except Exception:
        log.exception("요청 처리 실패 id=%s", request.id)   # ERROR + 트레이스백
        return error_response(500)
```

| **호출**                              | **남는 정보**                                                   |
| ------------------------------------- | --------------------------------------------------------------- |
| **`log.exception(msg)`**              | `ERROR` 레벨 + 트레이스백 자동 첨부. **except 블록 안에서만** 호출 |
| **`log.warning(msg, exc_info=True)`** | 레벨을 고르면서 같은 트레이스백 첨부                             |
| **`log.error(str(e))`**               | 메시지 문자열뿐. 발생 위치가 사라짐                              |

로그를 남기고 다시 `raise`하면 호출 계층마다 같은 예외가 중복 기록되기 쉽다. 기록은 **예외를 최종 처리하는 한 지점**에서 하고, 중간 계층은 정리 후 그냥 전파하는 편이 읽기 좋다.

<br>

### 5. EAFP vs LBYL

파이썬은 **EAFP(Easier to Ask Forgiveness than Permission, 일단 시도하고 예외로 처리)** 스타일을 선호한다. 미리 검사하는 **LBYL(Look Before You Leap)**은 검사와 사용 사이에 상태가 바뀔 수 있는(경쟁 조건) 문제가 있다.

```python
if key in cache:                  # LBYL: 검사 후 사용 — 멀티스레드에서 사이에 삭제될 수 있음
    value = cache[key]
else:
    value = compute(key)

try:                              # EAFP: 바로 시도 — 검사와 사용이 한 연산
    value = cache[key]
except KeyError:
    value = compute(key)
```

공식 FAQ는 "예외가 일어나지 않으면 `try/except`는 매우 효율적이고, **예외를 실제로 잡는 것은 비싸다**"고 설명한다. 그래서 선택은 예외 빈도로 갈린다.

| **상황**                                   | **판단**                  | **이유**                                                       |
| ------------------------------------------ | ------------------------- | -------------------------------------------------------------- |
| **대부분 성공, 실패는 드묾** (캐시 적중 등) | EAFP                      | 평소 비용이 거의 없고 경쟁 조건도 없음                         |
| **실패가 자주 발생** (대부분 키 없음)       | LBYL(사전 검사)           | 매번 예외를 만들어 잡는 비용을 치르게 됨                       |
| **`try` 범위가 넓음**                       | 범위를 줄이거나 `else` 사용 | 다른 줄의 같은 예외까지 잡혀 버그가 가려짐                     |

예외는 흐름 제어가 아니라 **정상 경로에서 벗어난 상황의 신호**로 쓰는 것이 원칙이다. 평범한 분기를 `raise`/`except`로 구현하면 성능 비용 외에도 값이 어디서 던져져 어디서 잡히는지 호출 경로 전체를 따라가야 읽힌다. 다만 `StopIteration`처럼 언어가 프로토콜로 정한 곳(unit04 참고)과, 검사-사용 사이의 경쟁 조건을 피해야 하는 곳은 예외를 쓰는 쪽이 맞다.

<br>

### 6. 컨텍스트 매니저와 with 문

### 6-1. 동작 원리 — `__enter__`와 `__exit__`

`with` 문은 블록에 들어갈 때 `__enter__`, 나올 때 **예외 여부와 관계없이** `__exit__`를 호출한다. `try/finally`를 객체에 캡슐화한 것이다. 풀어 쓰면 다음과 같다.

```python
mgr = open("data.txt")            # with open("data.txt") as f: data = f.read() 와 동일
f = mgr.__enter__()
try:
    data = f.read()
except BaseException as e:
    if not mgr.__exit__(type(e), e, e.__traceback__):   # True를 반환하면 예외 억제
        raise
else:
    mgr.__exit__(None, None, None)
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-python/unit08/with-flow.png" width="100%">

그림에서 갈림길은 **예외가 났을 때뿐**이다. 정상 종료면 `__exit__`의 반환값은 무시된다. `__enter__` 자체가 예외를 내면 `__exit__`는 호출되지 않는다(`__enter__`가 정상 반환한 뒤에만 `__exit__`가 보장됨). 실행 순서는 출력으로 확인할 수 있다.

```python
class Res:
    def __init__(self, name): self.name = name
    def __enter__(self):
        print(f"enter {self.name}")
        return self                                  # as 뒤 변수에 바인딩될 값
    def __exit__(self, exc_type, exc, tb):
        print(f"exit  {self.name} ({exc_type.__name__ if exc_type else None})")
        return False                                 # 예외는 억제하지 않고 전파

with Res("A"):
    print("body")
```

```
enter A
body
exit  A (None)
```

> ⚠️ `__exit__`에서 `True`를 반환하면 **모든 예외가 억제**된다. 특정 예외만 삼키려면 `exc_type`을 검사해 `issubclass(exc_type, ValueError)`처럼 조건부로 `True`를 반환해야 한다. 표준 라이브러리의 `contextlib.suppress(ValueError)`가 이 패턴의 완성형이다.

### 6-2. 여러 자원을 함께 쓸 때

`with A() as a, B() as b:`는 `with A() as a:` 안에 `with B() as b:`를 중첩한 것과 **의미가 같다**(공식 문서). 3.10부터는 괄호로 감싸 여러 줄로 쓸 수 있다.

```python
with (
    Res("A") as a,
    Res("B") as b,
):
    raise ValueError("body")
```

```
enter A
enter B
exit  B (ValueError)
exit  A (ValueError)
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-python/unit08/multi-with-unwind.png" width="100%">

- **해제는 역순**이다. 나중에 연 자원이 앞 자원 위에서 만들어졌을 수 있다(커넥션 → 커서). 호출 스택이 되감기듯 안쪽부터 닫는다
- **② 블록 안 예외**: B가 `False`를 돌려주면 예외가 바깥 `with`로 전파되어 A의 `__exit__`도 같은 예외 정보를 받는다
- **① 두 번째 자원을 여는 도중 예외**: B의 `__enter__`가 실패하면 B는 열린 적이 없으므로 `B.__exit__`는 없다. 그 예외는 A의 `with` 블록 안에서 난 것이므로 **A만 닫힌다**. 앞서 연 자원이 새지 않는 것은 이 중첩 구조 덕분이다

자원 개수가 **실행 시점에 정해지면**(파일 N개) `with`를 코드로 중첩할 수 없다. 이때 `contextlib.ExitStack`이 `with`가 하는 일을 직접 쌓는다.

```python
from contextlib import ExitStack

with ExitStack() as stack:
    files = [stack.enter_context(open(p)) for p in paths]   # 열 때마다 해제를 등록
    process(files)
# 블록이 끝나면 등록의 역순으로 모두 닫힌다
```

리스트를 만드는 도중 `i`번째 `open`이 실패하면 **이미 등록된 앞의 파일만** 역순으로 닫히고 예외가 전파된다. 열리지 못한 파일은 등록된 적이 없기 때문이다. 역순인 이유도 중첩 `with`와 같고, 공식 문서는 "중첩한 `with`를 쓴 것처럼 동작한다"고 설명한다. 열어 둔 자원을 블록 밖으로 넘기려면 `stack.pop_all()`로 해제 등록을 새 스택에 옮겨 담는다(성공했을 때만 나중에 닫기).

### 6-3. contextlib — 제너레이터로 간단히 만들기

클래스를 만들지 않고 `@contextmanager`로 제너레이터 함수를 컨텍스트 매니저로 바꿀 수 있다. `yield` 앞이 `__enter__`, 뒤가 `__exit__`에 해당한다(제너레이터 원리는 unit04 참고).

```python
from contextlib import contextmanager, suppress

@contextmanager
def transaction(conn):
    conn.begin()
    try:
        yield conn                    # 이 값이 as 변수로 전달됨, 블록이 여기서 실행됨
        conn.commit()                 # 블록이 정상 종료했을 때만
    except Exception:
        conn.rollback()               # 블록의 예외가 yield 지점에서 다시 발생함
        raise                         # 반드시 재전파 — 삼키면 호출자가 실패를 모름
    finally:
        conn.close()

with transaction(get_conn()) as conn:
    conn.execute("INSERT ...")

with suppress(FileNotFoundError):     # 특정 예외만 무시
    os.remove("tmp.lock")
```

> ⚠️ **`@contextmanager` 안의 `yield`는 `try`로 감쌀 것**: 블록에서 난 예외는 제너레이터의 `yield` 지점에서 다시 발생한다. `try/finally`(또는 `except`) 없이 쓰면 예외가 그 자리에서 제너레이터를 끝내 `yield` 뒤의 정리 코드가 실행되지 않는다. 로깅·롤백처럼 예외를 없애려는 게 아니라면 `except` 끝에서 반드시 다시 `raise`해야 한다. 그렇지 않으면 `with` 문은 예외가 처리된 것으로 보고 다음 문장으로 넘어간다.

그 밖에 `closing(obj)`는 `close()`만 있는 객체를 `with`에서 쓰게 하고, `asynccontextmanager`는 `async with`용(`__aenter__`/`__aexit__`)이다.

<br>

### 7. 리소스 해제 보장이 중요한 이유

| **자원**              | **해제를 건너뛰면**                                                                 |
| --------------------- | ----------------------------------------------------------------------------------- |
| **파일**              | 버퍼가 디스크에 쓰이지 않을 수 있고, 프로세스당 파일 디스크립터 한도에 닿으면 `Too many open files` 오류 |
| **락**                | `release()`를 건너뛰면 다른 스레드가 영원히 대기 → 데드락(operating-system unit09 참고) |
| **DB 커넥션·소켓**    | 커넥션 풀이 고갈되어 서비스 전체가 멈춤(database unit19 참고)                        |

CPython은 참조 수가 0이 되면 파일을 닫아주지만(unit02 참고), 순환 참조·예외 트레이스백이 객체를 붙잡으면 해제가 **지연**되고, PyPy 등 다른 구현체는 즉시 닫지 않는다. 그래서 구현체와 관계없이 해제를 보장하려면 `with`(또는 `try/finally`)로 명시적으로 닫아야 한다.

`f = open(...)` 뒤에 `f.write(...)`, `f.close()`를 나란히 쓰면 `write`에서 예외가 날 때 `close()`에 도달하지 못한다. `with open(...) as f:`는 어떤 경로로 빠져나가도 닫는다.

<br>

### 8. 면접·실무 체크포인트

| **질문**                                              | **핵심 답변**                                                                          |
| ----------------------------------------------------- | -------------------------------------------------------------------------------------- |
| **튜플과 상위 클래스 중 무엇으로 잡나?**              | 같은 처리가 필요한 예외를 나열하면 튜플. 상위 클래스는 하위 전체(미래 추가분 포함)를 잡으므로 의도한 범위일 때만 |
| **예외 로그에 무엇을 남기나?**                        | `logging.exception()`(또는 `exc_info=True`)로 트레이스백까지. 메시지만으로는 발생 위치를 알 수 없음 |
| **예외를 제어 흐름으로 써도 되나?**                   | EAFP는 관용구지만 실제로 잡는 비용이 크고 평범한 분기를 예외로 쓰면 읽기 어려움. 실패가 드물 때 쓴다 |
| **여러 자원을 `with`로 열다 두 번째가 실패하면?**     | 첫 번째만 닫힌다. 중첩 `with`와 같아 열린 것만 역순으로 해제. 개수가 동적이면 `ExitStack`  |
| **`@contextmanager` 주의점은?**                       | `yield`를 `try`로 감싸야 예외 시에도 정리됨. 예외를 잡았다면 재전파                       |
| **`__del__`로 자원을 닫으면 안 되는 이유는?**          | 호출 시점이 보장되지 않음(unit02 참고). 해제는 항상 컨텍스트 매니저로                     |
