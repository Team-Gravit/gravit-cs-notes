# 출처 기록: network/unit19

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `1ab8d38c38cf`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 47 · 틀림 1 · 조건 빠짐 5 · 과장 3 · 근거 못 찾음 5 · 빠진 개념 1 · 그림 오류 2 · 흐름 4 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 표준 | [The Transport Layer Security (TLS) Protocol Version 1.3](https://www.rfc-editor.org/rfc/rfc9846.txt) (RFC 9846, 2026-07 (RFC 8446·5246·5077 등을 대체)) | 78행, 79행, 135행, 141행, 38행, 40행, 43행, 56행, 58행, 64행, 76행, 77행, 83행, 94행, 96행, 115행, 116행, 123행, 125행, 146행, 149행, 167행 |
| 표준 | [The Transport Layer Security (TLS) Protocol Version 1.3](https://www.rfc-editor.org/rfc/rfc8446.txt) (RFC 8446, 2018-08) | 136행 |
| 표준 | [The Transport Layer Security (TLS) Protocol Version 1.2](https://www.rfc-editor.org/rfc/rfc5246.txt) (RFC 5246, 2008-08) | 39행, 51행, 29행, 43행, 55행, 114행, 121행 |
| 표준 | [Deprecating TLS 1.0 and TLS 1.1](https://www.rfc-editor.org/rfc/rfc8996.txt) (RFC 8996, 2021-03) | 29행 |
| 표준 | [HTTP Strict Transport Security (HSTS)](https://www.rfc-editor.org/rfc/rfc6797.txt) (RFC 6797, 2012-11) | 9행, 13행, 14행, 66행, 181행, 190행, 193행, 197행 |
| 표준 | [Using Early Data in HTTP](https://www.rfc-editor.org/rfc/rfc8470.txt) (RFC 8470, 2018-09) | 157행, 153행, 154행, 155행 |
| 표준 | [TLS Encrypted Client Hello](https://www.rfc-editor.org/rfc/rfc9849.txt) (RFC 9849, 2026-03) | 104행 |
| 표준 | [HTTP Semantics](https://www.rfc-editor.org/rfc/rfc9110.txt) (RFC 9110, 2022-06) | 15행, 23행, 203행 |
| 표준 | [HTTP/3](https://www.rfc-editor.org/rfc/rfc9114.txt) (RFC 9114, 2022-06) | 23행 |
| 표준 | [TLS Application-Layer Protocol Negotiation Extension](https://www.rfc-editor.org/rfc/rfc7301.txt) (RFC 7301, 2014-07) | 106행 |
| 표준 | [TLS Extensions: Extension Definitions](https://www.rfc-editor.org/rfc/rfc6066.txt) (RFC 6066, 2011-01) | 102행 |
| 공식 | [Strict-Transport-Security header](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Strict-Transport-Security) (상시 갱신 문서, 2027-01-02 확인) | 179행, 위치 못 찾음·그림, 189행 |
| 공식 | [HSTS Preload List Submission](https://hstspreload.org/) (상시 갱신 문서, 2027-01-02 확인) | 191행, 197행 |
| 공식 | [Chrome Root Store FAQ](https://chromium.googlesource.com/chromium/src/+/main/net/data/ssl/chrome_root_store/faq.md) (main 브랜치, 2027-01-02 확인) | 166행 |

## 고칠 곳

- **23행 조건 빠짐**: HTTP 메시지가 **TLS 계층을 거쳐 암호화된 후** TCP로 전달되는 구조이다
  - TCP 위에 TLS를 얹는 구조는 HTTP/1.1·HTTP/2의 경우이고, HTTP/3의 HTTPS는 TLS 1.3을 포함한 QUIC(UDP) 위에서 동작한다는 조건을 한 문장으로 붙이고 unit18을 참조시킨다.
  - 원문: "QUIC also incorporates TLS 1.3 ([TLS]) at the transport layer,"
  - 출처: [HTTP/3](https://www.rfc-editor.org/rfc/rfc9114.txt)
- **78행 틀림**: 양쪽이 같은 **세션 키** 계산
  - TLS 1.3에서는 인증서가 이미 암호화되어 오므로, 키 계산을 인증서 검증 단계에서 빼서 ServerHello 직후(key_share 교환이 끝난 시점)로 옮기고 그 키로 인증서를 복호화해 검증한다고 쓴다.
  - 원문: "These messages are encrypted under keys derived from the [sender]_handshake_traffic_secret"
  - 출처: [The Transport Layer Security (TLS) Protocol Version 1.3](https://www.rfc-editor.org/rfc/rfc9846.txt)
- **79행 조건 빠짐**: 지금까지의 핸드셰이크 전체를 MAC으로 확인, 이후 대칭키로 통신
  - 대칭키 암호화는 ServerHello 직후 시작되고 Finished 뒤에는 애플리케이션 데이터를 주고받는다고 구분해 적는다.
  - 원문: "All handshake messages after the ServerHello are now encrypted."
  - 출처: [The Transport Layer Security (TLS) Protocol Version 1.3](https://www.rfc-editor.org/rfc/rfc9846.txt)
- **135행 조건 빠짐**: TLS 1.3(1-RTT), **세션 재개**, **0-RTT**
  - TLS 1.3의 PSK 재개는 전체 핸드셰이크와 똑같이 1-RTT라 왕복을 줄이지 않으므로, 왕복 지연 행의 세션 재개에는 'TLS 1.2에서 2-RTT를 1-RTT로'라는 조건을 붙이고 1.3에서는 0-RTT만 왕복을 줄인다고 적는다.
  - 원문: "The rest of the handshake uses the same messages as for a 1-RTT handshake with PSK resumption."
  - 출처: [The Transport Layer Security (TLS) Protocol Version 1.3](https://www.rfc-editor.org/rfc/rfc9846.txt)
- **39행 과장**: 공개키는 공개해도 되므로 **전달 문제 없음**
  - 비밀로 전달할 필요는 없지만 중간자가 공개키를 바꿔치기할 수 있어 누구의 키인지 확인해야 하며, 그래서 인증서가 필요하다고 고친다.
  - 원문: "completely anonymous sessions are inherently vulnerable to such attacks"
  - 출처: [The Transport Layer Security (TLS) Protocol Version 1.2](https://www.rfc-editor.org/rfc/rfc5246.txt)
- **51행 과장**: 세션 키를 합의하는 방법은 두 가지다.
  - DHE와 PSK 방식도 있으므로 '대표적인 방법은 두 가지다'로 바꾼다.
  - 원문: "TLS users desiring Perfect Forward Secrecy should use DHE cipher suites."
  - 출처: [The Transport Layer Security (TLS) Protocol Version 1.2](https://www.rfc-editor.org/rfc/rfc5246.txt)
- **179행 조건 빠짐**: 아래쪽은 브라우저가 처음부터 https로 요청해 끼어들 틈이 없다는 점을 보면 된다
  - 아래쪽은 브라우저가 이미 HSTS를 기억하고 있거나 preload 목록에 있는 경우라고 조건을 붙인다.
  - 원문: "One weakness of HSTS is that it does not take effect until the browser has made at least one secure connection to the host and received the `Strict-Transport-Security` header."
  - 출처: [Strict-Transport-Security header](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Strict-Transport-Security)
- **위치 못 찾음·그림 조건 빠짐**: HSTS는 첫 요청의 http를 브라우저가 막는다
  - 그림 문구를 'HSTS를 기억한 브라우저는 http 요청을 보내지 않는다'처럼 바꿔 최초 방문과 구분한다.
  - 원문: "If the browser loads an insecure `http` URL prior to knowing that the host is an HSTS host, the initial request is vulnerable to network attacks."
  - 출처: [Strict-Transport-Security header](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Strict-Transport-Security)
- **141행 과장**: 서버는 첫 핸드셰이크 뒤 클라이언트에게 **PSK**(사전 공유 키)를 발급한다
  - 서버가 선택적으로 PSK를 가리키는 식별자(세션 티켓)를 보내고, 키 자체는 첫 핸드셰이크에서 양쪽이 파생한다고 고친다.
  - 원문: "the server can send the client a PSK identity that corresponds to a unique key derived from the initial handshake"
  - 출처: [The Transport Layer Security (TLS) Protocol Version 1.3](https://www.rfc-editor.org/rfc/rfc9846.txt)
- **그림 network/unit19/tls13-handshake.png**: ③의 두 줄 순서가 거꾸로다. '세션 키 계산'이 먼저, '인증서 검증'이 나중이어야 한다. ServerHello 이후 인증서가 암호화된다는 본문 설명과도 어긋난다.
- **그림 network/unit19/ssl-stripping-hsts.png**: ② 제목 '처음부터 https'와 하단 '첫 요청의 http를 브라우저가 막는다'에 조건이 없어, 최초 방문은 여전히 취약하다는 본문과 어긋난다. ②를 'HSTS를 기억한 브라우저(또는 preload)'로 한정하고 하단 문구도 같이 바꿔야 한다.

## 빠진 개념

- **변조를 막는 방법 — AEAD(AES-GCM)의 인증 태그**: 1절 표가 TLS의 방어 수단으로 무결성 검증을 들지만, 본문 데이터의 변조를 무엇으로 알아내는지는 끝까지 설명하지 않는다. 암호 스위트 이름 설명에서도 GCM이 암호화와 무결성을 함께 맡는다는 점이 빠져 있다.
  - 원문: "CipherSuite TLS_AEAD_HASH = VALUE;"
  - 출처: [The Transport Layer Security (TLS) Protocol Version 1.3](https://www.rfc-editor.org/rfc/rfc9846.txt)

## 근거를 찾지 못한 곳

- 29행: 현재는 후속 표준인 **TLS**가 사용된다
- 38행: **빠름** — 단순한 연산을 반복하는 구조
- 66행: 피싱 사이트도 HTTPS를 쓸 수 있고, 서버 취약점(XSS 등)은 막지 못한다
- 167행: 인증서에는 도메인 이름, 공개키, 유효 기간, 발급 CA 정보 등이 포함됨
- 203행: 로드밸런서나 리버스 프록시가 TLS를 대신 끝내고 백엔드에는 복호화된 요청을 넘기기도 한다

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] HTTPS는 HTTP를 TLS로 보호해 주고받는 방식이다 (처방의 흐름 항목(2절 '별도의 프로토콜이 아니라'와의 모순 해소))
  - 원문: "This memo describes how to use TLS to secure HTTP connections over the Internet." (문서에서 글자로 확인하지 못함)
- [supported] 이 구조는 HTTP/1.1·HTTP/2의 경우이고, HTTP/3의 HTTPS는 TLS 1.3을 포함한 QUIC(UDP) 위에서 동작한다 (https://www.rfc-editor.org/rfc/rfc9114.txt)
  - 원문: "QUIC also incorporates TLS 1.3 ([TLS]) at the transport layer / HTTP/2 has been used primarily with TLS over TCP."
- [supported] 비밀로 보낼 필요는 없지만 중간자가 바꿔치기할 수 있어 주인 확인(인증서)이 필요하다 (https://www.rfc-editor.org/rfc/rfc5246.txt)
  - 원문: "server authentication is required in environments where active man-in-the-middle attacks are a concern."
- [supported] 대표적인 방법은 두 가지다(이 밖에 DHE, PSK 방식도 있다) (https://www.rfc-editor.org/rfc/rfc5246.txt)
  - 원문: "enum { dhe_dss, dhe_rsa, dh_anon, rsa, dh_dss, dh_rsa"
- [supported] ServerHello 직후 세션 키를 파생하고, 그 키로 암호화된 인증서를 복호화해 검증한다 (https://www.rfc-editor.org/rfc/rfc9846.txt)
  - 원문: "The combination of the ClientHello and the ServerHello determines the shared keys."
- [supported] 대칭 키 암호화는 ServerHello 직후 시작되고, Finished 뒤에는 애플리케이션 데이터를 주고받는다 (https://www.rfc-editor.org/rfc/rfc9846.txt)
  - 원문: "All handshake messages after the ServerHello are now encrypted."
- [supported] 세션 재개가 왕복을 줄이는 것은 TLS 1.2(2-RTT → 1-RTT)이고, TLS 1.3의 PSK 재개는 1-RTT라 왕복을 줄이는 것은 0-RTT다 (https://www.rfc-editor.org/rfc/rfc9846.txt)
  - 원문: "the 0-RTT data is just added to the 1-RTT handshake in the first flight."
- [supported] 서버는 PSK를 가리키는 식별자(세션 티켓)를 보낼 수 있고, 키는 첫 핸드셰이크에서 양쪽이 파생한다 (https://www.rfc-editor.org/rfc/rfc9846.txt)
  - 원문: "the server can send the client a PSK identity that corresponds to a unique key derived from the initial handshake."
- [supported] 브라우저가 이미 HSTS를 기억하고 있거나 preload 목록에 있는 도메인인 경우라는 조건 추가 (https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Strict-Transport-Security)
  - 원문: "If the browser loads an insecure http URL prior to knowing that the host is an HSTS host, the initial request is vulnerable to network attacks. Preloading mitigates this problem."
- [supported] GCM은 AEAD 방식이라 암호화하면서 인증 태그를 만들고, 받는 쪽은 태그 검증을 포함한 복호화에 실패하면 연결을 끊는다 (https://www.rfc-editor.org/rfc/rfc9846.txt (1.3절, 5.2절 bad_record_mac))
  - 원문: "If the decryption fails, the receiver MUST terminate the connection with a "bad_record_mac" alert."
- [supported] PSK 재개에서 ECDHE를 병행하면 순방향 비밀성이 유지된다 (https://www.rfc-editor.org/rfc/rfc9846.txt (2.2절: 비대칭 키 교환을 함께 써 순방향 비밀성 제공))
  - 원문: "PSKs can be used with asymmetric key exchange to provide forward secrecy in combination with shared keys"
- [supported] HTTP/3의 HTTPS는 TLS 1.3을 포함한 QUIC(UDP) 위에서 동작한다 (https://www.rfc-editor.org/rfc/rfc9114.txt (처방의 인용. 이번 작업에서 원문을 직접 열지는 않았다))
  - 원문: "QUIC also incorporates TLS 1.3 ([TLS]) at the transport layer"
