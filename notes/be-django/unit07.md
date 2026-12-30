## DRF 직렬화와 검증

API 뷰가 모델을 JSON으로 바꾸고, 요청 JSON의 타입을 변환·검증하고, 오류 응답 형식을 맞추는 일을 `dict`로 직접 하면 뷰마다 같은 코드가 반복되고 검증 누락이 생긴다. Django REST Framework(DRF)의 **Serializer**는 필드를 한 번 선언해 두고 **직렬화(serialization)** 와 **역직렬화·검증(deserialization & validation)** 을 모두 맡긴다. `is_valid()` 뒤에서 검증이 어떤 순서로 도는지, `ModelSerializer`의 자동 생성이 어디까지 책임지는지 알아야 API 계층의 버그와 성능 문제를 설명할 수 있다.

<br>

### 1. Serializer의 두 방향

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-django/unit07/serializer-two-ways.png" width="100%">

- 출력(직렬화) 시에는 필드마다 `to_representation()`이, 입력 검증 시에는 필드마다 `to_internal_value()`가 사용됨
- `Serializer(instance)`는 출력용, `Serializer(data=request.data)`는 입력용, 둘 다 넘기면 **수정(update)** 용임
- `.data`는 `instance`만 넘긴 경우 바로 접근할 수 있다. `data=`로 만든 시리얼라이저는 `is_valid()` 전에 `.data`를 읽으면 `AssertionError`가 난다(`is_valid()`를 먼저 부르라는 메시지). 검증 전의 원본 입력은 `.initial_data`로 읽는다
- `context={"request": request}`로 뷰의 요청 정보를 넘길 수 있으며, `HyperlinkedModelSerializer`나 현재 사용자 기반 로직에 필요함

<br>

### 2. 검증 흐름 — is_valid()가 하는 일

`is_valid()`는 내부에서 `run_validation(data)`를 호출한다. 검증은 필드 단위 → 시리얼라이저 단위로 진행되고, 아래 그림의 빨간 상자가 단계 사이의 경계다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-django/unit07/validation-stages.png" width="100%">

그림에서 볼 점은 **앞 단계에서 오류가 나면 뒤 단계가 실행되지 않는다**는 것이다. `validate()`는 모든 필드가 통과해 타입 변환까지 끝난 값을 받는다는 전제로 쓰이기 때문이다. 필드 검증이 실패한 상태로 호출하면 `attrs["ends_at"]`가 없어 `KeyError`가 나거나 문자열을 날짜처럼 비교하게 된다. 같은 단계 안에서는 필드별 오류를 모아 한 번에 돌려준다.

```python
from rest_framework import serializers


class EventSerializer(serializers.ModelSerializer):
    class Meta:
        model = Event
        fields = ["id", "title", "starts_at",
                  "ends_at", "capacity"]

    def validate_capacity(self, value):   # ① 필드 훅
        if value <= 0:
            raise serializers.ValidationError(
                "정원은 1 이상이어야 합니다.")
        return value                      # 반환값이 저장됨

    def validate(self, attrs):            # ③ 교차 검증
        if attrs["starts_at"] >= attrs["ends_at"]:
            raise serializers.ValidationError(
                {"ends_at": "종료는 시작 이후여야 합니다."})
        return attrs
```

**입력을 따라가 보기**: `capacity=0`과 시간 역전이 동시에 들어와도 응답에는 한쪽 오류만 나온다.

```
capacity=0 + 시간 역전
  ① validate_capacity 실패 → ③ validate는 실행 안 됨
  → {"capacity": ["정원은 1 이상이어야 합니다."]}
capacity=5 + 시간 역전
  ① 통과 → ③ validate 실패
  → {"ends_at": ["종료는 시작 이후여야 합니다."]}
```

- `validate_<필드명>`은 **변환된 값**을 받고 값을 **반환**해야 함. 반환을 빼먹으면 `validated_data`에 `None`이 들어감
- `validate()`가 받는 `attrs`는 DRF 3.15 이전에는 `OrderedDict`, 3.15.0부터는 일반 `dict`임. 특정 필드에 오류를 붙이려면 `{"필드명": "메시지"}`를 던짐
- `partial=True`면 `attrs`에 보낸 키만 있으므로 `attrs.get()`을 쓰거나 `self.instance` 값과 합쳐 판단해야 함

> 💡 "필드 오류와 교차 검증 오류를 한 번에 모두 보여 달라"는 요구는 DRF 기본 흐름과 맞지 않는다. 프런트와 오류 응답 형식을 합의할 때 이 점을 미리 공유해야 한다.

<br>

