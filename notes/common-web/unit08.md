## 웹 보안

프론트엔드가 책임지는 브라우저 측 보안을 다룬다. **XSS**(스크립트 주입)와 **CSRF**(요청 위조)의 원리와 방어, 실행할 스크립트를 제한하는 **CSP**, 그리고 **인증 토큰을 어디에 저장할지** 판단하는 기준을 정리한다.

<br>

### 1. 두 공격의 구조 비교

XSS는 **공격자의 코드가 피해 사이트 안에서 실행**되는 공격이고, CSRF는 공격자가 바깥에서 **피해자의 브라우저가 요청을 보내게 만드는** 공격이다.

| **항목** | **XSS (Cross-Site Scripting)** | **CSRF (Cross-Site Request Forgery)** |
| --- | --- | --- |
| **공격자가 하는 일** | 피해 사이트에 **자기 스크립트를 주입** | 피해 사이트로 **위조 요청을 보내게** 함 |
| **악용하는 것** | 사용자 입력을 **그대로 코드로 해석**하는 것 | 브라우저가 쿠키를 **자동 첨부**하는 것 |
| **할 수 있는 일** | 토큰·화면 데이터 **읽기** + 피해자 권한으로 **모든 요청** | 피해자 권한으로 **쓰기**(송금·비밀번호 변경). 응답은 못 읽음 |
| **필요 조건** | 입력이 스크립트로 해석되는 지점 | 로그인 상태 + 쿠키처럼 자동 첨부되는 인증 |
| **핵심 방어** | 출력 이스케이프, CSP | `SameSite` 쿠키, CSRF 토큰, Origin 검증 |

> 💡 **XSS가 뚫리면 CSRF 방어는 모두 무력화된다.** 주입된 스크립트는 같은 출처에서 돌기 때문에 CSRF 토큰을 읽을 수 있고, 거기서 보낸 요청은 `SameSite`와 Origin 검사도 통과한다. 그래서 **XSS 방어가 먼저**다.

<br>

### 2. XSS

### 2-1. 공격 흐름과 유형

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-web/unit08/xss-stored-flow.png" width="100%">

위 그림은 저장형이다. 유형은 **스크립트가 어디를 거쳐 화면에 들어오는지**로 나뉜다.

| **유형** | **주입 경로** | **예시** |
| --- | --- | --- |
| **저장형(Stored)** | DB에 저장된 뒤 다른 사용자에게 출력 | 댓글에 `<script>` 삽입 → 모든 열람자에게 실행 |
| **반사형(Reflected)** | 요청 파라미터가 응답에 그대로 반영 | `?q=<script>…` 링크를 피해자가 클릭 |
| **DOM 기반** | 서버와 무관하게 클라이언트 JS가 DOM에 삽입 | `location.hash` 값을 `innerHTML`에 넣음 |

```javascript
const q = new URLSearchParams(location.search).get('q');

// 안티패턴: 사용자 입력을 HTML로 해석시킨다.
// q에 onerror 핸들러가 달린 이미지 태그를 넣으면
// document.cookie가 외부로 전송될 수 있다 (HttpOnly 쿠키는 제외)
resultTitle.innerHTML = `"${q}" 검색 결과`;

// 개선 ①: 텍스트로만 삽입 → 태그가 글자 그대로 보인다
resultTitle.textContent = `"${q}" 검색 결과`;

// 개선 ②: HTML이 꼭 필요하면 정제(sanitize) 라이브러리를 거친다
preview.innerHTML = DOMPurify.sanitize(userHtml);
```

<br>

### 2-2. 방어 원칙

방어는 **스크립트로 해석되지 않게 하기**와 **뚫려도 피해 줄이기** 두 겹이다.

| **단계** | **방어** | **방법** |
| --- | --- | --- |
| **해석 차단** | **출력 시점 이스케이프** | 넣는 위치(문맥)에 맞는 규칙으로 변환 |
| **해석 차단** | **위험한 API 회피** | `innerHTML`, `outerHTML`, `document.write`, `eval`, `new Function`, `setTimeout('문자열')` |
| **해석 차단** | **자동 이스케이프 유지** | `dangerouslySetInnerHTML`, `v-html`은 정제한 HTML에만 |
| **피해 축소** | **CSP** | 주입된 스크립트의 **실행을 차단** (3절) |
| **피해 축소** | **HttpOnly 쿠키** | 세션 쿠키 **탈취**를 막음. 그 세션으로 요청을 보내는 것은 못 막음 |

