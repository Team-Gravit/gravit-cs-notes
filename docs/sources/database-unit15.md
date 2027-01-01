# 출처 기록: database/unit15

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `52469dcfa4b5`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 49 · 틀림 2 · 옛 정보 1 · 조건 빠짐 5 · 근거 못 찾음 2 · 빠진 개념 0 · 그림 오류 0 · 흐름 1 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 공식 | [MySQL 8.4 Reference Manual - Statements That Cause an Implicit Commit](https://dev.mysql.com/doc/refman/8.4/en/implicit-commit.html) (8.4) | 36행, 40행, 42행, 163행 |
| 공식 | [MySQL 8.4 Reference Manual - TRUNCATE TABLE Statement](https://dev.mysql.com/doc/refman/8.4/en/truncate-table.html) (8.4) | 26행, 49행, 92행, 98행, 102행, 103행 |
| 공식 | [Oracle Database SQL Language Reference - Types of SQL Statements](https://docs.oracle.com/en/database/oracle/oracle-database/19/sqlrf/Types-of-SQL-Statements.html) (19c) | 21행, 22행, 23행, 24행, 40행, 42행, 88행 |
| 공식 | [Oracle Database Concepts - SQL](https://docs.oracle.com/en/database/oracle/oracle-database/19/cncpt/sql.html) (19c) | 3행, 11행, 12행, 13행, 86행 |
| 공식 | [Oracle Database SQL Language Reference - TRUNCATE TABLE](https://docs.oracle.com/en/database/oracle/oracle-database/19/sqlrf/TRUNCATE-TABLE.html) (19c) | 48행 |
| 공식 | [Oracle Database SQL Language Reference - SELECT](https://docs.oracle.com/en/database/oracle/oracle-database/19/sqlrf/SELECT.html) (19c) | 13행 |
| 공식 | [Oracle Database SQL Language Reference - Nulls](https://docs.oracle.com/en/database/oracle/oracle-database/19/sqlrf/Nulls.html) (19c) | 147행, 153행, 154행, 155행, 157행 |
| 공식 | [PostgreSQL Documentation - TRUNCATE](https://www.postgresql.org/docs/current/sql-truncate.html) (current) | 50행, 90행, 92행, 96행, 97행 |
| 공식 | [PostgreSQL Documentation - SELECT](https://www.postgresql.org/docs/current/sql-select.html) (current) | 112행, 137행, 139행, 141행, 149행 |
| 공식 | [TRUNCATE TABLE (Transact-SQL)](https://learn.microsoft.com/en-us/sql/t-sql/statements/truncate-table-transact-sql?view=sql-server-ver17) (SQL Server 2025 (ver17)) | 51행, 87행, 92행, 97행, 104행 |
| 공식 | [MySQL 8.4 Reference Manual - Problems with Column Aliases](https://dev.mysql.com/doc/refman/8.4/en/problems-with-alias.html) (8.4) | 141행 |
| 공식 | [MySQL 8.4 Reference Manual - Working with NULL Values](https://dev.mysql.com/doc/refman/8.4/en/working-with-null.html) (8.4) | 147행 |
| 공식 | [MySQL 8.4 Reference Manual - SAVEPOINT Statements](https://dev.mysql.com/doc/refman/8.4/en/savepoint.html) (8.4) | 59행, 76행 |
| 공식 | [MySQL 8.4 Reference Manual - START TRANSACTION, COMMIT, and ROLLBACK Statements](https://dev.mysql.com/doc/refman/8.4/en/commit.html) (8.4) | 59행 |
| 공식 | [MySQL 8.4 Reference Manual - REVOKE Statement](https://dev.mysql.com/doc/refman/8.4/en/revoke.html) (8.4) | 직접 근거 아님 |
| 공식 | [MySQL 8.4 Reference Manual - Privilege Restriction Using Partial Revokes](https://dev.mysql.com/doc/refman/8.4/en/partial-revokes.html) (8.4) | 직접 근거 아님 |
| 공식 | [MySQL 8.4 Reference Manual - GRANT Statement](https://dev.mysql.com/doc/refman/8.4/en/grant.html) (8.4) | 176행, 188행 |
| 공식 | [MySQL 8.4 Reference Manual - ALTER TABLE Statement](https://dev.mysql.com/doc/refman/8.4/en/alter-table.html) (8.4) | 184행 |
| 공식 | [MySQL 8.4 Reference Manual - Privileges Provided by MySQL](https://dev.mysql.com/doc/refman/8.4/en/privileges-provided.html) (8.4) | 179행 |
| 공식 | [MySQL 8.4 Reference Manual - DELETE Statement](https://dev.mysql.com/doc/refman/8.4/en/delete.html) (8.4) | 직접 근거 아님 |
| 공식 | [MySQL 8.4 Reference Manual - File-Per-Table Tablespaces](https://dev.mysql.com/doc/refman/8.4/en/innodb-file-per-table-tablespaces.html) (8.4) | 90행 |

## 고칠 곳

- **13행 옛 정보**: 페이징처럼 DBMS마다 다른 문법(MySQL의 `LIMIT`, Oracle의 `ROWNUM`)이 있다
  - 현재 Oracle은 `OFFSET ... FETCH` 구문도 지원하므로 Oracle 예시를 `FETCH FIRST n ROWS ONLY`(옛 방식은 `ROWNUM`)로 바꾼다.
- **42행 틀림**: MySQL은 `GRANT`·`REVOKE`·`CREATE ROLE`도 목록에 넣고
  - "DDL 말고도"의 예로 `CREATE ROLE`을 들었지만 MySQL은 이를 DDL 목록에 두므로, 계정 관리 문장인 `CREATE USER`로 바꾼다. (인용문을 글자로 확인하지 못함)
- **59행 조건 빠짐**: DML은 COMMIT 전까지 확정되지 않고, TCL로 확정·취소한다
  - MySQL은 기본이 autocommit이라 명시적 트랜잭션 안에서만 성립한다고 밝히고, 예제 첫 줄에 `START TRANSACTION;`을 넣는다(없으면 ①과 ③이 각각 바로 커밋되어 표의 ④·⑤와 결과가 달라진다). (인용문을 글자로 확인하지 못함)
- **90행 조건 빠짐**: DELETE는 행만 지워 확보한 공간을 그 테이블이 다시 쓰게 두고
  - DELETE가 비운 공간은 바로 재사용되지 않을 수 있고, PostgreSQL은 VACUUM을 거쳐야 회수된다는 조건을 덧붙인다.
- **98행 조건 빠짐**: SQL Server는 다른 테이블이 외래키로 참조하는 테이블을 TRUNCATE할 수 없다
  - SQL Server만의 제한처럼 읽히므로, MySQL InnoDB·Oracle·PostgreSQL도 기본적으로 막는다고 쓰고 PostgreSQL은 `CASCADE`로 참조 테이블까지 함께 비울 수 있다고 덧붙인다. (인용문을 글자로 확인하지 못함)
- **176행 틀림**: REVOKE DELETE ON app_db.orders FROM 'app_user'@'%';
  - DB 수준(`app_db.*`)으로 준 권한은 테이블 수준에서 일부만 뺄 수 없고 이 문장은 '해당 grant 없음' 오류가 나므로, `REVOKE DELETE ON app_db.* ...`로 같은 수준에서 회수한 뒤 DELETE가 필요한 테이블에만 따로 GRANT하도록 바꾼다. (인용문을 글자로 확인하지 못함)
- **184행 조건 빠짐**: | **마이그레이션** | CREATE·ALTER·DROP·INDEX | 배포 때만 사용 |
  - 이 네 권한만으로는 MySQL에서 ALTER TABLE이 실패하므로 INSERT를 더하고, 외래키를 만들면 REFERENCES도 필요하다고 적는다. (인용문을 글자로 확인하지 못함)
- **188행 조건 빠짐**: 계정이 DML 권한만 가졌다면 피해는 그 테이블의 데이터 조회·변조로 제한된다
  - 피해 범위는 취약한 테이블 하나가 아니라 계정이 권한을 가진 모든 테이블이므로 "권한을 받은 테이블들의 데이터 조회·변조·삭제"로 고친다(예제처럼 `app_db.*`에 주면 DB 전체다). (인용문을 글자로 확인하지 못함)

## 빠진 개념

- 없음

## 근거를 찾지 못한 곳

- 23행: | **DCL** (제어어) | GRANT, REVOKE | 사용자의 **권한** |
- 30행: SQLD·정보처리기사에서는 SELECT를 DML에 포함하는 4분류가 기본이다

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] MySQL LIMIT, Oracle FETCH FIRST n ROWS ONLY (옛 방식은 ROWNUM) (https://docs.oracle.com/en/database/oracle/oracle-database/19/sqlrf/SELECT.html)
- [supported] MySQL은 기본이 autocommit이며, START TRANSACTION으로 연 트랜잭션 안에서만 COMMIT 전까지 확정되지 않는다. 예제에 START TRANSACTION 추가 (https://dev.mysql.com/doc/refman/8.4/en/commit.html)
- [supported] GRANT·REVOKE·CREATE USER (CREATE ROLE은 MySQL의 DDL 목록에 있음) (https://dev.mysql.com/doc/refman/8.4/en/implicit-commit.html)
- [supported] REVOKE DELETE ON app_db.* 로 같은 수준에서 회수한 뒤 필요한 테이블에만 GRANT (https://dev.mysql.com/doc/refman/8.4/en/grant.html)
- [supported] SQL Server·MySQL InnoDB·Oracle·PostgreSQL 모두 기본적으로 막고, PostgreSQL은 CASCADE로 참조 테이블까지 비운다 (https://www.postgresql.org/docs/current/sql-truncate.html , https://docs.oracle.com/en/database/oracle/oracle-database/19/sqlrf/TRUNCATE-TABLE.html , https://dev.mysql.com/doc/refman/8.4/en/truncate-table.html)
- [supported] INSERT 추가. 외래 키를 만들려면 부모 테이블의 REFERENCES도 필요 (https://dev.mysql.com/doc/refman/8.4/en/alter-table.html , https://dev.mysql.com/doc/refman/8.4/en/create-table-foreign-keys.html)
- [supported] 바로 재사용되지 않을 수 있고 PostgreSQL은 VACUUM을 거쳐야 재사용된다 (https://www.postgresql.org/docs/current/routine-vacuuming.html)
- [supported] 권한을 받은 모든 테이블의 조회·변조·삭제 (app_db.*면 DB 전체) (https://dev.mysql.com/doc/refman/8.4/en/grant.html)
- [not_supported] 시험 준비에서는 관행상 그렇게 본다고 밝히고, Oracle 문서도 SELECT를 DML로 분류한다고 덧붙임 (https://docs.oracle.com/en/database/oracle/oracle-database/19/sqlrf/Types-of-SQL-Statements.html)
- [supported] MySQL은 HAVING에서 SELECT 별칭을 허용하고 PostgreSQL은 허용하지 않는다 (https://dev.mysql.com/doc/refman/8.4/en/group-by-handling.html , https://www.postgresql.org/docs/current/sql-select.html)
- [supported] MySQL의 ALTER TABLE에는 ALTER·CREATE·INSERT 권한이 필요하다 (https://dev.mysql.com/doc/refman/8.4/en/alter-table.html)
- [supported] 외래 키 생성에는 부모 테이블의 REFERENCES 권한이 필요하다 (https://dev.mysql.com/doc/refman/8.4/en/create-table-foreign-keys.html)
- [not_supported] DB 수준으로 준 권한을 테이블 수준에서 REVOKE하면 해당 grant가 없다는 오류가 난다 (https://dev.mysql.com/doc/refman/8.4/en/grant.html)
- [supported] PostgreSQL TRUNCATE는 CASCADE로 참조하는 테이블까지 함께 비울 수 있다 (https://www.postgresql.org/docs/current/sql-truncate.html)
