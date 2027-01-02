## SOP와 CORS

**동일 출처 정책**(Same-Origin Policy, SOP)은 한 출처의 스크립트가 다른 출처의 응답을 읽지 못하게 막는 브라우저의 기본 보안 모델이고, **CORS**는 서버가 헤더로 허용 범위를 알려 이 제약을 안전하게 완화하는 표준이다.

<br>

<a id="same-origin-policy"></a>

### 1. 동일 출처 정책(SOP)

SOP는 **같은 출처에서 온 자원끼리만** 자유롭게 상호작용하게 한다. 다른 출처의 응답을 자바스크립트로 읽는 행위는 기본적으로 차단한다.

<br>

<a id="origin-definition"></a>

### 2. 출처(Origin)의 정의

출처는 **프로토콜 + 호스트 + 포트** 세 가지가 모두 같아야 동일하다고 판정한다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/web-security/unit05/origin-parts.png" alt="URL을 프로토콜, 호스트, 포트로 나누고 경로와 쿼리는 출처 비교에서 빠진다는 것을 보여 주는 그림" width="100%">

<br>

<a id="origin-examples"></a>

### 2-1. 출처 비교 예시

기준 URL `https://example.com` 과의 비교다.

| **비교 대상 URL**          | **판정**      | **이유**                |
| -------------------------- | ------------- | ----------------------- |
| `https://example.com/page` | **같은 출처** | 경로만 다름 (무관)      |
| `http://example.com`       | **다른 출처** | 프로토콜 다름           |
| `https://api.example.com`  | **다른 출처** | 호스트(서브도메인) 다름 |
| `https://example.com:8080` | **다른 출처** | 포트 다름               |

> 💡 경로(path)나 쿼리 스트링은 출처 판정에 **영향을 주지 않는다**. 오직 프로토콜·호스트·포트 세 가지만 비교한다.

<br>

<a id="sop-blocked-actions"></a>

### 3. SOP가 막는 것과 막지 않는 것

SOP는 모든 교차 출처 동작을 막지 않는다. 네트워크 요청에서 막는 대상은 **응답 읽기**다.

| **동작**   | **예시**                          | **교차 출처 기본 정책** |
| ---------- | --------------------------------- | ----------------------- |
| **쓰기**   | 링크 이동, 리다이렉트, 폼 제출    | **허용**                |
| **임베드** | `<script>`, `<img>`, `<iframe>`   | **허용**                |
| **읽기**   | `fetch`·XHR로 받은 응답 내용      | **차단**                |

네트워크 밖에서도 SOP는 다른 출처의 창·`<iframe>` 안 DOM 접근과 `localStorage` 같은 저장소 접근을 제한한다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/web-security/unit05/sop-block-point.png" alt="a.com 스크립트의 단순 요청은 bank.com 서버에서 처리되지만 브라우저가 스크립트의 응답 읽기를 차단하는 흐름" width="100%">

그림은 폼과 같은 모양의 단순 요청(§5) 기준이다. ①은 막히지 않아 요청이 서버에 도착해 처리되고, ② 뒤에 브라우저가 응답을 스크립트에 넘기지 않는다. 사전 요청이 필요한 요청은 허용되지 않으면 아예 전송되지 않는다.

SOP가 없다면 악성 사이트의 스크립트가 사용자의 로그인 쿠키로 다른 사이트에 요청하고 **그 응답까지 읽어** 개인 정보를 가져갈 수 있다.

요청 전송까지 모두 막지는 않는다는 점이 뒤의 교차 사이트 요청 위조(CSRF) 논의(§11)로 이어진다. 임베드한 이미지의 크기처럼 일부 정보는 임베드를 통해 새어 나가기도 한다.

<br>

<a id="why-cors"></a>

### 4. CORS의 필요성

현대 웹은 프론트엔드(`www.example.com`)와 API 서버(`api.example.com`)의 **출처가 다른 경우**가 흔하다. 이런 정당한 요청의 응답까지 막히면 서비스가 동작하지 않는다. 그래서 **CORS**(Cross-Origin Resource Sharing)로 서버가 특정 출처의 접근을 명시적으로 허용한다.

<br>

<a id="simple-vs-preflight"></a>

### 5. 단순 요청 vs 사전 요청(Preflight)

CORS 요청은 아래 조건을 **모두** 만족하면 단순 요청이고, 하나라도 벗어나면 사전 요청이 된다.

