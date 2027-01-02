# 출처 기록: network/unit17

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `03388b2598ee`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 45 · 조건 빠짐 4 · 과장 1 · 근거 못 찾음 2 · 빠진 개념 3 · 그림 오류 0 · 흐름 3 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 표준 | [RFC 1034 Domain Names - Concepts and Facilities](https://www.rfc-editor.org/rfc/rfc1034.txt) (1987-11, STD 13) | 16행, 22행, 38행, 48행, 59행, 61행, 190행 |
| 표준 | [RFC 1035 Domain Names - Implementation and Specification](https://www.rfc-editor.org/rfc/rfc1035.txt) (1987-11, STD 13) | 61행, 75행, 77행, 78행, 79행, 80행, 103행 |
| 표준 | [RFC 2308 Negative Caching of DNS Queries](https://www.rfc-editor.org/rfc/rfc2308.txt) (1998-03) | 174행 |
| 표준 | [RFC 9499 DNS Terminology](https://www.rfc-editor.org/rfc/rfc9499.txt) (2024-03, BCP 219) | 30행, 58행, 175행 |
| 표준 | [RFC 7766 DNS Transport over TCP - Implementation Requirements](https://www.rfc-editor.org/rfc/rfc7766.txt) (2016-03) | 94행, 99행, 100행, 109행 |
| 표준 | [RFC 6891 Extension Mechanisms for DNS (EDNS(0))](https://www.rfc-editor.org/rfc/rfc6891.txt) (2013-04, STD 75) | 107행 |
| 표준 | [RFC 1995 Incremental Zone Transfer in DNS](https://www.rfc-editor.org/rfc/rfc1995.txt) (1996-08) | 직접 근거 아님 |
| 표준 | [RFC 4033 DNS Security Introduction and Requirements](https://www.rfc-editor.org/rfc/rfc4033.txt) (2005-03) | 107행, 122행, 131행 |
| 표준 | [RFC 4035 Protocol Modifications for the DNS Security Extensions](https://www.rfc-editor.org/rfc/rfc4035.txt) (2005-03) | 126행, 127행, 129행, 131행, 176행 |
| 표준 | [RFC 5452 Measures for Making DNS More Resilient against Forged Answers](https://www.rfc-editor.org/rfc/rfc5452.txt) (2009-01) | 120행 |
| 표준 | [RFC 5358 Preventing Use of Recursive Nameservers in Reflector Attacks](https://www.rfc-editor.org/rfc/rfc5358.txt) (2008-10, BCP 140) | 151행 |
| 표준 | [RFC 7858 DNS over TLS](https://www.rfc-editor.org/rfc/rfc7858.txt) (2016-05) | 139행, 143행 |
| 표준 | [RFC 8484 DNS Queries over HTTPS (DoH)](https://www.rfc-editor.org/rfc/rfc8484.txt) (2018-10) | 139행, 143행, 145행 |
| 표준 | [RFC 9461 Service Binding Mapping for DNS Servers](https://www.rfc-editor.org/rfc/rfc9461.txt) (2023-11) | 140행 |
| 표준 | [RFC 9539 Unilateral Opportunistic Deployment of Encrypted Recursive-to-Authoritative DNS](https://www.rfc-editor.org/rfc/rfc9539.txt) (2024-02, Experimental) | 직접 근거 아님 |
| 표준 | [RFC 9076 DNS Privacy Considerations](https://www.rfc-editor.org/rfc/rfc9076.txt) (2021-07, Informational) | 119행 |
| 표준 | [RFC 9609 Initializing a DNS Resolver with Priming Queries](https://www.rfc-editor.org/rfc/rfc9609.txt) (2025, BCP 209) | 직접 근거 아님 |
| 공식 | [DNS Flag Day 2020](https://www.dnsflagday.net/2020/) (2020) | 107행 |
| 공식 | [RSSAC FAQ](https://www.icann.org/en/rssac/faq) (2027-01-02 열람) | 32행 |
| 공식 | [Root Server Technical Operations Association](https://root-servers.org/) (2027-01-02 열람) | 직접 근거 아님 |
| 공식 | [BIND 9 Manual Pages - dig](https://bind9.readthedocs.io/en/stable/manpages.html) (stable) | 157행, 186행 |
| 공식 | [nsswitch.conf(5) Linux manual page](https://man7.org/linux/man-pages/man5/nsswitch.conf.5.html) (Linux man-pages) | 67행 |
| 공식 | [RSSAC FAQ (옛 주소)](http://archive.icann.org/en/resources/pages/rssac-faq-2016-07-28-en) | 직접 근거 아님 (열지 못함) |

## 고칠 곳

- **59행 조건 빠짐**: 캐시 미스 시 루트부터 **반복적 질의** 수행
  - 최종 답이 캐시에 없어도 com이나 example.com의 NS가 캐시에 있으면 가장 가까운 단계부터 묻고, 아무것도 없을 때만 루트부터 시작한다고 고친다.
  - 원문: "locally-available name server RRs, starting at SNAME, then the parent domain name of SNAME"
  - 출처: [RFC 1034 Domain Names - Concepts and Facilities](https://www.rfc-editor.org/rfc/rfc1034.txt)
- **67행 조건 빠짐**: 여기에 등록된 이름은 DNS보다 **우선 적용**되므로
  - 보통은 hosts 파일이 먼저지만 리눅스에서는 /etc/nsswitch.conf의 hosts 줄 순서로 정해진다고 조건을 붙인다.
  - 원문: "The order of the services on the line determines the order in which those services will be queried"
  - 출처: [nsswitch.conf(5) Linux manual page](https://man7.org/linux/man-pages/man5/nsswitch.conf.5.html)
- **109행 조건 빠짐**: **기본은 UDP, 큰 응답(TC)과 존 전송은 TCP**라는 예외까지 알아야 한다
  - 큰 응답과 전체 존 전송(AXFR)은 TCP가 필요한 대표 사례이고, 일반 질의도 처음부터 TCP로 보낼 수 있다고 덧붙인다.
  - 원문: "TCP MAY be used before sending any UDP queries."
  - 출처: [RFC 7766 DNS Transport over TCP - Implementation Requirements](https://www.rfc-editor.org/rfc/rfc7766.txt)
- **143행 과장**: 두 방식은 **클라이언트↔리졸버 구간**만 암호화한다
  - '만'을 빼고 주로 클라이언트↔리졸버 구간에 쓰이며 리졸버↔권한 네임서버 구간은 보통 평문으로 남는다고 고친다(RFC 9539는 이 구간에 DoT를 쓰는 실험 규격).
  - 원문: "It does not prevent future applications of the protocol to recursive-to-authoritative traffic."
  - 출처: [RFC 7858 DNS over TLS](https://www.rfc-editor.org/rfc/rfc7858.txt)
- **157행 조건 빠짐**: 풀리지 않으면 DNS 문제이고, 풀리는데 접속이 안 되면 그 뒤(TCP 연결·서버, unit12)의 문제다
  - dig는 네임서버에 직접 묻기 때문에 앱이 hosts 파일이나 브라우저·OS 캐시에서 얻은 값과 다를 수 있으니, dig가 성공해도 이 값들을 확인한 뒤 TCP·서버로 넘어가라고 고친다.
  - 원문: "Unless it is told to query a specific name server, dig tries each of the servers listed in /etc/resolv.conf."
  - 출처: [BIND 9 Manual Pages - dig](https://bind9.readthedocs.io/en/stable/manpages.html)

## 빠진 개념

- **부정 캐싱(NXDOMAIN·NODATA도 캐시됨)**: 노트는 있는 레코드의 옛 값이 남는 경우만 설명한다. 레코드를 새로 만들었는데도 한동안 NXDOMAIN이 나오는 이유에 답이 없어 10절 진단에서 막힌다.
  - 원문: "Like normal answers negative answers have a time to live (TTL)."
  - 출처: [RFC 2308 Negative Caching of DNS Queries](https://www.rfc-editor.org/rfc/rfc2308.txt)
- **CNAME의 제약과 이어지는 조회**: CNAME을 별칭이라고만 설명해, 별칭을 받은 뒤 대상 이름을 다시 조회한다는 점과 같은 이름에 다른 레코드를 함께 둘 수 없다는 점을 알 수 없다. NS 등이 있어야 하는 example.com 자체에 CNAME을 두기 어려운 이유도 여기서 나온다.
  - 원문: "If a CNAME RR is present at a node, no other data should be present;"
  - 출처: [RFC 1034 Domain Names - Concepts and Facilities](https://www.rfc-editor.org/rfc/rfc1034.txt)
- **글루 레코드**: NS 레코드는 네임서버의 이름을 가리킨다. example.com의 네임서버가 ns1.example.com이면 그 IP를 어떻게 아느냐는 순환 질문이 위임 설명에서 바로 이어진다.
  - 원문: "To fix this problem, a zone contains "glue" RRs which are not part of the authoritative data,"
  - 출처: [RFC 1034 Domain Names - Concepts and Facilities](https://www.rfc-editor.org/rfc/rfc1034.txt)

## 근거를 찾지 못한 곳

- 80행: 임의 텍스트 저장 — SPF 등 **소유권·인증** 용도
- 190행: 브라우저에 URL을 입력하면 DNS 조회가 가장 먼저 일어나고(unit12 참고)

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] 최종 답이 캐시에 없으면 반복적 질의를 하며, 캐시에 있는 가장 가까운 단계의 NS부터 묻고 아무것도 없을 때만 루트부터 시작한다. 3절 그림은 캐시가 비어 있는 경우라고 밝혔다 (https://www.rfc-editor.org/rfc/rfc1034.txt)
  - 원문: "The general strategy is to look for locally-available name server RRs, starting at SNAME, then the parent domain name of SNAME, the grandparent, and so on toward the root."
- [not_supported] dig 결과는 앱이 hosts 파일이나 브라우저·OS 캐시에서 얻은 값과 다를 수 있으므로, 그 값들을 확인한 뒤 TCP 연결·서버를 본다 (https://bind9.readthedocs.io/en/stable/manpages.html)
  - 원문: "Unless it is told to query a specific name server, dig tries each of the servers listed in /etc/resolv.conf."
- [not_supported] 보통은 hosts 파일이 먼저이고, 리눅스에서는 /etc/nsswitch.conf의 hosts 줄 순서가 우선순위를 정한다 (https://man7.org/linux/man-pages/man5/nsswitch.conf.5.html)
  - 원문: "The order of the services on the line determines the order in which those services will be queried"
- [supported] 큰 응답과 전체 존 전송(AXFR)은 TCP가 필요한 대표 사례이고, 일반 질의도 처음부터 TCP로 보낼 수 있다 (https://www.rfc-editor.org/rfc/rfc7766.txt)
  - 원문: "TCP MAY be used before sending any UDP queries."
- [overstated] 주로 클라이언트↔리졸버 구간에 쓰이며, 리졸버↔권한 네임서버 구간은 보통 평문으로 남는다 (https://www.rfc-editor.org/rfc/rfc7858.txt)
  - 원문: "This document focuses on securing stub-to-recursive traffic, as per the charter of the DPRIVE Working Group."
- [supported] NXDOMAIN과 타입 없음(NODATA) 응답도 캐시되며, 시간은 해당 존의 SOA 레코드가 정한다 (https://www.rfc-editor.org/rfc/rfc2308.txt)
  - 원문: "When the authoritative server creates this record its TTL is taken from the minimum of the SOA.MINIMUM field and SOA's TTL."
- [supported] CNAME을 만나면 대상 이름으로 조회를 이어 가고, CNAME이 있는 이름에는 다른 데이터를 함께 두지 않는 것이 원칙이다. 그래서 NS 등이 있어야 하는 example.com 자체에는 CNAME을 두기 어렵다 (https://www.rfc-editor.org/rfc/rfc1034.txt)
  - 원문: "If a CNAME RR is present at a node, no other data should be present;"
- [supported] 네임서버 이름이 위임받는 존 안에 있으면 상위가 IP를 함께 알려 주는 글루 레코드가 필요하다 (https://www.rfc-editor.org/rfc/rfc1034.txt)
  - 원문: "To fix this problem, a zone contains "glue" RRs which are not part of the authoritative data, and are address RRs for the servers."