### 3. 저장 흐름 — save()와 PUT·PATCH

```python
serializer = EventSerializer(data=request.data)
serializer.is_valid(raise_exception=True)
event = serializer.save(organizer=request.user)
```

- `save()`는 `self.instance` 유무에 따라 **`create(validated_data)`** 또는 **`update(instance, validated_data)`** 를 호출함
- `save(**kwargs)`로 넘긴 값은 검증을 거치지 않고 `validated_data`에 합쳐짐 → 요청자·서버 시각처럼 **클라이언트가 정해선 안 되는 값**을 주입하는 표준 방법

수정 요청은 PUT(전체)과 PATCH(일부)가 `partial` 인자로 갈린다. 필드 검증이 시작될 때 값이 비어 있으면 어떻게 하느냐가 차이다.

| **항목**                | **PUT (`partial=False`)**   | **PATCH (`partial=True`)**         |
| ----------------------- | --------------------------- | ---------------------------------- |
| **`required` 필드 누락** | 400 ("필수 항목")            | 건너뜀(`SkipField`), 검사 안 함     |
| **`default` 적용**       | 누락된 필드에 기본값 적용     | 적용 안 함                          |
| **`validate()`의 attrs** | 필수 필드와 `default`가 있는 필드는 항상 있음 | 보낸 필드만 있음                    |

**클라이언트가 바꾸면 안 되는 필드**(`owner`, 생성일)는 `read_only`로 선언한다. `read_only` 필드는 입력 파싱 대상(쓰기 가능 필드 목록)에서 빠지므로 PUT·PATCH 어느 쪽에서든 **오류 없이 조용히 무시된다**. 모델에서 `editable=False`인 필드와 `AutoField`는 `ModelSerializer`가 자동으로 읽기 전용으로 만든다. 무시하지 않고 400으로 거절하고 싶다면 `validate()`에서 `self.initial_data`의 키를 확인한다. 수정용 시리얼라이저에 수정 가능한 필드만 담는 방법도 있다.

<br>

### 4. 에러 응답과 일관된 포맷

검증이 실패하면 `is_valid(raise_exception=True)`가 `ValidationError`를 던지고 DRF 예외 핸들러가 **400 응답**으로 바꾼다. 본문은 필드 이름을 키로, 메시지 리스트를 값으로 한다. 특정 필드에 속하지 않는 오류(`validate()`에서 문자열로 던진 경우)는 `non_field_errors` 키에 담긴다(키 이름은 `NON_FIELD_ERRORS_KEY` 설정으로 바꿀 수 있음).

```json
{"capacity": ["정원은 1 이상이어야 합니다."]}
{"non_field_errors": ["같은 시간대에 이미 일정이 있습니다."]}
```

위 두 줄은 서로 다른 응답이다. 필드 오류가 있으면 `validate()`가 실행되지 않아 함께 나오지 않는다(2절).

**`raise_exception=True`를 선호하는 이유**: 직접 `serializer.errors`를 확인해 분기하면 뷰마다 `Response(errors, 400)`을 반복하게 되고, 형식이 뷰별로 어긋나기 쉽다. `raise_exception=True`는 실패 처리를 예외 핸들러 한 곳으로 모은다. 직접 분기가 맞는 경우는 목록 일괄 등록처럼 일부 실패를 허용하거나 400이 아닌 처리가 필요할 때다.

서비스 전체의 에러 형식은 `EXCEPTION_HANDLER` 설정에 핸들러를 지정해 한 번에 맞춘다. 핸들러는 `(exc, context)`를 받아 `Response`를 돌려준다.

```python
from rest_framework.views import exception_handler


def custom_handler(exc, context):
    response = exception_handler(exc, context)
    if response is not None:
        response.data = {
            "code": getattr(exc, "default_code", "error"),
            "errors": response.data,
        }
    return response
```

**검증 오류와 비즈니스 규칙 위반 구분**: 입력 자체가 틀린 경우(타입·범위·필드 간 모순)는 시리얼라이저가 400으로 막는다. 재고 부족처럼 **저장 시점의 DB 상태에 따라 달라지는** 규칙은 시리얼라이저에서 확인해도 그 뒤 다른 요청이 재고를 가져갈 수 있어 보장되지 않는다. 서비스 함수 안에서 판단하고 `APIException` 서브클래스로 구분해 던진다.

```python
from rest_framework.exceptions import APIException


class OutOfStock(APIException):
    status_code = 409
    default_detail = "재고가 부족합니다."
    default_code = "out_of_stock"
```

