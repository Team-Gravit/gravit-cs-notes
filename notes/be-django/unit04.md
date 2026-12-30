## 트랜잭션 관리

Django는 기본적으로 쿼리 하나하나를 즉시 커밋하는 **자동 커밋(autocommit)** 모드로 동작하며, 여러 쿼리를 하나의 작업 단위로 묶으려면 `transaction.atomic`을 명시해야 한다. 이 유닛은 `atomic` 블록의 중첩 규칙(세이브포인트), 커밋 이후에만 실행돼야 하는 작업을 위한 `on_commit` 훅, 동시 요청에서 `get_or_create`가 동작하는 방식, 요청 단위 트랜잭션 설정을 다룬다. 트랜잭션·격리 수준 자체의 개념은 database 과목 unit13·unit17을 참고할 것.

<br>

### 1. Django의 기본 동작 — 자동 커밋

- Django는 DB 연결을 **autocommit 모드**로 열기 때문에, `save()`·`update()`·`delete()`가 실행되는 즉시 각각 커밋됨
- 따라서 "재고 차감 → 주문 생성" 같은 두 쿼리를 그냥 나열하면 중간에 예외가 나도 앞의 쿼리는 이미 반영된 상태가 됨
- 여러 쿼리를 **모두 성공하거나 모두 취소**되게 하려면 `transaction.atomic`으로 묶어야 함

```python
from django.db import transaction

# 안티패턴: 두 번째 save()가 실패하면 재고만 줄어든 채로 남음
product.stock -= 1
product.save()
Order.objects.create(product=product, user=user)

# 개선: 하나의 작업 단위로 묶기
with transaction.atomic():
    product.stock -= 1
    product.save()
    Order.objects.create(product=product, user=user)   # 실패 시 재고 변경도 롤백
```

- `atomic`은 **컨텍스트 매니저**와 **데코레이터** 양쪽으로 사용 가능함
- 블록이 정상 종료되면 커밋, 예외가 빠져나가면 롤백됨. 예외는 삼키지 않고 그대로 다시 던져짐

> 💡 `select_for_update()`(비관적 잠금)는 반드시 `atomic` 블록 안에서 평가해야 한다. 자동 커밋 모드에서 평가하면 `TransactionManagementError`가 발생한다. 락은 트랜잭션이 끝날 때 해제되므로, 블록 밖에서는 행을 잠글 수 없기 때문이다.

<br>

### 2. atomic 블록 중첩과 세이브포인트

`atomic`은 중첩할 수 있다. **가장 바깥 블록만 실제 트랜잭션(BEGIN/COMMIT)** 을 열고, 안쪽 블록은 **세이브포인트(SAVEPOINT)** 로 변환된다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-django/unit04/nested-savepoint.png" width="100%">

그림에서 빨간 줄을 보자. 안쪽 블록의 예외는 `ROLLBACK TO sp1`로 B만 취소하고, 바깥 트랜잭션은 계속 이어져 A와 C가 커밋된다. 안쪽 블록이 세이브포인트인 이유가 이것이다. 트랜잭션은 중첩해서 열 수 없으므로, "일부만 되돌리고 나머지는 계속"하려면 트랜잭션 안에 되돌아갈 지점을 찍어 둬야 한다.

```python
def place_order(user, product):
    with transaction.atomic():                  # 바깥: 진짜 트랜잭션
        order = Order.objects.create(user=user, product=product)
        try:
            with transaction.atomic():          # 안쪽: 세이브포인트
                apply_coupon(order)             # 실패해도 주문 자체는 유지
        except CouponError:
            order.note = "쿠폰 적용 실패"
            order.save()
        return order
```

