# 출처 기록: web-security/unit06

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `e0d14ac432be`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 52 · 조건 빠짐 4 · 과장 3 · 근거 못 찾음 5 · 빠진 개념 3 · 그림 오류 1 · 흐름 2 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 표준 | [RFC 9110 HTTP Semantics](https://www.rfc-editor.org/rfc/rfc9110.html) (2022-06) | 3행, 16행 |
| 표준 | [RFC 7519 JSON Web Token](https://www.rfc-editor.org/rfc/rfc7519.html) (2015-05) | 51행, 56행, 59행, 87행, 130행 |
| 표준 | [RFC 7515 JSON Web Signature](https://www.rfc-editor.org/rfc/rfc7515.html) (2015-05) | 55행, 57행, 75행, 83행 |
| 표준 | [RFC 8725 JWT Best Current Practices](https://www.rfc-editor.org/rfc/rfc8725.html) (2020-02) | 61행, 89행 |
| 표준 | [RFC 6749 OAuth 2.0](https://www.rfc-editor.org/rfc/rfc6749.html) (2012-10) | 168행, 170행, 180행, 186행, 187행 |
| 표준 | [RFC 6750 Bearer Token Usage](https://www.rfc-editor.org/rfc/rfc6750.html) (2012-10) | 84행, 113행, 151행, 170행 |
| 표준 | [RFC 9700 OAuth 2.0 Security BCP](https://www.rfc-editor.org/rfc/rfc9700.html) (2025-01) | 130행, 172행, 189행 |
| 표준 | [RFC 7636 PKCE](https://www.rfc-editor.org/rfc/rfc7636.html) (2015-09) | 직접 근거 아님 |
| 표준 | [OpenID Connect Core 1.0](https://openid.net/specs/openid-connect-core-1_0.html) (1.0) | 191행 |
| 공식 | [OWASP JSON Web Token Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/JSON_Web_Token_Cheat_Sheet.html) (현행 웹판) | 38행, 45행, 69행, 75행, 89행, 97행, 98행, 99행, 102행, 123행, 128행, 140행, 141행, 152행, 174행 |
| 공식 | [OWASP Session Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html) (현행 웹판) | 22행, 26행, 29행, 30행, 101행, 112행 |
| 공식 | [OWASP Authorization Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html) (현행 웹판) | 11행, 12행, 153행, 155행 |
| 공식 | [OWASP Microservices Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Microservices_Security_Cheat_Sheet.html) (현행 웹판) | 79행, 100행, 124행, 126행 |
| 공식 | [OWASP Identity Propagation Patterns Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Identity_Propagation_Patterns_Cheat_Sheet.html) (현행 웹판) | 130행 |

## 고칠 곳

- **12행 과장**: 인가보다 **먼저** 수행         | 인증 **이후** 수행
  - '보통 인증 뒤에 수행한다. 공개 자원처럼 인증 없이 접근을 허용하는 인가 판단도 있다'로 완화한다.
  - 원문: "authentication is not always required for accessing resources"
  - 출처: [OWASP Authorization Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html)
- **16행 과장**: **403**은 "인증은 되었으나 권한이 없음"을 의미한다
  - 403은 '서버가 요청을 이해했지만 수행을 거부함'이고 권한 부족이 대표적인 경우라고 적는다.
  - 원문: "However, a request might be forbidden for reasons unrelated to the credentials."
  - 출처: [RFC 9110 HTTP Semantics](https://www.rfc-editor.org/rfc/rfc9110.html)
- **51행 조건 빠짐**: `Header.Payload.Signature`를 점(`.`)으로 이은 문자열이고, 각 부분은 Base64URL로 인코딩된다
  - 이 구조는 가장 흔한 서명형(JWS) JWT의 구조이고, 내용을 암호화하는 JWE 형식도 있다고 한 구절 덧붙인다.
  - 원문: "If the JOSE Header is for a JWE, the JWT is represented as a JWE and the claims are encrypted,"
  - 출처: [RFC 7519 JSON Web Token](https://www.rfc-editor.org/rfc/rfc7519.html)
- **61행 조건 빠짐**: 비밀 키 `my-secret`으로 HS256 서명한 실제 토큰이다
  - `my-secret`은 설명용이며 실제 HS256 키는 추측할 수 없는 긴 난수여야 하고, 약한 키는 토큰 하나만 얻어도 오프라인 대입으로 알아낼 수 있다고 밝힌다. (서명값 자체는 계산으로 확인하지 못했다.)
  - 원문: "human-memorizable passwords MUST NOT be directly used as the key to a keyed-MAC algorithm such as "HS256""
  - 출처: [RFC 8725 JWT Best Current Practices](https://www.rfc-editor.org/rfc/rfc8725.html)
- **123행 과장**: 서명만 검증, 저장소 불필요
  - '저장소 조회 없이 서명과 클레임(exp·iss·aud)을 검증'으로 바꾸고, 3절 그림의 '서명만 검증·서명만 확인한다'도 같은 뜻으로 고친다.
  - 원문: "signature and the expiration accepts any token that key has signed, whatever `iss` and `aud` it carries."
  - 출처: [OWASP JSON Web Token Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/JSON_Web_Token_Cheat_Sheet.html)
- **130행 조건 빠짐**: 서비스 A가 B를 호출할 때 받은 토큰을 `Authorization` 헤더로 넘겨 사용자 신원을 전달한다
  - 그대로 전달하는 방식은 토큰의 aud에 B도 포함될 때만 통하며, aud를 A로 제한했다면 인증 서버에서 B용 토큰으로 교환(Token Exchange)해야 한다고 조건을 붙인다.
  - 원문: "Use exchange when a downstream call needs a different audience or explicit delegation."
  - 출처: [OWASP Identity Propagation Patterns Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Identity_Propagation_Patterns_Cheat_Sheet.html)
- **170행 조건 빠짐**: Access Token의 구체적인 수명은 표준이 정하지 않고 서비스가 정한다
  - 강제 값은 없지만 RFC 6750 §5.3이 Bearer 토큰을 1시간 이하로 짧게 발급하도록 권고(SHOULD)한다고 적는다.
  - 원문: "Token servers SHOULD issue short-lived (one hour or less) bearer tokens, particularly when issuing tokens to clients"
  - 출처: [RFC 6750 Bearer Token Usage](https://www.rfc-editor.org/rfc/rfc6750.html)
- **그림 web-security/unit06/jwt-flow.png**: ⑤ '서명만 검증'과 하단 '서버는 서명만 확인한다'가 5절의 'exp가 지났으면 거부', token-refresh 그림의 '만료(exp) 확인'과 어긋난다. '서명·만료 등 검증'으로 바꿔야 한다.

## 빠진 개념

- **Refresh Token 회전(rotation)과 재사용 탐지**: 수명이 긴 Refresh Token이 탈취되면 어떻게 알아채는지가 9절에서 바로 이어지는 질문인데, '유출이 의심되면 폐기'만 있고 의심할 근거가 없다.
  - 원문: "Refresh tokens for public clients MUST be sender-constrained or use refresh token rotation as described in Section 4.14."
  - 출처: [RFC 9700 OAuth 2.0 Security BCP](https://www.rfc-editor.org/rfc/rfc9700.html)
- **PKCE의 동작 원리**: 10절이 PKCE를 반드시 써야 한다고만 하고, 무엇이며 시크릿 없이 어떻게 탈취된 코드를 막는지 설명하지 않는다. code_verifier와 그 변환값을 비교하는 원리가 필요하다.
  - 원문: "The authorization server transforms "code_verifier" and compares it to "t(code_verifier)" from (B)."
  - 출처: [RFC 7636 PKCE](https://www.rfc-editor.org/rfc/rfc7636.html)
- **OAuth 리다이렉트의 CSRF 방어(state)**: ⑤에서 서비스가 받은 코드가 이 사용자가 시작한 로그인의 것인지 확인하는 장치가 없다. 코드 노출만 다뤄 공격자의 코드를 주입하는 반대 방향이 빠진다.
  - 원문: "Clients MUST prevent Cross-Site Request Forgery (CSRF)."
  - 출처: [RFC 9700 OAuth 2.0 Security BCP](https://www.rfc-editor.org/rfc/rfc9700.html)

## 근거를 찾지 못한 곳

- 30행: 세션 저장소 **공유**(예: Redis), 세션 복제, 스티키 세션 같은 대책이 필요하다
- 83행: 서버가 재계산    pZUOVLKu3FMUWB...
- 98행: 세션 저장소 공유 필요                | **수평 확장에 유리**
- 101행: 세션 ID만 전송 (작음)                | 클레임 포함으로 상대적으로 큼
- 153행: 결제·권한 변경 같은 곳은 최신 권한 보장

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] my-secret은 설명용이며 실제 HS256 키는 추측할 수 없는 긴 난수여야 한다. 약한 키는 토큰 하나로 오프라인 대입이 가능하다 (https://www.rfc-editor.org/rfc/rfc8725.html)
  - 원문: "Such keys are vulnerable to offline brute-force or dictionary attacks once an attacker gets hold of such a token. / human-memorizable passwords MUST NOT be directly used as the key to a keyed-MAC algorithm such as "HS256"."
- [supported] 저장소 조회 없이 서명과 클레임을 검증 (https://cheatsheetseries.owasp.org/cheatsheets/JSON_Web_Token_Cheat_Sheet.html)
  - 원문: "Claim validation is still required before accepting the token. / JWTs are often used to implement stateless user sessions."
- [supported] aud에 B가 포함될 때만 그대로 전달할 수 있고, aud를 A로 제한했다면 B용 토큰으로 교환(Token Exchange)해야 한다 (https://cheatsheetseries.owasp.org/cheatsheets/Identity_Propagation_Patterns_Cheat_Sheet.html)
  - 원문: "This is reasonable when services share the token's validation profile and the token is intended for those services. / Use exchange when a downstream call needs a different audience or explicit delegation."
- [supported] 강제 값은 없지만 RFC 6750 §5.3이 Bearer 토큰을 1시간 이하로 발급하도록 권고(SHOULD)한다 (https://www.rfc-editor.org/rfc/rfc6750.html)
  - 원문: "Token servers SHOULD issue short-lived (one hour or less) bearer tokens, particularly when issuing tokens to clients that run within a web browser or other environments where information leakage may occur."
- [supported] 보통 인증 이후에 수행하며, 공개 자원처럼 인증 없이 접근을 허용하는 인가 판단도 있다 (https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html)
  - 원문: "authentication is not always required for accessing resources / an unauthenticated user may be authorized to access certain public resources, such as an image or login page"
- [supported] 403은 서버가 요청을 이해했지만 수행을 거부한다는 뜻이며, 권한 부족이 대표적인 경우다 (https://www.rfc-editor.org/rfc/rfc9110.html)
  - 원문: "The 403 (Forbidden) status code indicates that the server understood the request but refuses to fulfill it. / If authentication credentials were provided in the request, the server considers them insufficient to grant access."
- [overstated] 이 구조는 가장 흔한 서명형(JWS) JWT의 것이며, 내용을 암호화하는 JWE 형식도 있다 (https://www.rfc-editor.org/rfc/rfc7519.html)
  - 원문: "the JWT is represented as a JWS and the claims are digitally signed or MACed / the JWT is represented as a JWE and the claims are encrypted"
- [supported] Refresh Token 회전: 재발급마다 새 토큰을 주고 이전 것을 무효화하며, 무효 토큰이 다시 오면 현재 유효한 Refresh Token도 폐기한다 (https://www.rfc-editor.org/rfc/rfc9700.html)
  - 원문: "the authorization server issues a new refresh token with every access token refresh response. / The previous refresh token is invalidated / it will revoke the active refresh token"
- [supported] PKCE: code_challenge(code_verifier의 SHA-256, Base64URL)를 인가 요청에, code_verifier를 토큰 요청에 보내고 서버가 일치할 때만 토큰을 준다 (https://www.rfc-editor.org/rfc/rfc7636.html)
  - 원문: "code_challenge = BASE64URL-ENCODE(SHA256(ASCII(code_verifier))) / The client sends the code challenge as part of the OAuth 2.0 Authorization Request. / If the values are not equal, an error response indicating "invalid_grant""
- [supported] state에 무작위 값을 보내고 돌아온 값을 확인해 CSRF를 막는다 (https://www.rfc-editor.org/rfc/rfc9700.html)
  - 원문: "pass a random value, also known as a CSRF Token, in the `state` parameter / one-time use CSRF tokens carried in the `state` parameter that are securely bound to the user agent MUST be used"
- [supported] JWT 검증 때 iss와 aud 클레임도 확인한다 (https://cheatsheetseries.owasp.org/cheatsheets/JSON_Web_Token_Cheat_Sheet.html (처방의 인용에 근거, 직접 조회하지 않음))
  - 원문: "Validate `iss` against what the deployment trusts / Validate that the recipient's own identifier is present in `aud`"
