## 인증과 권한

**인증(Authentication)** 은 "누구인가"를 확인하는 것이고, **인가(Authorization, 권한)** 는 "무엇을 할 수 있는가"를 판단하는 것이다. 둘을 나눠 두면 세션에서 토큰으로 인증 방식을 바꿔도 권한 정책은 그대로 둘 수 있다. Django는 `django.contrib.auth`로 사용자 모델·인증 백엔드·모델 단위 권한을 제공하고, DRF는 그 위에 인증 클래스와 권한 클래스를 얹어 API 요청 단위로 검사한다. 이 유닛은 **Custom User Model 설계**, **로그인 처리와 인증 백엔드**, **Permission 클래스** 구현에 집중한다. 세션·JWT 자체의 원리는 web-security 과목 unit06, CSRF 공격의 원리는 web-security 과목 unit04를 참고할 것.

<br>

### 1. 인증과 권한의 처리 흐름

Django의 `AuthenticationMiddleware`는 세션에서 사용자를 찾아 `request.user`에 붙인다. DRF는 이와 별개로 `APIView.initial()`에서 **인증 → 권한 → 스로틀** 순서로 검사한 뒤 뷰 본문을 실행하며, 이 단계에서 자신의 `authentication_classes`를 돌려 `request.user`를 다시 확정한다 (unit01 참고).

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-django/unit06/auth-permission-flow.png" width="100%">

그림에서 볼 곳은 두 가지다. 거부는 ①②⑤ 세 곳에서 생기고, **객체 단위 검사(⑤)는 뷰 본문이 `get_object()`를 호출해야만** 일어난다.

<br>

### 2. 401과 403을 가르는 기준

권한 검사에서 거부되면 DRF는 `permission_denied()`에서 예외를 고른다. 인증 클래스가 설정돼 있는데 성공한 것이 하나도 없으면 `NotAuthenticated`, 그 외에는 `PermissionDenied`다. `NotAuthenticated`는 다시 `handle_exception()`에서 **첫 번째 인증 클래스의 `authenticate_header()`가 값을 돌려줄 때만** 401(+`WWW-Authenticate` 헤더)이 되고, 값이 없으면 403으로 바뀐다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-django/unit06/401-vs-403.png" width="100%">

- 기준은 **첫 번째** 인증 클래스뿐이다. `[SessionAuthentication, JWTAuthentication]` 순서면 헤더를 낼 수 없는 세션 방식이 첫째라 JWT 클라이언트도 403을 받는다
- `authentication_classes = []`이면 `request.user`가 `AnonymousUser`로 남아 `IsAuthenticated`는 항상 실패하고, 인증 클래스가 없어 `WWW-Authenticate` 헤더를 낼 수 없으므로 응답은 항상 403이다
- 이미 인증된 사용자가 권한이 모자란 경우는 인증 방식과 무관하게 403이다

<br>

### 3. Custom User Model 설계

**왜 처음부터 커스텀 모델을 써야 하는가**

Django 공식 문서는 **프로젝트 시작 시점에 반드시 커스텀 사용자 모델을 설정**할 것을 강력히 권장한다. 기본 `auth.User`를 쓰다가 중간에 바꾸면 `auth_user` 테이블을 참조하는 모든 FK·M2M(그룹·권한, 관리자 로그 등)을 수동으로 옮겨야 하며, 마이그레이션 이력을 수술해야 한다.

```python
# settings.py — 첫 migrate 전에 설정해야 함
AUTH_USER_MODEL = "accounts.User"
```

> ⚠️ `AUTH_USER_MODEL`은 **첫 마이그레이션 이전**에 결정해야 한다. 이미 운영 중이라면 "테이블 이름을 `auth_user`로 맞춘 커스텀 모델 + 마이그레이션 fake" 같은 우회가 있지만 위험이 크므로, 필드가 당장 필요 없더라도 **빈 `AbstractUser` 상속 모델을 만들어 두는 것**이 표준 관행이다.

