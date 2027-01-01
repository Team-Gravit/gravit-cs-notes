## 동기와 비동기 혼용

Django는 3.0에서 ASGI를, 3.1에서 비동기 뷰를, 4.1부터 비동기 ORM 인터페이스를 도입하며 **동기 코드와 비동기 코드가 한 프로젝트 안에 공존**하는 구조가 되었다. 문제는 그 경계다 — 비동기 뷰에서 동기 ORM을 부르면 예외가 나고, 동기 미들웨어 하나가 비동기 뷰의 이점을 지우며, 블로킹 호출 하나가 이벤트 루프 전체를 멈춘다. 이 유닛은 ASGI·async view·`sync_to_async`의 동작 원리와 혼용 규칙, 문제가 생겼을 때 찾는 방법을 다룬다.

<br>

### 1. WSGI vs ASGI

| **항목**      | **WSGI**                                       | **ASGI**                                             |
| ------------- | ---------------------------------------------- | ---------------------------------------------------- |
| **처리 모델** | 요청 1개 = 워커 스레드/프로세스 1개, **동기**   | 이벤트 루프 위 **코루틴**으로 다수 요청 동시 처리      |
| **진입점**    | `wsgi.py` → `get_wsgi_application()`           | `asgi.py` → `get_asgi_application()`                 |
| **서버**      | gunicorn, uWSGI                                | uvicorn, daphne, hypercorn, gunicorn + uvicorn 워커    |
| **프로토콜**  | HTTP만                                         | HTTP + **WebSocket** 등 장기 연결(channels)           |
| **비동기 뷰** | 동작은 하지만 호출마다 일회용 이벤트 루프에서 실행되어 성능 손해가 있고 효율적인 장기 요청이 불가 | 네이티브 실행                          |
| **동기 뷰**   | 네이티브 실행                                  | 스레드로 전환해 실행 (Django가 동기 호출 방식을 에뮬레이트) |

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-django/unit09/wsgi-vs-asgi.png" width="100%">

- 위 그림에서 볼 것: WSGI는 **워커 수가 곧 동시 처리 수**이고, ASGI는 I/O를 기다리는 요청이 루프를 양보하는 만큼 겹쳐 처리한다
- 이점은 **I/O 대기가 긴 요청**(외부 API 여러 개 호출, 장기 연결)에서 나타난다. CPU 위주 작업은 루프를 점유하므로 비동기로 바꿔도 빨라지지 않고, 프로세스를 늘리거나 태스크 큐로 분리해야 한다 (GIL은 lang-python unit01 참고)

> 💡 "ASGI로 바꾸면 무조건 빨라지나요?"는 **아니다**. Django 4.1 릴리스 노트는 비동기 ORM이 하부 DB 연산은 그대로 동기이고 `sync_to_async()`를 감싸 주는 인터페이스라고 밝힌다. 요청 대부분이 DB 쿼리 몇 개로 끝나는 CRUD API라면 처리량 차이가 거의 없고, 외부 HTTP 호출을 병렬화하거나 WebSocket이 필요할 때 비로소 의미가 있다.

<br>

### 2. 비동기 뷰와 이벤트 루프 블로킹

- `async def`로 선언하면 Django가 코루틴 함수로 인식해 ASGI 핸들러에서 직접 `await`한다
- 클래스 기반 뷰는 `get`·`post` 등 **핸들러 메서드가 모두 async**여야 한다. 섞으면 `ImproperlyConfigured`

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-django/unit09/loop-block.png" width="100%">

> ⚠️ **블로킹 호출은 루프 전체를 멈춘다**: 비동기 뷰 안의 `requests.get()`·`time.sleep()`·동기 파일 I/O는 그 워커가 처리하는 **모든 요청**을 멈춘다. 동기 뷰의 블로킹은 그 스레드 하나만 막는다는 점이 다르다.

값으로 따라가 보자. 뷰 A가 `time.sleep(2)`를 t=0에 호출하고, 무관한 뷰 B 요청이 t=0.5에 도착한다고 하자.

| **시각** | **async 뷰의 `time.sleep`**                       | **`await asyncio.sleep`로 바꾼 경우**     |
| -------- | ------------------------------------------------- | ----------------------------------------- |
| t=0      | A가 루프를 점유                                   | A가 대기에 들어가며 루프 양보              |
| t=0.5    | B 도착, **처리 못 하고 대기**                     | B 도착, 즉시 처리 시작                    |
| t=2.0    | A 반환 → 그제서야 B 시작 (B 지연 ≥ 1.5초)         | A 재개·반환 (B는 이미 끝남)                |

<br>

### 3. 여러 외부 호출의 병렬화

같은 "외부 API 여러 개 호출"도 뷰 종류에 따라 병렬화 수단이 다르다.

