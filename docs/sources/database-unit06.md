# 출처 기록: database/unit06

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `8c9246c056d4`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 34 · 틀림 1 · 조건 빠짐 1 · 과장 1 · 근거 못 찾음 2 · 빠진 개념 1 · 그림 오류 0 · 흐름 3 · 인용 불일치 1

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 공식 | [MySQL 8.0 Reference Manual - ALTER TABLE Statement](https://dev.mysql.com/doc/refman/8.0/en/alter-table.html) (8.0) | 62행, 52행, 53행, 54행, 55행, 57행, 58행, 60행, 67행, 72행 |
| 공식 | [MySQL 8.0 Reference Manual - Statements That Cause an Implicit Commit](https://dev.mysql.com/doc/refman/8.0/en/implicit-commit.html) (8.0) | 16행, 80행, 84행, 147행 |
| 공식 | [MySQL 8.0 Reference Manual - TRUNCATE TABLE Statement](https://dev.mysql.com/doc/refman/8.0/en/truncate-table.html) (8.0) | 96행, 104행, 109행, 120행 |
| 공식 | [MySQL 8.0 Reference Manual - DROP TABLE Statement](https://dev.mysql.com/doc/refman/8.0/en/drop-table.html) (8.0) | 94행, 99행 |
| 공식 | [MySQL 8.0 Reference Manual - Data Type Default Values](https://dev.mysql.com/doc/refman/8.0/en/data-type-defaults.html) (8.0) | 44행, 37행 |
| 공식 | [MySQL 8.0 Reference Manual - FOREIGN KEY Constraints](https://dev.mysql.com/doc/refman/8.0/en/create-table-foreign-keys.html) (8.0) | 136행, 114행, 125행, 147행 |
| 공식 | [MySQL 8.0 Reference Manual - Atomic Data Definition Statement Support](https://dev.mysql.com/doc/refman/8.0/en/atomic-ddl.html) (8.0) | 86행 |
| 공식 | [PostgreSQL Documentation - TRUNCATE](https://www.postgresql.org/docs/current/sql-truncate.html) (current) | 16행 |
| 공식 | [PostgreSQL Documentation - ALTER TABLE](https://www.postgresql.org/docs/current/sql-altertable.html) (current) | 72행 |
| 공식 | [MySQL 8.0 Reference Manual - AUTO_INCREMENT Handling in InnoDB](https://dev.mysql.com/doc/refman/8.0/en/innodb-auto-increment-handling.html) (8.0) | 112행 |
| 공식 | [MySQL 8.0 Reference Manual - DELETE Statement](https://dev.mysql.com/doc/refman/8.0/en/delete.html) (8.0) | 108행 |
| 공식 | [MySQL 8.0 Reference Manual - DROP DATABASE Statement](https://dev.mysql.com/doc/refman/8.0/en/drop-database.html) (8.0) | 95행 |
| 공식 | [MySQL 8.0 Reference Manual - Creating and Selecting a Database](https://dev.mysql.com/doc/refman/8.0/en/creating-database.html) (8.0) | 직접 근거 아님 |
| 공식 | [MySQL 8.0 Reference Manual - DROP INDEX Statement](https://dev.mysql.com/doc/refman/8.0/en/drop-index.html) (8.0) | 직접 근거 아님 |
| 공식 | [MySQL 8.0 Reference Manual - CREATE INDEX Statement](https://dev.mysql.com/doc/refman/8.0/en/create-index.html) (8.0) | 직접 근거 아님 |
| 공식 | [MySQL 8.0 Reference Manual - Optimization and Indexes](https://dev.mysql.com/doc/refman/8.0/en/optimization-indexes.html) (8.0) | 145행 |
| 공식 | [BEGIN TRANSACTION (Transact-SQL)](https://learn.microsoft.com/en-us/sql/t-sql/language-elements/begin-transaction-transact-sql?view=sql-server-ver17) (SQL Server 2025 (ver17)) | 직접 근거 아님 |

## 고칠 곳

- **136행 틀림**: DROP INDEX idx_students_dept ON students;
  - 2절의 외래키 때문에 자동 생성된 인덱스는 idx_students_dept를 만들 때 없어질 수 있고, 그러면 이 인덱스가 외래키에 필요한 유일한 인덱스가 되어 DROP이 거부되므로 예제를 외래키와 무관한 컬럼(예: created_at)으로 바꾼다.
  - 원문: "Such an index is created on the referencing table automatically if it does not exist. This index might be silently dropped later if you create another index that can be used to enforce the foreign key constraint."
  - 출처: [MySQL 8.0 Reference Manual - FOREIGN KEY Constraints](https://dev.mysql.com/doc/refman/8.0/en/create-table-foreign-keys.html)
- **62행 조건 빠짐**: **MODIFY는 적지 않은 속성을 지운다.** 새 정의에 쓰지 않은 속성은 이어받지 않는다.
  - NOT NULL·DEFAULT·COMMENT 같은 컬럼 속성은 다시 적어야 하지만 PRIMARY KEY·UNIQUE 같은 인덱스 속성은 다시 적는 대상이 아니라는 예외를 덧붙인다.
  - 원문: "the definition must include the data type and all attributes that should apply to the new column, other than index attributes such as `PRIMARY KEY` or `UNIQUE`."
  - 출처: [MySQL 8.0 Reference Manual - ALTER TABLE Statement](https://dev.mysql.com/doc/refman/8.0/en/alter-table.html)
- **72행 과장**: 다른 DBMS에서는 문법이 다르므로 DBMS를 바꿀 때는 ALTER 문장을 다시 확인한다.
  - RENAME COLUMN은 PostgreSQL에도 같은 형태로 있으므로 '다른 DBMS에서는 문법이 다를 수 있다'로 낮추고, 다른 예로는 MODIFY(PostgreSQL은 ALTER COLUMN ... TYPE)를 든다.
  - 원문: "RENAME [ COLUMN ] column_name TO new_column_name"
  - 출처: [PostgreSQL Documentation - ALTER TABLE](https://www.postgresql.org/docs/current/sql-altertable.html)

## 빠진 개념

- **원자적 DDL(atomic DDL)과 트랜잭션 DDL의 차이**: 4절을 읽으면 'DDL을 롤백할 수 없다면 실행 도중 서버가 죽었을 때 반쯤 바뀐 상태로 남는가'라는 질문이 바로 나온다. InnoDB에서는 DDL 한 문장이 전부 반영되거나 전부 취소되지만, 사용자가 ROLLBACK으로 되돌릴 수는 없다는 구분이 필요하다.
  - 원문: "The operation is either committed, with applicable changes persisted to the data dictionary, storage engine, and binary log, or is rolled back, even if the server halts during the operation." (문서에서 글자로 확인하지 못함)
  - 출처: [MySQL 8.0 Reference Manual - Atomic Data Definition Statement Support](https://dev.mysql.com/doc/refman/8.0/en/atomic-ddl.html)

## 근거를 찾지 못한 곳

- 16행: PostgreSQL·SQL Server는 트랜잭션 안에서 실행한 DDL을 대부분 롤백할 수 있다
- 52행: 기존 행에는 컬럼의 기본값이 들어간다(지정이 없으면 NULL 허용 시 NULL)

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] 외래 키와 무관한 created_at 인덱스(idx_students_created)를 만들고 지우는 예 (https://dev.mysql.com/doc/refman/8.0/en/create-table-foreign-keys.html (처방의 인용문 기준, 직접 열지 않음))
  - 원문: "Dropping an index required by a foreign key constraint. The foreign key constraint must be removed before dropping the index."
- [supported] NOT NULL·DEFAULT·COMMENT 같은 컬럼 속성은 다시 적어야 하고, PRIMARY KEY·UNIQUE 같은 인덱스 속성은 대상이 아니다 (https://dev.mysql.com/doc/refman/8.0/en/alter-table.html)
  - 원문: "the definition must include the data type and all attributes that should apply to the new column, other than index attributes such as PRIMARY KEY or UNIQUE. Attributes present in the original definition but not specified for the new definition are not carried forward."
- [supported] 문법이 다를 수 있다. PostgreSQL은 RENAME COLUMN은 같은 형태이고 타입 변경은 ALTER COLUMN ... TYPE이다 (https://www.postgresql.org/docs/current/sql-altertable.html (처방의 인용 기준, 직접 열지 않음))
  - 원문: "RENAME [ COLUMN ] column_name TO new_column_name / ALTER [ COLUMN ] column_name [ SET DATA ] TYPE data_type"
- [supported] unit01 8절 참고 (notes/database/unit01.md의 절 제목 '8. 운영 중 스키마 변경')
  - 원문: "8. 운영 중 스키마 변경" (문서에서 글자로 확인하지 못함)
- [supported] 데이터베이스는 만든다고 자동으로 선택되지 않아 USE가 필요하다 (https://dev.mysql.com/doc/refman/8.0/en/creating-database.html (처방이 근거로 든 내용, 직접 열지 않음))
  - 원문: "Creating a database does not select it for use; you must do that explicitly."
- [not_supported] DEFAULT가 없는 NOT NULL 컬럼을 ADD하면 기존 행에는 타입의 암묵적 기본값(숫자 0, 문자열 빈 문자열)이 들어간다 (부분 확인: https://dev.mysql.com/doc/refman/8.0/en/alter-table.html 이 https://dev.mysql.com/doc/refman/8.0/en/data-type-defaults.html 을 참조함. ADD COLUMN의 기존 행을 직접 서술한 문장은 확인하지 못함)
  - 원문: "For numeric types, the default is 0 ... For string types other than ENUM, the default value is the empty string."
- [supported] MySQL 8.0의 원자적 DDL은 InnoDB 테이블의 DDL을 서버가 도중에 멈춰도 전부 반영하거나 전부 취소하며, 트랜잭션 DDL과는 다르다 (https://dev.mysql.com/doc/refman/8.0/en/atomic-ddl.html)
  - 원문: "The operation is either committed, with applicable changes persisted to the data dictionary, storage engine, and binary log, or is rolled back, even if the server halts during the operation." (문서에서 글자로 확인하지 못함)
- [supported] 기존 사실 F8(PostgreSQL·SQL Server의 DDL 롤백)은 근거를 확인해 유지. SQL Server는 스냅숏 격리에서 일부 DDL에 제한이 있고, PostgreSQL은 데이터베이스·테이블스페이스의 생성·삭제를 되돌릴 수 없어 '대부분'이 맞음 (https://wiki.postgresql.org/wiki/Transactional_DDL_in_PostgreSQL:_A_Competitive_Analysis (위키 자료, 벤더 공식 문서 아님))
  - 원문: "You can't recover from an add/drop on a database or tablespace, but all other catalog operations are reversible."
