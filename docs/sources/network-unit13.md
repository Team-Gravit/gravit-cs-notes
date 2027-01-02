# 출처 기록: network/unit13

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `5a3494ab5542`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 45 · 조건 빠짐 7 · 근거 못 찾음 20 · 빠진 개념 2 · 그림 오류 4 · 흐름 5 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 표준 | [3GPP TS 38.104 Base Station radio transmission and reception](https://www.3gpp.org/ftp/Specs/PDF/2026-09/Rel-19/38_series/38104-j60.pdf) (Rel-19 (j60)) | 265행 |
| 표준 | [ETSI TS 136 300 (3GPP TS 36.300) E-UTRAN overall description](https://www.etsi.org/deliver/etsi_ts/136300_136399/136300/18.04.00_60/ts_136300v180400p.pdf) (V18.4.0 (2025-01)) | 153행, 252행, 264행 |
| 표준 | [WPA3 Specification v3.4](https://www.wi-fi.org/system/files/WPA3%20Specification%20v3.4.pdf) (3.4) | 218행 (열지 못함) |
| 공식 | [Understand 802.11r/11k/11v Fast Roams on 9800 WLCs](https://www.cisco.com/c/en/us/support/docs/wireless/catalyst-9800-series-wireless-controllers/221671-understand-802-11r-11k-11v-fast-roams-on.html) (온라인판) | 147행, 148행, 149행, 151행 |
| 공식 | [Cisco Catalyst 9800 Series: A Primer on Enterprise WLAN Roaming](https://www.cisco.com/c/en/us/products/collateral/wireless/catalyst-9800-series-wireless-controllers/cat9800-ser-primer-enterprise-wlan-guide.html) (온라인판) | 48행, 49행, 125행, 126행, 139행, 140행, 143행 |
| 공식 | [IEEE P802.11-94/57 Foundation MAC Tutorial](https://grouper.ieee.org/groups/802/11/Documents/DocumentArchives/1994_docs/1194057_scan.pdf) (1994-03) | 111행, 167행, 171행, 172행, 173행, 181행, 194행, 198행 |
| 공식 | [Meraki Channel Planning Best Practices](https://documentation.meraki.com/MR/WiFi_Basics_and_Best_Practices/Channel_Planning_Best_Practices) (온라인판) | 12행, 92행, 91행, 95행, 101행, 102행 |
| 공식 | [Meraki Channel Bonding](https://documentation.meraki.com/Wireless/Operate_and_Maintain/User_Guides/Radio_Settings/Channel_Bonding) (온라인판) | 95행 |
| 공식 | [FAQ on Cisco Aironet Wireless Security](https://www.cisco.com/c/en/us/support/docs/wireless-mobility/wlan-security/68583-FAQ-Wireless-Security.html) (온라인판) | 206행, 209행, 215행, 216행, 217행 |
| 공식 | [Validate and Test Wi-Fi 6/6E and Wi-Fi 7 Wireless Throughput](https://www.cisco.com/c/en/us/support/docs/wireless-mobility/wireless-lan-wlan/212892-802-11ac-wireless-throughput-testing-and.html) (온라인판) | 69행, 76행, 77행, 78행 |
| 공식 | [IEEE 802.11ax: The Sixth Generation of Wi-Fi White Paper](https://www.cisco.com/c/en/us/products/collateral/wireless/white-paper-c11-740788.html) (온라인판) | 13행, 80행, 116행 |
| 공식 | [Android Developers: WifiP2pGroup](https://developer.android.com/reference/android/net/wifi/p2p/WifiP2pGroup) (온라인판) | 40행 |
| 공식 | [IEEE 802.11 WG 메일: IEEE Std 802.11be-2024 발행 알림](https://grouper.ieee.org/groups/802/11/email/stds-802-11/msg08473.html) (2025) | 직접 근거 아님 |
| 공식 | [Wi-Fi Alliance introduces Wi-Fi CERTIFIED 7](https://wi-fi.org/news-events/newsroom/wi-fi-alliance-introduces-wi-fi-certified-7) (2024-01) | 직접 근거 아님 |
| 공식 | [Unlicensed Use of the 6 GHz Band (Federal Register)](https://www.govinfo.gov/content/pkg/FR-2020-05-26/html/2020-11236.htm) (2020-05-26) | 115행 |
| 교재 | [Computer Networks: A Systems Approach — Wireless](https://book.systemsapproach.org/direct/wireless.html) (온라인판) | 11행, 21행, 32행, 50행, 60행, 61행, 62행, 73행, 74행, 75행, 80행, 124행, 164행, 165행, 187행, 198행 |
| 교재 | [Kurose & Ross, Computer Networking 8판 7.4 Cellular Networks: 4G and 5G](https://gaia.cs.umass.edu/kurose_ross/retired/4G.pdf) (8판 발췌) | 63행, 235행, 236행, 244행, 253행, 262행, 263행 |

## 고칠 곳

- **13행 조건 빠짐**: 한 시점에 한 단말만 성공적으로 보낼 수 있다
  - '기본적으로 같은 채널에서는 한 번에 한 단말만 보낼 수 있다(Wi-Fi 6의 OFDMA 등은 예외)'로 조건을 달아 §7의 OFDMA 설명과 모순되지 않게 한다.
  - 원문: "OFDMA assures contention-free transmission to multiple clients in both the downlink (DL) and uplink (UL)." (문서에서 글자로 확인하지 못함)
  - 출처: [IEEE 802.11ax: The Sixth Generation of Wi-Fi White Paper](https://www.cisco.com/c/en/us/products/collateral/wireless/white-paper-c11-740788.html)
- **40행 조건 빠짐**: 예시: Bluetooth, Wi-Fi Direct
  - 외부 AP는 없지만 Wi-Fi Direct는 그룹 오너, 블루투스는 마스터 역할을 한 기기가 맡아 연결을 이끈다는 조건을 한 문장 덧붙인다.
  - 원문: "A p2p group consists of a single group owner and one or more clients."
  - 출처: [Android Developers: WifiP2pGroup](https://developer.android.com/reference/android/net/wifi/p2p/WifiP2pGroup)
- **95행 조건 빠짐**: 802.11b가 간섭에 취약한 이유가 이것이다
  - 채널 겹침은 802.11b만의 약점이 아니라 2.4GHz 대역을 쓰는 802.11g·n·ax에도 해당하는 대역의 문제라고 고친다.
  - 원문: "The 2.4GHz band is 83.5MHz wide and has three non-overlapping channels (1, 6, and 11) in most regulatory domains worldwide."
  - 출처: [Meraki Channel Bonding](https://documentation.meraki.com/Wireless/Operate_and_Maintain/User_Guides/Radio_Settings/Channel_Bonding)
- **125행 조건 빠짐**: 인증을 거쳐 Association이 끝나야 AP를 통해 통신할 수 있다
  - 암호화된 Wi-Fi(WPA2/WPA3)에서는 Association 뒤에 4-way handshake로 암호화 키까지 만들어야 데이터 통신과 DHCP가 가능하다고 덧붙인다.
  - 원문: "the WPA 4-way handshake is required in order to derive new encryption keys with the new access point." (문서에서 글자로 확인하지 못함)
  - 출처: [Cisco Catalyst 9800 Series: A Primer on Enterprise WLAN Roaming](https://www.cisco.com/c/en/us/products/collateral/wireless/catalyst-9800-series-wireless-controllers/cat9800-ser-primer-enterprise-wlan-guide.html)
- **140행 조건 빠짐**: 두 AP가 서로 다른 서브넷이면 IP가 바뀌어 연결이 끊긴다
  - '컨트롤러가 L3 로밍을 지원하지 않으면'이라는 조건을 달고, 지원하는 기업용 무선랜에서는 원래 IP를 유지한다고 적는다.
  - 원문: "The roam remains transparent to the wireless client, and the client maintains its original IP address." (문서에서 글자로 확인하지 못함)
  - 출처: [Cisco Catalyst 9800 Series: A Primer on Enterprise WLAN Roaming](https://www.cisco.com/c/en/us/products/collateral/wireless/catalyst-9800-series-wireless-controllers/cat9800-ser-primer-enterprise-wlan-guide.html)
- **151행 조건 빠짐**: 세 기능 모두 AP 쪽 지원이 필요하다
  - 'AP와 단말이 모두 지원해야 효과가 있다'로 고친다.
  - 원문: "Clients that do not support 82.11k protocol, do not send neighbor list requests." (문서에서 글자로 확인하지 못함)
  - 출처: [Understand 802.11r/11k/11v Fast Roams on 9800 WLCs](https://www.cisco.com/c/en/us/support/docs/wireless/catalyst-9800-series-wireless-controllers/221671-understand-802-11r-11k-11v-fast-roams-on.html)
- **171행 조건 빠짐**: 채널이 **DIFS** 동안 비어 있으면, 각 단말이 0~CW 사이에서 백오프 값을 뽑는다
  - 처음부터 채널이 DIFS 동안 비어 있으면 바로 보내고, 채널이 바빴거나 재전송할 때 백오프 값을 뽑는다고 두 경우를 나눈다.
  - 원문: "Direct access when medium is sensed free longer then DIFS, otherwise defer and backoff."
  - 출처: [IEEE P802.11-94/57 Foundation MAC Tutorial](https://grouper.ieee.org/groups/802/11/Documents/DocumentArchives/1994_docs/1194057_scan.pdf)
- **그림 network/unit13/image1.png**: 라벨 'AC'를 'AP'로, '엑세스'를 '액세스'로 바꿔야 한다. 본문에 AC라는 용어가 없어 다른 장치로 오해할 수 있다.
- **그림 network/unit13/image2.png**: 제목의 'AC 없이'를 'AP 없이'로 바꿔야 본문 용어와 맞는다.
- **그림 network/unit13/image3.png**: 원을 키우거나 송신탑 간격을 좁혀 B의 송신탑이 A 원과 C 원 안에 모두 들어가게 해야 한다. A와 C의 송신탑은 서로의 원 밖에 그대로 둔다. 지금 그림으로는 B에서 충돌이 일어날 수 없다.
- **그림 network/unit13/wifi-join-sequence.png**: ③과 ④ 사이에 '4-way handshake(암호화 키 생성, 보안 Wi-Fi)' 단계를 넣고, 맨 아래 문구도 '스캔 → 인증 → 연결 → 키 생성을 마쳐야 IP를 받는다'로 바꿔야 한다.

## 빠진 개념

- **접속 과정의 4-way handshake(암호화 키 생성)**: §8은 연결 뒤 바로 DHCP로 넘어가고 §9는 '보안 키를 다시 맞춘다'고, §11은 암호화 방식을 말하지만 그 키가 언제 만들어지는지 설명이 없다.
  - 원문: "the WPA 4-way handshake is required in order to derive new encryption keys with the new access point." (문서에서 글자로 확인하지 못함)
  - 출처: [Cisco Catalyst 9800 Series: A Primer on Enterprise WLAN Roaming](https://www.cisco.com/c/en/us/products/collateral/wireless/catalyst-9800-series-wireless-controllers/cat9800-ser-primer-enterprise-wlan-guide.html)
- **802.11be(Wi-Fi 7)**: 표준이 이미 발행됐는데 세대 표가 Wi-Fi 6에서 끝나 최신 세대가 Wi-Fi 6으로 읽힌다. 320MHz 채널과 여러 링크를 함께 쓰는 MLO만 짚으면 된다.
  - 원문: "Congratulations to TGbe for producing IEEE Std 802.11be-2024, known in the industry as Wi-Fi 7."
  - 출처: [IEEE 802.11 WG 메일: IEEE Std 802.11be-2024 발행 알림](https://grouper.ieee.org/groups/802/11/email/stds-802-11/msg08473.html)

## 근거를 찾지 못한 곳

- 11행: 자유 공간에서 신호 세기는 거리의 제곱에 반비례해 줄고
- 48행: 여러 AP가 같은 SSID를 쓸 수 있다
- 49행: AP 무선 인터페이스의 MAC 주소
- 50행: 같은 SSID의 AP 여러 개를 유선망으로 묶은 것
- 60행: 개인 기기 간 연결, Bluetooth, ZigBee
- 62행: WiMAX(IEEE 802.16)
- 73행: | **802.11b** | 2.4GHz | 11Mbps |
- 74행: | **802.11a** | 5GHz | 54Mbps |
- 75행: | **802.11g** | 2.4GHz | 54Mbps |
- 76행: 600Mbps (공간 스트림 4개, 40MHz 폭)
- 91행: 주파수가 높아 감쇠가 크고 벽에 약하다
- 95행: 채널 하나의 폭은 약 22MHz(802.11b)인데 채널 중심은 5MHz 간격이다
- 115행: 미국 기준 1200MHz 폭의 새 대역이 열려, 160MHz 채널을 7개까지 쓸 수 있다
- 153행: 이동통신 **핸드오프**는 기지국 사이 전환(망 주도)
- 167행: CWmin은 PHY마다 다르다(802.11b 31, 802.11a 15)
- 218행: Personal: SAE 인증 + CCMP-128 이상, Enterprise 192비트 모드: GCMP-256
- 252행: 셀끼리 같은 주파수를 쓰는 **LTE**의 기본 방식
- 253행: 모든 셀이 같은 주파수를 써서 두 셀 신호를 동시에 받을 수 있다
- 262행: GSM, CDMA | 디지털 음성, SMS
- 263행: WCDMA, HSPA | 음성+데이터 통합

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] 암호화된 Wi-Fi(WPA2/WPA3)는 Association 뒤 4-way 핸드셰이크로 키까지 만들어야 DHCP를 포함한 데이터를 주고받는다 (https://www.cisco.com/c/en/us/products/collateral/wireless/catalyst-9800-series-wireless-controllers/cat9800-ser-primer-enterprise-wlan-guide.html)
  - 원문: "After a successful handshake, the client begins to pass data frames (such as Dynamic Host Configuration Protocol [DHCP])" (문서에서 글자로 확인하지 못함)
- [supported] 기본적으로 같은 채널에서는 한 번에 한 단말만 성공적으로 보낸다(OFDMA 등은 예외) (https://www.cisco.com/c/en/us/products/collateral/wireless/white-paper-c11-740788.html (처방 인용, 직접 열지 않음))
  - 원문: "only one device could access the air at a time / multiple users access the medium at the same time" (문서에서 글자로 확인하지 못함)
- [overstated] 컨트롤러가 L3 로밍을 지원하지 않으면 끊기고, 지원하는 기업용 무선랜에서는 원래 IP를 유지한다 (https://www.cisco.com/c/en/us/products/collateral/wireless/catalyst-9800-series-wireless-controllers/cat9800-ser-primer-enterprise-wlan-guide.html)
  - 원문: "The roam remains transparent to the wireless client, and the client maintains its original IP address." (문서에서 글자로 확인하지 못함)
- [supported] 처음부터 DIFS 동안 비어 있으면 바로 보내고, 바빴거나 재전송이면 백오프 값을 뽑는다 (https://grouper.ieee.org/groups/802/11/Documents/DocumentArchives/1994_docs/1194057_scan.pdf (처방 인용, 직접 열지 않음))
  - 원문: "Direct access when medium is sensed free longer then DIFS, otherwise defer and backoff."
- [supported] 외부 AP는 없지만 Wi-Fi Direct는 그룹 오너, 블루투스는 센트럴(마스터) 기기가 연결을 이끈다 (https://developer.android.com/reference/android/net/wifi/p2p/WifiP2pGroup (처방 인용, 직접 열지 않음; 블루투스 부분은 이 문서의 범위 밖))
  - 원문: "A p2p group consists of a single group owner and one or more clients."
- [overstated] 채널 겹침은 802.11b만이 아니라 2.4GHz를 쓰는 802.11g·n·ax에도 해당하는 대역의 문제다 (https://documentation.meraki.com/Wireless/Operate_and_Maintain/User_Guides/Radio_Settings/Channel_Bonding (처방 인용, 직접 열지 않음))
  - 원문: "The 2.4GHz band is 83.5MHz wide and has three non-overlapping channels (1, 6, and 11) in most regulatory domains worldwide."
- [supported] AP와 단말이 함께 지원해야 효과가 있다 (https://www.cisco.com/c/en/us/support/docs/wireless/catalyst-9800-series-wireless-controllers/221671-understand-802-11r-11k-11v-fast-roams-on.html (처방 인용, 직접 열지 않음))
  - 원문: "Clients that do not support 82.11k protocol, do not send neighbor list requests." (문서에서 글자로 확인하지 못함)
- [overstated] 같은 이득의 안테나라면 주파수가 높을수록 더 빨리 준다 (https://en.wikipedia.org/wiki/Free-space_path_loss)
  - 원문: "In order to keep receiver antenna directivity constant in the formula, the antenna size must be reduced"
- [supported] 4-way 핸드셰이크로 암호화 키를 만든 뒤 DHCP 등 데이터를 주고받는다 (https://www.cisco.com/c/en/us/products/collateral/wireless/catalyst-9800-series-wireless-controllers/cat9800-ser-primer-enterprise-wlan-guide.html)
  - 원문: "After a successful handshake, the client begins to pass data frames (such as Dynamic Host Configuration Protocol [DHCP])" (문서에서 글자로 확인하지 못함)
- [contradicted] IEEE Std 802.11be-2024(Wi-Fi 7)가 발행됐다 (https://grouper.ieee.org/groups/802/11/email/stds-802-11/msg08473.html)
  - 원문: "Board Approval: 2024-09-26 / Published: 2025-07-22" (문서에서 글자로 확인하지 못함)
- [supported] 802.11be는 최대 채널 폭을 320MHz로 넓히고 MLO를 도입했으며 최대 속도가 Wi-Fi 6보다 높다 (https://www.mathworks.com/help/wlan/ug/overview-of-wifi-7-or-ieee-802-11-be.html)
  - 원문: "Wi-Fi 7 introduces new bandwidth modes, including contiguous 320 MHz, and non-contiguous 160+160 MHz." (문서에서 글자로 확인하지 못함)
- [supported] 802.11be의 대역 2.4/5/6GHz (확인 필요: 공식 원문으로 확인하지 못함)
  - 원문: "802.11be intends to operate in the unlicensed 2.4 GHz (2400 – 2500 MHz), 5 GHz (5170 – 5855 MHz) and 6 GHz (5925 – 7125 MHz) bands" (문서에서 글자로 확인하지 못함)
- [supported] WEP은 패킷을 충분히 모으면 키를 알아낼 수 있다 (https://en.wikipedia.org/wiki/Wired_Equivalent_Privacy)
  - 원문: "it is possible to recover a 104-bit WEP key with a probability of 50% using only 40,000 captured packets"
- [supported] WPA3-Personal의 SAE는 도청한 기록만으로 비밀번호를 대입하는 오프라인 공격을 막는다 (https://www.wi-fi.org/system/files/Wi-Fi_CERTIFIED_WPA3_Technology_Overview_202101.pdf (검색 결과 요약으로 확인, PDF는 직접 열지 않음))
  - 원문: "It is not possible for an adversary to passively observe a WPA3-Personal exchange ... and then try all possible passwords without further interaction with the network to determine the correct password."
