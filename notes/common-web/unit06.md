## 브라우저 저장소와 세션 유지

HTTP는 상태를 기억하지 않는다(stateless). 로그인에 성공해도 다음 요청 `GET /orders`만 보고는 서버가 누구인지 알 수 없어, **브라우저가 식별 정보를 저장했다가 다시 보내야** 로그인과 장바구니가 유지된다.

<br>

### 1. 세 저장소 한눈에 비교

저장소는 **Cookie**와 **Web Storage**(LocalStorage·SessionStorage)로 나뉜다. 가장 큰 차이는 서버로 자동 전송되는지다.

| **항목** | **Cookie** | **Web Storage** |
| --- | --- | --- |
| **서버 전송** | 조건에 맞는 요청에 **자동 첨부** | 전송 안 함 |
| **서버에서 설정** | `Set-Cookie` 헤더로 가능 | 불가 |
| **JS 접근 차단** | `HttpOnly`로 가능 | 불가 (항상 JS에서 읽힘) |
| **수명** | `Expires`/`Max-Age`, 없으면 브라우저 세션 동안 | Local은 **직접 삭제할 때까지**, Session은 **탭을 닫을 때까지** |
| **범위** | 도메인 + 경로 | 출처(Origin), Session은 **탭 단위**까지 |
| **용량** | 쿠키당 약 **4KB**, 도메인당 개수 제한 | 출처당 Local·Session 각각 **5MiB** |
| **API** | `document.cookie` (문자열 파싱) | `setItem`·`getItem` (동기) |

> 💡 셋의 차이는 **"서버로 자동 전송되는가", "수명", "JS에서 읽을 수 있는가"** 세 축으로 답한다.

<br>

### 2. Cookie

### 2-1. 동작 방식

쿠키는 서버가 `Set-Cookie` 응답 헤더로 내려주고, 브라우저가 저장했다가 **조건이 맞는 요청마다 `Cookie` 헤더에 실어 보내는** 작은 데이터다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-web/unit06/cookie-flow.png" width="100%">

```javascript
// HttpOnly가 아닌 쿠키만 JS에서 읽고 쓸 수 있다
document.cookie = 'theme=dark; Path=/; Max-Age=2592000; SameSite=Lax';

const theme = document.cookie
  .split('; ')
  .find((row) => row.startsWith('theme='))
  ?.split('=')[1];
```

<br>

### 2-2. 쿠키 속성

| **속성** | **의미** | **미지정 시** |
| --- | --- | --- |
| **Expires / Max-Age** | 만료 시각 / 남은 초. 둘 다 있으면 `Max-Age` 우선 | **세션 쿠키** (브라우저 종료 시 삭제) |
| **Domain** | 지정한 도메인과 **그 서브도메인**에 전송 | 설정한 호스트에만 전송 (서브도메인 제외) |
| **Path** | 쿠키를 보낼 경로 접두사 | 요청 URL의 디렉터리 |
| **Secure** | **HTTPS**에서만 전송 (localhost는 예외) | HTTP에서도 전송 (도청 위험) |
| **HttpOnly** | JS에서 **읽기·쓰기 불가** | JS에서 읽힘 → XSS로 탈취 가능 |
| **SameSite** | 크로스 사이트 요청에 첨부할지 결정 | 브라우저마다 다름 (2-4) |

> ⚠️ 쿠키를 보낼지 정하는 범위에는 **포트와 스킴 항목이 없다**. 그래서 `http://example.com`이 설정한 쿠키는 `Secure`가 없으면 `https://example.com:8443`에도 전송된다. LocalStorage는 스킴·호스트·포트가 모두 같은 **출처** 단위다(unit07 참고).

<br>

### 2-3. Domain — 범위를 넓힐 때의 위험

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-web/unit06/cookie-domain.png" width="100%">

`Domain`을 상위 도메인으로 넓히면 두 가지가 위험해진다.