클라이언트는 400은 "입력을 고쳐 다시 보내기", 409와 `code`는 "상태가 바뀌었으니 화면을 새로고침"으로 나눠 처리할 수 있다.

<br>

### 5. ModelSerializer의 자동 생성과 한계

`ModelSerializer`는 모델 필드로부터 시리얼라이저 필드·검증기·`create`/`update`를 자동 생성한다. 편리하지만 "자동"이 감추는 한계를 알아야 한다.

| **자동으로 해주는 것**                                  | **해주지 않는 것 (한계)**                                         |
| ------------------------------------------------------- | ----------------------------------------------------------------- |
| 모델 필드 → 시리얼라이저 필드 매핑 (타입·`max_length` 등)  | **`Model.clean()` 호출 안 함** — 모델 검증 로직은 무시됨           |
| `unique=True` → `UniqueValidator` (필드당 `exists()` 1회) | **중첩 관계 쓰기 미지원** — 직접 구현 필요                         |
| `unique_together`·`UniqueConstraint` → `UniqueTogetherValidator` | `depth` 옵션의 중첩은 **읽기 전용**                        |
| 단순 `create()`·`update()`                              | 비즈니스 규칙(재고·상태 전이 등)은 모름                            |
| `read_only_fields`·`extra_kwargs`로 옵션 조정            | `fields = "__all__"`은 새 필드가 **자동 노출**되는 보안 위험       |

각 한계에는 이유가 있다.

- **`clean()` 미호출**: DRF 3.0에서 모델 인스턴스의 `full_clean()`을 쓰지 않고 시리얼라이저에서 명시적으로 검증하는 방식으로 바꿨다. 모델에 검증을 두면 API 경로에서는 우회된다.
- **중첩 쓰기 미지원**: 부모를 먼저 저장해야 자식에 FK를 채울 수 있고, 수정 시 기존 자식을 삭제·수정·추가할 정책을 DRF가 추측할 수 없다. 그래서 기본 `create()`/`update()`는 중첩 필드가 있으면 `AssertionError`를 낸다.
- **`depth`는 읽기 전용**: 자동 생성된 중첩 시리얼라이저에는 쓰기 정책을 정할 수 없으므로 읽기 전용으로만 만든다. 또 관계마다 객체를 꺼내므로 N+1을 유발하기 쉽다.

> ⚠️ 모델에 `clean()` 검증을 두었다고 안심하면 안 된다. 검증은 시리얼라이저에 두거나, `validate()`에서 모델 인스턴스를 만들어 `clean()`/`full_clean()`을 명시적으로 호출한다.

<br>

### 5-1. 중첩 쓰기는 직접 구현해야 한다

```python
class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True)

    class Meta:
        model = Order
        fields = ["id", "items", "memo"]

    # 기본 create()로 save() → AssertionError
    # ".create() method does not support writable
    #  nested fields by default."

    def create(self, validated_data):
        items = validated_data.pop("items")
        with transaction.atomic():
            order = Order.objects.create(**validated_data)
            OrderItem.objects.bulk_create(
                [OrderItem(order=order, **i) for i in items]
            )
        return order
```

- 중첩 `update`는 더 어렵다. 자식 리소스를 **별도 엔드포인트**로 분리하는 설계가 흔히 더 낫다
- 쓰기용과 읽기용 시리얼라이저를 **분리**(`OrderWriteSerializer`·`OrderReadSerializer`)하면 각각 단순해짐. 노출 필드와 검증 규칙이 다르고, 중첩 읽기(N+1 주의)와 중첩 쓰기 정책을 독립적으로 관리할 수 있기 때문이다. 뷰의 `get_serializer_class()`에서 `self.action`에 따라 고름

<br>

### 5-2. 직렬화 단계의 N+1

```python
class PostSerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(
        source="author.name")                # FK 접근
    comment_count = serializers.SerializerMethodField()

    def get_comment_count(self, obj):
        return obj.comments.count()          # 행마다 COUNT
```

게시글 50개를 목록으로 직렬화하면 쿼리는 이렇게 나간다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-django/unit07/serializer-n-plus-one.png" width="100%">

author 로드는 `source="author.name"`, COUNT는 `get_comment_count`에서 나온다.

뷰 코드에는 반복문이 없어 발견이 늦다. 해결은 시리얼라이저가 아니라 **뷰의 `get_queryset()`** 에서 한다. `select_related("author").annotate(comment_count=Count("comments"))`로 가져오고, 시리얼라이저는 `IntegerField(read_only=True)`로 값을 그대로 노출하면 **1회**다 (unit03 참고). 시리얼라이저는 받은 객체를 그리는 일만 하고, 데이터를 어떻게 가져올지는 뷰·서비스 계층이 책임진다는 원칙을 지키면 N+1이 구조적으로 줄어든다.

