# 출처 기록: network/unit09

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `d5bfe90dbadc`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 61 · 틀림 1 · 조건 빠짐 5 · 과장 1 · 근거 못 찾음 2 · 빠진 개념 3 · 그림 오류 0 · 흐름 3 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 표준 | [RFC 9293: Transmission Control Protocol (TCP)](https://www.rfc-editor.org/rfc/rfc9293.txt) (2022-08, STD 7 (RFC 793 대체)) | 3행, 32행, 41행, 43행, 47행, 49행, 54행, 64행, 73행, 77행, 83행, 86행, 99행, 100행, 106행, 108행, 120행, 122행, 124행, 132행, 위치 못 찾음·그림, 133행, 137행, 138행, 140행, 158행, 160행, 162행, 168행, 171행, 177행, 181행, 212행, 229행, 237행, 298행, 301행 |
| 표준 | [RFC 6298: Computing TCP's Retransmission Timer](https://www.rfc-editor.org/rfc/rfc6298.txt) (2011-06) | 직접 근거 아님 |
| 표준 | [RFC 768: User Datagram Protocol](https://www.rfc-editor.org/rfc/rfc768.txt) (1980-08, STD 6) | 262행 |
| 표준 | [RFC 8085: UDP Usage Guidelines](https://www.rfc-editor.org/rfc/rfc8085.txt) (2017-03, BCP 145) | 22행, 227행, 265행, 286행 |
| 표준 | [RFC 6528: Defending against Sequence Number Attacks](https://www.rfc-editor.org/rfc/rfc6528.txt) (2012-02) | 84행, 86행 |
| 표준 | [RFC 9000: QUIC Transport](https://www.rfc-editor.org/rfc/rfc9000.txt) (2021-05) | 285행 |
| 표준 | [RFC 9002: QUIC Loss Detection and Congestion Control](https://www.rfc-editor.org/rfc/rfc9002.txt) (2021-05) | 285행 |
| 표준 | [RFC 1071: Computing the Internet Checksum](https://www.rfc-editor.org/rfc/rfc1071.txt) (1988-09) | 218행 |
| 표준 | [RFC 1122: Requirements for Internet Hosts -- Communication Layers](https://www.rfc-editor.org/rfc/rfc1122.txt) (1989-10) | 3행, 23행, 21행 |
| 표준 | [RFC 9112: HTTP/1.1](https://www.rfc-editor.org/rfc/rfc9112.txt) (2022-06) | 187행, 188행 |
| 공식 | [tcp(7) Linux manual page](https://man7.org/linux/man-pages/man7/tcp.7.html) (현재판) | 233행, 234행, 235행 |
| 공식 | [Linux kernel include/net/tcp.h](https://raw.githubusercontent.com/torvalds/linux/master/include/net/tcp.h) (master) | 140행 |
| 공식 | [Linux kernel IP Sysctl](https://docs.kernel.org/networking/ip-sysctl.html) (latest) | 88행 |
| 공식 | [udp(7) Linux manual page](https://man7.org/linux/man-pages/man7/udp.7.html) (현재판) | 260행, 261행 |
| 공식 | [shutdown(2) Linux manual page](https://man7.org/linux/man-pages/man2/shutdown.2.html) (현재판) | 직접 근거 아님 |
| 공식 | [connect(2) Linux manual page](https://man7.org/linux/man-pages/man2/connect.2.html) (현재판) | 169행 |
| 공식 | [recv(2) Linux manual page](https://man7.org/linux/man-pages/man2/recv.2.html) (현재판) | 151행, 198행 |
| 공식 | [ss(8) Linux manual page](https://man7.org/linux/man-pages/man8/ss.8.html) (현재판) | 150행 |

## 고칠 곳

- **22행 조건 빠짐**: TCP·UDP, 세그먼트 분할과 신뢰성
  - UDP까지 신뢰성을 주는 것처럼 읽히므로 '프로세스 간 전달(TCP·UDP), 세그먼트 분할과 신뢰성은 TCP만'으로 구분한다.
  - 원문: "Applications that do require reliable message delivery MUST implement an appropriate mechanism themselves."
  - 출처: [RFC 8085: UDP Usage Guidelines](https://www.rfc-editor.org/rfc/rfc8085.txt)
- **64행 과장**: ③ ACK 뒤부터 데이터를 보낼 수 있다
  - '보통 ③ ACK부터(같은 세그먼트에 실을 수도 있다) 데이터를 보낸다. 표준은 SYN에 데이터를 싣는 것도 허용하지만 연결이 성립한 뒤에 앱에 전달한다'로 고친다.
  - 원문: "this is perfectly legitimate, so long as the receiving TCP endpoint doesn't deliver the data to the user"
  - 출처: [RFC 9293: Transmission Control Protocol (TCP)](https://www.rfc-editor.org/rfc/rfc9293.txt)
- **88행 조건 빠짐**: 첫 대기 시간은 1초이고 재시도마다 2배로 늘린다(RFC 6298)
  - 2배 증가는 RFC 6298의 규칙이라고 한정하고, 현재 Linux는 `tcp_syn_linear_timeouts` 기본값 4 때문에 처음 몇 번은 1초 간격을 유지한 뒤 2배씩 늘린다고 덧붙인다.
  - 원문: "The number of times for an active TCP connection to retransmit SYNs with a linear backoff timeout"
  - 출처: [Linux kernel IP Sysctl](https://docs.kernel.org/networking/ip-sysctl.html)
- **위치 못 찾음·그림 조건 빠짐**: 먼저 닫은 쪽만 TIME_WAIT에서 기다린다
  - 그림의 순차 종료에서만 맞는 말이므로, 본문에 '양쪽이 동시에 FIN을 보내면 둘 다 TIME_WAIT를 거친다'를 한 문장 덧붙인다.
  - 원문: "4. TIME-WAIT TIME-WAIT"
  - 출처: [RFC 9293: Transmission Control Protocol (TCP)](https://www.rfc-editor.org/rfc/rfc9293.txt)
- **169행 조건 빠짐**: 연결 재설정 오류(`Connection reset by peer`)
  - 같은 열의 의미가 '비정상 중단 또는 거절'이므로, 연결 시도 중 RST를 받으면 `Connection refused`(ECONNREFUSED), 연결된 뒤 받으면 `Connection reset by peer`라고 나눈다.
  - 원문: "A connect() on a stream socket found no one listening on the remote address."
  - 출처: [connect(2) Linux manual page](https://man7.org/linux/man-pages/man2/connect.2.html)
- **181행 틀림**: 세그먼트 크기는 헤더 한도, 윈도우, 작은 데이터를 모아 보내는 Nagle 알고리즘
  - 세그먼트 크기의 상한은 헤더가 아니라 MSS이므로 '헤더 한도'를 'MSS(unit03 참고)'로 바꾼다.
  - 원문: "The maximum size of a segment that a TCP endpoint really sends, the "effective send MSS", MUST be the smaller"
  - 출처: [RFC 9293: Transmission Control Protocol (TCP)](https://www.rfc-editor.org/rfc/rfc9293.txt)
- **265행 조건 빠짐**: 값이 0이면 송신 측이 체크섬을 만들지 않았다는 뜻이다(RFC 768)
  - 체크섬 생략(값 0)은 IPv4에서 허용되는 선택이고, IPv6에서는 체크섬 사용이 기본 필수라고 조건을 붙인다.
  - 원문: "Use of the UDP checksum with IPv6 MUST be the default configuration for all implementations."
  - 출처: [RFC 8085: UDP Usage Guidelines](https://www.rfc-editor.org/rfc/rfc8085.txt)

## 빠진 개념

- **TIME_WAIT가 많이 쌓일 때 실제로 생기는 문제(로컬 포트 고갈)와 대응 방향**: 6절 제목이 '종료 상태가 쌓일 때'인데 CLOSE_WAIT만 쌓일 때의 문제와 해결이 있고, TIME_WAIT는 정상 상태라는 설명에서 끝난다. 같은 목적지로 짧은 연결을 반복하면 로컬 포트가 모자라 새 연결이 실패할 수 있고, 연결 재사용이 우선 대응이라는 답이 필요하다.
  - 원문: "Defines the local port range that is used by TCP and UDP to choose the local port."
  - 출처: [Linux kernel IP Sysctl](https://docs.kernel.org/networking/ip-sysctl.html)
- **close()와 shutdown(SHUT_WR)의 차이, 읽지 않은 데이터가 남은 채 close()하면 RST가 나가는 점**: 노트는 half-close를 설명하면서 호출은 close()만 보여 준다. 독자는 close() 뒤에도 상대의 남은 데이터를 읽을 수 있다고 오해하기 쉽고, 7절의 RST 발생 사례로도 바로 이어진다.
  - 원문: "its TCP implementation SHOULD send a RST to show that data was lost."
  - 출처: [RFC 9293: Transmission Control Protocol (TCP)](https://www.rfc-editor.org/rfc/rfc9293.txt)
- **핸드셰이크 중간 상태(SYN_SENT, SYN_RECEIVED)와 반쯤 열린 연결, SYN flood**: 종료는 상태별로 설명하지만 연결은 ESTABLISHED만 나온다. 서버가 SYN을 받고 마지막 ACK를 기다리는 동안 상태를 잡아 둔다는 점이 SYN 백로그가 넘치는 공격의 원리이며, '서버가 자원을 잡는다'는 설명에서 바로 나오는 질문이다.
  - 원문: "Send out syncookies when the syn backlog queue of a socket overflows."
  - 출처: [Linux kernel IP Sysctl](https://docs.kernel.org/networking/ip-sysctl.html)

## 근거를 찾지 못한 곳

- 227행: NAT·방화벽·로드밸런서는 연결 상태를 표에 두었다가 일정 시간 패킷이 없으면 지우는데
- 286행: 재전송 중인 옛 값 때문에 최신 값이 늦어지지 않게 한다

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] 1초에서 2배씩은 RFC 6298의 규칙. 현재 Linux는 tcp_syn_linear_timeouts(기본 4) 때문에 처음 몇 번은 1초 간격을 유지한 뒤 2배씩 늘림 (https://docs.kernel.org/networking/ip-sysctl.html)
  - 원문: "ip-sysctl: "The number of times for an active TCP connection to retransmit SYNs with a linear backoff timeout" (기본 4) / RFC 6298: "The host MUST set RTO <- RTO * 2 ("back off the timer")"" (문서에서 글자로 확인하지 못함)
- [supported] 헤더 한도를 MSS(unit03 참고)로 바꾸고 Nagle에 unit16 참조 추가 (https://www.rfc-editor.org/rfc/rfc9293.txt)
  - 원문: ""The PSH bit is not a record marker and is independent of segment boundaries""
- [supported] 생략은 IPv4에서 허용. IPv6에서는 체크섬 사용이 기본 필수 (https://www.rfc-editor.org/rfc/rfc8085.txt)
  - 원문: "RFC 8085: "For IPv4, [RFC768] permits an option to disable their use, by setting a zero checksum value." / RFC 768: "An all zero transmitted checksum value means that the transmitter generated no checksum."" (문서에서 글자로 확인하지 못함)
- [supported] TCP·UDP의 프로세스 간 전달. 세그먼트 분할과 신뢰성은 TCP만 (https://www.rfc-editor.org/rfc/rfc8085.txt)
  - 원문: "RFC 8085: "UDP does not provide any reliability" / RFC 9293: "TCP provides a reliable, in-order, byte-stream service to applications."" (문서에서 글자로 확인하지 못함)
- [supported] 보통 ③ ACK부터(같은 세그먼트에도 가능) 보냄. SYN에 데이터를 싣는 것도 허용되나 연결 성립 뒤에 앱에 전달 (https://www.rfc-editor.org/rfc/rfc9293.txt)
  - 원문: ""the data is buffered at the receiver until the connection reaches the ESTABLISHED state""
- [supported] 캡션을 '순차 종료: 먼저 닫은 쪽이 TIME_WAIT'로 바꾸고, 동시에 FIN을 보내면 둘 다 TIME_WAIT를 거친다는 문장 추가 (https://www.rfc-editor.org/rfc/rfc9293.txt)
  - 원문: ""A simultaneous CLOSE by users at both ends of a connection causes FIN segments to be exchanged (Figure 13).""
- [supported] 연결 시도 중이면 Connection refused, 연결 뒤면 Connection reset by peer (https://man7.org/linux/man-pages/man2/connect.2.html)
  - 원문: "connect(2) ECONNREFUSED: "A connect() on a stream socket found no one listening on the remote address.""
- [not_supported] TIME_WAIT가 쌓이면 임시 로컬 포트(Linux 기본 32768~60999)가 모자랄 수 있음 (https://docs.kernel.org/networking/ip-sysctl.html)
  - 원문: "ip-sysctl: "Defines the local port range that is used by TCP and UDP to choose the local port." (기본 32768, 60999)"
- [supported] 임시 포트가 모두 사용 중이면 connect()가 EADDRNOTAVAIL로 실패. 대응으로 연결 재사용(지속 연결, 커넥션 풀)을 제시했으며 이 대응은 관행에 근거함 (https://man7.org/linux/man-pages/man2/connect.2.html)
  - 원문: "connect(2) EADDRNOTAVAIL: "it was determined that all port numbers in the ephemeral port range are currently in use.""
- [supported] 읽지 않은 수신 데이터가 남은 채 close()하면 RST를 보낼 수 있음(RFC는 SHOULD) (https://www.rfc-editor.org/rfc/rfc9293.txt)
  - 원문: ""issues a CLOSE call while received data is still pending in the TCP connection" ... "SHOULD send a RST to show that data was lost""
- [supported] shutdown(SHUT_WR)는 보내기만 닫고 수신은 계속 가능, close()한 소켓으로는 더 읽을 수 없음 (https://www.rfc-editor.org/rfc/rfc9293.txt (half-close 개념. 소켓 API 매뉴얼 shutdown(2)는 따로 열지 않음))
  - 원문: "shutdown(2): "If how is SHUT_WR, further transmissions will be disallowed." / close(2): "closes a file descriptor, so that it no longer refers to any file and may be reused."" (문서에서 글자로 확인하지 못함)
- [supported] SYN_SENT·SYN_RECEIVED 중간 상태, 백로그가 넘치는 SYN flood, Linux의 SYN cookie(tcp_syncookies 기본 1) (https://docs.kernel.org/networking/ip-sysctl.html)
  - 원문: "ip-sysctl: "Send out syncookies when the syn backlog queue of a socket overflows." (기본 1) / RFC 4987: "By keeping the backlog full of bogus half-opened connections, legitimate requests will be rejected."" (문서에서 글자로 확인하지 못함)
