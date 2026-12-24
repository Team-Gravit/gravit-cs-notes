## QuerySet 지연 평가

Django ORM의 **QuerySet**은 만들어지는 순간 SQL을 실행하지 않고, 데이터가 실제로 필요한 시점까지 실행을 미루는 **지연 평가(Lazy Evaluation)** 를 따른다.

즉시 평가였다면 `filter()`를 붙일 때마다 SELECT가 나가고, 검색 조건이 있을 때만 `filter()`를 덧붙이는 코드에서도 중간 결과를 매번 가져와야 한다. 지연 평가 덕분에 조건은 파이썬 객체 위에서 조립하고, DB 왕복은 마지막 한 번으로 끝난다. 대신 "쿼리가 언제 실행되는가"와 "결과가 어디에 캐시되는가"를 알아야 중복 쿼리와 메모리 낭비를 피한다.

<br>

### 1. 지연 평가란

QuerySet은 "어떤 데이터를 가져올지"를 담은 **쿼리 설명서(Query 객체)** 이지 데이터가 아니다. `filter()`·`exclude()`·`order_by()`·슬라이싱은 새 QuerySet을 반환할 뿐 DB에 접근하지 않는다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-django/unit02/chain-lazy.png" width="100%">

그림에서 ①~③ 사이에는 SQL이 한 번도 나가지 않는다. 마지막 평가 때 조건이 한 SELECT로 합쳐진다.

```python
def search(params):
    qs = Post.objects.filter(is_published=True)        # 쿼리 안 나감
    if params.get("author"):
        qs = qs.filter(author_id=params["author"])     # 조건만 추가
    if params.get("q"):
        qs = qs.filter(title__icontains=params["q"])
    return qs.order_by("-id")[:10]                     # 여기까지도 실행 전
```

**체이닝이 새 객체를 반환하는 이유** — 기존 QuerySet을 직접 바꾸는 설계라면 공통 조건에서 갈라지는 코드가 서로의 조건을 오염시킨다. 새 객체를 돌려주므로 원본은 그대로 남아 재사용할 수 있다.

```python
base = Post.objects.filter(is_published=True)
mine = base.filter(author=user)        # base는 변하지 않음
recent = base.order_by("-id")          # mine의 조건이 섞이지 않음
```

> 💡 `str(qs.query)`를 출력하면 실행 없이 생성될 SQL을 확인할 수 있다. 파라미터가 인용 없이 치환되므로 디버깅 용도로만 쓴다.

<br>

### 2. 쿼리가 실제로 실행되는 시점

다음 동작이 일어나는 순간 QuerySet이 **평가(evaluate)** 되어 SQL이 실행된다.

| **트리거**            | **예시**                           | **동작**                                          |
| --------------------- | ---------------------------------- | ------------------------------------------------- |
| **반복·`list()`**     | `for p in qs`, `list(qs)`          | 전체를 가져와 캐시에 저장                         |
| **`len()`·`bool()`**  | `len(qs)`, `if qs:`                | 전체 조회 (첫 행만 필요해도 전체를 가져옴)        |
| **`in`·pickle**       | `x in qs`, `cache.set("k", qs)`    | 전체 조회                                         |
| **인덱스 접근**       | `qs[0]`                            | `LIMIT 1` 쿼리. **캐시를 채우지 않음**            |
| **step 슬라이싱**     | `qs[:10:2]`                        | 쿼리 실행 후 `list` 반환                          |
| **`repr()`**          | 셸에서 `qs` 출력                   | 앞 21개를 가져와 출력. **캐시를 채우지 않음**     |
| **집계·단건 메서드**  | `count()`, `exists()`, `get()`     | 별도 쿼리 실행. 캐시가 비어 있으면 캐시를 만들지 않음 |

**왜 이렇게 동작하는가**

- `qs[0]`: 캐시는 "이 쿼리의 전체 결과"를 담는 리스트다. `LIMIT 1`로 일부만 가져온 결과를 넣으면 다음 순회가 일부만 보게 되므로, 캐시가 비어 있을 때 인덱스·슬라이스 결과는 캐시에 넣지 않는다. 같은 인덱스를 반복 호출하면 매번 쿼리가 나간다.
- `count()`·`exists()`: 행 자체가 필요 없어 `COUNT(*)`나 존재 확인 쿼리를 따로 보낸다. 전체 행을 받지 않으니 캐시도 만들 수 없다. 이미 캐시가 있으면 캐시를 이용한다.
- `repr()`: 내부에서 `qs[:21]`을 가져와 20개까지 출력한다. 21번째 행이 있는지로 `...(remaining elements truncated)...` 표시 여부를 정한다. 슬라이스이므로 캐시도 채우지 않는다.