| **항목**                  | **단순 요청에서 허용되는 범위**                                                     |
| ------------------------- | ----------------------------------------------------------------------------------- |
| **메서드**                | `GET`, `HEAD`, `POST`                                                               |
| **직접 설정 가능한 헤더** | `Accept`, `Accept-Language`, `Content-Language`, `Content-Type`, `Range`(단일 범위) |
| **Content-Type 값**       | `application/x-www-form-urlencoded`, `multipart/form-data`, `text/plain`            |
| **기타**                  | `XMLHttpRequest.upload`에 리스너 없음, `ReadableStream` 본문 없음                   |

헤더 값의 길이는 128 이하여야 한다. 그래서 `PUT`·`DELETE`, 허용 목록에 없는 헤더(`Authorization`, 커스텀 헤더), `Content-Type: application/json` 요청은 모두 사전 요청이 된다. "JSON 본문"이라서가 아니라 **Content-Type이 위 세 가지 밖이라서** 사전 요청이 발생한다.

**왜 둘로 나누는가**: 단순 요청은 `<form>`으로 이미 보낼 수 있던 모양이다. 폼의 `enctype`이 바로 위 세 값이다. 반면 `PUT`이나 커스텀 헤더를 받는 교차 출처 요청은 CORS 이전의 서버가 예상하지 못한 요청이다. 그래서 브라우저는 실제 요청을 보내기 전에 `OPTIONS`로 서버가 이를 허용하는지 먼저 묻는다.

<br>

<a id="preflight-flow"></a>

### 5-1. Preflight 흐름

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/web-security/unit05/preflight-flow.png" alt="브라우저가 OPTIONS 사전 요청으로 허용 정책을 받은 뒤 허용될 때만 실제 PUT 요청을 보내는 순서" width="100%">

①에서 브라우저는 `Origin`, `Access-Control-Request-Method`(예정 메서드), `Access-Control-Request-Headers`(예정 헤더)를 `OPTIONS`에 담아 보낸다. ②의 응답 정책이 허용하지 않으면 ③의 실제 요청 자체가 나가지 않는다.

`Access-Control-Max-Age`로 이 결과를 캐시하면 그 시간 동안 같은 요청은 `OPTIONS`를 생략한다.

| **항목**                    | **값**          |
| --------------------------- | --------------- |
| **기본값**                  | 5초             |
| **Chromium(v76 이후) 상한** | 7200초(2시간)   |
| **Firefox 상한**            | 86400초(24시간) |

서버가 이보다 큰 값을 주어도 브라우저 상한이 우선한다.

<br>

<a id="cors-response-headers"></a>

### 6. 주요 CORS 응답 헤더

| **헤더**                             | **역할**                                  |
| ------------------------------------ | ----------------------------------------- |
| **Access-Control-Allow-Origin**      | 허용할 출처. `*` 또는 출처 **하나**       |
| **Access-Control-Allow-Methods**     | 사전 요청에서 허용할 HTTP 메서드          |
| **Access-Control-Allow-Headers**     | 사전 요청에서 허용할 요청 헤더            |
| **Access-Control-Allow-Credentials** | 쿠키 등 인증 정보를 포함한 요청 허용 여부 |
| **Access-Control-Expose-Headers**    | JS가 읽을 수 있게 열어 줄 응답 헤더 (§7)  |
| **Access-Control-Max-Age**           | 사전 요청 결과의 캐시 시간                |

`Allow-Origin`에는 출처를 쉼표로 여러 개 적을 수 없다. 여러 출처를 허용하려면 요청의 `Origin`을 허용 목록과 대조해 해당 값 하나를 돌려줘야 하고, 이때 `Vary: Origin`이 필요해진다(§10).

<br>

<a id="expose-headers"></a>

### 7. 응답 헤더 읽기 제한 — Expose-Headers

`Allow-Methods`·`Allow-Headers`가 **요청** 쪽 허용이라면, `Expose-Headers`는 **응답** 쪽이다. CORS 응답에서 JS가 기본으로 읽을 수 있는 헤더는 7개뿐이다.

| **기본으로 읽히는 헤더**                                                                                   | **그 외 헤더**                 |
| ---------------------------------------------------------------------------------------------------------- | ------------------------------ |
| `Cache-Control`, `Content-Language`, `Content-Length`, `Content-Type`, `Expires`, `Last-Modified`, `Pragma` | `Expose-Headers`에 적어야 읽힘 |

페이지네이션 총개수를 `X-Total-Count`에 담아 보내는 API가 대표 사례다.

