## 시그널과 암묵적 결합

Django **시그널(Signal)** 은 발신자(sender)가 "어떤 일이 일어났다"를 알리면 미리 등록된 **수신자(receiver)** 함수가 실행되는 옵저버(Observer) 패턴 구현체다. 앱 간 결합을 줄이려는 의도로 만들어졌지만, 실무에서는 **호출 흐름이 코드에 드러나지 않는 암묵적 결합**을 만들어 사이드이펙트 추적을 어렵게 한다. 이 유닛은 시그널의 동작 원리, 내장 시그널별 동작 차이, 사용을 지양해야 하는 근거와 대안을 다룬다.

<br>

### 1. 시그널의 동작 원리

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-django/unit08/save-signal-timeline.png" width="100%">

그림에서 볼 점은 **수신자가 모두 끝나야 `save()`가 반환된다**는 것이다. `Signal.send()`는 수신자 목록을 순회하며 함수를 차례로 호출할 뿐이라, 메시지 큐처럼 나중에 별도 프로세스에서 처리되지 않는다. 수신자는 **등록된 순서대로** 한 번에 하나씩 호출된다. 그래서 "시그널로 빼면 응답이 빨라진다"는 기대는 성립하지 않는다.

```python
# orders/signals.py
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Order


@receiver(post_save, sender=Order, dispatch_uid="orders.notify_on_create")
def notify_on_create(sender, instance, created, raw, **kwargs):
    if raw or not created:
        return
    send_order_notification(instance.id)


# orders/apps.py — 수신자 등록은 AppConfig.ready()에서
class OrdersConfig(AppConfig):
    name = "orders"

    def ready(self):
        from . import signals  # noqa: F401  (임포트 자체가 등록)
```

| **내장 시그널**                        | **발생 시점**                    | **주요 인자**                                 |
| -------------------------------------- | -------------------------------- | --------------------------------------------- |
| **pre_save / post_save**               | `Model.save()` 시작·끝           | `instance`, `created`, `raw`, `update_fields` |
| **pre_delete / post_delete**           | `delete()` 시작·끝 (객체마다)    | `instance`                                    |
| **m2m_changed**                        | 다대다 관계 변경                 | `action`, `pk_set`, `reverse`                 |
| **pre_migrate / post_migrate**         | `migrate` 전후                   | 초기 데이터·권한 생성 등                      |
| **user_logged_in / user_logged_out**   | `login()`·`logout()` 호출 시     | `request`, `user`                             |

### 1-1. 수신자 등록과 sender

| **상황**                          | **결과**                                                                         |
| --------------------------------- | -------------------------------------------------------------------------------- |
| `sender=Order` 지정               | `Order` 인스턴스를 저장할 때만 호출됨                                            |
| `sender` 생략                     | **모든 모델**의 `save()`마다 호출됨 → 엉뚱한 모델에 반응하고 호출 비용도 전체에 붙음 |
| `dispatch_uid` 없이 중복 임포트   | 같은 모듈이 서로 다른 경로로 임포트되면 등록 코드가 다시 실행되어 수신자가 **중복 등록**됨 (같은 경로는 모듈 캐시 덕분에 한 번만 실행)|
| `dispatch_uid` 지정               | 같은 값으로는 **한 번만** 연결됨                                                 |

`post_save`는 `save()`가 INSERT든 UPDATE든 항상 발생하므로 수신자 안에서 두 인자를 확인해야 한다.

| **인자**   | **왜 필요한가**                                                                                                            |
| ---------- | -------------------------------------------------------------------------------------------------------------------------- |
| `created`  | 생성에만 해야 할 일(재고 차감, 환영 메일)을 수정 때마다 되풀이하지 않기 위해                                               |
| `raw`      | `loaddata`로 fixture를 읽을 때 `True`. 이때는 **DB가 아직 일관된 상태가 아닐 수 있어** 공식 문서가 다른 레코드의 조회·수정을 하지 말라고 한다 |

`raw=True`에서 관련 객체를 조회하면 아직 로드되지 않은 행 때문에 `DoesNotExist`가 날 수 있고, 수신자가 파생 객체를 만들면 뒤이어 로드되는 fixture 행과 겹칠 수 있다. 수신자 맨 앞에서 `if raw: return`으로 건너뛰고, 파생 데이터는 fixture에 이미 담아 둔다.

