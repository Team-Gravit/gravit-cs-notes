## CSRF(Cross-Site Request Forgery)

**CSRF**(교차 사이트 요청 위조)는 로그인한 사용자의 브라우저가 공격자가 의도한 요청을 서버에 보내게 만드는 공격이다. 서버가 요청을 보낸 **출처를 확인하지 않고 쿠키(세션)만 보고** 사용자의 요청으로 믿는 점을 노린다.

<br>

<a id="principle"></a>

### 1. 원리

브라우저는 요청을 보낼 때 대상 사이트의 **쿠키를 자동으로 함께 전송**한다. SameSite 제한이 없는 쿠키는 요청을 보낸 페이지가 어디든 붙을 수 있다(5절). 그래서 공격자 페이지가 `bank.com`으로 요청을 보내게 만들면 피해자의 세션 쿠키가 같이 간다.

단, SameSite와 별개로 브라우저의 서드파티 쿠키 정책(Firefox·Safari는 기본 적용)이 `<img>`·`fetch` 같은 요청에서는 쿠키를 뺄 수 있다.

공격자는 요청을 **보내게 할 수만** 있고 응답을 읽지는 못한다. 그래서 CSRF가 노리는 것은 정보 탈취가 아니라 송금·비밀번호 변경 같은 **상태 변경**이다.

<br>

<a id="attack-conditions"></a>

### 2. 공격 성립의 3가지 조건

로그인한 사용자의 권한을 도용하는 일반적인 CSRF는 세 조건이 모두 충족되어야 성립한다.

| **조건** | **의미** |
| --- | --- |
| **로그인 상태** | 피해자가 대상 사이트에 이미 인증된 상태다 |
| **자동 전송되는 인증 수단** | 세션 쿠키처럼 브라우저가 알아서 붙인다 |
| **알아낼 수 있는 요청 값** | 요청에 필요한 파라미터를 공격자가 모두 만들 수 있다(토큰 같은 비밀값이 없다) |

세 번째 조건이 깨지면 쿠키가 붙어도 요청이 거부된다. 4절의 CSRF 토큰이 이 조건을 깨는 방어다.

피해자를 공격자 계정으로 로그인시키는 **로그인 CSRF**는 피해자가 로그인한 상태가 아니어도 성립한다.

<br>

<a id="transfer-scenario"></a>

### 3. 공격 시나리오 (은행 송금 예시)

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/web-security/unit04/csrf-attack-flow.png" alt="bank.com에 로그인한 피해자가 evil.com을 방문하면 숨은 폼의 POST에 bank.com 쿠키가 붙어 송금이 처리된다" width="100%">

이 흐름은 세션 쿠키가 cross-site POST에도 붙는 설정(예: `SameSite=None`)일 때다. ②의 요청은 `evil.com` 페이지가 만들었지만 붙은 쿠키는 `bank.com` 것이다. 서버가 쿠키만 보면 정상 요청과 구별할 수 없다.

<br>

<a id="forged-request"></a>

### 3-1. 위조 요청 예시

이미지 태그나 자동 제출 폼만으로도 요청을 만들 수 있다. 스크립트가 필요 없는 경우도 있다.

```html
<!-- 이미지 로딩만으로 GET 요청이 자동 발생 -->
<img src="https://bank.com/transfer?to=attacker&amount=1000000">

<!-- 자동 제출되는 숨겨진 폼 (POST 요청) -->
<form action="https://bank.com/transfer" method="POST" id="f">
  <input type="hidden" name="to" value="attacker">
  <input type="hidden" name="amount" value="1000000">
</form>
<script>document.getElementById("f").submit();</script>
```

> ⚠️ 송금처럼 상태를 바꾸는 기능을 **GET**으로 만들면, 쿠키가 붙는 환경에서는 `<img>` 한 줄로 공격된다. 상태 변경은 POST 이상으로 받아야 한다. 그러나 POST로 바꿔도 위의 자동 제출 폼은 막지 못한다. POST는 CSRF의 방어가 아니다.

<br>

<a id="csrf-token"></a>

### 4. 방어 — CSRF 토큰 (핵심)

서버가 폼을 내려줄 때 **예측 불가능한 임의의 토큰**을 심고(세션에도 저장), 요청이 올 때 두 값을 비교한다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/web-security/unit04/csrf-token-check.png" alt="서버가 발급한 토큰을 담은 정상 폼은 처리되고, 토큰이 없는 evil.com의 위조 요청은 거부된다" width="100%">

정상 요청은 ②에서 폼에 든 토큰을 함께 보낸다. 공격자(④)는 쿠키는 자동으로 붙지만 토큰 값을 모르므로 ⑤에서 거부된다.

