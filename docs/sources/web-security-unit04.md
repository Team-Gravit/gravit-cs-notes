# 출처 기록: web-security/unit04

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `546755220de4`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 40 · 조건 빠짐 2 · 과장 2 · 빠진 개념 2 · 그림 오류 0 · 흐름 2 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 표준 | [Cookies: HTTP State Management Mechanism (draft-ietf-httpbis-rfc6265bis)](https://httpwg.org/http-extensions/draft-ietf-httpbis-rfc6265bis.html) (편집자 초안) | 직접 근거 아님 |
| 공식 | [OWASP Cross-Site Request Forgery Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html) (2027-01-02 열람본) | 21행, 75행, 91행, 93행, 102행, 103행, 104행, 105행, 146행 |
| 공식 | [MDN Set-Cookie header](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Set-Cookie) (2027-01-02 열람본) | 85행, 86행, 87행, 89행, 91행, 122행, 148행 |
| 공식 | [MDN Cross-site request forgery (CSRF)](https://developer.mozilla.org/en-US/docs/Web/Security/Attacks/CSRF) (2027-01-02 열람본) | 3행, 22행, 23행, 25행, 33행, 59행, 89행, 101행, 117행, 124행 |
| 공식 | [OWASP Community: Cross Site Request Forgery (CSRF)](https://community.owasp.org/attacks/csrf) (2027-01-02 열람본) | 11행, 45행, 53행, 133행 |
| 공식 | [OWASP HTML5 Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/HTML5_Security_Cheat_Sheet.html) (2027-01-02 열람본) | 121행 |
| 공식 | [MDN Cross-Origin Resource Sharing (CORS)](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/CORS) (2027-01-02 열람본) | 9행, 111행, 167행 |
| 공식 | [MDN Third-party cookies](https://developer.mozilla.org/en-US/docs/Web/Privacy/Guides/Third-party_cookies) (2027-01-02 열람본) | 직접 근거 아님 |
| 공식 | [Chromium SameSite Updates](https://www.chromium.org/updates/same-site/) (2019~2020년 공지 기록) | 91행 |
| 공식 | [CWE-352: Cross-Site Request Forgery (CSRF)](https://cwe.mitre.org/data/definitions/352.html) (2027-01-02 열람본) | 42행, 135행, 169행 |

## 고칠 곳

- **9행 과장**: SameSite 제한이 없는 쿠키는 요청을 보낸 페이지가 어디든 붙는다(5절)
  - SameSite와 별개로 브라우저의 서드파티 쿠키 정책(Firefox·Safari는 기본 적용)이 img·fetch 같은 요청에서 쿠키를 뺄 수 있다는 단서를 달고, 5절 None 행의 '항상 보낸다'와 7절의 '쿠키도 붙는다'도 같은 기준으로 완화한다.
  - 원문: "Third-party cookie policies may prevent third-party cookies being sent in requests, effectively stopping a site from making credentialed requests even if permitted by the third-party server"
  - 출처: [MDN Cross-Origin Resource Sharing (CORS)](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/CORS)
- **21행 조건 빠짐**: 피해자가 대상 사이트에 이미 인증된 상태다
  - 세 조건은 로그인한 사용자의 권한을 도용하는 일반적인 CSRF의 조건이라고 한정하고, 피해자를 공격자 계정으로 로그인시키는 로그인 CSRF는 로그인 상태가 아니어도 성립한다고 한 문장 덧붙인다.
  - 원문: "CSRF vulnerabilities can still occur on login forms where the user is not authenticated"
  - 출처: [OWASP Cross-Site Request Forgery Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html)
- **33행 과장**: 서버 입장에서는 정상 요청과 구별할 근거가 없다
  - '쿠키만 보면 정상 요청과 구별할 수 없다'로 한정해, 6절의 Origin/Referer 검증처럼 헤더로 구별하는 방어와 모순되지 않게 한다.
  - 원문: "tells the server whether this request is same-origin, same-site, cross-site, or initiated directly by the user"
  - 출처: [MDN Cross-site request forgery (CSRF)](https://developer.mozilla.org/en-US/docs/Web/Security/Attacks/CSRF)
- **75행 조건 빠짐**: 서버 세션에 묶거나 서명(HMAC)된 토큰을 써야 한다
  - '세션에 묶거나 서명'의 양자택일이 아니라, 서버 세션에 저장한 토큰이나 세션별 값을 포함해 HMAC으로 서명한 토큰을 써야 하며 세션에 묶지 않은 서명만으로는 부족하다고 고친다.
  - 원문: "Always bind the CSRF token explicitly to session-specific data"
  - 출처: [OWASP Cross-Site Request Forgery Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html)

## 빠진 개념

- **SameSite의 '사이트'는 출처가 아니라 등록 가능 도메인 단위라서, 서브도메인에서 보낸 요청은 막지 못한다**: 5절이 '같은 사이트'를 정의하지 않아 출처(origin)와 같은 뜻으로 읽힌다. SameSite만으로 부족한 핵심 이유인데 5절과 6절의 한계에 빠져 있다.
  - 원문: "`SameSite` is scoped to the registrable domain, not the origin."
  - 출처: [OWASP Cross-Site Request Forgery Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html)
- **Fetch Metadata(Sec-Fetch-Site)로 cross-site 요청 차단**: 서버가 요청의 출처를 확인하지 않는 것이 CSRF의 원인인데, 브라우저가 출처 관계를 직접 알려 주는 이 헤더가 방어 비교표에 없다. MDN은 주요 방어 중 하나로, OWASP는 별도 방어로 다룬다.
  - 원문: "`Sec-Fetch-Site` is the most useful Fetch Metadata header for blocking CSRF-like cross-origin requests"
  - 출처: [OWASP Cross-Site Request Forgery Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html)

## 근거를 찾지 못한 곳

- 없음

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] 붙을 수 있다. SameSite와 별개로 서드파티 쿠키 정책(Firefox·Safari는 기본 적용)이 img·fetch 같은 요청에서 쿠키를 뺄 수 있다. None·7절·3-1의 img 경고도 같은 기준으로 완화했다 (https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/CORS , https://developer.mozilla.org/en-US/docs/Web/Privacy/Guides/Third-party_cookies)
  - 원문: "Third-party cookie policies may prevent third-party cookies being sent in requests, effectively stopping a site from making credentialed requests even if permitted by the third-party server"
- [supported] 로그인한 사용자의 권한을 도용하는 일반적인 CSRF의 조건으로 한정했다. 로그인 CSRF는 로그인 상태가 아니어도 성립한다 (https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html)
  - 원문: "CSRF vulnerabilities can still occur on login forms where the user is not authenticated"
- [supported] 서버가 쿠키만 보면 정상 요청과 구별할 수 없다 (https://developer.mozilla.org/en-US/docs/Web/Security/Attacks/CSRF (처방에 적힌 인용 기준이며 직접 열어 보지는 않았다))
  - 원문: "Because the user is signed into their bank, the request may include the user's real cookie, so the bank's server successfully validates the request, and transfers the funds"
- [supported] 토큰은 세션에 묶어야 한다. 서버 세션에 저장하거나 세션별 값을 포함해 HMAC 서명하며, 세션에 묶지 않은 서명만으로는 부족하다 (https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html)
  - 원문: "Simply signing tokens without session binding provides minimal protection and remains vulnerable to cookie injection attacks."
- [supported] SameSite의 '사이트'는 출처가 아니라 등록 가능 도메인 단위라서 서브도메인에서 보낸 요청은 막지 못한다 (https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html)
  - 원문: "`SameSite` is scoped to the registrable domain, not the origin."
- [supported] Fetch Metadata(Sec-Fetch-Site)로 cross-site 상태 변경 요청을 차단한다. 보내지 않는 구형 브라우저를 위해 Origin 검증 대체가 필요하다 (https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html)
  - 원문: "some legacy browsers do not send `Sec-Fetch-*` headers"
- [supported] Firefox·Safari는 서드파티 쿠키 보호를 기본 적용한다 (https://developer.mozilla.org/en-US/docs/Web/Privacy/Guides/Third-party_cookies)
  - 원문: "Safari has a Tracking prevention policy resulting in a similar set of third-party cookie protections that are enabled by default"
