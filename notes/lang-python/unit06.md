## 클래스와 MRO

파이썬 클래스는 **속성을 담은 딕셔너리(`__dict__`)와 부모 클래스 목록**으로 이루어진 런타임 객체다. `D(B, C)`처럼 부모가 둘이고 B·C가 모두 같은 메서드를 덮어썼다면, `D().hello()`는 어느 쪽이 실행되어야 할까? 이 답을 정하는 규칙이 **MRO(Method Resolution Order, 메서드 해석 순서)**다. 이 유닛은 속성 탐색 순서, 그 위에서 동작하는 메서드의 종류(인스턴스·클래스·정적)와 `property`, MRO와 `super()`, 그리고 `__eq__`·`__hash__` 같은 **매직 메서드(Magic/Dunder Method)**를 다룬다.

<br>

### 1. 클래스도 객체다 — 속성 탐색의 기본

```python
class Dog:
    species = "개"                  # 클래스 속성 (모든 인스턴스가 공유)

    def __init__(self, name):
        self.name = name            # 인스턴스 속성 (인스턴스 __dict__)

    def bark(self):
        return f"{self.name}: 멍"

d = Dog("바둑이")
print(d.__dict__)                   # {'name': '바둑이'}
print(Dog.__dict__["bark"])         # 함수 객체 — 메서드는 클래스에만 있음
print(type(Dog))                    # <class 'type'> — 클래스는 type의 인스턴스
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-python/unit06/attr-lookup.png" width="100%">

그림에서 **③에서 멈춘다**는 점을 보자. `bark`는 인스턴스 `__dict__`에 없고 클래스에서 발견되며, 이때 파이썬이 함수의 `__get__`을 호출해 `self`가 묶인 **바운드 메서드**가 된다. `d.bark()`가 `Dog.bark(d)`와 같은 이유다. 우선순위(①이 ②보다 앞)는 [공식 Descriptor HowTo](https://docs.python.org/3/howto/descriptor.html)가 "데이터 디스크립터 → 인스턴스 변수 → 비데이터 디스크립터 → 클래스 변수 → `__getattr__`"로 정의한다.

> ⚠️ **가변 클래스 속성 공유 함정**: `class A: items = []`처럼 클래스 속성에 리스트를 두고 `self.items.append()`하면 모든 인스턴스가 하나의 리스트를 공유한다. 인스턴스별 상태는 반드시 `__init__`에서 `self.items = []`로 만든다(unit03 참고).

<br>

### 2. 디스크립터와 메서드의 종류

### 2-1. 디스크립터 프로토콜

클래스에 놓인 객체가 `__get__`·`__set__`·`__delete__` 중 일부를 구현하면 **디스크립터**다. 어떤 메서드를 구현했느냐에 따라 ①·②·③ 우선순위가 갈린다.

| **종류**               | **구현한 메서드**               | **대표 예**                               |
| ---------------------- | ------------------------------- | ----------------------------------------- |
| **비데이터 디스크립터** | `__get__`만                     | 함수(메서드), `staticmethod`, `classmethod` |
| **데이터 디스크립터**   | `__set__` 또는 `__delete__` 포함 | `property`, `__slots__`의 슬롯            |

- 함수 객체가 `__get__`을 가지고 있으므로 `Dog.__dict__["bark"]`는 그냥 함수지만, `d.bark`는 인스턴스 접근 시 `__get__(d, Dog)`이 불려 바운드 메서드가 된다. 클래스를 통한 접근(`Dog.bark`)은 함수를 그대로 돌려준다
- 비데이터 디스크립터는 **인스턴스 `__dict__`가 이긴다**. `d.bark = 1`을 하면 인스턴스 `__dict__`의 값이 메서드를 가린다
- 데이터 디스크립터는 **인스턴스 `__dict__`보다 앞선다**. 그래서 `property`가 있는 이름에는 `__dict__`에 같은 이름을 넣어도 읽기·쓰기가 항상 디스크립터를 통한다

### 2-2. 인스턴스 메서드·`@classmethod`·`@staticmethod`

세 종류는 모두 `__get__`이 **무엇을 묶어 돌려주느냐**만 다르다.

| **종류**         | **첫 인자**        | **쓰는 상황**                               |
| ---------------- | ------------------ | ------------------------------------------- |
| **인스턴스 메서드** | `self` (인스턴스)  | 인스턴스 상태를 읽고 쓸 때                   |
| **`@classmethod`** | `cls` (호출한 클래스) | 클래스 단위 상태, **대안 생성자**             |
| **`@staticmethod`** | 없음 (함수 그대로) | 인스턴스·클래스 상태를 쓰지 않는 보조 함수    |

`classmethod`는 `__get__`에서 `type(d)` 또는 호출한 클래스를 묶는다. 그래서 서브클래스에서 호출하면 `cls`가 **서브클래스**가 된다.

```python
class Money:
    def __init__(self, won):
        self.won = won

    @classmethod
    def from_str(cls, text):           # "1,000원" → Money
        return cls(int(text.rstrip("원").replace(",", "")))

