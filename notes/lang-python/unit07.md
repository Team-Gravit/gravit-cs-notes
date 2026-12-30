## 타입 힌트

**타입 힌트(Type Hint)**는 함수 인자·반환값·변수에 기대하는 타입을 **주석처럼 표기**하는 문법(PEP 484)이다. 파이썬은 여전히 동적 타이핑 언어라 인터프리터는 힌트를 검사하지 않는다. 대신 mypy·pyright 같은 **정적 검사기**와 IDE가 실행 전에 타입 오류를 잡아 주고, 코드가 곧 문서가 된다. 힌트가 "왜" 런타임에 강제되지 않는지, "어떤 도구로" 검증하는지를 구분해 설명할 수 있어야 한다.

<br>

### 1. 동적 타이핑과 점진적 타이핑

파이썬은 변수가 아니라 **객체가 타입을 가지며**, 같은 변수에 다른 타입을 담을 수 있다. 타입 힌트는 이 자유를 없애지 않고 **원하는 곳에만 점진적으로(Gradual Typing)** 정적 검사를 더한다. 정적 타이핑(Java 등)은 컴파일 시 타입이 확정되고 오류는 컴파일 오류로 발견된다. 파이썬은 힌트가 없어도 코드가 정상 실행된다.

| **구분**           | **힌트 없음 (동적)**        | **힌트 있음 (점진적)**                |
| ------------------ | --------------------------- | ------------------------------------- |
| **타입 확정 시점** | 실행 시 (객체가 타입 보유)  | 검사기 실행 시 (힌트 있는 부분만)     |
| **오류 발견**      | 실행 중 `TypeError`·`AttributeError` 등 | **실행 전** 검사기 리포트             |
| **강제 여부**      | 없음                        | **강제 아님** (실행은 그대로)         |

힌트가 없는 부분은 검사기가 "정적으로 알 수 없는 타입"으로 본다. 점진적 타이핑은 이 자리를 **`Any`**로 채운다. `Any`는 모든 타입과 호환되어, `Any`일 수 있는 표현식에는 검사기가 오류를 내지 않는다(typing 명세). 그래서 일부만 힌트를 붙여도 나머지 코드가 깨지지 않는다.

```python
def add(a: int, b: int) -> int:
    return a + b

print(add("안", "녕"))       # "안녕" — 오류 없이 실행된다
print(add.__annotations__)   # {'a': <class 'int'>, 'b': <class 'int'>, 'return': <class 'int'>}

def find_user(uid: int) -> str | None: ...
find_user(1).upper()         # None이면 운영 중 AttributeError. 검사기는 실행 전에 지적
```

<br>

### 2. 런타임에 강제되지 않는 이유

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-python/unit07/hint-two-readers.png" width="100%">

같은 소스를 **인터프리터는 저장만, 검사기는 읽고 검사**한다는 점을 보자. 정적 검사기는 코드를 실행하지 않으므로 배포물에 영향을 주지 않는다. 강제하지 않는 이유는 네 가지다.

| **이유**       | **설명**                                                                       |
| -------------- | ------------------------------------------------------------------------------ |
| **성능**       | 모든 호출에 `isinstance` 검사를 넣으면 비용이 큼                               |
| **표현 한계**  | 덕 타이핑(unit06 참고)·제네릭·`Protocol`은 런타임에 검사할 수 없는 타입이 많음 |
| **하위 호환**  | 힌트를 추가해도 동작이 바뀌지 않아야 점진적 도입이 가능                        |
| **역할 분리**  | 힌트는 도구를 위한 메타데이터, 검증은 검사기·라이브러리의 몫                   |

> ⚠️ 흔한 오해: "힌트를 쓰면 잘못된 타입이 들어올 때 예외가 난다." 실제로는 `__annotations__`에 저장될 뿐 호출 경로에 관여하지 않아 위 `add("안", "녕")`도 그대로 실행된다. 런타임에 막으려면 pydantic 같은 검증 도구(§8)를 따로 써야 한다.

> 💡 "강제되지 않는데 왜 쓰나요?"에는 세 가지로 답한다. ① **실행 전** 오류 발견(CI에서 검사기 실행), ② IDE 자동완성·리팩터링 정확도, ③ 함수 시그니처가 곧 문서. 팀 규모가 커질수록 가치가 커진다.

<br>

### 3. 핵심 typing 문법

내장 컬렉션을 직접 제네릭으로 쓰는 `list[int]`는 3.9(PEP 585), `X | Y` 유니온은 3.10(PEP 604)부터 가능하다. `typing.List`와 `Optional`은 하위 호환용이다. `typing.List`는 문서에 "Deprecated alias"로 표시돼 있다. 인터프리터가 경고를 내지 않고 당장 제거 계획도 없지만, 굳이 `import`할 이유가 없다. 호출 가능 객체는 `collections.abc.Callable`을 쓴다.

