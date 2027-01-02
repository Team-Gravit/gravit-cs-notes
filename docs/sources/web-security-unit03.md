# 출처 기록: web-security/unit03

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `15f6d1379450`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 51 · 틀림 2 · 옛 정보 1 · 조건 빠짐 2 · 과장 2 · 빠진 개념 2 · 그림 오류 1 · 흐름 2 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 표준 | [WHATWG URL Standard](https://url.spec.whatwg.org/) (Living Standard) | 137행 |
| 표준 | [WHATWG HTML: The HTML syntax](https://html.spec.whatwg.org/multipage/syntax.html) (Living Standard) | 119행, 164행, 166행 |
| 표준 | [WHATWG HTML: Scripting](https://html.spec.whatwg.org/multipage/scripting.html) (Living Standard) | 105행 |
| 공식 | [OWASP Cross Site Scripting Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html) (현행 웹판) | 95행, 97행, 103행, 104행, 106행, 107행, 109행, 137행, 184행, 230행 |
| 공식 | [MDN Cross-site scripting (XSS)](https://developer.mozilla.org/en-US/docs/Web/Security/Attacks/XSS) (현행 웹판) | 3행, 11행, 19행, 23행, 33행, 75행, 80행, 81행, 121행, 217행 |
| 공식 | [MDN Content Security Policy (CSP) guide](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/CSP) (현행 웹판) | 192행, 196행, 199행 |
| 공식 | [DOMPurify README](https://raw.githubusercontent.com/cure53/DOMPurify/main/README.md) (main) | 183행 |
| 공식 | [DOMPurify Wiki: Security Goals & Threat Model](https://github.com/cure53/DOMPurify/wiki/Security-Goals-&-Threat-Model) (현행) | 154행, 168행, 182행 |
| 공식 | [Vue.js Security](https://vuejs.org/guide/best-practices/security) (Vue 3) | 127행, 129행, 133행, 134행, 135행, 229행 |
| 공식 | [OWASP Types of Cross-Site Scripting](https://community.owasp.org/Types_of_Cross-Site_Scripting) (현행 웹판) | 29행, 41행, 49행, 67행, 68행 |
| 공식 | [OWASP Top 10:2025 A05 Injection](https://top10.owasp.org/2025/A05_2025-Injection) (2025) | 5행 |
| 공식 | [OWASP Top 10:2021 A03 Injection](https://top10.owasp.org/2021/A03_2021-Injection/) (2021) | 직접 근거 아님 |
| 공식 | [MDN Set-Cookie](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Set-Cookie) (현행 웹판) | 79행, 197행, 205행, 211행 |
| 공식 | [OWASP DOM based XSS Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/DOM_based_XSS_Prevention_Cheat_Sheet.html) (현행 웹판) | 57행 |
| 공식 | [OWASP Input Validation Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html) (현행 웹판) | 97행, 227행, 243행 |
| 공식 | [MDN Element.innerHTML](https://developer.mozilla.org/en-US/docs/Web/API/Element/innerHTML) (현행 웹판) | 16행, 49행 |
| 공식 | [MDN URL.hash](https://developer.mozilla.org/en-US/docs/Web/API/URL/hash) (현행 웹판) | 54행 |
| 공식 | [React: Common components](https://react.dev/reference/react-dom/components/common) (현행 웹판) | 직접 근거 아님 |

## 고칠 곳

- **5행 옛 정보**: OWASP Top 10에서 인젝션 범주에 속한다(2021판 A03).
  - 현행 2025판에서는 A05이고 2021판에서는 A03이었다고 함께 적는다.
  - 원문: "Injection falls two spots from #3 to #5 in the ranking"
  - 출처: [OWASP Top 10:2025 A05 Injection](https://top10.owasp.org/2025/A05_2025-Injection)
- **29행 과장**: 악성 스크립트가 **어디에 저장되고 어떻게 전달되는지**로 나뉜다
  - Stored·Reflected는 페이로드의 전달 방식이고 DOM-based는 안전하지 않은 처리가 클라이언트에서 일어난다는 구분이라, 서로 겹칠 수 있다고 적는다.
  - 원문: "You can have both Stored and Reflected DOM Based XSS."
  - 출처: [OWASP Types of Cross-Site Scripting](https://community.owasp.org/Types_of_Cross-Site_Scripting)
- **49행 과장**: 서버를 거치지 않고, **클라이언트 자바스크립트**가 URL 같은 입력을 DOM에 직접 넣는 과정에서 완성된다
  - 핵심은 서버 경유 여부가 아니라 클라이언트 JS가 값을 위험하게 DOM에 넣는 것이며, 서버에 저장된 값을 JS가 받아 넣는 경우도 있다고 고치고 2-4 표의 '서버 미경유'와 피해 범위도 맞춘다.
  - 원문: "Client XSS occurs when untrusted user supplied data is used to update the DOM with an unsafe JavaScript call."
  - 출처: [OWASP Types of Cross-Site Scripting](https://community.owasp.org/Types_of_Cross-Site_Scripting)
- **54행 틀림**: // 취약: 값을 HTML로 파싱한다 (악성 <img onerror=...>가 실행됨)
  - URL 표준에서 해시의 `<`, `>`, `"`, 공백은 퍼센트 인코딩되고 읽을 때 풀리지 않아 이 코드로는 태그가 생기지 않으므로, 두 예시 모두 `decodeURIComponent(location.hash.slice(1))`를 쓴다.
  - 원문: "percent-encoded"
  - 출처: [MDN URL.hash](https://developer.mozilla.org/en-US/docs/Web/API/URL/hash)
- **97행 틀림**: 이름은 한글·영문만, 나이는 숫자만 받는 식이다
  - 이름을 한글·영문으로 제한하면 9절의 `O'Brien`이 거부되므로, 예시를 나이·우편번호·날짜처럼 형식이 정해진 값으로 바꾼다.
  - 원문: "Preserve legitimate punctuation and scripts in names and comments."
  - 출처: [OWASP Input Validation Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html)
- **105행 조건 빠짐**: JS 문자열 이스케이프 (또는 값을 `data-` 속성·JSON으로 전달)
  - 문자열 안의 `</script>`도 HTML 파서가 스크립트 끝으로 보므로, 따옴표뿐 아니라 `<`도 `\x3C`로 이스케이프해야 하고 script 안에 JSON을 넣을 때도 같다고 적는다.
  - 원문: "always escape an ASCII case-insensitive match for "<!--" as "\x3C!--", "<script" as "\x3Cscript""
  - 출처: [WHATWG HTML: Scripting](https://html.spec.whatwg.org/multipage/scripting.html)
- **199행 조건 빠짐**: 인라인 스크립트가 꼭 필요하면 응답마다 새로 만든 무작위 **nonce**가 맞는 것만 허용하고
  - nonce는 `<script>` 태그에만 통하고 `onclick="..."` 같은 인라인 이벤트 핸들러는 `addEventListener`로 옮겨야 한다고 덧붙인다.
  - 원문: "you'll still need to refactor code to remove other disallowed patterns, including inline event handlers, `javascript:` URLs, and uses of `eval()`"
  - 출처: [MDN Content Security Policy (CSP) guide](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/CSP)
- **그림 web-security/unit03/xss-dom.png**: ③에 디코딩 단계가 없어 ④의 실행으로 이어지지 않는다. ③을 'location.hash를 읽어 디코딩한 뒤 innerHTML에 넣는다'로 바꿔야 한다(S13, S15).

## 빠진 개념

- **innerHTML로 넣은 `<script>`는 실행되지 않지만 이벤트 핸들러는 실행된다**: 예시가 모두 `<script>`가 아닌 `<img onerror>`인 이유가 설명되지 않아, 학습자가 `<script>`가 실행되지 않는 것을 보고 안전하다고 오해할 수 있다.
  - 원문: "While the property does prevent `<script>` elements from executing when they are injected, it is susceptible to many other ways that attackers can craft HTML to run malicious JavaScript."
  - 출처: [MDN Element.innerHTML](https://developer.mozilla.org/en-US/docs/Web/API/Element/innerHTML)
- **출처 허용 목록 방식 CSP의 한계와 nonce·hash 기반 strict CSP**: 노트는 `script-src 'self'`만 예시로 들고 nonce를 예외처럼 설명하지만, MDN은 XSS 완화용으로 nonce·hash 기반 정책을 권장한다.
  - 원문: "To control script loading as a mitigation against XSS, recommended practice is to use nonce- or hash-based fetch directives."
  - 출처: [MDN Content Security Policy (CSP) guide](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/CSP)

## 근거를 찾지 못한 곳

- 없음

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] Stored·Reflected는 저장·전달 방식, DOM-based는 안전하지 않은 처리가 클라이언트에서 일어나는지에 따른 구분이라 서로 겹칠 수 있다 (https://community.owasp.org/Types_of_Cross-Site_Scripting)
  - 원문: "You can have both Stored and Reflected DOM Based XSS. / Client XSS occurs when untrusted user supplied data is used to update the DOM with an unsafe JavaScript call."
- [overstated] 핵심은 클라이언트 JS가 값을 위험하게 DOM에 넣는 것이며, 서버에 저장된 값을 받아 넣는 경우도 있다 (https://community.owasp.org/Types_of_Cross-Site_Scripting)
  - 원문: "the source of the data is somewhere in the DOM, rather than from the Server"
- [not_supported] URL 값이면 링크를 클릭한 사용자, 저장 값이면 열람자. Reflected는 그대로 (https://community.owasp.org/Types_of_Cross-Site_Scripting)
- [supported] decodeURIComponent(location.hash.slice(1)). hash는 읽을 때 퍼센트 디코딩되지 않는다 (https://developer.mozilla.org/en-US/docs/Web/API/URL/hash)
  - 원문: "The fragment is percent-encoded when setting but not percent-decoded when reading."
- [overstated] 나이·우편번호·날짜처럼 형식이 정해진 값 (https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html)
  - 원문: "a booking needs valid dates and an end date after its start date"
- [overstated] 문자열 속 </script>도 스크립트의 끝이 되므로 <도 \x3C로 이스케이프하며, JSON을 넣을 때도 같다(JSON에서는 \u003C) (https://html.spec.whatwg.org/multipage/scripting.html)
  - 원문: "The easiest and safest way to avoid the rather strange restrictions described in this section is to always escape an ASCII case-insensitive match for "<!--" as "\x3C!--", "<script" as "\x3Cscript", and "</script" as "\x3C/script""
- [supported] 2021판 A03, 현행 2025판 A05 (https://top10.owasp.org/2025/A05_2025-Injection)
  - 원문: "Injection falls two spots from #3 to #5 in the ranking"
- [supported] nonce는 <script>에는 붙지만 인라인 이벤트 핸들러에는 통하지 않아 addEventListener로 옮겨야 한다 (https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/CSP)
  - 원문: "With nonces or hashes, a developer can use inline <script> tags, but you'll still need to refactor code to remove other disallowed patterns, including inline event handlers"
- [supported] innerHTML로 넣은 <script>는 실행되지 않지만 onerror 같은 이벤트 핸들러는 실행된다 (https://developer.mozilla.org/en-US/docs/Web/API/Element/innerHTML)
  - 원문: "While the property does prevent <script> elements from executing when they are injected, it is susceptible to many other ways that attackers can craft HTML to run malicious JavaScript."
- [supported] 출처 허용 목록 방식 CSP는 안전하지 않은 출처를 허용하기 쉽고 관리가 어려우며, MDN은 XSS 완화에 nonce·hash 기반 strict CSP를 권장한다 (https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/CSP)
  - 원문: "To control script loading as a mitigation against XSS, recommended practice is to use nonce- or hash-based fetch directives. This is called a strict CSP."
- [supported] 헤더 예시: script-src 'nonce-{RANDOM}'; object-src 'none'; base-uri 'none' (기존 default-src 'self'; script-src 'self' 예시를 대체) (https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/CSP)
  - 원문: "Content-Security-Policy: script-src 'nonce-{RANDOM}'; object-src 'none'; base-uri 'none';"
- [supported] JSON 문자열 안의 <는 \u003C로 적는다 (JSON 문자열 이스케이프 문법(RFC 8259)에 대한 일반 지식. 이번 작업에서 문서를 조회하지는 않음)
  - 원문: "Any character may be escaped." (문서에서 글자로 확인하지 못함)