<br>

### 2-1. 슬라이싱과 LIMIT·OFFSET

슬라이싱은 SQL의 `LIMIT`·`OFFSET`으로 번역된다. 형태에 따라 평가 여부와 결과가 다르다.

| **형태**         | **동작**                                         | **SQL**                    |
| ---------------- | ------------------------------------------------ | -------------------------- |
| **`qs[:10]`**    | 새 QuerySet 반환, 평가 안 함                     | `LIMIT 10`                 |
| **`qs[20:30]`**  | 새 QuerySet 반환, 평가 안 함                     | `LIMIT 10 OFFSET 20`       |
| **`qs[5]`**      | 즉시 평가, 캐시를 채우지 않음                    | `LIMIT 1 OFFSET 5`         |
| **`qs[:10:2]`**  | 앞 10개를 가져온 뒤 파이썬에서 2개 간격으로 골라 `list` 반환 | `LIMIT 10`     |
| **`qs[-1]`**     | `ValueError: Negative indexing is not supported.` | 실행 안 됨                |

- step은 SQL로 표현할 수 없어 파이썬에서 처리하므로 평가가 일어난다
- 음수 인덱스는 "끝에서부터" 접근해야 하는데 SQL에서 효율적으로 할 수 없어 Django가 지원하지 않는다. 마지막 행은 `order_by("-id")[0]`이나 `last()`로 가져온다
- 이미 평가된 QuerySet을 슬라이스하면 캐시에서 잘라 `list`를 돌려준다

**슬라이스 뒤에는 조건을 붙일 수 없다** — SQL은 WHERE·ORDER BY를 거친 뒤에 LIMIT을 적용한다. 슬라이스 뒤에 조건을 붙이면 의미가 달라지므로 Django가 막는다.

```python
top = Post.objects.order_by("-id")[:10]
top.filter(is_published=True)   # TypeError: Cannot filter a query once a slice has been taken.
top.order_by("id")              # TypeError: Cannot reorder a query once a slice has been taken.

Post.objects.filter(is_published=True).order_by("id")[:10]   # 조건·정렬 먼저, 슬라이스는 마지막
```

> ⚠️ `qs[100000:100010]`은 `OFFSET 100000`이 되어, DB가 앞 10만 행을 읽고 버린 뒤 10행을 돌려준다. 뒤 페이지일수록 느려진다. 마지막으로 본 id를 기준으로 `qs.filter(id__lt=last_id).order_by("-id")[:10]`처럼 읽는 keyset 방식이 대안이다 (database unit10 참고).

<br>

### 3. 결과 캐시(Result Cache)

QuerySet은 평가되면 결과를 내부 속성 `_result_cache`에 **리스트로 보관**한다. 같은 QuerySet 객체를 다시 순회하면 캐시를 재사용해 DB에 가지 않는다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-django/unit02/cache-per-object.png" width="100%">

그림에서 `filter()`로 만든 새 QuerySet은 캐시를 물려받지 않는다. 같은 객체를 다시 순회하거나 `len(posts)`를 호출하면 쿼리가 나가지 않는다.

<br>

### 3-1. 캐시가 재사용되지 않는 경우 (흔한 함정)

```python
# 안티패턴 ①: 인덱스 접근은 매번 LIMIT 쿼리
qs = Post.objects.all()
first = qs[0]      # SELECT ... LIMIT 1
second = qs[1]     # SELECT ... LIMIT 1 OFFSET 1  (또 실행)

# 개선: 한 번 평가한 뒤 캐시에서 꺼냄
posts = list(Post.objects.all()[:2])
first, second = posts[0], posts[1]
```