### 1-2. send()와 send_robust()

| **구분**         | **수신자가 예외를 던지면**                                         | **발송 측이 받는 것**                           |
| ---------------- | ------------------------------------------------------------------ | ----------------------------------------------- |
| `send()`         | 예외가 그대로 전파됨. **나머지 수신자는 호출되지 않을 수 있음**    | 예외 (`save()` 자체가 실패, atomic이면 롤백)    |
| `send_robust()`  | `Exception`을 잡아 두고 **모든 수신자에게 알림**                   | `(receiver, response)` 목록, 실패한 항목엔 예외 인스턴스 |

내장 시그널은 모두 `send()`로 발송된다(비동기 요청 사이클의 것은 예외). 따라서 `post_save` 수신자 하나가 예외를 던지면 `save()`가 실패하고 뒤에 등록된 수신자는 실행되지 않는다.

- **`send()`를 고르는 경우**: 수신자가 업무 규칙의 일부라 하나라도 실패하면 전체가 실패해야 할 때
- **`send_robust()`를 고르는 경우**: 알림·통계처럼 수신자가 실패해도 본 작업은 성공해야 할 때. 반환 목록에서 예외를 꺼내 **반드시 로깅**해야 한다. 안 그러면 실패가 조용히 사라진다
- 수신자의 DB 예외를 `send_robust()`가 삼키면 `atomic` 안에서는 이후 쿼리가 실패한다 (unit04 참고)

> 💡 Django 5.0부터 `asend()`·`asend_robust()`와 `async def` 수신자를 지원한다(unit09 참고). 비동기 수신자는 동기 수신자와 따로 묶여 `asyncio.gather()`로 동시에 실행되므로, 등록 순서가 그대로 지켜지지 않을 수 있다.

<br>

### 2. 삭제와 다대다 변경의 시그널

### 2-1. 삭제와 CASCADE

`QuerySet.delete()`는 삭제되는 **모든 객체에 대해** `pre_delete`/`post_delete`를 발생시키며, 여기에는 CASCADE로 함께 지워지는 자식 객체도 포함된다. 부모를 지우면 자식 모델의 `post_delete` 수신자도 자식 수만큼 호출된다.

- 시그널을 보내려면 객체를 메모리로 가져와야 한다. **cascade도 수신자도 없을 때만** Django가 객체를 가져오지 않는 fast-path를 쓸 수 있다. 자식 모델에 수신자가 하나만 있어도 삭제할 객체를 모두 메모리로 가져와야 한다
- `post_delete` 시점에 인스턴스는 이미 DB에 없다. 연관 객체를 조회하는 코드는 조심한다
- 수신자에서 **파일 삭제·캐시 무효화**를 하면, 이후 바깥 트랜잭션이 롤백돼도 파일은 되돌릴 수 없다. 이런 외부 작업은 `transaction.on_commit()` 안에서 한다 (unit04 참고)

### 2-2. m2m_changed

`post.tags.add(...)`는 `Post` 테이블이 아니라 **중간(through) 테이블**을 바꾸므로, `post_save`가 아니라 `m2m_changed`가 발생한다. 그래서 `sender`는 모델이 아니라 `Post.tags.through`다.

| **action**                 | **시점**     | **pk_set**                                                   |
| -------------------------- | ------------ | ------------------------------------------------------------ |
| `pre_add` / `post_add`     | 추가 전 / 후 | 실제 추가되는 pk (이미 있는 값은 빠져 **일부만** 올 수 있음) |
| `pre_remove` / `post_remove` | 제거 전 / 후 | 제거를 **요청한** pk (실제 관계가 없던 값도 포함)            |
| `pre_clear` / `post_clear` | 전체 삭제 전 / 후 | **`None`**                                               |

```python
@receiver(m2m_changed, sender=Post.tags.through, dispatch_uid="posts.tags_changed")
def on_tags_changed(sender, instance, action, reverse, pk_set, **kwargs):
    if action != "post_add":          # 변경이 끝난 뒤에만 반응
        return
    # reverse=False: instance는 Post, reverse=True(tag.post_set.add): instance는 Tag
    refresh_tag_counts(pk_set)
```