```python
from collections.abc import Callable, Sequence

def mean(values: Sequence[float]) -> float:
    return sum(values) / len(values)

def find(name: str) -> str | None:      # Optional[str]과 동일
    return None

handler: Callable[[int, str], bool]     # (int, str) -> bool 함수 타입
```

<br>

### 3-1. 제네릭·TypeVar와 3.12 새 문법

```python
from typing import TypeVar

T = TypeVar("T")
def first_old(xs: list[T]) -> T:        # 3.11 이하 방식
    return xs[0]

def first[T](xs: list[T]) -> T:         # 3.12+ (PEP 695), TypeVar 선언 불필요
    return xs[0]

class Stack[T]: ...                     # 제네릭 클래스도 같은 문법

type Json = dict[str, Json] | list[Json] | str | int | float | bool | None
```

`type` 문의 값은 별칭을 만들 때가 아니라 `__value__`에 접근할 때 평가된다. 그래서 아직 정의되지 않은 이름(자기 자신 포함)을 문자열 따옴표 없이 참조할 수 있다.

<br>

### 4. Any·object·Union 선택 기준

| **타입**        | **의미**                      | **검사기 동작**                                    |
| --------------- | ----------------------------- | -------------------------------------------------- |
| **`Any`**       | 동적 타입 (검사 끔)           | 모든 연산 허용, 어디에든 대입 가능                 |
| **`object`**    | 모든 타입의 상위 타입         | 좁히기 전에는 `object`의 메서드만 허용             |
| **`int \| str`** | 가능한 타입이 정해진 집합     | 각 타입에 공통인 연산만 허용, 분기로 좁히면 전부 허용 |

typing 문서는 "`object`는 값이 어떤 타입이든 **타입 안전하게** 표현할 때, `Any`는 값이 동적 타입임을 표현할 때" 쓰라고 구분한다. 모든 타입이 `object`의 하위 타입이지만 그 반대는 아니므로, `object` 값을 `int` 자리에 넣으면 거부된다. `Any`는 양쪽 모두 호환되어 거부되지 않는다.

```python
from typing import Any

def hash_a(item: object) -> int:
    item.magic()               # 검사기 오류: object에 magic이 없음
    return 0

def hash_b(item: Any) -> int:
    item.magic()               # 통과 (오타 item.magik()도 통과)
    return 0

def parse_port(raw: object) -> int:    # 외부 JSON·알 수 없는 입력
    if isinstance(raw, int):
        return raw
    if isinstance(raw, str) and raw.isdigit():
        return int(raw)             # 여기서만 str 메서드 허용
    raise ValueError(raw)
```

선택 기준은 위에서 아래로 내려가며 처음 맞는 것을 쓴다.

1. 가능한 타입이 몇 가지로 **닫혀 있다** → `Union`. `match`와 `assert_never`(§7)로 분기 누락까지 검사됨
2. 아무 타입이나 받되 쓰기 전에 **직접 확인**한다 → `object` (외부 JSON, 역직렬화 결과, 로깅 인자)
3. 타입을 표현할 수 없는 동적 코드·타입 정보 없는 라이브러리 경계 → `Any`. 범위를 좁히고 `cast()`나 `isinstance`로 빨리 구체 타입으로 바꾼다

`Any`를 남발하면 오류가 조용히 사라진다. 속성 오타·잘못된 인자가 통과하고, IDE도 어떤 속성이 있는지 몰라 자동완성이 줄어든다. 힌트를 붙였다는 겉모습만 남고 검사는 꺼진 셈이다. `object`는 같은 자리에서 검사가 유지되므로 더 안전하다.

<br>

### 5. 입력은 넓게, 출력은 좁게 — 공변과 불변

함수 **파라미터**는 추상 타입(`Sequence`, `Iterable`, `Mapping`)으로, **반환**은 구체 타입(`list`, `dict`)으로 쓴다.

| **자리**   | **선택**                 | **이유**                                                          |
| ---------- | ------------------------ | ----------------------------------------------------------------- |
| **파라미터** | `Sequence`·`Iterable`    | 호출자가 `list`·`tuple`·제너레이터 등 무엇이든 넘길 수 있음       |
| **반환**   | `list`·`dict`            | 호출자가 `append`·`sort` 같은 고유 메서드를 바로 쓸 수 있음       |

`list[int]` 파라미터는 `tuple`을 넘기면 거부되지만 `Sequence[int]`는 받는다. 반대로 반환을 `Sequence`로 선언하면 호출자는 `append`를 쓸 수 없다. 이 선택에는 **변성(variance)** 규칙이 깔려 있다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-python/unit07/list-invariance.png" width="100%">

