## 요청·응답 사이클과 미들웨어

**미들웨어(Middleware)** 는 Django가 요청을 뷰에 넘기기 전과 응답을 돌려주기 전에 **모든 요청에 공통으로 끼어드는 층**이다. 인증 확인·로깅·보안 헤더를 뷰마다 복붙하면 뷰가 100개일 때 100곳을 고쳐야 하고, 하나만 빠뜨려도 구멍이 된다. 미들웨어는 이 공통 처리를 한곳에 모으되, 실행 순서가 곧 의존 관계라서 순서를 정확히 알아야 한다.

<br>

### 1. 요청·응답 사이클 전체 흐름

Django는 WSGI 또는 ASGI 서버(gunicorn, uvicorn 등) 위에서 동작한다. 서버가 요청을 넘기면 Django의 **핸들러**가 `HttpRequest`를 만들고, 미들웨어 체인 → URL 라우팅 → 뷰 순으로 처리한다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-django/unit01/onion-order.png" width="100%">

- **요청 단계**: `MIDDLEWARE`에 적힌 순서대로 **위에서 아래로** 통과한다
- **응답 단계**: 뷰가 만든 응답이 **아래에서 위로** 같은 길을 거슬러 올라간다
- 뷰는 `HttpResponse`를 반환해야 하며, 템플릿 렌더링 결과도 DRF의 `Response`도 결국 `HttpResponse`의 하위 클래스다

> 💡 `HttpRequest`는 사이클 동안 **하나만 만들어 공유**된다. 미들웨어가 붙인 속성(`request.session`, `request.user`)을 이후 미들웨어와 뷰가 그대로 쓴다.

<br>

### 2. 미들웨어의 구조

### 2-1. 기본 형태

미들웨어는 `get_response`를 인자로 받는 **호출 가능 객체**다. `__init__`은 웹 서버가 시작될 때 **한 번**, `__call__`은 **요청마다** 실행된다.

```python
import time
import logging

logger = logging.getLogger(__name__)


class TimingMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response  # 다음 미들웨어 또는 뷰

    def __call__(self, request):
        start = time.perf_counter()           # 요청 단계: 뷰 실행 전
        response = self.get_response(request)  # 다음 단계로 위임
        elapsed_ms = (time.perf_counter() - start) * 1000  # 응답 단계
        response["X-Elapsed-Ms"] = f"{elapsed_ms:.1f}"
        logger.info("%s %s %.1fms", request.method, request.path, elapsed_ms)
        return response
```

- `get_response(request)` **호출 전** 코드가 요청 단계, **호출 후** 코드가 응답 단계다
- `get_response`는 다음 미들웨어의 `__call__`이고, 마지막 미들웨어의 것은 URL 라우팅과 뷰 실행을 맡는 핸들러 내부 함수다
- `settings.py`의 `MIDDLEWARE`에 경로 문자열로 등록한다

<br>

### 2-2. 양파 구조와 실행 순서

기동 시 Django는 `MIDDLEWARE`를 **역순으로** 순회하며 `M3(뷰)`, `M2(M3)`, `M1(M2)`처럼 서로를 감싸 인스턴스를 만든다. 그래서 실행할 때는 리스트 순서대로 바깥에서 안쪽으로 들어간다(양파 구조). 각 미들웨어가 요청·응답 단계에서 한 줄씩 출력한다면 이렇게 찍힌다.

```
MIDDLEWARE = [M1, M2, M3]

M1 요청 →
M2 요청 →
M3 요청 →
view 실행
M3 ← 응답
M2 ← 응답
M1 ← 응답
```

**순서가 곧 의존성이다.** `AuthenticationMiddleware`는 `request.session`이 필요하므로 `SessionMiddleware` **아래**에 있어야 한다. 순서를 바꾸면 요청이 `AuthenticationMiddleware`에 들어오는 순간 세션이 없어서 `ImproperlyConfigured`가 발생하고(Django 5.2 소스 기준), 이 미들웨어를 지나는 모든 요청이 실패한다.

```
MIDDLEWARE = [Auth, Session]  (순서 뒤바뀜)

Auth 요청 →  request에 session 속성 없음 → ImproperlyConfigured → 500 응답
Session 요청 →  (도달하지 못함)
```

<br>

### 3. 단계별 훅(Hook)

`__call__`로 대부분 처리되지만, 더 세밀한 개입 지점을 위해 Django가 특수 메서드를 호출해 준다.