| **항목**              | **바깥 atomic**                 | **안쪽 atomic (중첩)**                        |
| --------------------- | ------------------------------- | --------------------------------------------- |
| **SQL**               | `BEGIN` / `COMMIT` / `ROLLBACK` | `SAVEPOINT` / `RELEASE` / `ROLLBACK TO`       |
| **예외 발생 시**      | 전체 롤백                       | **세이브포인트까지만** 롤백, 바깥은 계속 진행 |
| **`savepoint=False`** | 의미 없음                       | 세이브포인트 생략 → 실패 시 **상위 세이브포인트(없으면 바깥 트랜잭션)까지 롤백 예정** |
| **`durable=True`**    | 정상                            | 중첩된 위치에서 사용하면 `RuntimeError`       |

- **세이브포인트의 비용**: 안쪽 `atomic`을 들어갈 때마다 `SAVEPOINT`, 나갈 때마다 `RELEASE`(또는 `ROLLBACK TO`) 문장이 DB로 추가로 나감. 수만 건을 도는 루프 안에서 건마다 `atomic`을 열면 이 왕복이 쌓이므로, 건별 격리가 정말 필요한지 따져 본다
- `atomic(savepoint=False)`는 이 비용을 아끼지만, 안쪽에서 예외가 나면 되돌아갈 지점이 없으므로 **첫 번째 상위 세이브포인트 블록(없으면 가장 바깥 트랜잭션)까지 롤백 예정 상태**가 됨. 실제 롤백은 그 블록을 빠져나갈 때 일어나고, 그 전에 예외를 잡고 쿼리를 계속하면 3절과 같은 `TransactionManagementError`가 남. 공식 문서도 세이브포인트 오버헤드가 **눈에 띌 때만** 쓰라고 안내함
- `atomic(durable=True)`(Django 3.2+)는 "이 블록이 **반드시 가장 바깥 트랜잭션**이어야 한다"를 강제함. 다른 atomic 안에서 호출되면 `RuntimeError`가 나므로, 서비스 함수의 커밋이 바깥 트랜잭션 때문에 지연되는 것을 막을 수 있음

<br>

### 3. 흔한 함정 — atomic 안에서 DB 예외 삼키기

`atomic` 블록 안에서 `IntegrityError` 같은 **DB 예외를 try/except로 잡고 계속 쿼리를 실행**하면, 다음 쿼리에서 `TransactionManagementError`가 발생한다. Django가 이 블록을 롤백 예정으로 표시하고 이후 쿼리를 막기 때문이다. PostgreSQL은 DB에서도 트랜잭션 전체가 실패 상태가 된다.

```python
# 안티패턴
with transaction.atomic():
    try:
        Tag.objects.create(name="python")      # 유니크 위반 → IntegrityError
    except IntegrityError:
        pass
    Tag.objects.get(name="python")             # TransactionManagementError!

# 개선: 실패할 수 있는 구간을 안쪽 atomic(세이브포인트)으로 격리
with transaction.atomic():
    try:
        with transaction.atomic():
            Tag.objects.create(name="python")
    except IntegrityError:
        pass                                   # 세이브포인트까지만 롤백됨
    Tag.objects.get(name="python")             # 정상 동작
```

> ⚠️ "예외를 잡았으니 괜찮다"는 생각이 가장 흔한 실수다. **DB 예외는 세이브포인트 단위로 격리**해야 하며, 그렇지 않으면 블록이 끝날 때까지 어떤 쿼리도 실행할 수 없다. `get_or_create()`가 내부에서 안쪽 atomic을 쓰는 이유도 이것이다(5절).

<br>

### 4. on_commit — 커밋 이후에만 실행할 작업

이메일 발송, 외부 API 호출, Celery 태스크 큐잉처럼 **되돌릴 수 없는 사이드이펙트**는 트랜잭션이 실제로 커밋된 뒤에 실행해야 한다. 블록 안에서 바로 실행하면 롤백되어도 이미 발송된 뒤가 된다.

