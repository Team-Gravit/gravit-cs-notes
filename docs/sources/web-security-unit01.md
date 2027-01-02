# 출처 기록: web-security/unit01

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `e1f180a12d50`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 42 · 틀림 1 · 조건 빠짐 4 · 과장 2 · 근거 못 찾음 1 · 빠진 개념 2 · 그림 오류 0 · 흐름 4 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 표준 | [RFC 8446 TLS 1.3](https://www.rfc-editor.org/rfc/rfc8446.html) (RFC 8446 (2018)) | 148행 |
| 공식 | [OWASP Top 10:2021 Introduction](https://top10.owasp.org/2021/A00_2021_Introduction) (2021) | 69행, 71행, 73행, 75행, 76행, 77행, 87행, 90행 |
| 공식 | [OWASP Top 10:2025 Introduction](https://top10.owasp.org/2025/0x00_2025-Introduction) (2025) | 91행, 97행 |
| 공식 | [A01:2021 Broken Access Control](https://top10.owasp.org/2021/A01_2021-Broken_Access_Control) (2021) | 58행, 68행, 89행, 140행, 152행 |
| 공식 | [How to use the OWASP Top 10 as a standard](https://top10.owasp.org/2021/A00_2021_How_to_use_the_OWASP_Top_10_as_a_standard) (2021) | 56행, 58행, 151행 |
| 공식 | [A03:2021 Injection](https://top10.owasp.org/2021/A03_2021-Injection) (2021) | 46행, 70행, 88행 |
| 공식 | [A07:2021 Identification and Authentication Failures](https://top10.owasp.org/2021/A07_2021-Identification_and_Authentication_Failures) (2021) | 74행 |
| 공식 | [A05:2021 Security Misconfiguration](https://top10.owasp.org/2021/A05_2021-Security_Misconfiguration) (2021) | 72행 |
| 공식 | [OWASP Top Ten 프로젝트 페이지](https://owasp.org/www-project-top-ten/) (2027-01 열람) | 64행 |
| 공식 | [About the OWASP Foundation](https://owasp.org/about/) (2027-01 열람) | 56행 |
| 공식 | [NIST CSRC Glossary: threat](https://csrc.nist.gov/glossary/term/threat) (2027-01 열람) | 42행 |
| 공식 | [NIST CSRC Glossary: vulnerability](https://csrc.nist.gov/glossary/term/vulnerability) (2027-01 열람) | 50행 |
| 공식 | [NIST CSRC Glossary: attack](https://csrc.nist.gov/glossary/term/attack) (2027-01 열람) | 48행 |
| 공식 | [NIST CSRC Glossary: integrity](https://csrc.nist.gov/glossary/term/integrity) (2027-01 열람) | 27행, 30행, 127행 |
| 공식 | [NIST CSRC Glossary: availability](https://csrc.nist.gov/glossary/term/availability) (2027-01 열람) | 28행 |
| 공식 | [NIST CSRC Glossary: confidentiality](https://csrc.nist.gov/glossary/term/confidentiality) (2027-01 열람) | 26행 |
| 공식 | [NIST CSRC Glossary: risk](https://csrc.nist.gov/glossary/term/risk) (2027-01 열람) | 직접 근거 아님 |
| 공식 | [NIST CSRC Glossary: defense in depth](https://csrc.nist.gov/glossary/term/defense_in_depth) (2027-01 열람) | 138행 |
| 공식 | [NIST CSRC Glossary: least privilege](https://csrc.nist.gov/glossary/term/least_privilege) (2027-01 열람) | 136행 |
| 공식 | [OWASP Input Validation Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html) (2027-01 열람) | 105행, 109행, 127행 |
| 공식 | [OWASP Authorization Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html) (2027-01 열람) | 79행, 137행, 149행, 150행 |
| 공식 | [대법원 판결문(정보통신망법 제48조 제1항 해석)](https://www.scourt.go.kr/sjudge/1732263766573_172246.pdf) (2024. 1. 23. 개정 전 법 기준) | 158행 |
| 공식 | [정보통신망법 조문 목록(한국법제연구원)](https://elaw.klri.re.kr/kor_service/lawViewTitle.do?hseq=53117) (법률 제16955호(2020)) | 직접 근거 아님 |

## 고칠 곳

- **30행 조건 빠짐**: 고치고(무결성), 지울 수도 있다(가용성)
  - 무단 삭제는 가용성뿐 아니라 무결성도 깨므로 "지울 수도 있다(무결성·가용성)"로 고친다.
  - 원문: "The property that data has not been altered or destroyed in an unauthorized manner."
  - 출처: [NIST CSRC Glossary: integrity](https://csrc.nist.gov/glossary/term/integrity)
- **42행 과장**: 취약점은 결함 자체이고, 그 결함을 노리는 존재(위협)가 있어야 하며
  - 위협은 공격자라는 존재에 한정되지 않고 피해를 줄 수 있는 상황이나 사건까지 포함하며, 여기서는 공격자를 예로 든다고 한마디 덧붙인다.
  - 원문: "Any circumstance or event with the potential to cause the security of the system to be compromised."
  - 출처: [NIST CSRC Glossary: threat](https://csrc.nist.gov/glossary/term/threat)
- **50행 틀림**: 취약점은 아직 악용되지 않은 결함이다
  - 취약점의 기준은 악용 여부가 아니라 악용 가능성이므로 "취약점은 악용될 수 있는 결함이며, 있다는 것만으로 공격당했다는 뜻은 아니다"로 고친다.
  - 원문: "A weakness that can be exploited or triggered to produce an adverse effect."
  - 출처: [NIST CSRC Glossary: vulnerability](https://csrc.nist.gov/glossary/term/vulnerability)
- **64행 조건 빠짐**: 이 과목은 2021판 항목 번호로 정리하고, 번호가 바뀐 부분은 4-3절에서 짚는다
  - 현재 최신판은 2025판이며 이 과목은 편의상 이전 판인 2021판 번호를 쓴다고 명시한다.
  - 원문: "The most current released version is the OWASP Top 10 2025."
  - 출처: [OWASP Top Ten 프로젝트 페이지](https://owasp.org/www-project-top-ten/)
- **91행 조건 빠짐**: 해당 범주의 약점이 하나라도 발견된 비율에 CVE 기반 악용·영향 점수를 결합한다
  - 데이터로 고르는 것은 10개 중 8개이고 나머지 2개는 커뮤니티 설문으로 정한다는 점을 덧붙인다(바로 위 SSRF 행과도 연결된다).
  - 원문: "allowed two to be promoted or highlighted by responses from the community survey"
  - 출처: [OWASP Top 10:2025 Introduction](https://top10.owasp.org/2025/0x00_2025-Introduction)
- **97행 조건 빠짐**: 공급망 실패(A03)와 예외 상황 처리 미흡(A10)이 새로 들어왔다
  - 완전히 새 항목은 A10이고, 공급망 실패(A03)는 2021판 A06(취약하고 오래된 구성 요소)을 공급망 전체로 넓힌 항목이라고 구분한다.
  - 원문: "an expansion of A06:2021-Vulnerable and Outdated Components"
  - 출처: [OWASP Top 10:2025 Introduction](https://top10.owasp.org/2025/0x00_2025-Introduction)
- **148행 과장**: HTTPS는 전송 중 도청·변조만 막는다
  - "만"을 빼고 "전송 중 도청·변조를 막고 접속한 서버가 맞는지 확인해 주지만, 앱 자체의 취약점은 막지 못한다"로 고친다.
  - 원문: "Authentication: The server side of the channel is always authenticated; the client side is optionally authenticated."
  - 출처: [RFC 8446 TLS 1.3](https://www.rfc-editor.org/rfc/rfc8446.html)

## 빠진 개념

- **위험(risk)의 정의: 위협이 일어날 가능성과 그때의 영향을 함께 본 것**: 3절은 취약점·위협·공격만 구분하는데 4절은 Top 10을 '위험 10가지', '위험 범주'라고 설명한다. 위험이 취약점과 어떻게 다른지 답이 없어 '취약점 하나가 아니라 위험 범주'라는 문장을 이해하기 어렵다.
  - 원문: "given the potential impact of a threat and the likelihood of that threat occurring."
  - 출처: [NIST CSRC Glossary: risk](https://csrc.nist.gov/glossary/term/risk)
- **2021판과 2025판의 번호 대응(설정 오류 A05→A02, 암호화 실패 A02→A04, 인젝션 A03→A05, 안전하지 않은 설계 A04→A06, 구성 요소 A06→공급망 실패 A03)**: 최신판이 2025판인데 노트는 2021판 번호를 쓰고, 4-1절은 바뀐 번호를 4-3절에서 짚겠다고 했지만 실제로는 일부만 나온다. 독자가 최신 자료의 A02를 암호화 실패로 잘못 읽을 수 있다.
  - 원문: "falls two spots from #2 to #4 in the ranking."
  - 출처: [OWASP Top 10:2025 Introduction](https://top10.owasp.org/2025/0x00_2025-Introduction)

## 근거를 찾지 못한 곳

- 14행: 개인정보 유출 시 개인정보보호법에 따른 책임이 생긴다

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] 취약점은 악용될 수 있는 결함이며, 있다는 것만으로 공격당했다는 뜻은 아니다 (https://csrc.nist.gov/glossary/term/vulnerability)
  - 원문: "Weakness in an information system, system security procedures, internal controls, or implementation that could be exploited..."
- [supported] 현재 최신판은 2025판이며, 이 과목은 편의상 이전 판인 2021판 번호를 쓴다 (https://owasp.org/www-project-top-ten/)
  - 원문: "The most current released version is the OWASP Top 10 2025."
- [supported] 2021판과 2025판 모두 8개는 데이터, 2개는 커뮤니티 설문으로 고른다 (https://top10.owasp.org/2025/0x00_2025-Introduction , https://top10.owasp.org/2021/A00_2021_Introduction/)
  - 원문: "Therefore, we only pick eight of the ten categories from the data because it's incomplete. / The other two categories are from the Top 10 community survey."
- [supported] 완전히 새 항목은 A10이고, A03은 2021판 A06을 공급망 전체로 넓힌 항목이다 (https://top10.owasp.org/2025/0x00_2025-Introduction)
  - 원문: "A10: "is a new category for 2025." / A03: "is an expansion of A06:2021-Vulnerable and Outdated Components to include a broader scope of compromises""
- [supported] 전송 중 도청·변조를 막고 접속한 서버가 맞는지 확인해 주지만, 앱 자체의 취약점은 막지 못한다 (https://www.rfc-editor.org/rfc/rfc8446.html)
  - 원문: "RFC 8446: "designed to prevent eavesdropping, tampering, and message forgery." / "The server side of the channel is always authenticated""
- [supported] 지울 수도 있다(무결성·가용성) (https://csrc.nist.gov/glossary/term/integrity)
  - 원문: "Guarding against improper information modification or destruction"
- [supported] 위협은 피해를 줄 수 있는 상황이나 사건까지 넓게 가리키며, 노트에서는 공격자를 예로 든다 (https://csrc.nist.gov/glossary/term/threat)
  - 원문: "Any circumstance or event with the potential to adversely impact organizational operations"
- [unverifiable] 실습은 직접 만든 환경이나 허가된 워게임 환경에서만 한다 (노트 앞 문장(본인 소유·허가 대상 예외)과의 일치. 외부 출처 없음)
- [supported] 위험(risk)은 위협이 일어날 가능성과 그때의 영향을 함께 본 것 (https://csrc.nist.gov/glossary/term/risk)
  - 원문: "(i) the adverse impacts that would arise if the circumstance or event occurs / (ii) the likelihood of occurrence."
- [supported] 2021→2025 번호 대응: A01→A01, A02→A04, A03→A05, A04→A06, A05→A02, A06→A03으로 확대, A07·A08·A09 유지, A10→A01에 통합 (https://top10.owasp.org/2025/0x00_2025-Introduction)
  - 원문: "A02 "moved up from #5 in 2021 to #2 in 2025." / A04 "falls two spots from #2 to #4" / A05 "falls two spots from #3 to #5" / A06 "slides two spots from #4 to #6" / "Server-Side Request Forgery (SSRF) has been rolled into this category.""
- [supported] 2021판도 10개 중 8개는 데이터, 2개는 커뮤니티 설문으로 선정 (https://top10.owasp.org/2021/A00_2021_Introduction/)
  - 원문: "Therefore, we only pick eight of ten categories from the data because it's incomplete. / The other two categories are from the Top 10 community survey."