이스케이프를 **저장할 때가 아니라 출력할 때** 하는 이유는, 같은 데이터라도 HTML 본문·속성·URL·JS 문자열 중 어디에 들어가느냐에 따라 위험한 문자가 다르기 때문이다. 저장 시점에는 어디에 쓰일지 알 수 없다. 대부분의 뷰 라이브러리는 텍스트 바인딩을 자동으로 이스케이프한다.

> ⚠️ **URL 문맥은 별도 검증이 필요하다**: `<a href={userUrl}>`은 HTML 이스케이프를 해도 `javascript:alert(1)`이 바뀌지 않아 클릭하면 실행될 수 있다. 스킴이 `http`·`https`인지 허용 목록으로 검사한다.

<br>

### 3. CSP (Content Security Policy)

CSP는 **이 페이지에서 어떤 스크립트·스타일·이미지를 실행·로드할 수 있는지** 서버가 응답 헤더로 선언하는 정책이다. XSS로 스크립트가 주입돼도 정책에 맞지 않으면 브라우저가 실행하지 않는다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-web/unit08/csp-nonce.png" width="100%">

```http
Content-Security-Policy:
  default-src 'self';
  script-src 'self' 'nonce-r4nd0m' https://cdn.example.com;
  object-src 'none';
  base-uri 'none';
  report-to csp-endpoint
```

```html
<!-- 헤더와 nonce가 같은 인라인 스크립트만 실행된다 -->
<script nonce="r4nd0m">
  window.__CONFIG__ = { apiBase: '/api' };
</script>
```

| **지시어·값** | **의미** |
| --- | --- |
| **default-src** | 따로 지정하지 않은 리소스 유형의 기본 허용 출처 |
| **script-src** | 스크립트 허용 규칙 |
| **'nonce-…'** | 서버가 **응답마다 새로** 만드는 난수. 고정값이면 공격자가 알아내 붙일 수 있음 |
| **'strict-dynamic'** | nonce로 허용한 스크립트가 동적으로 추가한 스크립트도 신뢰 |
| **object-src 'none'** | 플러그인(`<object>`, `<embed>`) 차단 |
| **base-uri 'none'** | `<base>` 태그로 상대 URL의 기준을 바꾸는 공격 차단 |
| **report-to** | 위반 내역을 보낼 곳 |

**`'unsafe-inline'`이 위험한 이유**: XSS로 주입하는 코드는 대개 인라인 `<script>`나 `onerror` 같은 속성이다. 인라인을 전부 허용하면 브라우저는 개발자의 코드와 주입된 코드를 구분할 수 없다.

**`'strict-dynamic'`이 필요한 이유**: 외부 위젯이나 로더는 실행 중에 다른 스크립트를 또 불러오는데, 그 주소를 모두 허용 목록에 적고 관리하기 어렵다. 이 값은 nonce를 받은 스크립트의 신뢰를 그 하위 스크립트로 넘긴다. 대신 `'self'`나 도메인 허용 목록은 무시된다.

> ⚠️ CSP를 처음 켜면 기존 인라인 스크립트, `onclick="…"` 속성, 서드파티 위젯이 한꺼번에 차단될 수 있다. `Content-Security-Policy-Report-Only` 헤더로 **차단 없이 위반 보고만 수집**해 정책을 다듬은 뒤 강제 모드로 전환한다.

<br>

### 4. CSRF

### 4-1. 공격 시나리오

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-web/unit08/csrf-flow.png" width="100%">

④의 숨은 폼은 이렇게 생겼다. 사용자는 아무것도 누르지 않는다.

```html
<form action="https://bank.com/transfer" method="POST">
  <input type="hidden" name="to" value="attacker">
  <input type="hidden" name="amount" value="1000000">
</form>
<script>document.forms[0].submit()</script>
```

