# 출처 기록: database/unit09

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `7ffe15111721`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 51 · 틀림 1 · 옛 정보 1 · 조건 빠짐 6 · 빠진 개념 3 · 그림 오류 0 · 흐름 2 · 인용 불일치 1

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 공식 | [MySQL 8.0 Reference Manual - JOIN Clause](https://dev.mysql.com/doc/refman/8.0/en/join.html) (8.0) | 11행, 29행, 48행, 49행, 56행, 70행, 77행, 122행, 136행, 193행 |
| 공식 | [MySQL 8.0 Reference Manual - Outer Join Optimization](https://dev.mysql.com/doc/refman/8.0/en/outer-join-optimization.html) (8.0) | 193행 |
| 공식 | [MySQL 8.0 Reference Manual - Nested-Loop Join Algorithms](https://dev.mysql.com/doc/refman/8.0/en/nested-loop-joins.html) (8.0) | 195행, 199행, 202행, 204행 |
| 공식 | [MySQL 8.0 Reference Manual - Hash Join Optimization](https://dev.mysql.com/doc/refman/8.0/en/hash-joins.html) (8.0) | 195행, 200행 |
| 공식 | [MySQL 8.0 Reference Manual - Outer Join Simplification](https://dev.mysql.com/doc/refman/8.0/en/outer-join-simplification.html) (8.0) | 48행, 77행 |
| 공식 | [PostgreSQL Documentation - Table Expressions](https://www.postgresql.org/docs/current/queries-table-expressions.html) (current) | 23행, 24행, 25행, 26행, 27행, 37행, 43행, 44행, 70행, 74행, 75행, 79행, 85행, 91행, 93행, 114행, 122행, 124행, 139행, 162행, 191행 |
| 공식 | [MySQL 8.0 Reference Manual - UNION Clause](https://dev.mysql.com/doc/refman/8.0/en/union.html) (8.0) | 직접 근거 아님 |
| 공식 | [MySQL 8.0 Reference Manual - Set Operations with UNION, INTERSECT, and EXCEPT](https://dev.mysql.com/doc/refman/8.0/en/set-operations.html) (8.0) | 64행 |
| 공식 | [MySQL 8.0 Reference Manual - Working with NULL Values](https://dev.mysql.com/doc/refman/8.0/en/working-with-null.html) (8.0) | 직접 근거 아님 |
| 공식 | [MySQL 8.0 Reference Manual - Comparison Functions and Operators](https://dev.mysql.com/doc/refman/8.0/en/comparison-operators.html) (8.0) | 79행, 141행 |
| 공식 | [MySQL 8.0 Reference Manual - WITH (Common Table Expressions)](https://dev.mysql.com/doc/refman/8.0/en/with.html) (8.0) | 172행, 174행 |
| 공식 | [MySQL 8.0 Reference Manual - Window Function Descriptions](https://dev.mysql.com/doc/refman/8.0/en/window-function-descriptions.html) (8.0) | 176행 |
| 공식 | [MySQL 8.0 Reference Manual - Aggregate Function Descriptions](https://dev.mysql.com/doc/refman/8.0/en/aggregate-functions.html) (8.0) | 89행, 108행 |
| 공식 | [MySQL 8.0 Reference Manual - EXPLAIN Output Format](https://dev.mysql.com/doc/refman/8.0/en/explain-output.html) (8.0) | 139행 |
| 공식 | [MySQL 8.0 Reference Manual - Flow Control Functions](https://dev.mysql.com/doc/refman/8.0/en/flow-control-functions.html) (8.0) | 50행 |

## 고칠 곳

- **77행 조건 빠짐**: 외부 조인의 **오른쪽 테이블 조건은 ON에** 써야 왼쪽 행이 남는다
  - '외부 조인'을 'LEFT JOIN'으로 좁히고, 2절의 `WHERE B.id IS NULL`처럼 짝 없는 행을 일부러 찾는 조건은 WHERE에 쓴다는 예외를 덧붙인다.
  - 원문: "If there is no matching row for the right table in the `ON` or `USING` part in a `LEFT JOIN`, a row with all columns set to `NULL` is used for the right table. You can use this fact to find rows in a table that have no counterpart in another table:"
  - 출처: [MySQL 8.0 Reference Manual - JOIN Clause](https://dev.mysql.com/doc/refman/8.0/en/join.html)
- **79행 조건 빠짐**: 조인 키가 NULL인 행은 어느 쪽과도 매칭되지 않는다
  - '`=`로 조인하면'이라는 조건을 붙인다(MySQL의 `<=>`는 NULL끼리도 짝지운다).
  - 원문: "This operator performs an equality comparison like the `=` operator, but returns `1` rather than `NULL` if both operands are `NULL`, and `0` rather than `NULL` if one operand is `NULL`."
  - 출처: [MySQL 8.0 Reference Manual - Comparison Functions and Operators](https://dev.mysql.com/doc/refman/8.0/en/comparison-operators.html)
- **79행 조건 빠짐**: INNER JOIN에서는 그 행이 사라지고, LEFT JOIN에서는 짝 없는 행으로 남는다
  - LEFT JOIN에서 남는 것은 키가 NULL인 '왼쪽' 행뿐이고, 오른쪽 테이블의 NULL 키 행은 사라진다고 밝힌다.
  - 원문: "Then, for each row in T1 that does not satisfy the join condition with any row in T2, a joined row is added with null values in columns of T2."
  - 출처: [PostgreSQL Documentation - Table Expressions](https://www.postgresql.org/docs/current/queries-table-expressions.html)
- **85행 조건 빠짐**: 조인 결과의 행 수는 **조건에 맞는 쌍의 수**다
  - INNER JOIN 기준이라고 밝히고, 외부 조인은 여기에 짝 없는 행 수가 더해진다고 적는다.
  - 원문: "Thus, the joined table always has at least one row for each row in T1."
  - 출처: [PostgreSQL Documentation - Table Expressions](https://www.postgresql.org/docs/current/queries-table-expressions.html)
- **139행 틀림**: `EXPLAIN`의 `rows` 추정치가 두 테이블 행 수의 곱처럼 커지는지 확인하고
  - `rows`는 테이블마다 따로 나오고 곱한 값으로 표시되지 않으므로, '각 행의 `rows`를 곱한 값이 지나치게 큰지 확인한다'로 고친다.
  - 원문: "You can get a good indication of how good a join is by taking the product of the values in the `rows` column of the [`EXPLAIN`] output. This should tell you roughly how many rows MySQL must examine to execute the query."
  - 출처: [MySQL 8.0 Reference Manual - EXPLAIN Output Format](https://dev.mysql.com/doc/refman/8.0/en/explain-output.html)
- **193행 조건 빠짐**: B가 A에 의존하므로 **B는 항상 A를 읽은 뒤에** 읽는다
  - '항상'에 'LEFT JOIN으로 남아 있는 한'을 붙이고, 3절처럼 INNER JOIN으로 바뀌면 B를 먼저 읽을 수도 있다고 적는다.
  - 원문: "For a `LEFT JOIN`, if the `WHERE` condition is always false for the generated `NULL` row, the `LEFT JOIN` is changed to an inner join." (문서에서 글자로 확인하지 못함)
  - 출처: [MySQL 8.0 Reference Manual - Outer Join Optimization](https://dev.mysql.com/doc/refman/8.0/en/outer-join-optimization.html)
- **195행 조건 빠짐**: MySQL은 기본적으로 **중첩 루프 조인**을 쓴다
  - 조인 키에 쓸 인덱스가 있으면 중첩 루프 조인을 쓰고, 쓸 인덱스가 없으면 8.0.18부터 해시 조인을 쓴다고 나눠 적는다.
  - 원문: "By default, MySQL (8.0.18 and later) employs hash joins whenever possible."
  - 출처: [MySQL 8.0 Reference Manual - Hash Join Optimization](https://dev.mysql.com/doc/refman/8.0/en/hash-joins.html)
- **200행 옛 정보**: 안쪽 테이블을 반복해서 읽어야 한다. 조인 키가 `=`이면 해시 조인이 대신할 수 있다
  - '8.0.20부터는 인덱스를 쓸 수 없으면 `=` 조건이 아니어도 기본으로 해시 조인을 쓴다. 그 전에는 블록 중첩 루프로 안쪽을 반복해서 읽었다'로 바꾼다.
  - 원문: "In MySQL 8.0.20 and later, it is no longer necessary for the join to contain at least one equi-join condition in order for a hash join to be used."
  - 출처: [MySQL 8.0 Reference Manual - Hash Join Optimization](https://dev.mysql.com/doc/refman/8.0/en/hash-joins.html)

## 빠진 개념

- **LEFT JOIN 뒤에 INNER JOIN을 이어 쓰면 살아남은 행이 다시 사라지는 문제**: 7절은 LEFT JOIN 두 개를 잇지만 그 이유를 말하지 않는다. 뒤쪽을 INNER JOIN으로 쓰면 주문 없는 사용자의 `o.product_id`가 NULL이라 ON이 참이 되지 않고, 3절의 WHERE와 같은 식으로 그 사용자가 빠진다. 다중 조인에서 바로 이어지는 질문이다.
  - 원문: "Because the result of any arithmetic comparison with `NULL` is also `NULL`, you cannot obtain any meaningful results from such comparisons."
  - 출처: [MySQL 8.0 Reference Manual - Working with NULL Values](https://dev.mysql.com/doc/refman/8.0/en/working-with-null.html)
- **등가 조인과 비등가 조인(범위 조건 조인)**: 1절은 조인을 '키 값이 같은 행끼리' 합치는 것으로만 소개하는데, 7절에서는 조인 키가 `=`인 경우를 따로 구분한다. ON에 `=`가 아닌 조건도 쓸 수 있다는 설명이 없어 이 구분을 이해하기 어렵다.
  - 원문: "The _`search_condition`_ used with `ON` is any conditional expression of the form that can be used in a `WHERE` clause."
  - 출처: [MySQL 8.0 Reference Manual - JOIN Clause](https://dev.mysql.com/doc/refman/8.0/en/join.html)
- **USING과 NATURAL JOIN**: 두 공식 문서가 모두 ON과 나란히 다루는 조인 조건 표기다. 특히 NATURAL JOIN은 이름이 같은 모든 컬럼으로 조인하고, 공통 컬럼이 없으면 CROSS JOIN처럼 동작해 5절의 의도치 않은 카테시안 곱과 이어진다.
  - 원문: "If there are no common column names, `NATURAL JOIN` behaves like `CROSS JOIN`."
  - 출처: [PostgreSQL Documentation - Table Expressions](https://www.postgresql.org/docs/current/queries-table-expressions.html)

## 근거를 찾지 못한 곳

- 없음

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] 쓸 인덱스가 없으면 8.0.18부터 해시 조인. 8.0.18·8.0.19는 = 조건 필요, 8.0.20부터는 = 조건이 아니어도 사용. 그 전에는 이런 경우 블록 중첩 루프 (https://dev.mysql.com/doc/refman/8.0/en/hash-joins.html)
  - 원문: "Prior to MySQL 8.0.20, a hash join could not be used if any pair of joined tables did not have at least one equi-join condition, and the slower block nested loop algorithm was employed. In MySQL 8.0.20 and later, the hash join is used in such cases"
- [overstated] 조인 키에 쓸 인덱스가 있으면 중첩 루프 조인, 없으면 8.0.18부터 해시 조인 (https://dev.mysql.com/doc/refman/8.0/en/hash-joins.html)
  - 원문: "Beginning with MySQL 8.0.18, MySQL employs a hash join for any query for which each join has an equi-join condition, and in which there are no indexes that can be applied to any join conditions"
- [supported] LEFT JOIN으로 좁히고, WHERE B.id IS NULL처럼 짝 없는 행을 찾는 조건은 WHERE에 쓴다는 예외를 덧붙임 (https://dev.mysql.com/doc/refman/8.0/en/join.html)
  - 원문: "If there is no matching row for the right table in the ON or USING part in a LEFT JOIN, a row with all columns set to NULL is used for the right table. You can use this fact to find rows in a table that have no counterpart in another table"
- [supported] EXPLAIN 각 행의 rows를 곱한 값이 지나치게 큰지 확인 (https://dev.mysql.com/doc/refman/8.0/en/explain-output.html)
  - 원문: "You can get a good indication of how good a join is by taking the product of the values in the rows column of the EXPLAIN output. This should tell you roughly how many rows MySQL must examine to execute the query."
- [not_supported] COUNT(*)도 같은 조합을 계산하므로 개발 DB의 작은 데이터에서 센다 (https://dev.mysql.com/doc/refman/8.0/en/explain-output.html (처방의 흐름 지적))
- [supported] LEFT JOIN으로 남아 있는 한 A 뒤에 읽고, INNER JOIN으로 바뀌면 B를 먼저 읽을 수도 있다 (https://dev.mysql.com/doc/refman/8.0/en/outer-join-optimization.html)
  - 원문: "Table B is set to depend on table A and all tables on which A depends. ... a table is always read after all tables on which it depends."
- [supported] = 로 조인할 때라는 조건을 붙이고, MySQL의 <=> 는 NULL끼리도 짝짓는다고 덧붙임 (https://dev.mysql.com/doc/refman/8.0/en/comparison-operators.html)
  - 원문: "This operator performs an equality comparison like the = operator, but returns 1 rather than NULL if both operands are NULL, and 0 rather than NULL if one operand is NULL."
- [supported] 남는 것은 키가 NULL인 왼쪽 행뿐이고 오른쪽 테이블의 NULL 키 행은 사라진다 (https://www.postgresql.org/docs/current/queries-table-expressions.html)
  - 원문: "First, an inner join is performed. Then, for each row in T1 that does not satisfy the join condition with any row in T2, a joined row is added with null values in columns of T2."
- [supported] INNER JOIN 기준이며, 외부 조인은 짝 없는 행 수가 더해진다 (https://www.postgresql.org/docs/current/queries-table-expressions.html)
  - 원문: "For each row R1 of T1, the joined table has a row for each row in T2 that satisfies the join condition with R1."
- [supported] ON에는 = 이외의 조건식도 쓸 수 있다(등가 조인과 비등가 조인) (https://dev.mysql.com/doc/refman/8.0/en/join.html)
  - 원문: "The search_condition used with ON is any conditional expression of the form that can be used in a WHERE clause."
- [supported] USING은 양쪽에 같은 이름으로 있는 컬럼을 나열해 조인하고, NATURAL JOIN은 이름이 같은 모든 컬럼으로 조인한다 (https://dev.mysql.com/doc/refman/8.0/en/join.html)
  - 원문: "The NATURAL [LEFT] JOIN of two tables is defined to be semantically equivalent to an INNER JOIN or a LEFT JOIN with a USING clause that names all columns that exist in both tables." (문서에서 글자로 확인하지 못함)
- [supported] NATURAL JOIN은 공통 컬럼이 없으면 CROSS JOIN처럼 동작하고(PostgreSQL 문서 기준이라고 본문에 밝힘), 컬럼이 추가되면 조인 조건이 바뀐다 (https://www.postgresql.org/docs/current/queries-table-expressions.html)
  - 원문: "If there are no common column names, NATURAL JOIN behaves like CROSS JOIN."
- [supported] LEFT JOIN 뒤를 INNER JOIN으로 이으면 NULL 키 때문에 짝 없는 왼쪽 행이 다시 사라진다 (https://dev.mysql.com/doc/refman/8.0/en/working-with-null.html (처방에 제시된 출처, 직접 조회하지 않음))
  - 원문: "Because the result of any arithmetic comparison with NULL is also NULL, you cannot obtain any meaningful results from such comparisons."
- [supported] MySQL 8.0.18부터 해시 조인, 8.0.20부터 비등가 조건에도 사용(블록 중첩 루프 대체) (https://dev.mysql.com/doc/refman/8.0/en/hash-joins.html)
  - 원문: "Beginning with MySQL 8.0.20, support for block nested loop is removed, and the server employs a hash join wherever a block nested loop would have been used previously."
