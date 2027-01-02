# 출처 기록: network/unit05

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `ab64ce61eff5`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 31 · 조건 빠짐 5 · 과장 1 · 근거 못 찾음 4 · 빠진 개념 2 · 그림 오류 0 · 흐름 3 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 표준 | [ITU-T G.694.1 Summary](https://www.itu.int/dms_pubrec/itu-t/rec/g/T-REC-G.694.1-202010-I!!SUM-HTM-E.htm) (Edition 3.0, 2020-10) | 53행 |
| 표준 | [ITU-R P.530 목차](https://www.itu.int/dms_pubrec/itu-r/rec/p/R-REC-P.530-13-200910-S!!TOC-HTM-E.htm) (P.530-13 (2009, 대체됨)) | 65행 |
| 공식 | [AN1120 Ethernet Theory of Operation (Microchip)](https://ww1.microchip.com/downloads/aemDocuments/documents/OTH/ApplicationNotes/ApplicationNotes/01120a.pdf) (2008) | 28행, 32행, 35행, 49행 |
| 공식 | [IEEE 802.3ab 1000BASE-T Tutorial](https://www.ieee802.org/3/tutorial/march98/mick_170398.pdf) (1998-03) | 87행 |
| 공식 | [Catalyst 3650 Switch Hardware Installation Guide — Overview](https://www.cisco.com/c/en/us/td/docs/switches/lan/catalyst3650/hardware/installation/guide/Cat3650hig_book/HIGOVERV.html) (Catalyst 3650) | 13행, 49행 |
| 공식 | [Cisco 10GBASE SFP+ Modules Data Sheet](https://www.cisco.com/c/en/us/products/collateral/interfaces-modules/transceiver-modules/data_sheet_c78-455693.html) (현행 웹 문서) | 51행 |
| 공식 | [TIA PN-3-0134 (TSB-155) Draft 1.3](https://www.ieee802.org/3/an/public/feb05/tsb155_d1.3-Feb1.pdf) (Draft 1.3, 2005-02-01) | 49행, 56행 |
| 공식 | [Cisco white paper c11-609513 (10GBASE-T)](https://www3-realm.cisco.com/en/US/prod/collateral/switches/ps5718/ps6021/white_paper_c11-609513.html) (2012) | 직접 근거 아님 (열지 못함) |
| 공식 | [Cisco ONS 15454 DWDM Engineering and Planning Guide — DWDM Overview](https://www.cisco.com/c/en/us/td/docs/optical/15000r7_0/dwdm/planning/guide/70epg/d7ovw.html) (Release 7.x) | 51행, 54행, 99행, 116행 |
| 공식 | [IrDA, Physical Layer (Vishay 82513)](https://www.vishay.com/docs/82513/physicallayer.pdf) (Rev. 1.5, 2021-08-12) | 66행 |
| 공식 | [Very Fast IrDA (VFIR) Physical Layer](https://learn.microsoft.com/en-us/previous-versions/windows/desktop/irda/very-fast-irda-vfir-physical-layer) (2021-10-26) | 66행 |
| 공식 | [Channel Link II Design Guide (TI SNLA200)](https://ti.com/lit/pdf/snla200) (TI 배포본) | 50행, 132행, 134행 |
| 공식 | [Understanding the SPI Bus (TI SBOA621)](https://www.ti.com/lit/pdf/sboa621) (2025-08) | 126행 |
| 공식 | [TMS320C6452 UART User's Guide (TI SPRUF93)](https://www.ti.com/lit/pdf/spruf93) (2007-10) | 138행 |
| 공식 | [Troubleshoot Switch Port and Interface Problems (Cisco)](https://www.cisco.com/c/en/us/support/docs/lan-switching/ethernet/10561-3.html) (현행 웹 문서) | 87행 |
| 교재 | [Computer Networks: A Systems Approach — Encoding](https://book.systemsapproach.org/direct/encoding.html) (온라인 현행판) | 11행, 22행, 26행, 134행 |
| 교재 | [Computer Networks: A Systems Approach — Requirements (Multiplexing)](https://book.systemsapproach.org/foundation/requirements.html) (온라인 현행판) | 97행, 98행, 109행, 110행 |
| 교재 | [Computer Networks: A Systems Approach — Ethernet](https://book.systemsapproach.org/direct/ethernet.html) (온라인 현행판) | 16행, 28행, 86행 |
| 교재 | [Computer Networks: A Systems Approach — Direct Links, Perspective 원본](https://raw.githubusercontent.com/SystemsApproach/book/master/direct/perspective.rst) (master) | 직접 근거 아님 |

## 고칠 곳

- **13행 과장**: 1000BASE-T = Cat5e 이상, 100 m, RJ-45
  - 1000BASE-T는 Cat5부터 지원하므로 'Cat5 이상(보통 Cat5e 이상 사용)'으로 고친다.
  - 원문: "The 100BASE-TX and 1000BASE-T traffic requires Category 5, Category 5e, or Category 6 unshielded twisted pair (UTP) cable." (문서에서 글자로 확인하지 못함)
  - 출처: [Catalyst 3650 Switch Hardware Installation Guide — Overview](https://www.cisco.com/c/en/us/td/docs/switches/lan/catalyst3650/hardware/installation/guide/Cat3650hig_book/HIGOVERV.html)
- **66행 조건 빠짐**: IrDA는 최소 1 m 범위
  - 1 m는 표준 전력 장치끼리의 기준이고 저전력 장치끼리는 0.2 m라는 조건을 붙이거나 수치를 뺀다.
  - 원문: "The second, referred to as the low power option, has a shorter operating range of 0.2 m, if two low"
  - 출처: [IrDA, Physical Layer (Vishay 82513)](https://www.vishay.com/docs/82513/physicallayer.pdf)
- **87행 조건 빠짐**: 포트마다 별도 링크를 만들고 송신 경로와 수신 경로를 분리한다
  - 송수신 선을 나누는 것은 10/100BASE-T 방식이고, 1000BASE-T는 네 쌍 각각에서 동시에 송수신하며 자기 송신의 반향을 제거해 구분한다고 조건을 붙인다.
  - 원문: "Each pair a full duplex channel supporting effective data rate of 250Mbp/s in both directions simultaneously"
  - 출처: [IEEE 802.3ab 1000BASE-T Tutorial](https://www.ieee802.org/3/tutorial/march98/mick_170398.pdf)
- **87행 조건 빠짐**: 한 선을 두고 다툴 상대가 없어 충돌이 생기지 않고, 그래서 CSMA/CD가 필요 없다
  - 스위치라서가 아니라 포트가 전이중으로 동작할 때 충돌이 없으며, 반이중으로 연결된 스위치 포트에서는 충돌이 생길 수 있다고 고친다.
  - 원문: "Collisions are normal for interfaces configured as half-duplex, but must not be seen on full duplex interfaces." (문서에서 글자로 확인하지 못함)
  - 출처: [Troubleshoot Switch Port and Interface Problems (Cisco)](https://www.cisco.com/c/en/us/support/docs/lan-switching/ethernet/10561-3.html)
- **116행 조건 빠짐**: **양 끝 장비만 교체**해 용량을 늘리므로
  - 장거리 구간에서는 중간에 광 증폭기도 필요할 수 있으므로 '케이블은 그대로 두고 장비만 바꿔(장거리면 중간 증폭기 포함)'로 고친다.
  - 원문: "Optical amplifiers are used along the fiber span as needed." (문서에서 글자로 확인하지 못함)
  - 출처: [Cisco ONS 15454 DWDM Engineering and Planning Guide — DWDM Overview](https://www.cisco.com/c/en/us/td/docs/optical/15000r7_0/dwdm/planning/guide/70epg/d7ovw.html)
- **126행 조건 빠짐**: | **박자** | 별도 클럭 선 | 데이터에서 복원 |
  - 데이터에서 클럭을 복원하는 것은 고속 직렬 링크의 방식이고, SPI·I2C는 직렬이면서 별도 클럭 선을 쓴다고 조건을 붙인다.
  - 원문: "The SPI communication is synchronized using a shared clock signal, ensuring precise data transfer timing."
  - 출처: [Understanding the SPI Bus (TI SBOA621)](https://www.ti.com/lit/pdf/sboa621)

## 빠진 개념

- **변조(반송파의 진폭·주파수·위상을 바꿔 비트를 싣기)**: 역할 표는 디지털과 아날로그 신호의 변환을 말하고 3-2절은 전파를 매체로 들지만, 2절은 전압 레벨 방식만 설명해 무선에서 비트를 어떻게 싣는지 답이 없다.
  - 원문: "varying the frequency, amplitude, or phase of the signal to effect the transmission of information."
  - 출처: [Computer Networks: A Systems Approach — Direct Links, Perspective 원본](https://raw.githubusercontent.com/SystemsApproach/book/master/direct/perspective.rst)
- **블록 부호화(4B/5B, 8B/10B)**: 맨체스터는 대역을 두 배로 쓴다고 했으므로 고속 링크는 어떻게 전이를 보장하는지가 바로 이어지는 질문이고, 6절의 임베디드 클럭 설명에도 필요하다.
  - 원문: "every 4 bits of actual data are encoded in a 5-bit code that is then transmitted to the receiver"
  - 출처: [Computer Networks: A Systems Approach — Encoding](https://book.systemsapproach.org/direct/encoding.html)

## 근거를 찾지 못한 곳

- 49행: 꼬면 외부 잡음이 두 가닥에 같은 크기로 실려, 수신기가 차이를 취할 때 상쇄된다
- 49행: 10GBASE-T는 Cat6에서 37~55 m, Cat6a에서 100 m
- 56행: Cat6 허용 거리가 55 m에서 37 m로 줄어든다(TIA TSB-155, Cisco 문서)
- 50행: 외부 도체가 바깥 잡음을 막아 잡음이 적고 장거리 전송이 가능하다

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [overstated] 10/100BASE-T는 송신 쌍과 수신 쌍을 나눈다. 1000BASE-T는 네 쌍 각각에서 동시에 송수신하고 자기 송신의 반향을 제거해 구분한다 (https://www.ieee802.org/3/tutorial/march98/mick_170398.pdf)
  - 원문: "Each pair a full duplex channel supporting effective data rate of 250Mbp/s in both directions simultaneously / Adaptive cancellers to reduce remaining ECHO and SELF NEXT (p22); 100BASE-T2 demonstrates the use of ... simultaneous two-way data streams (p8)" (문서에서 글자로 확인하지 못함)
- [not_supported] 스위치는 충돌 도메인을 포트 단위로 나누고, 링크가 전이중일 때 충돌이 없다. 반이중으로 연결된 스위치 포트에서는 충돌이 생길 수 있다 (https://www.cisco.com/c/en/us/support/docs/lan-switching/ethernet/10561-3.html)
  - 원문: "Collisions are normal for interfaces configured as half-duplex, but must not be seen on full duplex interfaces." (문서에서 글자로 확인하지 못함)
- [not_supported] 데이터에서 복원하는 것은 고속 직렬 링크의 방식이다. SPI·I2C는 직렬이지만 별도 클럭 선을 쓴다 (https://www.ti.com/lit/pdf/sboa621)
  - 원문: "Clock Signal Yes Yes No (Table 1: SPI, I2C, UART) / The SPI communication is synchronized using a shared clock signal" (문서에서 글자로 확인하지 못함)
- [supported] Cat5 이상(보통 Cat5e 이상), 100 m, RJ-45 (https://www.cisco.com/c/en/us/td/docs/switches/lan/catalyst3650/hardware/installation/guide/Cat3650hig_book/HIGOVERV.html)
  - 원문: "The 100BASE-TX and 1000BASE-T traffic requires Category 5, Category 5e, or Category 6 unshielded twisted pair (UTP) cable. / The maximum cable length is 328 feet (100 meters). / The 10/100/1000 Ethernet ports use RJ-45 connectors with Ethernet pinouts." (문서에서 글자로 확인하지 못함)
- [supported] 표준 전력 장치끼리 최소 1 m, 저전력 장치끼리는 0.2 m (https://www.vishay.com/docs/82513/physicallayer.pdf)
  - 원문: "The first, referred to as standard, is for a link which operates from 0 m to at least 1 m. The second, referred to as the low power option, has a shorter operating range of 0.2 m, if two low power transceivers are used."
- [supported] 케이블은 그대로 두고 장비만 바꾼다. 장거리 구간에는 중간 광 증폭기도 필요할 수 있다 (https://www.cisco.com/c/en/us/td/docs/optical/15000r7_0/dwdm/planning/guide/70epg/d7ovw.html)
  - 원문: "Capacity can be obtained for the cost of the equipment, and the existing fiber plant investment is retained. / In general, signals can travel for up to 74 mi (120 km) between amplifiers." (문서에서 글자로 확인하지 못함)
- [supported] 1000BASE-T는 네 쌍 모두에서 전이중으로 동시에 송수신하며 반향을 제거한다 (https://www.ieee802.org/3/ab/public/nov97/geoff1.pdf (웹 검색 요약으로 확인))
  - 원문: "Use all four pairs with full-duplex transmission on each pair. (Requires hybrid.) / 1000BASE-T uses DSP-based adaptive filtering to cancel the effects of echo, crosstalk and noise"
- [supported] 맨체스터 효율 50%, 4B/5B는 데이터 4비트를 5비트 부호로 바꾸며 효율 80% (https://book.systemsapproach.org/direct/encoding.html)
  - 원문: "In the case of the Manchester encoding, the bit rate is half the baud rate, so the encoding is considered only 50% efficient. / Note that the 4B/5B encoding results in 80% efficiency."
- [supported] 4B/5B는 0이 길게 이어지지 않는 부호를 고르고 NRZI와 함께 써서 전이를 만든다 (https://book.systemsapproach.org/direct/encoding.html (NRZI 결합은 조회 발췌에 없어 미확인, 일반 지식))
  - 원문: "The resulting 5-bit codes are then transmitted using the NRZI encoding. / no pair of 5-bit codes results in more than three consecutive 0s being transmitted."
- [supported] 8B/10B는 8비트를 10비트 부호로 바꾸며(효율 80%는 8/10 계산) 클럭 복원에 충분한 전이를 만든다 (https://en.wikipedia.org/wiki/8b/10b_encoding)
  - 원문: "maps 8-bit words to 10-bit symbols to achieve DC balance and bounded disparity ... provide enough state changes to allow reasonable clock recovery"
- [supported] 변조는 반송파의 진폭·주파수·위상을 바꿔 비트를 싣는다 (https://raw.githubusercontent.com/SystemsApproach/book/master/direct/perspective.rst)
  - 원문: "varying the frequency, amplitude, or phase of the signal to effect the transmission of information"
- [supported] TSB-155: 10GBASE-T는 Cat6에서 37 m까지 동작하고, 37~55 m는 alien crosstalk 환경에 따라 다르다 (기존 수치 확인) (https://ko.flukenetworks.com/knowledge-base/applicationstandards-articles-copper/10gbase-t-field-testing-requirements)
  - 원문: "10GBASE-T should operate over channel lengths of up to 37 meters of Category 6 cabling, and should operate over channel lengths between 37 and 55 meters of Category 6 cabling depending on the alien crosstalk environment."