- **유출**: 취약하거나 탈취된 서브도메인에도 세션 쿠키가 전송된다. 그 서버는 `Cookie` 헤더를 그대로 읽으므로 `HttpOnly`로도 막지 못한다
- **덮어쓰기**: 어느 서브도메인이든 `Domain=example.com` 쿠키를 설정해, 다른 서브도메인이 쓰는 쿠키를 바꿔치기할 수 있다

범위는 **기본은 `Domain` 생략**, 여러 서브도메인이 로그인을 꼭 공유해야 하고 모두 믿을 수 있을 때만 지정한다. 이름을 `__Host-`로 시작하면 브라우저가 `Secure`, `Path=/`, `Domain` 없음을 강제해, 서브도메인의 덮어쓰기도 막는다.

<br>

### 2-4. SameSite 속성

브라우저는 **요청을 어디서 시작했는지가 아니라 어디로 보내는지**를 보고 쿠키를 붙인다. 그래서 `evil.com`이 몰래 보낸 송금 요청에도 `mybank.com`의 로그인 쿠키가 실릴 수 있고, 이것이 CSRF다(unit08 참고). `SameSite`는 **다른 사이트에서 시작된 요청**에 쿠키를 붙일지 정하며, CSRF 토큰 같은 주 방어에 더하는 **보조(심층) 방어**다.

| **값** | **크로스 사이트 요청에 쿠키 전송** | **용도** |
| --- | --- | --- |
| **Strict** | 전송 안 함. 외부 링크로 들어온 첫 화면은 로그아웃처럼 보임 | 은행·결제처럼 보안이 최우선인 쿠키 |
| **Lax** | **최상위 탐색(주소창의 페이지가 바뀜) + 안전한 메서드(GET 등)**일 때만. 이미지 태그·`fetch`·POST 폼은 제외 | 일반 세션 쿠키의 기본 선택 |
| **None** | 항상 전송. **`Secure` 필수** | 서드파티 임베드(결제 위젯, SSO iframe) |

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-web/unit06/samesite-matrix.png" width="100%">

- **사이트**는 출처보다 넓은 **스킴 + 등록 가능한 도메인(eTLD+1)** 기준이다. `a.example.com`과 `b.example.com`은 다른 출처지만 같은 사이트다
- `None`에 `Secure`가 필수인 이유: 다른 사이트에서 보내는 요청에도 실리는 쿠키가 평문 HTTP로 나가면 도청에 노출된다. 그래서 Chrome·Edge·Firefox는 `Secure` 없는 `None` 쿠키를 거부한다
- 미지정 시 Chrome·Edge는 `Lax`로 취급하지만 Firefox·Safari는 기본 적용하지 않으므로 **직접 명시한다**. Chrome이 기본값으로 적용한 `Lax`는 설정한 지 2분 이내의 쿠키를 크로스 사이트 POST에도 보낸다

```http
# 나쁜 예: HTTP로 전송되고, JS로 읽히고, SameSite는 브라우저에 맡겨진다
Set-Cookie: sid=abc123

# 좋은 예: 전송 조건을 좁힌다
Set-Cookie: sid=abc123; Path=/; Secure; HttpOnly; SameSite=Lax
```

> ⚠️ **API로 쿠키가 안 붙는 문제**: `app.example.com` → `api.example.com`은 같은 사이트라 `Lax`로도 쿠키 조건은 맞다. 다른 출처로 보내는 요청의 `credentials` 설정은 unit07을 참고한다. `app.com` → `api.io`처럼 **사이트가 다르면** `SameSite=None; Secure`가 필요하다. 서드파티 쿠키는 브라우저 정책에 따라 차단될 수 있다.

<br>

### 3. Web Storage — LocalStorage와 SessionStorage

둘 다 **키-값 문자열 저장소**이고 API가 같다. 수명과 범위만 다르다.

| **구분** | **LocalStorage** | **SessionStorage** |
| --- | --- | --- |
| **새로고침** | 유지 | 유지 |
| **탭을 닫으면** | 유지 | **삭제** |
| **탭 간 공유** | 같은 출처의 탭끼리 공유 | 탭마다 따로 |