<br>

### 3-1. AbstractUser vs AbstractBaseUser

| **항목**              | **AbstractUser**                                        | **AbstractBaseUser + PermissionsMixin**                    |
| --------------------- | ------------------------------------------------------- | ---------------------------------------------------------- |
| **포함 필드**         | username, email, first/last_name, is_staff, is_active, date_joined 등 **전부** | password, last_login과 권한 필드(is_superuser, groups, user_permissions)**만**. 나머지는 직접 정의 |
| **로그인 식별자**     | 기본 username (변경 가능)                               | `USERNAME_FIELD`로 **자유롭게 지정** (이메일·전화번호 등)   |
| **매니저**            | 기본 `UserManager` 제공                                 | `BaseUserManager` 상속해 **직접 작성**                      |
| **관리자 화면·폼**    | 기본 `UserAdmin`을 직접 등록해 재사용, 생성·변경 폼은 상속해 모델만 교체 | `UserAdmin`·생성/변경 폼 커스터마이징 필요                  |
| **적합한 경우**       | 기본 구조를 유지하며 필드만 추가                        | username 없이 이메일 로그인, 필드 구성을 완전히 통제할 때   |

```python
# accounts/models.py — 이메일을 식별자로 쓰는 커스텀 모델
from django.contrib.auth.models import (
    AbstractBaseUser, BaseUserManager, PermissionsMixin)
from django.db import models


class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra):
        if not email:
            raise ValueError("이메일은 필수입니다.")
        user = self.model(email=self.normalize_email(email), **extra)
        user.set_password(password)     # 해시 저장 (평문 저장 금지)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra):
        extra.setdefault("is_staff", True)
        extra.setdefault("is_superuser", True)
        return self.create_user(email, password, **extra)


class User(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField(unique=True)
    nickname = models.CharField(max_length=30)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)  # 관리자 사이트

    objects = UserManager()

    USERNAME_FIELD = "email"          # 로그인 식별자
    REQUIRED_FIELDS = ["nickname"]    # createsuperuser가 추가로 묻는 필드
                                      # (USERNAME_FIELD·password는 넣지 않음)
```

`PermissionsMixin`은 `is_superuser`·`groups`·`user_permissions`와 `has_perm()` 계열 메서드를 제공한다. 기본 권한 백엔드(`ModelBackend`)가 이 필드들을 읽으므로, 빼면서 직접 구현하지 않으면 기본 권한 체계가 동작하지 않는다.

**사용자 모델 참조 규칙**

```python
# models.py — FK는 문자열 설정값으로
from django.conf import settings

class Post(models.Model):
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE)

# 그 외(뷰·서비스·시리얼라이저) — 모델 클래스를 바로 획득
from django.contrib.auth import get_user_model
User = get_user_model()
```

- 모델 정의에서는 `settings.AUTH_USER_MODEL`(문자열)을 쓴다. 문자열은 Django가 나중에 해석해 앱 로딩 순서나 순환 임포트에 영향받지 않는다. `get_user_model()`은 앱 레지스트리가 준비되기 전에 호출되면 `AppRegistryNotReady`가 남
- 재사용 가능한 앱·라이브러리를 만들 때 `from django.contrib.auth.models import User`를 직접 임포트하면 커스텀 모델을 쓰는 프로젝트에서 깨짐

<br>

### 4. 로그인 처리: authenticate와 login, 인증 백엔드

| **함수**                    | **하는 일**                                                         | **세션을 바꾸나** |
| --------------------------- | ------------------------------------------------------------------- | ----------------- |
| **`authenticate(**자격증명)`** | 설정된 백엔드에 자격 증명을 물어 `User`(성공) 또는 `None`(실패)을 반환 | 아니오            |
| **`login(request, user)`**  | 사용자 pk·백엔드 경로·세션 해시를 세션에 저장하고, 로그인된 사용자가 없는 세션이면 세션 키를 새로 발급(`cycle_key`)하며 다른 사용자의 세션이면 비운(`flush`) 뒤 CSRF 토큰을 회전 | 예                |