| **훅** | **호출 시점** | **반환값** |
| --- | --- | --- |
| **`process_view`** | URL 라우팅 후, **뷰 실행 직전** | `None`(계속) 또는 `HttpResponse`(뷰 건너뜀) |
| **`process_exception`** | **뷰가** 예외를 던졌을 때 | `None`(다음 미들웨어로) 또는 `HttpResponse` |
| **`process_template_response`** | 뷰가 `render()` 메서드가 있는 응답(`TemplateResponse`)을 반환했을 때 | 응답 객체 (렌더링 전이라 템플릿·컨텍스트 수정 가능) |

- `process_view`는 요청 단계라서 **위→아래**, `process_exception`·`process_template_response`는 응답 단계라서 **아래→위** 순서로 호출된다
- `process_view`가 `HttpResponse`를 반환하면 뷰를 호출하지 않고, 그 응답은 **모든** 미들웨어의 응답 단계를 거친다. 모든 미들웨어의 요청 단계가 끝난 뒤에 호출되기 때문이다

```python
class BlockBannedIPMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        return self.get_response(request)

    def process_view(self, request, view_func, view_args, view_kwargs):
        if getattr(view_func, "public", False):
            return None  # 라우팅이 끝나 어떤 뷰가 실행될지 알 수 있음
        if request.META.get("REMOTE_ADDR") in BANNED_IPS:
            return HttpResponseForbidden("차단된 IP입니다.")
        return None

    def process_exception(self, request, exception):
        if isinstance(exception, PermissionDenied):
            return JsonResponse({"detail": "권한 없음"}, status=403)
        return None  # 다른 예외는 다음 미들웨어로 전파
```

> 💡 `process_view`는 **뷰 함수 객체를 받는다**는 점이 `__call__`과 다르다. CSRF 검사가 `@csrf_exempt` 뷰를 건너뛰는 것도 `process_view`에서 `view_func`의 `csrf_exempt` 속성을 확인하기 때문이다.

<br>

### 4. 단락(Short-circuit)과 예외 처리

### 4-1. 단락

어떤 미들웨어가 `get_response`를 호출하지 않고 바로 응답을 반환하면 **그 안쪽 미들웨어와 뷰는 요청을 보지 못한다**.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-django/unit01/short-circuit.png" width="100%">

응답은 요청이 지나온 바깥쪽 층만 거친다. M2가 401을 반환하면 출력은 `M1 요청 → M2 요청 → M1 ← 응답`이 되고 M3와 뷰는 찍히지 않는다.

<br>

### 4-2. 예외 흐름

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-django/unit01/exception-flow.png" width="100%">

- Django는 `get_response` 호출 앞뒤(각 층 사이)에서 예외를 응답으로 바꾼다. `Http404`는 404, `PermissionDenied`는 403, `BadRequest`·`SuspiciousOperation`은 400, 그 밖의 예외는 500이다
- 그래서 **`__call__`에서 `get_response`를 `try/except`로 감싸도 뷰의 예외는 잡히지 않는다**. 예외 객체가 아니라 이미 변환된 응답이 돌아오기 때문이다
- `process_exception`은 뷰(와 `TemplateResponse`의 `render`)에서 난 예외에만 호출된다. 다른 미들웨어가 낸 예외는 응답으로 변환되어 다음 미들웨어에 전달될 뿐이다
- 한 미들웨어가 응답을 반환하면 그보다 **바깥쪽의** `process_exception`은 호출되지 않는다

> ⚠️ 응답이 돌아왔다고 성공은 아니다. 변환된 응답은 `status_code`가 404·403·400·500 등이므로 응답 단계 코드는 상태 코드를 확인해야 한다.

**공통 처리를 어디에 둘 것인가**

| **방식** | **잡는 범위** | **한계** |
| --- | --- | --- |
| **`__call__` 안 `try/except`** | 자기 코드(응답 후처리 등)의 예외만 | `get_response`의 예외는 변환되어 도달하지 않음 |
| **`process_exception`** | 모든 뷰의 예외를 한곳에서 응답으로 변환 | 뷰 예외만 대상, 특정 뷰만 골라 처리하기 번거로움 |
| **뷰 데코레이터** | 붙인 뷰에서 예외·권한 등을 직접 처리 | 붙이는 걸 빠뜨릴 수 있고, 모든 뷰에 반복해야 함 |

공통 정책(로깅·표준 에러 응답)은 미들웨어, 특정 뷰의 규칙은 데코레이터로 나눈다. 로깅만 필요하면 `process_exception`에서 기록하고 `None`을 반환해 다음 처리로 넘긴다.

<br>

### 5. 세션 인증을 만드는 두 미들웨어

`SessionMiddleware`와 `AuthenticationMiddleware`는 분업으로 `request.user`를 만든다. 로그인·권한 설계는 unit06을 참고하고, 여기서는 요청 사이클 안의 동작만 본다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-django/unit01/session-auth-flow.png" width="100%">

