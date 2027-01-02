## 조회 최적화와 N+1

ORM은 관련 객체를 편하게 탐색하게 해주지만, 그 편의가 반복문 안에서 **N+1 쿼리 문제**로 되돌아온다. 이 유닛은 N+1이 생기는 원리와 `select_related`·`prefetch_related`·`only`/`defer`·`annotate`를 언제 어떻게 골라 써야 하는지를 다룬다. unit02(지연 평가)의 캐시 개념을 전제로 한다.

<br>

### 1. N+1 문제란

목록을 1번의 쿼리로 가져온 뒤, 각 행의 관련 객체에 접근할 때마다 **행 수(N)만큼 추가 쿼리**가 발생하는 현상이다. 코드에는 반복문 하나뿐이라 눈에 띄지 않지만, 데이터가 늘수록 쿼리 수가 선형으로 증가한다.

```python
# 안티패턴: 게시글 100개 → 쿼리 101회
posts = Post.objects.all()                 # SELECT * FROM post            (1회)
for post in posts:
    print(post.author.name)                # SELECT * FROM user WHERE id=? (N회)
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-django/unit03/n-plus-one-timeline.png" width="100%">

그림에서 ②와 ④는 같은 사용자인데도 쿼리가 두 번 나간다. 관련 객체 캐시가 **인스턴스마다 따로** 있기 때문이다. 접근 방식별로 캐시가 어떻게 다른지 정리하면 다음과 같다.

| **접근**                              | **캐시**                  | **추가 쿼리**                  |
| ------------------------------------- | ------------------------- | ------------------------------ |
| **`post.author`** (정참조)            | 해당 인스턴스에만 저장    | 인스턴스마다 처음 1회          |
| **`post.comments.all()`** (역참조·M2M) | prefetch하지 않으면 없음  | 접근할 때마다 새 QuerySet이므로 매번 |

DRF의 `ModelSerializer`가 중첩 시리얼라이저나 `SerializerMethodField`에서 관련 객체를 건드리면 **뷰 코드에는 반복문이 없어도** 같은 문제가 생긴다 (unit07 참고).

> 💡 N+1은 로컬의 소량 데이터로는 체감되지 않는다. 쿼리 수는 세 가지로 측정한다. 개발 중에는 **django-debug-toolbar**로 화면별 쿼리를 확인하고, 테스트에서는 `self.assertNumQueries(2)`로 쿼리 수를 고정해 회귀를 막는다. 셸에서는 `django.db.connection.queries`로 실행된 SQL 목록을 볼 수 있으며, 이 목록은 `DEBUG=True`일 때만 채워진다.

<br>

### 2. select_related — JOIN으로 한 번에 가져오기

`select_related`는 SQL **JOIN**을 사용해 관련 객체를 같은 쿼리에서 함께 조회한다. 결과 행에 관련 객체의 컬럼이 포함되므로 쿼리는 **1회**로 끝난다.

```python
posts = Post.objects.select_related("author", "category")
for post in posts:
    print(post.author.name, post.category.title)   # 추가 쿼리 없음
