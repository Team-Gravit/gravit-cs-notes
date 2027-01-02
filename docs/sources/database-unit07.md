# 출처 기록: database/unit07

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `ae759626559c`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 47 · 조건 빠짐 5 · 과장 2 · 빠진 개념 1 · 그림 오류 0 · 흐름 1 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 공식 | [MySQL 8.4 Reference Manual: INSERT Statement](https://dev.mysql.com/doc/refman/8.4/en/insert.html) (8.4) | 82행, 93행, 136행 |
| 공식 | [MySQL 8.4: INSERT ... ON DUPLICATE KEY UPDATE](https://dev.mysql.com/doc/refman/8.4/en/insert-on-duplicate.html) (8.4) | 114행, 115행, 118행 |
| 공식 | [MySQL 8.4: UPDATE Statement](https://dev.mysql.com/doc/refman/8.4/en/update.html) (8.4) | 153행, 157행, 204행, 213행, 219행, 231행 |
| 공식 | [MySQL 8.4: DELETE Statement](https://dev.mysql.com/doc/refman/8.4/en/delete.html) (8.4) | 194행, 204행, 213행, 231행 |
| 공식 | [MySQL 8.4: Optimizing INSERT Statements](https://dev.mysql.com/doc/refman/8.4/en/insert-optimization.html) (8.4) | 96행, 126행, 132행 |
| 공식 | [MySQL 8.4: mysql Client Tips (Safe-Updates Mode)](https://dev.mysql.com/doc/refman/8.4/en/mysql-tips.html) (8.4) | 169행, 171행 |
| 공식 | [MySQL 8.4: Locks Set by Different SQL Statements in InnoDB](https://dev.mysql.com/doc/refman/8.4/en/innodb-locks-set.html) (8.4) | 181행 |
| 공식 | [MySQL 8.4: Comparison Functions and Operators](https://dev.mysql.com/doc/refman/8.4/en/comparison-operators.html) (8.4) | 40행, 44행, 45행, 56행, 67행 |
| 공식 | [MySQL 8.4: Transaction Isolation Levels](https://dev.mysql.com/doc/refman/8.4/en/innodb-transaction-isolation-levels.html) (8.4) | 181행 |
| 공식 | [MySQL 8.4: TRUNCATE TABLE Statement](https://dev.mysql.com/doc/refman/8.4/en/truncate-table.html) (8.4) | 196행 |
| 공식 | [MySQL 8.4: Subquery Errors](https://dev.mysql.com/doc/refman/8.4/en/subquery-errors.html) (8.4) | 231행 |
| 공식 | [PostgreSQL: Comparison Functions and Operators](https://www.postgresql.org/docs/current/functions-comparison.html) (current) | 직접 근거 아님 |
| 공식 | [MySQL 8.4: START TRANSACTION, COMMIT, and ROLLBACK](https://dev.mysql.com/doc/refman/8.4/en/commit.html) (8.4) | 168행, 175행 |
| 공식 | [MySQL 8.4: InnoDB Error Handling](https://dev.mysql.com/doc/refman/8.4/en/innodb-error-handling.html) (8.4) | 102행 |
| 공식 | [MySQL 8.4 C API: mysql_affected_rows()](https://dev.mysql.com/doc/c-api/8.4/en/mysql-affected-rows.html) (8.4) | 153행 |
| 공식 | [MySQL Connector/J: Connection Properties (useAffectedRows)](https://dev.mysql.com/doc/connector-j/en/connector-j-connp-props-connection.html) (current) | 직접 근거 아님 |
| 공식 | [MySQL 8.4: autocommit, Commit, and Rollback](https://dev.mysql.com/doc/refman/8.4/en/innodb-autocommit-commit-rollback.html) (8.4) | 181행, 213행 |
| 공식 | [MariaDB: NULL-safe equal (<=>)](https://mariadb.com/docs/server/reference/sql-structure/operators/comparison-operators/null-safe-equal) (current) | 67행 |
| 공식 | [MySQL 8.0: INSERT ... ON DUPLICATE KEY UPDATE](https://dev.mysql.com/doc/refman/8.0/en/insert-on-duplicate.html) (8.0) | 118행 |
| 공식 | [MySQL 8.4: Operator Precedence](https://dev.mysql.com/doc/refman/8.4/en/operator-precedence.html) (8.4) | 41행, 43행 |
| 공식 | [MySQL 8.4: String Comparison Functions (LIKE)](https://dev.mysql.com/doc/refman/8.4/en/string-comparison-functions.html) (8.4) | 46행 |
| 공식 | [MySQL 8.4: Comparison of B-Tree and Hash Indexes](https://dev.mysql.com/doc/refman/8.4/en/index-btree-hash.html) (8.4) | 69행 |
| 공식 | [PostgreSQL: Table Expressions (WHERE Clause)](https://www.postgresql.org/docs/current/queries-table-expressions.html) (current) | 35행 |
| 공식 | [MySQL 8.4: Working with NULL Values](https://dev.mysql.com/doc/refman/8.4/en/working-with-null.html) (8.4) | 39행, 47행, 54행 |
| 공식 | [MySQL 8.4: Point-in-Time (Incremental) Recovery](https://dev.mysql.com/doc/refman/8.4/en/point-in-time-recovery.html) (8.4) | 175행 |
| 공식 | [PostgreSQL: Sorting Rows (ORDER BY)](https://www.postgresql.org/docs/current/queries-order.html) (current) | 직접 근거 아님 |

## 고칠 곳

- **67행 과장**: 다른 DBMS에서는 쓸 수 없으니 이식성이 필요하면 `IS NULL`을 쓴다
  - MariaDB도 `<=>`를 지원하므로 "표준 SQL 문법이 아니라 지원하지 않는 DBMS가 많다. 표준 표현은 `IS NOT DISTINCT FROM`이다"로 고친다.
  - 원문: "NULL-safe equal operator. It performs an equality comparison like the = operator,"
  - 출처: [MariaDB: NULL-safe equal (<=>)](https://mariadb.com/docs/server/reference/sql-structure/operators/comparison-operators/null-safe-equal)
- **102행 조건 빠짐**: **중복 키 오류**가 나고 그 행은 들어가지 않는다
  - 바로 위에서 다중 행 INSERT를 배웠으므로, InnoDB에서는 한 행만 중복이어도 문장 전체가 롤백되어 같은 문장의 다른 행도 들어가지 않는다고 적는다.
  - 원문: "A duplicate-key error rolls back the SQL statement, if you have not specified the `IGNORE` option in your statement."
  - 출처: [MySQL 8.4: InnoDB Error Handling](https://dev.mysql.com/doc/refman/8.4/en/innodb-error-handling.html)
- **126행 과장**: 그림에서 위쪽 화살표 수가 곧 이 비용의 횟수다
  - 화살표 수(문장 수)로 줄어드는 것은 요청 전송과 파싱 비용이고, 행 삽입·인덱스 삽입은 넣는 행마다 드는 비용이라고 나눠 적는다.
  - 원문: "Inserting indexes: (1 × number of indexes)"
  - 출처: [MySQL 8.4: Optimizing INSERT Statements](https://dev.mysql.com/doc/refman/8.4/en/insert-optimization.html)
- **153행 조건 빠짐**: `UPDATE`는 **실제로 값이 바뀐 행 수**를 돌려준다
  - MySQL 서버의 기본 동작이라고 한정하고, CLIENT_FOUND_ROWS로 접속하는 드라이버(기본 설정의 Connector/J, useAffectedRows=false)는 WHERE에 맞은 행 수를 돌려주며 UPSERT의 '변화 없음'도 0이 아니라 1이 된다고 덧붙인다.
  - 원문: "If you specify the CLIENT_FOUND_ROWS flag to mysql_real_connect() when connecting to mysqld, the affected-rows value is the number of rows "found"; that is, matched by the WHERE clause." (문서에서 글자로 확인하지 못함)
  - 출처: [MySQL 8.4 C API: mysql_affected_rows()](https://dev.mysql.com/doc/c-api/8.4/en/mysql-affected-rows.html)
- **213행 조건 빠짐**: 한 번에 지우는 양이 작아서 락을 쥐는 시간이 짧고, 중간에 멈춰도 이미 끝난 묶음은 남는다
  - 묶음마다 COMMIT(또는 자동 커밋)해야 성립하며, 반복 전체를 한 트랜잭션으로 감싸면 락이 끝까지 유지되고 실패 시 모두 롤백된다고 적는다.
  - 원문: "Both COMMIT and ROLLBACK release all InnoDB locks that were set during the current transaction."
  - 출처: [MySQL 8.4: autocommit, Commit, and Rollback](https://dev.mysql.com/doc/refman/8.4/en/innodb-autocommit-commit-rollback.html)
- **213행 조건 빠짐**: `UPDATE`도 같은 방식이다.
  - UPDATE는 수정한 행이 다음 반복의 WHERE에서 빠져야(예: `WHERE status = 'OLD'`를 `'NEW'`로 변경) 하며, 그렇지 않으면 같은 행만 다시 잡혀 나머지가 수정되지 않으므로 PK 범위로 나눈다고 적는다.
  - 원문: "The statement stops as soon as it has found _`row_count`_ rows that satisfy the `WHERE` clause, whether or not they actually were changed."
  - 출처: [MySQL 8.4: UPDATE Statement](https://dev.mysql.com/doc/refman/8.4/en/update.html)
- **231행 조건 빠짐**: 문서가 소개하는 우회는 서브쿼리를 파생 테이블로 만들어 JOIN하는 것이다
  - 옵티마이저가 파생 테이블을 바깥 쿼리에 병합하면 여전히 실패할 수 있어 임시 결과로 구체화(예: `NO_MERGE` 힌트)되어야 한다는 조건을 덧붙이고 자세한 내용은 unit08로 넘긴다.
  - 원문: "this works only if you force materialization of the derived table."
  - 출처: [MySQL 8.4: UPDATE Statement](https://dev.mysql.com/doc/refman/8.4/en/update.html)

## 빠진 개념

- **SELECT 결과의 순서와 ORDER BY**: ORDER BY가 없으면 결과 순서가 보장되지 않는다는 점은 SELECT의 기본인데 설명이 없다. 5절에서는 ORDER BY와 LIMIT을 설명 없이 바로 쓴다.
  - 원문: "If sorting is not chosen, the rows will be returned in an unspecified order."
  - 출처: [PostgreSQL: Sorting Rows (ORDER BY)](https://www.postgresql.org/docs/current/queries-order.html)

## 근거를 찾지 못한 곳

- 없음

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] LIMIT은 WHERE에 맞은 행을 세므로 수정한 행이 다음 반복의 WHERE에서 빠져야 하며, 그렇지 않으면 PK 범위로 나눈다 (https://dev.mysql.com/doc/refman/8.4/en/update.html)
  - 원문: "A LIMIT clause is a rows-matched restriction. The statement stops as soon as it has found row_count rows that satisfy the WHERE clause, whether or not they actually were changed."
- [supported] InnoDB에서 IGNORE가 없으면 문장 전체가 롤백되어 다중 행 INSERT의 다른 행도 들어가지 않는다 (https://dev.mysql.com/doc/refman/8.4/en/innodb-error-handling.html)
  - 원문: "A duplicate-key error rolls back the SQL statement, if you have not specified the IGNORE option in your statement."
- [supported] MySQL 서버의 기본 동작이며, CLIENT_FOUND_ROWS로 접속하면 WHERE에 맞은 행 수를 돌려주고 UPSERT의 변화 없음은 1이 된다. Connector/J 기본값(useAffectedRows=false)이 해당한다 (https://dev.mysql.com/doc/c-api/8.4/en/mysql-affected-rows.html , https://dev.mysql.com/doc/connector-j/en/connector-j-connp-props-connection.html)
  - 원문: "For UPDATE statements, the affected-rows value by default is the number of rows actually changed. If you specify the CLIENT_FOUND_ROWS flag ... the affected-rows value is the number of rows "found"; that is, matched by the WHERE clause. / If you specify the CLIENT_FOUND_ROWS flag, the affected-rows value is 1 (not 0) if an existing row is set to its current values." (문서에서 글자로 확인하지 못함)
- [overstated] 묶음마다 COMMIT(또는 자동 커밋)해야 성립하며, 반복 전체를 한 트랜잭션으로 감싸면 락이 끝까지 유지되고 실패 시 모두 롤백된다 (https://dev.mysql.com/doc/refman/8.4/en/innodb-autocommit-commit-rollback.html (처방의 인용문 기준, 직접 열지 않음))
  - 원문: "Both COMMIT and ROLLBACK release all InnoDB locks that were set during the current transaction. / InnoDB sometimes rolls back only the statement that failed, other times it rolls back the entire transaction. / A lock wait timeout causes InnoDB to roll back the current statement"
- [overstated] 표준 SQL 문법이 아니라 지원하지 않는 DBMS가 많으며(MariaDB는 지원), 표준 표현은 IS NOT DISTINCT FROM이다 (https://mariadb.com/docs/server/reference/sql-structure/operators/comparison-operators/null-safe-equal , https://dev.mysql.com/doc/refman/8.4/en/comparison-operators.html)
  - 원문: "The <=> operator is equivalent to the standard SQL IS NOT DISTINCT FROM operator."
- [supported] 문장 수를 줄여 줄어드는 것은 요청 전송과 파싱 비용이고, 행 삽입·인덱스 삽입은 행마다 든다 (https://dev.mysql.com/doc/refman/8.4/en/insert-optimization.html (처방의 인용문 기준, 직접 열지 않음))
  - 원문: "Sending query to server: (2) / Parsing query: (2) / Inserting row: (1 × size of row) / Inserting indexes: (1 × number of indexes)"
- [supported] 파생 테이블이 바깥 쿼리에 병합되면 여전히 실패할 수 있어 NO_MERGE 힌트 등으로 구체화해야 한다 (https://dev.mysql.com/doc/refman/8.4/en/update.html)
  - 원문: "Because the optimizer tries by default to merge the derived table discounted into the outermost query block, this works only if you force materialization of the derived table. You can do this by setting the derived_merge flag of the optimizer_switch system variable to off before running the update, or by using the NO_MERGE optimizer hint"
- [supported] ORDER BY가 없으면 결과 순서가 보장되지 않고, 정렬 기본값은 ASC이며 DESC는 내림차순이다 (https://www.postgresql.org/docs/current/queries-order.html)
  - 원문: "If sorting is not chosen, the rows will be returned in an unspecified order. ... ASC order is the default."
- [supported] LIMIT n은 결과를 최대 n행만 가져온다 (일반 SQL 기본 지식 (별도 문서 조회 안 함))
  - 원문: "If a limit count is given, no more than that many rows will be returned (but possibly fewer, if the query itself yields fewer rows)." (문서에서 글자로 확인하지 못함)
- [supported] Connector/J의 useAffectedRows 기본값은 false다 (https://dev.mysql.com/doc/connector-j/en/connector-j-connp-props-connection.html)
  - 원문: "Don't set the 'CLIENT_FOUND_ROWS' flag when connecting to the server. ... Default Value | false" (문서에서 글자로 확인하지 못함)
