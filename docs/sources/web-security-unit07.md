# 출처 기록: web-security/unit07

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `42b5f907dc4b`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 54 · 조건 빠짐 2 · 근거 못 찾음 1 · 빠진 개념 2 · 그림 오류 0 · 흐름 2 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 표준 | [RFC 6265 HTTP State Management Mechanism](https://www.rfc-editor.org/rfc/rfc6265.html) (RFC 6265 (2011)) | 직접 근거 아님 |
| 공식 | [OWASP Session Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html) (2027-01-02 열람한 현재 웹판) | 3행, 18행, 37행, 38행, 39행, 45행, 50행, 51행, 52행, 54행, 64행, 67행, 73행, 86행, 97행, 103행, 125행, 126행, 127행, 131행, 146행, 148행, 162행, 165행, 163행, 170행, 184행, 186행 |
| 공식 | [Spring Security Reference - Authentication Persistence and Session Management](https://docs.spring.io/spring-security/reference/servlet/authentication/session-management.html) (현재 웹판) | 117행, 186행 |
| 공식 | [HttpServletRequest (Java EE 7 API)](https://docs.oracle.com/javaee/7/api/javax/servlet/http/HttpServletRequest.html) (Java EE 7 / Servlet 3.1) | 108행, 113행 |
| 공식 | [MDN Set-Cookie](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Set-Cookie) (현재 웹판) | 17행, 36행, 143행, 144행, 145행, 146행, 151행, 154행 |
| 공식 | [MDN Referrer-Policy](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Referrer-Policy) (현재 웹판) | 49행 |
| 공식 | [java.util.Random (Java SE 21)](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/Random.html) (Java SE 21) | 129행 |
| 공식 | [java.security.SecureRandom (Java SE 21)](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/security/SecureRandom.html) (Java SE 21) | 129행 |
| 공식 | [OWASP Community - Session Fixation](https://community.owasp.org/attacks/Session_fixation) (현재 웹판) | 73행, 83행, 84행, 95행 |
| 공식 | [OWASP Authentication Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html) (현재 웹판) | 182행, 183행 |
| 공식 | [Jakarta Servlet HttpServletRequest API](https://jakarta.ee/specifications/servlet/6.1/apidocs/jakarta.servlet/jakarta/servlet/http/httpservletrequest) (6.1) | 직접 근거 아님 (열지 못함) |

## 고칠 곳

- **84행 조건 빠짐**: 같은 도메인 아래 다른 서브도메인의 취약점이나 평문 HTTP 중간자로 `Set-Cookie`를 심는다
  - 대상 사이트에 주입된 스크립트가 `document.cookie`로 쿠키를 심는 경로도 적어, 그림의 '링크·스크립트로 브라우저에 심음'과 맞춘다.
  - 원문: "Using the function document.cookie"
  - 출처: [OWASP Community - Session Fixation](https://community.owasp.org/attacks/Session_fixation)
- **108행 조건 빠짐**: // 서블릿 API — 세션 속성은 유지한 채 ID만 교체 (Servlet 3.1+)
  - 요청에 연결된 세션이 없으면 `changeSessionId()`가 `IllegalStateException`을 던지므로, 먼저 `getSession()`으로 세션을 확보해야 한다는 조건을 코드나 주석에 적는다.
  - 원문: "if there is no session associated with the request"
  - 출처: [HttpServletRequest (Java EE 7 API)](https://docs.oracle.com/javaee/7/api/javax/servlet/http/HttpServletRequest.html)

## 빠진 개념

- **로그아웃 시 서버 측 세션 무효화**: 5-3은 만료만 다룬다. 쿠키만 지우고 서버 세션을 남기면 이미 탈취된 ID가 로그아웃 뒤에도 유효하다는 점이 바로 이어지는 질문인데 답이 없다.
  - 원문: "the web application must invalidate the session at least on server side."
  - 출처: [OWASP Session Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html)
- **서버가 발급하지 않은 세션 ID 거부(strict 방식과 permissive 방식)**: 세션 고정을 배우면 공격자가 임의로 지어낸 ID도 통하는지 묻게 된다. permissive 서버는 이를 받아들인다. strict 서버라도 공격자가 정식으로 발급받은 ID는 통하므로 로그인 시 재발급이 여전히 필요하다는 점까지 이어진다.
  - 원문: "Web applications should never accept a session ID they have never generated"
  - 출처: [OWASP Session Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html)

## 근거를 찾지 못한 곳

- 183행: 피해자가 탈취 사실을 알아챌 수 있다

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] 연결된 세션이 없으면 IllegalStateException이 발생하므로 먼저 getSession()으로 세션을 확보 (https://docs.oracle.com/javaee/7/api/javax/servlet/http/HttpServletRequest.html)
  - 원문: "IllegalStateException - if there is no session associated with the request / getSession(): Returns the current session associated with this request, or if the request does not have a session, creates one."
- [supported] 대상 사이트에 주입한 스크립트(document.cookie)로 심는 경로를 추가 (https://community.owasp.org/attacks/Session_fixation)
  - 원문: "Using the function document.cookie, the browser which executes the command becomes capable of fixing values inside of the cookie that it will use to keep a session between the client and the Web Application."
- [not_supported] 낯선 로그인이면 알아챌 수 있고, 훔친 세션 ID를 그대로 쓰면 새 로그인이 없어 알림이 울리지 않을 수 있다 (처방 2항. 외부 문서로 확인한 것이 아니라, 새 로그인이 없으면 로그인 알림이 발생하지 않는다는 동작 원리에 따른 한정)
- [supported] 로그아웃 때는 서버의 세션을 무효화해야 하며, 쿠키만 지우면 이미 탈취된 ID가 계속 유효하다 (https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html)
  - 원문: "deleting a cookie alone does not invalidate a stolen copy of the session ID / the web application must invalidate the session at least on server side"
- [supported] permissive 방식은 사용자가 보낸 임의의 세션 ID를 받아들이고, strict 방식은 서버가 발급한 ID만 받는다. 발급한 적 없는 ID는 받지 않아야 한다 (https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html)
  - 원문: "The permissive mechanism allows the web application to initially accept any session ID value set by the user as valid / will only accept session ID values that have been previously generated by the web application / Web applications should never accept a session ID they have never generated"
- [supported] changeSessionId()는 연결된 세션이 없으면 IllegalStateException을 던진다 (https://docs.oracle.com/javaee/7/api/javax/servlet/http/HttpServletRequest.html)
  - 원문: "IllegalStateException - if there is no session associated with the request"
