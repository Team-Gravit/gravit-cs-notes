# 출처 기록: database/unit16

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `4145e1c65c43`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 48 · 조건 빠짐 5 · 과장 2 · 빠진 개념 2 · 그림 오류 1 · 흐름 2 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 공식 | [MySQL 8.4 Reference Manual: Aggregate Function Descriptions](https://dev.mysql.com/doc/refman/8.4/en/aggregate-functions.html) (8.4) | 13행, 14행, 15행, 19행, 21행 |
| 공식 | [MySQL 8.4 Reference Manual: MySQL Handling of GROUP BY](https://dev.mysql.com/doc/refman/8.4/en/group-by-handling.html) (8.4) | 88행, 90행, 92행, 137행, 141행 |
| 공식 | [MySQL 8.4 Reference Manual: GROUP BY Modifiers](https://dev.mysql.com/doc/refman/8.4/en/group-by-modifiers.html) (8.4) | 175행 |
| 공식 | [MySQL 8.4 Reference Manual: GROUP BY Optimization](https://dev.mysql.com/doc/refman/8.4/en/group-by-optimization.html) (8.4) | 183행 |
| 공식 | [PostgreSQL Documentation: Table Expressions](https://www.postgresql.org/docs/current/queries-table-expressions.html) (current) | 63행, 79행, 160행, 161행, 173행 |
| 공식 | [PostgreSQL Documentation: SELECT](https://www.postgresql.org/docs/current/sql-select.html) (current) | 9행, 44행, 89행, 104행, 105행, 124행, 177행 |
| 공식 | [PostgreSQL Documentation: Aggregate Functions](https://www.postgresql.org/docs/current/functions-aggregate.html) (current) | 16행, 17행, 28행, 38행, 173행 |
| 공식 | [SELECT (Transact-SQL)](https://learn.microsoft.com/en-us/sql/t-sql/queries/select-transact-sql?view=sql-server-ver17) (SQL Server 2025 (ver17)) | 98행, 142행 |
| 공식 | [MySQL 8.4 Reference Manual: SELECT Statement](https://dev.mysql.com/doc/refman/8.4/en/select.html) (8.4) | 106행, 175행 |
| 공식 | [PostgreSQL Documentation: Window Functions (Tutorial)](https://www.postgresql.org/docs/current/tutorial-window.html) (current) | 150행 |
| 공식 | [MySQL 5.7.5 Release Notes](https://dev.mysql.com/doc/relnotes/mysql/5.7/en/news-5-7-5.html) (5.7.5) | 92행 |
| 공식 | [PostgreSQL Documentation: Aggregate Functions (Tutorial)](https://www.postgresql.org/docs/current/tutorial-agg.html) (current) | 108행, 118행 |
| 공식 | [PostgreSQL Documentation: Mathematical Functions and Operators](https://www.postgresql.org/docs/current/functions-math.html) (current) | 38행 |
| 공식 | [PostgreSQL Documentation: Query Planning configuration](https://www.postgresql.org/docs/current/runtime-config-query.html) (current) | 82행, 183행 |
| 공식 | [PostgreSQL Documentation: Value Expressions (Aggregate Expressions)](https://www.postgresql.org/docs/current/sql-expressions.html) (current) | 29행, 34행, 35행, 위치 못 찾음·그림 |
| 공식 | [GROUP BY (Transact-SQL)](https://learn.microsoft.com/en-us/sql/t-sql/queries/select-group-by-transact-sql?view=sql-server-ver17) (SQL Server 2025 (ver17)) | 76행, 79행, 81행, 162행, 164행 |
| 공식 | [MySQL 8.4 Reference Manual: Working with NULL Values](https://dev.mysql.com/doc/refman/8.4/en/working-with-null.html) (8.4) | 직접 근거 아님 |
| 공식 | [Oracle AI Database New Features: SQL](https://docs.oracle.com/en/database/oracle/oracle-database/26/nfcoa/appdev_sql.html) (26) | 144행 |

## 고칠 곳

- **21행 조건 빠짐**: 입력이 비었거나 전부 NULL이면 SUM·AVG·MAX·MIN은 NULL을, COUNT는 0을 반환한다
  - 전부 NULL일 때 0을 반환하는 것은 COUNT(컬럼)이고, COUNT(*)는 그 행 수를 그대로 반환하며 입력 행이 없을 때만 0이라고 나눠 쓴다.
  - 원문: "COUNT(*) is somewhat different in that it returns a count of the number of rows retrieved, whether or not they contain `NULL` values."
  - 출처: [MySQL 8.4 Reference Manual: Aggregate Function Descriptions](https://dev.mysql.com/doc/refman/8.4/en/aggregate-functions.html)
- **38행 조건 빠짐**: `AVG(COALESCE(bonus, 0))` 또는 `SUM(bonus) / COUNT(*)`를 사용해야 한다
  - PostgreSQL처럼 정수끼리 나누면 소수부를 버리는 DB에서는 SUM(bonus) / COUNT(*)가 평균과 달라지므로, AVG(COALESCE(bonus, 0))를 기본으로 권하고 나눗셈 방식은 SUM(bonus) * 1.0 / COUNT(*)처럼 쓰라고 적는다.
  - 원문: "Division (for integral types, division truncates the result towards zero)"
  - 출처: [PostgreSQL Documentation: Mathematical Functions and Operators](https://www.postgresql.org/docs/current/functions-math.html)
- **82행 조건 빠짐**: **인덱스 활용**: 인덱스 컬럼의 왼쪽부터 맞아야 인덱스를 쓸 수 있다
  - GROUP BY에 쓴 순서가 인덱스 활용에 영향을 주는지는 DB마다 다르며, PostgreSQL은 플래너가 GROUP BY 키 순서를 인덱스에 맞춰 바꿀 수 있다고 덧붙인다.
  - 원문: "Controls if the query planner will produce a plan which will provide `GROUP BY` keys sorted in the order of keys of a child node of the plan, such as an index scan."
  - 출처: [PostgreSQL Documentation: Query Planning configuration](https://www.postgresql.org/docs/current/runtime-config-query.html)
- **88행 조건 빠짐**: SELECT 절에는 **GROUP BY에 명시한 컬럼**과 **집계 함수**만 올 수 있음
  - '그룹마다 값이 하나로 정해지는 식만 올 수 있다'를 원칙으로 쓰고, 그룹 컬럼·집계 함수가 대표이며 기본키 종속과 (MySQL의) WHERE로 한 값에 고정된 컬럼이 예외라고 적는다.
  - 원문: "MySQL also permits a nonaggregate column not named in a `GROUP BY` clause when SQL ONLY_FULL_GROUP_BY mode is enabled, provided that this column is limited to a single value"
  - 출처: [MySQL 8.4 Reference Manual: MySQL Handling of GROUP BY](https://dev.mysql.com/doc/refman/8.4/en/group-by-handling.html)
- **위치 못 찾음·그림 과장**: HAVING에서만 쓴다 (행 수는 예시)
  - 집계값은 SELECT 목록에서도 쓰므로 그림 글자를 '집계값은 GROUP BY 뒤에야 생겨서 WHERE에서는 못 쓰고 HAVING에서 쓴다'로 바꾼다.
  - 원문: "An aggregate expression can only appear in the result list or `HAVING` clause of a `SELECT` command."
  - 출처: [PostgreSQL Documentation: Value Expressions (Aggregate Expressions)](https://www.postgresql.org/docs/current/sql-expressions.html)
- **144행 과장**: MySQL의 `HAVING cnt >= 5`는 다른 DB로 옮기면 오류가 난다
  - Oracle 최신 버전처럼 HAVING 별칭을 허용하는 DB도 있으므로 'PostgreSQL·SQL Server 등으로 옮기면 오류가 난다'로 범위를 좁힌다.
  - 원문: "Additionally, the `HAVING` clause supports column aliases."
  - 출처: [Oracle AI Database New Features: SQL](https://docs.oracle.com/en/database/oracle/oracle-database/26/nfcoa/appdev_sql.html)
- **183행 조건 빠짐**: 이때 인덱스의 **왼쪽부터** 이어져야 한다 (unit14 참고)
  - GROUP BY 컬럼만으로 왼쪽부터 이어지지 않아도 빠진 앞·중간 컬럼이 WHERE에서 상수 등치 조건이면 된다고 덧붙여, 뒤의 'WHERE 등치 컬럼과 GROUP BY 컬럼을 이어' 설계하라는 조언과 연결한다.
  - 원문: "The constants from the equality conditions fill in any "gaps" in the search keys so that it is possible to form complete prefixes of the index."
  - 출처: [MySQL 8.4 Reference Manual: GROUP BY Optimization](https://dev.mysql.com/doc/refman/8.4/en/group-by-optimization.html)
- **그림 database/unit16/where-having-flow.png**: 단계와 수치는 맞다. 맨 아래 설명 '집계값은 GROUP BY 뒤에야 생겨서 HAVING에서만 쓴다'를 'WHERE에서는 못 쓰고 HAVING에서 쓴다'로 바꿔야 한다. 집계 함수는 SELECT 목록에도 쓸 수 있다.

## 빠진 개념

- **GROUP BY 컬럼에 NULL이 있으면 NULL끼리 한 그룹이 된다**: 노트는 집계 함수가 NULL을 제외한다고 강조하므로, 그룹 키가 NULL인 행도 빠진다고 오해하기 쉽다. 5절에서 소계용 NULL과 원래 데이터의 NULL을 구분하는 이유도 이것을 알아야 이해된다.
  - 원문: "If a grouping column contains `NULL` values, the Database Engine treats all `NULL` values as equal and collects them into a single group."
  - 출처: [GROUP BY (Transact-SQL)](https://learn.microsoft.com/en-us/sql/t-sql/queries/select-group-by-transact-sql?view=sql-server-ver17)
- **GROUP BY 없이 집계 함수를 쓰면 전체 행이 한 그룹이 된다**: 2절 예제는 모두 GROUP BY 없이 집계 함수를 쓰지만 왜 한 행만 나오는지 설명이 없다. HAVING만 단독으로 쓸 때의 동작도 같은 원리로 설명된다.
  - 원문: "If you use an aggregate function in a statement containing no `GROUP BY` clause, it is equivalent to grouping on all rows."
  - 출처: [MySQL 8.4 Reference Manual: Aggregate Function Descriptions](https://dev.mysql.com/doc/refman/8.4/en/aggregate-functions.html)

## 근거를 찾지 못한 곳

- 없음

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] 전부 NULL일 때 0을 반환하는 것은 COUNT(컬럼)이고, COUNT(*)는 행 수를 그대로 반환하며 입력 행이 없을 때만 0 (https://dev.mysql.com/doc/refman/8.4/en/aggregate-functions.html)
  - 원문: "COUNT(*) ... returns a count of the number of rows retrieved, whether or not they contain NULL values. / If there are no matching rows, COUNT() returns 0. / If there are no matching rows, or if expr is NULL, SUM() returns NULL."
- [supported] AVG(COALESCE(bonus, 0))를 기본으로 권하고, 정수 나눗셈이 버림인 DB에서는 SUM(bonus) * 1.0 / COUNT(*)를 씀. SQL Server는 정수 컬럼의 AVG도 정수라 AVG(COALESCE(bonus, 0) * 1.0) (https://www.postgresql.org/docs/current/functions-math.html , https://learn.microsoft.com/en-us/sql/t-sql/functions/avg-transact-sql?view=sql-server-ver17)
  - 원문: "PostgreSQL: Division (for integral types, division truncates the result towards zero), 5 / 2 → 2. SQL Server AVG: The evaluated result of expression determines the return type. int → int, decimal category (p, s) → decimal(38, max(s,6))." (문서에서 글자로 확인하지 못함)
- [supported] 그룹마다 값이 하나로 정해지는 식만 올 수 있고, 그룹 컬럼·집계 함수 외에 기본 키 함수 종속과 MySQL의 WHERE로 한 값에 고정한 컬럼이 예외 (https://dev.mysql.com/doc/refman/8.4/en/group-by-handling.html)
  - 원문: "MySQL also permits a nonaggregate column not named in a GROUP BY clause when SQL ONLY_FULL_GROUP_BY mode is enabled, provided that this column is limited to a single value. / The query is valid if name is a primary key of t or is a unique NOT NULL column."
- [overstated] 원칙은 유지하고, GROUP BY에 쓴 순서의 영향은 DB마다 다르며 PostgreSQL은 플래너가 GROUP BY 키 순서를 인덱스에 맞춰 바꿀 수 있다고 덧붙임 (https://www.postgresql.org/docs/current/runtime-config-query.html)
  - 원문: "A multicolumn B-tree index can be used with query conditions that involve any subset of the index's columns, but the index is most efficient when there are constraints on the leading (leftmost) columns." (문서에서 글자로 확인하지 못함)
- [supported] PostgreSQL·SQL Server 등으로 옮기면 오류가 난다. Oracle 최신 버전은 HAVING 별칭 허용 (https://docs.oracle.com/en/database/oracle/oracle-database/26/nfcoa/appdev_sql.html)
  - 원문: "Oracle: Additionally, the HAVING clause supports column aliases. / PostgreSQL: An output column's name can be used ... in ORDER BY and GROUP BY clauses, but not in the WHERE or HAVING clauses; there you must write out the expression instead." (문서에서 글자로 확인하지 못함)
- [supported] GROUP BY 컬럼만으로 이어지지 않아도 빠진 앞·중간 컬럼이 WHERE에서 상수 등치 조건이면 된다 (https://dev.mysql.com/doc/refman/8.4/en/group-by-optimization.html)
  - 원문: "it is sufficient that there be a constant equality condition for all columns in a query referring to parts of the key coming before or in between parts of the GROUP BY key."
- [supported] 그룹 컬럼이 NULL인 행은 NULL끼리 한 그룹이 된다 (https://learn.microsoft.com/en-us/sql/t-sql/queries/select-group-by-transact-sql?view=sql-server-ver17)
  - 원문: "If a grouping column contains NULL values, the Database Engine treats all NULL values as equal and collects them into a single group."
- [supported] GROUP BY 없이 집계 함수를 쓰면 전체 행이 한 그룹이 되고, HAVING만 써도 같다 (https://dev.mysql.com/doc/refman/8.4/en/aggregate-functions.html , https://www.postgresql.org/docs/current/sql-select.html)
  - 원문: "MySQL: If you use an aggregate function in a statement containing no GROUP BY clause, it is equivalent to grouping on all rows. / PostgreSQL: The presence of HAVING turns a query into a grouped query even if there is no GROUP BY clause. ... Such a query will emit a single row if the HAVING condition is true, zero rows if it is not true." (문서에서 글자로 확인하지 못함)
- [supported] SQL Server의 AVG는 int 입력이면 int를 반환한다 (https://learn.microsoft.com/en-us/sql/t-sql/functions/avg-transact-sql?view=sql-server-ver17)
  - 원문: "The evaluated result of expression determines the return type. (표: int → int, bigint → bigint)" (문서에서 글자로 확인하지 못함)
- [supported] MySQL은 WHERE로 한 값에 고정한 비집계 컬럼의 SELECT를 허용한다 (https://dev.mysql.com/doc/refman/8.4/en/group-by-handling.html)
  - 원문: "every such column must be limited to a single value in the WHERE clause, and all such limiting conditions must be joined by logical AND"
- [supported] PostgreSQL 플래너는 GROUP BY 키 순서를 인덱스 순서에 맞춰 바꿀 수 있다 (https://www.postgresql.org/docs/current/runtime-config-query.html)
  - 원문: "Controls if the query planner will produce a plan which will provide GROUP BY keys sorted in the order of keys of a child node of the plan, such as an index scan. ... The default value is on."
- [supported] Oracle 최신 버전은 HAVING에서 컬럼 별칭을 허용한다 (처방의 인용문 기준, 공식 페이지는 직접 열지 않음) (https://docs.oracle.com/en/database/oracle/oracle-database/26/nfcoa/appdev_sql.html)
  - 원문: "Additionally, the HAVING clause supports column aliases."
- [supported] 윈도 함수는 행을 합치지 않고 행마다 집계·순위를 붙이며, 그룹화·집계 뒤에 계산된다 (서브쿼리 예제 추가) (https://www.postgresql.org/docs/current/sql-select.html)
  - 원문: "They are allowed here because windowing occurs after grouping and aggregation."
