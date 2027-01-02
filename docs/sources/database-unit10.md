# 출처 기록: database/unit10

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `8d86476a5f21`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 42 · 조건 빠짐 3 · 과장 2 · 근거 못 찾음 1 · 빠진 개념 2 · 그림 오류 0 · 흐름 2 · 인용 불일치 1

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 공식 | [PostgreSQL: 7.6. LIMIT and OFFSET](https://www.postgresql.org/docs/current/queries-limit.html) (current) | 7행, 14행, 23행, 29행, 39행, 142행 |
| 공식 | [MySQL 8.4: LIMIT Query Optimization](https://dev.mysql.com/doc/refman/8.4/en/limit-optimization.html) (8.4) | 112행 |
| 공식 | [MySQL 8.4: Row Constructor Expression Optimization](https://dev.mysql.com/doc/refman/8.4/en/row-constructor-optimization.html) (8.4) | 96행 |
| 공식 | [MySQL 8.4: ORDER BY Optimization](https://dev.mysql.com/doc/refman/8.4/en/order-by-optimization.html) (8.4) | 114행, 116행 |
| 공식 | [MySQL 8.4: Clustered and Secondary Indexes](https://dev.mysql.com/doc/refman/8.4/en/innodb-index-types.html) (8.4) | 140행 |
| 공식 | [PostgreSQL: Row and Array Comparisons](https://www.postgresql.org/docs/current/functions-comparisons.html) (current) | 직접 근거 아님 |
| 공식 | [MySQL 8.4: EXPLAIN Output Format](https://dev.mysql.com/doc/refman/8.4/en/explain-output.html) (8.4) | 140행 |
| 공식 | [EF Core: Pagination](https://learn.microsoft.com/en-us/ef/core/querying/pagination) (2026-06-24 갱신) | 3행, 8행, 17행, 29행, 33행, 37행, 45행, 52행, 61행, 63행, 67행, 68행, 69행, 77행, 86행, 91행, 104행 |
| 공식 | [AIP-158: Pagination](https://google.aip.dev/158) (현재 게시본) | 148행, 155행 |
| 공식 | [JSON:API Cursor Pagination Profile](https://jsonapi.org/profiles/ethanresnick/cursor-pagination/) (현재 게시본) | 71행, 155행 |
| 공식 | [MySQL 8.4: Comparison Functions and Operators](https://dev.mysql.com/doc/refman/8.4/en/comparison-operators.html) (8.4) | 96행 |
| 공식 | [MySQL 8.4: Range Optimization](https://dev.mysql.com/doc/refman/8.4/en/range-optimization.html) (8.4) | 114행 |
| 공식 | [MySQL 8.4: Optimization and Indexes](https://dev.mysql.com/doc/refman/8.4/en/optimization-indexes.html) (8.4) | 118행 |

## 고칠 곳

- **68행 조건 빠짐**: 삽입·삭제에도 중복·누락이 없음
  - "이미 지나온 구간의 삽입·삭제에 다음 페이지가 밀리지 않음(정렬 키가 유일할 때)"로 좁히고, 지나온 구간에 새로 들어온 행은 다음 페이지에 나오지 않는다고 밝힌다.
  - 원문: "Assuming an index is defined on `PostId`, this query is very efficient, and also isn't sensitive to any concurrent changes happening in lower Id values."
  - 출처: [EF Core: Pagination](https://learn.microsoft.com/en-us/ef/core/querying/pagination)
- **71행 과장**: 페이지 번호 UI나 "전체 N건" 표시가 필요하면 오프셋이 맞다
  - 오프셋이 필요한 이유는 임의 페이지로 점프하는 것뿐이라고 고치고, 총 건수는 별도 COUNT로 구하므로 키셋에서도 표시할 수 있다고 밝힌다(5절 표의 "총 건수를 보여 줌"도 함께 고친다).
  - 원문: "The pagination metadata MAY contain a total member containing an integer indicating the total number of items"
  - 출처: [JSON:API Cursor Pagination Profile](https://jsonapi.org/profiles/ethanresnick/cursor-pagination/)
- **112행 조건 빠짐**: 정렬 작업(filesort) 없이 앞에서 `LIMIT`건만 읽고 멈춘다
  - 멈추는 기준은 읽은 행이 아니라 조건을 통과해 반환한 행의 수이므로, "WHERE 조건도 인덱스 앞부분에서 걸러질 때"라는 조건을 붙이고 인덱스로 좁히지 못한 필터가 있으면 LIMIT건이 찰 때까지 더 읽는다고 적는다.
  - 원문: "As soon as MySQL has sent the required number of rows to the client, it aborts the query unless you are using `SQL_CALC_FOUND_ROWS`."
  - 출처: [MySQL 8.4: LIMIT Query Optimization](https://dev.mysql.com/doc/refman/8.4/en/limit-optimization.html)
- **114행 조건 빠짐**: `(key_part1`, `key_part2`) 인덱스로 `key_part2` 순서 정렬을 피할 수 있다고 설명한다
  - 옵티마이저가 인덱스 스캔이 테이블 스캔보다 싸다고 판단할 때 정렬을 피한다는 문서의 조건을 덧붙인다.
  - 원문: "avoids sorting if the `WHERE` clause is selective enough to make an index range scan cheaper than a table scan"
  - 출처: [MySQL 8.4: ORDER BY Optimization](https://dev.mysql.com/doc/refman/8.4/en/order-by-optimization.html)
- **116행 과장**: 해결은 인덱스 컬럼 순서를 위 순서에 맞추는 것이다
  - 원인별로 나누어, 컬럼이 없거나 순서가 어긋난 경우는 인덱스를 맞추고 함수·표현식이 원인이면 ORDER BY에서 표현식을 없애 인덱스 컬럼 그대로 정렬한다고 고친다.
  - 원문: "The query uses `ORDER BY` with an expression that includes terms other than the index column name" (문서에서 글자로 확인하지 못함)
  - 출처: [MySQL 8.4: ORDER BY Optimization](https://dev.mysql.com/doc/refman/8.4/en/order-by-optimization.html)

## 빠진 개념

- **정렬 방향이 섞인 경우 (created_at DESC, id ASC)**: 4절과 6절은 모든 컬럼이 같은 방향일 때만 설명한다. 방향이 섞이면 튜플 비교 하나로는 "그 다음 행"을 표현할 수 없고, 인덱스도 방향 조합이 맞아야 정렬을 피한다. tie-breaker를 붙일 때 바로 생기는 질문이다.
  - 원문: "If a query mixes `ASC` and `DESC`, the optimizer can use an index on the columns if the index also uses corresponding mixed ascending and descending columns"
  - 출처: [MySQL 8.4: ORDER BY Optimization](https://dev.mysql.com/doc/refman/8.4/en/order-by-optimization.html)
- **커서(cursor)와 키셋의 관계**: API에서는 마지막 키를 커서나 페이지 토큰으로 주고받는 일이 많은데, 노트는 마지막 키를 클라이언트와 어떻게 주고받는지 말하지 않는다. 커서는 다음 시작점을 나타내는 불투명한 문자열이고 키셋은 그 값으로 조회하는 방식이라는 구분이 필요하다.
  - 원문: "Page tokens provided by APIs must be opaque (but URL-safe) strings."
  - 출처: [AIP-158: Pagination](https://google.aip.dev/158)

## 근거를 찾지 못한 곳

- 114행: 인덱스 컬럼은 **동등 조건 → 정렬 → 범위 조건** 순서로 둔다

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] 임의의 페이지 번호로 이동해야 하면 오프셋이 맞다. 총 건수는 별도 COUNT(*)로 구하므로 키셋에서도 표시할 수 있다 (https://jsonapi.org/profiles/ethanresnick/cursor-pagination/ (처방에 적힌 출처, 직접 열지 않음))
  - 원문: "Random access pagination requires using offset pagination as explained above / Execute the query with LIMIT, and then a second query with COUNT(*) and without LIMIT" (문서에서 글자로 확인하지 못함)
- [not_supported] LIMIT건을 반환하면 멈춘다. WHERE 조건이 인덱스로 걸러지지 않으면 LIMIT건이 찰 때까지 더 읽는다 (https://dev.mysql.com/doc/refman/8.4/en/limit-optimization.html)
  - 원문: "As soon as MySQL has sent the required number of rows to the client, it aborts the query unless you are using SQL_CALC_FOUND_ROWS."
- [overstated] 원인별로 해결한다. 함수·표현식이 원인이면 ORDER BY에서 표현식을 없애고 컬럼 그대로 정렬한다 (https://dev.mysql.com/doc/refman/8.4/en/order-by-optimization.html)
  - 원문: "The query uses ORDER BY with an expression that includes terms other than the index column name" (문서에서 글자로 확인하지 못함)
- [supported] 정렬 키가 유일하면 이미 지나온 구간의 삽입·삭제에 다음 페이지가 밀리지 않는다. 지나온 구간에 새로 들어온 행은 다음 페이지에 나오지 않는다 (https://learn.microsoft.com/en-us/ef/core/querying/pagination (처방에 적힌 출처, 직접 열지 않음))
  - 원문: "this query is very efficient, and also isn't sensitive to any concurrent changes happening in lower Id values."
- [supported] 옵티마이저가 인덱스 범위 스캔이 테이블 스캔보다 싸다고 판단할 때라는 조건을 추가 (https://dev.mysql.com/doc/refman/8.4/en/order-by-optimization.html)
  - 원문: "an index on (key_part1, key_part2) avoids sorting if the WHERE clause is selective enough to make an index range scan cheaper than a table scan"
- [supported] 정렬을 피하려는 목록 쿼리의 기본 지침으로 표현. 범위 조건이 아주 선택적이면 달라질 수 있다 (처방 2절(MySQL 문서에 일반 규칙 문장이 없다는 지적). 예외 문장은 별도 공식 출처를 확인하지 않음)
  - 원문: "To avoid in-memory sorts, put sort fields before range in the index. / If your range predicate in the query is very selective, then put it before sort fields (ERS)" (문서에서 글자로 확인하지 못함)
- [supported] 정렬 방향이 섞이면 튜플 비교 하나로 다음 행을 표현할 수 없어 OR 조건으로 풀어 쓰고, 인덱스의 방향 조합이 맞아야(그대로 또는 전부 반대) 정렬을 피한다 (https://dev.mysql.com/doc/refman/8.4/en/order-by-optimization.html)
  - 원문: "A condition for index use is that the index must have the same homogeneity, but need not have the same actual direction."
- [supported] 커서(페이지 토큰)는 클라이언트가 해석하지 않는 불투명한 문자열이다 (https://google.aip.dev/158)
  - 원문: "Page tokens provided by APIs must be opaque (but URL-safe) strings, and must not be user-parseable."
- [not_supported] 페이지 크기를 화면 개수의 한두 배로 시작한다는 기존 권장을 경험칙으로 명시 (원본 노트의 권장, 공식 출처 없음)