```python
# 안티패턴 ②: 존재 확인 + 순회를 다른 방식으로 두 번
qs = Post.objects.filter(author=user)
if qs.exists():          # SELECT ... LIMIT 1  (캐시 없음)
    for p in qs:         # SELECT ... (전체 다시 조회)
        ...

# 개선 A: 결과를 어차피 쓸 거라면 bool()로 평가해 캐시를 공유
if qs:                   # 전체 조회 1회, 캐시 채움
    for p in qs:         # 캐시 재사용
        ...

# 개선 B: 존재 여부만 필요하면 exists()만 사용
if Post.objects.filter(author=user).exists():
    ...
```

> ⚠️ 템플릿에서 `{% if posts %}` 뒤에 `{% for p in posts %}`를 쓰는 것은 같은 객체를 쓰므로 쿼리 1회다. 반면 `{{ posts.count }}`를 먼저 쓰고 `{% for p in posts %}`를 쓰면 캐시가 비어 있을 때 `COUNT` 쿼리 1회 + 순회 쿼리 1회로 **2회**가 된다. 개수와 목록이 모두 필요하면 먼저 순회(또는 `len()`)로 평가한다. 그 뒤의 `count()`는 캐시를 쓴다.

<br>

### 4. 관련 객체 캐시와 QuerySet 캐시의 차이

QuerySet 결과 캐시와 **모델 인스턴스의 관련 객체 캐시**는 별개다.

```python
post = Post.objects.get(pk=1)
post.author        # SELECT author ... (1회)
post.author        # 인스턴스 속성에 캐시됨 → 쿼리 없음

post.comments.all()    # 새 QuerySet 생성 (역참조 매니저)
post.comments.all()    # 또 새 QuerySet → 순회하면 매번 쿼리
```

- 정참조(`post.author`)는 한 번 접근하면 **인스턴스에 캐시**된다
- 역참조·다대다 매니저(`post.comments`)는 `all()`을 호출할 때마다 **새 QuerySet**이라 캐시가 없다. 반복문 안에서 호출하면 N+1 문제로 이어진다 (unit03 참고)
- `prefetch_related`로 미리 가져오면 `post.comments.all()`이 prefetch 캐시를 사용해 쿼리를 내지 않는다. 그 뒤에 `.filter()`를 붙이면 캐시를 버리고 새 쿼리를 실행한다

<br>

### 5. 필요한 만큼만 가져오기

평가된 결과는 전부 메모리에 올라가고, 행마다 모델 인스턴스가 만들어진다. `values()`·`values_list()`는 인스턴스 대신 dict·tuple을 만들어 객체 생성 비용을 줄이고(이것도 지연 평가), 컬럼 단위 최적화인 `only()`·`defer()`는 unit03에서 다룬다. 여기서는 결과 캐시 자체를 없애는 `iterator()`를 본다. 둘은 줄이는 비용이 달라 함께 쓸 수 있다: `qs.values_list("id", flat=True).iterator()`

**`iterator()` 동작**

```python
# 안티패턴: 100만 행을 리스트로 전부 적재
for row in BigLog.objects.all():
    export(row)

# 개선: 청크 단위로 가져오며 QuerySet 캐시를 만들지 않음
for row in BigLog.objects.all().iterator(chunk_size=2000):
    export(row)
```

| **항목**              | **일반 평가 (`for p in qs`)** | **`iterator(chunk_size=N)`**               |
| --------------------- | ----------------------------- | ------------------------------------------ |
| **결과 캐시**         | `_result_cache`에 전부 보관   | **보관 안 함** (재순회 시 다시 쿼리)       |
| **메모리**            | 전체 행 크기에 비례           | 청크 크기에 비례                           |
| **`prefetch_related`** | 정상 동작                    | `chunk_size` 필수 (아래 참고)              |

- `chunk_size`를 생략하면 prefetch가 없을 때 기본값 2000을 쓴다
- `prefetch_related`와 함께 쓰는 규칙은 Django 4.1에서 `chunk_size`를 주면 prefetch를 지원하도록 바뀌었고(생략하면 deprecation), **5.0부터는 `chunk_size` 없이 쓸 수 없다**(허용되지 않음)
- 이미 평가된 QuerySet에 `iterator()`를 호출하면 캐시를 쓰지 않고 쿼리를 다시 실행한다