```python
# 안티패턴: 커밋 전에 태스크 발행 → 워커가 아직 존재하지 않는 order_id를 조회
with transaction.atomic():
    order = Order.objects.create(...)
    send_receipt.delay(order.id)       # 롤백되면 유령 주문에 메일 발송

# 개선: 커밋된 뒤에만 실행
with transaction.atomic():
    order = Order.objects.create(...)
    transaction.on_commit(lambda: send_receipt.delay(order.id))
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-django/unit04/on-commit-outcome.png" width="100%">

- 콜백은 **가장 바깥 트랜잭션이 커밋된 직후**, 등록 순서대로 실행됨
- 안쪽 세이브포인트가 롤백되면 그 안에서 등록된 콜백은 버려짐
- 트랜잭션 밖(자동 커밋 상태)에서 호출하면 **즉시 실행**됨
- 콜백은 커밋 이후에 실행되므로 그 안의 DB 작업은 **새 트랜잭션**이며, 콜백이 실패해도 원래 커밋은 되돌릴 수 없음

> 💡 Celery 태스크 발행 시 "워커에서 `DoesNotExist`가 간헐적으로 난다"는 문제는 대부분 커밋 전에 태스크를 발행한 경우다. **워커가 DB에서 객체를 읽어야 하는 태스크는 예외 없이 `on_commit`으로 감싼다**는 팀 규칙을 두는 것이 좋다.

<br>

### 4-1. on_commit의 한계

`on_commit` 콜백은 커밋 후 메모리에서 실행되는 코드일 뿐 트랜잭션의 일부가 아니다. 콜백이 예외를 던지면 같은 트랜잭션의 뒤 콜백이 실행되지 않으므로, 실패해도 나머지를 계속 실행하려면 `on_commit(fn, robust=True)`를 쓴다. 커밋 직후 프로세스가 죽으면 콜백 목록이 메모리에서 사라지므로, 유실되면 안 되는 작업은 `on_commit`에 맡기지 않는다. 이를 보완하는 아웃박스·재시도·멱등성은 common-server unit04를 참고한다.

<br>

### 4-2. 테스트에서의 on_commit

`TestCase`는 각 테스트를 트랜잭션으로 감싸고 끝나면 롤백하므로, 커밋이 일어나지 않아 **on_commit 콜백이 실행되지 않는다**.

```python
class OrderTest(TestCase):
    def test_receipt_sent(self):
        with self.captureOnCommitCallbacks(execute=True) as callbacks:
            place_order(self.user, self.product)
        self.assertEqual(len(callbacks), 1)
