# 출처 기록: web-security/unit09

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `b4a70757661a`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 55 · 조건 빠짐 2 · 과장 1 · 근거 못 찾음 2 · 빠진 개념 3 · 그림 오류 0 · 흐름 2 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 표준 | [NIST SP 800-63B-4 Authentication and Authenticator Management](https://pages.nist.gov/800-63-4/sp800-63b.html) (SP 800-63-4) | 30행, 46행, 122행, 127행, 129행, 139행, 140행, 141행, 142행, 143행 |
| 표준 | [개인정보의 안전성 확보조치 기준 (국가법령정보센터)](https://www.law.go.kr/행정규칙/개인정보의안전성확보조치기준) (개인정보보호위원회고시 제2026-9호, 2026. 7. 1. 시행) | 11행 |
| 표준 | [RFC 9106 Argon2](https://www.rfc-editor.org/rfc/rfc9106.txt) (RFC 9106) | 56행 |
| 표준 | [RFC 7914 scrypt](https://www.rfc-editor.org/rfc/rfc7914.txt) (RFC 7914) | 직접 근거 아님 |
| 공식 | [OWASP Password Storage Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html) (2027-01-02 열람 현재판) | 22행, 24행, 35행, 42행, 48행, 56행, 57행, 58행, 77행, 85행, 145행, 155행 |
| 공식 | [OWASP Authentication Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html) (2027-01-02 열람 현재판) | 103행, 104행, 107행, 124행, 125행, 129행, 141행 |
| 공식 | [OWASP Credential Stuffing Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Credential_Stuffing_Prevention_Cheat_Sheet.html) (2027-01-02 열람 현재판) | 9행, 117행, 118행, 126행 |
| 공식 | [pyca/bcrypt README](https://raw.githubusercontent.com/pyca/bcrypt/main/README.rst) (main 브랜치) | 69행, 73행 |
| 공식 | [Spring Security Reference - Password Storage](https://docs.spring.io/spring-security/reference/features/authentication/password-storage.html) (현재판) | 21행, 30행, 34행, 82행 |
| 공식 | [Spring Security API - BCrypt](https://docs.spring.io/spring-security/site/docs/current/api/org/springframework/security/crypto/bcrypt/BCrypt.html) (현재판) | 46행, 위치 못 찾음·그림 |
| 공식 | [OWASP Multifactor Authentication Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Multifactor_Authentication_Cheat_Sheet.html) (2027-01-02 열람 현재판) | 125행 |
| 공식 | [Python 표준 라이브러리 hmac](https://docs.python.org/3/library/hmac.html) (Python 3 현재판) | 105행 |
| 공식 | [hashcat Forum - RTX 4090 v7.0.0 benchmark](https://hashcat.net/forum/post-63595.html) (hashcat v7.0.0) | 22행 |
| 공식 | [OWASP Forgot Password Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Forgot_Password_Cheat_Sheet.html) (2027-01-02 열람 현재판) | 107행 |
| 교재 | [A Future-Adaptable Password Scheme (Provos, Mazières)](https://www.usenix.org/legacy/events/usenix99/provos/provos_html/node5.html) (USENIX 1999) | 64행 |

## 고칠 곳

- **105행 조건 빠짐**: 길이와 무관하게 전체를 끝까지 비교하는 **상수 시간 비교** 함수를 쓰고
  - 상수 시간 비교는 '어디서 처음 달라지는지와 무관하게' 끝까지 비교하는 것이며, 두 값의 길이가 다르면 길이 정보는 드러날 수 있다고 고친다.
  - 원문: "a timing attack could theoretically reveal information about the types and lengths of"
  - 출처: [Python 표준 라이브러리 hmac](https://docs.python.org/3/library/hmac.html)
- **125행 과장**: 비밀번호가 유출돼도 로그인 불가
  - 효과를 '비밀번호만으로는 로그인할 수 없게 한다'로 낮추고, 한계 칸에 실시간 피싱 중계·푸시 피로 공격·SIM 스왑으로 우회될 수 있으며 패스키(FIDO2) 같은 방식이 피싱에 강하다고 적는다.
  - 원문: "Attackers repeatedly send MFA push notifications,"
  - 출처: [OWASP Multifactor Authentication Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Multifactor_Authentication_Cheat_Sheet.html)
- **145행 조건 빠짐**: 최대 길이를 이에 맞춰 제한하거나 입력을 먼저 해시해 길이를 고정하는 등 별도 처리를 하고
  - 72바이트 상한을 기본 선택으로 두고, 먼저 해시하려면 단순 해시가 아니라 DB 밖 Pepper를 키로 한 HMAC 결과를 base64로 인코딩해 넣어야 안전하다는 조건을 붙인다.
  - 원문: "This can be dangerous because of null bytes in the hash output value and because of password shucking."
  - 출처: [OWASP Password Storage Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html)

## 빠진 개념

- **패스워드 스프레이 — 흔한 비밀번호 하나를 많은 계정에 시도하는 공격**: 8절은 공격을 두 가지로만 나누지만 OWASP는 세 가지로 구분한다. 계정당 실패가 적어 계정 잠금에 잘 걸리지 않고, 유출된 쌍 없이도 가능해 9절 블록리스트가 왜 필요한지로 바로 이어진다.
  - 원문: "Testing a single weak password against a large number of different accounts."
  - 출처: [OWASP Credential Stuffing Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Credential_Stuffing_Prevention_Cheat_Sheet.html)
- **scrypt의 위치 — Argon2id를 쓸 수 없을 때의 다음 선택**: 5절 bcrypt 행이 'Argon2·scrypt를 쓸 수 없는' 경우라고 말하지만 scrypt가 무엇이고 언제 쓰는지 설명이 없어 선택 순서가 끊긴다.
  - 원문: "While Argon2id should be the best choice for password hashing, scrypt should be used when the former is not available."
  - 출처: [OWASP Password Storage Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html)
- **이미 단순 해시로 저장된 계정을 전용 알고리즘으로 옮기는 방법**: 6절은 cost를 올리는 경우만 다루고 10절은 단순 해시에서 전용 알고리즘으로의 진화를 보여 준다. 원문을 모르는데 기존 해시를 어떻게 바꾸는지가 바로 이어지는 질문이다. 기존 해시를 새 알고리즘으로 한 번 더 감싸고, 다음 로그인 때 직접 해시로 바꾼다.
  - 원문: "Use the existing password hashes as inputs for a more secure algorithm."
  - 출처: [OWASP Password Storage Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html)

## 근거를 찾지 못한 곳

- 11행: 국내 「개인정보의 안전성 확보조치 기준」 제7조 제1항은
- 107행: 비밀번호 해시는 Salt로 무작위화되어 공격자가 앞부분을 맞춰 보낼 수 없어

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] 비밀번호만으로는 로그인할 수 없게 한다. 실시간 피싱 중계·푸시 피로 공격·SIM 스왑으로 우회될 수 있고, 패스키(FIDO2)가 피싱에 강하다. (https://cheatsheetseries.owasp.org/cheatsheets/Multifactor_Authentication_Cheat_Sheet.html)
  - 원문: "These frameworks relay authentication traffic between the user and the legitimate service / Attackers repeatedly send MFA push notifications / Attackers convince a telecommunications provider to transfer a victim's phone number / Passkeys can provide phishing-resistant MFA"
- [supported] 72바이트 상한이 기본. 먼저 해시하려면 base64(HMAC-SHA-384(비밀번호, DB 밖 Pepper))를 넣는다. 단순 해시는 널 바이트와 password shucking 위험이 있다. (https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html)
  - 원문: "so you should enforce a maximum password length of 72 bytes / This can be dangerous because of null bytes in the hash output value / bcrypt(base64(hmac-sha384(data:$password, key:$pepper)), $salt, $cost) / store the pepper not in the database"
- [supported] 어디서 처음 달라지는지와 무관하게 끝까지 비교한다. 두 값의 길이가 다르면 길이 정보는 드러날 수 있다. (https://docs.python.org/3/library/hmac.html (처방에 적힌 인용. 이번 작업에서 직접 열지는 않았습니다))
  - 원문: "avoiding content-based short circuiting behaviour / If a and b are of different lengths, or if an error occurs, a timing attack could theoretically reveal information about the types and lengths of a and b—but not their values."
- [supported] 시도 제한(8절)과 함께 설계 (노트 내부 절 번호)
  - 원문: "### 8. 로그인 공격 방어 — 시도 제한과 크리덴셜 스터핑" (문서에서 글자로 확인하지 못함)
- [supported] scrypt는 Argon2id를 쓸 수 없을 때의 선택이며 최소 설정은 N=2^17, r=8, p=1 (https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html)
  - 원문: "While Argon2id should be the best choice for password hashing, scrypt should be used when the former is not available. / N=2^17 (128 MiB), r=8 (1024 bytes), p=1"
- [supported] 기존 해시를 더 강한 알고리즘의 입력으로 감싸 저장하고, 다음 로그인 때 직접 해시로 바꾼다 (https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html)
  - 원문: "Use the existing password hashes as inputs for a more secure algorithm. / These hashes should be replaced with direct hashes of the users' passwords next time the user logs in."
- [supported] 패스워드 스프레이는 약한(흔한) 비밀번호 하나를 많은 계정에 시도하는 공격 (https://cheatsheetseries.owasp.org/cheatsheets/Credential_Stuffing_Prevention_Cheat_Sheet.html)
  - 원문: "Testing a single weak password against a large number of different accounts."
- [supported] 패스키(FIDO2)는 인증을 정상 사이트의 출처에 묶어 피싱에 강하다 (https://cheatsheetseries.owasp.org/cheatsheets/Multifactor_Authentication_Cheat_Sheet.html)
  - 원문: "Prefer phishing-resistant authenticators (FIDO2/WebAuthn), which bind authentication to the legitimate origin"
- [supported] 비밀번호 검증에도 라이브러리의 상수 시간 비교 함수를 쓴다 (처방의 권고. 연 OWASP Password Storage 요약에서는 해당 문구를 확인하지 못했습니다)
  - 원문: "Where possible, the user-supplied password should be compared to the stored password hash using a secure password comparison function provided by the language or framework / Returns in constant time, to protect against timing attacks." (문서에서 글자로 확인하지 못함)