```js
const res = await fetch('https://api.example.com/items');
res.headers.get('Content-Type');    // "application/json"
res.headers.get('X-Total-Count');   // null
```

서버가 `Access-Control-Expose-Headers: X-Total-Count`를 응답에 추가하면 두 번째 줄도 값을 돌려준다.

> 💡 개발자도구 Network 탭에는 헤더가 보이는데 JS에서만 `null`이면 `Expose-Headers` 누락이다. 서버가 헤더를 안 보낸 것이 아니라 브라우저가 스크립트에 숨긴 것이다.

<br>

<a id="server-config-failures"></a>

### 8. 서버 설정과 실패 값 따라가기

정상 설정은 아래와 같다.

```http
Access-Control-Allow-Origin: https://www.example.com
Access-Control-Allow-Methods: GET, POST, PUT, DELETE
Access-Control-Allow-Headers: Content-Type, Authorization
Access-Control-Allow-Credentials: true
Access-Control-Expose-Headers: X-Total-Count
```

쿠키에는 클라이언트 설정도 필요하다. `fetch`의 `credentials` 기본값은 `same-origin`이라 교차 출처 요청에는 쿠키를 보내지 않는다. `credentials: 'include'`로 켜고 서버도 허용해야 한다. 그래도 SameSite나 서드파티 쿠키 정책에 막히면 쿠키는 가지 않는다(unit04 참고).

실패는 값이 어긋나는 곳에서 난다.

| **요청**                                         | **서버 응답**                               | **결과**                              |
| ------------------------------------------------ | ------------------------------------------- | ------------------------------------- |
| `fetch(url)` (Origin: `https://www.example.com`) | `Allow-Origin` 헤더 없음                    | 콘솔 CORS 에러, 서버 로그는 200일 수 있음 |
| `credentials: 'include'`                         | `Allow-Origin: *`                           | 브라우저가 응답 차단                  |
| `credentials: 'include'`                         | 출처는 맞지만 `Allow-Credentials` 없음      | 브라우저가 응답 차단                  |
| `Authorization` 헤더 + `PUT`                     | `Allow-Headers: Content-Type`               | 사전 요청 실패, 실제 요청 미전송      |

> ⚠️ CORS 오류는 **서버가 요청을 막는 것이 아니다**. 단순 요청은 서버로 전송되어 정상 처리될 수도 있지만, 허용 헤더가 없으면 **브라우저가 그 응답을 스크립트에 넘겨주지 않는다**. 그래서 서버 로그에는 성공으로 찍히는데 프론트에서만 에러가 날 수 있다. 단, 사전 요청이 실패하면 실제 요청은 서버에 도달하지 않는다.

`mode: 'no-cors'`는 해결책이 아니다. 불투명(opaque) 응답이 돌아와 스크립트는 여전히 헤더와 본문을 읽을 수 없고, 상태 코드도 `0`으로 보인다.

자격 증명(쿠키 등)을 쓰는 요청에서는 `Allow-Origin`·`Allow-Headers`·`Allow-Methods`·`Expose-Headers` 모두 와일드카드 `*`를 쓸 수 없고 구체적인 목록을 적어야 한다. 모든 출처에 "인증 정보 전달"까지 허용하는 상황을 막는 제약이다.

<br>

<a id="wildcard-reflection-risk"></a>

### 9. 와일드카드·반사 허용의 위험

헤더 목록을 일일이 적기 번거로워 `*`로 열거나 요청 값을 그대로 돌려주는 설정이 흔하다.

| **설정**                                           | **결과**                                              |
| -------------------------------------------------- | ----------------------------------------------------- |
| `Allow-Headers: *` (자격 증명 없음)                | `Authorization`은 포함되지 않아 따로 적어야 함        |
| `Allow-Headers: *` (자격 증명 있음)                | 특별한 의미를 잃고 글자 그대로의 헤더 이름 `*`로 취급 |
| `Request-Headers`를 그대로 반사                    | 브라우저가 보내려는 모든 헤더를 승인, 허용 목록이 사라짐 |
| `Origin`을 그대로 반사 + `Allow-Credentials: true` | 쿠키가 가면 어느 사이트든 로그인 상태의 응답을 읽음   |

> ⚠️ 마지막 행은 쿠키가 실제로 전송되는 경우(SameSite·서드파티 쿠키 정책에 막히지 않을 때) 사실상 SOP를 끄는 설정이다. 어떤 출처든 허용하면서 `*` 제약을 우회하려고 `Origin`을 반사하는 코드가 대표적이다. 허용 출처는 서버가 가진 목록과 대조해서 골라야 한다.