| **항목**        | **동기 뷰 + 스레드풀**                       | **비동기 뷰 + gather**                        |
| --------------- | -------------------------------------------- | --------------------------------------------- |
| **동시 실행 단위** | 스레드 (호출 수만큼 스레드 생성·전환 비용)    | 코루틴 (한 스레드에서 전환, 비용 작음)         |
| **동시성 한계** | `max_workers`                                | 루프가 감당하는 만큼 → **직접 제한해야 함**    |
| **블로킹 호출** | 그 스레드만 막음 (`requests` 사용 가능)       | 루프 전체를 막음 (비동기 클라이언트 필수)      |

```python
# 동기 뷰: 스레드풀로 병렬화
def dashboard(request):
    with ThreadPoolExecutor(max_workers=2) as pool:
        weather, news = pool.map(lambda u: requests.get(u, timeout=3), URLS)

# 비동기 뷰: gather로 병렬화
async def dashboard(request):
    async with httpx.AsyncClient(timeout=3) as client:
        weather, news = await asyncio.gather(*(client.get(u) for u in URLS))
```

**gather 중 하나가 실패하면** (Python 문서 기준)

| **상황**                      | **동작**                                                     | **대응**                                  |
| ----------------------------- | ------------------------------------------------------------ | ----------------------------------------- |
| **기본 (`return_exceptions=False`)** | 첫 예외가 `await` 쪽으로 즉시 전파, 나머지는 **취소되지 않고 계속 실행** | 결과가 필요 없으면 직접 취소하거나 `TaskGroup` |
| **`return_exceptions=True`**  | 예외가 결과 리스트에 값으로 섞여 들어옴                       | `isinstance(r, Exception)`으로 부분 실패 처리 |
| **gather 자체가 취소됨**      | 아직 끝나지 않은 하위 작업도 모두 취소                        | 타임아웃은 `asyncio.timeout()`(3.11+)      |
| **`TaskGroup` (3.11+)**       | 하나가 실패하면 나머지를 취소하고 `ExceptionGroup`으로 모아 raise | 전부 성공해야 의미 있는 호출에 적합        |

**동시 요청이 너무 많으면** 상대 서버에 과부하·rate limit이 걸리고 클라이언트 쪽 커넥션과 파일 디스크립터가 늘어난다. gather로 한꺼번에 내보내지 말고 `asyncio.Semaphore` 같은 수단으로 동시 호출 수에 상한을 둔다.

<br>

### 4. ORM과 SynchronousOnlyOperation

Django ORM은 이벤트 루프가 실행 중인 스레드에서 **동기 쿼리 실행을 감지하면 `SynchronousOnlyOperation`을 던진다**. DB 커넥션이 스레드에 묶여 있고 동기 드라이버가 루프를 블로킹하기 때문이다.

```python
# 안티패턴: 비동기 뷰에서 동기 ORM 평가
async def post_list(request):
    posts = list(Post.objects.all())      # SynchronousOnlyOperation!

# 개선 ①: 비동기 ORM 인터페이스 (4.1+)
async def post_list(request):
    posts = [p async for p in Post.objects.select_related("author")]
    total = await Post.objects.acount()

# 개선 ②: 동기 함수를 스레드로 감싸기
@sync_to_async
def load_posts():
    return list(Post.objects.select_related("author"))
```

| **동기 API**               | **비동기 API**                     | **비고**                                  |
| -------------------------- | ---------------------------------- | ----------------------------------------- |
| `for p in qs`              | `async for p in qs`                | 지연 평가 규칙은 동일 (unit02)             |
| `qs.get()` / `.first()`    | `await qs.aget()` / `.afirst()`    | `.count()`·`.exists()`도 `a` 접두어         |
| `Model.objects.create()`   | `await Model.objects.acreate()`    |                                           |
| `obj.save()` / `.delete()` | `await obj.asave()` / `.adelete()` | 4.2+                                      |
| `obj.author` (FK 지연 로딩) | **비동기 버전 없음**               | `select_related`로 미리 로드하거나 `sync_to_async`로 감쌈 |
| `transaction.atomic()`     | **비동기 지원 없음**               | 동기 함수로 묶어 `sync_to_async` (6절)     |

FK 지연 로딩은 값을 따라가면 함정이 보인다.

```python
post = await Post.objects.afirst()                         # author는 아직 안 읽음
post.author                                                 # 지연 로딩 → 동기 쿼리 → SynchronousOnlyOperation
post = await Post.objects.select_related("author").afirst() # JOIN 결과로 author가 이미 채워짐
post.author                                                 # 쿼리 없이 접근, 정상
```

> ⚠️ `DJANGO_ALLOW_ASYNC_UNSAFE`는 이 검사를 끄는 환경 변수다. Django 문서는 동시 접근이 있으면 **데이터 손상·유실**이 생길 수 있으니 운영에서 쓰지 말라고 경고한다. Jupyter처럼 루프가 항상 떠 있는 환경용 우회다.

