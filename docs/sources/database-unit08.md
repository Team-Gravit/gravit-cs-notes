# 출처 기록: database/unit08

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `b222c8aaf5de`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 40 · 틀림 2 · 조건 빠짐 3 · 과장 2 · 빠진 개념 1 · 그림 오류 0 · 흐름 3 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 공식 | [MySQL 8.4 Reference Manual - 15.2.15 Subqueries](https://dev.mysql.com/doc/refman/8.4/en/subqueries.html) (MySQL 8.4 LTS) | 3행, 38행, 37행, 39행, 47행, 50행, 238행 |
| 공식 | [MySQL 8.4 - 15.2.15.12 Restrictions on Subqueries](https://dev.mysql.com/doc/refman/8.4/en/subquery-restrictions.html) (MySQL 8.4 LTS) | 253행 |
| 공식 | [MySQL 8.4 - 15.2.15.4 Subqueries with ALL](https://dev.mysql.com/doc/refman/8.4/en/all-subqueries.html) (MySQL 8.4 LTS) | 100행, 102행, 114행, 141행, 145행, 146행 |
| 공식 | [MySQL 8.4 - 15.2.15.3 Subqueries with ANY, IN, or SOME](https://dev.mysql.com/doc/refman/8.4/en/any-in-some-subqueries.html) (MySQL 8.4 LTS) | 69행, 99행, 101행 |
| 공식 | [MySQL 8.4 - 15.2.15.8 Derived Tables](https://dev.mysql.com/doc/refman/8.4/en/derived-tables.html) (MySQL 8.4 LTS) | 49행, 199행 |
| 공식 | [MySQL 8.4 - Optimizing IN and EXISTS Subquery Predicates with Semijoin and Antijoin Transformations](https://dev.mysql.com/doc/refman/8.4/en/semijoins-antijoins.html) (MySQL 8.4 LTS) | 161행 |
| 공식 | [MySQL 8.4 - 10.2.2.4 Optimizing Derived Tables, View References, and CTEs](https://dev.mysql.com/doc/refman/8.4/en/derived-table-optimization.html) (MySQL 8.4 LTS) | 52행 |
| 공식 | [MySQL 8.4 - 15.2.15.7 Correlated Subqueries](https://dev.mysql.com/doc/refman/8.4/en/correlated-subqueries.html) (MySQL 8.4 LTS) | 49행, 155행, 232행 |
| 공식 | [MySQL 8.4 - 15.2.15.1 The Subquery as Scalar Operand](https://dev.mysql.com/doc/refman/8.4/en/scalar-subqueries.html) (MySQL 8.4 LTS) | 64행, 220행 |
| 공식 | [MySQL 8.4 - 15.2.15.10 Subquery Errors](https://dev.mysql.com/doc/refman/8.4/en/subquery-errors.html) (MySQL 8.4 LTS) | 52행, 75행 |
| 공식 | [ORDER BY Clause (Transact-SQL)](https://learn.microsoft.com/en-us/sql/t-sql/queries/select-order-by-clause-transact-sql?view=sql-server-ver17) (SQL Server 2025 (ver17)) | 52행 |
| 공식 | [MySQL 8.4 - 15.2.15.6 Subqueries with EXISTS or NOT EXISTS](https://dev.mysql.com/doc/refman/8.4/en/exists-and-not-exists-subqueries.html) (MySQL 8.4 LTS) | 103행, 132행 |
| 공식 | [MySQL 8.4 - 15.2.15.2 Comparisons Using Subqueries](https://dev.mysql.com/doc/refman/8.4/en/comparisons-using-subqueries.html) (MySQL 8.4 LTS) | 68행 |
| 공식 | [MySQL 8.4 - Working with NULL Values](https://dev.mysql.com/doc/refman/8.4/en/working-with-null.html) (MySQL 8.4 LTS) | 직접 근거 아님 |
| 공식 | [MySQL 8.4 - 15.2.20 WITH (Common Table Expressions)](https://dev.mysql.com/doc/refman/8.4/en/with.html) (MySQL 8.4 LTS) | 212행, 213행 |
| 공식 | [MySQL 8.4 - Window Function Concepts and Syntax](https://dev.mysql.com/doc/refman/8.4/en/window-functions-usage.html) (MySQL 8.4 LTS) | 176행, 191행 |
| 공식 | [MySQL 8.4 - Comparison Functions and Operators](https://dev.mysql.com/doc/refman/8.4/en/comparison-operators.html) (MySQL 8.4 LTS) | 88행, 120행, 137행 |
| 공식 | [MySQL 8.4 - Aggregate Function Descriptions](https://dev.mysql.com/doc/refman/8.4/en/aggregate-functions.html) (MySQL 8.4 LTS) | 146행 |
| 공식 | [MySQL 8.4 - Logical Operators](https://dev.mysql.com/doc/refman/8.4/en/logical-operators.html) (MySQL 8.4 LTS) | 120행, 124행 |
| 공식 | [Oracle Database 19c SQL Language Reference - Using Subqueries](https://docs.oracle.com/en/database/oracle/oracle-database/19/sqlrf/Using-Subqueries.html) (Oracle 19c) | 62행, 63행 |
| 공식 | [PostgreSQL - SELECT](https://www.postgresql.org/docs/current/sql-select.html) (current) | 직접 근거 아님 |
| 공식 | [MySQL 8.4 - Problems with NULL Values](https://dev.mysql.com/doc/refman/8.4/en/problems-with-null.html) (MySQL 8.4 LTS) | 193행 |

## 고칠 곳

- **49행 조건 빠짐**: **안쪽은 바깥 컬럼을 쓸 수 있고, 바깥은 안쪽 컬럼을 못 쓴다**
  - FROM 절의 인라인 뷰는 같은 FROM에 나란히 있는 다른 테이블의 컬럼을 참조할 수 없고, 그러려면 LATERAL이 필요하다는 예외를 덧붙인다. (인용문을 글자로 확인하지 못함)
- **64행 과장**: | **SELECT 절** | 스칼라 서브쿼리 |
  - 스칼라 서브쿼리는 위치가 아니라 '값 하나를 돌려준다'는 성질로 붙는 이름이며, 1절의 WHERE 예시처럼 SELECT 절 밖에서도 쓸 수 있다고 적는다. (인용문을 글자로 확인하지 못함)
- **99행 조건 빠짐**: **`salary > ANY (400, 300)`**
  - `ANY (400, 300)`은 서브쿼리 결과를 나타낸 표기일 뿐이고, MySQL에서 ANY·ALL 뒤에는 값 목록이 아니라 서브쿼리를 써야 한다고 한 줄 덧붙인다. (인용문을 글자로 확인하지 못함)
- **120행 과장**: NULL과의 비교는 항상 UNKNOWN이고
  - '항상'을 빼고 `=`, `<>`, `<`, `>` 같은 일반 비교로 한정한다(MySQL의 `<=>`와 `IS NULL`은 UNKNOWN을 내지 않는다). (인용문을 글자로 확인하지 못함)
- **132행 틀림**: NOT EXISTS는 NULL과의 비교가 끼지 않아 인사가 나온다
  - 한부장 행에서도 `NULL = 30` 비교는 일어나 UNKNOWN이 되지만, 그 행이 안쪽 WHERE에서 걸러질 뿐이고 NOT EXISTS는 남은 행이 0개인지만 보므로 인사가 나온다고 이유를 고친다. (인용문을 글자로 확인하지 못함)
- **193행 틀림**: `=` 비교가 UNKNOWN이 되어 세 방식 모두 제외된다
  - ①②만 `=` 비교 때문에 제외된다고 한정하고, ③에는 `=` 비교가 없으며 PARTITION BY도 GROUP BY처럼 NULL끼리 한 그룹으로 묶어 한부장의 평균이 자기 급여 700이 되고 `700 > 700`이 거짓이라 빠진다고 적는다(부서 없는 직원이 둘 이상이고 급여가 다르면 ③만 결과가 달라진다). (인용문을 글자로 확인하지 못함)
- **232행 조건 빠짐**: 이럴 때는 7절처럼 GROUP BY + JOIN으로 바꿔 집계를 한 번만 하게 한다
  - SELECT 절의 상관 스칼라 서브쿼리는 짝이 없어도 NULL로 행을 남기므로, 7절의 내부 JOIN이 아니라 LEFT JOIN으로 바꿔야 한부장 같은 행이 사라지지 않는다고 적는다. (인용문을 글자로 확인하지 못함)

## 빠진 개념

- **다중 컬럼(행) 서브쿼리와 오류 1241**: 3절은 반환 형태를 단일행·다중행, 즉 행 수로만 나눈다. 컬럼이 둘 이상이면 어떻게 되는지가 바로 이어지는 질문인데 답이 없다. `(a, b) IN (SELECT a, b ...)`는 되고, `=`나 `IN` 왼쪽이 한 컬럼이면 오류 1241이 난다.

## 근거를 찾지 못한 곳

- 없음

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] FROM 절의 인라인 뷰는 같은 FROM에 나란히 있는 다른 테이블의 컬럼을 참조할 수 없고, 그러려면 LATERAL이 필요합니다 (2절 표에 표시, 8절에서 설명). (https://dev.mysql.com/doc/refman/8.4/en/derived-tables.html)
- [supported] '값 하나를 돌려준다'는 성질에서 온 이름이며, WHERE 절 등 SELECT 절 밖에서도 쓸 수 있습니다. (https://dev.mysql.com/doc/refman/8.4/en/scalar-subqueries.html)
- [supported] NULL = 30 비교는 일어나 UNKNOWN이 되지만 그 행은 안쪽 WHERE에서 걸러지고, NOT EXISTS는 남은 행이 0개인지만 봅니다. (https://dev.mysql.com/doc/refman/8.4/en/exists-and-not-exists-subqueries.html)
- [not_supported] ①②만 = 비교 때문에 제외됩니다. ③은 PARTITION BY가 NULL끼리 묶어 700 > 700이 거짓이라 제외되며, 부서 없는 직원이 둘 이상이고 급여가 다르면 ③만 결과가 달라집니다. (https://dev.mysql.com/doc/refman/8.4/en/problems-with-null.html)
- [supported] GROUP BY 인라인 뷰와 LEFT JOIN으로 바꿔야 짝 없는 행(한부장)이 남습니다. (https://dev.mysql.com/doc/refman/8.4/en/correlated-subqueries.html)
- [supported] 서브쿼리 결과를 나타낸 표기이며, MySQL에서 ANY·ALL 뒤에는 서브쿼리를 써야 합니다. (https://dev.mysql.com/doc/refman/8.4/en/any-in-some-subqueries.html)
- [supported] =, <>, <, > 같은 일반 비교는 NULL이 끼면 UNKNOWN이며, IS NULL과 MySQL의 <=>는 예외입니다. (https://dev.mysql.com/doc/refman/8.4/en/comparison-operators.html)
- [supported] 여러 컬럼을 (a, b) IN (SELECT a, b ...) 형태로 비교할 수 있습니다. (https://dev.mysql.com/doc/refman/8.4/en/row-subqueries.html)
- [supported] =나 IN 왼쪽이 한 컬럼인데 서브쿼리가 두 컬럼을 돌려주면 오류 1241(Operand should contain 1 column(s))이 납니다. (https://dev.mysql.com/doc/refman/8.4/en/subquery-errors.html)
- [supported] 오류 1093은 파생 테이블로 감싸 구체화되게 하면 피할 수 있습니다. (https://dev.mysql.com/doc/refman/8.4/en/subquery-restrictions.html)