| **미들웨어** | **요청 단계** | **응답 단계** |
| --- | --- | --- |
| **SessionMiddleware** | 쿠키의 세션 키로 `request.session` 부착 | 세션이 수정됐고 비어 있지 않으면 저장 후 쿠키 설정 (응답이 500이면 저장 안 함) |
| **AuthenticationMiddleware** | `request.user`를 `SimpleLazyObject`로 부착 | 하는 일 없음 |

- 쿠키에는 **세션 ID만** 들어 있고 데이터는 서버 저장소에 있다(쿠키 기반 세션 백엔드 제외). 세션 데이터를 바꾸지 않으면 Django는 세션 쿠키도 보내지 않는다
- (Django 소스 기준) `login()`은 세션에 사용자 PK(`_auth_user_id`), 인증 백엔드 경로, 비밀번호 기반 세션 해시를 저장한다. 요청 때 `get_user()`가 이 값을 읽어 사용자를 조회하고 해시가 맞는지 검증한다
- `request.user`가 **지연(lazy)** 인 이유: 사용자 조회는 세션 저장소 읽기와 DB 쿼리를 부른다. 인증이 필요 없는 뷰(헬스 체크 등)까지 모든 요청에서 쿼리를 치르지 않도록, 속성에 처음 접근할 때 `get_user()`를 실행하고 결과를 `request._cached_user`에 캐시한다(Django 소스 기준)

<br>

### 6. 기본 미들웨어의 역할과 권장 순서

`startproject`로 만든 Django 5.x 프로젝트는 아래 순서로 등록된다.

| **미들웨어** | **역할** | **위치 이유** |
| --- | --- | --- |
| **SecurityMiddleware** | HTTPS 리다이렉트, HSTS 등 보안 헤더 | SSL 리다이렉트를 켜면 **맨 위**: 불필요한 미들웨어를 거치지 않게 함 |
| **SessionMiddleware** | 쿠키에서 세션 로드, 응답에 저장 | Auth보다 위: `request.session` 제공 |
| **CommonMiddleware** | `APPEND_SLASH` 등 URL 정규화 | 라우팅 전 |
| **CsrfViewMiddleware** | CSRF 토큰 검사 (`process_view`에서 수행) | CSRF 통과를 전제하는 뷰 미들웨어보다 위. 로그인을 수행하는 인증 미들웨어보다도 위 |
| **AuthenticationMiddleware** | `request.user` 채움 (지연) | Session 아래 필수 |
| **MessageMiddleware** | 1회성 플래시 메시지 | Session 아래 (세션 저장소 사용) |
| **XFrameOptionsMiddleware** | `X-Frame-Options` 헤더로 클릭재킹 방지 | 응답 헤더만 추가 |

- CSRF 토큰은 기본적으로 **쿠키**에 저장된다. `CSRF_USE_SESSIONS=True`로 세션에 저장할 때만 `SessionMiddleware`가 `CsrfViewMiddleware`보다 위여야 한다
- Django 5.1부터 모든 뷰에 로그인을 강제하는 `LoginRequiredMiddleware`를 쓸 수 있고, `AuthenticationMiddleware` **아래**에 둔다
- 직접 만든 미들웨어는 "무엇에 의존하는가"로 위치를 정한다. `request.user`가 필요하면 Auth 아래, 모든 요청을 일찍 차단해야 하면 위쪽에 둔다

<br>

### 7. 요청 단위 상태와 설계 예

### 7-1. 요청별 상태는 어디에 두나

미들웨어 인스턴스는 기동 시 한 번 만들어지고 **동시에 처리되는 모든 요청이 공유**한다(프로세스마다 하나).

| **저장 위치** | **공유 범위** | **안전한가** |
| --- | --- | --- |
| **`self.xxx` (인스턴스 속성)** | 모든 요청 | ❌ 동시 요청의 값이 서로 덮어씀 |
| **`__call__`의 지역 변수** | 한 호출 | ✅ |
| **`request.xxx`** | 한 요청 (하위 미들웨어·뷰로 전달) | ✅ |
| **`contextvars.ContextVar`** | 한 실행 흐름(스레드·코루틴) | ✅ `request`를 받지 못하는 로깅 필터 등에 사용 |

비동기 환경에서는 한 스레드가 여러 요청을 번갈아 처리하므로 thread-local로는 요청이 분리되지 않는다. `ContextVar`를 쓴다.

<br>

### 7-2. 요청 ID 발급과 로그 연동