②에서 **쓰기**가 일어나는 점을 보자. 함수가 `list[Animal]`을 받는다고 믿고 `Cat`을 넣으면, 밖의 `list[Dog]`가 깨진다. 이를 막으려고 `list`는 **불변(invariant)**이다. `list[Dog]`는 `list[Animal]` 자리에 들어갈 수 없다. 반면 `Sequence`는 읽기만 가능해 같은 사고가 일어날 수 없으므로 **공변(covariant)**이고, `Sequence[Dog]`를 `Sequence[Animal]` 자리에 넘길 수 있다(mypy 문서: 대부분의 불변 컨테이너는 공변).

```python
def count_legs(animals: Sequence[Animal]) -> int:   # 읽기만 하므로 list[Dog]도 통과
    return sum(a.legs for a in animals)
```

<br>

### 6. 구조적 타이핑 — Protocol과 TypedDict

상속 없이 **"이 메서드가 있으면 이 타입"**으로 인정하는 것이 `Protocol`이다. 덕 타이핑을 검사기가 이해하게 만든 것으로, `abc`(명목적 타이핑)와 대비된다.

```python
from typing import Literal, NotRequired, Protocol, TypedDict

class SupportsClose(Protocol):
    def close(self) -> None: ...

def shutdown(resource: SupportsClose) -> None:    # 파일·소켓·DB 커넥션 모두 통과
    resource.close()

class UserDict(TypedDict):                         # 딕셔너리 키·값 타입 명세
    id: int
    name: str
    email: NotRequired[str]                        # 선택 키 (3.11+)

Mode = Literal["r", "w", "a"]                      # 허용 값 집합
```

| **도구**        | **검사 방식**     | **런타임 영향**                          |
| --------------- | ----------------- | ---------------------------------------- |
| **`abc.ABC`**   | 명목적 (상속)     | 추상 메서드가 남으면 인스턴스화 차단, `isinstance` 가능 |
| **`Protocol`**  | **구조적** (형태) | 없음 (`runtime_checkable` 시 `isinstance`) |
| **`TypedDict`** | 구조적 (키)       | 없음 — 그냥 `dict`                       |
| **`dataclass`** | 명목적            | 클래스 생성                              |

`ABC`는 내부 클래스 계층에 계약을 강제할 때, `Protocol`은 외부 라이브러리 객체를 받는 인터페이스에, `TypedDict`는 JSON·API 응답 형태에, `dataclass`는 자체 데이터 모델에 적합하다.

`dict[str, Any]` 대신 `TypedDict`를 쓰면 검사기가 키와 값을 알게 된다.

| **상황**                | **`dict[str, Any]`** | **`TypedDict`**        |
| ----------------------- | -------------------- | ---------------------- |
| `user["emial"]` 키 오타 | 통과                 | 검사기 오류            |
| `user["id"]`의 타입     | `Any`                | `int`                  |
| 자동완성                | 키·값 모름           | 키 목록 제안           |

런타임에서는 둘 다 같은 `dict`다. `TypedDict`의 키·값 타입은 **런타임에 검사되지 않고** 검사기만 강제한다(typing 문서). 3.13의 `ReadOnly`도 마찬가지로 런타임 검사가 없다. 실제 데이터를 검증하려면 pydantic이 필요하다.

<br>

### 7. 타입 좁히기와 검사기의 흐름 분석

정적 검사기는 `isinstance`·`is None`·`assert`·`match` 같은 조건문을 따라가며 **분기 안에서 타입을 좁힌다(Narrowing)**. §1의 `find_user(1).upper()` 오류도 이렇게 고친다.

```python
from typing import Literal, TypeGuard, TypeIs, assert_never

name = find_user(1)
name.upper()                   # 검사기 오류: None에는 upper가 없음
if name is not None:
    name.upper()               # 통과 — 이 블록 안에서 name은 str로 좁혀짐

def is_str(x: object) -> TypeIs[str]:              # 3.13+ (PEP 742)
    return isinstance(x, str)

def is_str_list(xs: list[object]) -> TypeGuard[list[str]]:   # 3.10+
    return all(isinstance(x, str) for x in xs)

def handle(mode: Literal["r", "w"]) -> None:
    match mode:
        case "r": ...
        case "w": ...
        case _: assert_never(mode)    # Literal 값이 추가되면 누락을 잡아냄
```

사용자 정의 좁히기 함수 둘의 차이는 다음과 같다.

| **구분**      | **`TypeGuard`**                    | **`TypeIs`**                                  |
| ------------- | ---------------------------------- | --------------------------------------------- |
| **추가된 버전** | 3.10                             | 3.13                                          |
| **True일 때** | 정확히 그 타입으로 좁힘            | 기존 타입과의 교집합으로 좁힘                 |
| **False일 때** | 좁히지 않음                       | 그 타입을 제외하고 좁힘                       |
| **제약**      | 없음 (`list[object]`→`list[str]` 가능) | 좁힌 타입이 입력 타입의 하위 타입이어야 함 |

