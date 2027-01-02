# 출처 기록: web-security/unit10

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `2b69bb60a705`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 34 · 옛 정보 3 · 조건 빠짐 3 · 과장 3 · 빠진 개념 3 · 그림 오류 1 · 흐름 3 · 인용 불일치 1

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 표준 | [RFC 5280 X.509 PKI Certificate and CRL Profile](https://www.rfc-editor.org/rfc/rfc5280.html) (2008-05) | 23행, 37행, 47행, 57행, 55행 |
| 표준 | [RFC 9525 Service Identity in TLS](https://www.rfc-editor.org/rfc/rfc9525.html) (2023-11) | 56행, 68행, 85행, 89행, 90행 |
| 표준 | [RFC 8555 ACME](https://www.rfc-editor.org/rfc/rfc8555.html) (2019-03) | 132행, 133행, 144행 |
| 표준 | [RFC 6962 Certificate Transparency](https://www.rfc-editor.org/rfc/rfc6962.html) (2013-06) | 170행, 174행 |
| 표준 | [RFC 8446 TLS 1.3](https://www.rfc-editor.org/rfc/rfc8446.html) (2018-08) | 62행 |
| 표준 | [RFC 8659 DNS CAA Resource Record](https://www.rfc-editor.org/rfc/rfc8659.html) (2019-11) | 직접 근거 아님 |
| 공식 | [CA/Browser Forum TLS Baseline Requirements](https://raw.githubusercontent.com/cabforum/servercert/main/docs/BR.md) (main 브랜치) | 150행, 151행, 152행, 153행 |
| 공식 | [Ballot SC081v3](https://cabforum.org/2025/04/11/ballot-sc081v3-introduce-schedule-of-reducing-validity-and-data-reuse-periods/) (2025-04-11) | 155행 |
| 공식 | [Let's Encrypt Challenge Types](https://letsencrypt.org/docs/challenge-types/) (2026-02-12) | 132행, 133행, 134행 |
| 공식 | [Let's Encrypt FAQ](https://letsencrypt.org/docs/faq/) (현재판) | 95행, 121행, 140행 |
| 공식 | [Chrome Certificate Transparency Policy](https://googlechrome.github.io/CertificateTransparency/ct_policy.html) (현재판) | 174행 |
| 공식 | [Chrome CT Log Policy](https://googlechrome.github.io/CertificateTransparency/log_policy.html) (현재판) | 174행 |
| 공식 | [MDN Certificate Transparency](https://developer.mozilla.org/en-US/docs/Web/Security/Defenses/Certificate_Transparency) (현재판) | 166행 |
| 공식 | [Android Network Security Configuration](https://developer.android.com/privacy-and-security/security-config) (현재판) | 176행, 178행 |
| 공식 | [Chromium: EV UI Moving to Page Info](https://chromium.googlesource.com/chromium/src/+/HEAD/docs/security/ev-to-page-info.md) (HEAD) | 124행 |
| 공식 | [Firefox 70.0 Release Notes](https://www.firefox.com/en-US/firefox/70.0/releasenotes/) (2019-10-22) | 직접 근거 아님 |
| 공식 | [Chromium CRLSets](https://www.chromium.org/Home/chromium-security/crlsets/) (현재판) | 51행, 155행 |
| 공식 | [Chromium Security Quarterly Updates](https://www.chromium.org/Home/chromium-security/quarterly-updates/) (2023 Q2·Q3 항목) | 126행 |
| 공식 | [Apple Certificate Transparency policy](https://support.apple.com/en-us/103214) (보관된 문서) | 직접 근거 아님 |
| 공식 | [Chromium Blog: An Update on the Lock Icon](https://blog.chromium.org/2023/05/an-update-on-lock-icon.html) (2023-05-02) | 직접 근거 아님 (열지 못함) |

## 고칠 곳

- **23행 조건 빠짐**: 인증서가 보증하는 **도메인 이름**(SAN 목록)
  - SAN에는 도메인 이름 외에 IP 주소도 들어갈 수 있다고 짧게 덧붙인다.
  - 원문: "Defined options include an Internet electronic mail address, a DNS name, an IP address" (문서에서 글자로 확인하지 못함)
  - 출처: [RFC 5280 X.509 PKI Certificate and CRL Profile](https://www.rfc-editor.org/rfc/rfc5280.html)
- **37행 과장**: **중간 CA**(Intermediate CA)를 거치는 **3단계 체인**을 쓴다
  - 3단계는 흔한 형태이고 중간 CA가 둘 이상이면 체인이 더 길어질 수 있다고 적는다.
  - 원문: "for all x in {1, ..., n-1}, the subject of certificate x is the issuer of certificate x+1;"
  - 출처: [RFC 5280 X.509 PKI Certificate and CRL Profile](https://www.rfc-editor.org/rfc/rfc5280.html)
- **51행 과장**: 서명 체인 외에도 아래 항목을 모두 통과해야 한다.
  - 폐기 여부는 브라우저마다 확인 방식과 범위가 다르며 Chrome은 보통 온라인 OCSP·CRL 조회 대신 일부 폐기 인증서만 담은 CRLSet을 쓴다고 적어, 폐기된 인증서가 통과할 수 있음을 밝힌다.
  - 원문: "Online (i.e. OCSP and CRL) checks are not generally performed by Chrome."
  - 출처: [Chromium CRLSets](https://www.chromium.org/Home/chromium-security/crlsets/)
- **126행 옛 정보**: 자물쇠는 "이 도메인의 주인과 암호화해서 통신 중"이라는 뜻이다.
  - Chrome은 117부터 주소창 자물쇠 아이콘을 다른 아이콘으로 바꿨으므로 자물쇠는 브라우저에 따라 다른 HTTPS 표시라고 밝히고, 안전한 사이트라는 뜻이 아니라는 설명은 유지한다.
  - 원문: "We announced a major milestone: the upcoming removal of the address bar lock icon in Chrome 117."
  - 출처: [Chromium Security Quarterly Updates](https://www.chromium.org/Home/chromium-security/quarterly-updates/)
- **166행 옛 정보**: 로그에 남지 않은 인증서를 거부한다(Chrome, Safari)
  - CT를 요구하는 브라우저에 Firefox(데스크톱 135, Android 145부터)를 추가한다.
  - 원문: "Firefox desktop, starting from version 135, and Firefox for Android, starting from version 145, require CT log inclusion for all certificates issued by certificate authorities in Mozilla's Root CA Program."
  - 출처: [MDN Certificate Transparency](https://developer.mozilla.org/en-US/docs/Web/Security/Defenses/Certificate_Transparency)
- **174행 과장**: 인증서에 SCT가 있어야 유효한데 SCT는 로그에 제출해야 받으므로
  - SCT를 인증서 안에 넣으려면 최종 발급 전에 SCT가 필요해서 사전 인증서를 먼저 제출한다고 고치고, SCT 요구는 인증서 형식의 유효 조건이 아니라 브라우저 정책임을 밝힌다.
  - 원문: "by using a TLS extension"
  - 출처: [RFC 6962 Certificate Transparency](https://www.rfc-editor.org/rfc/rfc6962.html)
- **174행 옛 정보**: 로그가 서명한 "기록하겠다"는 약속이며, 보통 24시간 안에 기록된다
  - 24시간을 빼고 로그가 정한 최대 병합 지연(MMD) 안에 기록된다고 쓰거나, Chrome 로그 정책의 현재 상한(RFC 6962 로그 4시간, static-ct-api 로그 1분)으로 바꾼다.
  - 원문: "RFC 6962 logs must not specify a MMD greater than 4 hour."
  - 출처: [Chrome CT Log Policy](https://googlechrome.github.io/CertificateTransparency/log_policy.html)
- **174행 조건 빠짐**: SCT는 인증서 확장에 넣거나 TLS 확장·OCSP 스테이플링으로 전달한다
  - 표준은 세 방법을 정하지만 Chrome은 148부터 OCSP 스테이플링의 SCT를 인정하지 않는다고 덧붙이거나, 가장 흔한 인증서 확장 방식만 남긴다.
  - 원문: "In versions prior to version 148, Chrome also accepts SCTs embedded in stapled OCSP responses."
  - 출처: [Chrome Certificate Transparency Policy](https://googlechrome.github.io/CertificateTransparency/ct_policy.html)
- **176행 조건 빠짐**: 앱에 서버 인증서 공개키(SPKI)의 SHA-256 해시를 넣고
  - 서버 키뿐 아니라 중간 CA나 ROOT의 공개키도 고정할 수 있다고 적어 바로 뒤의 '체인에 하나라도'와 맞춘다.
  - 원문: "when pinning to a CA certificate or an"
  - 출처: [Android Network Security Configuration](https://developer.android.com/privacy-and-security/security-config)
- **그림 web-security/unit10/chain-verify.png**: ④의 '자물쇠 표시'가 서명 체인만으로 검증이 끝나는 것처럼 보여 본문 §4 표와 어긋난다. '이름·유효기간 등 나머지 검사로'처럼 바꿔야 한다. Chrome은 117부터 주소창 자물쇠도 없앴다.

## 빠진 개념

- **개인키 소유 증명(CertificateVerify)**: 인증서는 공개 정보라 공격자가 진짜 example.com 인증서를 복사해 내밀 수 있다. 이름과 서명이 모두 통과하는데 왜 사칭이 안 되는지에 대한 답이 노트에 없다.
  - 원문: "provide explicit proof that an endpoint possesses the private key corresponding to its certificate"
  - 출처: [RFC 8446 TLS 1.3](https://www.rfc-editor.org/rfc/rfc8446.html)
- **CA 인증서와 서버 인증서의 구분(Basic Constraints의 cA 값)**: 체인이 서명만으로 이어진다면 정상 인증서를 받은 사이트 주인도 자기 키로 남의 인증서에 서명할 수 있어 보인다. 이를 막는 규칙이 체인 검증에 필요하다.
  - 원문: "the certified public key MUST NOT be used to verify certificate signatures"
  - 출처: [RFC 5280 X.509 PKI Certificate and CRL Profile](https://www.rfc-editor.org/rfc/rfc5280.html)
- **CAA 레코드**: §9의 대응은 모두 발급 이후의 수단이라 발급 전에 줄일 방법은 없는지 바로 질문이 생긴다.
  - 원문: "to reduce the risk of unintended certificate mis-issue"
  - 출처: [RFC 8659 DNS CAA Resource Record](https://www.rfc-editor.org/rfc/rfc8659.html)

## 근거를 찾지 못한 곳

- 없음

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] 브라우저는 아래 항목도 확인하며, 폐기 확인 범위는 브라우저마다 다르다. Chrome은 보통 온라인 OCSP·CRL 조회 대신 CRLSet을 써서 폐기된 인증서가 통과할 수 있다 (https://www.chromium.org/Home/chromium-security/crlsets/)
  - 원문: "Online (i.e. OCSP and CRL) checks are not generally performed by Chrome. / A subset of the certificates identified as revoked on these CRLs are included in the current CRLSet."
- [supported] HTTPS 표시는 브라우저마다 다르며 Chrome은 117부터 자물쇠를 다른 아이콘으로 바꿈. 안전한 사이트라는 뜻이 아니라는 설명은 유지 (https://www.chromium.org/Home/chromium-security/quarterly-updates/ (처방의 인용에 의존, 직접 확인 못 함))
  - 원문: "the upcoming removal of the address bar lock icon in Chrome 117 / the replacement of the lock icon started to make its debut on Chrome Stable"
- [supported] Chrome, Safari, Firefox(데스크톱 135, Android 145부터)가 CT를 요구 (https://developer.mozilla.org/en-US/docs/Web/Security/Defenses/Certificate_Transparency)
  - 원문: "Firefox desktop, starting from version 135, and Firefox for Android, starting from version 145, require CT log inclusion for all certificates issued by certificate authorities in Mozilla's Root CA Program."
- [supported] SCT를 인증서 안에 넣으려면 최종 발급 전에 받아야 해서 사전 인증서를 제출. SCT 요구는 형식의 유효 조건이 아니라 브라우저 정책 (https://www.rfc-editor.org/rfc/rfc6962.html (처방에 적힌 출처, 직접 열지 않음), https://developer.mozilla.org/en-US/docs/Web/Security/Defenses/Certificate_Transparency)
  - 원문: "Alternatively, (root as well as intermediate) certificate authorities may submit a certificate to logs prior to issuance. / The issuance of certificates that are not CT compliant is not considered mis-issuance" (문서에서 글자로 확인하지 못함)
- [supported] 로그가 정한 최대 병합 지연(MMD) 안에 기록 (https://googlechrome.github.io/CertificateTransparency/log_policy.html)
  - 원문: "Incorporate a certificate for which an SCT has been issued by the log within the MMD."
- [not_supported] 3단계 체인이 흔하며 중간 CA가 둘 이상이면 더 길어짐 (https://www.rfc-editor.org/rfc/rfc5280.html (처방에 적힌 인용 기준))
  - 원문: "In general, a chain of multiple certificates may be needed, comprising a certificate of the public key owner (the end entity) signed by one CA, and zero or more additional certificates of CAs signed by other CAs." (문서에서 글자로 확인하지 못함)
- [supported] SAN에는 IP 주소도 들어갈 수 있음 (https://www.rfc-editor.org/rfc/rfc5280.html)
  - 원문: "Defined options include an Internet electronic mail address, a DNS name, an IP address" (문서에서 글자로 확인하지 못함)
- [supported] 서버 인증서뿐 아니라 중간 CA·ROOT의 키도 고정 가능 (https://developer.android.com/privacy-and-security/security-config)
  - 원문: "change CAs (when pinning to a CA certificate or an intermediate of that CA) / A certificate chain is then valid only if the certificate chain contains at least one of the pinned public keys."
- [supported] TLS 1.3 서버는 CertificateVerify에서 인증서 공개 키와 짝인 개인 키로 핸드셰이크에 서명한다 (https://www.rfc-editor.org/rfc/rfc8446.html (2장 개요 확인, 4.4.3절 본문은 열지 않음))
  - 원문: "A signature over the entire handshake using the private key corresponding to the public key in the Certificate message."
- [supported] Basic Constraints의 cA 값이 참이 아닌 인증서의 키는 인증서 서명 검증에 써서는 안 된다 (https://www.rfc-editor.org/rfc/rfc5280.html)
  - 원문: "If the cA boolean is not asserted, then the certified public key MUST NOT be used to verify certificate signatures." (문서에서 글자로 확인하지 못함)
- [supported] CAA 레코드는 발급을 허용할 CA를 DNS에 적고 CA가 발급 전에 확인하며, 인증서 검증에는 쓰지 않는다 (https://www.rfc-editor.org/rfc/rfc8659.html)
  - 원문: "Before issuing a certificate, a compliant CA MUST check for publication of a Relevant RRset. / Relying Parties MUST NOT use CAA records as part of certificate validation."
