# 출처 기록: web-security/unit13

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `6ed31f388ad7`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 48 · 틀림 1 · 옛 정보 3 · 조건 빠짐 5 · 과장 2 · 근거 못 찾음 4 · 빠진 개념 3 · 그림 오류 0 · 흐름 3 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 공식 | [OWASP Top 10:2025 A01 Broken Access Control](https://top10.owasp.org/2025/A01_2025-Broken_Access_Control) (2025) | 3행, 11행, 150행 |
| 공식 | [OWASP Top 10:2021 A01 Broken Access Control](https://top10.owasp.org/2021/A01_2021-Broken_Access_Control) (2021) | 19행, 50행 |
| 공식 | [OWASP Authorization Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html) (현행) | 15행, 16행, 17행, 19행, 30행, 66행, 68행, 76행, 77행, 81행 |
| 공식 | [OWASP IDOR Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Insecure_Direct_Object_Reference_Prevention_Cheat_Sheet.html) (현행) | 30행, 34행, 45행, 79행 |
| 공식 | [행정기관 및 공공기관 정보시스템 구축ㆍ운영 지침 [별표 3] 소프트웨어 보안약점 기준](https://www.law.go.kr/LSW//flDownload.do?flSeq=148014109&flNm=%5B%EB%B3%84%ED%91%9C+3%5D+%EC%86%8C%ED%94%84%ED%8A%B8%EC%9B%A8%EC%96%B4+%EB%B3%B4%EC%95%88%EC%95%BD%EC%A0%90+%EA%B8%B0%EC%A4%80%28%EC%A0%9C52%EC%A1%B0+%EA%B4%80%EB%A0%A8%29&bylClsCd=200201) (구현단계 7개 유형 판(파일에 고시 번호 표시 없음)) | 87행, 91행, 92행, 93행, 94행, 95행, 96행, 97행, 99행 |
| 공식 | [행정안전부 보도자료: SW 개발단계부터 보안약점 제거(시큐어코딩) 의무화](https://www.mois.go.kr/frt/bbs/type010/commonSelectBoardArticle.do?bbsId=BBSMSTR_000000000008&nttId=28977) (2012) | 101행 |
| 공식 | [KISA 소프트웨어 개발보안 가이드 게시물](https://www.kisa.or.kr/2060204/form?postSeq=5) (2021.12.29) | 직접 근거 아님 (열지 못함) |
| 공식 | [NIST Glossary: discretionary access control](https://csrc.nist.gov/glossary/term/discretionary_access_control) (현행) | 60행, 64행 |
| 공식 | [NIST Glossary: mandatory access control](https://csrc.nist.gov/glossary/term/mandatory_access_control) (현행) | 56행, 61행, 65행 |
| 공식 | [NIST Glossary: role-based access control](https://csrc.nist.gov/glossary/term/role_based_access_control) (현행) | 62행, 66행 |
| 공식 | [CWE-639 Authorization Bypass Through User-Controlled Key](https://cwe.mitre.org/data/definitions/639.html) (현행) | 27행, 28행 |
| 공식 | [OWASP Input Validation Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html) (현행) | 78행, 107행 |
| 공식 | [OWASP SQL Injection Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html) (현행) | 107행, 142행 |
| 공식 | [OWASP Error Handling Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Error_Handling_Cheat_Sheet.html) (현행) | 127행, 128행, 129행, 132행 |
| 공식 | [OWASP Authentication Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html) (현행) | 132행 |
| 공식 | [OWASP CSRF Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html) (현행) | 144행, 152행 |
| 공식 | [OWASP Session Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html) (현행) | 145행 |
| 공식 | [OWASP Password Storage Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html) (현행) | 146행 |
| 공식 | [OWASP Clickjacking Defense Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Clickjacking_Defense_Cheat_Sheet.html) (현행) | 149행 |
| 공식 | [OWASP File Upload Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html) (현행) | 148행 |
| 공식 | [OWASP Cross Site Scripting Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html) (현행) | 143행 |
| 공식 | [Red Hat Enterprise Linux 9: Getting started with SELinux](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/html/using_selinux/getting-started-with-selinux_using-selinux) (9) | 직접 근거 아님 (열지 못함) |
| 교재 | [Ferraiolo & Kuhn, Role-Based Access Controls (1992)](https://csrc.nist.gov/groups/SNS/rbac/documents/ferraiolo-kuhn-92.pdf) (1992) | 직접 근거 아님 (열지 못함) |

## 고칠 곳

- **3행 옛 정보**: OWASP Top 10 2021에서 **1위(A01)** 다
  - 2021판 1위는 맞지만 현행 2025판에서도 1위를 유지했다는 사실을 함께 적는다.
  - 원문: "Maintaining its position at #1 in the Top Ten"
  - 출처: [OWASP Top 10:2025 A01 Broken Access Control](https://top10.owasp.org/2025/A01_2025-Broken_Access_Control)
- **11행 조건 빠짐**: 서버는 요청마다 위 그림의 관문을 차례로 확인해야 하고
  - 공개 자원은 예외이고, 보호된 자원에 대한 요청일 때 관문을 확인한다는 조건을 붙인다.
  - 원문: "Except for public resources, deny by default."
  - 출처: [OWASP Top 10:2025 A01 Broken Access Control](https://top10.owasp.org/2025/A01_2025-Broken_Access_Control)
- **19행 과장**: 접근 통제가 1위인 이유는 방어가 **자동이 아니라 직접 구현**이기 때문이다
  - OWASP 자료는 순위를 테스트·발생 데이터로 설명하므로, 직접 구현은 '1위인 이유'가 아니라 '자주 빠지는 이유'로 낮춰 쓴다.
  - 원문: "Moving up from the fifth position, 94% of applications were tested for some form of broken access control"
  - 출처: [OWASP Top 10:2021 A01 Broken Access Control](https://top10.owasp.org/2021/A01_2021-Broken_Access_Control)
- **66행 조건 빠짐**: 역할만 바꾸면 되므로 사용자가 늘어도 관리가 단순하다
  - 역할 수가 적을 때의 장점으로 한정하고, 역할이 늘거나 객체 단위 판단이 필요하면 RBAC만으로는 불리하다는 한계를 붙인다.
  - 원문: "ABAC and ReBAC should typically be preferred for application development."
  - 출처: [OWASP Authorization Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html)
- **79행 과장**: | ID를 추측 불가능한 UUID로 바꾸면 된다 | 대책이 아니다 |
  - '단독 대책이 아니다, 소유자 검사에 더하는 보조 수단이다'로 고친다.
  - 원문: "As an additional defense-in-depth measure, replace enumerable numeric identifiers with more complex, random identifiers."
  - 출처: [OWASP IDOR Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Insecure_Direct_Object_Reference_Prevention_Cheat_Sheet.html)
- **96행 틀림**: | **캡슐화** | 잘못된 세션에 의한 정보 노출, 잘못된 접근 제어자 |
  - 캡슐화의 네 항목에 '잘못된 접근 제어자'는 없으므로 '제거되지 않은 디버그 코드'나 'Private 배열 노출'로 바꾼다.
  - 원문: "제거되지 않고 남은 디버그 코드"
  - 출처: [행정기관 및 공공기관 정보시스템 구축ㆍ운영 지침 [별표 3] 소프트웨어 보안약점 기준](https://www.law.go.kr/LSW//flDownload.do?flSeq=148014109&flNm=%5B%EB%B3%84%ED%91%9C+3%5D+%EC%86%8C%ED%94%84%ED%8A%B8%EC%9B%A8%EC%96%B4+%EB%B3%B4%EC%95%88%EC%95%BD%EC%A0%90+%EA%B8%B0%EC%A4%80%28%EC%A0%9C52%EC%A1%B0+%EA%B4%80%EB%A0%A8%29&bylClsCd=200201)
- **97행 조건 빠짐**: | **API 오용** | 위험한 함수 사용, 취약한 API 호출 |
  - 두 예는 같은 항목(취약한 API 사용)이므로 하나를 'DNS 조회 결과에 의존한 보안 결정'으로 바꾼다.
  - 원문: "DNS lookup에 의존한 보안결정"
  - 출처: [행정기관 및 공공기관 정보시스템 구축ㆍ운영 지침 [별표 3] 소프트웨어 보안약점 기준](https://www.law.go.kr/LSW//flDownload.do?flSeq=148014109&flNm=%5B%EB%B3%84%ED%91%9C+3%5D+%EC%86%8C%ED%94%84%ED%8A%B8%EC%9B%A8%EC%96%B4+%EB%B3%B4%EC%95%88%EC%95%BD%EC%A0%90+%EA%B8%B0%EC%A4%80%28%EC%A0%9C52%EC%A1%B0+%EA%B4%80%EB%A0%A8%29&bylClsCd=200201)
- **143행 조건 빠짐**: | **XSS** | 출력 이스케이프, CSP | 데이터가 코드로 실행되지 않는다(unit03) |
  - CSP를 출력 이스케이프와 같은 급으로 두지 말고 '(보조) CSP'로 표시한다.
  - 원문: "should not be your primary defense mechanism."
  - 출처: [OWASP Cross Site Scripting Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html)
- **144행 조건 빠짐**: | **CSRF** | CSRF 토큰, SameSite 쿠키 |
  - SameSite는 토큰을 대신하지 않는 보조 방어라고 표시한다.
  - 원문: "SameSite is useful as a defense-in-depth control but it does not replace a proper CSRF defense in most deployments."
  - 출처: [OWASP CSRF Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html)
- **146행 옛 정보**: | **비밀번호 저장** | bcrypt + Salt + Key Stretching |
  - 핵심 방어를 'Argon2id 같은 전용 해시(솔트·반복 연산 내장), 기존 시스템은 bcrypt'로 고친다.
  - 원문: "should only be used for password storage in legacy systems where Argon2 and scrypt are not available."
  - 출처: [OWASP Password Storage Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html)
- **149행 옛 정보**: | **SSRF·리다이렉트·클릭재킹** | Allowlist, X-Frame-Options |
  - 클릭재킹 방어를 'CSP frame-ancestors(구형 브라우저용으로 X-Frame-Options 병행)'로 고친다.
  - 원문: "has been obsoleted in favor of the frame-ancestors directive"
  - 출처: [OWASP Clickjacking Defense Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Clickjacking_Defense_Cheat_Sheet.html)

## 빠진 개념

- **ABAC(속성 기반)와 ReBAC(관계 기반) 접근 통제**: 노트는 수평 문제가 역할로 풀리지 않는다고만 하고, 소유권 검사가 어떤 모델에 해당하는지 답하지 않는다. OWASP는 객체 단위 판단에 이 두 모델을 우선 권한다.
  - 원문: "ReBAC is an access control model that grants access based on the relationships between resources."
  - 출처: [OWASP Authorization Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html)
- **조회 단계에서 소유자로 범위를 좁히기와 403/404 응답 선택**: 소유자 비교를 매번 손으로 넣으면 빠뜨리기 쉽다는 §1의 문제에 이어지는 해법이다. 거부 응답이 자원의 존재를 알려 줄 수 있다는 점도 §7 정보 노출과 연결된다.
  - 원문: "If the resource's existence is sensitive, use the scoped lookup and map both cases to the same public response"
  - 출처: [OWASP IDOR Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Insecure_Direct_Object_Reference_Prevention_Cheat_Sheet.html)
- **접근 통제를 한 곳에 구현해 재사용하기**: 노트는 하나만 빠뜨려도 구멍이 된다고 하지만 누락을 줄이는 구조를 말하지 않는다.
  - 원문: "Implement access control mechanisms once and reuse them throughout the application"
  - 출처: [OWASP Top 10:2025 A01 Broken Access Control](https://top10.owasp.org/2025/A01_2025-Broken_Access_Control)

## 근거를 찾지 못한 곳

- 66행: 웹 서비스에서 가장 흔하게 쓴다
- 101행: 40억 원 이상에서 20억 원 이상으로
- 107행: 입력 데이터 검증 부재가 가장 많은 취약점의 뿌리다
- 147행: | **HTTPS 인증서** | CA 체인 검증 |

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [not_supported] 직접 구현해야 해서 검사가 자주 빠진다. 순위와 건수는 도입부에 따로 적음 (https://top10.owasp.org/2021/A01_2021-Broken_Access_Control)
- [supported] 2021에서 1위이고 2025판에서도 1위 유지 (https://top10.owasp.org/2025/A01_2025-Broken_Access_Control)
  - 원문: "Maintaining its position at #1 in the Top Ten"
- [supported] 공개 자원이 아니라면 요청마다 확인해야 한다 (https://top10.owasp.org/2025/A01_2025-Broken_Access_Control)
  - 원문: "Except for public resources, deny by default."
- [overstated] 역할 수가 적을 때 단순하며, 역할이 늘거나 객체 단위 판단이 필요하면 RBAC만으로는 불리 (https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html)
  - 원문: "this short-term benefit quickly vanishes as the scale and complexity of a system grows"
- [supported] 단독 대책이 아니며 소유자 검사에 더하는 보조 수단 (https://cheatsheetseries.owasp.org/cheatsheets/Insecure_Direct_Object_Reference_Prevention_Cheat_Sheet.html)
  - 원문: "access control is crucial even with these identifiers"
- [supported] 캡슐화: 제거되지 않은 디버그 코드 (https://www.law.go.kr/LSW//flDownload.do?flSeq=148014109&flNm=%5B%EB%B3%84%ED%91%9C+3%5D+%EC%86%8C%ED%94%84%ED%8A%B8%EC%9B%A8%EC%96%B4+%EB%B3%B4%EC%95%88%EC%95%BD%EC%A0%90+%EA%B8%B0%EC%A4%80%28%EC%A0%9C52%EC%A1%B0+%EA%B4%80%EB%A0%A8%29&bylClsCd=200201)
  - 원문: "제거되지 않고 남은 디버그 코드"
- [supported] API 오용: DNS 조회 결과에 의존한 보안 결정, 취약한 API 사용 (https://www.law.go.kr/LSW//flDownload.do?flSeq=148014109&flNm=%5B%EB%B3%84%ED%91%9C+3%5D+%EC%86%8C%ED%94%84%ED%8A%B8%EC%9B%A8%EC%96%B4+%EB%B3%B4%EC%95%88%EC%95%BD%EC%A0%90+%EA%B8%B0%EC%A4%80%28%EC%A0%9C52%EC%A1%B0+%EA%B4%80%EB%A0%A8%29&bylClsCd=200201)
  - 원문: "DNS lookup에 의존한 보안결정"
- [supported] Argon2id 같은 전용 해시(솔트·반복 연산 내장), 기존 시스템은 bcrypt (https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html)
  - 원문: "The bcrypt password hashing function should only be used for password storage in legacy systems where Argon2 and scrypt are not available."
- [overstated] CSP frame-ancestors, 구형 브라우저용 X-Frame-Options 병행 (https://cheatsheetseries.owasp.org/cheatsheets/Clickjacking_Defense_Cheat_Sheet.html)
  - 원문: "are all independent of each other, and where possible more than one of them should be implemented in order to provide defense in depth"
- [supported] 출력 이스케이프, (보조) CSP (https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html)
  - 원문: "Use a CSP as an additional layer of defense"
- [overstated] SameSite는 토큰을 대신하지 않는 보조 방어 (https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html)
  - 원문: "`SameSite` is useful as a defense-in-depth control but it does not replace a proper CSRF defense in most deployments."
- [supported] 여러 취약점의 원인이 된다 (처방의 '근거를 찾지 못한 문장' 지시(순위를 단정할 근거 없음))
  - 원문: "프로그램 입력값에 대한 검증 누락 또는 부적절한 검증, 데이터형식을 잘못 지정하여 발생하는 보안약점" (문서에서 글자로 확인하지 못함)
- [supported] ABAC는 사용자·자원 속성과 환경 조건으로, ReBAC는 사용자와 자원의 관계로 판단하며 OWASP는 애플리케이션 개발에서 대체로 RBAC보다 이 둘을 우선 권한다 (https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html)
  - 원문: "should typically be preferred for application development"
- [supported] 소유자로 범위를 좁혀 조회하고, 자원 존재가 민감하면 없는 자원과 남의 자원에 같은 404를 돌려준다 (https://cheatsheetseries.owasp.org/cheatsheets/Insecure_Direct_Object_Reference_Prevention_Cheat_Sheet.html)
  - 원문: "If the resource's existence is sensitive, use the scoped lookup and map both cases to the same public response"
- [supported] 접근 통제는 한 곳에 구현해 재사용한다(필터·미들웨어 등) (https://top10.owasp.org/2025/A01_2025-Broken_Access_Control , https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html)
  - 원문: "Implement access control mechanisms once and reuse them throughout the application"
- [supported] OWASP Top 10 2025에서도 접근 통제 실패가 1위 (https://top10.owasp.org/2025/A01_2025-Broken_Access_Control)
  - 원문: "Maintaining its position at #1 in the Top Ten"
