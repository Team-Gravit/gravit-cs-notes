# 출처 기록: database/unit11

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `723b73380c69`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 45 · 조건 빠짐 4 · 과장 2 · 빠진 개념 2 · 그림 오류 0 · 흐름 1 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 공식 | [MySQL 8.0 Reference Manual - Updatable and Insertable Views](https://dev.mysql.com/doc/refman/8.0/en/view-updatability.html) (8.0) | 127행, 128행, 129행, 130행, 132행, 133행, 143행, 213행 |
| 공식 | [MySQL 8.0 Reference Manual - View Processing Algorithms](https://dev.mysql.com/doc/refman/8.0/en/view-algorithms.html) (8.0) | 71행, 72행, 73행, 75행 |
| 공식 | [MySQL 8.0 Reference Manual - CREATE VIEW Statement](https://dev.mysql.com/doc/refman/8.0/en/create-view.html) (8.0) | 46행, 91행, 179행, 180행, 185행 |
| 공식 | [MySQL 8.0 Reference Manual - The View WITH CHECK OPTION Clause](https://dev.mysql.com/doc/refman/8.0/en/view-check-option.html) (8.0) | 3행, 146행, 166행, 168행, 215행 |
| 공식 | [MySQL 8.0 Reference Manual - Optimizing Derived Tables, View References, and CTEs](https://dev.mysql.com/doc/refman/8.0/en/derived-table-optimization.html) (8.0) | 85행, 89행, 90행, 93행, 108행 |
| 공식 | [PostgreSQL Documentation - CREATE VIEW](https://www.postgresql.org/docs/current/sql-createview.html) (current) | 3행, 58행, 65행, 169행, 187행 |
| 공식 | [PostgreSQL Documentation - CREATE MATERIALIZED VIEW](https://www.postgresql.org/docs/current/sql-creatematerializedview.html) (current) | 114행 |
| 공식 | [Microsoft Learn - Create Indexed Views](https://learn.microsoft.com/en-us/sql/relational-databases/views/create-indexed-views) (SQL Server 2017 이후 (sql-server-ver17 기준 페이지)) | 115행, 117행 |
| 공식 | [PostgreSQL Documentation - Dependency Tracking](https://www.postgresql.org/docs/current/ddl-depend.html) (current) | 직접 근거 아님 |
| 공식 | [MySQL 8.0 Reference Manual - DROP VIEW Statement](https://dev.mysql.com/doc/refman/8.0/en/drop-view.html) (8.0) | 54행 |
| 공식 | [MySQL 8.0 Reference Manual - ALTER VIEW Statement](https://dev.mysql.com/doc/refman/8.0/en/alter-view.html) (8.0) | 59행 |
| 공식 | [MySQL 8.0 Reference Manual - Derived Condition Pushdown Optimization](https://dev.mysql.com/doc/refman/8.0/en/derived-condition-pushdown-optimization.html) (8.0 (8.0.22 이상 기능)) | 직접 근거 아님 |
| 공식 | [MySQL 8.0 Reference Manual - Stored Object Access Control](https://dev.mysql.com/doc/refman/8.0/en/stored-objects-security.html) (8.0) | 14행 |
| 공식 | [MySQL 8.0 Reference Manual - Restrictions on Views](https://dev.mysql.com/doc/refman/8.0/en/view-restrictions.html) (8.0) | 83행, 108행, 183행, 212행 |
| 공식 | [PostgreSQL Documentation - DROP TABLE](https://www.postgresql.org/docs/current/sql-droptable.html) (current) | 181행 |
| 공식 | [MySQL 8.4 Reference Manual - Updatable and Insertable Views](https://dev.mysql.com/doc/refman/8.4/en/view-updatability.html) (8.4) | 134행 |
| 공식 | [MySQL 8.0 Reference Manual - Extended EXPLAIN Output Format](https://dev.mysql.com/doc/refman/8.0/en/explain-extended.html) (8.0) | 직접 근거 아님 |
| 공식 | [MySQL 8.0 Reference Manual - WITH (Common Table Expressions)](https://dev.mysql.com/doc/refman/8.0/en/with.html) (8.0) | 196행 |

## 고칠 곳

- **14행 조건 빠짐**: 보여 줄 컬럼만 담은 뷰에만 조회 권한을 준다
  - 뷰 권한만으로 조회되는 것은 기본값인 SQL SECURITY DEFINER일 때이고, INVOKER로 만든 뷰는 조회하는 사용자에게 기반 테이블 권한도 필요하다고 조건을 붙인다.
  - 원문: "A stored routine or view that executes in invoker security context can perform only operations for which the invoker has privileges."
  - 출처: [MySQL 8.0 Reference Manual - Stored Object Access Control](https://dev.mysql.com/doc/refman/8.0/en/stored-objects-security.html)
- **58행 조건 빠짐**: 교체할 때는 뷰에 대한 `DROP` 권한도 필요하다
  - `DROP` 권한이 필요한 것은 MySQL이고 PostgreSQL에서는 뷰의 소유자여야 한다고 구분한다.
  - 원문: "You must own the view to replace it (this includes being a member of the owning role)."
  - 출처: [PostgreSQL Documentation - CREATE VIEW](https://www.postgresql.org/docs/current/sql-createview.html)
- **91행 조건 빠짐**: SELECT 절 서브쿼리, 사용자 변수 대입
  - 뷰 정의에는 사용자 변수를 아예 쓸 수 없으므로 '사용자 변수 대입'은 이 표에서 빼거나 파생 테이블에만 해당한다고 적는다.
  - 원문: "The `SELECT` statement cannot refer to system variables or user-defined variables."
  - 출처: [MySQL 8.0 Reference Manual - CREATE VIEW Statement](https://dev.mysql.com/doc/refman/8.0/en/create-view.html)
- **168행 과장**: `LOCAL`은 이 뷰의 조건만, `CASCADED`는 아래 뷰들의 조건까지 검사한다
  - `LOCAL`은 이 뷰의 조건을 검사하고 아래 뷰의 조건은 그 뷰에도 CHECK OPTION이 있을 때만 검사하며, `CASCADED`는 아래 뷰에 CHECK OPTION이 없어도 모두 검사한다고 고친다.
  - 원문: "With `LOCAL`, the view `WHERE` clause is checked, then checking recurses to underlying views and applies the same rules."
  - 출처: [MySQL 8.0 Reference Manual - The View WITH CHECK OPTION Clause](https://dev.mysql.com/doc/refman/8.0/en/view-check-option.html)
- **181행 조건 빠짐**: 뷰는 남아 있지만 사용하면 오류가 난다
  - 이 표와 '처음 쓰는 순간 드러난다'는 설명은 MySQL 동작이며, PostgreSQL은 뷰가 참조하는 테이블의 삭제를 기본으로 거부하고 `CASCADE`를 붙이면 뷰까지 지운다고 표시한다.
  - 원문: "However, to drop a table that is referenced by a view or a foreign-key constraint of another table, `CASCADE` must be specified."
  - 출처: [PostgreSQL Documentation - DROP TABLE](https://www.postgresql.org/docs/current/sql-droptable.html)
- **187행 과장**: 아예 끝에 컬럼을 추가하는 변경만 허용한다
  - 기존 컬럼의 이름·순서·타입은 유지해야 하고 새 컬럼은 끝에만 붙일 수 있지만, `WHERE` 조건이나 계산식은 바꿀 수 있다고 고친다.
  - 원문: "The calculations giving rise to the output columns may be completely different."
  - 출처: [PostgreSQL Documentation - CREATE VIEW](https://www.postgresql.org/docs/current/sql-createview.html)

## 빠진 개념

- **뷰의 실행 권한 기준 (SQL SECURITY DEFINER / INVOKER)**: §1에서 뷰에만 권한을 주면 민감 컬럼을 가릴 수 있다고 했는데, 테이블 권한이 없는 사용자가 왜 뷰로는 조회할 수 있는지 답이 없다. 기본값 DEFINER에서는 정의자 권한으로 기반 테이블을 읽는다는 설명이 있어야 이 방법이 성립하는 조건을 알 수 있다.
  - 원문: "If the definition omits the `SQL SECURITY` characteristic, the default is definer context."
  - 출처: [MySQL 8.0 Reference Manual - Stored Object Access Control](https://dev.mysql.com/doc/refman/8.0/en/stored-objects-security.html)
- **구체화된 뷰로 바깥 조건 밀어 넣기 (파생 조건 푸시다운, MySQL 8.0.22 이상)**: 노트의 monthly_sales는 GROUP BY 때문에 병합되지 않는다. 그러면 `WHERE month = ...`를 걸어도 전체를 집계한 뒤 거르는지가 바로 이어지는 질문이다. 지금 설명만 보면 항상 전체를 먼저 구체화한다고 이해하게 된다. 조건이 밀려 들어가지 못하는 경우(LIMIT 등)도 있으므로 '가능하면'으로 적는다.
  - 원문: "When a derived table cannot be merged into the outer query (for example, if the derived table uses aggregation), pushing the outer `WHERE` condition down to the derived table should decrease the number of rows that need to be processed and thus speed up execution of the query."
  - 출처: [MySQL 8.0 Reference Manual - Derived Condition Pushdown Optimization](https://dev.mysql.com/doc/refman/8.0/en/derived-condition-pushdown-optimization.html)

## 근거를 찾지 못한 곳

- 없음

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] 뷰 권한만으로 조회되는 것은 기본값 SQL SECURITY DEFINER일 때다. INVOKER 뷰는 조회자에게 기반 테이블 권한도 필요하다. PostgreSQL은 기본이 뷰 소유자 권한이고 security_invoker를 켜면 조회자 권한을 본다 (https://dev.mysql.com/doc/refman/8.0/en/stored-objects-security.html , https://www.postgresql.org/docs/current/sql-createview.html)
  - 원문: "MySQL stored-objects-security: "If the definition omits the SQL SECURITY characteristic, the default is definer context." / "during object execution, the invoker's privileges are ignored and only the DEFINER account privileges matter." PostgreSQL: "the user of a security invoker view must have the relevant permissions on the view and its underlying base relations.""
- [supported] MySQL은 DROP 권한이 필요하고, PostgreSQL은 뷰의 소유자여야 한다 (https://dev.mysql.com/doc/refman/8.0/en/create-view.html , https://www.postgresql.org/docs/current/sql-createview.html)
  - 원문: "MySQL: "If the OR REPLACE clause is present, you must also have the DROP privilege for the view." PostgreSQL: "You must own the view to replace it (this includes being a member of the owning role).""
- [supported] LOCAL은 이 뷰의 조건을 검사하고 아래 뷰의 조건은 그 뷰에 CHECK OPTION이 있을 때만 검사한다. CASCADED는 아래 뷰에 CHECK OPTION이 없어도 모두 검사한다 (https://dev.mysql.com/doc/refman/8.0/en/view-check-option.html)
  - 원문: ""With LOCAL, the view WHERE clause is checked, then checking recurses to underlying views and applies the same rules." / "With CASCADED, the view WHERE clause is checked, then checking recurses to underlying views, adds WITH CASCADED CHECK OPTION to them" / "With no check option, the view WHERE clause is not checked""
- [supported] 이 동작은 MySQL 기준이다. PostgreSQL은 뷰가 참조하는 테이블·컬럼의 삭제를 기본으로 거부하고 CASCADE를 붙이면 뷰까지 지운다 (https://www.postgresql.org/docs/current/sql-droptable.html (처방의 인용), https://www.postgresql.org/docs/current/sql-altertable.html)
  - 원문: "DROP TABLE: "Refuse to drop the table if any objects depend on it. This is the default." / "CASCADE will remove a dependent view entirely". ALTER TABLE: "You will need to say CASCADE if anything outside the table depends on the column, for example, foreign key references or views.""
- [supported] 기존 컬럼의 이름·순서·타입은 유지해야 하고 새 컬럼은 끝에만 붙일 수 있다. WHERE 조건이나 계산식은 바꿀 수 있다 (https://www.postgresql.org/docs/current/sql-createview.html)
  - 원문: ""The new query must generate the same columns that were generated by the existing view query (that is, the same column names in the same order and with the same data types), but it may add additional columns to the end of the list. The calculations giving rise to the output columns may be completely different.""
- [supported] 뷰를 조회하는 원래 쿼리에 EXPLAIN을 걸고 SHOW WARNINGS로 다시 쓴 SQL을 본다. <derivedN> 행이 있으면 구체화된 것이다 (https://dev.mysql.com/doc/refman/8.0/en/explain-extended.html , https://dev.mysql.com/doc/refman/8.0/en/explain-output.html)
  - 원문: "explain-extended: "The Message value in SHOW WARNINGS output displays ... what the SELECT looks like after the application of rewriting and optimization rules". explain-output: "<derivedN>: The row refers to the derived table result for the row with an id value of N.""
- [supported] MySQL 뷰의 SQL SECURITY 기본값은 DEFINER이고, 이때 기반 테이블은 정의자 권한으로 읽는다 (https://dev.mysql.com/doc/refman/8.0/en/stored-objects-security.html)
  - 원문: ""If the definition omits the SQL SECURITY characteristic, the default is definer context." / "A stored object that executes in definer security context executes with the privileges of the account named by its DEFINER attribute.""
- [supported] PostgreSQL 뷰는 기본으로 소유자 권한으로 기반 테이블에 접근하고, security_invoker를 켜면 조회자 권한을 본다 (https://www.postgresql.org/docs/current/sql-createview.html)
  - 원문: ""By default, access to the underlying base relations referenced in the view is determined by the permissions of the view owner." / "If the view has the security_invoker property set to true, access to the underlying base relations is determined by the permissions of the user executing the query, rather than the view owner.""
- [supported] MySQL 8.0.22부터 파생 조건 푸시다운을 지원한다. GROUP BY 컬럼 조건은 WHERE로, 집계 값 조건은 HAVING으로 들어가며 LIMIT이 있으면 밀어 넣지 못한다 (https://dev.mysql.com/doc/refman/8.0/en/derived-condition-pushdown-optimization.html)
  - 원문: ""MySQL 8.0.22 and later supports derived condition pushdown for eligible subqueries." / "the WHERE conditions referencing those columns can be pushed down directly to the derived table." / "can be pushed down to the derived table as a HAVING condition." / "The derived table cannot use a LIMIT clause.""
- [supported] EXPLAIN의 <derivedN> 행은 파생 테이블 결과를 가리킨다 (https://dev.mysql.com/doc/refman/8.0/en/explain-output.html)
  - 원문: ""<derivedN>: The row refers to the derived table result for the row with an id value of N. A derived table may result, for example, from a subquery in the FROM clause.""