<br>

### 6. 출력 커스터마이징 — source·MethodField·to_representation

| **도구**                       | **쓰는 때**                                        | **한계**                              |
| ------------------------------ | -------------------------------------------------- | ------------------------------------- |
| **`source="a.b"`**             | 이름만 바꾸거나 관계를 따라가 값 하나를 꺼낼 때       | 계산 불가, 관계는 N+1 주의             |
| **`SerializerMethodField`**    | 계산한 값 **한 필드**를 읽기 전용으로 추가할 때        | 읽기 전용, 필드마다 메서드 하나         |
| **`to_representation` 오버라이드** | 출력 **전체 모양**을 바꿀 때 (필드 합치기, 조건부 제거) | 모든 필드의 출력 경로에 개입            |

유지보수 면에서는 `SerializerMethodField`가 유리하다. 필드가 `fields`에 이름으로 드러나고 영향이 그 필드 하나로 한정된다. `to_representation`은 `super()`가 만든 dict를 바꾸므로 `fields`에 없는 키가 출력에 생길 수 있고, 출력 구조가 코드 안에 숨는다. 그래서 필드 하나를 추가하는 용도라면 MethodField, 응답 모양 자체를 바꿔야 할 때만 `to_representation`을 쓴다.

<br>

### 7. Serializer vs ModelSerializer 선택 기준

| **상황**                                         | **권장**                                  | **이유**                                |
| ------------------------------------------------ | ----------------------------------------- | --------------------------------------- |
| 단일 모델의 단순 CRUD                            | **ModelSerializer**                       | 필드·검증기 자동 생성                    |
| 모델과 무관한 입력 (검색 조건, 액션 요청)         | **Serializer**                            | 모델 매핑이 없어 순수 검증기로 사용       |
| 여러 모델을 조합한 응답                           | **Serializer** 또는 읽기 전용 ModelSerializer | 자동 매핑이 오히려 방해             |
| 중첩 생성·복잡한 비즈니스 규칙                    | ModelSerializer + `create()` 또는 **서비스 함수** | 트랜잭션·도메인 규칙을 밖에서 관리  |

```python
class TransferSerializer(serializers.Serializer):
    from_account = serializers.IntegerField()
    to_account = serializers.IntegerField()
    amount = serializers.DecimalField(
        max_digits=12, decimal_places=2, min_value=1)

    def validate(self, attrs):
        if attrs["from_account"] == attrs["to_account"]:
            raise serializers.ValidationError(
                "같은 계좌로 이체할 수 없습니다.")
        return attrs

# 뷰는 검증만 맡기고 실행은 서비스 계층으로
serializer = TransferSerializer(data=request.data)
serializer.is_valid(raise_exception=True)
transfer_money(**serializer.validated_data)   # unit04 참고
```

> 💡 시리얼라이저의 `create()`에 비즈니스 로직을 몰아넣으면 관리자 명령·배치 같은 **API 외 경로에서 재사용할 수 없다**. 시리얼라이저는 입력 검증과 출력 형식, 서비스 함수는 도메인 규칙으로 나누는 것이 실무 표준이다.

<br>

### 8. 면접·실무 체크포인트

| **질문**                                        | **핵심 답변**                                                                     |
| ----------------------------------------------- | --------------------------------------------------------------------------------- |
| **`is_valid()`의 검증 순서는?**                  | 필드(변환·validators·`validate_<필드>`) → `Meta.validators` → `validate()`. 앞 단계 실패 시 뒤는 생략 |
| **PUT과 PATCH의 검증 차이는?**                   | PUT은 `required` 누락 시 400, PATCH는 누락 필드를 건너뜀. `validate()`의 `attrs`도 보낸 필드만 있음 |
| **수정하면 안 되는 필드를 보내면?**               | `read_only` 필드는 오류 없이 무시됨. 거절하려면 `validate()`에서 `initial_data` 확인       |
| **검증 오류와 재고 부족을 어떻게 구분하나?**      | 입력 오류는 시리얼라이저 400, 상태 의존 규칙은 서비스에서 `APIException`(409 등)         |
| **일관된 에러 포맷은?**                          | `EXCEPTION_HANDLER`에 커스텀 핸들러 지정, `raise_exception=True`로 한 곳에 모음         |
| **시리얼라이저 N+1의 원인과 해결?**              | `source`·MethodField가 행마다 쿼리 → 뷰 `get_queryset()`에서 `select_related`·`annotate` |
