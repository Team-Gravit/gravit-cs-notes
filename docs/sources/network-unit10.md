# 출처 기록: network/unit10

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `d86217924ca0`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 40 · 틀림 1 · 조건 빠짐 4 · 과장 3 · 빠진 개념 2 · 그림 오류 1 · 흐름 3 · 인용 불일치 1

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 표준 | [RFC 6335 IANA Procedures for Service Name and Port Number Registry](https://www.rfc-editor.org/rfc/rfc6335.txt) (2011 (BCP 165)) | 21행, 33행, 34행, 35행 |
| 표준 | [RFC 9293 Transmission Control Protocol](https://www.rfc-editor.org/rfc/rfc9293.txt) (2022) | 142행, 3행, 20행, 101행 |
| 표준 | [RFC 1122 Requirements for Internet Hosts](https://www.rfc-editor.org/rfc/rfc1122.txt) (1989 (STD 3)) | 68행 |
| 표준 | [RFC 9112 HTTP/1.1](https://www.rfc-editor.org/rfc/rfc9112.txt) (2022) | 187행 |
| 표준 | [RFC 9113 HTTP/2](https://www.rfc-editor.org/rfc/rfc9113.txt) (2022) | 181행 |
| 표준 | [RFC 9114 HTTP/3](https://www.rfc-editor.org/rfc/rfc9114.txt) (2022) | 176행 |
| 표준 | [RFC 3986 URI Generic Syntax](https://www.rfc-editor.org/rfc/rfc3986.txt) (2005 (STD 66)) | 47행 |
| 표준 | [RFC 2663 NAT Terminology and Considerations](https://www.rfc-editor.org/rfc/rfc2663.txt) (1999) | 226행, 227행, 228행 |
| 표준 | [RFC 3022 Traditional NAT](https://www.rfc-editor.org/rfc/rfc3022.txt) (2001) | 208행, 212행 |
| 표준 | [RFC 4787 NAT Behavioral Requirements for Unicast UDP](https://www.rfc-editor.org/rfc/rfc4787.txt) (2007 (BCP 127)) | 208행 |
| 표준 | [RFC 4864 Local Network Protection for IPv6](https://www.rfc-editor.org/rfc/rfc4864.txt) (2007) | 202행 |
| 공식 | [ip(7)](https://man7.org/linux/man-pages/man7/ip.7.html) (Linux man-pages) | 23행, 39행, 66행, 67행 |
| 공식 | [socket(7)](https://man7.org/linux/man-pages/man7/socket.7.html) (Linux man-pages) | 23행 |
| 공식 | [accept(2)](https://man7.org/linux/man-pages/man2/accept.2.html) (Linux man-pages) | 103행, 121행, 122행, 140행 |
| 공식 | [listen(2)](https://man7.org/linux/man-pages/man2/listen.2.html) (Linux man-pages 6.x) | 139행, 138행 |
| 공식 | [udp(7)](https://man7.org/linux/man-pages/man7/udp.7.html) (Linux man-pages) | 155행, 162행, 169행 |
| 공식 | [unix(7)](https://man7.org/linux/man-pages/man7/unix.7.html) (Linux man-pages) | 90행 |
| 공식 | [Linux kernel ip-sysctl](https://www.kernel.org/doc/Documentation/networking/ip-sysctl.rst) (현행 커널 문서) | 41행, 123행 |
| 공식 | [Nmap Port Scanning Basics](https://nmap.org/book/man-port-scanning-basics.html) (현행) | 84행 |
| 공식 | [Nmap Port Scanning Techniques](https://nmap.org/book/man-port-scanning-techniques.html) (현행) | 82행 |
| 공식 | [iptables-extensions(8)](https://man7.org/linux/man-pages/man8/iptables-extensions.8.html) (현행) | 84행, 236행, 237행 |
| 공식 | [Docker Port publishing and mapping](https://docs.docker.com/engine/network/port-publishing/) (현행) | 244행 |

## 고칠 곳

- **68행 틀림**: **특정 IP**     | 그 IP를 가진 인터페이스만      | 그 네트워크에서 온 요청
  - bind한 IP는 출발지 네트워크가 아니라 패킷의 목적지 IP를 거르는 조건이므로, 받는 곳을 '목적지가 그 IP인 패킷', 접근 가능한 쪽을 '그 IP로 도달할 수 있는 모든 호스트(다른 네트워크 포함)'로 고친다.
  - 원문: "A host MAY silently discard an incoming datagram whose destination address does not correspond to the physical interface through which it is received."
  - 출처: [RFC 1122 Requirements for Internet Hosts](https://www.rfc-editor.org/rfc/rfc1122.txt)
- **176행 조건 빠짐**: HTTP도 **TCP 소켓 위**에서 동작한다.
  - 'HTTP/1.1과 HTTP/2는 TCP 소켓 위에서, HTTP/3은 UDP 기반 QUIC 위에서 동작한다(unit18 참고)'로 버전 조건을 붙인다.
  - 원문: "HTTP/3 supports the same semantics over a new transport protocol: QUIC."
  - 출처: [RFC 9114 HTTP/3](https://www.rfc-editor.org/rfc/rfc9114.txt)
- **84행 과장**: 즉시 거부(refused)되면 호스트에는 닿았지만 그 포트에서 listen하는 프로세스가 없다는 뜻이고
  - '대개 listen하는 프로세스가 없다는 뜻이지만, 방화벽이 버리는 대신 RST로 거부하도록 설정된 경우에도 같은 증상이 난다'로 완화한다.
  - 원문: "this causes a TCP RST packet to be sent back."
  - 출처: [iptables-extensions(8)](https://man7.org/linux/man-pages/man8/iptables-extensions.8.html)
- **181행 과장**: **서버가 먼저 전송** | 불가 (요청이 있어야 응답)
  - '기본적으로 불가'로 완화하고, HTTP/2 서버 푸시도 앞선 클라이언트 요청에 딸려서만 가능하다는 예외를 짧게 적는다.
  - 원문: "HTTP/2 allows a server to preemptively send (or "push") responses" (문서에서 글자로 확인하지 못함)
  - 출처: [RFC 9113 HTTP/2](https://www.rfc-editor.org/rfc/rfc9113.txt)
- **82행 조건 빠짐**: 여러 포트에 SYN을 보내 응답으로 열린 포트를 찾아내는 방법이다
  - SYN을 보내는 것은 대표적인 TCP SYN 스캔이며 UDP 스캔 등 다른 방식도 있다고 적는다.
  - 원문: "UDP scan is activated with the -sU option."
  - 출처: [Nmap Port Scanning Techniques](https://nmap.org/book/man-port-scanning-techniques.html)
- **90행 조건 빠짐**: **소켓**은 떨어져 있는 프로세스끼리 데이터를 주고받는 **통신의 종단점**이며
  - '떨어져 있는'을 빼고 '프로세스끼리(같은 컴퓨터 안 포함)'로 고치고, 이 노트는 TCP/UDP용 인터넷 소켓을 다룬다고 범위를 밝힌다.
  - 원문: "socket family is used to communicate between processes on the same machine efficiently."
  - 출처: [unix(7)](https://man7.org/linux/man-pages/man7/unix.7.html)
- **139행 과장**: listen()         | 클라이언트 연결 요청 대기
  - listen()은 소켓을 연결 요청을 받을 수 있는 리스닝 상태로 바꾸는 호출이고, 연결이 올 때까지 실제로 멈춰 기다리는 것은 accept()라고 구분한다.
  - 원문: "listen() marks the socket referred to by sockfd as a passive socket"
  - 출처: [listen(2)](https://man7.org/linux/man-pages/man2/listen.2.html)
- **142행 조건 빠짐**: close()          | 연결 종료(FIN을 보내 4-Way Handshake 시작)
  - 종료는 어느 쪽이든 먼저 시작할 수 있으므로 '연결 종료(FIN 전송, 먼저 close한 쪽이 4-Way Handshake를 시작)'로 고친다.
  - 원문: "The remote TCP endpoint initiates by sending a FIN control signal"
  - 출처: [RFC 9293 Transmission Control Protocol](https://www.rfc-editor.org/rfc/rfc9293.txt)
- **그림 network/unit10/image2.png**: 응답 단계의 화살표는 서버 sendto → 클라이언트 recvfrom 방향이어야 한다. 또 UDP에는 연결 요청이 없으므로 recvfrom 옆 글을 '클라이언트의 데이터그램을 기다린다'로 바꿔야 본문의 '연결 설정 없이 바로 보낸다'와 맞는다.

## 빠진 개념

- **listen 대기열(backlog)과 accept()의 관계**: 리스닝 소켓이 연결 요청을 기다린다고 하지만, accept()를 부르기 전에 온 연결이 어디에 있는지 답이 없다. 핸드셰이크를 마친 연결이 대기열에 쌓이고 accept()가 하나씩 꺼낸다는 점을 알아야 listen과 accept의 역할이 나뉜다.
  - 원문: "Now it specifies the queue length for completely established sockets waiting to be accepted,"
  - 출처: [listen(2)](https://man7.org/linux/man-pages/man2/listen.2.html)
- **1024 미만 포트의 bind 권한(특권 포트)**: Well-known 포트를 설명하고 예제 코드가 443에 bind하지만, 리눅스에서 일반 권한으로 실행하면 실패하는 이유가 없다. 개발 서버가 8080 같은 포트를 쓰는 이유로도 이어진다.
  - 원문: "The port numbers below 1024 are called"
  - 출처: [ip(7)](https://man7.org/linux/man-pages/man7/ip.7.html)

## 근거를 찾지 못한 곳

- 없음

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] 목적지가 그 IP인 패킷을 받으며, 그 IP에 도달할 수 있는 호스트(다른 네트워크 포함)가 접근한다 (https://www.rfc-editor.org/rfc/rfc1122.txt (처방 제시, 직접 열지 않음))
  - 원문: "A passive OPEN call with a specified "local IP address" parameter will await an incoming connection request to that address."
- [supported] HTTP/1.1과 HTTP/2는 TCP 위, HTTP/3은 UDP 기반 QUIC 위에서 동작한다 (https://www.rfc-editor.org/rfc/rfc9114.txt (처방 제시, 직접 열지 않음))
  - 원문: "by using QUIC as a secure multiplexed transport over UDP instead of TCP." (문서에서 글자로 확인하지 못함)
- [supported] 대개 listen하는 프로세스가 없다는 뜻이며, 방화벽이 RST로 거부하도록 설정돼도 refused가 난다 (https://man7.org/linux/man-pages/man8/iptables-extensions.8.html (처방 제시, 직접 열지 않음))
  - 원문: "this causes a TCP RST packet to be sent back"
- [supported] 기본적으로 불가하며, HTTP/2 서버 푸시도 클라이언트의 요청에 딸려서만 가능하다 (https://www.rfc-editor.org/rfc/rfc9113.txt)
  - 원문: "to a client in association with a previous client-initiated request" (문서에서 글자로 확인하지 못함)
- [supported] SYN 전송은 대표적인 TCP SYN 스캔이며 UDP 스캔 같은 다른 방식도 있다 (https://nmap.org/book/man-port-scanning-techniques.html (처방 제시, 직접 열지 않음))
  - 원문: "SYN scan is the default and most popular scan option for good reasons."
- [supported] 같은 컴퓨터 안을 포함한 프로세스끼리의 통신 종단점이며, 이 노트는 TCP/UDP용 인터넷 소켓을 다룬다 (https://man7.org/linux/man-pages/man7/unix.7.html (처방 제시, 직접 열지 않음))
  - 원문: "The AF_UNIX (also known as AF_LOCAL) socket family is used to communicate between processes on the same machine efficiently."
- [supported] listen()은 리스닝 상태로 전환하고, 기다리는 것은 accept()다 (https://man7.org/linux/man-pages/man2/listen.2.html)
  - 원문: "listen() marks the socket referred to by sockfd as a passive socket, that is, as a socket that will be used to accept incoming connection requests using accept(2)."
- [supported] close()는 FIN을 보내며, 먼저 close한 쪽이 4-way 핸드셰이크를 시작한다 (https://www.rfc-editor.org/rfc/rfc9293.txt (처방 제시, 직접 열지 않음))
  - 원문: "No further SENDs from the user will be accepted by the TCP implementation, and it enters the FIN-WAIT-1 state."
- [overstated] 핸드셰이크를 마친 연결은 대기열에 쌓이고 accept()가 하나씩 꺼내며, 대기열 길이는 listen()의 backlog로 정한다 (리눅스 2.2부터 완료된 연결의 대기열) (https://man7.org/linux/man-pages/man2/listen.2.html)
  - 원문: "If the backlog argument is greater than the value in /proc/sys/net/core/somaxconn, then it is silently capped to that value."
- [supported] 리눅스에서 1024 미만 포트는 특권 포트라 CAP_NET_BIND_SERVICE 권한이 있는 프로세스만 bind할 수 있다 (https://man7.org/linux/man-pages/man7/ip.7.html)
  - 원문: "The port numbers below 1024 are called privileged ports (or sometimes: reserved ports)."
- [supported] UDP 서버는 recvfrom()으로 알아낸 상대 주소에 sendto()로 응답하고, 클라이언트는 recvfrom()으로 받는다 (처방의 흐름 항목에 따른 소켓 API 기본 동작 (별도 문서 조회 없음))
  - 원문: "that source address is placed in the buffer pointed to by src_addr" (문서에서 글자로 확인하지 못함)
