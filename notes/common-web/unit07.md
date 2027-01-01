## 동일 출처 정책과 CORS

브라우저는 **동일 출처 정책(Same-Origin Policy, SOP)**으로 다른 출처의 응답을 스크립트가 읽지 못하게 막는다. **CORS(Cross-Origin Resource Sharing)**는 서버가 응답 헤더로 "이 출처는 읽어도 된다"고 이 제한을 풀어 주는 표준 절차다.

<br>

### 1. 동일 출처 정책이 필요한 이유

브라우저는 요청을 어느 페이지가 보냈든, 조건이 맞으면 **목적지 서버의 쿠키를 자동으로 붙인다**. 응답 읽기에 제한이 없다면 아무 사이트나 로그인한 사용자의 권한으로 데이터를 가져갈 수 있다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-web/unit07/sop-attack.png" width="100%">

<br>

### 2. 출처(Origin)와 차단 범위

**출처**는 `스킴(프로토콜) + 호스트 + 포트`의 조합이다. 셋 중 하나라도 다르면 다른 출처다.

| **비교 대상** (기준: `https://app.example.com`) | **동일 출처?** | **이유** |
| --- | --- | --- |
| **`https://app.example.com/users`** | **동일** | 경로는 무관 |
| **`http://app.example.com`** | 다름 | 스킴이 다름 |
| **`https://api.example.com`** | 다름 | 호스트(서브도메인)가 다름 |
| **`https://app.example.com:8443`** | 다름 | 포트가 다름 |

SOP는 다른 출처로 **보내거나 가져다 쓰는 것**은 대체로 허용하고, 스크립트가 **내용을 읽는 것**을 막는다.

| **동작** | **예** | **SOP** |
| --- | --- | --- |
| **삽입** | `<script src>`, 이미지, CSS, `<iframe>` 표시 | 허용 |
| **보내기** | 링크 이동, 리다이렉트, 폼 제출 | 허용 |
| **읽기** | `fetch`·XHR의 응답, 다른 출처의 `iframe` DOM·LocalStorage·쿠키 | **차단** |

다만 저장소마다 "남"을 가르는 범위가 다르다. **LocalStorage는 출처 단위**라 서브도메인끼리도 서로 읽지 못한다. **쿠키는 도메인 기준**이라 자신의 도메인이나 상위 도메인(예: `example.com`, 공개 접미사 제외)으로 설정할 수 있다(unit06 참고).

> 💡 SOP와 CORS는 **브라우저**가 강제하며, `curl`이나 서버 간 통신에는 적용되지 않는다. CORS 에러가 났는데 서버 로그에 요청이 있다면, **요청은 도착했고 브라우저가 응답 읽기를 거부한 것**이다.

<br>

### 3. CORS 동작 원리

브라우저가 요청에 `Origin` 헤더를 붙이면, 서버는 `Access-Control-Allow-Origin`으로 허용할 출처를 답한다. **서버는 선언만 하고, 검사와 차단은 브라우저가 한다.**

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-web/unit07/cors-flow.png" width="100%">

| **응답 헤더** (`Access-Control-` 생략) | **의미** | **쓰이는 응답** |
| --- | --- | --- |
| **Allow-Origin** | 허용할 출처 하나 또는 `*` | 프리플라이트 + 본 요청 |
| **Allow-Credentials** | `true`면 쿠키 등 인증 정보를 포함한 요청 허용 | 프리플라이트 + 본 요청 |
| **Allow-Methods** | 허용할 메서드 목록 | 프리플라이트 |
| **Allow-Headers** | 허용할 요청 헤더 목록 | 프리플라이트 |
| **Max-Age** | 프리플라이트 결과를 캐시할 시간(초) | 프리플라이트 |
| **Expose-Headers** | JS가 추가로 읽을 수 있는 응답 헤더 | 본 요청 |

> 💡 `Expose-Headers`가 없으면 JS가 읽을 수 있는 응답 헤더는 `Cache-Control`, `Content-Language`, `Content-Length`, `Content-Type`, `Expires`, `Last-Modified`, `Pragma`뿐이다.

<br>

### 4. 단순 요청과 프리플라이트

### 4-1. 단순 요청(Simple Request)

다음 조건을 **모두** 만족하면 브라우저는 사전 확인 없이 본 요청을 바로 보낸다.

| **항목** | **허용 범위** |
| --- | --- |
| **메서드** | `GET`, `HEAD`, `POST` |
| **직접 설정한 헤더** | `Accept`, `Accept-Language`, `Content-Language`, `Content-Type`, `Range`(단일 범위 값만, 예: `bytes=0-499`) 같은 **CORS 안전 목록**만 |
| **`Content-Type` 값** | `application/x-www-form-urlencoded`, `multipart/form-data`, `text/plain` |