`pre_`와 `post_`로 나뉜 이유는 **변경 전 상태가 필요한 일**(검증, 이전 값 기록)과 **변경 후 상태가 필요한 일**(집계·캐시 갱신)이 다르기 때문이다. `add()` 한 번이 `pre_add`와 `post_add`를 모두 발생시키므로, `action`을 확인하지 않으면 다음 버그가 생긴다.

- 같은 일이 **두 번 실행**된다 (카운트가 2배로 증가)
- `pre_*`에서 조회하면 **변경 전** 상태를 읽는다
- `clear()` 계열은 `pk_set`이 `None`이라 순회하면 `TypeError`가 난다

<br>

### 3. 시그널이 발생하지 않는 경우

시그널을 믿고 로직을 걸어 두면 **아래 경로에서는 실행되지 않아** 정합성이 깨진다.

| **경로**                                | **시그널**                          | **비고**                              |
| --------------------------------------- | ----------------------------------- | ------------------------------------- |
| `instance.save()`                       | pre/post_save 발생                  |                                       |
| **`QuerySet.update()`**                 | **pre/post_save 발생 안 함**        | SQL UPDATE를 직접 실행                |
| **`bulk_create()` / `bulk_update()`**   | **pre/post_save 발생 안 함**        | `save()`를 호출하지 않는 대량 경로    |
| `QuerySet.delete()`                     | pre/post_delete 발생 (cascade 포함) | cascade·수신자가 없으면 fast-path 가능 |
| **원시 SQL·DB 직접 수정**               | **모두 발생 안 함**                 | 배치·마이그레이션·외부 도구           |
| `loaddata`(fixture)                     | post_save 발생 (`raw=True`)         | 수신자에서 `raw` 확인 필요            |

재고를 `post_save`로 차감하는 설계가 어떻게 어긋나는지 값으로 따라가 보자.

```
Stock.qty = 10, 수신자: post_save(Order) → qty -= instance.qty

Order.objects.create(qty=3)                      → post_save 1회 → qty 7
Order.objects.bulk_create([qty=2, qty=2])        → post_save 0회 → qty 7   (기대 3)
Order.objects.filter(...).update(qty=5)          → post_save 0회 → qty 7   (수량 변경 미반영)
```

> ⚠️ **시그널은 모델 변경의 완전한 훅이 아니다.** 반드시 실행되어야 하는 규칙은 시그널에 둘 수 없다.

<br>

### 4. 사이드이펙트 추적이 곤란한 이유

```python
# views.py — 이 코드만 보면 "주문을 저장한다"뿐이다
order = Order.objects.create(user=user, total=total)
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-django/unit08/hidden-call-path.png" width="100%">

"주문 하나 저장했는데 응답이 2초 걸린다"는 증상의 원인(통계 API 동기 호출)이 호출부 어디에도 없다. 구체적으로 다음 문제가 생긴다.

| **문제**                 | **내용**                                                                                                                 |
| ------------------------ | ------------------------------------------------------------------------------------------------------------------------ |
| **호출 관계가 코드에 없음** | 정의로 이동해도 로직이 보이지 않고, 전체에서 `post_save` 수신자를 grep 해야 한다                                       |
| **순서가 암묵적**        | 실행 순서는 등록(임포트) 순서다. 수신자끼리 의존하면 `INSTALLED_APPS` 순서·임포트 경로가 바뀔 때 조용히 깨진다        |
| **재귀·중복 실행**       | 수신자 안의 `instance.save()`는 다시 `post_save`를 발생시킨다. 중복 등록도 있다                                         |
| **테스트가 무거움**      | `Order` 픽스처마다 알림·외부 API 수신자가 딸려 와서 `disconnect`/`mock`이 필요하다                                     |
| **성능 비용이 숨음**     | 모든 `save()`에 수신자 비용이 붙고, 관련 객체를 조회하는 수신자는 대량 저장 루프에서 N+1을 만든다                      |

트랜잭션 경계도 어긋난다. `post_save`는 "저장 완료"가 아니라 `save()` 끝에서 보내는 신호이고, 그 시점은 **INSERT/UPDATE SQL이 실행된 뒤**다. `atomic` 안이라면 바깥 트랜잭션이 아직 끝나지 않았을 수 있어 이후 롤백될 수 있다 (unit04 참고).

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-django/unit08/ghost-notification-rollback.png" width="100%">

<br>

### 5. 커스텀 시그널

`Signal()` 인스턴스를 만들고 **우리 코드가 직접 `send()`** 한다. `sender`는 필수이고, 수신자는 `**kwargs`를 받아야 한다.

```python
# orders/signals.py
from django.dispatch import Signal

