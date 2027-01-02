# 출처 기록: network/unit02

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `185d96ec9459`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 52 · 조건 빠짐 2 · 과장 2 · 근거 못 찾음 2 · 빠진 개념 1 · 그림 오류 0 · 흐름 3 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 표준 | [RFC 7938: Use of BGP for Routing in Large-Scale Data Centers](https://www.rfc-editor.org/rfc/rfc7938.html) (RFC 7938 (2016, Informational)) | 143행, 149행, 153행 |
| 공식 | [Understand and Tune Spanning Tree Protocol Timers](https://www.cisco.com/c/en/us/support/docs/lan-switching/spanning-tree-protocol/19120-122.html) (Cisco 19120, 현재 게시본) | 142행 |
| 공식 | [Understand Rapid Spanning Tree Protocol (802.1w)](https://www.cisco.com/c/en/us/support/docs/lan-switching/spanning-tree-protocol/24062-146.html) (Cisco 24062, 현재 게시본) | 직접 근거 아님 |
| 공식 | [Internetwork Troubleshooting Guide - Token Ring/IEEE 802.5](https://www.cisco.com/en/US/docs/internetworking/troubleshooting/guide/tr1906.html) (구판(레거시 기술 문서)) | 18행, 74행, 80행, 84행, 85행, 86행, 94행 |
| 공식 | [Internetwork Troubleshooting Guide - FDDI](https://www.cisco.com/en/US/docs/internetworking/troubleshooting/guide/tr1905.html) (구판(레거시 기술 문서)) | 94행 |
| 공식 | [Cisco Massively Scalable Data Center Network Fabric Design and Operation White Paper](https://www.cisco.com/c/en/us/products/collateral/switches/nexus-9000-series-switches/white-paper-c11-743245.html) (현재 게시본) | 153행 |
| 공식 | [Cisco ACI Multi-tier Architecture White Paper](https://www.cisco.com/c/en/us/solutions/collateral/data-center-virtualization/application-centric-infrastructure/white-paper-c11-742214.html) (현재 게시본) | 직접 근거 아님 |
| 공식 | [What is network topology?](https://www.ibm.com/think/topics/network-topology) (현재 게시본) | 3행, 7행, 15행, 16행, 26행, 27행, 29행, 30행, 31행, 49행, 51행, 57행, 64행, 65행, 94행, 100행, 104행, 112행, 122행, 128행, 161행, 162행, 163행, 164행 |
| 공식 | [Troubleshoot Layer 2 Loops (Catalyst 9000)](https://www.cisco.com/c/en/us/support/docs/switches/catalyst-9200-series-switches/221191-troubleshoot-layer-2-loops.html) (현재 게시본) | 134행, 142행 |
| 공식 | [Understand and Configure Backbone Fast on Catalyst Switches](https://www.cisco.com/c/en/us/support/docs/lan-switching/spanning-tree-protocol/12014-18.html) | 직접 근거 아님 (열지 못함) |
| 교재 | [Computer Networks: A Systems Approach - Ethernet and Multiple Access Networks](https://book.systemsapproach.org/direct/ethernet.html) (온라인 공식판) | 18행, 37행, 45행, 50행, 84행, 85행 |
| 교재 | [Computer Networks: A Systems Approach - Switched Ethernet](https://book.systemsapproach.org/internetworking/ethernet.html) (온라인 공식판) | 68행, 134행, 138행 |
| 교재 | [Computer Networks: A Systems Approach - Switching Basics](https://book.systemsapproach.org/internetworking/switching.html) (온라인 공식판) | 63행, 66행 |

## 고칠 곳

- **68행 과장**: 스위치는 목적지 포트로만 보낸다(unit01, unit06 참고)
  - 스위치는 목적지 MAC을 학습했을 때만 그 포트로 보내고, 모르는 목적지와 브로드캐스트는 받은 포트를 뺀 모든 포트로 내보낸다고 조건을 붙인다(9절 설명과도 맞춤).
  - 원문: "it goes ahead and forwards the frame out on all the other ports"
  - 출처: [Computer Networks: A Systems Approach - Switched Ethernet](https://book.systemsapproach.org/internetworking/ethernet.html)
- **86행 과장**: 한 바퀴 안에 모든 노드가 차례를 얻어 예측 가능
  - 토큰 보유 시간에 상한이 있어 최대 대기 시간을 계산할 수 있다는 것을 예측 가능성의 이유로 쓰고, 우선순위에 따라 토큰을 바로 잡지 못할 수도 있으므로 '한 바퀴 안에 모든 노드'라는 단정은 뺀다.
  - 원문: "Only stations with a priority equal to or higher than the priority value contained in a token can seize that token." (문서에서 글자로 확인하지 못함)
  - 출처: [Internetwork Troubleshooting Guide - Token Ring/IEEE 802.5](https://www.cisco.com/en/US/docs/internetworking/troubleshooting/guide/tr1906.html)
- **94행 조건 빠짐**: 노드 하나가 고장 나도 마찬가지다
  - 노드를 직접 이은 단순 링에서는 그렇지만, 앞에서 소개한 토큰 링의 MAU는 바이패스 릴레이로 고장 난 노드를 링에서 빼고 나머지를 계속 돌릴 수 있다고 조건을 붙인다.
  - 원문: "MAUs include bypass relays for removing stations from the ring." (문서에서 글자로 확인하지 못함)
  - 출처: [Internetwork Troubleshooting Guide - Token Ring/IEEE 802.5](https://www.cisco.com/en/US/docs/internetworking/troubleshooting/guide/tr1906.html)
- **142행 조건 빠짐**: 20 + 15(listening) + 15(learning) = 50초 동안 전달이 멈춤
  - 최대 50초는 타이머에 의존하는 원래 802.1D STP의 값이고, 요즘 스위치가 쓰는 RSTP 계열은 훨씬 빨리 수렴한다고 적용 범위를 밝힌다.
  - 원문: "Catalyst switches run rapid-PVST by default but support PVST and MST" (문서에서 글자로 확인하지 못함)
  - 출처: [Troubleshoot Layer 2 Loops (Catalyst 9000)](https://www.cisco.com/c/en/us/support/docs/switches/catalyst-9200-series-switches/221191-troubleshoot-layer-2-loops.html)

## 빠진 개념

- **RSTP(802.1w)와 빠른 수렴**: STP의 단점으로 최대 50초 중단을 들고 끝나므로 '지금도 그렇게 오래 멈추는가'라는 질문이 바로 이어진다. RSTP는 타이머를 기다리지 않고 이웃 스위치와 제안·합의로 포트를 열어 이 단점을 줄인다.
  - 원문: "The proposal agreement mechanism is very fast, as it does not rely on any timers." (문서에서 글자로 확인하지 못함)
  - 출처: [Understand Rapid Spanning Tree Protocol (802.1w)](https://www.cisco.com/c/en/us/support/docs/lan-switching/spanning-tree-protocol/24062-146.html)

## 근거를 찾지 못한 곳

- 104행: 링크 수는 노드 수 N에 대해 **N(N-1)/2**개이다
- 134행: 같은 MAC 주소가 여러 포트에서 들어와 MAC 테이블이 계속 바뀐다

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] 목적지 MAC 주소를 학습한 경우에만 그 포트로 보내고, 모르는 목적지와 브로드캐스트는 받은 포트를 뺀 모든 포트로 내보낸다 (https://book.systemsapproach.org/internetworking/ethernet.html)
  - 원문: "Should the bridge receive a frame that is addressed to a host not currently in the table, it goes ahead and forwards the frame out on all the other ports. / each switch forwards a frame with a destination broadcast address out on each active (selected) port ... other than the one on which the frame was received."
- [not_supported] 노드를 직접 이은 단순 링은 그렇고, 토큰 링의 MAU는 바이패스 릴레이로 해당 노드를 링에서 뺄 수 있다 (https://www.cisco.com/en/US/docs/internetworking/troubleshooting/guide/tr1906.html)
  - 원문: "MAUs include bypass relays for removing stations from the ring." (문서에서 글자로 확인하지 못함)
- [supported] 토큰 보유 시간에 상한이 있어 최대 대기 시간을 계산할 수 있다. 우선순위가 낮으면 토큰을 바로 잡지 못할 수 있다 (https://www.cisco.com/en/US/docs/internetworking/troubleshooting/guide/tr1906.html)
  - 원문: "Each station can hold the token for a maximum period of time. / it is possible to calculate the maximum time that will pass before any end station will be able to transmit. / Only stations with a priority equal to or higher than the priority value contained in a token can seize that token." (문서에서 글자로 확인하지 못함)
- [supported] 최대 50초는 타이머에 의존하는 802.1D STP의 값이며, RSTP는 훨씬 빨리 수렴한다 (https://www.cisco.com/c/en/us/support/docs/lan-switching/spanning-tree-protocol/24062-146.html)
  - 원문: "With classic IEEE 802.1D default timers, a blocked port can take approximately 50 seconds from loss of the last superior BPDU to reach the forwarding state: 20 seconds of max age, 15 seconds of listening, and 15 seconds of learning. / RSTP can achieve much faster convergence in a properly configured network" (문서에서 글자로 확인하지 못함)
- [supported] '충돌이 없고 지연을 예측할 수 있다' (바로 위 표와 맞춤) (노트 5절 표 (처방의 흐름 항목))
  - 원문: "Therefore, collisions cannot occur in Token Ring networks. / it is possible to calculate the maximum time that will pass before any end station will be able to transmit." (문서에서 글자로 확인하지 못함)
- [supported] 서로 다른 리프에 붙은 서버 사이는 홉 수가 같아야 한다 (노트 10절의 '최대 2홉'과 맞춤 (처방의 흐름 항목))
  - 원문: "no matter which leaf switch to which a server is connected, its traffic always has to cross the same number of devices to get to another server (unless the other server is located on the same leaf)" (문서에서 글자로 확인하지 못함)
- [supported] RSTP(IEEE 802.1w)는 타이머 만료를 기다리지 않고 이웃 스위치와 제안·합의를 주고받아 포트를 열며, 이 빠른 전환은 점대점 링크와 에지 포트에서 가능하다 (https://www.cisco.com/c/en/us/support/docs/lan-switching/spanning-tree-protocol/24062-146.html)
  - 원문: "The proposal agreement mechanism is very fast, as it does not rely on any timers. / RSTP can only achieve rapid transition to the forwarding state on edge ports and on point-to-point links." (문서에서 글자로 확인하지 못함)
- [supported] 토큰에는 우선순위가 있어, 우선순위가 토큰의 값 이상인 스테이션만 토큰을 잡을 수 있다 (https://www.cisco.com/en/US/docs/internetworking/troubleshooting/guide/tr1906.html)
  - 원문: "Only stations with a priority equal to or higher than the priority value contained in a token can seize that token." (문서에서 글자로 확인하지 못함)
- [supported] MAU에는 스테이션을 링에서 빼는 바이패스 릴레이가 있다 (https://www.cisco.com/en/US/docs/internetworking/troubleshooting/guide/tr1906.html)
  - 원문: "MAUs include bypass relays for removing stations from the ring." (문서에서 글자로 확인하지 못함)