**공격자가 토큰을 알 수 없는 이유**: 토큰은 `bank.com`의 응답 안에 있다. `evil.com`의 스크립트가 `bank.com` 페이지를 가져와 읽으려 해도 동일 출처 정책(SOP)이 다른 출처의 응답 읽기를 막는다(unit05 참고). 쿠키는 보낼 수 있지만 응답은 읽을 수 없다는 비대칭이 토큰 방어의 근거다.

```http
POST /transfer HTTP/1.1
Cookie: SESSION=abc123
Content-Type: application/x-www-form-urlencoded

to=friend&amount=1000&_csrf=9f3a...   ← 세션에 저장된 토큰과 같아야 처리
```

위조 요청에는 `_csrf`가 없거나 값이 달라 거부된다.

토큰은 **사용자의 세션에 묶여야** 한다. 서버 세션에 저장해 비교하거나, 세션 ID 같은 세션별 값을 포함해 HMAC으로 서명한다. 세션에 묶지 않은 서명만으로는 부족하다.

토큰을 쿠키 값과 단순 비교하는 "쿠키만 검증하는 Double Submit"은 쿠키를 심을 수 있는 공격자에게 뚫리므로 OWASP가 권하지 않는다.

<br>

<a id="samesite-cookie"></a>

### 5. SameSite 쿠키

쿠키의 **SameSite** 속성은 다른 사이트(cross-site)에서 시작된 요청에 쿠키를 보낼지 정한다.

| **값** | **동작** |
| --- | --- |
| **Strict** | 같은 사이트에서 시작한 요청에만 쿠키를 보낸다 |
| **Lax** | Strict에 더해, **주소창 URL이 바뀌는 탐색(top-level navigation)이면서 안전한 메서드(GET 등)**인 다른 사이트 요청에도 쿠키를 보낸다. POST·PUT·DELETE와 `fetch`·`<img>`·`<iframe>` 요청에는 보내지 않는다 |
| **None** | cross-site 요청에도 보낸다(서드파티 쿠키 정책은 따로 적용). `Secure`가 필수이며 CSRF 방어 효과가 없다 |

여기서 **사이트**는 출처가 아니라 등록 가능 도메인(예: `bank.com`) 단위다. `blog.bank.com`에서 보낸 요청은 같은 사이트라서 SameSite로는 막지 못한다.

Lax가 링크 이동(GET)을 허용하는 것은 `<a>` 클릭이나 `<form method="GET">` 제출이 주소창을 바꾸는 탐색이기 때문이다. 그래서 **GET으로 상태를 바꾸는 API는 Lax로도 막지 못한다**.

**"최신 브라우저는 기본이 Lax"는 Chromium 계열에만 맞다.** Chromium 계열은 `SameSite`를 지정하지 않은 쿠키를 기본적으로 Lax로 취급하지만, OWASP에 따르면 Firefox와 Safari는 그렇지 않다. 또 Lax 기본값으로 처리되는 쿠키에는 **설정 후 2분 이내의 cross-site 최상위 POST에는 쿠키를 보내는 예외(Lax+POST)**가 있다(MDN 설명 기준). 이 예외는 과도기용 조치로 알려져 있다.

> 💡 SameSite는 방어의 한 겹이다. 지정하지 않은 쿠키의 보호가 브라우저에 달려 있으므로 `SameSite=Lax` 이상을 **명시**하고 CSRF 토큰과 함께 쓴다.

<br>

<a id="defense-comparison"></a>

### 6. 방어 수단 비교

| **방어** | **원리** | **한계** |
| --- | --- | --- |
| **CSRF 토큰** | 공격자가 모르는 값을 요청에 요구 | 크로스 사이트 스크립팅(XSS)이 있으면 읽힌다 |
| **SameSite** | cross-site 요청에서 쿠키 제외 | 브라우저별 기본값 차이, GET 상태 변경, 같은 사이트의 서브도메인 |
| **Origin/Referer 검증** | 요청 출처가 우리 사이트인지 확인 | 헤더가 없거나 `Origin: null`이면 동일 출처 증거가 못 된다. 둘 다 불확실하면 거부하거나 토큰으로 넘긴다 |
| **Fetch Metadata** | `Sec-Fetch-Site`가 `cross-site`인 상태 변경 요청을 차단 | 일부 구형 브라우저는 보내지 않아 Origin 검증으로 대체해야 한다 |
| **커스텀 헤더** | `X-Requested-With` 같은 헤더를 요구. 폼으로는 못 붙이고 `fetch`는 CORS 사전 요청을 거친다 | 서버가 CORS를 느슨하게 열면 무의미 |
| **재인증** | 송금·비밀번호 변경 때 비밀번호 재입력 | 모든 요청에 쓸 수 없다 |

**사전 요청**(preflight)은 브라우저가 본 요청 전에 서버에 허용 여부를 묻는 절차다(unit05 참고).

<br>

<a id="cors-is-not-defense"></a>

