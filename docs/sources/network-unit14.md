# 출처 기록: network/unit14

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `2c333d403523`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 67 · 틀림 1 · 조건 빠짐 8 · 과장 2 · 빠진 개념 4 · 그림 오류 0 · 흐름 2 · 인용 불일치 1

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 표준 | [FIPS 199 Standards for Security Categorization](https://nvlpubs.nist.gov/nistpubs/FIPS/NIST.FIPS.199.pdf) (2004) | 11행, 12행, 13행 |
| 표준 | [RFC 6749 The OAuth 2.0 Authorization Framework](https://www.rfc-editor.org/rfc/rfc6749.txt) (2012) | 124행 |
| 표준 | [OpenID Connect Core 1.0](https://openid.net/specs/openid-connect-core-1_0.html) (1.0) | 126행 |
| 표준 | [RFC 2865 RADIUS](https://www.rfc-editor.org/rfc/rfc2865.txt) (2000) | 123행 |
| 표준 | [RFC 4511 LDAP: The Protocol](https://www.rfc-editor.org/rfc/rfc4511.txt) (2006) | 122행 |
| 표준 | [RFC 9568 VRRPv3](https://www.rfc-editor.org/rfc/rfc9568.txt) (2024) | 178행, 183행 |
| 표준 | [RFC 3393 IP Packet Delay Variation Metric](https://www.rfc-editor.org/rfc/rfc3393.txt) (2002) | 156행 |
| 표준 | [RFC 7679 One-Way Delay Metric](https://www.rfc-editor.org/rfc/rfc7679.txt) (2016) | 154행 |
| 표준 | [RFC 7680 One-Way Loss Metric](https://www.rfc-editor.org/rfc/rfc7680.txt) (2016) | 155행 |
| 표준 | [RFC 2475 Architecture for Differentiated Services](https://www.rfc-editor.org/rfc/rfc2475.txt) (1998) | 192행, 195행 |
| 표준 | [RFC 4732 Internet Denial-of-Service Considerations](https://www.rfc-editor.org/rfc/rfc4732.txt) (2006) | 39행, 199행 |
| 표준 | [RFC 9001 Using TLS to Secure QUIC](https://www.rfc-editor.org/rfc/rfc9001.txt) (2021) | 85행 |
| 표준 | [RFC 7568 Deprecating SSLv3](https://www.rfc-editor.org/rfc/rfc7568.txt) (2015) | 85행 |
| 공식 | [NIST SP 800-41 Rev.1 Guidelines on Firewalls and Firewall Policy](https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-41r1.pdf) (Rev.1 (2009)) | 21행, 27행, 28행, 31행, 35행, 47행, 48행, 50행, 54행, 58행, 59행, 60행, 61행, 63행, 101행, 103행, 136행, 199행 |
| 공식 | [NIST SP 800-94 Guide to Intrusion Detection and Prevention Systems](https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-94.pdf) (2007) | 69행, 75행, 76행, 77행, 78행, 137행 |
| 공식 | [NIST SP 800-207 Zero Trust Architecture](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-207.pdf) (2020) | 3행, 103행, 109행, 112행, 118행 |
| 공식 | [NIST SP 800-77 Rev.1 Guide to IPsec VPNs](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-77r1.pdf) (Rev.1 (2020)) | 91행, 92행, 93행, 95행, 101행, 138행 |
| 공식 | [NIST SP 800-46 Rev.2 Guide to Enterprise Telework, Remote Access, and BYOD Security](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-46r2.pdf) (Rev.2 (2016)) | 87행, 110행 |
| 공식 | [Linux kernel nf_conntrack_core.c](https://raw.githubusercontent.com/torvalds/linux/master/net/netfilter/nf_conntrack_core.c) (master) | 39행 |
| 공식 | [Availability with redundancy (AWS Whitepaper)](https://docs.aws.amazon.com/whitepapers/latest/availability-and-beyond-improving-resilience/availability-with-redundancy.html) (latest) | 174행, 179행, 185행 |
| 공식 | [Availability with dependencies (AWS Whitepaper)](https://docs.aws.amazon.com/whitepapers/latest/availability-and-beyond-improving-resilience/availability-with-dependencies.html) (latest) | 160행, 174행 |
| 공식 | [Google SRE Book: Availability Table](https://sre.google/sre-book/availability-table/) | 153행, 164행, 165행, 166행 |
| 공식 | [NIST CSRC Glossary: defense in depth](https://csrc.nist.gov/glossary/term/defense_in_depth) | 132행 |
| 공식 | [NIST CSRC Glossary: message authentication code](https://csrc.nist.gov/glossary/term/message_authentication_code) | 12행 |

## 고칠 곳

- **21행 조건 빠짐**: 네트워크 경계에서 규칙에 따라 트래픽을 허용·차단하는 장비나 소프트웨어이다
  - '네트워크 경계나 내부 구간, 개별 호스트에서'처럼 경계 밖에도 두는 점을 정의에 짧게 넣는다.
  - 원문: "Because of these and other factors, network designers now often include firewall functionality at places other than the network perimeter to provide an additional layer of security"
  - 출처: [NIST SP 800-41 Rev.1 Guidelines on Firewalls and Firewall Policy](https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-41r1.pdf)
- **31행 과장**: 들어오는 패킷이 그 기록과 맞을 때만 통과시킨다
  - '새 연결은 방향과 관계없이 먼저 규칙으로 검사해 허용되면 테이블에 기록하고, 이후 패킷은 그 기록과 맞으면 통과시킨다'로 고쳐 공개 서버의 443 허용 설명과 맞춘다.
  - 원문: "the connection attempt is first checked to see if it is permitted by the firewall ruleset. If it is permitted, an entry is added to the state table that indicates a new session is being initiated"
  - 출처: [NIST SP 800-41 Rev.1 Guidelines on Firewalls and Firewall Policy](https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-41r1.pdf)
- **54행 조건 빠짐**: 방화벽은 **허용한 통로 위에서 오는 공격**을 구분하지 못한다
  - '헤더와 연결 상태만 보는 방화벽은'으로 주어를 좁히고, 응용 계층 내용까지 검사하는 애플리케이션 방화벽은 일부를 걸러낸다고 한 문장 덧붙인다.
  - 원문: "Firewalls can also provide some protection at the application layer, supplementing the capabilities of other network security technologies."
  - 출처: [NIST SP 800-41 Rev.1 Guidelines on Firewalls and Firewall Policy](https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-41r1.pdf)
- **61행 조건 빠짐**: | 암호화된 트래픽 속 악성 내용 | 페이로드를 볼 수 없음 |
  - '복호화하지 않으면 페이로드를 볼 수 없음'으로 고치고, 바로 아래 WAF 문장에 TLS를 푼 지점에서 검사한다(unit19 TLS 종료 지점 참고)고 적어 WAF가 HTTPS 본문을 보는 이유를 잇는다.
  - 원문: "some application-proxy gateways have the ability to decrypt packets (e.g., SSL-protected payloads), examine them, and re-encrypt them before sending them on to the destination host."
  - 출처: [NIST SP 800-41 Rev.1 Guidelines on Firewalls and Firewall Policy](https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-41r1.pdf)
- **69행 조건 빠짐**: IDS와 IPS는 방화벽이 허용한 트래픽 안의 **공격 패턴**을 찾는다
  - '주로 방화벽이 허용한 트래픽 안에서'로 완화한다. 센서는 방화벽 바깥쪽에도 둘 수 있다.
  - 원문: "Sensors can also be placed on the less secure side of a network division to provide protection for and reduce the load on the dividing device, such as a firewall."
  - 출처: [NIST SP 800-94 Guide to Intrusion Detection and Prevention Systems](https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-94.pdf)
- **69행 과장**: 둘의 차이는 **트래픽 경로의 어디에 놓이느냐**에서 나온다
  - '둘을 가르는 기준은 막으려 시도하느냐이고, 확실히 막으려면 경로 한가운데에 있어야 하므로 보통 놓이는 위치도 달라진다'로 인과를 바로잡는다.
  - 원문: "IPS technologies are differentiated from IDS technologies by one characteristic: IPS technologies can respond to a detected threat by attempting to prevent it from succeeding."
  - 출처: [NIST SP 800-94 Guide to Intrusion Detection and Prevention Systems](https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-94.pdf)
- **85행 조건 빠짐**: TCP와 HTTP 사이에서 클라이언트와 서버 사이의 통신을 암호화한다
  - 'HTTP/1.1·HTTP/2에서는 TCP와 HTTP 사이에서'로 조건을 붙인다. HTTP/3는 QUIC 안에서 TLS를 쓴다(unit18 참고).
  - 원문: "This document describes how QUIC [QUIC-TRANSPORT] is secured using TLS [TLS13]."
  - 출처: [RFC 9001 Using TLS to Secure QUIC](https://www.rfc-editor.org/rfc/rfc9001.txt)
- **95행 틀림**: 원본 패킷의 IP 주소까지 감싸므로 공용망 구간의 도청과 변조를 막는다
  - 이유를 나눠 쓴다: 암호화가 내용 도청을 막고, 원본 헤더까지 암호화해 실제 출발지·목적지도 숨기며, 변조는 무결성 검사값(ICV)으로 알아챈다.
  - 원문: "encrypting the original IP header conceals the nature of the communications, such as the actual source or destination of the packet, protocol, and ports used that would indicate which application is likely being used. The ICV is used to detect any changes to the data over which the ICV is computed."
  - 출처: [NIST SP 800-77 Rev.1 Guide to IPsec VPNs](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-77r1.pdf)
- **101행 조건 빠짐**: VPN은 **노트북에서 VPN 게이트웨이까지**만 감싼다
  - '원격 접속형 VPN은'으로 조건을 붙이고, 지사와 본사를 잇는 게이트웨이 간 VPN은 두 게이트웨이 사이를 감싼다고 한 구절 덧붙인다.
  - 원문: "The two most common VPN architectures are gateway-to-gateway and host-to-gateway."
  - 출처: [NIST SP 800-41 Rev.1 Guidelines on Firewalls and Firewall Policy](https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-41r1.pdf)
- **103행 조건 빠짐**: VPN은 "누가 들어오는가"를 확인할 뿐, 들어온 단말이 안전한지는 보장하지 않는다
  - 'VPN 자체는'으로 한정하고, 접속 전에 백신·패치 상태를 점검하는 단말 검사(NAC)를 함께 쓰기도 한다고 짧게 덧붙인다.
  - 원문: "allows access based on the user’s credentials and the results of performing “health checks” on the user’s computer."
  - 출처: [NIST SP 800-41 Rev.1 Guidelines on Firewalls and Firewall Policy](https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-41r1.pdf)
- **110행 조건 빠짐**: 모든 재택 트래픽이 게이트웨이를 지나므로 동시 접속자와 대역폭에 맞춰 늘려야 하고
  - '전체 트래픽을 터널로 보내는 설정이면'이라는 조건을 붙이고, 사내행 트래픽만 보내는 스플릿 터널링은 부하를 줄이는 대신 나머지 트래픽을 회사가 검사·보호하지 못한다고 적는다.
  - 원문: "will tunnel all communications involving the organization’s internal resources through the VPN, thus protecting them, but will exclude all other communications from going through the tunnel."
  - 출처: [NIST SP 800-46 Rev.2 Guide to Enterprise Telework, Remote Access, and BYOD Security](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-46r2.pdf)

## 빠진 개념

- **DDoS의 뜻과 두 가지 소진 대상(회선 대역폭, 장비의 상태·자원)**: 노트는 가용성의 대표 위협과 불안정의 직접 원인으로 DDoS를 들지만 무엇인지 설명하지 않는다. 회선 자체가 가득 차면 그 뒤에 있는 내 방화벽으로는 해결되지 않는다는 점도 '방화벽이 못 막는 것'에서 바로 이어지는 질문이다.
  - 원문: "a link becomes excessively congested, and legitimate traffic suffers unacceptably high packet loss."
  - 출처: [RFC 4732 Internet Denial-of-Service Considerations](https://www.rfc-editor.org/rfc/rfc4732.txt)
- **DMZ(공개 서버를 내부망과 분리하는 구간)**: 노트는 서버를 공개하려면 443을 열라고 하고 뒤에서는 내부 이동의 위험을 말한다. 공개 서버가 뚫렸을 때 내부망으로 번지지 않게 하는 배치가 빠져 있어 둘이 이어지지 않는다.
  - 원문: "It is common to put public-facing servers, such as web and email servers, on the DMZ."
  - 출처: [NIST SP 800-41 Rev.1 Guidelines on Firewalls and Firewall Policy](https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-41r1.pdf)
- **시그니처 기반 탐지와 이상 탐지**: 6절 표에 '시그니처 방식', '이상 탐지 방식'이 설명 없이 처음 나온다. IDS/IPS가 공격을 무엇으로 알아보는지와 오탐이 왜 생기는지는 3절의 핵심 질문이다.
  - 원문: "This is very effective at detecting known threats but largely ineffective at detecting unknown threats and many variants on known threats."
  - 출처: [NIST SP 800-94 Guide to Intrusion Detection and Prevention Systems](https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-94.pdf)
- **UDP처럼 연결이 없는 트래픽의 상태 추적**: 상태 기반 방화벽을 '연결 상태'로만 설명해, 연결이 없는 UDP(DNS 등)의 응답은 어떻게 통과하는지 의문이 남는다. 주소·포트로 항목을 만들고 시간이 지나면 지운다.
  - 원문: "Since the firewall is unable to determine when a session has ended, the entry is removed from the state table after a preconfigured timeout value is reached." (문서에서 글자로 확인하지 못함)
  - 출처: [NIST SP 800-41 Rev.1 Guidelines on Firewalls and Firewall Policy](https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-41r1.pdf)

## 근거를 찾지 못한 곳

- 없음

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] 새 연결은 방향과 관계없이 규칙으로 검사해 허용되면 기록하고, 이후 패킷은 기록과 맞으면 통과시킨다 (그림 ③과 캡션도 수정) (https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-41r1.pdf)
  - 원문: "the connection attempt is first checked to see if it is permitted by the firewall ruleset. If it is permitted, an entry is added to the state table ... all subsequent traffic matching the entry will be allowed to pass through the firewall."
- [supported] 헤더와 연결 상태만 보는 방화벽에 한정하고, 애플리케이션 방화벽은 일부를 걸러낸다고 덧붙임 (https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-41r1.pdf)
  - 원문: "Unlike more advanced filters, packet filters are not concerned about the content of packets."
- [supported] 복호화하지 않으면 볼 수 없음. WAF는 TLS를 푼 지점에서 검사 (6절 IDS/IPS 행도 같게 수정) (https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-41r1.pdf)
  - 원문: "Firewalls also cannot read application data that is encrypted"
- [supported] 막으려 시도하느냐가 기준이고, 그에 따라 보통 위치도 달라진다 (https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-94.pdf)
  - 원문: "IPS technologies are differentiated from IDS technologies by one characteristic: IPS technologies can respond to a detected threat by attempting to prevent it from succeeding."
- [supported] 암호화가 도청을 막고 원본 헤더 암호화가 실제 출발지·목적지를 숨기며, 변조는 ICV로 알아챈다 (https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-77r1.pdf)
  - 원문: "encrypting the original IP header conceals the nature of the communications, such as the actual source or destination of the packet ... The ICV is used to detect any changes to the data over which the ICV is computed."
- [supported] 전체 트래픽을 터널로 보내는 설정일 때만 해당. 스플릿 터널링은 부하를 줄이지만 나머지 트래픽은 검사·보호하지 못한다 (https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-46r2.pdf)
  - 원문: "Split tunneling increases efficiency for communications and reduces load on the remote access solution, but it also prevents the organization from examining much of the teleworkers' network traffic and from protecting the confidentiality and integrity of that traffic."
- [supported] 네트워크 경계나 내부 구간, 개별 호스트에서 허용·차단한다 (https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-41r1.pdf)
  - 원문: "network designers often include firewall functionality at places other than the network perimeter to provide an additional layer of security."
- [overstated] 주로 방화벽이 허용한 트래픽 안에서 공격의 징후를 찾는다 (https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-94.pdf)
  - 원문: "Inline sensors that are not hybrid firewall/IDPS devices are often deployed on the more secure side of a network division ... Sensors can also be placed on the less secure side of a network division to provide protection for and reduce the load on the dividing device, such as a firewall."
- [supported] HTTP/1.1·HTTP/2에서는 TCP와 HTTP 사이, HTTP/3는 QUIC 안에서 TLS 사용 (https://www.rfc-editor.org/rfc/rfc9001.txt)
  - 원문: "TLS handshake and alert messages are carried directly over the QUIC transport"
- [supported] 원격 접속형에 한정. 게이트웨이 간 VPN은 두 게이트웨이 사이를 감싼다 (그림 캡션도 수정) (https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-41r1.pdf)
  - 원문: "the gateway-to-gateway architecture only protects data between the two gateways" (문서에서 글자로 확인하지 못함)
- [supported] VPN 자체에 한정하고, 단말 검사(NAC)를 함께 쓰기도 한다고 덧붙임 (https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-41r1.pdf)
  - 원문: "This checking, commonly called network access control (NAC) ... allows access based on the user's credentials and the results of performing "health checks" on the user's computer."
- [supported] 서비스 장애로 이어질 수 있다 (고장 시 동작은 안정성 2-3에서 다룸) (노트 안의 3절 표·2-3과 맞춘 수정 (처방 4번))
  - 원문: "For inline IDPS sensors, dropping packets under high loads causes disruptions in network availability" (문서에서 글자로 확인하지 못함)
- [supported] DDoS는 여러 장비를 동원하는 서비스 거부 공격이며 회선 대역폭이나 상태·처리 자원을 소진시킨다. 회선이 가득 차면 방화벽으로 해결되지 않는다 (https://www.rfc-editor.org/rfc/rfc4732.txt)
  - 원문: "Filtering these attacks at the server does no good because the traffic has already traversed the link that is the scarce resource."
- [supported] UDP도 주소·포트로 상태 항목을 만들고, 일정 시간 패킷이 없으면 지운다 (https://www.rfc-editor.org/rfc/rfc6092.txt , https://www.kernel.org/doc/Documentation/networking/nf_conntrack-sysctl.rst)
  - 원문: "The state record defines the interior and exterior IP addresses and ports used between all packets in the flow."
- [overstated] 공개 서버는 DMZ에 두고 내부망으로 가는 연결을 제한한다 (https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-41r1.pdf (처방 제시 출처, 본문 직접 확인 못 함))
  - 원문: "It is common to put public-facing servers, such as web and email servers, on the DMZ. ... Traffic between systems on the DMZ and systems on the protected network goes through the firewall, and can have firewall policies applied."
- [supported] 시그니처 기반 탐지는 새 공격·변형을 놓치기 쉽고, 이상 탐지는 드문 정상 활동에서 오탐이 생긴다 (https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-94.pdf (처방 제시 출처, 직접 열지 않음))
  - 원문: "largely ineffective at detecting previously unknown threats, threats disguised by the use of evasion techniques, and many variants of known threats"
