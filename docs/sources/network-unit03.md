# 출처 기록: network/unit03

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `0c86b90dd075`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 40 · 옛 정보 1 · 조건 빠짐 2 · 과장 2 · 근거 못 찾음 11 · 빠진 개념 0 · 그림 오류 0 · 흐름 5 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 표준 | [RFC 1122 Requirements for Internet Hosts - Communication Layers](https://www.rfc-editor.org/rfc/rfc1122.txt) (1989-10) | 14행, 54행, 55행, 56행, 57행, 65행, 69행, 75행, 76행, 88행 |
| 표준 | [RFC 791 Internet Protocol](https://www.rfc-editor.org/rfc/rfc791.txt) (1981-09) | 15행, 93행, 97행, 140행 |
| 표준 | [RFC 792 Internet Control Message Protocol](https://www.rfc-editor.org/rfc/rfc792.txt) (1981-09) | 46행 |
| 표준 | [RFC 894 IP Datagrams over Ethernet Networks](https://www.rfc-editor.org/rfc/rfc894.txt) (1984-04) | 135행 |
| 표준 | [RFC 6691 TCP Options and Maximum Segment Size (MSS)](https://www.rfc-editor.org/info/rfc6691) (2012-07) | 136행 |
| 표준 | [RFC 9293 Transmission Control Protocol (TCP)](https://www.rfc-editor.org/rfc/rfc9293.html) (2022-08) | 39행, 84행, 94행, 97행, 138행 |
| 표준 | [RFC 8200 Internet Protocol, Version 6](https://www.rfc-editor.org/rfc/rfc8200.txt) (2017-07) | 140행 |
| 표준 | [RFC 1191 Path MTU Discovery](https://www.rfc-editor.org/rfc/rfc1191.txt) (1990-11) | 142행 |
| 표준 | [RFC 1812 Requirements for IP Version 4 Routers](https://www.rfc-editor.org/rfc/rfc1812.txt) (1995-06) | 42행, 77행, 108행, 118행, 119행, 140행 |
| 표준 | [RFC 2453 RIP Version 2](https://www.rfc-editor.org/rfc/rfc2453.txt) (1998-11) | 40행 |
| 표준 | [RFC 768 User Datagram Protocol](https://www.rfc-editor.org/rfc/rfc768.txt) (1980-08) | 16행 |
| 표준 | [RFC 9112 HTTP/1.1](https://www.rfc-editor.org/rfc/rfc9112.txt) (2022-06) | 95행, 102행, 163행 |
| 표준 | [RFC 8446 TLS 1.3](https://www.rfc-editor.org/rfc/rfc8446.txt) (2018-08) | 44행, 125행 |
| 표준 | [RFC 3022 Traditional IP Network Address Translator](https://www.rfc-editor.org/rfc/rfc3022.txt) (2001-01) | 108행 |
| 표준 | [RFC 7541 HPACK](https://www.rfc-editor.org/rfc/rfc7541.txt) (2015-05) | 164행 |
| 표준 | [ITU-T X.200 (07/94) OSI Basic Reference Model](https://www.itu.int/rec/T-REC-X.200-199407-I/en) (1994-07, in force) | 36행, 37행, 38행, 41행, 66행 (열지 못함) |
| 공식 | [Linux UAPI if_ether.h](https://raw.githubusercontent.com/torvalds/linux/master/include/uapi/linux/if_ether.h) (master) | 92행, 158행 |
| 공식 | [How Elastic Load Balancing works](https://docs.aws.amazon.com/elasticloadbalancing/latest/userguide/how-elastic-load-balancing-works.html) (latest) | 120행, 121행, 125행 |

## 고칠 곳

- **40행 조건 빠짐**: 경로 설정, 주소 지정, 패킷 전달 | IP, ICMP, RIP
  - RIP은 라우팅 기능 때문에 3계층 예시로 들지만 실제 메시지는 UDP 520번으로 오간다고 한마디 덧붙이거나, 예시에서 RIP을 뺀다.
  - 원문: "RIP is a UDP-based protocol."
  - 출처: [RFC 2453 RIP Version 2](https://www.rfc-editor.org/rfc/rfc2453.txt)
- **69행 과장**: 응용 하나로 통합, 물리·데이터링크도 링크 하나로 통합
  - RFC 1122는 응용 계층이 OSI의 상위 두 계층(표현·응용) 기능을 합친 것이라고 쓰고, RFC 1812는 링크 계층을 물리 계층 위로 설명하므로, 두 모델이 정확히 일대일로 합쳐지는 것이 아니라 대략적인 대응이라고 적는다.
  - 원문: "The application layer of the Internet suite essentially combines the functions of the top two layers"
  - 출처: [RFC 1122 Requirements for Internet Hosts - Communication Layers](https://www.rfc-editor.org/rfc/rfc1122.txt)
- **84행 과장**: 각 계층은 자기 헤더만 읽고, 윗 계층에서 받은 내용은
  - "원칙적으로"를 붙이고, TCP 체크섬이 IP 주소가 든 의사 헤더까지 계산에 넣는 것처럼 실제로는 계층 경계를 넘는 예외가 있다고 덧붙인다.
  - 원문: "conceptually prefixed to the TCP header."
  - 출처: [RFC 9293 Transmission Control Protocol (TCP)](https://www.rfc-editor.org/rfc/rfc9293.html)
- **138행 옛 정보**: (RFC 6691, 옵션 제외)
  - 계산은 맞으므로 출처만 현재 표준인 RFC 9293으로 바꾼다.
  - 원문: "Obsoletes: 793, 879, 2873, 6093, 6429, 6528, 6691"
  - 출처: [RFC 9293 Transmission Control Protocol (TCP)](https://www.rfc-editor.org/rfc/rfc9293.html)
- **140행 조건 빠짐**: **MTU보다 큰 IP 패킷은** 조각으로 나뉘어(단편화, fragmentation) 가고
  - IPv4에서 DF(조각내지 말라는 표시)가 없을 때의 동작이라고 한정하고, DF가 켜진 IPv4 패킷이나 IPv6 패킷은 중간 라우터가 나누지 않고 버린 뒤 ICMP로 알린다고 덧붙인다.
  - 원문: "unlike IPv4, fragmentation in IPv6 is performed only by source nodes, not by routers along a packet's delivery path"
  - 출처: [RFC 8200 Internet Protocol, Version 6](https://www.rfc-editor.org/rfc/rfc8200.txt)

## 빠진 개념

- 없음

## 근거를 찾지 못한 곳

- 36행: 사용자와 직접 상호작용, 네트워크 서비스 제공 | HTTP, FTP, SMTP, DNS
- 37행: 데이터 형식 변환, 암호화/복호화, 압축 | JPEG, ASCII, TLS/SSL
- 38행: 통신 세션 관리, 연결 설정/유지/종료 | NetBIOS, RPC
- 41행: 프레임 전달, 오류 검출/수정, MAC 주소 관리 | Ethernet, PPP, Wi-Fi
- 44행: 7계층 어디에 속하는지 공식 답이 없다
- 66행: **개발 주체** | ISO | DARPA
- 76행: 5계층 교재는 링크 계층을 물리·데이터링크로 나눠 가르칠 뿐이다
- 77행: 스위치는 2계층(MAC), 라우터는 3계층(IP)이다
- 118행: MAC 주소를 보고 내보낼 포트를 고른다. IP 이후는 열지 않는다
- 121행: 경로·헤더를 보고 요청 내용별로 분기한다 (unit22 참고)
- 125행: L4는 암호문을 그대로 넘기므로 이 과정이 없다

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] IPv4에서 DF가 없을 때만 조각난다. DF가 켜진 IPv4 패킷과 IPv6 패킷은 중간 라우터가 나누지 않고 버린 뒤 ICMP로 알린다 (https://www.rfc-editor.org/rfc/rfc8200.txt , https://www.rfc-editor.org/rfc/rfc1191.txt (처방이 제시한 출처, 이번 작업에서 다시 열지 않음))
  - 원문: "RFC 8200: "fragmentation in IPv6 is performed only by source nodes, not by routers along a packet's delivery path" / RFC 791: "ELSE IF DF = 1 THEN discard the datagram" / RFC 1191: "that router will discard them and return ICMP Destination Unreachable messages"" (문서에서 글자로 확인하지 못함)
- [supported] RIP은 라우팅 기능 때문에 3계층 예시로 들지만 메시지는 UDP 520번 포트로 오간다 (https://www.rfc-editor.org/rfc/rfc2453.txt)
  - 원문: ""RIP is a UDP-based protocol." / "sends and receives datagrams on UDP port number 520""
- [supported] 대략적인 대응이다. RFC 1122의 응용 계층은 OSI 상위 두 계층(응용·표현) 기능을 합친 것에 가깝고, RFC 1812의 링크 계층은 물리 계층 위, 인터넷 계층 아래다 (https://www.rfc-editor.org/rfc/rfc1812.txt (확인함), https://www.rfc-editor.org/rfc/rfc1122.txt (처방의 인용))
  - 원문: "RFC 1122: "The application layer of the Internet suite essentially combines the functions of the top two layers" / RFC 1812: "This layer contains everything below the Internet Layer and above the Physical Layer""
- [supported] 원칙적으로 자기 헤더만 읽는다. TCP 체크섬은 IP 주소가 든 의사 헤더까지 계산한다 (https://www.rfc-editor.org/rfc/rfc9293.html (처방이 제시한 출처))
  - 원문: ""The checksum also covers a pseudo-header (Figure 2) conceptually prefixed to the TCP header.""
- [supported] RFC 9293 (RFC 6691을 대체) (https://www.rfc-editor.org/rfc/rfc9293.html (처방이 제시한 출처))
  - 원문: ""Obsoletes: 793, 879, 2873, 6093, 6429, 6528, 6691" / "The MSS value to be sent in an MSS Option should be equal to the effective MTU minus the fixed IP and TCP headers.""
- [supported] 같은 계층끼리의 약속은 프로토콜, 위아래 계층 사이의 약속은 인터페이스로 나눠 설명 (처방 4번(흐름) 지적. 외부 출처 없음)
  - 원문: ""Peers at the same layer communicate via protocols."" (문서에서 글자로 확인하지 못함)
- [supported] RIP 메시지는 UDP 520번 포트를 쓴다 (https://www.rfc-editor.org/rfc/rfc2453.txt)
  - 원문: ""sends and receives datagrams on UDP port number 520""
- [supported] RFC 1812는 링크 계층을 인터넷 계층 아래, 물리 계층 위의 모든 것으로 정의한다 (https://www.rfc-editor.org/rfc/rfc1812.txt)
  - 원문: ""This layer contains everything below the Internet Layer and above the Physical Layer""
- [supported] DF가 켜진 IPv4 패킷이나 IPv6 패킷이 MTU가 작은 링크를 만나면 중간 라우터가 버리고 ICMP로 알린다 (https://www.rfc-editor.org/rfc/rfc1191.txt , https://www.rfc-editor.org/rfc/rfc8200.txt (처방이 제시한 출처))
  - 원문: "RFC 1191: "that router will discard them and return ICMP Destination Unreachable messages" / RFC 4443: "A Packet Too Big MUST be sent by a router in response to a packet that it cannot forward"" (문서에서 글자로 확인하지 못함)
- [supported] TCP 체크섬 계산에는 IP 주소가 든 의사 헤더가 포함된다 (https://www.rfc-editor.org/rfc/rfc9293.html (처방이 제시한 출처))
  - 원문: ""The checksum also covers a pseudo-header (Figure 2) conceptually prefixed to the TCP header.""