<br>

### 5. sync_to_async와 async_to_sync

두 세계를 잇는 어댑터는 `asgiref`가 제공한다.

| **함수**                | **방향**                       | **동작**                                                                          |
| ----------------------- | ------------------------------ | --------------------------------------------------------------------------------- |
| **`sync_to_async(fn)`** | 비동기 코드에서 동기 함수 호출 | 동기 함수를 스레드에서 실행하고 코루틴으로 감쌈                                    |
| **`async_to_sync(fn)`** | 동기 코드에서 비동기 함수 호출 | `sync_to_async`로 넘어온 동기 코드라면 바깥쪽 비동기 코드의 루프에서, 아니면 호출 하나를 위한 새 루프를 만들어 실행. 어느 쪽이든 호출한 코드와 다른 스레드에서 실행 |

**`thread_sensitive` 인자**: 동기 함수를 어느 스레드에서 돌릴지 정한다.

| **값**             | **실행 위치**                                                    | **용도**                               |
| ------------------ | ---------------------------------------------------------------- | -------------------------------------- |
| **`True`(기본)**   | 같은 컨텍스트의 호출이 **한 스레드에서 차례로** 실행 (컨텍스트마다 `max_workers=1` 실행기) | ORM·DB 커넥션처럼 스레드에 묶인 자원      |
| **`False`**        | 스레드 풀의 아무 스레드에서나 실행                                | 스레드 상태와 무관한 순수 계산·동기 I/O  |

- Django의 `ASGIHandler`는 요청마다 `ThreadSensitiveContext`를 열어, 한 요청 안의 동기 코드(동기 뷰·동기 미들웨어·`sync_to_async`)가 같은 스레드에서 순차 실행된다. 그래서 `gather`로 ORM 호출 여러 개를 묶어도 한 줄로 서고, ORM 위주 뷰에서 async 이득이 작다
- `False`는 asgiref 소스 기준으로 asyncio 루프의 **기본 실행기**에서 돈다(Django 문서는 "새 스레드"라고 서술). 이 실행기의 `max_workers` 기본값이 `min(32, cpu+4)`(Python 3.8~3.12, 3.13부터는 `process_cpu_count()` 기준)라서, **`False` 호출의 동시 실행은 이 값이 상한**이다
- 반면 `True`는 이 상한과 무관하게 요청마다 스레드가 따로 생긴다. 동기 코드가 많은 서비스의 실제 한계는 동시 요청 수만큼 필요한 스레드와 DB 커넥션이다

```python
async def place_order_view(request):                 # 비동기 뷰에서 동기 서비스 호출
    order = await sync_to_async(place_order)(request.user, product_id=1)
    return JsonResponse({"id": order.id})

def sync_task():                                     # 동기 코드(예: Celery 태스크)에서 비동기 호출
    result = async_to_sync(fetch_all)(urls)
```

- `async_to_sync`는 **이미 루프가 실행 중인 스레드에서 호출하면 `RuntimeError`**("just await the async function directly"). 비동기 뷰 안의 동기 함수에서 다시 `async_to_sync`를 부르는 중첩 구조를 만들지 않는다

<br>

### 6. 트랜잭션과 비동기 I/O

Django 문서는 비동기 모드에서 트랜잭션이 아직 동작하지 않는다고 명시하고, **트랜잭션이 필요한 코드는 하나의 동기 함수로 만들어 `sync_to_async`로 호출**하라고 안내한다. 이때 `atomic` 블록은 그 함수 안에서 시작하고 끝난다.

- `thread_sensitive=True`라서 함수 안의 모든 쿼리가 **같은 스레드, 같은 커넥션**에서 실행되고, 함수가 반환되면 커밋된다
- `sync_to_async` 호출을 두 번 나누면 `atomic` 블록도 둘이므로 **트랜잭션 두 개**다. 원자적이어야 하는 쿼리는 한 함수에 담는다
- 동기 함수 안이라 트랜잭션 안에서는 `await`를 쓸 수 없다. 외부 API 호출은 락과 커넥션을 쥔 채 기다리게 되므로 트랜잭션 **밖에서 먼저 `await`**하고 결과만 넘겨 쓰는 구조로 짠다 (설계 원칙은 unit04 참고)

<br>

### 7. 미들웨어·DRF·시그널·인증과의 혼용

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-django/unit09/middleware-adapt.png" width="100%">

Django는 체인에서 동기·비동기 경계가 바뀔 때마다 **자동으로 스레드 전환(adapt)** 한다 (unit01 참고). Django 문서에 따르면 전환마다 약 1밀리초의 비용이 들고, ASGI 서버와 비동기 뷰 사이에 동기 미들웨어가 있으면 예외 전파를 위해 동기 스레드를 열어 두므로 **요청당 스레드 하나가 추가**되어 비동기의 이점이 사라질 수 있다. 완전한 비동기 스택은 **동기 전용 미들웨어가 하나도 없을 때**만 얻는다.