class Dollar(Money):
    pass

print(type(Dollar.from_str("1,000원")).__name__)  # Dollar
```

- 파이썬에는 `__init__` 오버로딩이 없다. 같은 이름으로 `def __init__`을 두 번 쓰면 뒤의 것이 앞의 것을 덮어쓴다. 입력 형태가 여러 가지면 `from_str`·`from_dict`처럼 **이름 있는 대안 생성자**를 둔다
- `Money(...)`를 직접 호출하도록 쓰면 서브클래스에서도 부모 인스턴스가 나온다. `cls(...)`로 쓰면 서브클래스가 상속만으로 올바른 타입을 만든다

`@staticmethod`는 `self`·`cls`가 없는 일반 함수와 동작이 같다. 모듈 레벨 함수와의 차이는 **소속**뿐이다.

| **선택**             | **이럴 때**                                                       |
| -------------------- | ----------------------------------------------------------------- |
| **`@staticmethod`**  | 클래스의 개념에 속하고, 서브클래스가 **오버라이드**할 여지가 있을 때 |
| **모듈 레벨 함수**   | 클래스와 무관하게 재사용될 때. 가장 단순하고 기본 선택              |
| **`@classmethod`**   | 함수 안에서 `cls`(서브클래스 포함)가 필요할 때                      |

### 2-3. `@property` — 메서드를 속성처럼

`property`는 `fget`·`fset`·`fdel`을 담은 **데이터 디스크립터**다. `@x.setter`는 같은 getter를 가진 새 `property` 객체를 만들어 `x` 이름에 다시 묶는다.

```python
class Temp:
    def __init__(self, c):
        self.celsius = c            # 아래 setter를 거친다

    @property
    def celsius(self):
        return self._c

    @celsius.setter
    def celsius(self, v):
        if v < -273.15:
            raise ValueError("절대영도 미만")
        self._c = v                 # 저장은 다른 이름(_c)에
```

- 장점: `t.celsius`라는 **속성 문법을 유지**한 채 나중에 검증·계산을 넣을 수 있다. `property`가 없다면 공개 속성을 나중에 getter 메서드(`get_celsius()`)로 바꿀 때 호출하는 쪽을 모두 고쳐야 한다
- 주의: 읽기만 해도 함수가 실행되므로, 비싼 계산·I/O가 속성 접근 뒤에 숨는다. 호출 비용이 크면 메서드로 드러내거나 `cached_property`(첫 호출 결과를 인스턴스 `__dict__`에 저장)를 쓴다
- 주의: setter 안에서 같은 이름(`self.celsius = v`)에 저장하면 setter가 자기 자신을 재귀 호출한다

<br>

### 3. 상속과 MRO

### 3-1. C3 선형화

`D(B, C)`에서 B와 C가 모두 A를 상속한다면 D에서 `hello`를 부를 때 B, C, A 중 누가 먼저여야 할까? "깊이 우선, 왼쪽부터"로 세면 `D, B, A, C`가 되어 **A가 C보다 먼저** 탐색된다. C는 A를 덮어쓴 자식인데 부모 A가 먼저 이기는 모순이다. 파이썬 2.3이 이를 해결하려고 **C3 선형화(C3 Linearization)**를 도입했고, 파이썬 3은 모든 클래스에 이 규칙을 쓴다([공식 MRO 문서](https://docs.python.org/3/howto/mro.html)). 결과는 `__mro__` 튜플에 저장된다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-python/unit06/mro-diamond.png" width="100%">

C3가 지키는 두 규칙은 다음과 같다.

- **자식이 부모보다 먼저** 온다 (그림에서 A는 맨 마지막)
- **부모 목록에 적은 순서**를 보존한다 (`class D(B, C)`면 B가 C보다 먼저)

```python
class A:
    def hello(self): return "A"