```

- Django 3.2+의 `captureOnCommitCallbacks(execute=True)`로 콜백을 수집하고 커밋을 흉내 내어 즉시 실행할 수 있음
- 실제 커밋이 필요한 시나리오는 `TransactionTestCase`를 사용함 (아래 표)

| **항목**                 | **TestCase**                       | **TransactionTestCase**                  |
| ------------------------ | ---------------------------------- | ---------------------------------------- |
| **격리 방법**            | 테스트를 `atomic`으로 감싸고 롤백  | 테스트 후 **테이블을 비움(truncate)**    |
| **commit/rollback 관찰** | 불가능 (실제 커밋이 없음)          | 가능                                     |
| **속도**                 | 빠름                               | 느림 (매 테스트 후 비우기)               |

동시 요청을 스레드로 재현하는 테스트는 스레드마다 별도 DB 연결을 쓰는데 `TestCase`에서는 **미커밋 데이터를 다른 연결이 볼 수 없으므로** `TransactionTestCase`를 사용한다.

<br>

### 5. get_or_create와 동시 요청

`get_or_create()`는 "없으면 만들고 있으면 가져오는" 흐름이라 동시 요청이 겹치면 경쟁이 생긴다. Django는 **DB의 unique 제약이 충돌을 잡아 주는 것**에 기대어 이를 처리한다. 내부 동작은 이렇다.

1. `get()`으로 조회 → 있으면 `(obj, False)` 반환
2. 없으면 **안쪽 `atomic`(세이브포인트) 안에서** `create()` 시도
3. 다른 요청이 먼저 만들어 `IntegrityError`가 나면, 세이브포인트만 롤백하고 **`get()`을 한 번 더 시도**

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-django/unit04/get-or-create-race.png" width="100%">

- 그림의 ①에서 두 요청 모두 "없음"을 봤으므로 둘 다 INSERT를 시도하고, 진 쪽은 `IntegrityError`를 받는다. 이 시점에 DB에는 이미 상대가 만든 행이 있으므로 다시 `get()`하면 찾는다
- 세이브포인트로 감싸는 이유는 3절과 같다. 바깥 트랜잭션이 있어도 `IntegrityError` 뒤에 쿼리를 계속할 수 있어야 재조회가 가능하다
- 재시도에서도 못 찾으면 원래 `IntegrityError`를 그대로 던짐
- `update_or_create()`는 `atomic` 안에서 `select_for_update().get_or_create()`로 행을 먼저 잠근 뒤 값을 갱신하므로, 같은 행을 동시에 갱신하는 요청은 순서대로 대기함

| **상황**                      | **결과**                                                                       |
| ----------------------------- | ------------------------------------------------------------------------------ |
| **조회 조건에 unique 제약 있음** | 한쪽만 생성, 다른 쪽은 재조회로 같은 행을 받음                                  |
| **unique 제약 없음**          | 동시에 겹치면 **중복 행이 생길 수 있음** (이후 `get()`은 `MultipleObjectsReturned`가 날 수 있음) |

> ⚠️ 공식 문서는 `get_or_create()`가 **DB가 유일성을 강제할 때만** 원자적이라고 명시한다. 조회 조건 필드에 `unique`나 `UniqueConstraint`가 없으면 중복 행이 생길 수 있으므로, 코드에서 `get_or_create`를 쓴다면 그 조건에 맞는 제약을 먼저 모델에 선언한다.

> ⚠️ MySQL의 기본 격리 수준 REPEATABLE READ에서는 `IntegrityError` 뒤의 재조회가 스냅샷 때문에 행을 못 볼 수 있다. Django 문서는 이런 데이터 손실 가능성을 이유로 MySQL에서 기본 격리 수준을 **READ COMMITTED**로 설정한다고 밝히고 있다.

<br>

### 6. 요청 단위 트랜잭션 — ATOMIC_REQUESTS

뷰 전체를 하나의 트랜잭션으로 감싸는 설정이다. `DATABASES` 설정에서 DB별로 지정한다.

```python
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "ATOMIC_REQUESTS": True,   # 모든 뷰를 atomic으로 감쌈
    }
}
```

```python
from django.db import transaction

@transaction.non_atomic_requests      # 특정 뷰만 제외
def long_running_export(request):
    ...
