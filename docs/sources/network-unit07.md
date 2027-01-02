# 출처 기록: network/unit07

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `97b9dc44b9b0`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 54 · 조건 빠짐 4 · 과장 2 · 근거 못 찾음 1 · 빠진 개념 2 · 그림 오류 0 · 흐름 3 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 표준 | [RFC 791 Internet Protocol](https://www.rfc-editor.org/rfc/rfc791.txt) (1981-09, 현행 STD 5) | 13행, 12행, 34행, 35행, 85행, 118행, 122행, 123행, 124행, 128행 |
| 표준 | [RFC 1122 Requirements for Internet Hosts -- Communication Layers](https://www.rfc-editor.org/rfc/rfc1122.txt) (1989-10, STD 3) | 37행, 42행, 129행, 130행 |
| 표준 | [RFC 4632 Classless Inter-domain Routing (CIDR)](https://www.rfc-editor.org/rfc/rfc4632.txt) (2006-08, BCP 122) | 22행, 23행, 24행, 36행, 46행, 48행, 54행, 57행, 61행 |
| 표준 | [RFC 6890 Special-Purpose IP Address Registries](https://www.rfc-editor.org/rfc/rfc6890.txt) (2013-04, BCP 153) | 41행 |
| 표준 | [RFC 8200 IPv6 Specification](https://www.rfc-editor.org/rfc/rfc8200.txt) (2017-07, STD 86) | 85행, 90행, 135행 |
| 표준 | [RFC 4291 IPv6 Addressing Architecture](https://www.rfc-editor.org/rfc/rfc4291.txt) (2006-02) | 69행, 74행, 75행, 76행, 77행, 78행, 86행 |
| 표준 | [RFC 8504 IPv6 Node Requirements](https://www.rfc-editor.org/rfc/rfc8504.txt) (2019-01, BCP 220) | 92행, 149행 |
| 표준 | [RFC 4213 Basic Transition Mechanisms for IPv6 Hosts and Routers](https://www.rfc-editor.org/rfc/rfc4213.txt) (2005-10) | 104행, 105행 |
| 표준 | [RFC 6146 Stateful NAT64](https://www.rfc-editor.org/rfc/rfc6146.txt) (2011-04) | 106행 |
| 표준 | [RFC 7915 IP/ICMP Translation Algorithm](https://www.rfc-editor.org/rfc/rfc7915.txt) (2016-06, RFC 6145 대체) | 106행 |
| 표준 | [RFC 6180 Guidelines for Using IPv6 Transition Mechanisms during IPv6 Deployment](https://www.rfc-editor.org/rfc/rfc6180.txt) (2011-05, Informational) | 98행, 108행 |
| 표준 | [RFC 1191 Path MTU Discovery](https://www.rfc-editor.org/rfc/rfc1191.txt) (1990-11) | 141행, 145행, 146행, 147행 |
| 표준 | [RFC 2923 TCP Problems with Path MTU Discovery](https://www.rfc-editor.org/rfc/rfc2923.txt) (2000-09, Informational) | 153행 |
| 표준 | [RFC 4821 Packetization Layer Path MTU Discovery](https://www.rfc-editor.org/rfc/rfc4821.txt) (2007-03) | 153행 |
| 표준 | [RFC 8900 IP Fragmentation Considered Fragile](https://www.rfc-editor.org/rfc/rfc8900.txt) (2020-09, BCP 230) | 87행, 114행, 131행 |
| 표준 | [RFC 894 IP over Ethernet](https://www.rfc-editor.org/rfc/rfc894.txt) (1984-04, STD 41) | 114행 |
| 표준 | [RFC 9724 Randomized and Changing MAC Addresses](https://www.rfc-editor.org/rfc/rfc9724.txt) (Informational) | 16행 |
| 표준 | [RFC 3927 Dynamic Configuration of IPv4 Link-Local Addresses](https://www.rfc-editor.org/rfc/rfc3927.txt) (2005-05) | 88행 |
| 공식 | [IANA IPv4 Special-Purpose Address Registry](https://www.iana.org/assignments/iana-ipv4-special-registry/iana-ipv4-special-registry.xhtml) (현행 레지스트리) | 38행, 41행 |
| 공식 | [NRO: Free Pool of IPv4 Address Space Depleted](https://www.nro.net/ipv4-free-pool-depleted/) (2011-02-03) | 69행 |

## 고칠 곳

- **13행 과장**: 상위 계층 데이터를 **패킷** 단위로 나눠 보낸다
  - 기본 동작은 상위 계층 데이터에 IP 헤더를 붙여 패킷으로 보내는 것이고, 나누는 것은 MTU를 넘을 때(7절)라고 고친다.
  - 원문: "The internet module prepares a datagram header and attaches the data to it."
  - 출처: [RFC 791 Internet Protocol](https://www.rfc-editor.org/rfc/rfc791.txt)
- **16행 조건 빠짐**: MAC 주소는 제조 시 정해져 위치 정보가 없다
  - MAC 주소는 보통 제조사가 할당하지만 운영체제가 무작위 값으로 바꿔 쓰기도 한다고 조건을 달고, 어느 쪽이든 네트워크 위치 정보는 없다고 쓴다.
  - 원문: "By default, most modern OSes (especially mobile ones) do implement some MAC address randomization policies."
  - 출처: [RFC 9724 Randomized and Changing MAC Addresses](https://www.rfc-editor.org/rfc/rfc9724.txt)
- **24행 과장**: 라우터는 네트워크 부분만 보고 경로를 정한다
  - 라우터는 목적지 주소를 라우팅 테이블의 프리픽스와 비교해 가장 길게 일치하는 경로를 고른다(unit08 참고)고 고친다. /32 호스트 경로처럼 주소 전체가 비교되는 경우도 있다.
  - 원문: "Forwarding in the Internet is done on a longest-match basis."
  - 출처: [RFC 4632 Classless Inter-domain Routing (CIDR)](https://www.rfc-editor.org/rfc/rfc4632.txt)
- **88행 조건 빠짐**: | **주소 설정** | 수동 또는 DHCP | SLAAC(자동 구성)과 DHCPv6 |
  - IPv4 칸을 '주로 수동 또는 DHCP'로 바꿔, DHCP가 없을 때 169.254/16 주소를 스스로 잡는 경우를 배제하지 않게 한다.
  - 원문: "a host may automatically configure an interface with an IPv4 address in the 169.254/16 prefix"
  - 출처: [RFC 3927 Dynamic Configuration of IPv4 Link-Local Addresses](https://www.rfc-editor.org/rfc/rfc3927.txt)
- **106행 조건 빠짐**: 번역 장비가 상태를 들고 있어야 한다
  - 여러 클라이언트가 IPv4 주소를 나눠 쓰는 상태 유지형 NAT64의 한계임을 밝힌다. 변환 방식 전체로는 상태를 두지 않는 모드도 있다.
  - 원문: "In the stateless mode, an IP/ICMP translator will convert IPv4 addresses to IPv6 and vice versa"
  - 출처: [RFC 7915 IP/ICMP Translation Algorithm](https://www.rfc-editor.org/rfc/rfc7915.txt)
- **114행 조건 빠짐**: IP 패킷이 다음 링크의 MTU보다 크면 IPv4는 패킷을 쪼개서 보낸다
  - DF 비트가 0일 때만 쪼개고, 1이면 버린다(8절)는 조건을 붙인다.
  - 원문: "An IPv4 packet whose DF bit is set to 0 may be fragmented by the source node or by a downstream router."
  - 출처: [RFC 8900 IP Fragmentation Considered Fragile](https://www.rfc-editor.org/rfc/rfc8900.txt)

## 빠진 개념

- **TTL(IPv6는 Hop Limit)**: 라우터가 패킷을 차례로 넘긴다고 설명하면 경로가 꼬였을 때 패킷이 끝없이 도는지가 바로 궁금해진다. IP 헤더의 핵심 필드이고, TTL이 홉마다 바뀌어 IPv4 체크섬을 다시 계산한다는 점이 IPv6에서 체크섬을 뺀 이유와도 이어진다.
  - 원문: "If the time to live reaches zero before the internet datagram reaches its destination, the internet datagram is destroyed."
  - 출처: [RFC 791 Internet Protocol](https://www.rfc-editor.org/rfc/rfc791.txt)
- **IP의 비연결·비신뢰 전달(최선형)**: 7절에서 'IP는 재전송하지 않는다'가 갑자기 나온다. IP가 패킷을 서로 독립적으로 다루고 도착·순서를 보장하지 않는다는 성질을 1절에서 말해야 경로가 조각마다 다를 수 있는 이유와 TCP가 필요한 이유가 이어진다.
  - 원문: "The internet protocol treats each internet datagram as an independent entity unrelated to any other internet datagram."
  - 출처: [RFC 791 Internet Protocol](https://www.rfc-editor.org/rfc/rfc791.txt)

## 근거를 찾지 못한 곳

- 98행: 그래서 IPv6로의 이행은 급하게 일어나지 않았고

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] 상위 계층 데이터에 IP 헤더를 붙여 패킷으로 보내고, MTU를 넘으면 나눈다 (https://www.rfc-editor.org/rfc/rfc791.txt)
  - 원문: "The internet module prepares a datagram header and attaches the data to it. / datagrams may need to traverse a network whose maximum packet size is smaller than the size of the datagram."
- [not_supported] 보통 제조사가 할당하지만 운영체제가 무작위 값으로 바꿔 쓰기도 하며, 어느 쪽이든 네트워크 위치 정보는 없다 (https://www.rfc-editor.org/rfc/rfc9724.txt)
  - 원문: "A universally administered address is uniquely assigned to a device by its manufacturer. / By default, most modern OSes (especially mobile ones) do implement some MAC address randomization policies."
- [supported] 라우터는 라우팅 테이블의 프리픽스 중 가장 길게 일치하는 경로를 고른다. /32처럼 주소 전체가 비교되기도 한다 (https://www.rfc-editor.org/rfc/rfc4632.txt)
  - 원문: "Forwarding in the Internet is done on a longest-match basis."
- [supported] 주로 수동 또는 DHCP이며, DHCP 서버가 없으면 169.254/16 주소를 스스로 잡을 수 있다 (https://www.rfc-editor.org/rfc/rfc3927.txt)
  - 원문: "a host may automatically configure an interface with an IPv4 address within the 169.254/16 prefix"
- [supported] IPv4 주소를 나눠 쓰는 상태 유지형은 번역 장비가 상태를 들고 있어야 한다 (https://www.rfc-editor.org/rfc/rfc7915.txt)
  - 원문: "One or more public IPv4 addresses assigned to a NAT64 translator are shared among several IPv6-only clients. / In order to be able to perform IPv6-IPv4 translation, NAT64 requires state." (문서에서 글자로 확인하지 못함)
- [supported] DF 비트가 0이면 쪼개서 보내고 1이면 버린다 (단편화 그림에도 DF=0 표기) (https://www.rfc-editor.org/rfc/rfc8900.txt)
  - 원문: "If internet datagram marked don't fragment cannot be delivered to its destination without fragmenting it, it is to be discarded instead." (문서에서 글자로 확인하지 못함)
- [overstated] NAT·CIDR은 이행이 급하게 일어나지 않은 이유 중 하나다 (처방 2: 인과를 직접 확인하지 못해 표현을 낮춤)
  - 원문: "except, perhaps, by delaying the urgency of developing such a solution." (문서에서 글자로 확인하지 못함)
- [supported] IP는 패킷을 서로 독립적으로 다루며 신뢰성 있는 전달을 제공하지 않고 재전송이 없다 (https://www.rfc-editor.org/rfc/rfc791.txt)
  - 원문: "The internet protocol treats each internet datagram as an independent entity unrelated to any other internet datagram. / The internet protocol does not provide a reliable communication facility. / There are no retransmissions."
- [supported] TTL은 라우터를 지날 때마다 줄고 0이 되면 패킷을 버린다. IPv4는 TTL이 바뀌면 헤더 체크섬을 다시 계산한다 (https://www.rfc-editor.org/rfc/rfc791.txt)
  - 원문: "If the time to live reaches zero before the internet datagram reaches its destination, the internet datagram is destroyed. / The internet header checksum is recomputed if the internet header is changed." (문서에서 글자로 확인하지 못함)
- [supported] IPv6의 Hop Limit은 전달하는 노드마다 1씩 줄고 0이 되면 패킷을 버린다 (https://www.rfc-editor.org/rfc/rfc8200.txt)
  - 원문: "Decremented by 1 by each node that forwards the packet. / When forwarding, the packet is discarded if Hop Limit was zero when received or is decremented to zero."
- [supported] CIDR은 라우팅 테이블 증가를 늦추는 목적도 있다 (https://www.rfc-editor.org/rfc/rfc4632.txt)
  - 원문: "by providing a mechanism to slow the growth of global routing tables"