두 함수가 나뉜 이유는 **인증만 필요한 경우**가 있기 때문이다. 토큰을 발급하는 API는 `authenticate()`로 비밀번호만 확인하고 세션은 만들지 않는다. 브라우저 로그인은 `authenticate()` 다음에 `login()`을 호출해 세션을 연다.

**여러 백엔드를 등록하면** `AUTHENTICATION_BACKENDS`에 적은 **순서대로** 시도한다.

- 백엔드가 `None`을 돌려주면 다음 백엔드로 넘어가고, `User`를 돌려주면 그 사용자로 확정함
- 백엔드가 `PermissionDenied`를 발생시키면 **나머지 백엔드를 시도하지 않고** 인증을 중단함 (결과는 `None`)
- 모두 실패하면 `user_login_failed` 시그널이 발생함 (시그널 일반은 unit08 참고)

`USERNAME_FIELD="email"`로 정했다면 기본 백엔드만으로 이메일 로그인이 된다. 백엔드를 직접 쓰는 경우는 식별자를 둘 이상 받거나(이메일 또는 닉네임), 외부 SSO·API 키처럼 인증 수단이 다를 때다.

```python
# accounts/backends.py — 이메일 또는 닉네임(unique 가정)으로 로그인
from django.contrib.auth.backends import ModelBackend
from django.db.models import Q

class EmailOrNicknameBackend(ModelBackend):
    def authenticate(self, request, username=None,
                     password=None, **kwargs):
        user = User.objects.filter(
            Q(email__iexact=username) | Q(nickname=username)
        ).first()
        if user and user.check_password(password) \
                and self.user_can_authenticate(user):
            return user
        return None      # 내 소관이 아니면 None → 다음 백엔드

# settings.py — 순서가 곧 시도 순서
AUTHENTICATION_BACKENDS = [
    "accounts.backends.EmailOrNicknameBackend",
    "django.contrib.auth.backends.ModelBackend",   # 폴백
]
```

<br>

### 5. Django 권한 체계

- 모델마다 `add`·`change`·`delete`·`view` 네 가지 권한이 **자동 생성**됨 (`Permission` 테이블, 코드명 `app_label.action_modelname`)
- `Meta.permissions = [("publish_post", "게시글 발행 가능")]`로 사용자 정의 권한 추가 가능
- 사용자에게 직접 부여하거나 **그룹(Group)** 에 묶어 부여함. `user.has_perm("blog.publish_post")`로 검사함
- `ModelBackend`는 `is_active=False`인 사용자의 인증을 거부하고 `has_perm()`도 `False`로 돌려준다. 활성 슈퍼유저는 모든 권한을 가짐
- `has_perm()`이 조회한 권한은 **사용자 인스턴스에 캐시**되므로, 권한을 바꾼 뒤 같은 인스턴스로 검사하면 예전 값을 볼 수 있음 → DB에서 다시 조회한 인스턴스로 확인

> 💡 모델 단위 권한은 "이 사용자가 게시글을 수정할 수 있는가"까지만 답한다. "**자기** 게시글만 수정"처럼 **객체 단위 권한**은 Django 기본 백엔드가 지원하지 않으므로 DRF의 `has_object_permission`이나 django-guardian 같은 별도 구현이 필요하다.

<br>

### 6. DRF 권한 클래스 — 두 단계 검사

`BasePermission`의 두 메서드는 기본 구현이 모두 `True`를 돌려주며, **둘 다 통과해야** 요청이 허용된다.

