# 출처 기록: database/unit14

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `34fbe14e8d31`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 45 · 조건 빠짐 5 · 과장 5 · 근거 못 찾음 6 · 빠진 개념 3 · 그림 오류 0 · 흐름 4 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 공식 | [MySQL 8.4 Reference Manual - 17.6.2.1 Clustered and Secondary Indexes](https://dev.mysql.com/doc/refman/8.4/en/innodb-index-types.html) (8.4) | 51행, 53행, 55행, 57행, 67행, 69행 |
| 공식 | [MySQL 8.4 Reference Manual - 17.6.2.2 The Physical Structure of an InnoDB Index](https://dev.mysql.com/doc/refman/8.4/en/innodb-physical-structure.html) (8.4) | 29행, 31행, 35행, 77행, 78행 |
| 공식 | [MySQL 8.4 Reference Manual - 10.2.1.2 Range Optimization](https://dev.mysql.com/doc/refman/8.4/en/range-optimization.html) (8.4) | 100행, 107행, 122행, 123행, 125행, 136행, 146행, 180행 |
| 공식 | [MySQL 8.4 Reference Manual - OPTIMIZE TABLE Statement](https://dev.mysql.com/doc/refman/8.4/en/optimize-table.html) (8.4) | 21행 |
| 공식 | [MySQL 8.4 Reference Manual - 15.1.15 CREATE INDEX Statement](https://dev.mysql.com/doc/refman/8.4/en/create-index.html) (8.4) | 15행, 238행, 251행 |
| 공식 | [MySQL 8.4 Reference Manual - 10.3.9 Comparison of B-Tree and Hash Indexes](https://dev.mysql.com/doc/refman/8.4/en/index-btree-hash.html) (8.4) | 41행, 109행 |
| 공식 | [MySQL 8.4 Reference Manual - EXPLAIN Output Format](https://dev.mysql.com/doc/refman/8.4/en/explain-output.html) (8.4) | 207행 |
| 공식 | [MySQL 8.4 Reference Manual - 10.2.1.16 ORDER BY Optimization](https://dev.mysql.com/doc/refman/8.4/en/order-by-optimization.html) (8.4) | 185행, 253행 |
| 공식 | [MySQL 8.4 Reference Manual - SHOW INDEX Statement](https://dev.mysql.com/doc/refman/8.4/en/show-index.html) (8.4) | 162행, 180행 |
| 공식 | [MySQL 8.4 Glossary](https://dev.mysql.com/doc/refman/8.4/en/glossary.html) (8.4) | 29행, 36행, 163행, 176행, 177행, 178행, 184행, 197행, 254행 |
| 공식 | [MySQL 8.4 Reference Manual - 10.3.1 How MySQL Uses Indexes](https://dev.mysql.com/doc/refman/8.4/en/mysql-indexes.html) (8.4) | 3행, 14행 |
| 공식 | [MySQL 8.4 Reference Manual - 10.3.6 Multiple-Column Indexes](https://dev.mysql.com/doc/refman/8.4/en/multiple-column-indexes.html) (8.4) | 100행, 102행, 106행, 110행, 148행, 150행, 152행 |
| 공식 | [MySQL 8.4 Reference Manual - 10.2.1.6 Index Condition Pushdown Optimization](https://dev.mysql.com/doc/refman/8.4/en/index-condition-pushdown-optimization.html) (8.4) | 112행, 207행 |
| 공식 | [MySQL 8.4 Reference Manual - InnoDB Multi-Versioning](https://dev.mysql.com/doc/refman/8.4/en/innodb-multi-versioning.html) (8.4) | 23행, 195행 |
| 공식 | [MySQL 8.4 Reference Manual - 17.8.10.1 Persistent Optimizer Statistics](https://dev.mysql.com/doc/refman/8.4/en/innodb-persistent-stats.html) (8.4) | 18행, 21행 |
| 공식 | [MySQL 8.4 Reference Manual - 10.3.5 Column Indexes](https://dev.mysql.com/doc/refman/8.4/en/column-indexes.html) (8.4) | 252행 |
| 공식 | [PostgreSQL Documentation - 65.1 B-Tree Indexes](https://www.postgresql.org/docs/current/btree.html) (current) | 31행, 37행 |
| 공식 | [PostgreSQL Documentation - REINDEX](https://www.postgresql.org/docs/current/sql-reindex.html) (current) | 19행 |
| 교재 | [Database System Concepts 공식 슬라이드 ch14 Indexing](https://www.db-book.com/slides-dir/PDF-dir/ch14.pdf) (7판) | 직접 근거 아님 (열지 못함) |

## 고칠 곳

- **15행 조건 빠짐**: `PRIMARY KEY`, `UNIQUE` 제약(중복 값 삽입 방지)의 기반
  - UNIQUE는 NULL을 허용하는 컬럼이면 NULL을 여러 개 받는다는 조건을 짧게 덧붙인다.
  - 원문: "A `UNIQUE` index permits multiple `NULL` values for columns that can contain `NULL`."
  - 출처: [MySQL 8.4 Reference Manual - 15.1.15 CREATE INDEX Statement](https://dev.mysql.com/doc/refman/8.4/en/create-index.html)
- **21행 조건 빠짐**: 인덱스는 만들고 끝이 아니라 **정기적인 유지 관리(ANALYZE로 통계 갱신, 필요하면 REINDEX·재구성)** 가 필요하다.
  - InnoDB는 기본 설정에서 행의 10% 넘게 바뀌면 통계를 자동으로 다시 계산하며, ANALYZE TABLE은 대량 적재 직후처럼 바로 최신 통계가 필요하거나 자동 갱신을 껐을 때 직접 실행한다고 고친다.
  - 원문: "The `innodb_stats_auto_recalc` variable, which is enabled by default, controls whether statistics are calculated automatically when a table undergoes changes to more than 10% of its rows."
  - 출처: [MySQL 8.4 Reference Manual - 17.8.10.1 Persistent Optimizer Statistics](https://dev.mysql.com/doc/refman/8.4/en/innodb-persistent-stats.html)
- **19행 과장**: `OPTIMIZE TABLE`로 인덱스까지 재구성 (PostgreSQL의 `REINDEX`에 해당)
  - REINDEX는 인덱스만 다시 만들고 OPTIMIZE TABLE은 테이블까지 다시 만든다고 차이를 적거나 '해당'을 '인덱스 재구성이라는 점에서 비슷'으로 낮춘다.
  - 원문: "`REINDEX` rebuilds an index using the data stored in the index's table, replacing the old copy of the index."
  - 출처: [PostgreSQL Documentation - REINDEX](https://www.postgresql.org/docs/current/sql-reindex.html)
- **21행 과장**: 재구성은 비용이 큰 작업이라 삭제가 많았던 테이블에만 쓴다.
  - '삭제가 많았던 테이블에만'을 '삽입·수정·삭제가 대량으로 일어나 빈 공간이 많아진 테이블에'로 바꾼다.
  - 원문: "After doing substantial insert, update, or delete operations on an InnoDB table that has its own .ibd file because it was created with the innodb_file_per_table option enabled."
  - 출처: [MySQL 8.4 Reference Manual - OPTIMIZE TABLE Statement](https://dev.mysql.com/doc/refman/8.4/en/optimize-table.html)
- **31행 과장**: 삭제로 노드가 비면 형제 노드와 **병합**하거나 키를 재분배한다
  - '노드가 비면'을 '노드가 기준(InnoDB 기본 50%)보다 덜 차면'으로 고쳐, 완전히 비어야 병합한다는 오해를 막는다.
  - 원문: "If the fill factor of an `InnoDB` index page drops below the `MERGE_THRESHOLD`, which is 50% by default if not specified, `InnoDB` tries to contract the index tree to free the page."
  - 출처: [MySQL 8.4 Reference Manual - 17.6.2.2 The Physical Structure of an InnoDB Index](https://dev.mysql.com/doc/refman/8.4/en/innodb-physical-structure.html)
- **100행 과장**: 왼쪽 컬럼부터 `=`로 이어서 지정할 때만 좁혀진다
  - '왼쪽 컬럼부터 빠짐없이 조건이 이어져야 좁혀지고, 앞 컬럼이 =일 때 다음 컬럼까지 쓸 수 있다(마지막은 범위여도 된다)'로 고친다.
  - 원문: "If the operator is `>`, `<`, `>=`, `<=`, `!=`, `<>`, `BETWEEN`, or `LIKE`, the optimizer uses it but considers no more key parts."
  - 출처: [MySQL 8.4 Reference Manual - 10.2.1.2 Range Optimization](https://dev.mysql.com/doc/refman/8.4/en/range-optimization.html)
- **180행 조건 빠짐**: 옵티마이저는 이 통계로 걸릴 행 수를 추정해 인덱스 경유와 풀 스캔의 비용을 비교하므로
  - 카디널리티 통계는 평균만 알려 주므로, 상수 조건이면 옵티마이저가 인덱스에서 그 값의 구간을 직접 찾아보고(index dive) 행 수를 추정하기도 한다고 덧붙인다.
  - 원문: "Otherwise, any index on _`col_name`_ is nonunique and the optimizer can estimate the row count for each range using dives into the index or index statistics."
  - 출처: [MySQL 8.4 Reference Manual - 10.2.1.2 Range Optimization](https://dev.mysql.com/doc/refman/8.4/en/range-optimization.html)
- **180행 조건 빠짐**: MySQL 문서도 카디널리티가 높을수록 인덱스를 쓸 가능성이 커진다고 설명한다
  - 문서의 문장은 조인할 때를 말하므로 '조인에서'라는 조건을 넣는다.
  - 원문: "The higher the cardinality, the greater the chance that MySQL uses the index when doing joins."
  - 출처: [MySQL 8.4 Reference Manual - SHOW INDEX Statement](https://dev.mysql.com/doc/refman/8.4/en/show-index.html)
- **195행 조건 빠짐**: 테이블(클러스터드 인덱스) 접근 없이 응답하는 인덱스이다.
  - 다른 트랜잭션이 막 수정한 페이지나 삭제 표시된 레코드는 버전 확인을 위해 클러스터드 인덱스를 읽을 수 있다고 한 문장 덧붙인다(unit17 MVCC 참고).
  - 원문: "If a secondary index record is marked for deletion or the secondary index page is updated by a newer transaction, the covering index technique is not used."
  - 출처: [MySQL 8.4 Reference Manual - InnoDB Multi-Versioning](https://dev.mysql.com/doc/refman/8.4/en/innodb-multi-versioning.html)
- **251행 과장**: 엔트리가 작아 `INSERT`·`UPDATE` 부담이 줄어 **쓰기 성능이 향상**된다
  - '쓰기 성능이 향상된다'를 '쓰기 성능이 좋아질 수 있다'로 낮춘다.
  - 원문: "using column prefixes for indexes can make the index file much smaller, which could save a lot of disk space and might also speed up"
  - 출처: [MySQL 8.4 Reference Manual - 15.1.15 CREATE INDEX Statement](https://dev.mysql.com/doc/refman/8.4/en/create-index.html)

## 빠진 개념

- **복합 인덱스에서 IN() 조건의 처리**: §5 표는 =와 범위 연산자를 나누면서 자주 쓰는 IN을 빼 두어, status IN ('a','b')를 어느 쪽으로 봐야 하는지 바로 질문이 생긴다. MySQL은 IN을 값 하나짜리 구간 여러 개(동등 범위)로 다룬다.
  - 원문: "These comparisons are equality range comparisons (where the "range" is a single value)."
  - 출처: [MySQL 8.4 Reference Manual - 10.2.1.2 Range Optimization](https://dev.mysql.com/doc/refman/8.4/en/range-optimization.html)
- **해시 인덱스 대신 B+Tree를 쓰는 이유**: 해시 테이블의 등호 조회가 빠르다는 것을 아는 학습자는 왜 기본 인덱스가 트리인지 바로 묻는다. 노트는 범위와 정렬의 장점만 말하고 비교 대상을 밝히지 않는다.
  - 원문: "They are not used for comparison operators such as `<` that find a range of values."
  - 출처: [MySQL 8.4 Reference Manual - 10.3.9 Comparison of B-Tree and Hash Indexes](https://dev.mysql.com/doc/refman/8.4/en/index-btree-hash.html)
- **첫 컬럼이 없어도 인덱스를 쓰는 예외(Skip Scan)**: 왼쪽 접두사 규칙을 배운 뒤 EXPLAIN에서 첫 컬럼 조건 없이 인덱스가 쓰인 결과를 만나면 규칙과 어긋나 보인다. 인덱스에 있는 컬럼만 조회하고 뒤 컬럼이 범위 조건인 경우 등으로 제한된 예외임을 알려 주면 된다.
  - 원문: "using a method called Skip Scan that is similar to Loose Index Scan"
  - 출처: [MySQL 8.4 Reference Manual - 10.2.1.2 Range Optimization](https://dev.mysql.com/doc/refman/8.4/en/range-optimization.html)

## 근거를 찾지 못한 곳

- 35행: | **데이터 위치** | 내부 노드에도 키·데이터  | **리프에만**
- 36행: 키만 있어 **더 크다 → 트리가 낮다**
- 37행: | **리프 연결**   | 없음                     | **리프끼리 연결 리스트**
- 67행: PK는 행이 다른 페이지로 옮겨져도 변하지 않으므로, 행 이동 때 보조 인덱스를 고칠 필요가 없다
- 102행: 인덱스 매칭률 = `=` 조건으로 쓰인 앞쪽 연속 컬럼 수 / 인덱스 전체 컬럼 수.
- 148행: 패턴이 같다면 보통 카디널리티가 높은 컬럼을 앞에 둔다

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] InnoDB는 기본 설정에서 행의 10% 넘게 바뀌면 통계를 자동으로 다시 계산한다. 바로 최신 통계가 필요하거나 자동 갱신을 껐을 때 ANALYZE TABLE을 실행한다. (https://dev.mysql.com/doc/refman/8.4/en/innodb-persistent-stats.html)
  - 원문: "controls whether statistics are calculated automatically when a table undergoes changes to more than 10% of its rows / If up-to-date statistics are required immediately, run ANALYZE TABLE"
- [supported] 조건이 왼쪽 컬럼부터 빠짐없이 이어져야 하고, 앞 컬럼이 =로 고정되어야 다음 컬럼까지 좁힌다(마지막은 범위여도 된다). (https://dev.mysql.com/doc/refman/8.4/en/range-optimization.html)
  - 원문: "The optimizer attempts to use additional key parts to determine the interval as long as the comparison operator is =, <=>, or IS NULL. If the operator is >, <, ... the optimizer uses it but considers no more key parts."
- [supported] 카디널리티 통계는 평균만 알려 주므로, 상수 조건이면 index dive로 행 수를 추정하기도 한다. (https://dev.mysql.com/doc/refman/8.4/en/range-optimization.html)
  - 원문: "The optimizer can estimate the row count for each range using dives into the index or index statistics."
- [supported] NULL을 허용하는 컬럼의 UNIQUE는 NULL을 여러 개 받는다는 조건을 추가했습니다. (https://dev.mysql.com/doc/refman/8.4/en/create-index.html)
  - 원문: "A UNIQUE index permits multiple NULL values for columns that can contain NULL."
- [supported] 인덱스를 다시 만든다는 점은 비슷하지만 REINDEX는 인덱스만 다시 만든다. (https://www.postgresql.org/docs/current/sql-reindex.html)
  - 원문: "REINDEX rebuilds an index using the data stored in the index's table, replacing the old copy of the index."
- [supported] 삽입·수정·삭제가 대량으로 일어나 빈 공간이 많아진 테이블에 쓴다. (https://dev.mysql.com/doc/refman/8.4/en/optimize-table.html)
  - 원문: "After doing substantial insert, update, or delete operations on an InnoDB table that has its own .ibd file because it was created with the innodb_file_per_table option enabled."
- [overstated] 노드가 기준(InnoDB 기본 50%)보다 덜 차면 병합하거나 재분배 (https://dev.mysql.com/doc/refman/8.4/en/innodb-physical-structure.html)
  - 원문: "If the fill factor of an InnoDB index page drops below the MERGE_THRESHOLD, which is 50% by default if not specified, InnoDB tries to contract the index tree to free the page."
- [supported] MySQL 문서의 설명은 조인할 때에 관한 것이라 '조인에서'를 넣었습니다. (https://dev.mysql.com/doc/refman/8.4/en/show-index.html)
  - 원문: "The higher the cardinality, the greater the chance that MySQL uses the index when doing joins."
- [supported] 다른 트랜잭션이 막 수정한 페이지나 삭제 표시된 레코드는 클러스터드 인덱스를 읽을 수 있다. (https://dev.mysql.com/doc/refman/8.4/en/innodb-multi-versioning.html)
  - 원문: "If a secondary index record is marked for deletion or the secondary index page is updated by a newer transaction, the covering index technique is not used. Instead of returning values from the index structure, InnoDB looks up the record in the clustered index."
- [overstated] 쓰기 성능이 좋아질 수 있다 (https://dev.mysql.com/doc/refman/8.4/en/create-index.html)
  - 원문: "using column prefixes for indexes can make the index file much smaller, which could save a lot of disk space and might also speed up INSERT operations."
- [supported] 이 노트에서 쓰는 계산법임을 밝히고, 범위 조건 컬럼은 세지 않는다고 적었습니다. (처방 2항(MySQL 문서에 없는 지표))
  - 원문: "이 노트에서는 인덱스 매칭률을 = 조건으로 쓰인 앞쪽 연속 컬럼 수 / 인덱스 전체 컬럼 수로 계산한다. 범위 조건 컬럼도 구간은 좁히지만 이 값에는 세지 않는다." (문서에서 글자로 확인하지 못함)
- [unverifiable] 관례임을 밝히고, 모두 =이면 읽는 행 수는 같다고 적었습니다. (처방 2·4항(공식 근거를 찾지 못함))
- [supported] 커버링 인덱스는 §8, 옵티마이저는 §7로 절 참조를 바로잡았습니다. (노트의 절 번호)
  - 원문: "그림의 ②가 §8의 커버링 인덱스이다. / 어떤 인덱스를 쓸지는 옵티마이저가 비용으로 정한다(§7)." (문서에서 글자로 확인하지 못함)
- [not_supported] IN()은 값 하나짜리 동등 범위 여러 개로 다루며, 값마다 다음 컬럼까지 이어서 좁힐 수 있다 (뒷부분은 동등 범위라는 설명에서 끌어낸 것입니다) (https://dev.mysql.com/doc/refman/8.4/en/range-optimization.html)
  - 원문: "These comparisons are equality range comparisons (where the "range" is a single value)."
- [supported] Skip Scan의 조건(단일 테이블, 인덱스 컬럼만 조회, 뒤 컬럼 범위 조건, GROUP BY·DISTINCT 없음)과 EXPLAIN 표시 'Using index for skip scan' (https://dev.mysql.com/doc/refman/8.4/en/range-optimization.html)
  - 원문: "The query references only one table. / The query does not use GROUP BY or DISTINCT. / The query references only columns in the index. / There must be a range condition on C. / Using index for skip scan in the Extra column indicates that the loose index Skip Scan access method is used."
- [supported] 해시 인덱스는 =, <=> 비교만 지원하고 범위 조건과 ORDER BY에 쓰지 못한다 (https://dev.mysql.com/doc/refman/8.4/en/index-btree-hash.html)
  - 원문: "They are used only for equality comparisons that use the = or <=> operators ... They are not used for comparison operators such as < that find a range of values. / The optimizer cannot use a hash index to speed up ORDER BY operations." (문서에서 글자로 확인하지 못함)
- [supported] 통계 자동 재계산 기준은 행의 10% 초과이며 백그라운드에서 실행된다 (https://dev.mysql.com/doc/refman/8.4/en/innodb-persistent-stats.html)
  - 원문: "Because of the asynchronous nature of automatic statistics recalculation, which occurs in the background, statistics may not be recalculated instantly after running a DML operation that affects more than 10% of a table"
- [supported] InnoDB 페이지 병합 기준(MERGE_THRESHOLD) 기본값 50% (처방의 인용문 근거, 직접 열지 않음) (https://dev.mysql.com/doc/refman/8.4/en/innodb-physical-structure.html)
  - 원문: "If the fill factor of an InnoDB index page drops below the MERGE_THRESHOLD, which is 50% by default if not specified, InnoDB tries to contract the index tree to free the page."
