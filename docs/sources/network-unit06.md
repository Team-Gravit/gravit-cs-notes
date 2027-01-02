# 출처 기록: network/unit06

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `1907b3860fc2`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 38 · 조건 빠짐 3 · 과장 2 · 근거 못 찾음 3 · 빠진 개념 2 · 그림 오류 0 · 흐름 2 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 표준 | [RFC 894 — IP Datagrams over Ethernet Networks](https://www.rfc-editor.org/rfc/rfc894.txt) (1984) | 52행 |
| 표준 | [RFC 3819 — Advice for Internet Subnetwork Designers](https://www.rfc-editor.org/rfc/rfc3819.txt) (2004 (BCP 89)) | 86행 |
| 표준 | [RFC 3385 — iSCSI CRC/Checksum Considerations](https://www.rfc-editor.org/rfc/rfc3385.txt) (2002 (Informational)) | 74행, 76행 |
| 표준 | [RFC 1071 — Computing the Internet Checksum](https://www.rfc-editor.org/rfc/rfc1071.txt) (1988) | 63행 |
| 표준 | [RFC 9542 — IANA Considerations and IETF Protocol Usage for IEEE 802 Parameters](https://www.rfc-editor.org/rfc/rfc9542.txt) (2024) | 36행, 37행 |
| 표준 | [RFC 8900 — IP Fragmentation Considered Fragile](https://www.rfc-editor.org/rfc/rfc8900.txt) (2020 (BCP 230)) | 96행 |
| 표준 | [RFC 5681 — TCP Congestion Control](https://www.rfc-editor.org/rfc/rfc5681.txt) (2009) | 86행 |
| 표준 | [RFC 9293 — Transmission Control Protocol](https://www.rfc-editor.org/rfc/rfc9293.txt) (2022) | 직접 근거 아님 |
| 표준 | [ISO/IEC/IEEE 8802-3:2026 미리보기](https://webstore.ansi.org/preview-pages/ISO/preview_ISO+IEC+IEEE+8802-3-2026.pdf) (2026) | 직접 근거 아님 (열지 못함) |
| 공식 | [IEEE Draft P802.3ah/D3.1 — Clause 4 / Annex 4A 비교본 (MAC)](https://grouper.ieee.org/groups/802/3/efm/public/jan04/THIN_MAC/4Ad3_1CMP.pdf) (D3.1, 2004-01 (IEEE Std 802.3-2002 개정 초안)) | 113행, 52행, 3행, 17행, 29행, 33행, 34행, 49행, 82행, 88행, 106행, 108행, 115행, 121행, 122행, 124행, 142행, 148행 |
| 공식 | [Linux Kernel — Network Devices, MTU](https://docs.kernel.org/networking/netdevices.html) (현행) | 94행 |
| 공식 | [Definition for new PAUSE function (IEEE 802.1au 제안)](https://grouper.ieee.org/groups/802/1/files/public/docs2008/new-dcb-pelissier-pfc-proposal-0108.pdf) (Rev 1.3, 2008-01) | 18행 |
| 교재 | [Computer Networks: A Systems Approach — Ethernet](https://book.systemsapproach.org/direct/ethernet.html) (온라인 현행판) | 15행, 16행, 38행, 108행, 119행, 120행, 130행, 134행 |
| 교재 | [Computer Networks: A Systems Approach — Error Detection](https://book.systemsapproach.org/direct/error.html) (온라인 현행판) | 39행, 62행, 66행 |
| 교재 | [Computer Networks: A Systems Approach — Reliable Transmission](https://book.systemsapproach.org/direct/reliable.html) (온라인 현행판) | 직접 근거 아님 |
| 교재 | [Computer Networks: A Systems Approach — Wireless](https://book.systemsapproach.org/direct/wireless.html) (온라인 현행판) | 86행, 140행 |
| 교재 | [Computer Networks: A Systems Approach — Technology Landscape/Problem](https://book.systemsapproach.org/direct/problem.html) (온라인 현행판) | 11행 |

## 고칠 곳

- **113행 과장**: 512비트가 지난 뒤에 생긴 충돌(late collision)은 NIC가 다시 보내 주지 않는다.
  - 100Mbps 이하에서는 재전송을 포기할지가 구현 선택이므로 'NIC가 다시 보내 주지 않을 수 있다(1000Mbps 반이중에서는 반드시 중단)'로 고친다.
  - 원문: "While operating at speeds of 100 Mb/s or lower, an implementation may optionally elect to end retransmission attempts after a late collision is detected."
  - 출처: [IEEE Draft P802.3ah/D3.1 — Clause 4 / Annex 4A 비교본 (MAC)](https://grouper.ieee.org/groups/802/3/efm/public/jan04/THIN_MAC/4Ad3_1CMP.pdf)
- **113행 조건 빠짐**: 이 기준이 슬롯 타임(512비트 시간, 10Mbps에서 51.2μs)이고
  - 512비트는 10/100Mbps의 값이고 1Gbps 반이중은 4096비트 시간이라는 조건을 짧게 덧붙인다.
  - 원문: "In half duplex mode, at an operating speed of 1000 Mb/s, the minimum frame size is insufficient to ensure the proper operation of the CSMA/CD protocol for the desired network topologies."
  - 출처: [IEEE Draft P802.3ah/D3.1 — Clause 4 / Annex 4A 비교본 (MAC)](https://grouper.ieee.org/groups/802/3/efm/public/jan04/THIN_MAC/4Ad3_1CMP.pdf)
- **52행 조건 빠짐**: 최대는 14 + 1500 + 4 = 1518B다.
  - 1518B는 VLAN 태그가 없는 프레임의 최대이고 태그 4B가 붙으면 1522B가 된다는 조건을 한 번만 적는다.
  - 원문: "A receiving CSMA/CD MAC sublayer that supports tagged MAC frames (see 3.5) may similarly truncate frames longer than (maxUntaggedFrameSize + qTagPrefixSize) octets in length"
  - 출처: [IEEE Draft P802.3ah/D3.1 — Clause 4 / Annex 4A 비교본 (MAC)](https://grouper.ieee.org/groups/802/3/efm/public/jan04/THIN_MAC/4Ad3_1CMP.pdf)
- **86행 과장**: 어차피 양 끝(TCP)이 복구해야 하므로 링크 계층은 검출과 폐기까지만 맡아 단순하게 유지한다.
  - 주어를 '이더넷은'으로 좁히고, 오류가 잦은 무선 LAN은 링크 계층에서 ACK와 재전송을 쓴다고 덧붙인다.
  - 원문: "If the packet was successfully decoded and passed its CRC at the receiver, the receiver sends an ACK back to the sender."
  - 출처: [Computer Networks: A Systems Approach — Wireless](https://book.systemsapproach.org/direct/wireless.html)
- **86행 조건 빠짐**: TCP는 확인 응답이 오지 않으면 타이머가 만료된 뒤 다시 보낸다(unit16 참고).
  - 타이머 만료 외에 중복 ACK 3개를 받으면 만료 전에도 재전송한다는 점을 짧게 밝히고 unit16으로 넘긴다.
  - 원문: "without waiting for the retransmission timer to expire."
  - 출처: [RFC 5681 — TCP Congestion Control](https://www.rfc-editor.org/rfc/rfc5681.txt)

## 빠진 개념

- **수신 측이 패딩을 구분하는 방법**: 2절이 IP 패킷 28B에 패딩 18B를 붙이는 예를 드는데, 받는 쪽이 46B 중 어디까지가 진짜 데이터인지 어떻게 아는지가 바로 이어지는 질문이고 답이 없다. 패딩은 IP 헤더의 전체 길이에 포함되지 않으므로 이 값으로 구분한다.
  - 원문: "This padding is not part of the IP packet and is not included in the total length field of the IP header."
  - 출처: [RFC 894 — IP Datagrams over Ethernet Networks](https://www.rfc-editor.org/rfc/rfc894.txt)
- **링크 계층 재전송을 쓰는 링크(무선)**: 4절이 링크마다 재전송을 두지 않는 이유만 설명해 모든 링크가 그렇다고 오해하기 쉽다. 오류가 잦은 무선 링크는 링크에서 복구하는 편이 종단 간 성능에 유리하다.
  - 원문: "link-layer error recovery can often increase end-to-end performance"
  - 출처: [RFC 3819 — Advice for Internet Subnetwork Designers](https://www.rfc-editor.org/rfc/rfc3819.txt)

## 근거를 찾지 못한 곳

- 18행: 전이중 링크에서 선택적으로 PAUSE 프레임(IEEE 802.3x)을 보내
- 62행: 짝수 개의 비트가 뒤집히면 통과
- 66행: 패리티는 사실 1비트짜리 CRC다.

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] 슬롯 타임 뒤의 late collision은 NIC가 다시 보내 주지 않을 수 있다. 100Mbps 이하에서는 재전송 포기가 구현 선택이고, 1000Mbps 반이중에서는 반드시 중단한다. (https://grouper.ieee.org/groups/802/3/efm/public/jan04/THIN_MAC/4Ad3_1CMP.pdf (처방의 인용문 기준, PDF 본문은 직접 읽지 못함))
  - 원문: "While operating at speeds of 100 Mb/s or lower, an implementation may optionally elect to end retransmission attempts after a late collision is detected. While operating at the speed of 1000 Mb/s, an implementation shall end retransmission attempts after a late collision is detected."
- [overstated] 주어를 '이더넷은'으로 좁히고, 무선 LAN은 링크 계층에서 ACK와 재전송을 쓴다고 덧붙임. 그림 캡션도 '이더넷이 버린 프레임은 TCP가 복구한다'로 고침 (https://book.systemsapproach.org/direct/wireless.html)
  - 원문: "For this reason, one part of CSMA/CA is an explicit ACK from the receiver to the sender. / In the absence of a timely ACK, the sender will try again"
- [supported] 10/100Mbps는 512비트 시간(10Mbps에서 51.2μs), 1Gbps 반이중은 4096비트 시간 (https://docs.amd.com/r/en-US/pg051-tri-mode-eth-mac/Frame-Collisions-Half-Duplex-Operation-Only)
  - 원문: "slotTime 512 bit times 4096 bit times not applicable" (문서에서 글자로 확인하지 못함)
- [supported] 1518B는 VLAN 태그가 없을 때의 최대이고, 태그 4B가 붙으면 1522B. 그림 캡션에도 '태그 없는 프레임'을 명시 (https://grouper.ieee.org/groups/802/3/efm/public/jan04/THIN_MAC/4Ad3_1CMP.pdf (처방의 인용문 기준))
  - 원문: "maxUntaggedFrameSize 1518 octets / qTagPrefixSize = 4; {In octets, length of QTag Prefix, see 3.5}"
- [supported] 타이머 만료 뒤 다시 보내며, 중복 ACK 3개를 받으면 만료 전에도 다시 보낸다(unit16 참조) (https://www.rfc-editor.org/rfc/rfc5681.txt)
  - 원문: "After receiving 3 duplicate ACKs, TCP performs a retransmission of what appears to be the missing segment, without waiting for the retransmission timer to expire."
- [supported] 패딩은 IP 헤더의 전체 길이에 포함되지 않아, 수신 측은 이 값으로 IP 패킷의 끝을 구분한다 (https://www.rfc-editor.org/rfc/rfc894.txt)
  - 원문: "This padding is not part of the IP packet and is not included in the total length field of the IP header."
- [supported] 무선 LAN은 수신 측 ACK가 없으면 링크에서 다시 보낸다 (https://book.systemsapproach.org/direct/wireless.html)
  - 원문: "In the absence of a timely ACK, the sender will try again"
- [supported] 손실이 많은 링크는 링크 계층 복구가 종단 간 성능을 높이는 경우가 많다 (https://www.rfc-editor.org/rfc/rfc3819.txt)
  - 원문: "Thus, link-layer error recovery can often increase end-to-end performance."
- [supported] 1Gbps 반이중의 슬롯 타임은 4096비트 시간 (https://docs.amd.com/r/en-US/pg051-tri-mode-eth-mac/Frame-Collisions-Half-Duplex-Operation-Only)
  - 원문: "slotTime 512 bit times 4096 bit times not applicable" (문서에서 글자로 확인하지 못함)
- [supported] VLAN 태그 4B가 붙은 프레임의 최대는 1522B (https://grouper.ieee.org/groups/802/3/efm/public/jan04/THIN_MAC/4Ad3_1CMP.pdf (처방의 인용문 기준))
  - 원문: "may similarly truncate frames longer than (maxUntaggedFrameSize + qTagPrefixSize) octets in length"
- [supported] 슬롯 타임은 신호가 네트워크를 왕복하는 시간을 덮도록 정하며, 전송을 끝낸 뒤 돌아온 충돌 신호는 그 프레임의 충돌로 알 수 없다 (CSMA/CD의 일반 원리. 이번 작업에서 별도 출처를 확인하지 않음)
  - 원문: "the slot time shall be larger than the sum of the Physical Layer round-trip propagation time and the Media Access Layer maximum jam time / Host A must continue to transmit until this time in order to detect the collision." (문서에서 글자로 확인하지 못함)