```python
import uuid
from contextvars import ContextVar

request_id_var = ContextVar("request_id", default="-")


class RequestIdMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # 앞단(로드밸런서·게이트웨이)이 준 ID가 있으면 이어 쓰고, 없으면 발급
        rid = request.headers.get("X-Request-ID") or uuid.uuid4().hex
        request.request_id = rid
        token = request_id_var.set(rid)
        try:
            response = self.get_response(request)
        finally:
            request_id_var.reset(token)
        response["X-Request-ID"] = rid
        return response
```

- **맨 위**에 두어야 안쪽 모든 미들웨어·뷰의 로그에 ID가 붙고, `TimingMiddleware`보다 바깥이라 로그 한 줄에 ID와 시간이 같이 남는다
- `logging.Filter`가 `request_id_var.get()`을 레코드에 넣으면 포맷터에서 `%(request_id)s`로 출력된다
- 외부에서 온 헤더 값은 길이를 제한하거나 검증해서 쓴다(로그 오염 방지)

<br>

### 7-3. 시간 측정이 어긋나는 경우

`TimingMiddleware`가 재는 시간은 `get_response`가 **응답 객체를 돌려줄 때까지**다.

- **`StreamingHttpResponse`**: 본문은 응답이 클라이언트로 전송될 때 순회(iterate)된다. 그래서 위 방식은 본문 생성·전송 시간을 빼고 잰다. 대응은 `streaming_content`를 감싸서 **소진된 시점**에 로그를 남기는 것이다
- **비동기 경로**: 재는 값은 CPU가 아니라 **경과 시간**이라 `await` 대기도 포함한다. ASGI에서 동기 전용 미들웨어는 어댑터를 거치므로 그 전환 비용도 섞인다

```python
def _timed(chunks, start, request):
    yield from chunks                      # 비동기 응답이면 async for로 감싸야 함 (response.is_async)
    logger.info("%s 스트림 완료 %.1fms", request.path, (time.perf_counter() - start) * 1000)

# __call__ 안: if response.streaming: response.streaming_content = _timed(response.streaming_content, start, request)
```

<br>

### 8. 동기·비동기 미들웨어

Django 3.1부터 미들웨어가 동기·비동기 경로를 모두 지원할 수 있다. `sync_capable`(기본 `True`)·`async_capable`(기본 `False`) 클래스 속성으로 선언한다. 둘 다 `True`면 Django가 요청을 변환하지 않고 그대로 넘기고, 맞지 않으면 **성능 비용을 치르고** 자동으로 변환한다.

```python
from asgiref.sync import iscoroutinefunction, markcoroutinefunction


class HybridMiddleware:
    sync_capable = True
    async_capable = True

    def __init__(self, get_response):
        self.get_response = get_response
        if iscoroutinefunction(get_response):
            markcoroutinefunction(self)  # 비동기 경로임을 표시

    def __call__(self, request):
        if iscoroutinefunction(self):
            return self.__acall__(request)
        return self.get_response(request)

    async def __acall__(self, request):
        return await self.get_response(request)
```

> ⚠️ 체인 중간에 동기 전용 미들웨어가 있으면 그 지점마다 변환이 일어나 비동기 뷰의 이점이 줄고, 하이브리드 미들웨어도 동기 모드로 호출될 수 있다. 자세한 혼용 규칙은 unit09를 참고한다.

<br>

### 9. 면접·실무 체크포인트

| **질문** | **핵심 답변** |
| --- | --- |
| **미들웨어 실행 순서는?** | 요청은 `MIDDLEWARE` **위→아래**, 응답·예외는 **아래→위**. 단락하면 안쪽은 생략 |
| **뷰의 예외를 미들웨어에서 잡으려면?** | `__call__`의 `try/except`가 아니라 **`process_exception`**. `get_response`는 예외를 이미 응답으로 변환해 돌려줌 |
| **Auth가 Session 아래여야 하는 이유는?** | `request.session`에 의존. 순서를 바꾸면 `ImproperlyConfigured`. 순서는 곧 **의존성** |
| **`request.user`가 lazy인 이유는?** | 처음 쓸 때만 세션 읽기·사용자 조회를 해서, 인증이 필요 없는 요청의 쿼리를 아낌 |
| **`__init__`은 언제, 요청별 상태는?** | 기동 시 1회. 요청별 상태는 `self`가 아니라 지역 변수·`request`·`ContextVar`에 둠 |

- 미들웨어는 **모든 요청에 공통인 횡단 관심사**에만 쓰고, 특정 뷰의 규칙은 데코레이터나 DRF의 인증·권한 클래스(unit06 참고)로 처리한다
- 미들웨어에서 DB를 조회하면 **모든 요청**에 쿼리가 늘어나므로 `SimpleLazyObject`처럼 지연시키거나 캐시한다
