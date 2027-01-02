# 출처 기록: web-security/unit05

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `63c147f2ae07`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 42 · 틀림 1 · 조건 빠짐 5 · 과장 2 · 빠진 개념 2 · 그림 오류 0 · 흐름 2 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 표준 | [Fetch Standard - WHATWG](https://fetch.spec.whatwg.org/) (Living Standard, 2027-01-02 열람) | 73행, 75행, 155행 |
| 표준 | [RFC 9111 HTTP Caching](https://www.rfc-editor.org/rfc/rfc9111.html) (RFC 9111 (2022)) | 180행 |
| 공식 | [Cross-Origin Resource Sharing (CORS) - MDN](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/CORS) (2027-01-02 열람) | 68행, 69행, 70행, 71행, 73행, 75행, 93행, 104행, 150행, 151행, 152행, 157행, 170행, 192행, 206행 |
| 공식 | [Same-origin policy - MDN](https://developer.mozilla.org/en-US/docs/Web/Security/Same-origin_policy) (2027-01-02 열람) | 9행, 15행, 27행, 28행, 29행, 30행, 32행, 38행, 42행, 43행, 44행, 48행, 52행, 58행 |
| 공식 | [Access-Control-Max-Age - MDN](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Access-Control-Max-Age) (2027-01-02 열람) | 89행, 90행, 91행 |
| 공식 | [Access-Control-Allow-Headers - MDN](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Access-Control-Allow-Headers) (2027-01-02 열람) | 153행, 167행, 168행 |
| 공식 | [CORS-safelisted response header - MDN](https://developer.mozilla.org/en-US/docs/Glossary/CORS-safelisted_response_header) (2027-01-02 열람) | 114행, 118행 |
| 공식 | [Cross-Site Request Forgery Prevention Cheat Sheet - OWASP](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html) (2027-01-02 열람) | 198행, 208행, 210행 |
| 공식 | [RequestInit - MDN](https://developer.mozilla.org/en-US/docs/Web/API/RequestInit) (2027-01-02 열람) | 125행 |
| 공식 | [Access-Control-Allow-Origin - MDN](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Access-Control-Allow-Origin) (2027-01-02 열람) | 101행, 108행, 184행 |
| 공식 | [State Partitioning - MDN](https://developer.mozilla.org/en-US/docs/Web/Privacy/Guides/State_Partitioning) (2027-01-02 열람) | 184행 |

## 고칠 곳

- **38행 조건 빠짐**: SOP는 모든 교차 출처 동작을 막지 않는다. 막는 대상은 **응답 읽기**다.
  - 네트워크 요청에서는 응답 읽기가 대상이라고 범위를 한정하고, 다른 출처 창·iframe의 DOM 접근과 localStorage 같은 저장소 접근도 SOP가 제한한다고 한 문장 덧붙인다.
  - 원문: "Each origin gets its own separate storage, and JavaScript in one origin cannot read from or write to the storage belonging to another origin."
  - 출처: [Same-origin policy - MDN](https://developer.mozilla.org/en-US/docs/Web/Security/Same-origin_policy)
- **48행 조건 빠짐**: 그림에서 ①은 막히지 않는다. 막히는 지점은 ②다.
  - 폼과 같은 모양의 단순 요청 기준이며, 사전 요청이 필요한 요청은 허용되지 않으면 전송되지 않는다(§5)고 덧붙인다.
  - 원문: "Some HTTP requests require preflight."
  - 출처: [Same-origin policy - MDN](https://developer.mozilla.org/en-US/docs/Web/Security/Same-origin_policy)
- **155행 과장**: 서버는 요청을 정상 처리해 응답하지만, 허용 헤더가 없으면
  - 서버가 허용하지 않는 출처를 403으로 직접 거절하도록 구현할 수도 있으므로, '단순 요청이라면 대개 서버는 정상 처리한다'로 낮춘다.
  - 원문: "the 403 status"
  - 출처: [Fetch Standard - WHATWG](https://fetch.spec.whatwg.org/)
- **170행 조건 빠짐**: 어느 사이트든 로그인 상태의 응답을 읽을 수 있음
  - 쿠키가 실제로 전송되는 경우(SameSite·서드파티 쿠키 정책에 막히지 않을 때)라는 조건을 붙인다.
  - 원문: "Third-party cookie policies may prevent third-party cookies being sent in requests, effectively stopping a site from making credentialed requests even if permitted by the third-party server (using `Access-Control-Allow-Credentials`)."
  - 출처: [Cross-Origin Resource Sharing (CORS) - MDN](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/CORS)
- **184행 조건 빠짐**: `Vary`가 없으면 CDN이나 브라우저 캐시는 URL만으로 응답을 찾는다
  - URL만으로 찾는 예는 CDN 같은 공유 캐시로 한정하고, HTTP 캐시를 최상위 사이트별로 나누는 브라우저에서는 a.com의 응답이 b.com에 재사용되지 않으며 같은 사이트의 다른 서브도메인 사이에서 문제가 된다고 구분한다.
  - 원문: "As such, the following network APIs and caches are **permanently** partitioned by the top-level site."
  - 출처: [State Partitioning - MDN](https://developer.mozilla.org/en-US/docs/Web/Privacy/Guides/State_Partitioning)
- **192행 과장**: 두 요청의 `Allow-Origin`이 같게 나오고 `Vary: Origin`이 없으면 원인이다
  - 서버가 출처 하나나 `*`를 고정으로 돌려줘도 같은 결과가 나오므로, 서버가 Origin별로 값을 바꾸는 설정이고 캐시에서 나온 응답임을 함께 확인했을 때 Vary 누락을 의심한다고 고친다.
  - 원문: "If the server specifies a single origin (that may dynamically change based on the requesting origin as part of an allowlist) rather than the `*` wildcard, then the server should also include `Origin` in the `Vary` response header"
  - 출처: [Cross-Origin Resource Sharing (CORS) - MDN](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/CORS)
- **208행 틀림**: 사전 요청은 방어 수단이 아니라 부수 효과다
  - 사전 요청이 생긴다는 사실만 믿으면 안 되지만, 서버가 커스텀 헤더나 Content-Type을 반드시 검사하고 허용 출처를 제한하면 사전 요청에 기대는 방어가 성립한다고 고친다.
  - 원문: "This defense relies on the CORS preflight mechanism which sends an `OPTIONS` request to verify CORS compliance"
  - 출처: [Cross-Site Request Forgery Prevention Cheat Sheet - OWASP](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html)
- **210행 조건 빠짐**: 실제 방어는 CSRF 토큰, SameSite 쿠키, Origin 검증으로 한다
  - SameSite는 단독 방어가 아니라 토큰 등에 더하는 보조 방어라고 구분한다.
  - 원문: "`SameSite` is useful as a defense-in-depth control but it does not replace a proper CSRF defense in most deployments."
  - 출처: [Cross-Site Request Forgery Prevention Cheat Sheet - OWASP](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html)

## 빠진 개념

- **fetch의 credentials 기본값(same-origin)과 교차 출처 쿠키 전송 조건**: §8 표에 credentials: 'include'가 설명 없이 나온다. 교차 출처 fetch는 기본으로 쿠키를 보내지 않는다는 점을 모르면 클라이언트와 서버 양쪽 설정이 모두 필요한 이유를 알 수 없다.
  - 원문: "Only send and include credentials for same-origin requests."
  - 출처: [RequestInit - MDN](https://developer.mozilla.org/en-US/docs/Web/API/RequestInit)
- **mode: 'no-cors'는 CORS 오류의 해결책이 아님(opaque 응답)**: CORS 오류를 만난 학습자가 바로 떠올리는 우회법인데, 오류만 사라지고 응답은 여전히 읽을 수 없다. SOP가 읽기를 막는다는 핵심과 바로 이어진다.
  - 원문: "The response is _opaque_, meaning that its headers and body are not available to JavaScript"
  - 출처: [RequestInit - MDN](https://developer.mozilla.org/en-US/docs/Web/API/RequestInit)

## 근거를 찾지 못한 곳

- 없음

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] 사전 요청이 생긴다는 사실만 믿으면 위험하지만, 서버가 커스텀 헤더나 Content-Type을 강제하고 허용 출처를 제한하면 사전 요청에 기대는 방어가 성립한다 (https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html)
  - 원문: "if the header does not exist, the backend rejects the request as potential forgery. / a simple mitigation is for the server or API to disallow these simple content types / you need to make sure the server only allows a few select origins that you definitively control"
- [overstated] CSRF 토큰과 Origin 검증도 방어 수단이며, SameSite 쿠키는 이들을 대신하지 않는 보조 방어다 (https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html)
  - 원문: "SameSite is useful as a defense-in-depth control but it does not replace a proper CSRF defense in most deployments."
- [supported] 네트워크 요청에서 막는 대상이 응답 읽기이며, 다른 출처 창·iframe의 DOM 접근과 localStorage 같은 저장소 접근도 제한한다 (https://developer.mozilla.org/en-US/docs/Web/Security/Same-origin_policy)
  - 원문: "Cross-origin reads are typically disallowed / When two documents do not have the same origin, these references provide very limited access to Window and Location objects / JavaScript in one origin cannot read from or write to the storage belonging to another origin."
- [supported] 단순 요청 기준이다. 사전 요청이 필요한 요청은 허용되지 않으면 전송되지 않는다 (https://developer.mozilla.org/en-US/docs/Web/Security/Same-origin_policy)
  - 원문: "if the request is a simple request, then the request will always be sent ... the real request will not be sent unless the server responds to the preflighted request with the appropriate CORS headers." (문서에서 글자로 확인하지 못함)
- [overstated] 단순 요청이라면 대개 서버는 정상 처리한다 (https://fetch.spec.whatwg.org/ (처방에 적힌 출처, 직접 열어 확인하지 않음))
  - 원문: "if the request is a simple request, then the request will always be sent, but the server must respond with the correct Access-Control-Allow-Origin header or the browser will not share the response with the caller." (문서에서 글자로 확인하지 못함)
- [supported] 쿠키가 실제로 전송되는 경우(SameSite·서드파티 쿠키 정책에 막히지 않을 때)에 그렇다 (https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/CORS)
  - 원문: "Third-party cookie policies may prevent third-party cookies being sent in requests, effectively stopping a site from making credentialed requests even if permitted by the third-party server (using Access-Control-Allow-Credentials)."
- [supported] URL만으로 찾는 예는 CDN 같은 공유 캐시로 한정한다. HTTP 캐시를 최상위 사이트별로 나누는 브라우저는 a.com의 응답을 b.com에 재사용하지 않지만, 같은 사이트의 서브도메인 사이에서는 문제가 될 수 있다 (https://developer.mozilla.org/en-US/docs/Web/Privacy/Guides/State_Partitioning)
  - 원문: "Because the key is created based on "scheme://eTLD+1", subdomains and port numbers are ignored. Hence a cache hit occurs." (문서에서 글자로 확인하지 못함)
- [supported] Origin별로 값을 바꾸는 서버이고 캐시에서 나온 응답임을 확인했을 때 Vary 누락을 의심한다. 고정값을 주는 설정이면 같은 것이 정상이다 (https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/CORS)
  - 원문: "If the server specifies a single origin (that may dynamically change based on the requesting origin as part of an allowlist) rather than the * wildcard, then the server should also include Origin in the Vary response header"
- [supported] fetch의 credentials 기본값은 same-origin이라 교차 출처 요청에 쿠키를 보내지 않으며, include로 켜야 한다 (https://developer.mozilla.org/en-US/docs/Web/API/RequestInit)
  - 원문: "Only send and include credentials for same-origin requests. / Defaults to same-origin. / Always include credentials, even for cross-origin requests."
- [supported] mode: 'no-cors'의 응답은 opaque라서 스크립트가 헤더와 본문을 읽을 수 없고 상태 코드는 0이다 (https://developer.mozilla.org/en-US/docs/Web/API/RequestInit)
  - 원문: "The response is opaque, meaning that its headers and body are not available to JavaScript, and its status code is always 0."
- [supported] SameSite·서드파티 쿠키 정책에 막히면 CORS 설정을 맞춰도 쿠키가 가지 않는다 (unit04 참조) (https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/CORS)
  - 원문: "When making credentialed requests to a different domain, third-party cookie policies will still apply. The policy is always enforced regardless of any setup on the server and the client as described in this chapter."