| **메서드**                                 | **호출 시점**                              | **호출되지 않는 경우**                                |
| ------------------------------------------ | ------------------------------------------ | ----------------------------------------------------- |
| **`has_permission(request, view)`**        | 뷰 진입 전 (`initial()`)                   | 없음 — 항상 호출                                       |
| **`has_object_permission(request, view, obj)`** | `get_object()`가 `check_object_permissions`를 호출할 때 | **목록(list) 뷰**, `get_object()`를 안 쓰는 직접 조회 |

```python
from rest_framework import permissions


class IsOwnerOrReadOnly(permissions.BasePermission):
    message = "작성자만 수정할 수 있습니다."

    def has_permission(self, request, view):
        # 읽기는 누구나, 쓰기는 로그인 필요
        return (request.method in permissions.SAFE_METHODS
                or request.user.is_authenticated)

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        return obj.author_id == request.user.id
```

```python
class PostViewSet(viewsets.ModelViewSet):
    queryset = Post.objects.select_related("author")
    serializer_class = PostSerializer
    permission_classes = [
        permissions.IsAuthenticatedOrReadOnly & IsOwnerOrReadOnly]
```

**구체적인 요청으로 따라가기**: 글 7번의 작성자는 A이고, 로그인한 B가 `PUT /posts/7/`을 보낸다. 로그인은 되어 있으므로 `has_permission`은 통과한다. 그러나 `get_object(7)`이 가져온 글의 작성자(A)가 B와 달라 `has_object_permission`이 `False`를 돌려주고, 이미 인증된 사용자이므로 403이 된다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-django/unit06/object-permission-trace.png" width="100%">

같은 B가 `GET /posts/`(목록)를 요청하면 `has_permission`만 호출되고 통과한다. 목록 뷰는 `get_object()`를 거치지 않아 객체 검사가 일어나지 않으므로, **누구의 글을 목록에 보여 줄지는 `get_queryset()`에서 걸러야** 한다.

- DRF는 `&`·`|`(3.9부터)·`~`로 권한 클래스를 **조합**할 수 있음. 리스트에 여러 개를 나열하면 AND와 같음
- `|`는 객체 검사에서도 각 쪽의 `has_permission`과 `has_object_permission`을 **묶어서** 판단한다. 한쪽의 `has_permission`만 통과하고 다른 쪽의 객체 검사만 통과하는 조합은 허용되지 않음
- `has_object_permission`은 **`has_permission`이 통과한 뒤에만** 호출됨. 객체 검사만 구현하고 `has_permission`을 생략하면 기본값이 `True`라 뷰에는 진입함

> ⚠️ **직접 조회하면 객체 권한이 검사되지 않는다**: `get_object()` 대신 `Post.objects.get(pk=pk)`로 꺼내 쓰면 `has_object_permission`이 호출되지 않는다.

```python
@action(detail=True, methods=["post"])
def publish(self, request, pk=None):
    post = Post.objects.get(pk=pk)          # 객체 권한 우회
    post = self.get_object()                # 내부에서 검사 호출
    # 직접 조회해야 한다면:
    # self.check_object_permissions(request, post)
```

<br>

### 6-1. 내장 권한 클래스와 선택 기준

| **클래스**                        | **동작**                                                     | **적합한 상황**                                  |
| --------------------------------- | ------------------------------------------------------------ | ------------------------------------------------ |
| **AllowAny**                      | 항상 허용                                                    | 공개 API. 명시적으로 적어 의도를 드러냄           |
| **IsAuthenticated**               | 로그인 사용자만                                              | 대부분의 내부 API 기본값                          |
| **IsAuthenticatedOrReadOnly**     | 읽기는 모두, 쓰기는 로그인                                    | 게시판·댓글 등 공개 읽기 서비스                   |
| **IsAdminUser**                   | `is_staff=True`만                                            | 운영 도구 API                                     |
| **DjangoModelPermissions**        | HTTP 메서드를 모델 권한(add/change/delete)에 매핑             | 관리자 그룹별 세밀한 제어. `queryset` 속성 필요    |
| **DjangoObjectPermissions**       | 위 + 객체 단위 권한 백엔드(django-guardian 등)                | 객체 권한 백엔드를 도입한 경우                    |

