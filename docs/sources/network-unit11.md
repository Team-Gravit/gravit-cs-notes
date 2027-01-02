# 출처 기록: network/unit11

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `ca1d68410c26`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 39 · 조건 빠짐 3 · 과장 1 · 근거 못 찾음 1 · 빠진 개념 3 · 그림 오류 0 · 흐름 2 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 표준 | [RFC 9112 HTTP/1.1](https://www.rfc-editor.org/rfc/rfc9112.txt) (2022, 현행) | 22행, 56행, 65행, 72행, 76행 |
| 표준 | [RFC 9110 HTTP Semantics](https://www.rfc-editor.org/rfc/rfc9110.html) (2022, 현행) | 14행, 38행, 65행, 71행 |
| 표준 | [RFC 959 File Transfer Protocol](https://www.rfc-editor.org/rfc/rfc959.txt) (1985, 현행(STD 9)) | 42행, 106행, 110행 |
| 표준 | [RFC 8314 Cleartext Considered Obsolete: Use of TLS for Email Submission and Access](https://www.rfc-editor.org/rfc/rfc8314.txt) (2018) | 40행, 41행, 97행, 98행, 100행 |
| 표준 | [RFC 7766 DNS Transport over TCP](https://www.rfc-editor.org/rfc/rfc7766.txt) (2016) | 39행, 82행 |
| 표준 | [RFC 1035 Domain Names - Implementation and Specification](https://www.rfc-editor.org/rfc/rfc1035.txt) (1987 (STD 13)) | 직접 근거 아님 |
| 표준 | [RFC 4251 SSH Protocol Architecture](https://www.rfc-editor.org/rfc/rfc4251.txt) (2006) | 131행 |
| 표준 | [RFC 4253 SSH Transport Layer Protocol](https://www.rfc-editor.org/rfc/rfc4253.txt) (2006) | 43행, 133행 |
| 표준 | [RFC 3207 SMTP Service Extension for Secure SMTP over TLS](https://www.rfc-editor.org/rfc/rfc3207.txt) (2002) | 96행 |
| 표준 | [RFC 1122 Requirements for Internet Hosts](https://www.rfc-editor.org/rfc/rfc1122.txt) (1989 (STD 3)) | 9행, 28행 |
| 표준 | [RFC 4217 Securing FTP with TLS](https://www.rfc-editor.org/rfc/rfc4217.txt) (2005) | 112행, 116행 |
| 표준 | [RFC 854 Telnet Protocol Specification](https://www.rfc-editor.org/rfc/rfc854.txt) (1983 (STD 8)) | 44행 |
| 표준 | [RFC 6409 Message Submission for Mail](https://www.rfc-editor.org/rfc/rfc6409.txt) (2011 (STD 72)) | 97행 |
| 표준 | [RFC 1945 HTTP/1.0](https://www.rfc-editor.org/rfc/rfc1945.txt) (1996, Informational) | 72행 |
| 표준 | [RFC 1939 POP3](https://www.rfc-editor.org/rfc/rfc1939.txt) (1996 (STD 53)) | 직접 근거 아님 |
| 표준 | [RFC 9051 IMAP4rev2](https://www.rfc-editor.org/rfc/rfc9051.txt) (2021) | 88행 |
| 표준 | [RFC 1579 Firewall-Friendly FTP](https://www.rfc-editor.org/rfc/rfc1579.txt) (1994, Informational) | 직접 근거 아님 |
| 표준 | [RFC 9114 HTTP/3](https://www.rfc-editor.org/rfc/rfc9114.txt) (2022) | 46행, 52행 |
| 표준 | [RFC 6335 IANA Service Name and Port Number Procedures](https://www.rfc-editor.org/rfc/rfc6335.txt) (2011 (BCP 165)) | 16행, 46행 |
| 공식 | [OpenBSD sftp(1)](https://man.openbsd.org/sftp.1) (현행 매뉴얼) | 117행, 133행 |
| 공식 | [OpenBSD scp(1)](https://man.openbsd.org/scp.1) (현행 매뉴얼) | 133행 |

## 고칠 곳

- **28행 과장**: TCP/IP 모델의 응용 계층은 OSI의 응용·표현·세션 계층을 합친 것이다.
  - '흔히 OSI의 응용·표현·세션 계층에 대응시킨다'로 풀고, RFC 1122는 응용·표현 두 계층의 기능을 합친 것으로 설명하므로 정확한 1:1 대응이 아님을 알린다.
  - 원문: "The application layer of the Internet suite essentially combines the functions of the top two layers"
  - 출처: [RFC 1122 Requirements for Internet Hosts](https://www.rfc-editor.org/rfc/rfc1122.txt)
- **82행 조건 빠짐**: 영역 전송(zone transfer) 같은 신뢰성이 필요한 작업은 TCP를 쓴다(RFC 1035)
  - 일반 질의도 응답이 커서 잘리면 TCP로 다시 묻는다는 점을 짧게 더하고, 근거에 현행 규정인 RFC 7766을 함께 적는다.
  - 원문: "it takes the TC flag as an indication that it should retry over TCP instead."
  - 출처: [RFC 7766 DNS Transport over TCP](https://www.rfc-editor.org/rfc/rfc7766.txt)
- **96행 조건 빠짐**: | **25** | 메일 서버 간 전달 | — |
  - TLS 칸의 '—'는 25번에 TLS가 없다는 뜻으로 읽히므로 '상대 서버가 지원하면 STARTTLS로 전환(공개 메일 서버는 필수로 요구할 수 없음)'으로 채운다.
  - 원문: "A publicly-referenced SMTP server MUST NOT require use of the STARTTLS extension in order to deliver mail locally."
  - 출처: [RFC 3207 SMTP Service Extension for Secure SMTP over TLS](https://www.rfc-editor.org/rfc/rfc3207.txt)
- **110행 조건 빠짐**: 데이터 연결은 파일이나 목록을 보낼 때마다 따로 열어서 파일 내용을 옮긴다.
  - '기본인 스트림 모드에서는'이라는 조건을 붙이고, 연결을 닫는 것이 파일 끝 신호이기 때문이라는 이유를 함께 적는다.
  - 원문: "one can leave the data connection open for multiple file transfers."
  - 출처: [RFC 959 File Transfer Protocol](https://www.rfc-editor.org/rfc/rfc959.txt)

## 빠진 개념

- **FTP 능동 모드와 수동 모드**: 2절 표에 '능동 모드', '수동 모드'가 나오지만 뜻이 어디에도 없다. 6절에서 데이터 연결을 따로 연다고 하면 누가 여는지가 바로 이어지는 질문이고, 이것이 방화벽에서 FTP가 막히는 이유다.
  - 원문: "By default, this connection is set up by an active open from the FTP server to the FTP client."
  - 출처: [RFC 1579 Firewall-Friendly FTP](https://www.rfc-editor.org/rfc/rfc1579.txt)
- **IMAP과 POP3의 차이**: 둘 다 '메일 받아오기'로만 묶여 있어 왜 두 개가 있고 무엇을 고르는지 알 수 없다. IMAP은 서버의 메일함을 다루고, POP3는 보통 내려받은 뒤 서버에서 지운다.
  - 원문: "is not intended to provide extensive manipulation operations of mail on the server"
  - 출처: [RFC 1939 POP3](https://www.rfc-editor.org/rfc/rfc1939.txt)
- **SSH 첫 접속 때 호스트 키를 확인해야 하는 이유**: '서버의 호스트 키로 확인'이라고만 하면 처음 보는 키가 진짜인지 어떻게 아느냐는 질문이 남는다. 첫 접속에서 확인을 건너뛰면 중간자 공격에 취약하다.
  - 원문: "The protocol provides the option that the server name - host key association is not checked"
  - 출처: [RFC 4251 SSH Protocol Architecture](https://www.rfc-editor.org/rfc/rfc4251.txt)

## 근거를 찾지 못한 곳

- 9행: 응용 계층이 맡는 일은 네 가지다.

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] 상대가 지원하면 STARTTLS로 전환(공개 메일 서버는 필수로 요구할 수 없음) (https://www.rfc-editor.org/rfc/rfc3207.txt)
  - 원문: "A publicly-referenced SMTP server MUST NOT require use of the STARTTLS extension in order to deliver mail locally. / The additional option of using TLS when possible SHOULD also be provided."
- [supported] 흔히 세 계층에 대응시키지만 정확한 1:1 대응은 아니며, RFC 1122는 응용·표현 두 계층의 기능을 합친 것으로 설명한다 (https://www.rfc-editor.org/rfc/rfc1122.txt (처방에 인용된 원문 기준, 직접 열지 않음))
  - 원문: "The application layer of the Internet suite essentially combines the functions of the top two layers -- Presentation and Application -- of the OSI reference model."
- [supported] 응답이 커서 잘리면 일반 질의도 TCP로 다시 묻고, 영역 전송도 TCP를 쓴다(RFC 1035, RFC 7766) (https://www.rfc-editor.org/rfc/rfc7766.txt)
  - 원문: "When the client receives such a response, it takes the TC flag as an indication that it should retry over TCP instead. / TCP [RFC793] is always used for full zone transfers (using AXFR)"
- [supported] 기본인 스트림 모드에서는 연결 닫기가 파일 끝 신호라서 전송마다 따로 연다 (https://www.rfc-editor.org/rfc/rfc959.txt)
  - 원문: "When using the stream mode of data transfer the end of the file must be indicated by closing the connection. / The default transfer mode is Stream."
- [supported] 주로 다음과 같은 일을 함 / 프로토콜은 데이터 형식(Content-Type)을 알려 주고 화면 표시는 프로그램의 몫 (처방의 흐름·근거 지적 반영 (외부 출처 확인 없음))
  - 원문: "The indicated media type defines both the data format and how that data is intended to be processed by a recipient / The Web browser then combines these resources to present the complete document, the Web page." (문서에서 글자로 확인하지 못함)
- [supported] FTP를 SSH로 감싼 것이 아니며 FTP 명령을 쓰지 않는 별도의 프로토콜 (처방의 흐름 지적 반영 (외부 출처 확인 없음))
  - 원문: "SFTP is not FTP run over SSH, but rather a new protocol designed from the ground up by the IETF SECSH working group." (문서에서 글자로 확인하지 못함)
- [supported] FTP 능동 모드는 서버가 데이터 연결을 열고 수동 모드는 클라이언트가 연다. 능동 모드는 클라이언트 쪽 방화벽에 막히기 쉽다 (https://www.rfc-editor.org/rfc/rfc1579.txt)
  - 원문: "By default, this connection is set up by an active open from the FTP server to the FTP client. / If clients use the PASV command, the data channel will be an outgoing call through the firewall." (문서에서 글자로 확인하지 못함)
- [supported] POP3는 서버의 메일을 폭넓게 조작하려는 프로토콜이 아니며, 보통 내려받은 뒤 지운다 (https://www.rfc-editor.org/rfc/rfc1939.txt)
  - 원문: "POP3 is not intended to provide extensive manipulation operations of mail on the server; normally, mail is downloaded and then deleted."
- [supported] IMAP은 서버의 메일함을 로컬 폴더처럼 조작한다 (https://www.rfc-editor.org/rfc/rfc9051.txt)
  - 원문: "permits manipulation of mailboxes (remote message folders) in a way that is functionally equivalent to local folders"
- [supported] SSH 첫 접속에서 호스트 키 확인을 건너뛰면 중간자 공격에 취약하며, 별도 경로로 받은 지문과 대조할 수 있다 (https://www.rfc-editor.org/rfc/rfc4251.txt)
  - 원문: "it becomes vulnerable to active man-in-the-middle attacks / Such fingerprints can easily be verified by using telephone or other external communication channels."