브라우저는 요청을 **보내는 곳**에 맞는 쿠키를 붙인다(unit06 참고). 폼 제출은 CORS 프리플라이트 대상이 아니어서, 공격자가 응답은 못 읽어도 **요청은 서버에 도착해 실행**된다(unit07 참고).

<br>

### 4-2. 방어 기법

방어의 핵심은 위조 요청에 **쿠키가 실리지 않게** 하거나, **정상 화면에서 보낸 요청인지** 서버가 확인하는 것이다.

| **기법** | **원리** | **한계·주의** |
| --- | --- | --- |
| **SameSite 쿠키** | 크로스 사이트 요청에 쿠키를 붙이지 않음 (`Lax` 이상). 단, `Lax`는 링크 클릭 같은 GET 페이지 이동에는 붙임 | 같은 사이트의 서브도메인에서 온 요청, `SameSite` 미지원 구형 브라우저 |
| **CSRF 토큰(Synchronizer)** | 서버가 페이지에 심은 난수를 요청 때 검증. 공격자는 값을 못 읽음 | SPA는 토큰 전달 방법을 설계해야 함 |
| **Double Submit Cookie** | 쿠키의 토큰과 헤더·본문의 토큰이 같은지 확인 | 서브도메인이 쿠키를 심으면 우회 |
| **Origin / Referer 검증** | 요청을 보낸 출처가 허용 목록인지 확인 | `Referer`는 누락될 수 있어 `Origin` 우선 |
| **커스텀 헤더 요구** | `X-Requested-With` 같은 헤더를 요구. 폼은 헤더를 못 붙이고, 다른 출처의 JS가 붙이면 프리플라이트에서 걸러짐 | CORS가 공격자 출처를 허용하면 무의미 |
| **상태 변경에 GET 금지** | 링크·이미지 태그만으로 부작용이 생기지 않게 함 | 기본 원칙일 뿐, POST 위조는 못 막음 |

**SameSite가 서브도메인을 못 막는 이유**: "사이트"는 출처보다 넓어 `blog.example.com`과 `app.example.com`은 **같은 사이트**다(unit06 참고). 블로그 서브도메인에 XSS가 있으면 거기서 보낸 요청에는 `Strict` 쿠키도 실린다. 반면 `Origin` 값은 서로 달라 Origin 검증으로 걸러진다.

**Double Submit이 우회되는 이유**: 서버는 두 값이 같은지만 보고 **누가 만든 값인지**는 모른다. 서브도메인을 장악한 공격자가 자기가 정한 토큰을 `Domain=example.com` 쿠키로 심고, 같은 값을 요청에 담으면 통과한다. 그래서 토큰을 **세션 ID와 묶어 서버 비밀키로 서명(HMAC)**하는 방식을 쓴다.

```typescript
// 서버: 상태를 바꾸는 요청은 Origin(없으면 Referer)을 확인
function sourceOrigin(req) {
  const { origin, referer } = req.headers;
  if (origin) return origin;
  return referer && URL.canParse(referer)
    ? new URL(referer).origin
    : null;                          // 둘 다 없으면 거부된다
}

app.use((req, res, next) => {
  const unsafe = ['POST', 'PUT', 'PATCH', 'DELETE'];
  if (unsafe.includes(req.method) &&
      sourceOrigin(req) !== 'https://app.example.com') {
    return res.status(403).end();
  }
  next();
});

// 로그인 성공 시: SameSite 쿠키와 함께 이중 방어
res.cookie('sid', sessionId,
  { httpOnly: true, secure: true, sameSite: 'lax' });
```

> 💡 **SameSite만으로는 충분하지 않다.** 서브도메인에서 온 요청은 통과하고 미지원 구형 브라우저도 있으므로 `SameSite=Lax` + Origin 검증(`__Host-` 접두사 쿠키 사용, 상태를 바꾸는 GET 금지를 전제)을 기본으로 하고, 결제처럼 민감한 동작에는 CSRF 토큰을 더한다.

<br>

### 5. 토큰 저장 위치 판단