헤더를 반사하면 내부용 헤더를 신뢰하는 코드가 있을 때 교차 출처 페이지가 그 헤더를 붙여 보낼 수 있게 된다.

<br>

<a id="vary-origin"></a>

### 10. Vary: Origin

여러 출처를 허용하는 서버는 **요청의 `Origin`에 따라 응답 헤더 값을 바꾼다**. 같은 URL인데 응답이 요청 헤더에 따라 달라지는 셈이다. `Vary` 헤더는 "이 응답은 어떤 요청 헤더에 따라 달라진다"고 캐시에 알려 주고, 캐시는 그 헤더 값별로 응답을 따로 저장한다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/web-security/unit05/vary-cache-poison.png" alt="Vary가 없는 CDN 캐시가 a.com용으로 저장한 응답을 b.com에 그대로 돌려줘 CORS 차단이 나는 흐름" width="100%">

`Vary`가 없으면 CDN 같은 공유 캐시는 URL만으로 응답을 찾는다. ①에서 저장된 `a.com`용 응답이 ②에서 `b.com`에게 그대로 나가고, 허용 출처가 달라 차단된다. 브라우저 캐시는 HTTP 캐시를 최상위 사이트별로 나누는 브라우저라면 `a.com`의 응답을 `b.com`에 재사용하지 않지만, `www.a.com`과 `admin.a.com`처럼 같은 사이트의 서브도메인 사이에서는 문제가 될 수 있다.

`Allow-Origin: *` 고정 응답은 모든 요청에 같으므로 `Vary`가 필요 없다.

**증상과 추적**

- 같은 API가 어떤 사이트나 시점에서는 되고 다른 곳에서는 CORS 에러로 실패한다
- 캐시가 만료되거나 비워지면 해결돼 간헐적으로 보인다
- `curl -H "Origin: https://a.com"`과 `curl -H "Origin: https://b.com"`으로 같은 URL을 두 번 요청해 응답의 `Allow-Origin`을 비교한다
- 응답의 `Age`·`X-Cache` 같은 캐시 헤더로 캐시에서 나온 응답인지 확인한다
- `Origin`별로 값을 바꾸는 서버인데 캐시에서 나온 두 응답의 `Allow-Origin`이 같고 `Vary: Origin`이 없으면 누락을 의심한다. 서버가 고정값을 주는 설정이라면 같은 것이 정상이다

<br>

<a id="cors-and-csrf"></a>

### 11. CORS와 CSRF

CORS를 올바르게 설정해도 CSRF는 막히지 않는다. 둘이 통제하는 대상이 다르기 때문이다.

| **구분**                  | **CORS**                      | **CSRF**                           |
| ------------------------- | ----------------------------- | ---------------------------------- |
| **문제가 되는 것**        | 스크립트가 응답을 **읽는 것** | 서버가 위조 요청을 **처리하는 것** |
| **단순 요청(폼 POST 등)** | 전송되고 응답만 가려짐        | 요청이 처리된 시점에 이미 성립     |
| **막는 위치**             | 브라우저가 응답 전달을 차단   | 서버가 요청의 출처·토큰을 검증     |

**`application/json`이면 사전 요청이 생기니 안전한가?** 그 사실만 믿으면 위험하다. 교차 출처 `fetch`는 사전 요청을 거치고 서버가 허용하지 않으면 막히지만, 서버가 Content-Type을 검사하지 않고 본문을 JSON으로 파싱하면 공격 페이지가 `text/plain` 폼으로 JSON 모양의 문자열을 보내 사전 요청 없이 처리시킬 수 있다.

사전 요청에 기대는 방어는 **서버가 강제할 때** 성립한다.

- 커스텀 헤더가 없거나 Content-Type이 `application/json`이 아닌 요청은 거절한다
- CORS 허용 출처를 믿는 곳으로 제한한다

그 밖의 방어로는 CSRF 토큰과 Origin 검증이 있다. SameSite 쿠키는 대부분의 환경에서 이들을 대신하지 못하므로 덧붙이는 보조 방어로 쓴다(unit04 참고).

> 💡 **핵심 요약**: SOP는 응답 읽기를 막는 브라우저의 기본 방어벽이고, CORS는 서버가 신뢰하는 출처에만 응답 읽기를 열어 주는 열쇠다. 단순 요청의 전송은 막지 못하므로 CSRF는 별도로 방어한다.