class B(A):
    def hello(self): return "B"
class C(A):
    def hello(self): return "C"
class D(B, C):
    pass

print(D.__mro__)     # (D, B, C, A, object)
print(D().hello())   # "B" — MRO에서 처음 만나는 구현
```

계산은 `MRO(D) = D + merge(MRO(B), MRO(C), [B, C])`이며, 각 목록의 머리 중 **다른 목록의 꼬리에 없는 것**을 차례로 뽑는다. `[B,A,obj]`·`[C,A,obj]`·`[B,C]`에서 B를 뽑고, A는 `[C,A,obj]`의 꼬리에 있어 건너뛰어 C를 뽑은 뒤 A, object가 나온다. 두 규칙을 동시에 만족하는 순서가 없으면(예: `A(X, Y)`와 `B(Y, X)`를 함께 상속하는 `C(A, B)`) 클래스 정의 시점에 `TypeError: Cannot create a consistent MRO`가 발생한다.

### 3-2. super()는 "부모"가 아니라 "MRO의 다음"

`super()`는 현재 클래스의 부모를 부르는 것이 아니라 **인스턴스의 MRO에서 현재 클래스 다음 위치**에 위임한다. 이 덕분에 다중 상속에서도 각 클래스의 메서드가 **정확히 한 번씩** 호출되는 협력적 호출 체인이 만들어진다.

```python
class A:
    def __init__(self):
        print("A"); super().__init__()
class B(A):
    def __init__(self):
        print("B"); super().__init__()
class C(A):
    def __init__(self):
        print("C"); super().__init__()
class D(B, C):
    def __init__(self):
        print("D"); super().__init__()

D()        # D → B → C → A  (B의 super()가 A가 아닌 C를 가리킴)
```

| **호출 방식**                    | **동작**                     | **문제점**                                       |
| -------------------------------- | ---------------------------- | ------------------------------------------------ |
| **`A.__init__(self)` 직접 호출** | 특정 클래스를 고정해서 호출  | 다이아몬드에서 A가 **두 번 호출**되거나 C가 누락됨 |
| **`super().__init__()`**         | MRO의 **다음 클래스**에 위임 | 모든 클래스가 협력해야 하며 시그니처를 맞춰야 함   |

> ⚠️ 협력적 다중 상속에서는 모든 클래스의 메서드가 `super()`를 호출하고 **자신이 쓸 인자만 꺼내고 나머지 `**kwargs`를 넘겨야** 체인이 끊기지 않는다. 남은 인자가 마지막 `object.__init__`까지 가면 `TypeError`가 난다. 믹스인(Mixin) 클래스를 만들 때 `super().__init__(**kwargs)`를 빼먹으면 뒤쪽 클래스의 초기화가 통째로 사라진다.

<br>

### 4. 매직 메서드 — 객체를 언어 문법에 연결하기

`__이름__` 형태의 메서드는 파이썬이 **특정 문법·내장 함수를 만났을 때 자동으로 호출**한다. 직접 호출하지 않고 `len(obj)`, `a + b`처럼 사용하는 것이 관례다.

| **분류**          | **매직 메서드**                                      | **트리거 문법**                           |
| ----------------- | ---------------------------------------------------- | ----------------------------------------- |
| **생성·소멸**     | `__new__`, `__init__`, `__del__`                     | `Cls()`, 객체가 회수될 때(`__del__`)      |
| **표현**          | `__repr__`, `__str__`, `__format__`                  | `repr()`, `print()`, f-string             |
| **비교·해시**     | `__eq__`, `__lt__`, `__hash__`                       | `==`, `<`, `dict` 키·`set` 원소           |
| **컨테이너**      | `__len__`, `__getitem__`, `__contains__`, `__iter__` | `len()`, `obj[i]`, `in`, `for`(unit04 참고) |
| **진리값**        | `__bool__`, `__len__`                                | `if obj:`, `bool(obj)`                    |
| **산술**          | `__add__`, `__radd__`, `__iadd__`                    | `a + b`, `b + a`, `a += b`                |
| **호출·컨텍스트** | `__call__`, `__enter__`, `__exit__`                  | `obj()`, `with`(unit08 참고)              |
| **속성 접근**     | `__getattr__`, `__getattribute__`, `__setattr__`     | 없는 속성, 모든 속성 접근, 속성 대입      |

```python
from functools import total_ordering