인증 토큰(세션 ID, JWT)의 저장 위치는 두 가지 질문으로 비교한다. **주입된 스크립트가 읽을 수 있는가(XSS)**, **브라우저가 자동으로 보내는가(CSRF)**.

| **저장 위치** | **XSS로 읽기** | **자동 첨부 (CSRF)** |
| --- | --- | --- |
| **LocalStorage** | **가능** | 없음 → CSRF에 안전 |
| **HttpOnly 쿠키** | 불가 | **있음** → `SameSite` 등으로 방어 |
| **메모리(JS 변수)** | 실행 중에는 가능 (새로고침하면 사라짐) | 없음 |

LocalStorage가 특히 위험한 것은 `<script>`로 불러온 **서드파티 코드도 내 페이지의 권한으로 실행**되기 때문이다. 그 업체나 CDN이 한 번만 침해돼도 토큰을 읽어 갈 수 있다.

실제 선택지는 다음 셋이다.

| **구성** | **새로고침 유지** | **판단** |
| --- | --- | --- |
| **LocalStorage** | 유지 | 서드파티 스크립트가 하나라도 있으면 비권장 |
| **HttpOnly + Secure + SameSite 쿠키** | 유지 | **기본 권장**. 서버 세션·JWT 모두 가능 |
| **액세스 토큰은 메모리, 리프레시 토큰은 HttpOnly 쿠키** | 재발급으로 복구 | 리프레시 토큰은 읽히지 않지만, 페이지가 열린 동안 주입된 스크립트가 새 액세스 토큰을 계속 받을 수 있음. 헤더 토큰이 필요한 SPA용 |

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-web/unit08/refresh-token-flow.png" width="100%">

세 번째 구성에서 볼 점은 다음과 같다.

- **XSS 노출**: 리프레시 토큰은 HttpOnly라 읽지 못하므로, 저장된 토큰 중 직접 읽히는 것은 **액세스 토큰뿐**이다
- **남는 위험**: 페이지가 열려 있는 동안에는 주입된 스크립트가 **재발급 요청을 직접 보내** 새 액세스 토큰을 계속 받을 수 있다
- **CSRF**: 쿠키로 인증하는 재발급 엔드포인트만 방어하면 된다

**판단 순서**

1. 프론트와 API가 **같은 사이트**(서브도메인 포함)인가 → `HttpOnly; Secure; SameSite=Lax` 쿠키 + Origin 검증
2. **사이트가 다른** API를 호출하는가 → 쿠키에 `SameSite=None; Secure`와 CORS credentials 설정(unit07 참고)이 필요하고, CSRF 방어를 서버에서 해야 한다. 서드파티 쿠키를 기본으로 차단하거나 사이트별로 분리하는 브라우저(Safari, Firefox)가 있으므로 가능하면 리버스 프록시로 같은 출처에 둔다(unit07 참고)
3. 모바일 앱·서드파티 클라이언트와 API를 공유하는가 → 헤더 기반 토큰이 필요하다. 웹에서는 LocalStorage 대신 메모리에 둔다

어떤 방식이든 **액세스 토큰 수명은 짧게** 둔다. 탈취된 토큰은 만료될 때까지 쓸 수 있기 때문이다.

> ⚠️ **JWT라고 LocalStorage에 둘 이유는 없다**: JWT는 토큰의 형식일 뿐 저장 위치와 무관하다. HttpOnly 쿠키에 담아 보내도 서버는 서명을 검증하면 되므로 무상태(stateless) 이점은 그대로다.

<br>

### 6. 정리

| **위협** | **1차 방어** | **2차 방어** |
| --- | --- | --- |
| **XSS** | 문맥별 이스케이프, `textContent` | CSP(nonce), 정제 라이브러리, HttpOnly 쿠키 |
| **CSRF** | `SameSite=Lax` 이상 | Origin 검증, CSRF 토큰 |
| **토큰 탈취** | HttpOnly 쿠키 또는 메모리 | 짧은 수명, 리프레시 토큰 회전 |

공격별 상세 유형과 서버 측 방어는 web-security unit03(XSS)·unit04(CSRF)를 참고한다.