`list[object]`를 `list[str]`로 좁히는 경우는 `list`가 불변이라 하위 타입 관계가 아니므로 `TypeIs`가 아니라 `TypeGuard`를 쓴다(typing 문서가 이 예를 `TypeGuard`의 존재 이유로 든다).

> ⚠️ `Any`·`# type: ignore`는 검사를 끄는 탈출구다. 타입을 모르면 `object`로 받고 사용 시점에 좁히거나, 최소한 `cast()`로 의도를 드러낸다. `# type: ignore`에는 사유를 함께 적는 것이 관례다.

<br>

### 8. 검증 도구 — 정적 검사와 런타임 검증

| **도구**                | **종류**        | **특징**                                                                      |
| ----------------------- | --------------- | ----------------------------------------------------------------------------- |
| **mypy**                | 정적 검사기     | 가장 오래된 표준 검사기. `--strict`로 엄격도 조절, 플러그인 생태계            |
| **pyright / Pylance**   | 정적 검사기     | VS Code 기본 엔진, 빠르고 타입 추론이 강함. `basic/standard/strict` 모드      |
| **pyre, pytype**        | 정적 검사기     | Meta·Google 개발. pytype은 힌트 없는 코드도 추론하나 3.12까지만 지원하고 저장소가 보관됨 |
| **pydantic**            | **런타임 검증** | 힌트를 읽어 입력 데이터를 실제로 검사·변환. FastAPI 요청 검증의 기반          |
| **typeguard, beartype** | 런타임 검증     | 데코레이터로 호출 시 인자 타입을 검사. 테스트·경계 지점에서 사용              |

CI에서는 `mypy --strict app/`처럼 실행해 오류 시 파이프라인을 실패시킨다.

```python
from pydantic import BaseModel, ValidationError

class User(BaseModel):                  # 힌트가 곧 검증 규칙이 됨
    id: int
    name: str
    email: str | None = None

print(User(id="42", name="철수"))       # id='42' → 42 강제 변환 (기본 lax 모드)
try:
    User(id="abc", name="철수")
except ValidationError as e:
    print(e.errors()[0]["msg"])         # 런타임에 실제로 검사됨
```

> 💡 pydantic은 기본(lax) 모드에서 `"42"` → `42`처럼 **타입을 강제 변환**하고, `strict=True`면 정확히 일치하는 타입만 허용한다. 정적 검사기는 변환을 전혀 하지 않는다. "검사(check)"와 "검증·변환(validate)"은 다른 개념이다.

외부 입력(HTTP 요청, 파일, 환경 변수)은 경계에서 pydantic 등으로 검증하고, 내부 호출은 정적 검사기에 맡기는 것이 성능·안전의 균형점이다. 검사기는 `.pyi` 스텁과 `py.typed` 마커로 서드파티 타입 정보를 읽고, 힌트 없는 라이브러리는 `types-*` 패키지(typeshed)를 설치한다.

<br>

### 9. 흔한 함정

- **순환 참조·미정의 클래스**: 클래스 안에서 자기 타입을 참조하면 아직 이름이 없어 `NameError`가 난다. 문자열 `"Node"`로 쓰거나 `from __future__ import annotations`(PEP 563)로 힌트를 문자열로 지연한다. **3.14부터는 PEP 649/749로 어노테이션이 필요할 때만 평가**되어 따옴표 없이 전방 참조가 된다. `__future__` import는 `annotations`가 "never mandatory"로 남아 있으며, 문서는 장기적으로 deprecated·제거될 예정이라고 안내한다
- **가변 기본값 + 힌트**: `items: list[int] = []`도 unit03의 함정 그대로다. 힌트는 이를 막지 못한다
- **`Optional` 누락**: `x: int = None`은 mypy가 0.980부터 암묵적 Optional을 기본으로 끄므로 오류다. `int | None`으로 명시한다
- **`typing.get_type_hints()`**: 문자열 힌트를 실제 객체로 해석한다. 런타임에 힌트를 읽는 라이브러리를 만들 때 `__annotations__` 대신 사용한다

<br>

### 10. 정리

- 힌트는 `__annotations__`에 저장되는 **메타데이터**다. 검증은 정적 검사기(실행 전)와 pydantic 등(입력 경계)이 나눠 맡는다
- 버전별 문법(3.9 `list[int]`, 3.10 `X | Y`, 3.12 `type` 문, 3.13 `TypeIs`)은 프로젝트 최소 버전에 맞춰 고른다
