# 출처 기록: network/unit12

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `74adef947ebc`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 38 · 틀림 1 · 옛 정보 1 · 조건 빠짐 4 · 과장 2 · 근거 못 찾음 3 · 빠진 개념 1 · 그림 오류 0 · 흐름 2 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 표준 | [RFC 9112 HTTP/1.1](https://www.rfc-editor.org/rfc/rfc9112.html) (2022-06) | 66행, 67행, 78행, 106행, 130행 |
| 표준 | [RFC 3986 URI Generic Syntax](https://www.rfc-editor.org/rfc/rfc3986.html) (2005-01) | 9행, 16행, 17행, 19행, 20행, 22행, 127행 |
| 표준 | [RFC 9110 HTTP Semantics](https://www.rfc-editor.org/rfc/rfc9110.html) (2022-06) | 15행, 67행, 78행 |
| 표준 | [RFC 8446 TLS 1.3](https://www.rfc-editor.org/rfc/rfc8446.html) (2018-08) | 36행 |
| 표준 | [RFC 9114 HTTP/3](https://www.rfc-editor.org/rfc/rfc9114.html) (2022-06) | 53행 |
| 표준 | [RFC 9293 TCP](https://www.rfc-editor.org/rfc/rfc9293.html) (2022-08) | 35행, 49행, 106행 |
| 표준 | [RFC 1812 Requirements for IP Version 4 Routers](https://www.rfc-editor.org/rfc/rfc1812.html) (1995-06) | 116행, 117행, 119행 |
| 표준 | [RFC 6797 HSTS](https://www.rfc-editor.org/rfc/rfc6797.html) (2012-11) | 80행 |
| 표준 | [RFC 9111 HTTP Caching](https://www.rfc-editor.org/rfc/rfc9111.html) (2022-06) | 39행 |
| 표준 | [RFC 4861 Neighbor Discovery for IPv6](https://www.rfc-editor.org/rfc/rfc4861.html) (2007-09) | 117행 |
| 공식 | [MDN: Critical rendering path](https://developer.mozilla.org/en-US/docs/Web/Performance/Guides/Critical_rendering_path) (2025-02-25 수정본) | 86행, 88행, 89행, 90행, 129행 |
| 공식 | [MDN: <script> 요소](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/script) (현재판) | 97행, 98행 |
| 공식 | [MDN: How browsers work](https://developer.mozilla.org/en-US/docs/Web/Performance/Guides/How_browsers_work) (현재판) | 3행, 30행, 39행, 47행, 51행, 86행, 96행, 128행 |
| 공식 | [MDN: HTTP messages](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Messages) (현재판) | 69행 |
| 공식 | [Chromium: Adapting your website for Chrome's Ask-before-HTTP warning](https://chromium.googlesource.com/chromium/src/+/main/docs/security/ask-before-http/ask-before-http-adoption-guide.md) (main 브랜치) | 78행 |
| 공식 | [Chromium 소스: https_upgrades_interceptor.cc](https://chromium.googlesource.com/chromium/src/+/HEAD/chrome/browser/ssl/https_upgrades_interceptor.cc) (HEAD) | 직접 근거 아님 |
| 공식 | [Intent to Ship: HTTPS Upgrades](https://groups.google.com/a/chromium.org/g/blink-dev/c/cAS525en8XE) (2023-05) | 직접 근거 아님 |

## 고칠 곳

- **16행 조건 빠짐**: 서버의 도메인 이름. DNS로 IP로 변환
  - 호스트에는 도메인 이름 대신 IP 주소를 직접 쓸 수도 있고, 그때는 DNS 조회가 필요 없다고 덧붙인다.
  - 원문: "The host subcomponent of authority is identified by an IP literal encapsulated within square brackets"
  - 출처: [RFC 3986 URI Generic Syntax](https://www.rfc-editor.org/rfc/rfc3986.html)
- **30행 틀림**: ①과 ⑥은 브라우저 안에서 끝난다
  - ⑥ 렌더링 계산은 브라우저가 하지만, HTML을 파싱하다 발견한 CSS·JS·이미지 때문에 추가 요청과 왕복이 생긴다고 고친다.
  - 원문: "When the parser finds non-blocking resources, such as an image, the browser will request those resources and continue parsing."
  - 출처: [MDN: How browsers work](https://developer.mozilla.org/en-US/docs/Web/Performance/Guides/How_browsers_work)
- **30행 과장**: 각 단계는 앞 단계의 결과가 있어야 시작할 수 있어 순서를 바꿀 수 없다
  - 시작 순서에는 의존 관계가 있지만 앞 단계가 완전히 끝나야 하는 것은 아니며, 응답의 첫 부분만 받아도 ⑤와 ⑥이 겹쳐 진행된다고 고친다.
  - 원문: "Once the browser receives the first chunk of data, it can begin parsing the information received."
  - 출처: [MDN: How browsers work](https://developer.mozilla.org/en-US/docs/Web/Performance/Guides/How_browsers_work)
- **78행 옛 정보**: `http://`로 입력했다면 80 포트로 요청하고 `https://`로 리다이렉트된 뒤
  - 80 포트 요청 뒤 리다이렉트는 브라우저가 HTTP로 접속했을 때의 흐름이며, 최신 Chrome은 `http://` 입력도 먼저 HTTPS로 시도하고 실패하면 HTTP 접속 전에 사용자에게 묻는다고 조건을 붙인다.
  - 원문: "Chrome will start asking for users' permission before navigating to HTTP pages by default in Chrome 154."
  - 출처: [Chromium: Adapting your website for Chrome's Ask-before-HTTP warning](https://chromium.googlesource.com/chromium/src/+/main/docs/security/ask-before-http/ask-before-http-adoption-guide.md)
- **80행 조건 빠짐**: HSTS를 받은 적 있는 도메인은 브라우저가 요청 전에 `http://`를 `https://`로 바꾼다
  - "HTTPS 응답으로 HSTS를 받았고 max-age 기간이 지나지 않은 도메인"으로 조건을 좁힌다.
  - 원문: "The REQUIRED "max-age" directive specifies the number of seconds, after the reception of the STS header field,"
  - 출처: [RFC 6797 HSTS](https://www.rfc-editor.org/rfc/rfc6797.html)
- **96행 조건 빠짐**: 화면 그리기(렌더링)       | 이후 규칙이 앞 규칙을 덮어쓸 수 있어
  - CSS가 막는 것에 JavaScript 실행도 넣고, CSS를 기다리는 일반 스크립트 때문에 HTML 파싱도 간접적으로 늦어질 수 있다고 적는다.
  - 원문: "Waiting to obtain CSS doesn't block HTML parsing or downloading, but it does block JavaScript because scripts are often used to query CSS properties' impact on elements."
  - 출처: [MDN: How browsers work](https://developer.mozilla.org/en-US/docs/Web/Performance/Guides/How_browsers_work)
- **117행 조건 빠짐**: 다음 장치의 MAC은 ARP로 알아낸다
  - "IPv4에서는 ARP, IPv6에서는 NDP로 알아낸다"로 고친다.
  - 원문: "The IPv6 Neighbor Discovery protocol corresponds to a combination of the IPv4 protocols Address Resolution Protocol"
  - 출처: [RFC 4861 Neighbor Discovery for IPv6](https://www.rfc-editor.org/rfc/rfc4861.html)
- **130행 과장**: HTTP/1.1 이상에서는 연결을 재사용한다(unit18 참고)
  - "HTTP/1.1부터는 기본으로 연결을 유지해 재사용하며, `Connection: close`가 있으면 응답 뒤 닫는다"로 고친다.
  - 원문: "The "close" connection option is defined as a signal that the sender will close this connection"
  - 출처: [RFC 9112 HTTP/1.1](https://www.rfc-editor.org/rfc/rfc9112.html)

## 빠진 개념

- **레이아웃(Layout)과 페인트(Paint) 단계**: 노트는 렌더 트리에서 바로 화면으로 넘어간다. 렌더 트리에는 크기와 위치가 없어서 이를 계산하는 레이아웃이 있어야 그릴 수 있다. 자세한 내용은 common-web/unit01로 넘기면 된다.
  - 원문: "Once the render tree is built, layout becomes possible."
  - 출처: [MDN: Critical rendering path](https://developer.mozilla.org/en-US/docs/Web/Performance/Guides/Critical_rendering_path)

## 근거를 찾지 못한 곳

- 78행: 상태 코드 `200 OK`는 요청이 성공했음을 나타내고
- 116행: 출발지와 최종 목적지를 가리킨다. 경로 내내 유지된다
- 119행: 한 프레임에 실을 수 있는 크기(MTU)보다 큰 데이터는 나눠서 전송한다

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] ①은 브라우저 안에서 끝난다. ⑥의 계산은 브라우저가 하지만 발견한 CSS·JS·이미지마다 ⑤가 반복되고, 호스트가 다르면 ②부터 다시 거칠 수 있다 (https://developer.mozilla.org/en-US/docs/Web/Performance/Guides/How_browsers_work)
  - 원문: "The browser initiates requests every time it finds links to external resources, be it stylesheets, scripts, or embedded image references. / DNS lookups must be done for each unique hostname the requested page references." (문서에서 글자로 확인하지 못함)
- [supported] 시작 순서에는 의존 관계가 있지만 앞 단계가 완전히 끝나야 하는 것은 아니며 ⑤와 ⑥은 겹쳐 진행된다 (https://developer.mozilla.org/en-US/docs/Web/Performance/Guides/How_browsers_work)
  - 원문: "Once the browser receives the first chunk of data, it can begin parsing the information received. / Once the IP address is known, the browser sets up a connection to the server via a TCP three-way handshake."
- [supported] ⑦에서 연결 재사용은 추가 연결 왕복이 없고, 종료할 때 패킷을 주고받는다 (https://www.rfc-editor.org/rfc/rfc9112.html)
  - 원문: "A persistent connection is one which remains open for a period of time, and can be reused for several requests, saving the need for a new TCP handshake" (문서에서 글자로 확인하지 못함)
- [supported] HTTP로 접속했을 때의 흐름으로 한정. 최신 Chrome(154부터 기본)은 먼저 HTTPS로 시도하고, 실패하면 공개 사이트는 HTTP 접속 전에 사용자에게 묻는다 (https://chromium.googlesource.com/chromium/src/+/main/docs/security/ask-before-http/ask-before-http-adoption-guide.md)
  - 원문: "Chrome will start asking for users' permission before navigating to HTTP pages by default in Chrome 154. / The Ask-before-HTTP warning is triggered when Chrome was unable to connect to a site via HTTPS / Chrome will prompt the user before accessing the site via HTTP."
- [supported] CSS는 렌더링과 스크립트 실행을 막고, CSS를 기다리는 일반 스크립트 때문에 파싱도 간접적으로 늦어진다 (https://developer.mozilla.org/en-US/docs/Web/Performance/Guides/How_browsers_work)
  - 원문: "Waiting to obtain CSS doesn't block HTML parsing or downloading, but it does block JavaScript because scripts are often used to query CSS properties' impact on elements. / CSS is render blocking: the browser blocks page rendering until it receives and processes all the CSS." (문서에서 글자로 확인하지 못함)
- [supported] HTTPS 응답으로 HSTS를 받았고 max-age 기간이 지나지 않은 도메인 (https://www.rfc-editor.org/rfc/rfc6797.html)
  - 원문: "If an HTTP response is received over insecure transport, the UA MUST ignore any present STS header field(s). / The REQUIRED "max-age" directive specifies the number of seconds, after the reception of the STS header field,"
- [supported] IPv4에서는 ARP, IPv6에서는 NDP로 알아낸다 (https://www.rfc-editor.org/rfc/rfc4861.html)
  - 원문: "Nodes (hosts and routers) use Neighbor Discovery to determine the link-layer addresses for neighbors / The IPv6 Neighbor Discovery protocol corresponds to a combination of the IPv4 protocols Address Resolution Protocol"
- [supported] HTTP/1.1부터는 기본으로 연결을 유지해 재사용하며, Connection: close가 있으면 응답 뒤 닫는다 (https://www.rfc-editor.org/rfc/rfc9112.html)
  - 원문: "HTTP/1.1 defaults to the use of "persistent connections" / MUST initiate closure of the connection (see below) after it sends the response containing the "close" connection option."
- [supported] 추가 요청이 생기며, 연결 재사용 설명은 같은 서버에 보내는 요청에 적용 (https://developer.mozilla.org/en-US/docs/Web/Performance/Guides/How_browsers_work)
  - 원문: "The browser initiates requests every time it finds links to external resources, be it stylesheets, scripts, or embedded image references." (문서에서 글자로 확인하지 못함)
- [supported] 호스트에는 IP 주소를 직접 쓸 수 있고(IPv6는 대괄호), 이때 DNS 조회가 필요 없다 (https://www.rfc-editor.org/rfc/rfc3986.html)
  - 원문: "A host identified by an IPv6 literal address is represented inside the square brackets without a preceding version flag. / The host SHOULD check the string syntactically for a dotted-decimal number before looking it up in the Domain Name System." (문서에서 글자로 확인하지 못함)
- [supported] 레이아웃은 렌더 트리 노드의 크기와 위치를 계산하고, 페인트는 화면의 픽셀로 그린다 (https://developer.mozilla.org/en-US/docs/Web/Performance/Guides/Critical_rendering_path)
  - 원문: "The layout step determines where and how the elements are positioned on the page, determining the width and height of each element / The last step is painting the pixels to the screen."
- [supported] Chrome 154부터 '항상 보안 연결 사용'이 기본이며 공개 사이트에 HTTP 접속 전 경고한다 (https://blog.google/security/https-by-defau/?hl=en)
  - 원문: "Chrome will ask for the user's permission before the first access to any public site without HTTPS."
- [supported] 프리로드 스캐너는 뒤쪽 자원을 미리 찾는다 (common-web unit04 참조 한 문장) (https://developer.mozilla.org/en-US/docs/Web/Performance/Guides/How_browsers_work)
  - 원문: "Thanks to the preload scanner, we don't have to wait until the parser finds a reference to an external resource to request it. It retrieves resources in the background"