```

```sql
SELECT post.*, user.*, category.*
FROM   post
INNER JOIN user     ON post.author_id = user.id
LEFT OUTER JOIN category ON post.category_id = category.id
```

- **ForeignKey·OneToOneField**(정참조)와 OneToOne 역참조에만 사용할 수 있다. "행 하나에 관련 객체 하나"인 관계여야 JOIN 결과가 부풀지 않는다
- `null=True`인 FK는 `LEFT OUTER JOIN`, 아니면 `INNER JOIN`으로 생성된다
- 이중 언더스코어로 깊이 탐색할 수 있다: `select_related("author__profile")`

> ⚠️ **다대다·역참조 FK에는 쓸 수 없다**: `select_related("comments")`는 `FieldError`("Invalid field name(s) given in select_related …")를 발생시킨다. Django 문서도 `select_related`를 FK·OneToOne으로 제한하는 이유를 "many 관계를 JOIN하면 결과 집합이 훨씬 커지기 때문"이라고 설명한다.

<br>

### 3. prefetch_related — 별도 쿼리 후 파이썬에서 결합

`prefetch_related`는 본 쿼리를 먼저 실행하고, 관련 객체를 **`WHERE ... IN (...)` 형태의 별도 쿼리**로 가져온 뒤 파이썬 메모리에서 짝을 맞춘다. 관계 종류에 제한이 없고, 쿼리 수는 **본 쿼리 1회 + 관계(lookup)마다 1회**다.

```python
posts = Post.objects.prefetch_related("tags", "comments")
for post in posts:
    print(post.tags.all())        # prefetch 캐시 사용, 쿼리 없음
    print(post.comments.all())    # prefetch 캐시 사용, 쿼리 없음
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-django/unit03/prefetch-queries.png" width="100%">

M2M(②)에서 눈여겨볼 점은 중간 테이블(`post_tags`)을 **별도 쿼리로 읽지 않는다**는 것이다. tag 쿼리에 중간 테이블을 JOIN하고, 각 행에 어느 post의 것인지 알려 주는 컬럼(`_prefetch_related_val_*`)을 함께 select한다. 파이썬은 이 값으로 post별 리스트를 만들 뿐이다. 그래서 M2M도 관계 1개당 쿼리 1회다. 체인(`"comments__writer"`)은 단계마다 1회씩 늘어나, Django 문서 기준 `"pizzas__toppings"`는 총 3회가 된다.

<br>

### 3-1. Prefetch 객체로 관련 쿼리 제어

관련 객체에 필터·정렬·추가 최적화를 적용하려면 `Prefetch`를 사용한다.

```python
from django.db.models import Prefetch

posts = Post.objects.prefetch_related(
    Prefetch(
        "comments",
        queryset=Comment.objects.filter(is_deleted=False)
                                .select_related("writer")
                                .order_by("-created_at"),
        to_attr="visible_comments",   # 리스트 속성으로 저장
    )
)
for post in posts:
    for c in post.visible_comments:   # post.comments.all()이 아님
        print(c.writer.name)
```

이 코드의 핵심은 `queryset` 안의 `select_related("writer")`다. 비교하면 다음과 같다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-django/unit03/prefetch-chain-compare.png" width="100%">

- 안 걸면: 댓글 쿼리는 1회지만 `c.writer`는 정참조라 **댓글 인스턴스마다** user 쿼리가 나가 총 2 + C회가 된다. 같은 작성자의 댓글이어도 인스턴스가 다르면 각각 조회한다
- 걸면: 댓글 쿼리에 user가 JOIN되어 총 2회다
- `prefetch_related("comments__writer")`로 쓰면 작성자를 `IN` 쿼리로 따로 가져와 총 3회다. 조건(`filter`)이 필요 없다면 이 쪽이 더 간단하다

> ⚠️ prefetch한 관계에 `.filter()`·`.exclude()`·`.order_by()`를 다시 붙이면 **캐시를 버리고 새 쿼리**가 나가 N+1이 되살아난다. `post.comments.all()`은 prefetch 결과가 담긴 QuerySet을 그대로 돌려주지만, `filter()` 등은 그것을 복제해 새 QuerySet을 만들기 때문이다. 반면 `.count()`·`.exists()`·`len()`은 이미 채워진 결과 캐시를 쓰므로 쿼리가 나가지 않는다. 조건이 필요하면 `Prefetch(queryset=...)`로 미리 걸고, 파이썬에서 분기해야 하면 `to_attr` 리스트를 순회한다.

<br>

### 3-2. select_related vs prefetch_related 선택 기준

