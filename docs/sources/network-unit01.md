# 출처 기록: network/unit01

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `43537b4ef232`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 44 · 조건 빠짐 3 · 과장 3 · 근거 못 찾음 4 · 빠진 개념 0 · 그림 오류 0 · 흐름 3 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 표준 | [RFC 1812: Requirements for IP Version 4 Routers](https://www.rfc-editor.org/rfc/rfc1812.txt) (1995-06) | 24행, 51행, 52행, 87행, 88행, 89행, 131행, 132행 |
| 표준 | [RFC 1009: Requirements for Internet Gateways](https://www.rfc-editor.org/rfc/rfc1009.txt) (1987-06) | 142행 |
| 표준 | [RFC 3022: Traditional IP Network Address Translator](https://www.rfc-editor.org/rfc/rfc3022.txt) (2001-01) | 131행 |
| 공식 | [NIST SP 800-41 Rev. 1: Guidelines on Firewalls and Firewall Policy](https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-41r1.pdf) (Rev. 1 (2009)) | 46행, 54행, 99행, 100행, 143행, 146행 |
| 공식 | [Catalyst 3850 System Management Configuration Guide - Administering the System](https://www.cisco.com/c/en/us/td/docs/switches/lan/catalyst3850/software/release/3e/system_management/configuration_guide/b_sm_3e_3850_cg/b_sm_3se_3850_cg_chapter_010.html) (IOS XE 3.6E) | 36행, 78행 |
| 공식 | [Configure Inter-VLAN Routing with Catalyst Switches](https://www.cisco.com/c/en/us/support/docs/lan-switching/inter-vlan-routing/41260-189.html) | 144행 |
| 공식 | [Troubleshooting Ethernet Collisions](https://www.cisco.com/c/en/us/support/docs/interfaces-modules/port-adapters/12768-eth-collisions.html) | 34행 |
| 공식 | [MAC Table Aging (Junos OS)](https://networkingdocs.hpe.com/documentation/us/en/software/junos/multicast-l2/topics/topic-map/mac-table-aging.html) | 115행, 117행 |
| 공식 | [mac-table-aging-time (Junos OS, QFX Series)](https://networkingdocs.hpe.com/documentation/en_US/junos13.2/topics/reference/configuration-statement/mac-table-aging-time-edit-ethernet-switching-options-qfx-series.html) (Junos 13.2) | 117행 |
| 공식 | [configure fdb agingtime (ExtremeXOS)](https://documentation.extremenetworks.com/exos_commands_16/EXOS_16_2/EXOS_Commands_All/r_configure-fdb-agingtime.shtml) (EXOS 16.2) | 직접 근거 아님 |
| 공식 | [IEEE 802.17 List of Terms (IEEE 표준 용어 인용)](https://www.ieee802.org/17/documents/presentations/jul2001/bs_terms_04.pdf) (2001-07) | 25행, 26행 |
| 공식 | [NIST CSRC Glossary: wide area network](https://csrc.nist.gov/glossary/term/wide_area_network) | 28행 |
| 교재 | [Computer Networks: A Systems Approach - Ethernet and Multiple Access Networks](https://book.systemsapproach.org/direct/ethernet.html) (온라인판) | 34행, 40행, 50행, 62행, 68행 |
| 교재 | [Computer Networks: A Systems Approach - Switched Ethernet](https://book.systemsapproach.org/internetworking/ethernet.html) (온라인판) | 13행, 36행, 73행, 74행, 106행, 108행, 109행, 115행, 130행, 140행, 141행 |
| 교재 | [Computer Networks: A Systems Approach - Requirements](https://book.systemsapproach.org/foundation/requirements.html) (온라인판) | 3행, 15행, 95행 |

## 고칠 곳

- **13행 과장**: 스위치처럼 포트를 늘릴 수 있는 장치
  - 스위치로 단말을 늘릴 수 있지만 브로드캐스트 때문에 한계가 있고, 더 큰 규모는 라우터로 네트워크를 나눠 확장한다고 적는다.
  - 원문: "Said another way, broadcast does not scale, and as a consequence L2-based networks do not scale."
  - 출처: [Computer Networks: A Systems Approach - Switched Ethernet](https://book.systemsapproach.org/internetworking/ethernet.html)
- **46행 과장**: 장치는 **자기 계층의 헤더까지만 열어 보고** 어떻게 전달할지 결정한다
  - '기본 전달 동작은 자기 계층의 헤더로 결정한다'로 낮추고, 라우터도 접근 제어 목록을 쓰면 포트 번호까지 볼 수 있다고 덧붙인다.
  - 원문: "the most common example of a pure packet filtering device is a network router that employs access control lists."
  - 출처: [NIST SP 800-41 Rev. 1: Guidelines on Firewalls and Firewall Policy](https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-41r1.pdf)
- **99행 과장**: 내부망과 외부망 사이의 **보안 경계선**이다
  - '보안 수준이 다른 네트워크나 호스트 사이의 트래픽을 통제한다'로 정의하고, 내부망과 외부망의 경계는 대표적인 배치 위치로, 내부망끼리의 구간에도 둔다고 적는다.
  - 원문: "many enterprise networks employ firewalls to restrict connectivity to and from the internal networks used to service more sensitive functions, such as accounting or personnel."
  - 출처: [NIST SP 800-41 Rev. 1: Guidelines on Firewalls and Firewall Policy](https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-41r1.pdf)
- **109행 조건 빠짐**: **목적지 MAC**이 테이블에 있으면 그 포트로만, 없으면
  - 목적지가 프레임이 들어온 포트와 같은 포트에 있으면 내보내지 않고 버린다는 경우를 규칙 2에 덧붙인다.
  - 원문: "there is no need for the bridge to forward the frame out over port 2"
  - 출처: [Computer Networks: A Systems Approach - Switched Ethernet](https://book.systemsapproach.org/internetworking/ethernet.html)
- **131행 조건 빠짐**: IP 주소는 그대로다 (캡슐화는 unit04 참고)
  - 'NAT를 하지 않는 라우터라면 IP 주소는 그대로다'로 조건을 달고, 공유기처럼 NAT를 하는 경우 출발지 IP가 바뀐다며 unit10을 참조하게 한다.
  - 원문: "NAT translates the source address 10.33.96.5 of the IP header"
  - 출처: [RFC 3022: Traditional IP Network Address Translator](https://www.rfc-editor.org/rfc/rfc3022.txt)
- **140행 조건 빠짐**: 브로드캐스트 프레임은 모든 포트로 나가고, 브로드캐스트 도메인은 라우터가 나눈다
  - 'VLAN을 나누지 않은 스위치는 들어온 포트를 뺀 모든 포트로 내보낸다'로 조건을 달고, VLAN을 쓰면 스위치에서도 브로드캐스트 도메인이 나뉜다고 덧붙여 unit08을 참조하게 한다.
  - 원문: "under no circumstances will the packet—even a broadcast packet—be sent out the interface to host Z"
  - 출처: [Computer Networks: A Systems Approach - Switched Ethernet](https://book.systemsapproach.org/internetworking/ethernet.html)

## 빠진 개념

- 없음

## 근거를 찾지 못한 곳

- 12행: 제조사나 운영체제가 달라도 동일한 프로토콜로 통신한다
- 23행: | 개인용 근거리 네트워크 | 블루투스, 테더링 |
- 28행: 메트로 이더넷은 MAN을 구성하는 대표적인 방식의 하나다
- 93행: **프로토콜 변환과 통신 중계**를 한다. 예: VoIP 게이트웨이

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] 보안 수준이 다른 네트워크나 호스트 사이의 트래픽을 통제한다. 내외부 경계는 대표적인 배치 위치이고 내부망끼리의 구간에도 둔다 (https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-41r1.pdf (처방에 인용된 원문, 직접 열어 보지 않음))
  - 원문: "Firewalls are devices or programs that control the flow of network traffic between networks or hosts that employ differing security postures. / many enterprise networks employ firewalls to restrict connectivity to and from the internal networks used to service more sensitive functions"
- [supported] NAT를 하지 않는 라우터라면 그대로다. NAT를 하면 밖으로 나갈 때 출발지 IP가 바뀐다 (unit10 참조) (https://www.rfc-editor.org/rfc/rfc3022.txt (처방에 인용된 원문, 직접 열어 보지 않음))
  - 원문: "NAT translates the source address 10.33.96.5 of the IP header to the globally unique 198.76.29.7 / packets could flow essentially unaltered throughout the network" (문서에서 글자로 확인하지 못함)
- [supported] VLAN을 나누지 않은 스위치는 들어온 포트를 뺀 모든 포트로 내보낸다. VLAN을 쓰면 스위치에서도 도메인이 나뉜다 (unit08 참조) (https://book.systemsapproach.org/internetworking/ethernet.html)
  - 원문: "each switch forwards a frame with a destination broadcast address out on each active (selected) port other than the one on which the frame was received. / VLANs allow a single extended LAN to be partitioned into several seemingly separate LANs."
- [supported] 스위치로 단말을 늘릴 수 있지만 브로드캐스트 때문에 한계가 있고, 더 큰 규모는 라우터로 나눠 확장한다 (https://book.systemsapproach.org/internetworking/ethernet.html)
  - 원문: "Broadcast does not scale, and as a consequence L2-based networks do not scale. / The nodes that interconnect the networks are called routers." (문서에서 글자로 확인하지 못함)
- [overstated] 기본 전달 동작은 자기 계층의 헤더로 결정한다. 라우터도 ACL을 쓰면 포트 번호까지 볼 수 있다 (https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-41r1.pdf (처방에 인용된 원문, 직접 열어 보지 않음))
  - 원문: "the most common example of a pure packet filtering device is a network router that employs access control lists"
- [supported] 다른 포트에 있으면 그 포트로만 보내고, 들어온 포트에 있으면 내보내지 않고 버린다 (https://book.systemsapproach.org/internetworking/ethernet.html)
  - 원문: "Whenever a frame from host A that is addressed to host B arrives on port 1, there is no need for the bridge to forward the frame out over port 2."
- [supported] 스위치를 고리로 연결하면 플러딩한 프레임이 계속 돌 수 있어 STP로 막는다 (unit02 참조) (https://book.systemsapproach.org/internetworking/ethernet.html)
  - 원문: "There is nothing to stop this cycle from repeating endlessly, with packets looping in both directions among S1, S4, and S6. / This problem is addressed by having the switches run a distributed spanning tree algorithm."
- [supported] VLAN을 쓰면 스위치에서도 브로드캐스트 도메인이 나뉜다 (unit08 참조) (https://book.systemsapproach.org/internetworking/ethernet.html)
  - 원문: "This has the effect of limiting the number of segments in an extended LAN that will receive any given broadcast packet."
