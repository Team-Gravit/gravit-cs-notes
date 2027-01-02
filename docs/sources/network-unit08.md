# 출처 기록: network/unit08

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `ffd03e0a028b`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 40 · 조건 빠짐 6 · 과장 2 · 근거 못 찾음 2 · 빠진 개념 2 · 그림 오류 1 · 흐름 4 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 표준 | [RFC 4632: Classless Inter-domain Routing (CIDR)](https://www.rfc-editor.org/rfc/rfc4632.txt) (2006, BCP 122) | 162행, 47행, 114행, 120행, 159행, 164행 |
| 표준 | [RFC 1812: Requirements for IP Version 4 Routers](https://www.rfc-editor.org/rfc/rfc1812.txt) (1995) | 18행, 118행, 119행 |
| 표준 | [RFC 2644: Changing the Default for Directed Broadcasts in Routers](https://www.rfc-editor.org/rfc/rfc2644.txt) (1999, BCP 34) | 직접 근거 아님 |
| 표준 | [RFC 3021: Using 31-Bit Prefixes on IPv4 Point-to-Point Links](https://www.rfc-editor.org/rfc/rfc3021.txt) (2000) | 68행 |
| 표준 | [RFC 2453: RIP Version 2](https://www.rfc-editor.org/rfc/rfc2453.txt) (1998, STD 56) | 141행, 140행, 144행, 146행 |
| 표준 | [RFC 2328: OSPF Version 2](https://www.rfc-editor.org/rfc/rfc2328.txt) (1998, STD 54) | 141행, 140행, 144행 |
| 표준 | [RFC 4271: A Border Gateway Protocol 4 (BGP-4)](https://www.rfc-editor.org/rfc/rfc4271.txt) (2006) | 144행 |
| 공식 | [Cisco: Route Selection in Cisco Routers](https://www.cisco.com/c/en/us/support/docs/ip/enhanced-interior-gateway-routing-protocol-eigrp/8651-21.html) (현재 게시본) | 122행 |
| 공식 | [Cisco: Configure IP Addresses and Unique Subnets for New Users](https://www.cisco.com/c/en/us/support/docs/ip/routing-information-protocol-rip/13788-3.html) (현재 게시본) | 49행, 51행, 63행, 64행, 65행, 66행, 74행, 80행, 82행, 87행 |
| 공식 | [Cisco Nexus 9000 NX-OS Unicast Routing Configuration Guide: Configure static route](https://www.cisco.com/c/en/us/td/docs/dcn/nx-os/nexus9000/106x/configuration/unicast-routing-configuration/cisco-nexus-9000-series-nx-os-unicast-routing-configuration-guide/m_configuring_static_routing.html) (10.6(x)) | 133행, 132행 |
| 공식 | [Cisco: Configure a Next Hop IP Address for Static Routes](https://www.cisco.com/c/en/us/support/docs/dial-access/floating-static-route/118263-technote-nexthop-00.html) (현재 게시본) | 131행, 112행 |
| 공식 | [Cisco Catalyst 9300 VLAN Configuration Guide: Configuring VLANs](https://www.cisco.com/c/en/us/td/docs/switches/lan/catalyst9300/software/release/17-9/configuration_guide/vlan/b_179_vlan_9300_cg/configuring_vlans.html) (IOS XE 17.9) | 17행, 30행, 35행 |
| 공식 | [Cisco: Configure InterVLAN Routing with the Use of an External Router](https://www.cisco.com/c/en/us/support/docs/lan-switching/inter-vlan-routing/14976-50.html) (현재 게시본) | 34행 |
| 공식 | [Cisco: Configure Inter-VLAN Routing with Catalyst Switches](https://www.cisco.com/c/en/us/support/docs/lan-switching/inter-vlan-routing/41260-189.html) (현재 게시본) | 35행 |
| 공식 | [Cisco: How To Configure InterVLAN Routing on Layer 3 Switches](https://www.cisco.com/c/en/us/support/docs/lan-switching/inter-vlan-routing/41860-howto-L3-intervlanrouting.html) | 직접 근거 아님 (열지 못함) |
| 공식 | [Amazon VPC User Guide: Subnets for your VPC](https://docs.aws.amazon.com/vpc/latest/userguide/configure-subnets.html) (latest) | 177행 |
| 공식 | [Amazon VPC User Guide: Subnet CIDR blocks](https://docs.aws.amazon.com/vpc/latest/userguide/subnet-sizing.html) (latest) | 직접 근거 아님 |
| 공식 | [Amazon VPC User Guide: Internet gateway](https://docs.aws.amazon.com/vpc/latest/userguide/VPC_Internet_Gateway.html) (latest) | 위치 못 찾음·그림, 170행, 176행 |
| 공식 | [Amazon VPC User Guide: NAT gateways](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-nat-gateway.html) (latest) | 179행 |
| 공식 | [Amazon VPC User Guide: Regional NAT gateways](https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateways-regional.html) (latest) | 179행 |
| 공식 | [Amazon VPC Peering Guide: How VPC peering connections work](https://docs.aws.amazon.com/vpc/latest/peering/vpc-peering-basics.html) (latest) | 181행 |

## 고칠 곳

- **122행 조건 빠짐**: 같은 접두사를 가진 경로가 여럿일 때 비교한다
  - 메트릭 비교는 같은 프로토콜이 알려 준 경로끼리의 기준이고, 정적·OSPF·RIP처럼 출처가 다르면 관리 거리(출처의 신뢰도)가 낮은 경로가 먼저 테이블에 오른다고 한 문장 덧붙인다.
  - 원문: "The longest prefix match always wins among the routes installed in the routing table, while the routing protocol with the lowest administrative distance always wins when the routes are installed." (문서에서 글자로 확인하지 못함)
  - 출처: [Cisco: Route Selection in Cisco Routers](https://www.cisco.com/c/en/us/support/docs/ip/enhanced-interior-gateway-routing-protocol-eigrp/8651-21.html)
- **131행 조건 빠짐**: 라우터가 상대 상태를 모르므로 사람이 고칠 때까지 유지
  - 나가는 인터페이스가 다운되면 그 경로는 테이블에서 빠질 수 있지만, 링크가 살아 있는 채 그 너머에서 난 장애는 감지하지 못해 경로가 남는다고 구분한다.
  - 원문: "The static route to interface is inserted into the routing table only when the interface is active." (문서에서 글자로 확인하지 못함)
  - 출처: [Cisco: Configure a Next Hop IP Address for Static Routes](https://www.cisco.com/c/en/us/support/docs/dial-access/floating-static-route/118263-technote-nexthop-00.html)
- **위치 못 찾음·그림 과장**: 퍼블릭 여부는 기본 경로의 목적지가 정한다
  - 그림 문구를 본문 정의에 맞춰 '퍼블릭 여부는 인터넷 게이트웨이로 가는 경로가 있는지가 정한다'로 바꾼다.
  - 원문: "Alternatively, you can scope the route to a narrower range of IP addresses; for example, the public IPv4 addresses of your company's public endpoints outside of AWS, or the Elastic IP addresses of other Amazon EC2 instances outside your VPC."
  - 출처: [Amazon VPC User Guide: Internet gateway](https://docs.aws.amazon.com/vpc/latest/userguide/VPC_Internet_Gateway.html)
- **177행 조건 빠짐**: | **프라이빗** | NAT 게이트웨이 | 안에서 시작한 요청만 나갈 수 있다 |
  - NAT 게이트웨이 경로는 인터넷으로 나가야 할 때 추가하는 것이고, 없으면 인터넷과 통신하지 못하는 프라이빗 서브넷이라고 표시한다.
  - 원문: "The subnet has no routes to destinations outside its VPC. Resources in an isolated subnet can only access or be accessed by other resources in the same VPC."
  - 출처: [Amazon VPC User Guide: Subnets for your VPC](https://docs.aws.amazon.com/vpc/latest/userguide/configure-subnets.html)
- **141행 조건 빠짐**: 변화가 생기면 area 전체에 전파
  - '변화가 생기면 area 전체에 전파하고, 변화가 없어도 30분마다 갱신'으로 적는다.
  - 원문: "The value of LSRefreshTime is set to 30 minutes."
  - 출처: [RFC 2328: OSPF Version 2](https://www.rfc-editor.org/rfc/rfc2328.txt)
- **141행 조건 빠짐**: 30초마다 이웃에게 전송
  - '30초마다 전송하고, 메트릭이 바뀌면 곧바로도 전송(triggered update)'으로 적는다.
  - 원문: "whenever a router changes the metric for a route, it is required to send update messages almost immediately"
  - 출처: [RFC 2453: RIP Version 2](https://www.rfc-editor.org/rfc/rfc2453.txt)
- **162행 조건 빠짐**: 합치려는 서브넷의 개수가 2의 거듭제곱이고 시작 주소가 그 크기에 맞게 정렬되어야
  - 개수 조건은 크기가 같은 서브넷일 때의 조건이므로 '합친 주소 범위의 크기가 2의 거듭제곱'으로 바꾸거나 '크기가 같은 서브넷이라면'을 붙인다.
  - 원문: "prefixes may be defined to describe any power of two-sized block of between one and 2^32 end system addresses."
  - 출처: [RFC 4632: Classless Inter-domain Routing (CIDR)](https://www.rfc-editor.org/rfc/rfc4632.txt)
- **112행 과장**: 넥스트 홉은 모두 직접 연결된 10.0.0.0/24 안에 있어야 한다
  - R1에는 192.168.1.0/24도 직접 연결되어 있으므로 '직접 연결된 네트워크 안에 있어야 한다(이 표에서는 모두 10.0.0.0/24)'로 고치고, 실제 설정에서는 다른 경로를 거쳐 도달하는 넥스트 홉도 재귀 조회로 쓸 수 있음을 감안해 단정을 낮춘다.
  - 원문: "This occurs because static routes are recursive in nature." (문서에서 글자로 확인하지 못함)
  - 출처: [Cisco: Configure a Next Hop IP Address for Static Routes](https://www.cisco.com/c/en/us/support/docs/dial-access/floating-static-route/118263-technote-nexthop-00.html)
- **그림 network/unit08/vpc-routing.png**: 마지막 문구 '퍼블릭 여부는 기본 경로의 목적지가 정한다'를 '퍼블릭 여부는 인터넷 게이트웨이로 가는 경로가 있는지가 정한다'로 바꿔야 한다. 기본 경로가 아닌 좁은 대역의 경로만 있어도 퍼블릭 서브넷이다.

## 빠진 개념

- **AWS 서브넷에서는 2개가 아니라 5개 주소를 못 쓴다**: 2절에서 '2^h - 2'를 배운 뒤 6절에서 AWS 서브넷을 다루므로, 독자는 /28에 14대를 넣을 수 있다고 계산하게 된다. 실제로는 11개다.
  - 원문: "The first four IP addresses and the last IP address in each subnet CIDR block are not available for your use, and they cannot be assigned to a resource, such as an EC2 instance."
  - 출처: [Amazon VPC User Guide: Subnet CIDR blocks](https://docs.aws.amazon.com/vpc/latest/userguide/subnet-sizing.html)
- **RIP의 무한 세기(counting to infinity)와 16이 도달 불가인 이유**: 노트는 '최대 15, 16은 도달 불가'와 '이웃의 말만 믿는다'를 결과로만 적는다. 왜 상한을 작게 두는지, 거리 벡터가 장애 때 왜 느린지로 이어지는 질문에 답이 없다.
  - 원문: "The protocol depends upon "counting to infinity" to resolve certain unusual situations."
  - 출처: [RFC 2453: RIP Version 2](https://www.rfc-editor.org/rfc/rfc2453.txt)

## 근거를 찾지 못한 곳

- 34행: 링크 하나에 VLAN 간 트래픽이 몰려 병목이 될 수 있다
- 35행: 스위치 내부(하드웨어)에서 라우팅해 보통 더 빠르다

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] 접두사 길이가 먼저다. 접두사가 같으면 같은 프로토콜의 경로끼리는 메트릭을 비교하고, 출처가 다르면 관리 거리가 낮은 경로가 먼저 테이블에 오른다 (https://www.cisco.com/c/en/us/support/docs/ip/enhanced-interior-gateway-routing-protocol-eigrp/8651-21.html)
  - 원문: "The longest prefix match always wins among the routes installed in the routing table / The path with the lowest metric is selected as the optimal path and installed in the routing table. / If a router learns about a destination from more than one routing protocol, the administrative distance is compared" (문서에서 글자로 확인하지 못함)
- [supported] 인터페이스가 다운되면 정적 경로가 테이블에서 빠질 수 있지만, 링크가 살아 있고 그 너머에서 난 장애는 감지하지 못해 경로가 남는다 (https://www.cisco.com/c/en/us/support/docs/dial-access/floating-static-route/118263-technote-nexthop-00.html)
  - 원문: "The static route to interface is inserted into the routing table only when the interface is active. / Always keep the static route in the routing table as long as you have a route to the next hop." (문서에서 글자로 확인하지 못함)
- [supported] 직접 연결된 네트워크(이 표에서는 10.0.0.0/24) 안에 있어야 한다. 실제 설정에서는 다른 경로를 거쳐 닿는 넥스트 홉도 재귀 조회로 쓸 수 있다 (https://www.cisco.com/c/en/us/support/docs/dial-access/floating-static-route/118263-technote-nexthop-00.html)
  - 원문: "This occurs because static routes are recursive in nature." (문서에서 글자로 확인하지 못함)
- [supported] 30초마다 전송하고, 메트릭이 바뀌면 곧바로도 전송한다 (https://www.rfc-editor.org/rfc/rfc2453.txt)
  - 원문: "Every 30 seconds, the RIP process is awakened to send an unsolicited Response message containing the complete routing table / whenever a router changes the metric for a route, it is required to send update messages almost immediately"
- [supported] 변화가 생기면 area 전체에 전파하고, 변화가 없어도 30분마다 갱신한다 (https://www.rfc-editor.org/rfc/rfc2328.txt)
  - 원문: "When whatever is being described by an LSA changes, a new LSA is originated. / The LSA is flooded throughout the particular area, and no further. / The value of LSRefreshTime is set to 30 minutes." (문서에서 글자로 확인하지 못함)
- [supported] 합친 주소 범위의 크기가 2의 거듭제곱이고 시작 주소가 그 크기의 배수여야 한다(크기가 같은 서브넷이라면 개수가 2의 거듭제곱) (https://www.rfc-editor.org/rfc/rfc4632.txt)
  - 원문: "prefixes may be defined to describe any power of two-sized block of between one and 2^32 end system addresses. / allocations are made in contiguous bit-aligned blocks of 2^24 addresses (a.k.a. /8 prefixes)."
- [supported] NAT 게이트웨이 경로는 인터넷으로 나가야 할 때 추가하며, 없으면 인터넷과 통신하지 못하는 프라이빗 서브넷이다 (https://docs.aws.amazon.com/vpc/latest/userguide/configure-subnets.html)
  - 원문: "Resources in a private subnet require a NAT device to access the public internet. / The subnet does not have a direct route to an internet gateway."
- [supported] 링크 1개(주소 2개) (노트 안의 예제 문장과 그림 사이의 모순 수정)
  - 원문: "예: 192.168.0.0/24를 호스트 100대, 50대, 10대, 라우터 간 링크 1개로 나누기" (문서에서 글자로 확인하지 못함)
- [supported] AWS 서브넷은 앞의 4개와 마지막 1개, 모두 5개 주소를 쓸 수 없어 /28에는 11대까지만 둘 수 있다 (https://docs.aws.amazon.com/vpc/latest/userguide/subnet-sizing.html)
  - 원문: "The first four IP addresses and the last IP address in each subnet CIDR block are not available for your use, and they cannot be assigned to a resource, such as an EC2 instance."
- [supported] RIP는 끊긴 목적지의 거리를 서로 올리는 무한 세기가 생길 수 있고, 16을 작게 둔 것은 이를 빨리 끝내기 위해서이며 대가로 지름 15홉 초과 네트워크에는 쓸 수 없다 (https://www.rfc-editor.org/rfc/rfc2453.txt)
  - 원문: "If a network becomes completely inaccessible, we want counting to infinity to be stopped as soon as possible. / The protocol is limited to networks whose longest path (the network's diameter) is 15 hops."
- [supported] 접두사가 같고 출처가 다른 경로는 관리 거리가 낮은 것이 테이블에 오른다(Cisco 용어) (https://www.cisco.com/c/en/us/support/docs/ip/enhanced-interior-gateway-routing-protocol-eigrp/8651-21.html)
  - 원문: "This is the measure of trustworthiness of the source of the route. / the routing protocol with the lowest administrative distance always wins" (문서에서 글자로 확인하지 못함)
- [supported] 트렁크는 여러 VLAN의 프레임을 구분해 함께 싣는 링크다 (처방의 용어 풀이(일반 개념, 따로 문서를 확인하지 않음))
  - 원문: "Ethernet trunks carry the traffic of multiple VLANs over a single link" (문서에서 글자로 확인하지 못함)
- [supported] 점대점 링크 예제에서 /30은 네트워크·브로드캐스트 주소를 두는 일반 방식이고, 장비가 지원하면 /31도 된다 (RFC 3021 (원래 노트의 인용, 이번에 따로 열어 확인하지 않음))
  - 원문: "requires four addresses per link - two host addresses, one all-zeros network, and one all-ones broadcast. / Note that a point-to-point link in which only one end supports the use of 31-bit prefixes may not operate correctly." (문서에서 글자로 확인하지 못함)