```javascript
// 값은 항상 문자열이므로 객체는 직렬화한다
localStorage.setItem('settings', JSON.stringify({ theme: 'dark' }));
const settings = JSON.parse(localStorage.getItem('settings') ?? '{}');
localStorage.removeItem('settings');

// 이 탭에서만 유지되는 임시 저장
sessionStorage.setItem('draft', textarea.value);

// '다른 탭'이 localStorage를 바꾸면 발생 (바꾼 탭에서는 발생하지 않음)
window.addEventListener('storage', (e) => {
  if (e.key === 'settings') applySettings(JSON.parse(e.newValue ?? '{}'));
});
```

| **주의점** | **대응** |
| --- | --- |
| API가 **동기**라 큰 값을 다루면 메인 스레드를 막음 (unit03 참고) | 수 MB 이상은 비동기인 **IndexedDB** |
| 용량을 넘으면 `QuotaExceededError` | `try/catch`로 감쌈 |
| 사용자가 저장을 차단하면 접근 시 `SecurityError` | `try/catch`로 감쌈 |
| 서버로 전송되지 않음 | 서버에 보낼 값은 JS가 헤더에 직접 첨부 |

> ⚠️ Web Storage에는 `HttpOnly` 같은 보호 수단이 **없다**. 서드파티 스크립트나 XSS로 주입된 스크립트도 모두 읽을 수 있어, 액세스 토큰을 LocalStorage에 두는 것은 위험하다.

<br>

### 4. 세션 유지 방식

로그인 상태를 이어 가는 방식은 **서버 세션**과 **토큰**으로 나뉜다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-web/unit06/session-vs-token.png" width="100%">

서버 세션은 저장소에서 지우면 **즉시 무효화**되지만, 서버가 여러 대면 저장소를 공유해야 한다. 토큰은 저장소가 필요 없어 서버를 늘리기 쉽다. 대신 서버에 지울 것이 없어 **만료 전까지 유효**하고, 즉시 끊으려면 블랙리스트 같은 서버 상태를 따로 둬야 한다(common-server unit09 참고).

저장 위치에 따라 노출되는 공격이 달라진다.

| **방식** | **XSS 시 값 탈취** | **CSRF 위험** |
| --- | --- | --- |
| **세션 ID + HttpOnly 쿠키** | 불가 | 있음 → `SameSite`·CSRF 토큰으로 방어 |
| **토큰 + HttpOnly 쿠키** | 불가 | 있음 → `SameSite`·CSRF 토큰으로 방어 |
| **토큰 + Web Storage** | **가능** | 없음 (자동 첨부 안 됨) |

결국 **자동 첨부(CSRF 노출)**와 **JS 접근(XSS 노출)** 사이의 선택이다. `HttpOnly`는 탈취만 막을 뿐, 주입된 스크립트가 그 자리에서 요청을 보내는 것은 막지 못한다. 판단 기준은 unit08을 참고한다.

<br>

### 5. 로그인 상태 유지와 만료

### 5-1. 세션 쿠키와 영속 쿠키

`Expires`·`Max-Age`가 없으면 **세션 쿠키**, 있으면 정해진 때까지 디스크에 남는 **영속 쿠키**다. "로그인 상태 유지"는 체크 여부에 따라 둘 중 하나를 발급하고, **서버 세션의 만료도 함께** 늘려 구현한다.

```http
# 체크 안 함: 세션 쿠키 (서버 세션도 짧게)
Set-Cookie: sid=abc123; Path=/; Secure; HttpOnly; SameSite=Lax

# 체크함: 30일짜리 영속 쿠키 (서버 세션도 30일)
Set-Cookie: sid=abc123; Path=/; Secure; HttpOnly; SameSite=Lax; Max-Age=2592000
```

> ⚠️ 브라우저의 **세션 복원** 기능은 세션 쿠키까지 되살린다. "브라우저를 닫으면 로그아웃"을 쿠키에만 맡기면 안 된다.

### 5-2. 쿠키 만료와 서버 세션 만료

