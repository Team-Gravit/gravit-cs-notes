# 출처 기록: network/unit16

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `1b7a16d31090`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 54 · 틀림 1 · 조건 빠짐 1 · 과장 2 · 근거 못 찾음 2 · 빠진 개념 2 · 그림 오류 0 · 흐름 3 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 표준 | [TCP Congestion Control](https://www.rfc-editor.org/rfc/rfc5681.txt) (RFC 5681 (2009)) | 60행, 70행, 71행, 72행, 73행, 85행, 86행, 88행, 98행, 103행, 105행, 114행, 115행, 153행, 216행 |
| 표준 | [Transmission Control Protocol (TCP)](https://www.rfc-editor.org/rfc/rfc9293.html) (RFC 9293 (2022), STD 7) | 3행, 11행, 33행, 35행, 41행, 45행, 46행, 50행, 54행, 151행 |
| 표준 | [Computing TCP's Retransmission Timer](https://www.rfc-editor.org/rfc/rfc6298.txt) (RFC 6298 (2011)) | 152행, 168행, 169행, 170행, 171행, 175행, 176행, 181행, 183행 |
| 표준 | [CUBIC for Fast and Long-Distance Networks](https://www.rfc-editor.org/rfc/rfc9438.txt) (RFC 9438 (2023)) | 118행, 139행 |
| 표준 | [Increasing TCP's Initial Window](https://www.rfc-editor.org/rfc/rfc6928.txt) (RFC 6928 (2013), Experimental) | 직접 근거 아님 |
| 표준 | [TCP Selective Acknowledgment Options](https://www.rfc-editor.org/rfc/rfc2018.txt) (RFC 2018 (1996)) | 197행 |
| 표준 | [Early Retransmit for TCP and SCTP](https://www.rfc-editor.org/rfc/rfc5827.txt) (RFC 5827 (2010), Experimental) | 99행 |
| 표준 | [The Addition of Explicit Congestion Notification (ECN) to IP](https://www.rfc-editor.org/rfc/rfc3168.txt) (RFC 3168 (2001)) | 직접 근거 아님 |
| 표준 | [Congestion Control Principles](https://www.rfc-editor.org/rfc/rfc2914.txt) (RFC 2914 (2000), BCP 41) | 12행, 140행, 141행 |
| 표준 | [Advice to link designers on link Automatic Repeat reQuest (ARQ)](https://www.rfc-editor.org/rfc/rfc3366.txt) (RFC 3366 (2002), BCP 62) | 193행, 194행, 195행 |
| 공식 | [Linux kernel include/net/tcp.h](https://raw.githubusercontent.com/torvalds/linux/master/include/net/tcp.h) (master) | 70행 |
| 공식 | [tcp(7) Linux manual page](https://man7.org/linux/man-pages/man7/tcp.7.html) (man-pages 현재판) | 54행 |
| 교재 | [Jain 등의 혼잡 회피 논문 (저자 arXiv 등록본)](https://arxiv.org/pdf/cs/9809095) (arXiv cs/9809095) | 128행, 129행, 130행, 131행 |
| 교재 | [Computer Networks: A Systems Approach — Reliable Transmission](https://book.systemsapproach.org/direct/reliable.html) (온라인판) | 23행, 29행 |
| 교재 | [Analysis of the Increase and Decrease Algorithms for Congestion Avoidance in Computer Networks](https://classes.engineering.wustl.edu/~jain/papers/cong_av.htm) (1989) | 직접 근거 아님 (열지 못함) |
| 교재 | [Computer Networking: A Top-Down Approach, Chapter 3 slides](https://gaia.cs.umass.edu/kurose_ross/ppt-8e/Chapter_3_v8.2.pptx) (8판 v8.2) | 직접 근거 아님 (열지 못함) |

## 고칠 곳

- **3행 과장**: 세 가지 제어 기법으로 데이터 전송의 **신뢰성**을 보장한다
  - 무손실·순서 보장은 시퀀스 번호·체크섬·재전송(오류 제어)이 맡고, 흐름·혼잡 제어는 손실을 줄이고 수신자와 네트워크를 보호하는 역할이라고 구분하며, 6절의 '세 제어가 함께 동작하기 때문에 순서 보장과 무손실 전달이 가능' 문장도 같이 고친다.
  - 원문: "TCP reliability consists of detecting packet losses (via sequence numbers) and errors (via per-segment checksums)"
  - 출처: [Transmission Control Protocol (TCP)](https://www.rfc-editor.org/rfc/rfc9293.html)
- **41행 틀림**: 이 현상을 **SWS**(Silly Window Syndrome)라 하고, 양쪽이 각자 막는다
  - SWS는 윈도우가 조금씩만 열려 작은 세그먼트가 반복되는 현상으로 한정하고, 앱이 1바이트씩 써서 생기는 작은 세그먼트는 Nagle이 막는 별개의 원인이며 송신 측에는 Nagle과 서로 보완하는 SWS 회피 규칙이 따로 있다고 나눈다.
  - 원문: "a stable pattern of small incremental window movements resulting in extremely poor TCP performance"
  - 출처: [Transmission Control Protocol (TCP)](https://www.rfc-editor.org/rfc/rfc9293.html)
- **99행 과장**: | **타임아웃** | ACK가 아예 안 옴 → **심한 혼잡** |
  - 타임아웃은 윈도우가 작거나 전송 끝부분이 유실돼 중복 ACK가 3개 모이지 않을 때도 나므로, TCP가 '심한 혼잡으로 간주'하는 것이지 ACK가 전혀 없거나 실제로 혼잡이 심하다는 뜻은 아니라고 적는다.
  - 원문: "However, if not enough duplicate ACKs arrive from the receiver, the fast retransmit algorithm is never triggered"
  - 출처: [Early Retransmit for TCP and SCTP](https://www.rfc-editor.org/rfc/rfc5827.txt)
- **105행 조건 빠짐**: 이미 네트워크를 떠난 3개 세그먼트 몫을 반영해 전송을 이어 간다
  - cwnd 20에서 손실이 나면 10+3=13이라 미확인 20개보다 작아 바로는 새 데이터를 보낼 수 없으므로, 이후 중복 ACK마다 cwnd를 1 MSS씩 늘려 윈도우가 허용할 때 새 데이터를 보낸다는 단계를 더한다.
  - 원문: "For each additional duplicate ACK received (after the third), cwnd MUST be incremented by SMSS."
  - 출처: [TCP Congestion Control](https://www.rfc-editor.org/rfc/rfc5681.txt)

## 빠진 개념

- **지연 ACK는 전체 크기 세그먼트 2개마다 ACK를 보낸다는 규칙**: 큰 데이터를 계속 보낼 때는 왜 Nagle·지연 ACK 문제가 잘 드러나지 않고 작은 쓰기에서만 생기는지에 대한 답이 없다.
  - 원문: "an ACK SHOULD be generated for at least every second full-sized segment"
  - 출처: [TCP Congestion Control](https://www.rfc-editor.org/rfc/rfc5681.txt)
- **ECN: 패킷을 버리지 않고 혼잡을 알리는 신호**: 노트는 송신 측이 혼잡을 손실로만 추정한다고 설명해, 손실 전에 알 방법은 없는지라는 질문이 바로 이어진다.
  - 원문: "AQM can set a Congestion Experienced (CE) codepoint in the packet header instead of dropping the packet"
  - 출처: [The Addition of Explicit Congestion Notification (ECN) to IP](https://www.rfc-editor.org/rfc/rfc3168.txt)

## 근거를 찾지 못한 곳

- 194행: | **Go-Back-N** | 오류 지점 **이후 전부**. 중복 재전송 낭비 |
- 195행: | **Selective Repeat** | **오류 프레임만**. 효율 높고 구현 복잡 |

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] 순서 보장과 무손실 전달은 시퀀스 번호·체크섬·재전송(오류 제어)이 맡고, 흐름·혼잡 제어는 수신자와 네트워크를 보호해 손실을 줄인다 (https://www.rfc-editor.org/rfc/rfc9293.html)
  - 원문: "TCP reliability consists of detecting packet losses (via sequence numbers) and errors (via per-segment checksums), as well as correction via retransmission. / If more data arrives than can be accepted, it will be discarded."
- [supported] SWS는 윈도우가 조금씩 열려 작은 세그먼트가 반복되는 현상이다. 앱의 작은 쓰기는 Nagle이 막고, 송신 측에는 Nagle과 보완하는 SWS 회피 규칙이 따로 있다 (https://www.rfc-editor.org/rfc/rfc9293.html)
  - 원문: "a stable pattern of small incremental window movements resulting in extremely poor TCP performance. / Note that the Nagle algorithm and the sender SWS avoidance algorithm play complementary roles in improving performance."
- [overstated] RTO까지 복구하지 못하면 TCP가 심한 혼잡으로 간주한다. 윈도우가 작거나 끝부분이 유실돼 중복 ACK 3개가 모이지 않을 때도 나므로 실제 혼잡의 증거는 아니다 (https://www.rfc-editor.org/rfc/rfc5827.txt)
  - 원문: "it may not be possible to generate the required number of duplicate ACKs to trigger fast retransmit / or at the end of a transfer as data drains from the network / Since three duplicate ACKs are required to trigger fast retransmit, a timeout will be required"
- [supported] ssthresh+3 MSS로 둔 뒤 추가 중복 ACK마다 cwnd를 1 MSS 늘리고 cwnd·rwnd가 허용하면 새 데이터를 보낸다. 미확인 20개면 13으로는 바로 보낼 수 없다 (https://www.rfc-editor.org/rfc/rfc5681.txt)
  - 원문: "The lost segment starting at SND.UNA MUST be retransmitted and cwnd set to ssthresh plus 3*SMSS. / For each additional duplicate ACK received (after the third), cwnd MUST be incremented by SMSS. / When previously unsent data is available and the new value of cwnd and the receiver's advertised window allow, a TCP SHOULD send 1*SMSS bytes of previously unsent data."
- [supported] 지연 ACK는 전체 크기 세그먼트 2개마다 최소 한 번 ACK를 보내도록 권장한다(SHOULD) (https://www.rfc-editor.org/rfc/rfc9293.html)
  - 원문: "An ACK SHOULD be generated for at least every second full-sized segment or 2*RMSS bytes of new data"
- [supported] 송신 측 SWS 회피는 MSS 크기나 상대 최대 윈도우의 절반(권장 비율) 이상을 보낼 수 있을 때 등에 전송한다 (https://www.rfc-editor.org/rfc/rfc9293.html)
  - 원문: "A TCP implementation MUST include a SWS avoidance algorithm in the sender (MUST-38)."
- [supported] ECN은 연결 설정 때 협상하며, 라우터가 패킷을 버리는 대신 표시하고 수신 측이 ACK로 알리면 송신 측이 손실 때처럼 cwnd를 줄인다 (https://www.rfc-editor.org/rfc/rfc3168.txt)
  - 원문: "instead of dropping the packet, the router MAY instead set the CE codepoint in the IP header. / the TCP data receiver sets the ECN-Echo flag in the TCP header of the subsequent ACK packet. / The indication of congestion should be treated just as a congestion loss in non-ECN-Capable TCP."
- [supported] 수신 측이 시퀀스 번호로 빠진 구간을 알아채고 순서를 맞춘다 (https://www.rfc-editor.org/rfc/rfc9293.html)
  - 원문: "detecting packet losses (via sequence numbers) / Segments are processed in sequence. / Segments with higher beginning sequence numbers SHOULD be held for later processing"
