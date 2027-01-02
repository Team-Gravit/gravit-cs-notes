# 출처 기록: database/unit18

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `75e69b5dfd33`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 37 · 조건 빠짐 2 · 과장 3 · 근거 못 찾음 2 · 빠진 개념 3 · 그림 오류 0 · 흐름 3 · 인용 불일치 1

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 공식 | [MySQL 8.4 Reference Manual - EXPLAIN Output Format](https://dev.mysql.com/doc/refman/8.4/en/explain-output.html) (8.4) | 68행, 76행, 77행, 78행, 79행, 81행, 91행, 92행, 93행, 94행, 95행, 96행, 98행, 206행, 223행 |
| 공식 | [MySQL 8.4 Reference Manual - The Optimizer Cost Model](https://dev.mysql.com/doc/refman/8.4/en/cost-model.html) (8.4) | 21행, 28행 |
| 공식 | [MySQL 8.4 Reference Manual - Hash Join Optimization](https://dev.mysql.com/doc/refman/8.4/en/hash-joins.html) (8.4) | 225행 |
| 공식 | [MySQL 8.4 Reference Manual - Index Hints](https://dev.mysql.com/doc/refman/8.4/en/index-hints.html) (8.4) | 241행, 242행, 243행 |
| 공식 | [MySQL 8.4 Reference Manual - Type Conversion in Expression Evaluation](https://dev.mysql.com/doc/refman/8.4/en/type-conversion.html) (8.4) | 154행, 159행 |
| 공식 | [MySQL 8.4 Reference Manual - EXPLAIN Statement](https://dev.mysql.com/doc/refman/8.4/en/explain.html) (8.4) | 259행 |
| 공식 | [MySQL 8.4 Reference Manual - Persistent Optimizer Statistics](https://dev.mysql.com/doc/refman/8.4/en/innodb-persistent-stats.html) (8.4) | 37행 |
| 공식 | [MySQL 8.4 Reference Manual - Range Optimization](https://dev.mysql.com/doc/refman/8.4/en/range-optimization.html) (8.4) | 137행, 170행, 184행 |
| 공식 | [MySQL 8.4 Reference Manual - Index Merge Optimization](https://dev.mysql.com/doc/refman/8.4/en/index-merge-optimization.html) (8.4) | 170행 |
| 공식 | [MySQL 8.4 Reference Manual - CREATE INDEX](https://dev.mysql.com/doc/refman/8.4/en/create-index.html) (8.4) | 131행 |
| 공식 | [PostgreSQL Documentation - Operator Type Resolution](https://www.postgresql.org/docs/current/typeconv-oper.html) (current) | 154행 |
| 공식 | [MySQL 8.4 Reference Manual - Multi-Range Read Optimization](https://dev.mysql.com/doc/refman/8.4/en/mrr-optimization.html) (8.4) | 192행 |
| 공식 | [Oracle Database 19c SQL Tuning Guide - Generating and Displaying Execution Plans](https://docs.oracle.com/en/database/oracle/oracle-database/19/tgsql/generating-and-displaying-execution-plans.html) (19c) | 47행 |
| 공식 | [MySQL 8.0 Reference Manual - EXPLAIN Statement](https://dev.mysql.com/doc/refman/8.0/en/explain.html) (8.0) | 81행 |
| 공식 | [MySQL 8.0 Reference Manual - CREATE INDEX](https://dev.mysql.com/doc/refman/8.0/en/create-index.html) (8.0) | 131행 |
| 공식 | [MySQL 8.4 Reference Manual - How MySQL Uses Indexes](https://dev.mysql.com/doc/refman/8.4/en/mysql-indexes.html) (8.4) | 39행, 256행 |
| 공식 | [MySQL 8.4 Reference Manual - Nested-Loop Join Algorithms](https://dev.mysql.com/doc/refman/8.4/en/nested-loop-joins.html) (8.4) | 218행 |
| 공식 | [MySQL 8.4 Reference Manual - ORDER BY Optimization](https://dev.mysql.com/doc/refman/8.4/en/order-by-optimization.html) (8.4) | 직접 근거 아님 |
| 공식 | [Oracle Database Upgrade Guide 10g Release 2 - Compatibility and changes](https://docs.oracle.com/cd/B19306_01/server.102/b14238/changes.htm) (10.2) | 21행 |
| 공식 | [MySQL 8.4 Reference Manual - Optimizing Derived Tables](https://dev.mysql.com/doc/refman/8.4/en/derived-table-optimization.html) (8.4) | 45행 |

## 고칠 곳

- **47행 과장**: 실행 계획이 바뀌는 요인은 인덱스 추가/삭제, 통계 갱신, 데이터 분포 변화이다
  - 세 가지가 전부인 것처럼 읽히므로 '대표적인 요인은'으로 바꾸고, 조건 값(바인드 값)이나 옵티마이저 설정이 달라져도 계획이 바뀔 수 있다고 덧붙인다.
  - 원문: "Bind variable types and values"
  - 출처: [Oracle Database 19c SQL Tuning Guide - Generating and Displaying Execution Plans](https://docs.oracle.com/en/database/oracle/oracle-database/19/tgsql/generating-and-displaying-execution-plans.html)
- **77행 과장**: **NULL**이면 인덱스를 전혀 사용하지 못한 것
  - '인덱스를 쓰지 않은 것(쓸 수 없거나, 써도 더 효율적이지 않다고 판단)'으로 바꿔 8절의 '비용이 더 싸면 풀 스캔을 고른다'와 맞춘다.
  - 원문: "If `key` is `NULL`, MySQL found no index to use for executing the query more efficiently."
  - 출처: [MySQL 8.4 Reference Manual - EXPLAIN Output Format](https://dev.mysql.com/doc/refman/8.4/en/explain-output.html)
- **81행 조건 빠짐**: 실제 수치가 필요하면 MySQL 8.0의 `EXPLAIN ANALYZE`로 실측값을 확인한다
  - 'MySQL 8.0.18부터'로 버전을 정확히 적는다.
  - 원문: "MySQL 8.0.18 introduces `EXPLAIN ANALYZE`, which runs a statement and produces"
  - 출처: [MySQL 8.0 Reference Manual - EXPLAIN Statement](https://dev.mysql.com/doc/refman/8.0/en/explain.html)
- **192행 과장**: 디스크 곳곳에 흩어져 있어 **건마다 랜덤 I/O**가 생긴다
  - '테이블이 크고 해당 페이지가 메모리(버퍼 풀)에 없으면 랜덤 I/O가 많이 생길 수 있다'로 조건을 붙인다.
  - 원문: "Reading rows using a range scan on a secondary index can result in many random disk accesses to the base table when the table is large and not stored in the storage engine's cache."
  - 출처: [MySQL 8.4 Reference Manual - Multi-Range Read Optimization](https://dev.mysql.com/doc/refman/8.4/en/mrr-optimization.html)
- **225행 조건 빠짐**: **Hash Join**은 인덱스를 쓸 수 없는 동등(=) 조인에 쓰인다
  - 동등 조인이 대표적인 경우라고 적고, MySQL은 동등 조건이 없는 조인이나 카티션 곱에도 해시 조인을 쓸 수 있다고 덧붙인다.
  - 원문: "It is not necessary for the join to contain at least one equi-join condition in order for a hash join to be used."
  - 출처: [MySQL 8.4 Reference Manual - Hash Join Optimization](https://dev.mysql.com/doc/refman/8.4/en/hash-joins.html)

## 빠진 개념

- **EXPLAIN ANALYZE는 쿼리를 실제로 실행한다**: 노트는 EXPLAIN을 '실제 실행 없이' 확인하는 도구로 소개한 뒤 EXPLAIN ANALYZE를 권하지만, 이쪽은 쿼리를 실행한다는 차이를 말하지 않는다. 느린 쿼리에 그대로 쓰면 그만큼 기다리고 부하도 생긴다.
  - 원문: "runs a statement and produces"
  - 출처: [MySQL 8.4 Reference Manual - EXPLAIN Statement](https://dev.mysql.com/doc/refman/8.4/en/explain.html)
- **Using filesort의 뜻과 인덱스로 정렬을 없애는 방법**: 3절과 8절에서 Using filesort를 점검하라고 하지만, 그것이 무엇이고 어떻게 없애는지 답이 없다. ORDER BY를 인덱스 순서로 처리하면 추가 정렬이 사라진다는 설명이 바로 이어져야 한다.
  - 원문: "If an index cannot be used to satisfy an `ORDER BY` clause, MySQL performs a `filesort` operation that reads table rows and sorts them."
  - 출처: [MySQL 8.4 Reference Manual - ORDER BY Optimization](https://dev.mysql.com/doc/refman/8.4/en/order-by-optimization.html)
- **인덱스 힌트를 대체할 옵티마이저 힌트**: 7절은 USE/FORCE/IGNORE INDEX만 소개하는데, 공식 문서는 이 문법이 앞으로 폐기 예정이 되고 제거될 것으로 예상하라고 안내한다. 새로 배우는 사람은 대체 방식이 있다는 것을 알아야 한다.
  - 원문: "Thus, you should expect `USE INDEX`, `FORCE INDEX`, and `IGNORE INDEX` to be deprecated in a future release of MySQL, and at some time thereafter to be removed altogether." (문서에서 글자로 확인하지 못함)
  - 출처: [MySQL 8.4 Reference Manual - Index Hints](https://dev.mysql.com/doc/refman/8.4/en/index-hints.html)

## 근거를 찾지 못한 곳

- 21행: Oracle은 10g부터 RBO를 지원 대상에서 제외해
- 154행: PostgreSQL은 문자열 컬럼과 정수를 비교하면 변환하지 않고 오류를 낸다

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] 이 셋은 대표적인 요인이고, 조건 값(바인드 값)이나 옵티마이저 설정이 달라져도 바뀔 수 있다 (https://docs.oracle.com/en/database/oracle/oracle-database/19/tgsql/generating-and-displaying-execution-plans.html (감사관 제공, 직접 열지 않음))
  - 원문: "Some factors that affect the costs include the following: Data volume and statistics / Bind variable types and values / Initialization parameters set globally or at session level"
- [supported] 테이블이 크고 해당 페이지가 버퍼 풀에 없으면 랜덤 I/O가 많이 생길 수 있다 (https://dev.mysql.com/doc/refman/8.4/en/mrr-optimization.html (감사관 제공, 직접 열지 않음))
  - 원문: "Reading rows using a range scan on a secondary index can result in many random disk accesses to the base table when the table is large and not stored in the storage engine's cache."
- [supported] 인덱스를 쓸 수 없는 동등 조인이 대표적이며, MySQL은 동등 조건 없는 조인이나 카티션 곱에도 쓸 수 있다 (https://dev.mysql.com/doc/refman/8.4/en/hash-joins.html)
  - 원문: "It is not necessary for the join to contain at least one equi-join condition in order for a hash join to be used. / A hash join is also applied for a Cartesian product—that is, when no join condition is specified"
- [supported] 인덱스를 안 쓴 것이다 (못 쓰거나 이득이 없다고 판단) (https://dev.mysql.com/doc/refman/8.4/en/explain-output.html (감사관 제공, 직접 열지 않음))
  - 원문: "If key is NULL, MySQL found no index to use for executing the query more efficiently."
- [supported] MySQL 8.0.18부터 EXPLAIN ANALYZE로 확인한다 (https://dev.mysql.com/doc/refman/8.0/en/explain.html (감사관 제공, 직접 열지 않음))
  - 원문: "MySQL 8.0.18 introduces EXPLAIN ANALYZE, which runs a statement and produces EXPLAIN output along with timing and additional, iterator-based, information about how the optimizer's expectations matched the actual execution."
- [supported] EXPLAIN ANALYZE는 쿼리를 실제로 실행한다 (https://dev.mysql.com/doc/refman/8.4/en/explain.html)
  - 원문: "EXPLAIN ANALYZE runs a statement and produces EXPLAIN output along with timing and additional, iterator-based, information"
- [supported] 인덱스로 ORDER BY를 처리하지 못하면 filesort(추가 정렬 단계)를 하며, 인덱스 앞 컬럼을 상수로 고정하고 다음 컬럼으로 정렬하면 이를 없앨 수 있다 (https://dev.mysql.com/doc/refman/8.4/en/order-by-optimization.html)
  - 원문: "If an index cannot be used to satisfy an ORDER BY clause, MySQL performs a filesort operation ... A filesort constitutes an extra sorting phase / key_part1 is constant, so all rows accessed through the index are in key_part2 order, and an index on (key_part1, key_part2) avoids sorting if the WHERE clause is selective enough"
- [supported] USE/FORCE/IGNORE INDEX는 향후 폐기 예정과 제거가 예상되며, FORCE·IGNORE INDEX를 대체하는 옵티마이저 힌트로 INDEX, NO_INDEX 등이 있다 (https://dev.mysql.com/doc/refman/8.4/en/index-hints.html)
  - 원문: "INDEX, which are equivalent to and intended to supersede FORCE INDEX index hints ... NO_INDEX optimizer hints, which are equivalent to and intended to supersede IGNORE INDEX index hints. Thus, you should expect USE INDEX, FORCE INDEX, and IGNORE INDEX to be deprecated in a future release of MySQL, and at some time thereafter to be removed altogether." (문서에서 글자로 확인하지 못함)
- [supported] 해시 테이블을 만들어 두면 다른 쪽 행마다 전체를 다시 읽지 않고 해시로 찾는다 (일반 원리 (별도 조회 없음))
  - 원문: "hash join: the right relation is first scanned and loaded into a hash table, using its join attributes as hash keys. Next the left relation is scanned and the appropriate values of every row found are used as hash keys to locate the matching rows in the table." (문서에서 글자로 확인하지 못함)
- [supported] (기존 사실 확인) Oracle 10g에서 OPTIMIZER_MODE의 RULE 값은 desupported (https://docs.oracle.com/cd/B13789_01/server.101/b10752/optimops.htm)
  - 원문: "RULE | This parameter value has been desupported."
- [supported] (기존 사실 확인) PostgreSQL은 character varying = integer 비교에서 operator does not exist 오류를 낸다 (https://www.postgresql.org/message-id/14af40510906171210x3452fdbay4f77345b41751e20@mail.gmail.com (메일링 리스트, 검색 결과로 확인, 직접 실행하지 않음))
  - 원문: "ERROR: operator does not exist: character varying = integer"