- `DjangoModelPermissions`의 기본 `perms_map`은 GET·HEAD·OPTIONS에 필요한 권한이 없음(빈 리스트). 읽기에도 `view` 권한을 요구하려면 서브클래스에서 `perms_map`을 덮어씀
- 전역 기본값은 `REST_FRAMEWORK["DEFAULT_PERMISSION_CLASSES"]`로 지정함. 새 뷰에 권한 설정을 빠뜨리면 전역 기본값이 그대로 적용되므로, **기본값을 `IsAuthenticated`로 두고 공개 API만 `AllowAny`를 명시**해야 빠뜨린 실수가 "노출"이 아니라 "접근 거부"로 드러남

<br>

### 7. DRF에서의 CSRF와 토큰 인증

CSRF는 브라우저가 쿠키를 자동으로 붙이는 점을 노리므로 세션 쿠키처럼 브라우저가 자동으로 보내는 인증 정보를 쓰는 뷰에서 주로 문제가 된다. DRF의 `SessionAuthentication`은 인증에 성공하면 Django의 CSRF 검사를 강제로 적용하고, `Authorization` 헤더로 토큰을 받는 인증 클래스는 이 검사를 하지 않는다. 쿠키에 JWT를 저장하면 다시 자동 전송되므로 CSRF 대책이 필요하다. 공격 원리와 `SameSite`·토큰의 관계는 web-security 과목 unit04를, 세션과 JWT의 비교는 unit06을 참고할 것.

JWT의 수명 설계(액세스·리프레시 토큰 분리)와 서버 측 폐기 방법은 web-security 과목 unit06을 참고할 것.
> 💡 "권한 검사를 미들웨어에서 할까, 권한 클래스에서 할까"는 **적용 범위**로 결정한다. 모든 요청에 예외 없이 적용되면 미들웨어(예: Django 5.1의 `LoginRequiredMiddleware`), 뷰·객체마다 다르면 권한 클래스가 맞다. Django 5.0부터 `aauthenticate()`·`alogin()` 같은 비동기 인증 함수가, 5.1부터 `login_required` 데코레이터의 비동기 뷰 지원이 추가됐다. DRF의 인증·권한 클래스는 동기 전제이므로 비동기 뷰와 섞는 방법은 unit09를 참고할 것.

<br>

### 8. 자주 하는 오해와 면접 체크포인트

| **흔한 오해**                         | **실제**                                                                                   |
| ------------------------------------- | ------------------------------------------------------------------------------------------ |
| **인증 실패는 항상 401이다**          | 첫 인증 클래스가 인증 헤더를 낼 때만 401. 세션 방식이 첫째이거나 인증 클래스가 비면 403       |
| **목록에서도 객체 권한이 적용된다**   | `get_object()`를 거칠 때만 호출됨. 목록은 `get_queryset()`에서 걸러야 함                      |
| **모델 권한으로 "내 글만 수정"이 된다** | 모델 권한은 모델 단위. 객체 단위는 `has_object_permission`으로 직접 구현                     |
| **`is_staff`면 모든 권한이 있다**     | `is_staff`는 관리자 사이트 접근(`IsAdminUser`가 보는 값). 모든 권한은 활성 `is_superuser`     |
| **비활성 계정은 로그인만 막힌다**     | `has_perm()`도 `False`. 이미 얻은 권한도 쓸 수 없음                                         |
| **JWT를 헤더로 보내도 CSRF 대책이 필요하다** | 브라우저가 헤더를 자동 첨부하지 않으므로 거의 불필요. 쿠키에 넣으면 필요해짐                 |
| **`authenticate()`가 로그인까지 해 준다** | 자격 증명만 확인함. 세션 기록은 `login()`. 토큰 발급은 앞의 것만 사용                       |
