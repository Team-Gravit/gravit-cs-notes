# 출처 기록: network/unit04

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `f475f8444257`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 34 · 조건 빠짐 7 · 과장 3 · 근거 못 찾음 2 · 빠진 개념 0 · 그림 오류 1 · 흐름 4 · 인용 불일치 1

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 표준 | [Requirements for Internet Hosts -- Communication Layers](https://www.rfc-editor.org/rfc/rfc1122.txt) (1989-10) | 17행, 19행, 14행, 107행 |
| 표준 | [Transmission Control Protocol (TCP)](https://www.rfc-editor.org/rfc/rfc9293.txt) (2022-08) | 12행, 29행, 36행, 40행, 52행, 85행, 106행, 137행 |
| 표준 | [User Datagram Protocol](https://www.rfc-editor.org/rfc/rfc768.txt) (1980-08) | 40행, 86행, 135행 |
| 표준 | [Internet Protocol](https://www.rfc-editor.org/rfc/rfc791.txt) (1981-09) | 13행, 37행, 51행, 73행, 105행 |
| 표준 | [Internet Protocol, Version 6 (IPv6) Specification](https://www.rfc-editor.org/rfc/rfc8200.txt) (2017-07) | 86행, 107행, 132행 |
| 표준 | [Requirements for IP Version 4 Routers](https://www.rfc-editor.org/rfc/rfc1812.txt) (1995-06) | 29행, 61행, 73행, 105행 |
| 표준 | [Advice for Internet Subnetwork Designers](https://www.rfc-editor.org/rfc/rfc3819.txt) (2004-07 (BCP 89)) | 38행, 104행, 110행 |
| 표준 | [A Standard for the Transmission of IP Datagrams over Ethernet Networks](https://www.rfc-editor.org/rfc/rfc894.txt) (1984-04) | 55행 |
| 표준 | [Host Extensions for IP Multicasting](https://www.rfc-editor.org/rfc/rfc1112.txt) (1989-08) | 50행 |
| 표준 | [Traditional IP Network Address Translator](https://www.rfc-editor.org/rfc/rfc3022.txt) (2001-01) | 73행, 110행 |
| 표준 | [HTTP/3](https://www.rfc-editor.org/rfc/rfc9114.txt) (2022-06) | 121행 |
| 표준 | [IP Encapsulating Security Payload (ESP)](https://www.rfc-editor.org/rfc/rfc4303.txt) (2005-12) | 122행, 124행 |
| 표준 | [POSIX.1-2024 recv()](https://pubs.opengroup.org/onlinepubs/9799919799/functions/recv.html) (Issue 8) | 85행, 86행, 96행 |
| 공식 | [Assigned Internet Protocol Numbers](https://www.iana.org/assignments/protocol-numbers/protocol-numbers.xhtml) (현행 레지스트리) | 51행, 55행 |

## 고칠 곳

- **17행 조건 빠짐**: 데이터그램은 **비연결 전송**(UDP)의 단위다.
  - 데이터그램은 UDP의 단위 이름이지만 표준 문서에서는 IP의 전송 단위도 'IP 데이터그램'이라 부른다고 한 문장 덧붙인다.
  - 원문: "An IP datagram is the unit of end-to-end transmission in the IP protocol."
  - 출처: [Requirements for Internet Hosts -- Communication Layers](https://www.rfc-editor.org/rfc/rfc1122.txt)
- **29행 과장**: 각 계층은 자기 헤더만 읽고 그 뒤는 내용을 모르는 바이트 덩어리로 다룬다.
  - '원칙적으로' 자기 헤더만 본다고 하고, TCP·UDP 체크섬은 IP 주소를 포함한 의사 헤더를 쓰는 예외임을 6절과 이어 준다.
  - 원문: "The checksum also covers a pseudo-header (Figure 2) conceptually prefixed to the TCP header."
  - 출처: [Transmission Control Protocol (TCP)](https://www.rfc-editor.org/rfc/rfc9293.txt)
- **50행 조건 빠짐**: 내 주소가 아니거나 FCS가 틀리면 버린다
  - 목적지 MAC이 내 주소, 브로드캐스트, 수신 중인 멀티캐스트 중 어느 것도 아니면 버린다고 고친다.
  - 원문: "To support the reception of multicast IP datagrams, an Ethernet module must be able to receive packets"
  - 출처: [Host Extensions for IP Multicasting](https://www.rfc-editor.org/rfc/rfc1112.txt)
- **52행 조건 빠짐**: 포트로 어느 프로세스(소켓)에 줄지 정한다
  - TCP는 목적지 포트만이 아니라 양쪽 IP·포트의 쌍으로 연결(소켓)을 고른다는 조건을 짧게 덧붙이고 unit10을 참조한다.
  - 원문: "A connection is defined by a pair of sockets." (문서에서 글자로 확인하지 못함)
  - 출처: [Transmission Control Protocol (TCP)](https://www.rfc-editor.org/rfc/rfc9293.txt)
- **86행 조건 빠짐**: 데이터그램이 링크 MTU보다 크면 IP 계층에서 조각나
  - 조각날 수 있다고 낮추고, IPv4에서 DF가 켜졌거나 IPv6의 중간 라우터라면 조각내지 않고 버린다는 조건을 붙인다.
  - 원문: "unlike IPv4, fragmentation in IPv6 is performed only by source nodes, not by routers along a packet's delivery path"
  - 출처: [Internet Protocol, Version 6 (IPv6) Specification](https://www.rfc-editor.org/rfc/rfc8200.txt)
- **107행 조건 빠짐**: TCP와 같은 범위. IPv4는 선택, IPv6는 필수
  - IPv6는 '기본적으로 필수(UDP 터널 프로토콜은 예외 가능)'로 고친다.
  - 원문: "As an exception to the default behavior, protocols that use UDP as a tunnel encapsulation may enable zero-checksum mode"
  - 출처: [Internet Protocol, Version 6 (IPv6) Specification](https://www.rfc-editor.org/rfc/rfc8200.txt)
- **110행 조건 빠짐**: 라우터는 이 값을 다시 계산하지 않는다.
  - NAT를 하는 라우터는 주소·포트를 바꾸면서 TCP·UDP 체크섬도 고친다는 예외를 붙인다.
  - 원문: "For TCP ([TCP]) and UDP ([UDP]) sessions, modifications must include update of checksum in the TCP/UDP headers."
  - 출처: [Traditional IP Network Address Translator](https://www.rfc-editor.org/rfc/rfc3022.txt)
- **121행 조건 빠짐**: TLS는 TCP 위, HTTP 아래에서 HTTP 메시지를 암호화한 데이터로 감싼다
  - HTTP/1.1과 HTTP/2 기준임을 밝히고, HTTP/3은 UDP 위 QUIC이 TLS 1.3을 포함한다고 덧붙이며 unit18을 참조한다.
  - 원문: "QUIC also incorporates TLS 1.3 ([TLS]) at the transport layer"
  - 출처: [HTTP/3](https://www.rfc-editor.org/rfc/rfc9114.txt)
- **132행 과장**: 다른 계층 구현이 바뀌어도 영향이 없다
  - '영향이 작다'로 낮추고, IPv4를 IPv6로 바꾸면 의사 헤더 때문에 TCP·UDP 체크섬 계산도 바뀐다는 예를 든다.
  - 원문: "must be modified for use over IPv6, to include the 128-bit IPv6 addresses instead of 32-bit IPv4 addresses."
  - 출처: [Internet Protocol, Version 6 (IPv6) Specification](https://www.rfc-editor.org/rfc/rfc8200.txt)
- **135행 과장**: 계층 단위로 기능을 추가·교체할 수 있다(이더넷 → Wi-Fi, TCP → UDP)
  - TCP → UDP는 순서·신뢰성·메시지 경계가 달라져 애플리케이션도 바뀌어야 하므로 예에서 빼고 이더넷 → Wi-Fi만 남긴다.
  - 원문: "Applications requiring ordered reliable delivery of streams of data should use the Transmission Control Protocol (TCP) [2]."
  - 출처: [User Datagram Protocol](https://www.rfc-editor.org/rfc/rfc768.txt)
- **그림 network/unit04/hop-rewrite.png**: ②구간의 'IP · TCP · 데이터 / 그대로'와 '프레임만 새로 씌운다', '홉마다 바뀌는 것은 프레임 헤더다'가 본문의 TTL 감소·체크섬 재계산과 어긋난다. 'IP 주소·TCP·데이터는 그대로, IP 헤더의 TTL·체크섬은 갱신'으로 바꿔야 한다.

## 빠진 개념

- 없음

## 근거를 찾지 못한 곳

- 38행: 이더넷 헤더 14B + FCS 4B       | **95B**
- 104행: 그 프레임을 버린다. 이더넷은 재전송하지 않는다

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] UDP 단위 설명은 두고, 표준 문서는 IP의 전송 단위도 'IP 데이터그램'이라 부른다고 덧붙임 (https://www.rfc-editor.org/rfc/rfc1122.txt (처방의 인용, 직접 열지 않음))
  - 원문: "An IP datagram is the unit of end-to-end transmission in the IP protocol."
- [supported] 원칙적으로 자기 헤더만 읽으며 TCP·UDP 체크섬은 의사 헤더를 쓰는 예외 (https://www.rfc-editor.org/rfc/rfc9293.txt)
  - 원문: "The checksum also covers a pseudo-header (Figure 2) conceptually prefixed to the TCP header."
- [supported] 내 MAC·브로드캐스트·수신 중인 멀티캐스트가 아니거나 FCS가 틀리면 버린다 (https://www.rfc-editor.org/rfc/rfc1112.txt (멀티캐스트 부분 확인))
  - 원문: "Discards or passes to Network Management all frames not addressed to the receiving station." (문서에서 글자로 확인하지 못함)
- [supported] 단편화될 수 있으며, IPv4에서 DF가 켜졌거나 IPv6 중간 라우터라면 조각내지 않고 버린다 (https://www.rfc-editor.org/rfc/rfc8200.txt (IPv6 확인), https://www.rfc-editor.org/rfc/rfc791.txt (DF, 직접 열지 않음))
  - 원문: "fragmentation in IPv6 is performed only by source nodes, not by routers along a packet's delivery path"
- [supported] 다시 계산하지 않되, NAT를 하는 라우터는 주소·포트를 바꾸며 체크섬도 고친다 (https://www.rfc-editor.org/rfc/rfc3022.txt)
  - 원문: "For TCP ([TCP]) and UDP ([UDP]) sessions, modifications must include update of checksum in the TCP/UDP headers."
- [supported] HTTP/1.1·HTTP/2 기준이며, HTTP/3은 UDP 위 QUIC이 TLS 1.3을 포함한다 (https://www.rfc-editor.org/rfc/rfc9114.txt)
  - 원문: "QUIC also incorporates TLS 1.3 ([TLS]) at the transport layer"
- [supported] 영향이 작다. IPv4를 IPv6로 바꾸면 TCP·UDP 체크섬 계산도 바뀐다 (https://www.rfc-editor.org/rfc/rfc8200.txt)
  - 원문: "must be modified for use over IPv6, to include the 128-bit IPv6 addresses instead of 32-bit IPv4 addresses."
- [supported] 설명을 유지하고, TCP 연결은 양쪽 IP·포트 쌍으로 구분한다고 덧붙임 (https://www.rfc-editor.org/rfc/rfc9293.txt (원문 'A connection is defined by a pair of sockets' 확인))
  - 원문: "A connection is defined by a pair of sockets." (문서에서 글자로 확인하지 못함)
- [supported] IPv6에서 기본적으로 필수이며 UDP 터널 프로토콜은 예외 가능 (https://www.rfc-editor.org/rfc/rfc8200.txt)
  - 원문: "the default behavior when UDP packets are originated by an IPv6 node is that the UDP checksum is not optional."
- [supported] 의사 헤더는 IP 주소·프로토콜 번호 등을 체크섬 계산에만 넣는 것이며, 잘못 배달된 세그먼트를 걸러 낸다 (https://www.rfc-editor.org/rfc/rfc9293.txt)
  - 원문: "Including the pseudo-header in the checksum gives the TCP connection protection against misrouted segments."
- [supported] TCP는 큰 데이터를 세그먼트로 나누며 MSS는 MTU의 영향을 받는다 (unit03 참조) (https://www.rfc-editor.org/rfc/rfc9293.txt)
  - 원문: "The MSS value to be sent in an MSS Option should be equal to the effective MTU minus the fixed IP and TCP headers."
- [supported] 다음 홉의 MAC은 IPv4에서 ARP로 알아낸다 (unit15 참조) (https://www.rfc-editor.org/rfc/rfc1812.txt (처방의 출처, 직접 열지 않음))
  - 원문: "to convert the <protocol type, target protocol address> pair to a 48.bit Ethernet address." (문서에서 글자로 확인하지 못함)