기준은 **HTML 폼**이다. 폼은 CORS가 생기기 전부터 다른 출처로 요청을 보낼 수 있었고, 서버는 이미 그런 요청(CSRF)에 대비해야 했다. 그래서 폼 수준의 요청은 미리 허락받지 않아도 위험이 더 커지지 않는다고 본다. 단, 응답을 읽으려면 `Allow-Origin`이 여전히 필요하다.

> ⚠️ CORS는 **쓰기(부작용) 방어 수단이 아니다**. `Content-Type: text/plain`으로 보낸 `POST`는 CORS 헤더가 없어도 서버가 처리하고, 브라우저는 응답만 숨긴다. 폼 전송도 그대로 실행된다. CSRF는 서버가 `SameSite` 쿠키(다른 사이트발 요청에 쿠키 제한), CSRF 토큰(공격자가 모르는 값 요구), `Origin` 헤더 검증으로 따로 막는다(unit08 참고).

<br>

### 4-2. 프리플라이트(Preflight)

단순 요청 조건을 벗어나면 브라우저는 본 요청 전에 `OPTIONS`로 **허락을 먼저 구한다**. `PUT`·`DELETE` 메서드, `Authorization` 헤더, `Content-Type: application/json`이 대표적인 원인이다. 폼으로는 만들 수 없던 요청이라, CORS를 모르는 서버가 갑자기 받지 않도록 막는 장치다.

프리플라이트는 본 요청의 내용을 헤더로 미리 알리고, 서버는 짝이 되는 헤더로 허용 범위를 답한다.

| **묻는 것** | **요청 헤더** | **응답 헤더** |
| --- | --- | --- |
| **본 요청의 메서드** | `Access-Control-Request-Method` | `Access-Control-Allow-Methods` |
| **본 요청에 쓸 헤더** | `Access-Control-Request-Headers` | `Access-Control-Allow-Headers` |

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-web/unit07/preflight.png" width="100%">

**프리플라이트가 실패하는 흔한 원인**

| **원인** | **실패하는 이유** |
| --- | --- |
| `OPTIONS` 라우트가 없어 `404`·`405` | 프리플라이트 응답은 **2xx**여야 통과 |
| 인증 미들웨어가 `401` 응답 | 허락 전이므로 브라우저가 **쿠키·인증 정보를 붙이지 않음** |
| 프리플라이트에 `3xx` 리다이렉트 응답 | `3xx`는 2xx가 아니므로 실패 |
| 커스텀 헤더를 `Allow-Headers`에 빠뜨림 | 허락받지 않은 헤더는 보낼 수 없음 |

프리플라이트는 왕복(RTT)을 한 번 더 쓰므로 `Access-Control-Max-Age`로 결과를 캐시한다. 캐시한 결과는 **같은 URL·메서드·헤더 조합**의 요청에 재사용된다. `Max-Age`를 지정하지 않으면 **5초**이고, 큰 값을 넣어도 Chromium(v76 이후)은 **2시간**(7200초), Firefox는 **24시간**(86400초)까지만 캐시한다.

<br>

### 5. credentials — 쿠키를 포함하는 요청

`fetch`는 기본값이 `credentials: 'same-origin'`이라 **다른 출처에는 쿠키를 보내지 않는다**. 보내려면 클라이언트와 서버 **양쪽 모두** 허용해야 한다.

```typescript
// 클라이언트: 다른 출처 요청에 쿠키 포함
const res = await fetch('https://api.io/me', {
  credentials: 'include', // XHR의 withCredentials = true
});
```

```http
Access-Control-Allow-Origin: https://app.com
Access-Control-Allow-Credentials: true
Vary: Origin
```

| **서버 응답** | **인증 정보 없는 요청** | **인증 정보 포함 요청** |
| --- | --- | --- |
| **Allow-Origin: `*`** | 가능 | **불가**, 출처를 명시 |
| **Allow-Headers / Methods: `*`** | 가능 (`Authorization` 헤더는 따로 나열) | `*`라는 **이름 그대로** 해석, 값을 나열 |
| **Allow-Credentials** | 불필요 | **`true` 필수** |

`*`를 금지하는 이유는 인증 정보가 실린 응답에 **그 사용자의 개인 데이터**가 담기기 때문이다. `*`가 통하면 어떤 사이트든 그 데이터를 읽게 되므로, 서버가 믿는 출처를 직접 지목하게 한다.

**쿠키는 SameSite 조건도 통과해야 한다.** CORS는 **출처**를, `SameSite`는 **사이트**(등록 가능한 도메인, eTLD+1 기준이며 스킴은 일부 맥락에서만 함께 본다)를 본다(unit06 참고).

| **페이지 → API** | **관계** | **쿠키를 쓰려면** |
| --- | --- | --- |
| `app.example.com` → `app.example.com/api` | 같은 출처 | CORS 설정 불필요 |
| `app.example.com` → `api.example.com` | 다른 출처, **같은 사이트** | CORS credentials 설정 (`SameSite=Lax`로도 전송) |
| `app.com` → `api.io` | 다른 출처, **다른 사이트** | CORS credentials + `SameSite=None; Secure` |