| **구성 요소** | **비동기 지원**                                                            | **비고**                    |
| ------------- | -------------------------------------------------------------------------- | --------------------------- |
| **미들웨어**  | `async_capable`로 선언해야 전환 비용이 없음                                | 내장 미들웨어는 양쪽 지원    |
| **DRF**       | 3.15 릴리스 노트에 비동기 관련 항목 없음           | 비동기 지원 여부는 사용하는 DRF 버전 문서로 확인 |
| **시그널**    | 5.0의 `Signal.asend()`로 비동기 수신자 호출, 동기 수신자와 섞이면 자동 적응 | unit08 참고                 |
| **인증·세션** | 5.0 `aauthenticate()`·`alogin()`·`request.auser()`, 5.1 `login_required`·`permission_required`·`user_passes_test`의 async 뷰 지원과 세션 async API | unit06 참고 |

> 💡 실무에서 가장 현실적인 구성은 "**동기 Django + WSGI를 기본으로 두고**, 외부 API 병렬 호출·스트리밍·WebSocket처럼 이점이 분명한 엔드포인트만 ASGI 비동기 뷰로 분리"하는 것이다. 전체를 전환하려면 미들웨어·DRF·서드파티를 모두 검토해야 한다.

<br>

### 8. 문제 진단 — 블로킹 감지와 부하 테스트

**이벤트 루프 블로킹 감지**

- asyncio 디버그 모드: `PYTHONASYNCIODEBUG=1`, Python Development Mode(`python -X dev`), `asyncio.run(..., debug=True)` 중 하나로 켠다. 켜면 100ms를 넘긴 콜백이 로그에 남고, 임계값은 `loop.slow_callback_duration`으로 바꾼다
- 루프 지연을 지표로 보는 방법: 일정 간격으로 `sleep`하는 태스크를 하나 띄우고 **예상보다 얼마나 늦게 깨어나는지** 측정한다. 루프가 막히면 이 값이 커진다

```python
async def monitor_lag(interval=0.1):
    while True:
        start = time.perf_counter()
        await asyncio.sleep(interval)
        lag = time.perf_counter() - start - interval   # 정상이면 0에 가까움
        logger.info("loop lag %.3fs", lag)             # 메트릭으로 내보내 알람
```

**비동기로 바꿨더니 느려졌다면** — 원인 후보와 확인 방법

| **의심**                    | **확인 방법**                                                      |
| --------------------------- | ------------------------------------------------------------------ |
| 비동기 뷰 안의 블로킹 호출  | 디버그 모드 slow callback 로그, 루프 지연이 요청 수에 비례해 커지는지 |
| 동기 미들웨어의 스레드 전환 | 미들웨어 스택의 `async_capable` 확인, 미들웨어를 빼고 비교           |
| ORM 위주라 이득 없음 + 전환 비용 | 같은 엔드포인트를 동기 뷰(WSGI)와 비동기 뷰(ASGI)로 비교          |
| thread-sensitive 직렬화·DB 커넥션 한도 | 동시성을 올릴 때 처리량이 어느 지점에서 꺾이는지 확인  |

**부하 테스트 설계**: **바꾸는 변수를 하나만** 둔다(예: WSGI 동기 뷰 ↔ ASGI 비동기 뷰, 워커 수는 동일). 동시성을 단계적으로 올리며 처리량과 지연을 비교하고, 평균만 보지 말고 꼬리 지연도 본다. 블로킹이 만드는 지연은 평균에 가려진다.

<br>

### 9. 면접·실무 체크포인트

- **비동기 뷰에서 `Post.objects.all()`을 순회하면?** `SynchronousOnlyOperation`. `async for`·`aget()` 또는 `sync_to_async`로 해결
- **Django의 비동기 ORM은 진짜 비동기인가?** 4.1 릴리스 노트 기준 `sync_to_async`를 감싼 인터페이스이고 하부 DB 연산은 동기
- **`thread_sensitive=True`의 의미?** 동기 호출을 한 스레드에서 차례로 실행해 커넥션·트랜잭션 같은 스레드 종속 상태를 보호. `False`는 스레드 풀 어디서나 실행되어 풀 크기가 상한
- **gather 중 하나가 실패하면?** 첫 예외가 전파되고 나머지는 계속 실행. 부분 실패 허용은 `return_exceptions=True`
- **외부 호출을 트랜잭션 안에 두면?** 응답 시간만큼 락·커넥션을 쥠 → 외부 I/O는 트랜잭션 밖에서 먼저 (unit04 참고)