| **항목**           | **select_related**                        | **prefetch_related**                                  |
| ------------------ | ----------------------------------------- | ----------------------------------------------------- |
| **동작 방식**      | SQL **JOIN**, 쿼리 1회                     | 별도 쿼리 + **파이썬에서 결합**, 1 + 관계 수회         |
| **적용 관계**      | FK·OneToOne (정참조, OneToOne 역참조)      | **모든 관계** (M2M, 역참조 FK, GenericRelation 포함)  |
| **결과 크기**      | 행마다 관련 컬럼이 붙어 넓은 행            | 관계별로 따로 가져와 부모 컬럼이 반복되지 않음        |
| **추가 조건**      | 불가 (JOIN 조건 고정)                     | `Prefetch(queryset=...)`로 가능                        |
| **적합한 상황**    | 1:1·N:1 관계, 관련 객체가 작을 때          | 1:N·M:N 관계, 관련 객체가 많거나 조건이 필요할 때     |

두 가지는 함께 쓸 수 있다: `Post.objects.select_related("author").prefetch_related("tags")`. 이미 조회된 인스턴스 리스트에는 `prefetch_related_objects(instances, "tags")`로 나중에 prefetch를 적용한다.

<br>

### 4. only·defer — 컬럼 단위 최적화

모든 컬럼이 필요하지 않을 때 **가져올 컬럼을 제한**한다. `only()`는 지정한 필드만, `defer()`는 지정한 필드를 제외하고 조회한다.

```python
# 목록 화면에 본문(body)이 필요 없을 때
posts = Post.objects.defer("body")                 # body 제외
posts = Post.objects.only("id", "title", "author") # author는 FK라 실제로는 author_id 컬럼
```

```python
# 안티패턴: 지연 필드에 접근하면 인스턴스마다 추가 쿼리 → 또 다른 N+1
for post in Post.objects.only("title"):
    print(post.body)     # SELECT body FROM post WHERE id=?  (N회)
```

- 지연된 필드에 접근하면 Django가 **그 인스턴스만을 위한 쿼리**를 자동 실행하므로, 오히려 N+1을 만들 수 있다
- `only`·`defer`는 모델 인스턴스가 필요할 때(메서드·프로퍼티 호출 등) 쓰고, 단순 값만 필요하면 `values()`·`values_list()`가 더 가볍고 안전하다
- 큰 `TextField`·`JSONField`·바이너리 컬럼을 목록 조회에서 제외하는 것이 가장 효과가 크다

`select_related`와 결합하면 관련 모델의 필드도 이중 언더스코어로 제한할 수 있다: `Post.objects.select_related("author").only("title", "author__name")`. 기본키는 지연할 수 없어 항상 함께 로드된다. 반대로 `select_related("author")`를 걸고 `only("title")`처럼 `author`도 `author__*` 하위 필드도 넣지 않으면 에러가 난다 (`author__name`을 넣으면 `author`를 넣은 것으로 친다).
<br>

### 5. annotate — 집계를 DB에 맡기기

관련 객체를 "세기 위해서" 가져오는 것은 낭비다. `annotate`는 `COUNT`·`SUM`·`EXISTS`·서브쿼리를 **SQL로 계산해 컬럼처럼 붙인다**.

```python
from django.db.models import Count, Exists, OuterRef, Subquery

# 안티패턴: 댓글 수를 세려고 댓글 전체를 prefetch 하거나 매번 count()
for post in Post.objects.all():
    n = post.comments.count()            # N회 COUNT 쿼리

# 개선 ①: GROUP BY 집계
posts = Post.objects.annotate(comment_count=Count("comments"))

# 개선 ②: 상관 서브쿼리 — 최신 댓글 작성자, 좋아요 여부
latest = Comment.objects.filter(post=OuterRef("pk")).order_by("-created_at")
posts = Post.objects.annotate(
    last_writer_id=Subquery(latest.values("writer_id")[:1]),
    liked_by_me=Exists(Like.objects.filter(post=OuterRef("pk"), user_id=user.id)),
)
```