order_paid = Signal()          # 도메인 이벤트: "주문이 결제됨"


# orders/services.py — 결제 처리 함수가 명시적으로 발송
def pay_order(order):
    with transaction.atomic():
        order.mark_paid()
        transaction.on_commit(lambda: order_paid.send(sender=Order, order=order))
```

| **구분**       | **내장 시그널**                              | **커스텀 시그널**                                     |
| -------------- | -------------------------------------------- | ----------------------------------------------------- |
| 발송 주체      | 프레임워크 (`save()` 끝 등)                  | 우리 코드의 `send()` 호출                             |
| 발송 시점      | 모델 저장 경로에 묶임 (`update()`는 우회)    | 서비스 함수가 정한 의미 있는 시점 (결제 완료)         |
| 표현하는 것    | "행이 저장됐다"                              | "결제가 완료됐다" 같은 도메인 이벤트                  |

커스텀 시그널은 **발송 측과 수신 측이 서로를 몰라야 하는 코드**일 때 만든다. 재사용 라이브러리가 확장 지점을 열어 줄 때가 그렇다. 공식 문서도 발송·수신이 모두 같은 프로젝트 안이라면 시그널보다 **명시적 함수 호출**을 권한다.

`save()`와의 결합은 줄지만 암묵적 결합은 그대로 남는다.

- 발송 지점에서는 **누가 수신하는지 보이지 않는다**. 수신자가 `ready()`에서 임포트되지 않았으면 `send()`는 아무 일 없이 끝난다
- 수신자는 여전히 **동기 실행**이라 지연·예외가 발송 측으로 돌아온다
- 인자(`order=`) 계약이 타입 없이 이름으로만 약속되어 있다

| **방식**                     | **수신자 실행**                      | **한계**                                                          |
| ---------------------------- | ------------------------------------ | ----------------------------------------------------------------- |
| 커스텀 시그널                | 같은 프로세스, 동기                  | 호출 관계가 숨고, 실패·지연이 발송 측으로 전파됨                  |
| 서비스 함수의 명시적 호출    | 같은 프로세스, 동기                  | 호출하는 쪽이 대상 앱을 알아야 함 (대신 의존이 코드에 보임)       |
| 메시지 큐                    | 별도 프로세스, 비동기                | 인프라 필요, 최종 일관성, 중복 소비 대비 (common-server unit06 참고) |

<br>

### 6. 대안 — 명시적 호출

**원칙**: 한 유스케이스에서 일어나는 일은 **한 함수 안에서 위에서 아래로 읽히게** 만든다.

```python
# 안티패턴: 시그널로 흩어진 사이드이펙트
@receiver(post_save, sender=Order)
def on_order_saved(sender, instance, created, **kwargs):
    if created:
        Stock.objects.filter(product=instance.product).update(qty=F("qty") - instance.qty)
        send_push.delay(instance.user_id)        # 커밋 전 발행 → 유령 알림 위험
```

```python
# 개선: 서비스 함수에 흐름을 명시
def place_order(user, product, qty) -> Order:
    with transaction.atomic():
        stock = Stock.objects.select_for_update().get(product=product)
        if stock.qty < qty:
            raise OutOfStock()
        stock.qty -= qty
        stock.save(update_fields=["qty"])
        order = Order.objects.create(user=user, product=product, qty=qty)
        transaction.on_commit(lambda: send_push.delay(user.id))   # 커밋 후 발송
    return order