### 7. CORS는 CSRF 방어가 아니다

CORS는 **다른 출처 스크립트가 응답을 읽을 수 있는지**를 정하는 장치이고, 단순 요청이 서버에 도달하는 것을 막지 않는다. 폼 제출과 같은 단순 요청은 CORS 설정과 무관하게 서버에 도착하고, SameSite로 제한하지 않은 쿠키도 붙을 수 있다(서드파티 쿠키 정책의 예외는 1절).

그래서 CORS를 잘 설정해도 CSRF 토큰·SameSite 같은 방어는 따로 필요하다. 단순 요청과 사전 요청의 구분, JSON API의 Content-Type 검증, CORS 설정 실수로 생기는 읽기 위험은 unit05 참고.

<br>

<a id="auth-method"></a>

### 8. 인증 방식과 CSRF — 세션 쿠키 vs Authorization 헤더

CSRF의 핵심 조건은 인증 수단이 **자동 전송**된다는 점이다(2절). JWT를 `Authorization: Bearer` 헤더에 담아 보내는 SPA는 JavaScript가 요청마다 헤더를 직접 붙이므로 `evil.com`의 폼·`<img>`가 만든 요청에는 토큰이 실리지 않는다. 그래서 쿠키 없는 헤더 방식은 CSRF 대상이 아니다. 대신 저장 위치가 문제가 된다.

| **저장 방식** | **CSRF** | **XSS** |
| --- | --- | --- |
| **localStorage + Authorization 헤더** | 자동 전송이 아니라 해당 없음 | JavaScript가 읽을 수 있어 토큰이 **탈취**된다(OWASP: 세션 식별자를 localStorage에 두지 말 것) |
| **HttpOnly 쿠키** | 자동 전송이라 **방어 필요** | JavaScript가 값을 못 읽어 탈취는 막힌다 |

- JWT를 **쿠키에 담으면** 세션 쿠키와 똑같이 CSRF 대상이다. SameSite 지정과 토큰 또는 Origin 검증을 더한다
- **리프레시 토큰 엔드포인트**가 쿠키로 동작한다면 이 엔드포인트도 같은 대상이다. SameSite와 Origin 검증으로 보호한다(토큰 구조는 unit06 참고)

<br>

<a id="xss-vs-csrf"></a>

### 9. XSS vs CSRF 비교

| **구분** | **XSS** | **CSRF** |
| --- | --- | --- |
| **악용하는 신뢰** | 사용자가 사이트를 신뢰함 | 사이트가 사용자 브라우저를 신뢰함 |
| **공격 방식** | 사이트 출처에서 악성 스크립트 실행 | 위조 요청을 보내게 함 |
| **스크립트 실행** | 필요함 | 불필요(요청만 발생시키면 됨) |
| **핵심 방어** | 출력 이스케이프·CSP | CSRF 토큰·SameSite |

XSS는 사용자의 브라우저를 사이트 출처로 장악하고, CSRF는 사용자의 인증 상태를 도용한다. 신뢰의 방향이 반대다.

<br>

<a id="xss-breaks-defense"></a>

### 9-1. XSS가 있으면 CSRF 방어가 무너지는 이유

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/web-security/unit04/xss-bypass-token.png" alt="bank.com 페이지에 주입된 스크립트가 토큰을 읽어 POST를 보내면 서버는 정상 요청으로 처리한다" width="100%">

주입된 스크립트는 `bank.com` 출처에서 돌기 때문에 SOP의 제한을 받지 않는다. 그림 ①처럼 페이지에서 토큰을 읽고 ②처럼 정상 요청을 만든다. 서버가 보기에는 토큰도 쿠키도 모두 유효하다. OWASP도 XSS가 **모든 CSRF 방어를 무력화**할 수 있다고 경고한다.

> ⚠️ **HttpOnly의 한계**: HttpOnly는 스크립트가 쿠키 값을 읽지 못하게 해서 **세션 하이재킹**을 막는다. 그러나 스크립트가 요청을 보내면 브라우저가 쿠키를 자동으로 붙이므로 **그 사용자로서 요청을 보내는 것**은 막지 못한다.

**방어 우선순위와 설계**

| **순서** | **할 일** | **이유** |
| --- | --- | --- |
| **1** | XSS 차단: 출력 이스케이프, CSP (unit03 참고) | XSS가 있으면 아래 방어가 모두 우회된다 |
| **2** | 쿠키 인증이면 CSRF 토큰 + `SameSite` 명시 | 자동 전송되는 인증을 보호한다 |
| **3** | 민감 쿠키에 `HttpOnly`, 상태 변경은 POST 이상 | 쿠키 탈취와 GET 위조의 경로를 줄인다 |

두 방어는 대체가 아니라 겹쳐 쓰며, XSS 방어가 CSRF 토큰의 전제 조건이다.