> ⚠️ **설정이 맞아도 쿠키가 안 갈 수 있다**: 마지막 경우의 쿠키는 서드파티 쿠키라서, 이를 차단하는 브라우저에서는 전송되지 않는다.

<br>

### 6. 우회와 정식 해결의 구분

| **방법** | **분류** | **판단** |
| --- | --- | --- |
| **서버가 정확한 CORS 헤더 응답** | **정식 해결** | 허용 출처를 목록으로 관리 |
| **리버스 프록시로 같은 출처에 배치** | **정식 해결** | 교차 출처가 아니게 되어 CORS가 필요 없음 |
| **BFF(프론트 전용 서버) 경유** | **정식 해결** | 서버가 외부 API 호출, 비밀 키도 서버에 보관 |
| **개발 서버의 proxy 설정** | 개발용 우회 | 로컬에서만 유효, 배포용 해결은 따로 필요 |
| **요청 `Origin`을 검증 없이 반영** | **위험** | 아무 사이트나 로그인 사용자의 데이터를 읽음 |
| **공개 CORS 프록시 경유** | **위험** | 요청·응답과 인증 정보가 제3자를 거침 |
| **브라우저 보안 해제, 확장 프로그램** | 해결 아님 | 내 PC에서만 동작 |

여러 출처를 허용해야 하면 요청의 `Origin`을 **허용 목록과 대조한 뒤** 그 값을 돌려준다.

```typescript
// 안티패턴: 검증 없이 반영 → 사실상 SOP 해제
res.setHeader('Access-Control-Allow-Origin', req.headers.origin ?? '*');
res.setHeader('Access-Control-Allow-Credentials', 'true');

// 개선: 허용 목록에 있을 때만 반영
const ALLOWED = new Set(['https://app.com', 'https://admin.app.com']);
const origin = req.headers.origin;
res.setHeader('Vary', 'Origin'); // 캐시가 출처별로 응답을 구분하도록
if (origin && ALLOWED.has(origin)) {
  res.setHeader('Access-Control-Allow-Origin', origin);
  res.setHeader('Access-Control-Allow-Credentials', 'true');
}
```

> ⚠️ `Vary: Origin`을 빠뜨리면 캐시가 `https://app.com`용 응답을 `https://admin.app.com` 요청에 그대로 돌려줘 **간헐적인** CORS 에러가 생긴다(unit09 참고).

리버스 프록시 방식은 브라우저가 한 곳에만 요청하고, 서버 쪽에서 경로로 나눠 전달한다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-web/unit07/reverse-proxy.png" width="100%">

<br>

### 7. 다른 출처의 창과 통신 — postMessage

CORS는 **서버 응답**을 공유하는 절차라, 부모 페이지와 다른 출처 `iframe`(또는 팝업) 사이의 데이터 교환에는 쓸 수 없다. DOM 접근은 SOP가 막으므로 `window.postMessage`로 보내고 `message` 이벤트로 받는다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-web/unit07/postmessage.png" width="100%">

```javascript
// 부모(https://app.com): 받을 출처를 지정해서 보냄
const frame = document.querySelector('#pay').contentWindow;
frame.postMessage({ type: 'order', id: 1 }, 'https://pay.io');

// iframe(https://pay.io): 보낸 출처부터 확인
window.addEventListener('message', (event) => {
  if (event.origin !== 'https://app.com') return;
  if (event.data?.type !== 'order') return; // 데이터 형식 확인
  event.source.postMessage({ type: 'paid' }, event.origin);
});
```

| **확인할 것** | **생략하면** |
| --- | --- |
| **보낼 때**: `targetOrigin`에 `*` 대신 정확한 출처 | 대상 창이 악성 사이트로 이동해 있으면 **데이터가 유출**됨 |
| **받을 때**: `event.origin` | 이 창의 참조를 가진 아무 사이트가 **가짜 메시지를 주입**함 |
| **받을 때**: `event.data`의 형식 | 믿는 출처가 뚫렸을 때 XSS 등이 내 페이지로 번짐 |

<br>

### 8. 정리 — 증상으로 원인 찾기

| **증상** | **원인** | **해결** |
| --- | --- | --- |
| **응답은 200인데 CORS 에러** | `Allow-Origin` 누락·불일치 | 서버에 정확한 출처 명시 |
| **`OPTIONS` 요청이 실패** | 라우트 없음, 인증 미들웨어가 차단 | 인증 전에 2xx로 응답 |
| **쿠키가 전송되지 않음** | `credentials: 'include'` 누락, `SameSite` 제한 | 클라이언트 설정, 다른 사이트면 `SameSite=None; Secure` |
| **쿠키를 보냈는데 응답을 못 읽음** | `Allow-Origin: *`, `Allow-Credentials` 누락 | 출처 명시 + `true` |
| **가끔만 실패** | `Vary: Origin` 누락 | `Vary: Origin` 추가 |
| **커스텀 응답 헤더를 못 읽음** | `Expose-Headers` 누락 | 읽을 헤더를 나열 |
