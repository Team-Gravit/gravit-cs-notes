# 출처 기록: database/unit03

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `e241159d1870`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 47 · 조건 빠짐 2 · 과장 1 · 근거 못 찾음 5 · 빠진 개념 0 · 그림 오류 0 · 흐름 2 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 공식 | [MySQL 8.4 Reference Manual: CHECK Constraints](https://dev.mysql.com/doc/refman/8.4/en/create-table-check-constraints.html) (8.4) | 184행, 208행 |
| 공식 | [MySQL 8.0 Reference Manual: CHECK Constraints](https://dev.mysql.com/doc/refman/8.0/en/create-table-check-constraints.html) (8.0) | 208행 |
| 공식 | [PostgreSQL Documentation: Constraints](https://www.postgresql.org/docs/current/ddl-constraints.html) (current) | 127행, 175행, 176행, 204행 |
| 공식 | [MySQL 8.4 Reference Manual: Working with NULL Values](https://dev.mysql.com/doc/refman/8.4/en/working-with-null.html) (8.4) | 83행, 87행, 98행 |
| 공식 | [Oracle Database SQL Language Reference: Nulls](https://docs.oracle.com/en/database/oracle/oracle-database/23/sqlrf/Nulls.html) (23) | 83행, 88행 |
| 공식 | [PostgreSQL Documentation: Logical Operators](https://www.postgresql.org/docs/current/functions-logical.html) (current) | 83행, 89행, 90행, 91행, 92행 |
| 공식 | [PostgreSQL Documentation: Subquery Expressions](https://www.postgresql.org/docs/current/functions-subquery.html) (current) | 107행, 114행 |
| 공식 | [MySQL 8.4 Reference Manual: CREATE INDEX](https://dev.mysql.com/doc/refman/8.4/en/create-index.html) (8.4) | 210행 |
| 공식 | [MySQL 8.4 Reference Manual: CREATE TABLE](https://dev.mysql.com/doc/refman/8.4/en/create-table.html) (8.4) | 210행 |
| 공식 | [PostgreSQL Documentation: Table Expressions](https://www.postgresql.org/docs/current/queries-table-expressions.html) (current) | 94행, 103행, 139행, 140행, 155행, 157행 |
| 공식 | [MySQL 8.4 Reference Manual: Set Operations](https://dev.mysql.com/doc/refman/8.4/en/set-operations.html) (8.4) | 22행, 141행 |
| 공식 | [PostgreSQL Documentation: SELECT](https://www.postgresql.org/docs/current/sql-select.html) (current) | 61행, 138행 |
| 공식 | [PostgreSQL 7.1 Documentation: Relational Data Model Formalities](https://www.postgresql.org/docs/7.1/relmodel-formal.html) (7.1) | 30행, 34행, 38행, 57행, 58행, 69행 |
| 공식 | [PostgreSQL 7.1 Documentation: Operations in the Relational Data Model](https://www.postgresql.org/docs/7.1/relmodel-oper.html) (7.1) | 35행, 137행, 159행 |
| 공식 | [Apache Calcite: Algebra](https://calcite.apache.org/docs/algebra.html) (current) | 159행, 162행 |
| 공식 | [MySQL 8.4 Reference Manual: FOREIGN KEY Constraints](https://dev.mysql.com/doc/refman/8.4/en/create-table-foreign-keys.html) (8.4) | 183행, 187행 |
| 공식 | [IBM History: The relational database](https://www.ibm.com/history/relational-database) | 3행, 17행 |
| 공식 | [MySQL 8.4 Reference Manual: Locks Set by Different SQL Statements in InnoDB](https://dev.mysql.com/doc/refman/8.4/en/innodb-locks-set.html) (8.4) | 199행 |
| 교재 | [E. F. Codd, A Relational Model of Data for Large Shared Data Banks (1970)](https://web.eecs.umich.edu/~michjc/eecs584/Papers/codd_1970.pdf) (1970) | 직접 근거 아님 (열지 못함) |
| 교재 | [Database System Concepts 공식 슬라이드 2장 관계형 모델](https://www.db-book.com/slides-dir/PDF-dir/ch2.pdf) (7판) | 36행 |

## 고칠 곳

- **22행 과장**: 질의도 표준 언어 SQL로 쓴다
  - SQL은 표준이 있지만 제품마다 문법 차이가 있어 옮길 때 질의를 고쳐야 할 수 있다고 덧붙인다.
  - 원문: "Some database systems, such as Oracle, use `MINUS` for the name of this operator. This is not supported in MySQL."
  - 출처: [MySQL 8.4 Reference Manual: Set Operations](https://dev.mysql.com/doc/refman/8.4/en/set-operations.html)
- **138행 조건 빠짐**: | **프로젝션 π** | 필요한 속성(열)만 남긴다 | `SELECT 열 목록` |
  - π의 결과는 집합이라 중복이 없지만 SQL의 SELECT는 기본으로 중복을 남기므로, 정확한 대응은 `SELECT DISTINCT 열 목록`이라고 적는다.
  - 원문: "`SELECT ALL` (the default) will return all candidate rows, including duplicates."
  - 출처: [PostgreSQL Documentation: SELECT](https://www.postgresql.org/docs/current/sql-select.html)
- **176행 조건 빠짐**: 외래 키 값은 참조 대상의 기본 키 값이거나 NULL이다
  - 참조 대상은 보통 기본 키이지만 SQL에서는 UNIQUE가 걸린 열도 될 수 있다고 한마디 덧붙인다.
  - 원문: "A foreign key must reference columns that either are a primary key or form a unique constraint, or are columns from a non-partial unique index."
  - 출처: [PostgreSQL Documentation: Constraints](https://www.postgresql.org/docs/current/ddl-constraints.html)

## 빠진 개념

- 없음

## 근거를 찾지 못한 곳

- 17행: Codd의 1970년 논문은 당시 주류였던 그래프(망) 형태의 모델이
- 23행: 데이터가 클수록 조인 비용이 커진다
- 24행: 계층이나 그래프처럼 얽힌 구조는 여러 표와 반복 조인으로 흩어 놓아야 한다
- 37행: | **카디널리티** | 튜플의 수 | 행의 개수 |
- 159행: 곱이 가장 비싼 연산이므로 선택을 먼저 적용해

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] π의 결과는 중복이 없고 SQL의 SELECT는 기본으로 중복을 남기므로 `SELECT DISTINCT 컬럼 목록`에 대응한다 (F68) (https://www.postgresql.org/docs/current/sql-select.html (처방의 인용문, 이번 작업에서 다시 열지 않음))
  - 원문: "SELECT ALL (the default) will return all candidate rows, including duplicates. / SELECT DISTINCT eliminates duplicate rows from the result."
- [supported] SQL은 표준이 있지만 제품마다 문법이 달라 질의를 고쳐야 할 수 있다 (F16 유지) (https://dev.mysql.com/doc/refman/8.4/en/set-operations.html (처방의 인용문, 이번 작업에서 다시 열지 않음))
  - 원문: "Some database systems, such as Oracle, use MINUS for the name of this operator. This is not supported in MySQL."
- [supported] 기본 키 값이거나 NULL이며, SQL에서는 UNIQUE가 걸린 컬럼도 참조 대상이 될 수 있다. 도입부도 '보통 기본 키'로 맞춤 (https://www.postgresql.org/docs/current/ddl-constraints.html (처방의 인용문, 이번 작업에서 다시 열지 않음))
  - 원문: "A foreign key must reference columns that either are a primary key or form a unique constraint, or are columns from a non-partial unique index."
- [overstated] 곱과 조인은 입력 행이 많을수록 비싸지므로 선택을 먼저 적용한다 (처방의 '근거를 찾지 못한 문장' 지시에 따라 순위 표현을 낮춤)
  - 원문: "the operator receives fewer rows, resulting in less overall work" (문서에서 글자로 확인하지 못함)
- [supported] GROUP BY에서는 NULL끼리 같은 값으로 보아 한 그룹으로 묶는다 (https://dev.mysql.com/doc/refman/8.4/en/working-with-null.html)
  - 원문: "Two NULL values are regarded as equal in a GROUP BY."
- [unverifiable] Codd 논문이 다룬 당시 모델은 트리 구조 파일과 망 모델이며, 의존성은 저장 순서·인덱스·접근 경로다 (https://courses.cs.washington.edu/courses/cse544/02sp/papers/codd70.pdf (원문은 열지 못했고 웹 검색 결과의 인용으로 확인))