```

| **항목**      | **ATOMIC_REQUESTS = True**                                         | **명시적 atomic (기본)**                    |
| ------------- | ------------------------------------------------------------------ | ------------------------------------------- |
| **적용 범위** | **뷰 함수 실행**만                                                 | 개발자가 지정한 블록만                      |
| **장점**      | 빼먹을 일이 없음, 단순한 CRUD 앱에 편리                            | 트랜잭션 범위 최소화, 락 경합 제어 용이     |
| **단점**      | 뷰가 길면 **트랜잭션·락 보유 시간 증가**, 외부 API 호출도 트랜잭션 안 | 매번 명시해야 함                            |
| **예외 처리** | 뷰가 예외를 던지면 전체 롤백 (응답은 404·403·500 등)                          | 블록 단위 롤백                              |
| **on_commit** | 뷰가 끝난 뒤 커밋 → 콜백 실행                                      | 블록 종료 시 커밋 → 콜백 실행               |

- `ATOMIC_REQUESTS`는 **미들웨어에는 적용되지 않음** — 뷰 실행만 감싸므로, 미들웨어에서 실행한 쿼리는 별도로 커밋됨. 스트리밍 응답이 뷰 반환 뒤에 실행하는 코드도 트랜잭션 밖임
- 뷰 안에서 예외를 잡아 정상 응답(예: 400)을 돌려주면 **롤백되지 않고 커밋**됨. 실패 응답이면서 데이터를 되돌리고 싶다면 `transaction.set_rollback(True)`를 호출해야 함
- DRF에서는 `APIView`가 뷰의 `APIException`을 `exception_handler`로 넘겨 응답으로 바꾸는데, 기본 핸들러가 이때 `set_rollback()`을 호출함. `ATOMIC_REQUESTS`가 켜진 DB에서 atomic 블록 안이면 롤백으로 표시되므로 **응답이 만들어져도 커밋되지 않음**. 반면 뷰에서 직접 예외를 잡아 `Response`를 만들면 핸들러를 거치지 않아 커밋됨

<br>

### 7. 트랜잭션 설계 원칙

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-django/unit04/transaction-placement.png" width="100%">

- **짧게**: 외부 API 호출·파일 업로드·긴 계산은 트랜잭션 밖으로 뺀다. 트랜잭션이 길수록 락 보유 시간과 MVCC 버전 유지 비용이 늘어남
- **경계를 서비스 계층에**: 뷰가 아니라 `place_order()` 같은 서비스 함수에 `@transaction.atomic`을 붙이면 재사용·테스트가 쉬워짐. 외부에서 다시 감싸이는 것을 막으려면 `durable=True`
- **사이드이펙트는 on_commit**: 메일·푸시·Celery·캐시 무효화는 커밋 이후. 유실되면 안 되는 작업은 `on_commit`에 맡기지 않음 (4-1절)
- **DB 예외는 세이브포인트로 격리**: 실패 가능한 삽입은 안쪽 `atomic`으로 감싸고 잡는다
- **동시 갱신 보호**: 재고·잔액처럼 경쟁이 있는 값은 `select_for_update()` 또는 `F()` 표현식으로 처리함. Django는 기본적으로 PostgreSQL과 MySQL 모두 `READ COMMITTED`로 동작하므로(`OPTIONS`의 `isolation_level`로 변경 가능), 같은 트랜잭션에서 읽은 값이 그 사이 바뀔 수 있다는 전제로 설계한다

<br>

### 8. 면접·실무 체크포인트

| **질문**                                              | **핵심 답변**                                                                                      |
| ----------------------------------------------------- | -------------------------------------------------------------------------------------------------- |
| **Django의 기본 트랜잭션 모드는?**                    | **autocommit**. 쿼리마다 즉시 커밋되므로 원자성이 필요하면 `atomic`으로 묶어야 함                   |
| **atomic을 중첩하면?**                                | 바깥만 진짜 트랜잭션, 안쪽은 **세이브포인트**. 일부만 되돌리려면 되돌아갈 지점이 필요하기 때문       |
| **atomic 안에서 IntegrityError를 잡으면 왜 오류가?**  | Django가 블록을 롤백 예정으로 표시해 이후 쿼리 불가 → **안쪽 atomic으로 격리** 후 잡아야 함                       |
| **on_commit은 언제 쓰나?**                            | 메일·태스크 큐·외부 API처럼 **롤백할 수 없는 작업**. 바깥 트랜잭션 커밋 직후 실행, 롤백 시 폐기       |
| **on_commit 직후 프로세스가 죽으면?**                 | 콜백은 메모리에만 있어 유실됨 → 중요한 작업은 아웃박스 등으로 보완 (common-server unit04)            |
| **get_or_create가 동시에 호출되면?**                  | unique 제약이 충돌을 잡고, 진 쪽은 `IntegrityError` 뒤 세이브포인트 롤백 → 재조회. 제약이 없으면 중복 행이 생길 수 있음 |
| **TestCase와 TransactionTestCase 차이는?**            | 롤백으로 격리(빠름, 커밋 관찰 불가) vs 테이블 비우기(느림, 실제 커밋 가능). 스레드 동시성 테스트는 후자 |
| **ATOMIC_REQUESTS의 단점은?**                         | 뷰 전체가 트랜잭션이라 **락 보유 시간 증가**, 외부 호출까지 트랜잭션 안에 들어감                    |
| **durable=True의 용도는?**                            | 해당 블록이 **최상위 트랜잭션임을 보장** — 다른 atomic 안에서 호출되면 `RuntimeError`               |
