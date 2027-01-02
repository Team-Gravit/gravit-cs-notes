# 출처 기록: network/unit15

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `9f5e194d2e55`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 37 · 조건 빠짐 3 · 과장 2 · 근거 못 찾음 2 · 빠진 개념 2 · 그림 오류 0 · 흐름 2 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 표준 | [RFC 826: An Ethernet Address Resolution Protocol](https://www.rfc-editor.org/rfc/rfc826.txt) (1982 (STD 37)) | 3행, 29행, 36행, 42행, 44행, 46행, 62행 |
| 표준 | [RFC 2131: Dynamic Host Configuration Protocol](https://www.rfc-editor.org/rfc/rfc2131.txt) (1997) | 91행, 103행, 105행, 108행, 110행, 112행, 118행, 122행, 124행, 125행, 126행, 136행, 137행, 159행 |
| 표준 | [RFC 5227: IPv4 Address Conflict Detection](https://www.rfc-editor.org/rfc/rfc5227.txt) (2008) | 64행, 70행, 75행 |
| 표준 | [RFC 9568: Virtual Router Redundancy Protocol (VRRP) Version 3 for IPv4 and IPv6](https://www.rfc-editor.org/rfc/rfc9568.txt) (2024) | 66행 |
| 표준 | [RFC 4861: Neighbor Discovery for IP version 6](https://www.rfc-editor.org/rfc/rfc4861.txt) (2007) | 83행 |
| 표준 | [RFC 3927: Dynamic Configuration of IPv4 Link-Local Addresses](https://www.rfc-editor.org/rfc/rfc3927.txt) (2005) | 직접 근거 아님 |
| 표준 | [RFC 1812: Requirements for IP Version 4 Routers](https://www.rfc-editor.org/rfc/rfc1812.txt) (1995) | 14행, 23행 |
| 공식 | [IANA IEEE 802 Numbers](https://www.iana.org/assignments/ieee-802-numbers/ieee-802-numbers.xhtml) (2027-01-02 열람) | 48행, 160행 |
| 공식 | [arp(7) Linux manual page](https://man7.org/linux/man-pages/man7/arp.7.html) (2027-01-02 열람) | 62행 |
| 공식 | [Kea Administrator Reference Manual: The DHCPv4 Server](https://kea.readthedocs.io/en/stable/arm/dhcp4-srv.html) (stable) | 139행, 146행, 143행 |
| 공식 | [Cisco Catalyst 9300: Configuring Dynamic ARP Inspection](https://www.cisco.com/c/en/us/td/docs/switches/lan/catalyst9300/software/release/17-8/configuration_guide/sec/b_178_sec_9300_cg/configuring_dynamic_arp_inspection.html) (IOS XE 17.8.x) | 77행 |
| 공식 | [Kea High Availability hook](https://kea.readthedocs.io/en/stable/arm/hooks-ha.html) | 직접 근거 아님 (열지 못함) |

## 고칠 곳

- **62행 조건 빠짐**: 약 **15~45초** 동안 유효한 것으로 본다 (arp(7))
  - 15~45초는 최소 유효 시간이고, TCP ACK처럼 상위 계층에서 통신이 확인되면 연장되며, 낡은 항목은 다음 전송 전에 다시 확인한다고 덧붙인다.
  - 원문: "An entry's validity will be extended if it receives positive feedback from higher level protocols."
  - 출처: [arp(7) Linux manual page](https://man7.org/linux/man-pages/man7/arp.7.html)
- **75행 조건 빠짐**: 주소 사용 중단, 또는 10초 안에 다시 충돌하지 않으면 방어(Announcement 전송)
  - '최근 10초 안에 다른 충돌이 없었으면 Announcement를 한 번 보내 방어하고, 10초 안에 또 충돌하면 사용을 중단한다'로 순서를 바로잡고, 기본 라우터처럼 주소를 포기하면 안 되는 장비는 계속 방어할 수도 있다고 덧붙인다.
  - 원문: "it has not seen any other conflicting ARP packets within the last DEFEND_INTERVAL seconds"
  - 출처: [RFC 5227: IPv4 Address Conflict Detection](https://www.rfc-editor.org/rfc/rfc5227.txt)
- **118행 과장**: DHCP는 주소를 영구히 주지 않고 **임대 기간** 동안 빌려준다
  - '보통은(동적 할당) 임대 기간 동안 빌려준다'로 한정하고, RFC 2131에는 영구 할당 방식도 있음을 짧게 밝힌다.
  - 원문: "In "automatic allocation", DHCP assigns a permanent IP address to a client."
  - 출처: [RFC 2131: Dynamic Host Configuration Protocol](https://www.rfc-editor.org/rfc/rfc2131.txt)
- **146행 과장**: 서버가 직접 배정하므로 풀과 겹치지 않음
  - '서버가 예약 주소를 다른 클라이언트에 새로 주지 않음. 다만 이미 임대 중인 주소를 예약하면 충돌할 수 있음'처럼 고치고, 예약 주소가 풀 안에 있을 수도 있음(제품에 따라 다름)을 반영한다.
  - 원문: "reserving an address that is currently assigned to someone else is not recommended."
  - 출처: [Kea Administrator Reference Manual: The DHCPv4 Server](https://kea.readthedocs.io/en/stable/arm/dhcp4-srv.html)
- **159행 조건 빠짐**: 네트워크에 **접속(부팅)할 때**
  - 7절과 맞도록 '네트워크에 접속(부팅)할 때와 임대를 갱신할 때'로 고친다.
  - 원문: "sends (via unicast) a DHCPREQUEST message to the server to extend its lease."
  - 출처: [RFC 2131: Dynamic Host Configuration Protocol](https://www.rfc-editor.org/rfc/rfc2131.txt)

## 빠진 개념

- **DHCP 릴레이 에이전트**: 노트는 Discover가 브로드캐스트라고 하고 ARP 브로드캐스트는 라우터를 넘지 못한다고도 한다. 그러면 서버가 다른 서브넷에 있을 때 어떻게 주소를 받는지가 바로 이어지는 질문인데 답이 없다.
  - 원문: "BOOTP relay agents may pass the message on to DHCP servers not on the same physical subnet."
  - 출처: [RFC 2131: Dynamic Host Configuration Protocol](https://www.rfc-editor.org/rfc/rfc2131.txt)
- **DHCP 실패 시의 링크 로컬 주소(169.254.0.0/16)**: 8절은 새 클라이언트가 IP를 받지 못한다고만 끝낸다. 실제 장비에 169.254.x.x가 보이는 이유와, 그 주소로는 라우터를 넘을 수 없다는 점을 알아야 장애를 알아볼 수 있다.
  - 원문: "A router MUST NOT forward a packet with an IPv4 Link-Local source or destination address"
  - 출처: [RFC 3927: Dynamic Configuration of IPv4 Link-Local Addresses](https://www.rfc-editor.org/rfc/rfc3927.txt)

## 근거를 찾지 못한 곳

- 14행: NAT가 없으면 라우터를 거칠 때 **IP 주소는 그대로이고 MAC 주소만 홉마다 바뀐다**
- 139행: 두 서버가 **주소 풀을 나눠 맡게** 해서

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [overstated] 서버는 예약 주소를 다른 클라이언트에 새로 주지 않는다. 이미 임대 중인 주소를 예약하면 충돌할 수 있고, Kea처럼 풀 안의 주소도 예약할 수 있는 제품이 있다 (https://kea.readthedocs.io/en/stable/arm/dhcp4-srv.html)
  - 원문: "it is not sufficient for a candidate lease to simply not be in use by another DHCP client; it also must not be reserved for another client."
- [supported] 15~45초는 최소 유효 시간이다. TCP ACK 같은 상위 계층 확인이 있으면 연장되고, 낡은 항목은 다시 확인한다 (https://man7.org/linux/man-pages/man7/arp.7.html)
  - 원문: "An entry's validity will be extended if it receives positive feedback from higher level protocols."
- [supported] 최근 10초 안에 다른 충돌이 없었으면 Announcement를 한 번 보내 방어하고, 10초 안에 또 충돌하면 사용을 중단한다. 주소를 포기하면 안 되는 장비는 계속 방어할 수도 있다 (https://www.rfc-editor.org/rfc/rfc5227.txt)
  - 원문: "it has not seen any other conflicting ARP packets within the last DEFEND_INTERVAL seconds, then it MAY elect to attempt to defend its address by ... broadcasting one single ARP Announcement"
- [supported] 보통(동적 할당) 임대 기간 동안 빌려주며, 영구히 주는 자동 할당 방식도 있다 (https://www.rfc-editor.org/rfc/rfc2131.txt)
  - 원문: "In "automatic allocation", DHCP assigns a permanent IP address to a client."
- [supported] 접속(부팅)할 때와 임대를 갱신할 때 (https://www.rfc-editor.org/rfc/rfc2131.txt)
  - 원문: "At time T1 the client moves to RENEWING state and sends (via unicast) a DHCPREQUEST message"
- [supported] DHCP 릴레이 에이전트(호스트나 라우터)가 다른 서브넷의 서버와 메시지를 전달한다. giaddr에 릴레이 주소를 적고 서버는 그 주소로 응답하므로 서브넷마다 서버를 둘 필요가 없다 (https://www.rfc-editor.org/rfc/rfc2131.txt)
  - 원문: "the server sends any return messages to the 'DHCP server' port on the BOOTP relay agent whose address appears in 'giaddr'."
- [supported] 주소를 받지 못한 장비는 169.254.0.0/16 링크 로컬 주소를 스스로 정해 쓸 수 있고, 라우터는 이 주소의 패킷을 전달하지 않는다 (https://www.rfc-editor.org/rfc/rfc3927.txt)
  - 원문: "A router MUST NOT forward a packet with an IPv4 Link-Local source or destination address"
- [supported] ARP Announcement는 보낸 쪽 IP와 대상 IP에 알리는 주소를 담아 브로드캐스트하는 ARP 요청이다 (https://www.rfc-editor.org/rfc/rfc5227.txt)
  - 원문: "the term 'ARP Announcement' is used to refer to an ARP Request packet, broadcast on the local link, identical to the ARP Probe described above, except that both the sender and target IP address fields contain the IP address being announced."