쿠키 만료는 **브라우저에게 하는 부탁**일 뿐이다. 값을 복사한 공격자는 만료와 상관없이 보낼 수 있고, `Cookie` 헤더에는 만료 정보가 없다. 그래서 서버가 세션 만료를 **따로 기록하고 검사**해야 한다.

| **어긋난 상황** | **결과** |
| --- | --- |
| **서버 세션이 먼저 만료** | 쿠키를 보내도 401. 사용자는 갑자기 로그아웃됨 |
| **쿠키가 먼저 만료·삭제** | 로그아웃처럼 보이지만 서버 세션은 남아, 복사된 ID는 계속 통함 |

### 5-3. 편의성과 보안의 절충

만료가 길수록 편하지만 탈취된 값을 쓸 수 있는 시간도 길어진다. 하나의 긴 만료 대신 여러 장치를 겹친다.

| **장치** | **하는 일** |
| --- | --- |
| **유휴 만료** | 일정 시간 요청이 없으면 종료 → 방치된 세션 정리 |
| **절대 만료** | 계속 써도 최대 수명이 지나면 재로그인 → 탈취범이 무한히 연장하지 못함 |
| **짧은 액세스 토큰 + 리프레시 토큰 회전** | 노출 시간은 짧게, 로그인은 길게 (common-server unit09 참고) |
| **민감 작업 재인증** | 비밀번호 변경·결제 때 다시 확인 → 세션만 훔쳐서는 못 함 |

<br>

### 6. 로그아웃

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-web/unit06/logout-server-session.png" width="100%">

쿠키 삭제는 **그 브라우저에서만** 값을 지운다. 이미 복사된 세션 ID를 못 쓰게 하려면 서버에서 없애야 한다.

1. **서버**: 세션을 삭제한다. 토큰 방식이면 리프레시 토큰을 폐기한다
2. **서버 → 브라우저**: `Max-Age=0`으로 쿠키를 만료시킨다. 이름·`Domain`·`Path`가 발급 때와 같아야 지워진다
3. **클라이언트**: 메모리와 Web Storage에 남은 사용자 데이터를 지운다
4. **다른 탭**: 로그아웃을 알려 화면을 초기화한다

```http
Set-Cookie: sid=; Path=/; Secure; HttpOnly; SameSite=Lax; Max-Age=0
```

쿠키는 탭끼리 공유되지만, 이미 열린 화면은 저절로 바뀌지 않는다. 같은 출처의 탭에 메시지를 보내는 `BroadcastChannel`(또는 LocalStorage에 값을 써서 `storage` 이벤트 발생)로 알린다.

```javascript
const channel = new BroadcastChannel('auth');

function leave() {
  sessionStorage.clear();            // 탭마다 따로이므로 각 탭에서 지운다
  location.replace('/login');
}

async function logout() {
  const res = await fetch('/logout', { method: 'POST' });
  if (!res.ok) return;               // 서버 세션이 남았으면 성공 처리하지 않는다
  channel.postMessage('logout');     // 다른 탭에 알림
  leave();
}

channel.onmessage = (e) => {
  if (e.data === 'logout') leave();
};
```

<br>

### 7. 정리 — 무엇을 어디에 둘까

| **필요한 것** | **저장소** | **이유** |
| --- | --- | --- |
| **서버가 매 요청 알아야 하는 식별자** | Cookie (`HttpOnly; Secure; SameSite`) | 자동 첨부 + JS 접근 차단 |
| **탭을 닫아도 남을 UI 설정·캐시** | LocalStorage | 탭 간 공유, 서버 전송 불필요 |
| **작성 중인 폼·탭별 임시 상태** | SessionStorage | 탭 닫으면 정리, 탭 간 간섭 없음 |
| **수 MB 이상의 구조화된 데이터** | IndexedDB | 비동기, 대용량, 인덱스 지원 |

> 💡 LocalStorage도 영원하지는 않다. 사용자가 지울 수 있고 브라우저가 정리할 수도 있다. 원본은 서버에 둔다.