@total_ordering         # __lt__ 등 하나 + __eq__ 로 나머지 비교 생성
class Money:
    def __init__(self, won):
        self.won = won

    def __repr__(self):              # 개발자용, 재현 가능한 표현
        return f"Money({self.won})"

    def __str__(self):               # 사용자용, print()에서 사용
        return f"{self.won:,}원"

    def __eq__(self, other):
        if not isinstance(other, Money):
            return NotImplemented    # 파이썬이 반대쪽 __eq__를 시도
        return self.won == other.won

    def __hash__(self):              # __eq__ 정의 시 None이 되므로 함께 정의
        return hash(self.won)

    def __lt__(self, other):
        return self.won < other.won

a, b = Money(1000), Money(2000)
print(a < b, sorted([b, a]))          # True [Money(1000), Money(2000)]
print({a, Money(1000)})               # {Money(1000)} — 중복 제거
```

진리값 판정은 `__bool__`이 먼저다. `__bool__`을 정의하지 않으면 `__len__`을 쓰고(0이면 False), 그것도 없으면 인스턴스는 항상 True다([데이터 모델 문서](https://docs.python.org/3/reference/datamodel.html#object.__bool__)). 그래서 `__len__`만 있는 컨테이너 클래스는 비었을 때 자동으로 False가 된다.

`__repr__`는 개발자용 재현 가능한 표현이며 리스트 같은 컨테이너를 출력할 때도 원소에 `__repr__`가 쓰인다(위 `sorted` 출력). `__str__`은 `print()`·f-string에 쓰이고, 정의하지 않으면 `__repr__`로 대체된다. 그래서 `__repr__`만 제대로 만들어 두어도 대부분 충분하다.

`__eq__`만 재정의하면 `__hash__`가 암묵적으로 `None`이 되어 `set`·`dict` 키로 쓸 수 없다. 반대로 `__eq__`가 같다고 판단한 두 객체는 반드시 같은 해시를 반환해야 하며, 어기면 `set`에 같은 값이 두 번 들어간다. `@dataclass`는 이 규칙을 `eq`·`frozen` 조합으로 자동 처리한다.

| **`@dataclass` 옵션**        | **`__hash__`**                              |
| ---------------------------- | ------------------------------------------- |
| **`eq=True, frozen=True`**   | 자동 생성                                   |
| **`eq=True, frozen=False`**  | `None` (해시 불가)                          |
| **`unsafe_hash=True`**       | 강제로 생성 (객체가 변할 수 있어도 만든다)   |

> ⚠️ 해시에 쓰는 필드는 불변으로 두어야 한다. 가변 객체의 해시가 바뀌면 해시 테이블에서 조회가 깨진다(unit03 참고).

<br>

### 5. `__new__` vs `__init__`, `__slots__`

| **항목**    | **`__new__`**                                | **`__init__`**                  |
| ----------- | -------------------------------------------- | ------------------------------- |
| **역할**    | 인스턴스를 **생성**해 반환 (정적 메서드)      | 이미 생성된 인스턴스를 **초기화** |
| **첫 인자** | `cls`                                        | `self`                          |
| **반환**    | 새 인스턴스 (다른 타입도 가능)                | 반드시 `None`                   |

`__new__`가 `cls`의 인스턴스를 돌려줘야만 `__init__`이 호출된다. 그래서 값이 **생성 시점에 고정되는 불변 타입**(`int`, `tuple`, `str`)은 `__new__`에서 값을 정해야 한다. `__init__`이 실행될 때는 이미 객체가 만들어진 뒤라 값을 바꿀 수 없기 때문이다. **싱글턴**도 `__new__`가 새 객체를 만들지, 이미 있는 객체를 돌려줄지 결정할 수 있어서 가능하다.

```python
class Point:
    __slots__ = ("x", "y")           # 인스턴스 __dict__ 없이 고정 슬롯에 저장

    def __init__(self, x, y):
        self.x, self.y = x, y

