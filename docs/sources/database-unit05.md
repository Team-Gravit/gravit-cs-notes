# 출처 기록: database/unit05

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `a32868330970`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 41 · 조건 빠짐 5 · 과장 2 · 빠진 개념 0 · 그림 오류 0 · 흐름 2 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 공식 | [PostgreSQL Documentation: 5.5 Constraints](https://www.postgresql.org/docs/current/ddl-constraints.html) (current) | 13행, 18행, 25행, 38행, 42행, 60행, 73행, 115행, 166행, 170행, 186행, 187행, 189행 |
| 공식 | [PostgreSQL Documentation: CREATE TABLE](https://www.postgresql.org/docs/current/sql-createtable.html) (current) | 15행, 51행, 76행, 147행, 155행 |
| 공식 | [PostgreSQL Documentation: SET CONSTRAINTS](https://www.postgresql.org/docs/current/sql-set-constraints.html) (current) | 141행, 152행 |
| 공식 | [PostgreSQL Documentation: Partial Indexes](https://www.postgresql.org/docs/current/indexes-partial.html) (current) | 115행 |
| 공식 | [PostgreSQL Documentation: ROLLBACK](https://www.postgresql.org/docs/current/sql-rollback.html) (current) | 111행 |
| 공식 | [PostgreSQL Documentation: Populating a Database](https://www.postgresql.org/docs/current/populate.html) (current) | 직접 근거 아님 |
| 공식 | [MySQL 8.4 Reference Manual: FOREIGN KEY Constraints](https://dev.mysql.com/doc/refman/8.4/en/create-table-foreign-keys.html) (8.4) | 3행, 43행, 66행, 71행, 72행, 74행, 95행, 96행, 94행, 99행, 121행, 134행, 165행, 177행 |
| 공식 | [MySQL 9.7 Reference Manual: FOREIGN KEY Constraints](https://dev.mysql.com/doc/refman/9.7/en/create-table-foreign-keys.html) (9.7) | 70행, 133행, 155행 |
| 공식 | [MySQL 8.4 Reference Manual: FOREIGN KEY Constraint Differences](https://dev.mysql.com/doc/refman/8.4/en/ansi-diff-foreign-keys.html) (8.4) | 132행, 134행 |
| 공식 | [MySQL 9.7 Reference Manual: FOREIGN KEY Constraint Differences](https://dev.mysql.com/doc/refman/9.7/en/ansi-diff-foreign-keys.html) (9.7) | 140행 |
| 공식 | [MySQL 8.4 Reference Manual: CHECK Constraints](https://dev.mysql.com/doc/refman/8.4/en/create-table-check-constraints.html) (8.4) | 14행, 18행 |
| 공식 | [MySQL 8.4 Reference Manual: Data Type Default Values](https://dev.mysql.com/doc/refman/8.4/en/data-type-defaults.html) (8.4) | 26행 |
| 공식 | [SQL Server: Unique constraints and check constraints](https://learn.microsoft.com/en-us/sql/relational-databases/tables/unique-constraints-and-check-constraints) (SQL Server 2017~2025) | 32행 |

## 고칠 곳

- **43행 조건 빠짐**: 그 행을 가리키는 자식이 없어야 함
  - "기본 동작(NO ACTION·RESTRICT)에서는 그 행을 가리키는 자식이 없어야 함"으로 조건을 붙이고, CASCADE·SET NULL이면 자식이 있어도 진행된다는 것을 3절로 연결한다. (인용문을 글자로 확인하지 못함)
- **70행 조건 빠짐**: 연쇄 동작은 트리거를 실행하지 않는다 (MySQL)
  - "MySQL은 기본적으로 연쇄 동작에서 트리거를 실행하지 않는다(9.7은 enable_cascade_triggers=ON으로 켤 수 있음)"로 고치고, 4절 본문과 7절 표의 같은 단정에도 "기본 설정에서는"을 붙인다. (인용문을 글자로 확인하지 못함)
- **76행 조건 빠짐**: PostgreSQL에서 NO ACTION은 제약이 DEFERRABLE이면 트랜잭션 끝에 검사하므로
  - DEFERRABLE만으로는 여전히 문장마다 검사하므로, "DEFERRABLE로 선언하고 INITIALLY DEFERRED로 두거나 SET CONSTRAINTS ... DEFERRED로 미뤘을 때 트랜잭션 끝에 검사한다"로 고친다.
- **111행 과장**: 실수 한 번에 대량 삭제, 복구는 백업뿐
  - "커밋 전이면 ROLLBACK으로 되돌릴 수 있지만, 커밋한 뒤에는 백업 등에서 복구해야 한다"로 조건을 나눈다.
- **115행 조건 빠짐**: UNIQUE 값도 삭제 후 재사용할 수 없다는 점을
  - "일반 UNIQUE 제약이면 재사용할 수 없고, PostgreSQL은 WHERE deleted_at IS NULL 조건의 부분 유니크 인덱스로 살아 있는 행만 검사하게 할 수 있다"로 고친다.
- **132행 과장**: NOT NULL이면 첫 행을 넣을 수 없다
  - 자기 자신을 가리키는 행(id=1, parent_id=1)도 존재할 수 있으므로, "루트는 보통 parent_id를 NULL로 둔다. NOT NULL이면 루트가 자기 자신을 가리키게 해야 하고, InnoDB에서는 그런 행을 지우기도 어렵다"로 고친다. (인용문을 글자로 확인하지 못함)
- **133행 조건 빠짐**: CASCADE면 하위 전체가 같이 삭제됨
  - "MySQL은 연쇄가 15단계를 넘으면 삭제가 실패한다"는 한계를 덧붙인다. 깊은 대댓글 트리에서 실제로 걸릴 수 있다. (인용문을 글자로 확인하지 못함)

## 빠진 개념

- 없음

## 근거를 찾지 못한 곳

- 없음

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] MySQL은 기본 설정에서 연쇄 동작의 트리거를 실행하지 않는다. 9.7은 innodb_native_foreign_keys=OFF일 때 enable_cascade_triggers=ON으로 켤 수 있다. 4절과 7절에도 '기본 설정'을 붙였다 (https://dev.mysql.com/doc/refman/9.7/en/create-table-foreign-keys.html)
- [supported] DEFERRABLE로 선언하고 INITIALLY DEFERRED로 두거나 SET CONSTRAINTS ... DEFERRED로 미뤘을 때 트랜잭션 끝에 검사한다 (https://www.postgresql.org/docs/current/sql-createtable.html)
- [supported] 기본 동작(NO ACTION·RESTRICT)에서만 그렇고, CASCADE·SET NULL이면 자식이 있어도 진행된다. fk-violations 그림의 설명도 기본 동작 기준으로 고쳤다 (https://dev.mysql.com/doc/refman/8.4/en/create-table-foreign-keys.html)
- [overstated] 커밋 전이면 ROLLBACK으로 되돌릴 수 있고, 커밋한 뒤에는 백업 등에서 복구해야 한다 (https://www.postgresql.org/docs/current/sql-rollback.html (처방에 인용된 문서, 이번에 다시 열지 않음))
- [supported] 일반 UNIQUE 제약이면 재사용할 수 없고, PostgreSQL은 WHERE deleted_at IS NULL 부분 유니크 인덱스로 살아 있는 행만 검사할 수 있다 (https://www.postgresql.org/docs/current/indexes-partial.html (처방에 인용된 문서, 이번에 다시 열지 않음))
- [not_supported] 루트는 보통 NULL로 둔다. NOT NULL이면 루트가 자기 자신을 가리켜야 하고, InnoDB의 기본 동작에서는 그런 행을 지울 수 없다 (https://dev.mysql.com/doc/refman/8.4/en/ansi-diff-foreign-keys.html)
- [supported] MySQL은 연쇄가 15단계를 넘으면 삭제가 실패한다 (https://dev.mysql.com/doc/refman/9.7/en/create-table-foreign-keys.html)
- [supported] InnoDB는 FK 검사에서 확인해야 하는 부모·자식 행에 공유 락을 건다 (https://dev.mysql.com/doc/refman/8.4/en/ansi-diff-foreign-keys.html)
- [supported] SQL Server의 UNIQUE 제약은 컬럼당 NULL을 하나만 허용한다 (원래의 'DBMS마다 다를 수 있다'를 구체화) (https://learn.microsoft.com/en-us/sql/relational-databases/tables/unique-constraints-and-check-constraints)
- [supported] PostgreSQL 15부터 NULLS NOT DISTINCT로 NULL끼리도 중복으로 볼 수 있다 (https://www.postgresql.org/docs/15/ddl-constraints.html)
