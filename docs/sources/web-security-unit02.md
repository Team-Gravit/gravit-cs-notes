# 출처 기록: web-security/unit02

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `10fe5e1e4123`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 43 · 조건 빠짐 4 · 과장 1 · 빠진 개념 2 · 그림 오류 1 · 흐름 3 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 공식 | [OWASP SQL Injection Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html) (현행) | 88행, 115행, 139행, 164행, 185행, 191행, 194행, 196행 |
| 공식 | [OWASP Top 10:2025 A05 Injection](https://top10.owasp.org/2025/A05_2025-Injection) (2025) | 3행, 193행 |
| 공식 | [OWASP WSTG - SQL Injection (WSTG-INJT-01)](https://wstg.owasp.org/latest/11-Injection/01-SQL_Injection) (latest) | 41행, 위치 못 찾음·그림, 51행, 52행, 53행, 55행, 71행, 76행, 79행, 94행, 101행, 113행 |
| 공식 | [MySQL 8.4 Reference Manual - Comments](https://dev.mysql.com/doc/refman/8.4/en/comments.html) (8.4) | 43행 |
| 공식 | [MySQL Connector/J - Prepared Statements 속성](https://dev.mysql.com/doc/connector-j/en/connector-j-connp-props-prepared-statements.html) (현행) | 162행 |
| 공식 | [PostgreSQL - Combining Queries (UNION)](https://www.postgresql.org/docs/current/queries-union.html) (current) | 65행, 66행 |
| 공식 | [Oracle Database 23 SQL Language Reference - Selecting from the DUAL Table](https://docs.oracle.com/en/database/oracle/oracle-database/23/sqlrf/Selecting-from-the-DUAL-Table.html) (23) | 86행 |
| 공식 | [PostgreSQL - Date/Time Functions (Delaying Execution)](https://www.postgresql.org/docs/current/functions-datetime.html) (current) | 106행 |
| 공식 | [WAITFOR (Transact-SQL)](https://learn.microsoft.com/en-us/sql/t-sql/language-elements/waitfor-transact-sql) (SQL Server 현행) | 107행 |
| 공식 | [CWE-89 SQL Injection](https://cwe.mitre.org/data/definitions/89.html) (현행) | 3행 |
| 공식 | [PEP 249 - Python Database API Specification v2.0](https://peps.python.org/pep-0249/) (2.0) | 132행, 158행 |
| 공식 | [MySQL 8.4 Reference Manual - Operator Precedence](https://dev.mysql.com/doc/refman/8.4/en/operator-precedence.html) (8.4) | 41행 |
| 공식 | [MySQL 8.4 Reference Manual - Case Sensitivity in String Searches](https://dev.mysql.com/doc/refman/8.4/en/case-sensitivity.html) (8.4) | 98행 |
| 공식 | [MySQL 8.4 C API - Multiple Statement Execution Support](https://dev.mysql.com/doc/c-api/8.4/en/c-api-multiple-queries.html) (8.4) | 3행 |
| 공식 | [MySQL 8.4 C API - mysql_stmt_prepare()](https://dev.mysql.com/doc/c-api/8.4/en/mysql-stmt-prepare.html) (8.4) | 164행 |
| 공식 | [MySQL 8.4 Reference Manual - Prepared Statements](https://dev.mysql.com/doc/refman/8.4/en/sql-prepared-statements.html) (8.4) | 145행 |
| 공식 | [SQL Injection - SQL Server](https://learn.microsoft.com/en-us/sql/relational-databases/security/sql-injection) (SQL Server 현행) | 9행, 17행, 43행, 121행 |
| 공식 | [MySQL 8.4 Reference Manual - String Literals](https://dev.mysql.com/doc/refman/8.4/en/string-literals.html) (8.4) | 125행 |
| 공식 | [MySQL 8.4 Reference Manual - INFORMATION_SCHEMA Introduction](https://dev.mysql.com/doc/refman/8.4/en/information-schema-introduction.html) (8.4) | 86행 |
| 공식 | [Oracle Database Reference - ALL_TABLES / ALL_TAB_COLUMNS](https://docs.oracle.com/en/database/oracle/oracle-database/23/refrn/ALL_TABLES.html) (23) | 86행 |
| 공식 | [MySQL 8.4 Reference Manual - Miscellaneous Functions (SLEEP)](https://dev.mysql.com/doc/refman/8.4/en/miscellaneous-functions.html) (8.4) | 99행 |
| 공식 | [Java SE 21 API - PreparedStatement](https://docs.oracle.com/en/java/javase/21/docs/api/java.sql/java/sql/PreparedStatement.html) (21) | 150행 |
| 공식 | [OWASP Top 10:2021 A03 Injection](https://top10.owasp.org/A03_2021-Injection) (2021) | 직접 근거 아님 (열지 못함) |

## 고칠 곳

- **3행 조건 빠짐**: `DROP TABLE` 등을 통한 데이터 전체 삭제로 이어질 수 있다
  - SELECT 뒤에 DROP TABLE을 붙이는 공격은 드라이버·DB가 한 번에 여러 문장을 실행하도록 허용할 때(스택 쿼리)만 가능하고, MySQL은 별도 옵션을 켜야 한다는 조건을 붙인다.
  - 원문: "This capability is enabled by special options that are specified either when you connect to the server" (문서에서 글자로 확인하지 못함)
  - 출처: [MySQL 8.4 C API - Multiple Statement Execution Support](https://dev.mysql.com/doc/c-api/8.4/en/c-api-multiple-queries.html)
- **위치 못 찾음·그림 조건 빠짐**: 비밀번호 없이 admin 로그인
  - 전체 행이 반환되므로 어느 계정으로 로그인되는지는 앱이 고르는 행(보통 첫 행)에 달렸다고 밝히고, 그림 문구는 '비밀번호 없이 로그인 통과'로 바꾼다.
  - 원문: "the first row of a user table would be an administrator user."
  - 출처: [OWASP WSTG - SQL Injection (WSTG-INJT-01)](https://wstg.owasp.org/latest/11-Injection/01-SQL_Injection)
- **98행 조건 빠짐**: `AND SUBSTRING(pw,1,1) > 'm'`
  - MySQL 기본 콜레이션에서는 글자를 그대로 비교하면 대소문자가 구분되지 않으므로 `ASCII(SUBSTRING(pw,1,1)) > 109`처럼 코드 값으로 비교하는 예로 바꾼다.
  - 원문: "so nonbinary string comparisons are case-insensitive by default."
  - 출처: [MySQL 8.4 Reference Manual - Case Sensitivity in String Searches](https://dev.mysql.com/doc/refman/8.4/en/case-sensitivity.html)
- **113행 과장**: 응답 시간이 서버가 흘려 보내는 **유일한 채널**이기 때문이다
  - 응답 안에서 읽을 수 있는 남은 신호가 시간이라고 한정하고, DB가 외부로 연결을 보낼 수 있으면 대역 외(Out-of-band) 채널도 있다고 덧붙인다.
  - 원문: "Out-of-band: data is retrieved using a different channel"
  - 출처: [OWASP WSTG - SQL Injection (WSTG-INJT-01)](https://wstg.owasp.org/latest/11-Injection/01-SQL_Injection)
- **132행 조건 빠짐**: name = cursor.execute("SELECT name FROM users WHERE id=%s", (uid,)).fetchone()[0]
  - execute()의 반환값은 DB-API 표준에 정해져 있지 않아 드라이버에 따라 오류가 나므로 `cursor.execute(...)`와 `cursor.fetchone()[0]`을 두 줄로 나눈다.
  - 원문: "Return values are not defined."
  - 출처: [PEP 249 - Python Database API Specification v2.0](https://peps.python.org/pep-0249/)
- **그림 web-security/unit02/login-bypass.png**: ①의 마지막 칸 '비밀번호 없이 admin 로그인'이 본문의 '전체 행 반환'과 맞지 않는다. admin 행만 고르는 조건이 아니므로 '비밀번호 없이 로그인 통과(보통 첫 행 계정)'로 바꿔야 한다.

## 빠진 개념

- **스택 쿼리(한 번에 여러 문장 실행)**: 도입부가 DROP TABLE 삭제를 피해로 들지만 SELECT에 주입해 어떻게 DROP이 실행되는지, 언제 가능한지 설명이 없다.
  - 원문: "it may be possible to execute multiple queries in one call."
  - 출처: [OWASP WSTG - SQL Injection (WSTG-INJT-01)](https://wstg.owasp.org/latest/11-Injection/01-SQL_Injection)
- **대역 외(Out-of-band) 인젝션**: 3절이 정보를 얻는 통로를 분류하면서 응답이 아닌 별도 채널로 빼내는 부류를 빠뜨려, 시간 차이가 마지막 통로라고 오해하게 된다.
  - 원문: "Out-of-band: data is retrieved using a different channel"
  - 출처: [OWASP WSTG - SQL Injection (WSTG-INJT-01)](https://wstg.owasp.org/latest/11-Injection/01-SQL_Injection)

## 근거를 찾지 못한 곳

- 없음

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] 한 번에 여러 문장을 실행할 수 있는 환경에서만 DROP TABLE 등으로 삭제될 수 있다. MySQL은 별도 옵션을 켜야 한다 (https://dev.mysql.com/doc/c-api/8.4/en/c-api-multiple-queries.html)
  - 원문: "This capability is enabled by special options that are specified either when you connect to the server with mysql_real_connect() or after connecting by calling mysql_set_server_option()." (문서에서 글자로 확인하지 못함)
- [overstated] 어느 계정으로 로그인되는지는 앱이 고르는 행(보통 첫 행)에 달렸다는 조건을 추가 (https://wstg.owasp.org/latest/11-Injection/01-SQL_Injection)
  - 원문: "In some systems, the first row of a user table would be an administrator user."
- [supported] 응답 안에서 읽을 수 있는 남은 신호가 시간이다. DB가 외부 연결을 보낼 수 있으면 대역 외 채널도 있다 (https://wstg.owasp.org/latest/11-Injection/01-SQL_Injection)
  - 원문: "It is useful when the attacker doesn't have some answer (result, output, or error) from the application."
- [supported] AND ASCII(SUBSTRING(pw,1,1)) > 109 (MySQL 기본 콜레이션은 대소문자를 구분하지 않음) (https://dev.mysql.com/doc/refman/8.4/en/case-sensitivity.html)
  - 원문: "The default character set and collation are utf8mb4 and utf8mb4_0900_ai_ci, so nonbinary string comparisons are case-insensitive by default."
- [supported] cursor.execute(...)와 name = cursor.fetchone()[0]을 두 줄로 분리 (execute의 반환값은 표준에 정해져 있지 않음) (https://peps.python.org/pep-0249/)
  - 원문: "Return values are not defined."
- [supported] 스택 쿼리는 드라이버와 DB가 한 번의 호출로 여러 문장 실행을 허용할 때만 가능하고, MySQL은 별도 옵션을 켜야 한다 (https://dev.mysql.com/doc/c-api/8.4/en/c-api-multiple-queries.html , https://wstg.owasp.org/latest/11-Injection/01-SQL_Injection)
  - 원문: "it may be possible to execute multiple queries in one call."
- [supported] 대역 외(Out-of-band) 인젝션은 메일 같은 별도 채널로 데이터를 빼내며, DB 서버가 밖으로 보낼 수 있어야 한다 (https://wstg.owasp.org/latest/11-Injection/01-SQL_Injection)
  - 원문: "an email with the results of the query is generated and sent to the tester"
- [supported] MySQL 기본 콜레이션의 비이진 문자열 비교는 대소문자를 구분하지 않는다 (https://dev.mysql.com/doc/refman/8.4/en/case-sensitivity.html)
  - 원문: "The default character set and collation are utf8mb4 and utf8mb4_0900_ai_ci, so nonbinary string comparisons are case-insensitive by default."
- [supported] 저장된 이름 admin'--가 UPDATE에 연결되면 admin의 비밀번호가 바뀐다. MySQL이라면 admin'# 같은 형태여야 한다 (새 출처 조회 없음. 노트의 기존 사실 F18(MySQL 주석 규칙)에서 도출)
  - 원문: "In MySQL, the -- (double-dash) comment style requires the second dash to be followed by at least one whitespace or control character, such as a space or tab." (문서에서 글자로 확인하지 못함)
