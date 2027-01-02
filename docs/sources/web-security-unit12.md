# 출처 기록: web-security/unit12

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `b5e137a68a5d`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 56 · 틀림 1 · 조건 빠짐 4 · 근거 못 찾음 2 · 빠진 개념 2 · 그림 오류 1 · 흐름 2 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 표준 | [W3C Content Security Policy Level 3](https://www.w3.org/TR/CSP3/) (Level 3 TR) | 216행 |
| 표준 | [WHATWG URL Standard](https://url.spec.whatwg.org/) (Living Standard) | 43행, 128행, 129행, 131행, 174행, 169행 |
| 표준 | [RFC 9110 HTTP Semantics](https://www.rfc-editor.org/rfc/rfc9110.html) (2022-06) | 위치 못 찾음·그림 |
| 표준 | [RFC 4266 The gopher URI Scheme](https://www.rfc-editor.org/rfc/rfc4266.html) (2005-11) | 직접 근거 아님 |
| 공식 | [OWASP SSRF Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html) (2027-01 열람 최신판) | 44행, 46행, 47행, 51행, 59행, 60행, 61행, 62행, 63행, 65행, 82행, 114행, 124행, 219행 |
| 공식 | [OWASP Unvalidated Redirects and Forwards Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Unvalidated_Redirects_and_Forwards_Cheat_Sheet.html) (2027-01 열람 최신판) | 12행, 135행, 141행, 155행, 156행, 159행, 161행, 180행 |
| 공식 | [OWASP Clickjacking Defense Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Clickjacking_Defense_Cheat_Sheet.html) (2027-01 열람 최신판) | 13행, 193행 |
| 공식 | [OWASP Top 10 2021 A10 SSRF](https://top10.owasp.org/2021/A10_2021-Server-Side_Request_Forgery_%28SSRF%29) (2021) | 3행, 11행, 93행, 116행 |
| 공식 | [Use the Instance Metadata Service to access instance metadata](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/configuring-instance-metadata-service.html) (latest) | 28행, 31행, 80행 |
| 공식 | [Configure the Instance Metadata Service options](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/configuring-instance-metadata-options.html) (latest) | 78행, 80행 |
| 공식 | [Access instance metadata for an EC2 instance](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/instancedata-data-retrieval.md) (latest) | 31행 |
| 공식 | [Amazon Linux 2023 User Guide: IMDSv2](https://docs.aws.amazon.com/linux/al2023/ug/imdsv2.html) (AL2023) | 80행 |
| 공식 | [MDN X-Frame-Options](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/X-Frame-Options) (2027-01 열람) | 205행, 206행, 214행 |
| 공식 | [MDN CSP frame-ancestors](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Content-Security-Policy/frame-ancestors) (2027-01 열람) | 207행, 215행, 217행 |
| 공식 | [IANA IPv4 Special-Purpose Address Registry](https://www.iana.org/assignments/iana-ipv4-special-registry/iana-ipv4-special-registry.xhtml) (2027-01 열람) | 70행, 69행, 71행, 68행 |
| 공식 | [IANA IPv6 Special-Purpose Address Registry](https://www.iana.org/assignments/iana-ipv6-special-registry/iana-ipv6-special-registry.xhtml) (2027-01 열람) | 73행, 74행, 75행 |
| 공식 | [SSRF Bible (OWASP Cheat Sheet 첨부 PDF)](https://cheatsheetseries.owasp.org/assets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet_SSRF_Bible.pdf) (판 표기 확인 못 함) | 45행, 88행, 94행 |
| 공식 | [United States v. Paige A. Thompson, Superseding Indictment](https://www.justice.gov/usao-wdwa/page/file/1405446/dl?inline) (2021-06-17) | 33행 |
| 공식 | [OWASP WSTG Server-Side Request Forgery](https://wstg.owasp.org/latest/11-Injection/18-Server-Side_Request_Forgery/) (latest) | 직접 근거 아님 (열지 못함) |
| 공식 | [Wyden and Warren to FTC (Capital One)](https://www.wyden.senate.gov/news/press-releases/wyden-and-warren-to-ftc-investigate-amazons-negligence-in-capital-one-hack) (2019-10) | 직접 근거 아님 (열지 못함) |

## 고칠 곳

- **28행 조건 빠짐**: 응답  ami-id, hostname, iam/ ... → 미리보기로 그대로 반환
  - 이 예시는 토큰 없는 요청(IMDSv1)을 허용하는 인스턴스일 때의 결과이며 IMDSv2 필수면 401이 온다고 한 구절 덧붙인다.
  - 원문: "When token usage is set to `required`, requests without a valid token or with an expired token receive a `401 - Unauthorized` HTTP error code."
  - 출처: [Use the Instance Metadata Service to access instance metadata](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/configuring-instance-metadata-service.html)
- **60행 조건 빠짐**: 이름을 IP로 푼 뒤 금지 대역이면 거부하고, 그 IP로만 연결
  - `::ffff:127.0.0.1` 같은 IPv4-mapped 주소는 IPv4로 되돌린 뒤 대역을 비교해야 막힌다고 덧붙인다. 그대로 비교하면 아래 금지 대역 어디에도 걸리지 않는다.
  - 원문: "Unmap or canonicalize an address to its native IPv4 form"
  - 출처: [OWASP SSRF Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html)
- **65행 조건 빠짐**: 금지 대역은 사설 IP만이 아니라 루프백과 링크 로컬까지 포함해야 한다
  - 금지 대역 목록에 `0.0.0.0/8`을 추가하고, 이 목록이 전부가 아니라 최소 목록임을 밝힌다.
  - 원문: "Localhost | `127.0.0.0/8`, `0.0.0.0/8`, `::1/128`"
  - 출처: [OWASP SSRF Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html)
- **위치 못 찾음·그림 틀림**: ?redirect=evil-phishing.com
  - 그림의 값을 `?redirect=https://evil-phishing.com`으로 바꾼다. 스킴 없는 값은 상대 경로라서 `trusted.com` 아래 경로로 이동한다.
  - 원문: "the final value is computed by resolving it against the target URI"
  - 출처: [RFC 9110 HTTP Semantics](https://www.rfc-editor.org/rfc/rfc9110.html)
- **193행 조건 빠짐**: 사용자는 정상 사이트에 로그인한 상태이므로 클릭이 그대로 그 계정의 권한으로 실행된다
  - iframe 요청에 로그인 쿠키가 실릴 때 성립한다는 조건을 넣고, SameSite=Lax·Strict 쿠키는 다른 사이트의 iframe에 실리지 않는다고 덧붙인다.
  - 원문: "Cookies marked `SameSite=Strict` or `SameSite=Lax` are withheld from cross-site iframe requests."
  - 출처: [OWASP Clickjacking Defense Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Clickjacking_Defense_Cheat_Sheet.html)
- **그림 web-security/unit12/open-redirect-flow.png**: 첫 단계의 `?redirect=evil-phishing.com`을 `?redirect=https://evil-phishing.com`으로 바꿔야 마지막 단계의 외부 이동이 성립한다. 본문 §3-1의 URL 참조 해석 설명과도 어긋난다.

## 빠진 개념

- **X-Frame-Options와 frame-ancestors가 함께 있을 때의 우선순위**: 노트가 두 헤더를 함께 두라고 하므로, 값이 다르면 어느 쪽이 적용되는지가 바로 이어지는 질문인데 답이 없다.
  - 원문: "the frame-ancestors directive overrides the X-Frame-Options header"
  - 출처: [W3C Content Security Policy Level 3](https://www.w3.org/TR/CSP3/)
- **검증한 IP로 연결하면서 원래 호스트 이름을 유지하기**: '그 IP로만 연결'을 URL의 호스트를 IP로 바꾸는 것으로 이해하면 Host 헤더와 TLS 인증서 확인이 깨진다. 방어를 실제로 적용하는 방법이 빠져 있다.
  - 원문: "Use an HTTP client mechanism that connects to the validated IP while preserving the original hostname"
  - 출처: [OWASP SSRF Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html)

## 근거를 찾지 못한 곳

- 33행: **2019년 Capital One 침해사고**는 SSRF에서 시작되었다
- 114행: 아웃바운드 필터가 DNS만 허용하고 HTTP는 막고 있다는 신호다

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] IPv4-mapped 주소(::ffff:127.0.0.1)는 IPv4로 바꾼 뒤 대역을 비교해야 한다는 조건을 추가 (https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html)
  - 원문: "Normalize before you compare. / An IPv4-mapped address (`::ffff:169.254.169.254`) reaches the same host as its IPv4 form."
- [supported] 0.0.0.0/8을 추가하고, 전부가 아닌 최소 목록임을 명시 (https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html)
  - 원문: "When unavoidable, block these minimum ranges: / `127.0.0.0/8`, `0.0.0.0/8`, `::1/128`"
- [supported] iframe 요청에 로그인 쿠키가 실리면 그 계정의 권한으로 실행된다. SameSite=Lax·Strict 쿠키는 다른 사이트의 iframe에 실리지 않는다 (https://cheatsheetseries.owasp.org/cheatsheets/Clickjacking_Defense_Cheat_Sheet.html)
  - 원문: "Cookies marked SameSite=Strict or SameSite=Lax are withheld from cross-site iframe requests."
- [supported] IMDSv1(토큰 없는 요청)을 허용하는 인스턴스일 때의 결과이며, IMDSv2가 필수면 401 (https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/configuring-instance-metadata-service.html)
  - 원문: "When token usage is set to `required`, requests without a valid token or with an expired token receive a `401 - Unauthorized` HTTP error code."
- [supported] 잘못 설정된 웹 방화벽을 통해 자격 증명을 탈취했다. 메타데이터 서버의 임시 자격 증명을 빼낸 SSRF 사례로 널리 거론된다 (https://www.justice.gov/usao-wdwa/pr/former-seattle-tech-worker-convicted-wire-fraud-and-computer-intrusions)
  - 원문: "The object was to use that misconfiguration to obtain credentials for accounts of those customers that had permission to view and copy data" (문서에서 글자로 확인하지 못함)
- [supported] 막고 있을 가능성이 있다 (처방 2: 단정의 근거를 찾지 못해 표현을 낮춤)
  - 원문: "It is common when testing for SSRF vulnerabilities to observe a DNS look-up for the supplied Collaborator domain, but no subsequent HTTP request." (문서에서 글자로 확인하지 못함)
- [supported] 검증한 IP로 연결할 때도 원래 호스트 이름을 Host 헤더, TLS SNI, 인증서 확인에 그대로 쓴다 (https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html)
  - 원문: "Use an HTTP client mechanism that connects to the validated IP while preserving the original hostname for the HTTP `Host` header, TLS Server Name Indication (SNI), and certificate verification"
- [supported] 금지 대역에 0.0.0.0/8 포함 (https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html)
  - 원문: "`127.0.0.0/8`, `0.0.0.0/8`, `::1/128`"
- [supported] 적용 중인 frame-ancestors는 X-Frame-Options보다 우선한다 (https://www.w3.org/TR/CSP3/)
  - 원문: "In order to allow backwards-compatible deployment, the frame-ancestors directive overrides the X-Frame-Options header."
- [supported] SameSite=Lax·Strict 쿠키는 다른 사이트의 iframe에 실리지 않지만 프레임 삽입 자체는 막지 못한다 (https://cheatsheetseries.owasp.org/cheatsheets/Clickjacking_Defense_Cheat_Sheet.html)
  - 원문: "SameSite does not block framing or withhold cookies from same-site requests."