- `annotate(Count("comments"))`는 JOIN + `GROUP BY`로 변환된다. **두 개 이상의 1:N 관계를 동시에 Count하면 조인 결과가 곱해져 값이 부풀어 오른다**. 이때는 `Count("comments", distinct=True)`를 쓰거나 `Subquery`로 분리한다
- `Exists`·`Subquery`는 조인 없이 행마다 계산되어 GROUP BY 부작용이 없고, `filter(Exists(...))`처럼 조건으로도 쓸 수 있다
- 집계값은 결과 컬럼이므로 `order_by("-comment_count")`·`filter(comment_count__gt=0)`에 그대로 쓸 수 있다. 전체 합계·평균만 필요하면 `aggregate()`(딕셔너리 하나, 쿼리 1회)를 쓴다

조회마다 집계하는 비용이 부담되면 카운트 컬럼을 두는 비정규화도 선택지지만, 조회가 빨라지는 대신 쓰기마다 갱신해야 해서 값이 어긋날 위험이 생긴다. 이때는 파이썬에서 읽어 더하지 말고 `F()` 표현식으로 DB가 증가시키게 하며, 댓글 생성과 카운트 갱신은 한 트랜잭션에 묶는다 (unit04 참고). 읽기 부하가 크다면 캐시도 선택지다 (common-server unit05 참고).

<br>

### 6. 최적화 순서와 쿼리를 두는 위치

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-django/unit03/optimization-decision.png" width="100%">

그래도 느리면 인덱스·실행 계획(`EXPLAIN`)과 캐시·비정규화를 검토한다 (database unit18 참고).

**쿼리는 어디에 둘까**: 같은 Serializer를 여러 API가 재사용하면, Serializer 안이나 각 뷰에 `prefetch_related`를 흩어 두었을 때 새 API에서 누락되기 쉽다. Serializer는 관련 객체를 **읽기만** 하고, 어떤 쿼리로 가져올지는 QuerySet 쪽에 모은다. 커스텀 QuerySet 메서드를 만들고 `as_manager()`로 연결하면 뷰는 `get_queryset()`에서 한 줄만 호출한다.

```python
class PostQuerySet(models.QuerySet):
    def with_list_relations(self):
        return self.select_related("author").prefetch_related(
            Prefetch("comments", queryset=Comment.objects.select_related("writer"))
        )

class Post(models.Model):
    objects = PostQuerySet.as_manager()

# 뷰: queryset = Post.objects.with_list_relations()
```

뷰별로 `assertNumQueries`를 걸어 두면 Serializer 필드 추가로 생긴 N+1을 테스트가 먼저 알려 준다.

<br>

### 7. 면접·실무 체크포인트

| **흔한 오해**                              | **실제**                                                          | **이유**                                             |
| ------------------------------------------ | ----------------------------------------------------------------- | ---------------------------------------------------- |
| **prefetch_related는 쿼리 1번이다**         | 본 쿼리 1회 + 관계마다 1회                                        | 관계(lookup)마다 별도 `IN` 쿼리를 보낸다             |
| **prefetch하면 뒤의 `.filter()`도 빠르다**  | `.filter()`·`.order_by()`는 새 쿼리, `.count()`·`.all()`은 캐시 사용 | `filter()`는 prefetch 결과를 복제해 새 QuerySet을 만든다 |
| **only·defer는 항상 최적화다**              | 지연 필드를 반복 접근하면 행마다 쿼리                              | 접근한 인스턴스 하나를 위한 쿼리가 자동 실행된다     |
| **select_related가 JOIN이라 항상 빠르다**   | 1:N에는 쓸 수 없고, 넓은 JOIN은 전송량이 늘어난다                 | many 관계를 JOIN하면 결과 집합이 커진다              |
| **annotate Count는 몇 개를 붙여도 정확하다** | 두 1:N을 함께 세면 값이 부풀어 오른다                             | JOIN이 곱집합을 만든다 → `distinct=True` 또는 `Subquery` |