```

수신자 사이에 **순서 의존**이 있다면(재고 차감 후 알림) 시그널로 풀지 말고 위처럼 서비스 함수에서 순서대로 호출한다. 시그널의 순서는 등록(임포트) 순서일 뿐이라 코드에 쓰여 있지 않다.

| **관심사**                                | **시그널 대신 권장하는 방법**                                                              |
| ----------------------------------------- | ------------------------------------------------------------------------------------------ |
| **유스케이스 흐름(재고·주문·알림)**       | **서비스 함수**에서 명시적으로 순서대로 호출                                               |
| **모델 자체의 불변식** (슬러그, 정규화)   | `save()` 오버라이드 또는 `clean()` (`update()`·`bulk_create` 경로는 여전히 우회됨)         |
| **커밋 이후 사이드이펙트**                | `transaction.on_commit()`                                                                  |
| **여러 앱이 반응해야 하는 도메인 이벤트** | 이벤트 발행 함수로 등록 목록을 한 곳에 모으거나 메시지 큐                                  |
| **파생 데이터 갱신(통계·검색 인덱스)**    | 배치·비동기 태스크로 분리                                                                  |

> 💡 "시그널을 쓰면 앱 간 결합이 줄어든다"는 주장은 **의존 방향**만 바뀌었을 뿐 결합 자체는 그대로다. 주문 앱은 알림 앱을 몰라도 되지만, 알림 앱이 주문 모델의 저장 방식에 묶이고, 그 사실을 아무도 모르게 된다. 결합은 줄이는 것보다 **보이게 하는 것**이 먼저다.

<br>

### 7. 그래도 시그널이 적절한 경우

**자신이 소유하지 않은 코드의 이벤트에 반응**해야 할 때는 시그널이 사실상 유일한 훅이다.

- `user_logged_in`처럼 **프레임워크·서드파티 앱이 발생시키는 이벤트**에 반응할 때 (마지막 로그인 IP 기록)
- 재사용 라이브러리가 사용자 프로젝트의 모델 저장에 끼어들어야 할 때 (감사 로그, 캐시 무효화)
- `post_migrate`로 초기 데이터·권한을 생성할 때

시그널을 쓰기로 했다면 다음 규칙을 지킨다.

- `dispatch_uid`를 지정하고, 수신자는 앱당 `signals.py`에 모아 `ready()`에서 등록한다
- `sender`를 지정하고, `created`·`raw`를 확인한다
- 메일·큐 발행 같은 **외부 부수효과는 `on_commit` 안에서** 한다
- 수신자가 하는 일을 짧게 유지한다. 외부 API를 동기 호출하면 모든 `save()`가 느려진다
- 시그널에 의존하는 규칙이 있다면 `update()`·`bulk_create()`를 코드 리뷰에서 막거나, 그 규칙을 서비스 함수로 옮긴다

<br>

### 8. 면접·실무 체크포인트

| **질문**                                              | **핵심 답변**                                                                                         |
| ----------------------------------------------------- | ----------------------------------------------------------------------------------------------------- |
| **시그널은 비동기인가?**                              | 아니다. `send()`는 수신자를 **동기적으로 호출**하고, 모두 끝나야 `save()`가 반환된다                  |
| **send()와 send_robust()의 차이는?**                  | `send()`는 예외를 전파해 나머지 수신자가 호출되지 않을 수 있고, `send_robust()`는 예외를 반환값에 담는다 |
| **`update()`·`bulk_create()`에서 post_save가 발생하나?** | **발생하지 않음**. 시그널은 모델 변경의 완전한 훅이 아니다                                         |
| **post_save에서 메일을 보내면 안 되는 이유?**         | `atomic` 안이면 **커밋 전**이라 롤백 시 유령 알림 → `on_commit` 사용                                  |
| **m2m_changed의 sender와 action은?**                  | sender는 **through 모델**, action은 pre/post 각각의 add·remove·clear. 구분하지 않으면 중복 실행·이전 상태 조회 |
| **부모 삭제 시 자식의 post_delete는?**                | CASCADE로 지워지는 자식에게도 발생한다. 수신자가 있으면 fast-path를 쓸 수 없다                         |
| **raw 인자는 왜 확인하나?**                           | fixture 로딩 중에는 DB가 일관되지 않을 수 있어 다른 레코드의 조회·수정을 하지 말라고 한다                                  |
| **시그널 대신 무엇을 쓰나?**                          | **서비스 함수의 명시적 호출**, `save()` 오버라이드, `on_commit`, 명시적 이벤트 발행                   |
| **그래도 시그널이 맞는 경우는?**                      | **소유하지 않은 코드**(프레임워크·서드파티)의 이벤트에 반응할 때, 재사용 라이브러리, `post_migrate`  |