p = Point(1, 2)
p.z = 3                              # AttributeError — 선언 안 된 속성
```

- `__slots__`는 인스턴스마다 `__dict__`를 만들지 않고, 선언한 이름마다 클래스에 디스크립터(슬롯)를 만든다. 공식 문서는 `__dict__` 대비 절약되는 공간이 "significant"할 수 있고 속성 조회도 빨라질 수 있다고 쓴다(unit02 참고)
- `__dict__`가 없으니 **선언하지 않은 이름은 대입할 수 없다**. 그래서 `p.zz = 3`처럼 속성 이름을 잘못 쓴 대입이 조용히 새 속성을 만들지 않고 `AttributeError`로 바로 드러나, 속성 오타를 조기에 잡아준다. 같은 이유로 `cached_property`는 결과를 저장할 `__dict__`가 없어 쓸 수 없다([functools 문서](https://docs.python.org/3/library/functools.html))
- **부모 중 하나라도 `__slots__`가 없으면** 그 클래스에서 `__dict__`와 `__weakref__`가 다시 생긴다. 그래서 상속 계층 전체가 슬롯을 선언해야 메모리 절감 효과가 있다

<br>

### 6. 추상 클래스와 덕 타이핑

파이썬은 **덕 타이핑(Duck Typing)** — "오리처럼 걷고 꽥꽥거리면 오리" — 을 기본으로 하므로 인터페이스 상속 없이도 `__len__`을 구현한 객체는 어디서나 `len()`을 쓸 수 있다. 명시적 계약이 필요하면 `abc` 모듈을 사용한다.

```python
from abc import ABC, abstractmethod

class Storage(ABC):
    @abstractmethod
    def save(self, key, value): ...

    @abstractmethod
    def load(self, key): ...

class MemoryStorage(Storage):
    def __init__(self): self._d = {}
    def save(self, key, value): self._d[key] = value
    def load(self, key): return self._d[key]

Storage()            # TypeError — 추상 메서드가 남아 있어 인스턴스화 불가
MemoryStorage()      # 정상
```

- 상속 없이 "구조"만으로 계약을 검사하려면 `typing.Protocol`을 사용함(unit07 참고)
- `isinstance(obj, collections.abc.Iterable)`처럼 표준 ABC는 `__iter__` 존재만으로 가상 서브클래스로 인정함

<br>

### 7. 면접·실무 체크포인트

| **질문**                                      | **핵심 답변**                                                                           |
| --------------------------------------------- | --------------------------------------------------------------------------------------- |
| **MRO란?**                                    | 속성 탐색 순서. C3 선형화로 계산되며 `Cls.__mro__`·`Cls.mro()`로 확인                    |
| **`super()`는 부모를 부르나?**                | 아니다. **MRO의 다음 클래스**에 위임하므로 각 클래스가 한 번씩 호출됨                    |
| **세 메서드의 차이는?**                       | `self`가 묶임 / `cls`가 묶임 / 안 묶임. 모두 `__get__` 변환 차이                         |
| **`__repr__`와 `__str__` 차이는?**            | 개발자용 재현 표현(컨테이너 안에서도 사용) vs 사용자용 표현. `__str__`이 없으면 `__repr__`로 대체 |
| **`__eq__` 정의 시 주의점은?**                | `__hash__`가 `None`이 되므로 함께 정의, 해시 필드는 불변으로                              |
| **`__slots__`의 장단점은?**                   | 메모리 절감·속성 오타 조기 발견 vs 동적 속성·`cached_property` 불가, 상속 계층 전체에 선언 필요              |
