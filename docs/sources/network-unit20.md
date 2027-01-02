# 출처 기록: network/unit20

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `392d1dcaee12`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 42 · 옛 정보 1 · 조건 빠짐 6 · 과장 3 · 근거 못 찾음 1 · 빠진 개념 2 · 그림 오류 0 · 흐름 3 · 인용 불일치 1

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 표준 | [RFC 10025 - Cookies: HTTP State Management Mechanism](https://www.rfc-editor.org/rfc/rfc10025.txt) (2026-12) | 48행, 37행, 95행, 93행 |
| 표준 | [RFC 6265 - HTTP State Management Mechanism](https://www.rfc-editor.org/rfc/rfc6265.txt) (2011-04) | 62행, 111행 |
| 표준 | [RFC Editor 안내 페이지 - RFC 6265](https://www.rfc-editor.org/info/rfc6265) (2027-01-02 확인) | 직접 근거 아님 |
| 표준 | [RFC 7519 - JSON Web Token (JWT)](https://www.rfc-editor.org/rfc/rfc7519.txt) (2015-05) | 145행, 164행 |
| 표준 | [RFC 7518 - JSON Web Algorithms (JWA)](https://www.rfc-editor.org/rfc/rfc7518.txt) (2015-05) | 162행, 176행, 180행 |
| 표준 | [RFC 7515 - JSON Web Signature (JWS)](https://www.rfc-editor.org/rfc/rfc7515.txt) (2015-05) | 153행, 145행, 177행, 178행, 182행 |
| 표준 | [RFC 8725 - JSON Web Token Best Current Practices](https://www.rfc-editor.org/rfc/rfc8725.txt) (2020-02) | 161행, 184행 |
| 표준 | [RFC 6750 - OAuth 2.0 Bearer Token Usage](https://www.rfc-editor.org/rfc/rfc6750.txt) (2012-10) | 직접 근거 아님 |
| 표준 | [RFC 9110 - HTTP Semantics](https://www.rfc-editor.org/rfc/rfc9110.html) (2022-06) | 3행, 15행 |
| 공식 | [MDN - Set-Cookie header](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Set-Cookie) (2027-01-02 확인) | 48행, 66행, 86행, 97행, 61행, 70행, 85행, 87행, 94행 |
| 공식 | [MDN - Using HTTP cookies](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Cookies) (2027-01-02 확인) | 24행, 37행, 45행, 46행, 50행, 103행 |
| 공식 | [MDN - Third-party cookies](https://developer.mozilla.org/en-US/docs/Web/Privacy/Guides/Third-party_cookies) (2027-01-02 확인) | 직접 근거 아님 |
| 공식 | [OWASP Session Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html) (2027-01-02 확인) | 105행, 77행, 122행, 132행, 133행, 135행, 139행 |
| 공식 | [OWASP JSON Web Token Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/JSON_Web_Token_Cheat_Sheet.html) (2027-01-02 확인) | 215행, 153행, 208행, 213행 |
| 공식 | [Redis - EXPIRE](https://redis.io/docs/latest/commands/expire/) (latest (2027-01-02 확인)) | 137행 |
| 공식 | [nginx - Using nginx as HTTP load balancer](https://nginx.org/en/docs/http/load_balancing.html) (2027-01-02 확인) | 190행 |

## 고칠 곳

- **48행 옛 정보**: 두 속성을 함께 쓰면 `Max-Age`가 우선한다(RFC 6265)
  - 우선순위 내용은 그대로 맞으므로 근거 표기만 RFC 6265에서 현행 표준인 RFC 10025(2026-12)로 바꾼다.
  - 원문: "Obsoletes: 6265"
  - 출처: [RFC 10025 - Cookies: HTTP State Management Mechanism](https://www.rfc-editor.org/rfc/rfc10025.txt)
- **48행 조건 빠짐**: `Expires`는 날짜를 브라우저 기준으로 해석하므로 서버와 시각이 다르면 어긋나기 쉽다
  - Firefox·Chromium 계열은 응답의 Date 헤더로 시각 차이를 보정하므로, 보정하지 않는 브라우저에서 어긋날 수 있다고 조건을 붙인다.
  - 원문: "Firefox and Chromium-based browsers internally use an expiry (max-age) value that is adjusted to compensate for clock difference, storing and expiring cookies based on the time intended by the server."
  - 출처: [MDN - Set-Cookie header](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Set-Cookie)
- **37행 과장**: 값이 바뀌어도 서버가 알아챌 방법이 없다
  - '서명하지 않은 쿠키라면 값이 바뀌어도 서버가 알아챌 수 없다'로 조건을 붙인다. 6절의 '서명이 없으면'이라는 설명과도 맞게 된다.
  - 원문: "Servers SHOULD encrypt and sign the contents of cookies (using whatever format the server desires)"
  - 출처: [RFC 10025 - Cookies: HTTP State Management Mechanism](https://www.rfc-editor.org/rfc/rfc10025.txt)
- **66행 조건 빠짐**: 서버는 자기 도메인이나 그 상위 도메인까지만 지정할 수 있고
  - 상위 도메인이라도 com, co.uk 같은 공개 접미사(public suffix)는 지정할 수 없다는 예외를 덧붙인다.
  - 원문: "It cannot be a public suffix such as `com`, `co.uk`, or `github.io`."
  - 출처: [MDN - Set-Cookie header](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Set-Cookie)
- **86행 조건 빠짐**: HTTPS 요청에만 쿠키 전송
  - HTTPS 요청에만 보내되 브라우저에 따라 localhost는 예외라고 짧게 덧붙인다.
  - 원문: "Indicates that the cookie is sent to the server only when a request is made with the `https:` scheme (except on localhost)"
  - 출처: [MDN - Set-Cookie header](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Set-Cookie)
- **95행 과장**: 항상 보낸다. `Secure`가 필수다
  - '항상 보낸다'를 'SameSite로는 제한하지 않는다. 다만 브라우저의 서드파티 쿠키 차단 정책으로 막힐 수 있다'로 바꾼다.
  - 원문: "Some user agents completely block third-party cookies by refusing to process third-party"
  - 출처: [RFC 10025 - Cookies: HTTP State Management Mechanism](https://www.rfc-editor.org/rfc/rfc10025.txt)
- **97행 조건 빠짐**: `SameSite`를 생략하면 일부 브라우저는 `Lax`로 처리한다(MDN)
  - 생략 시 적용되는 Lax는 설정한 지 2분 이내인 쿠키를 다른 사이트발 POST에도 보낼 수 있으므로, CSRF 방어가 목적이면 SameSite를 명시해야 한다고 덧붙인다.
  - 원문: "When `Lax` is applied as a default, a more permissive version is used. In this more permissive version, cookies are also included in `POST` requests, as long as they were set no more than two minutes before the request was made."
  - 출처: [MDN - Set-Cookie header](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Set-Cookie)
- **145행 조건 빠짐**: 점(`.`)으로 구분된 세 부분(헤더·페이로드·서명)이다
  - 세 부분 구조와 '페이로드는 암호화가 아니다'라는 설명은 흔히 쓰는 서명된 JWT(JWS) 기준이며, 내용을 암호화하는 JWE 형식도 있다고 한 문장으로 밝힌다.
  - 원문: "The number of parts in the JWT is dependent upon the representation of the resulting JWS using the JWS Compact Serialization or JWE using the JWE Compact Serialization."
  - 출처: [RFC 7519 - JSON Web Token (JWT)](https://www.rfc-editor.org/rfc/rfc7519.txt)
- **153행 조건 빠짐**: 페이로드는 **암호화가 아니라 Base64 인코딩**일 뿐이다
  - 'Base64 인코딩'을 JWT가 실제로 쓰는 'Base64url 인코딩'으로 바꾼다.
  - 원문: "Base64 encoding using the URL- and filename-safe character set defined in Section 5 of RFC 4648"
  - 출처: [RFC 7515 - JSON Web Signature (JWS)](https://www.rfc-editor.org/rfc/rfc7515.txt)
- **215행 과장**: 서버 수가 많고 즉시 무효화 요구가 약한 서비스는 JWT가 맞다
  - OWASP는 JWT가 꼭 필요한 구조가 아니면 전통적인 웹 앱에 서버 세션을 권하므로, 'JWT가 맞다'를 'JWT를 고려할 수 있다'로 낮추고 서버가 많아도 공유 저장소 세션이 가능하다고 적는다.
  - 원문: "server-side session management using opaque, cryptographically random session identifiers"
  - 출처: [OWASP JSON Web Token Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/JSON_Web_Token_Cheat_Sheet.html)

## 빠진 개념

- **토큰을 서버로 보내는 방법: Authorization: Bearer 헤더와 쿠키의 차이**: 4-1이 '서버는 토큰을 받으면'으로 시작하지만 토큰이 어떻게 전달되는지 설명이 없다. 헤더로 보내면 브라우저가 자동 첨부하지 않고, 쿠키에 담으면 2-3의 CSRF 문제가 그대로 적용된다는 점이 바로 이어지는 질문이다.
  - 원문: "Clients SHOULD make authenticated requests with a bearer token using the "Authorization" request header field" (문서에서 글자로 확인하지 못함)
  - 출처: [RFC 6750 - OAuth 2.0 Bearer Token Usage](https://www.rfc-editor.org/rfc/rfc6750.txt)
- **쿠키 크기 한도(이름+값 4096바이트)**: 2-4가 쿠키를 작게 유지하라고 하고 JWT를 쿠키에 담는 경우까지 다루지만, 한도를 넘으면 쿠키가 아예 무시된다는 사실이 없다.
  - 원문: "the sum of the lengths of cookie-name and cookie-value is more than 4096 octets"
  - 출처: [RFC 10025 - Cookies: HTTP State Management Mechanism](https://www.rfc-editor.org/rfc/rfc10025.txt)

## 근거를 찾지 못한 곳

- 105행: 서명까지 붙는 토큰은 세션 ID보다 훨씬 크다

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] Max-Age가 우선한다(RFC 10025) (https://www.rfc-editor.org/rfc/rfc10025.txt)
  - 원문: "If a cookie has both the Max-Age and the Expires attribute, the Max-Age attribute has precedence"
- [overstated] 서명하지 않은 쿠키는 값이 바뀌어도 서버가 알아챌 수 없다 (https://www.rfc-editor.org/rfc/rfc10025.txt)
  - 원문: "Servers SHOULD encrypt and sign the contents of cookies"
- [supported] SameSite로는 제한하지 않는다. 브라우저의 서드파티 쿠키 차단 정책으로 막힐 수 있다 (https://www.rfc-editor.org/rfc/rfc10025.txt (처방의 인용문 기준, 직접 조회 범위에서는 해당 문장 미확인))
  - 원문: "If the value is "None", the cookie will be sent with same-site and cross-site requests. / Some user agents completely block third-party cookies"
- [overstated] 기본 적용 Lax는 설정 2분 이내 쿠키를 다른 사이트발 POST에도 보내므로 CSRF 방어가 목적이면 명시해야 한다 (https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Set-Cookie)
  - 원문: "cookies are also included in POST requests, as long as they were set no more than two minutes before the request was made"
- [supported] Firefox·Chromium 계열은 Date 헤더로 보정하며, 보정하지 않는 브라우저에서 어긋날 수 있다 (https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Set-Cookie)
  - 원문: "Firefox and Chromium-based browsers internally use an expiry (max-age) value that is adjusted to compensate for clock difference"
- [supported] com, co.uk 같은 공개 접미사는 지정할 수 없다는 예외를 추가 (https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Set-Cookie)
  - 원문: "It cannot be a public suffix such as com, co.uk, or github.io."
- [supported] 브라우저에 따라 localhost는 예외 (https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Set-Cookie)
  - 원문: "the cookie is sent to the server only when a request is made with the https: scheme (except on localhost)"
- [supported] 흔히 쓰는 서명 형식(JWS) 기준이며 JWE 형식도 있다 (https://www.rfc-editor.org/rfc/rfc7519.txt (처방의 인용 기준))
  - 원문: "JWTs are always represented using the JWS Compact Serialization or the JWE Compact Serialization."
- [supported] Base64url 인코딩 (https://www.rfc-editor.org/rfc/rfc7515.txt (처방의 인용 기준))
  - 원문: "Each part contains a base64url-encoded value." (문서에서 글자로 확인하지 못함)
- [supported] JWT를 고려할 수 있다. 서버가 많아도 공유 저장소 세션이 가능하며, OWASP는 필요한 구조가 아니면 서버 세션을 권한다 (https://cheatsheetseries.owasp.org/cheatsheets/JSON_Web_Token_Cheat_Sheet.html)
  - 원문: "For traditional web applications, prefer server-side session management"
- [supported] Bearer 토큰은 Authorization 헤더로 보내며, 쿠키에 담으면 CSRF 방어가 필요하다 (https://www.rfc-editor.org/rfc/rfc6750.txt (직접 열어 확인))
  - 원문: "Implementations that do store bearer tokens in cookies MUST take precautions against cross-site request forgery." (문서에서 글자로 확인하지 못함)
- [not_supported] Authorization 헤더의 Bearer 토큰은 브라우저가 자동 첨부하지 않고 클라이언트 코드가 붙인다 (일반 지식. RFC 6750에는 이 문장이 없다)
  - 원문: "when a client application programmatically attaches an access token to outgoing requests" (문서에서 글자로 확인하지 못함)
- [supported] 이름과 값의 합이 4096바이트를 넘는 쿠키는 무시된다 (https://www.rfc-editor.org/rfc/rfc10025.txt)
  - 원문: "If the sum of the lengths of cookie-name and cookie-value is more than 4096 octets"
- [overstated] 예시 페이로드를 HS256으로 서명한 토큰(헤더 alg·typ, 공백 없는 JSON)은 143자로, 32자 세션 ID의 4배가 넘는다 (직접 계산: 헤더 36 + 페이로드 62 + 서명 43 + 점 2 (코드 실행 없이 Base64url 길이 산술))
  - 원문: "with all trailing '=' characters omitted" (문서에서 글자로 확인하지 못함)
- [supported] 스티키 세션은 같은 클라이언트를 같은 서버로 보내며, 그 서버가 내려가면 메모리의 세션을 잃는다 (https://nginx.org/en/docs/http/load_balancing.html (처방이 제시한 출처, 직접 열지 않음))
  - 원문: "If an EC2 instance fails or becomes unavailable, the sticky session is broken, and the user's session state is lost." (문서에서 글자로 확인하지 못함)