**메모리 절감 효과는 DB에 따라 다르다** — Oracle과 PostgreSQL(`DISABLE_SERVER_SIDE_CURSORS`가 False일 때)은 서버 사이드 커서로 DB가 결과를 스트리밍해 메모리가 크게 준다. 이 설정이 True면 PostgreSQL도 서버 사이드 커서가 없는 DB처럼 동작한다. 서버 사이드 커서가 없는 DB 중 MySQL은 드라이버가 결과 전체를 먼저 메모리에 올리므로 파이썬 쪽 객체·캐시만 줄고, SQLite는 `fetchmany()`로 `chunk_size`만큼씩 가져온다.

<br>

### 6. 지연 평가가 만드는 실무 함정

**함정 ① 만든 시점과 평가 시점의 불일치** — QuerySet은 평가되는 순간의 DB 상태를 읽는다. 서비스 함수가 QuerySet을 반환하고 트랜잭션 블록을 벗어난 뒤 뷰·템플릿에서 평가하면, 의도한 시점·트랜잭션과 다른 곳에서 쿼리가 실행된다. 락을 거는 `select_for_update()`를 autocommit 상태에서 평가하면 `TransactionManagementError`가 난다 (unit04 참고).

**함정 ② 뷰 밖으로 새어 나가는 지연 쿼리** — 시리얼라이저·템플릿에서 평가되면 쿼리 실행 위치가 흩어져 성능 분석이 어렵다. 경계를 넘길 때는 `list()`로 평가하거나 반환 타입을 정한다.

**함정 ③ `bool()` 검사** — `if qs:`는 전체를 조회한다. 결과를 이어서 쓰지 않을 거라면 `exists()`가 옳다.

**함정 ④ QuerySet을 모듈·클래스 변수에 저장해 재사용** — 한 번 평가되면 `_result_cache`가 프로세스 수명 동안 남아, 이후 요청이 낡은 결과를 본다. 평가 시점마다 새 QuerySet을 만들어야 한다.

```python
ACTIVE = Product.objects.filter(is_active=True)   # 모듈 레벨: 한 번 평가되면 결과가 굳음

def active_products():
    return Product.objects.filter(is_active=True)   # 호출마다 새 QuerySet
    # 또는 ACTIVE.all() — 캐시가 비어 있는 새 복사본
```

Django의 제네릭 뷰도 클래스 속성 `queryset`을 그대로 쓰지 않고 `get_queryset()`에서 `queryset.all()`로 새 QuerySet을 만들어 쓴다.

> 💡 Django 4.1 이상에서는 `async for post in qs`, `await qs.afirst()` 같은 **비동기 평가 메서드**가 추가되었다. 지연 평가 규칙은 같으며, 비동기 뷰에서 동기 평가(`list(qs)`)를 하면 `SynchronousOnlyOperation` 예외가 발생한다 (unit09 참고).

<br>

### 7. 정리 — 흔한 오해

| **오해**                              | **실제**                                                       | **이유**                                         |
| ------------------------------------- | -------------------------------------------------------------- | ------------------------------------------------ |
| `filter()`를 여러 번 쓰면 쿼리도 여러 번 나간다 | 평가 시 SQL 1회로 합쳐진다                           | 체이닝은 새 QuerySet만 만든다                    |
| `qs[0]`을 두 번 불러도 한 번만 쿼리된다 | 매번 `LIMIT` 쿼리가 나간다                                   | 부분 결과는 캐시에 넣지 않는다                   |
| `qs.filter(...)`는 기존 캐시를 이어받는다 | 처음부터 다시 평가한다                                      | 캐시는 QuerySet 객체 단위다                      |
| `qs[:10]`은 10개를 가져온다           | 평가 전에는 `LIMIT 10`이 붙은 QuerySet일 뿐이다                | 슬라이스는 새 QuerySet을 반환한다                |
| `iterator()`면 어떤 DB에서도 메모리가 준다 | 서버 사이드 커서를 쓰는 DB(Oracle, `DISABLE_SERVER_SIDE_CURSORS`=False인 PostgreSQL)에서만 DB가 스트리밍한다. 그 외에는 DB 쪽 스트리밍이 없다 | MySQL은 드라이버가 결과 전체를 먼저 메모리에 받고, SQLite는 `fetchmany()`로 `chunk_size`만큼씩 가져온다 |

조회 최적화(`select_related`·`prefetch_related`·`only`·`annotate`)는 unit03에서 이어서 다룬다.
