# 출처 기록: database/unit01

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `f540ddaab993`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 28 · 틀림 1 · 과장 1 · 근거 못 찾음 3 · 빠진 개념 3 · 그림 오류 0 · 흐름 3 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 공식 | [MySQL 8.4 Reference Manual - Metadata Locking](https://dev.mysql.com/doc/refman/8.4/en/metadata-locking.html) (8.4) | 156행 |
| 공식 | [MySQL 8.4 Reference Manual - Problems with Floating-Point Values](https://dev.mysql.com/doc/refman/8.4/en/problems-with-float.html) (8.4) | 144행, 148행 |
| 공식 | [MySQL 8.4 Reference Manual - Online DDL Operations](https://dev.mysql.com/doc/refman/8.4/en/innodb-online-ddl-operations.html) (8.4) | 직접 근거 아님 |
| 공식 | [MySQL 8.4 Reference Manual - ALTER TABLE Statement](https://dev.mysql.com/doc/refman/8.4/en/alter-table.html) (8.4) | 156행 |
| 공식 | [IBM - What is data modeling?](https://www.ibm.com/think/topics/data-modeling) | 3행, 9행 |
| 공식 | [Oracle Database 19c Data Warehousing Guide - Data Warehouse Logical Design](https://docs.oracle.com/en/database/oracle/oracle-database/19/dwhsg/data-warehouse-logical-design.html) (19c) | 33행, 55행 |
| 공식 | [IBM InfoSphere Data Architect - Overview of data modeling](https://www.ibm.com/docs/en/ida/9.1.0?topic=modeling-data) (9.1.0) | 15행, 17행 |
| 공식 | [Oracle SQL Developer Data Modeler User's Guide - Concepts and Usage](https://docs.oracle.com/en/database/oracle/sql-developer-data-modeler/23.1/dmdug/data-modeler-concepts-usage.html) (23.1) | 9행, 27행, 47행, 52행, 53행, 55행, 80행, 85행, 86행, 102행 |
| 공식 | [Microsoft Support - Database design basics](https://support.microsoft.com/en-us/office/database-design-basics-eb2159cf-1e30-401a-8084-bd4f9c9ca1f5) | 57행, 74행, 84행, 88행 |
| 공식 | [MySQL 8.4 Reference Manual - FOREIGN KEY Constraints](https://dev.mysql.com/doc/refman/8.4/en/create-table-foreign-keys.html) (8.4) | 직접 근거 아님 |
| 공식 | [MySQL 8.4 Reference Manual - The DATE, DATETIME, and TIMESTAMP Types](https://dev.mysql.com/doc/refman/8.4/en/datetime.html) (8.4) | 직접 근거 아님 |
| 공식 | [MySQL 8.4 Reference Manual - CHECK Constraints](https://dev.mysql.com/doc/refman/8.4/en/create-table-check-constraints.html) (8.4) | 146행 |
| 공식 | [MySQL 8.4 Reference Manual - SHOW INDEX Statement](https://dev.mysql.com/doc/refman/8.4/en/show-index.html) (8.4) | 103행, 105행 |
| 교재 | [Database System Concepts 7th ed. - Chapter 6 slides](https://www.db-book.com/slides-dir/PDF-dir/ch6.pdf) (7th) | 직접 근거 아님 (열지 못함) |
| 교재 | [데이터온에어 SQL 가이드](https://dataonair.or.kr/db-tech-reference/d-guide/sql/?mod=document&uid=325) | 직접 근거 아님 (열지 못함) |

## 고칠 곳

- **47행 과장**: 모델링 용어는 물리 DB의 용어와 일대일로 대응한다
  - "보통 다음과 같이 대응한다"로 낮추고, 파티션이나 역정규화처럼 §2에서 다룬 이유로 그대로 대응하지 않을 수 있다고 덧붙인다.
  - 원문: "Usually, an entity is mapped to table in the relational model."
  - 출처: [Oracle SQL Developer Data Modeler User's Guide - Concepts and Usage](https://docs.oracle.com/en/database/oracle/sql-developer-data-modeler/23.1/dmdug/data-modeler-concepts-usage.html)
- **88행 틀림**: 칸 하나에 여러 값을 욱여넣으면 속성이 쪼개지지 않는 값이 된다
  - 뜻이 반대로 적혔으므로 "칸 하나에 여러 값을 욱여넣으면 더 쪼갤 수 있는 값이 되어 속성은 최소 단위라는 정의에 어긋난다"로 고친다.
  - 원문: "break each piece of information into its smallest useful parts."
  - 출처: [Microsoft Support - Database design basics](https://support.microsoft.com/en-us/office/database-design-basics-eb2159cf-1e30-401a-8084-bd4f9c9ca1f5)

## 빠진 개념

- **1:N과 1:1에서 FK를 어느 쪽에 두는가**: M:N의 구현만 설명하고 1:N은 FK를 N쪽에 둔다는 규칙이 없어, 관계 표를 본 뒤 바로 생기는 "그럼 나머지는 어떻게 만드나"에 답이 없다.
  - 원문: "add it as an additional column"
  - 출처: [Microsoft Support - Database design basics](https://support.microsoft.com/en-us/office/database-design-basics-eb2159cf-1e30-401a-8084-bd4f9c9ca1f5)
- **DATETIME과 TIMESTAMP의 차이**: 둘을 나란히 쓸 타입으로 권하지만 저장 범위와 시간대 변환이 달라, 어느 것을 고를지 답이 없다.
  - 원문: "MySQL converts `TIMESTAMP` values from the current time zone to UTC for storage, and back from UTC to the current time zone for retrieval."
  - 출처: [MySQL 8.4 Reference Manual - The DATE, DATETIME, and TIMESTAMP Types](https://dev.mysql.com/doc/refman/8.4/en/datetime.html)
- **대기 중인 DDL이 뒤따르는 쿼리까지 밀리게 하는 이유**: DDL이 기다린다는 사실만 있고, 쓰기 락 요청이 읽기 락 요청보다 우선해 뒤의 조회도 밀릴 수 있다는 점이 없어 긴 트랜잭션 확인이 왜 중요한지 드러나지 않는다.
  - 원문: "Write lock requests have higher priority than read lock requests."
  - 출처: [MySQL 8.4 Reference Manual - Metadata Locking](https://dev.mysql.com/doc/refman/8.4/en/metadata-locking.html)

## 근거를 찾지 못한 곳

- 9행: **개념적 모델링**(정보 모델링이라고도 한다)
- 9행: 그 뼈대에 속성과 식별자를 채우고 정규화한다
- 70행: 모델링 과정에서 새로 만든 속성(예: 대리키 id)

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] 칸 하나에 여러 값을 욱여넣으면 더 쪼갤 수 있는 값이 되어 속성은 최소 단위라는 정의에 어긋난다 (https://support.microsoft.com/en-us/office/database-design-basics-eb2159cf-1e30-401a-8084-bd4f9c9ca1f5)
  - 원문: "each cell can hold only one value. / break each piece of information into its smallest useful parts. / exists a single value, and never a list of values"
- [overstated] 보통 다음과 같이 대응하며, 파티션이나 역정규화 때문에 그대로 대응하지 않을 수 있다 (https://docs.oracle.com/en/database/oracle/sql-developer-data-modeler/23.1/dmdug/data-modeler-concepts-usage.html)
  - 원문: "Usually, an entity is mapped to table in the relational model. / As needed, denormalize the relational model or models. / Split or merge tables, or do both."
- [supported] 1:N은 N쪽에 FK를 둔다. 1:1은 어느 한쪽에 상대의 기본 키를 FK로 두거나 두 테이블이 같은 기본 키를 쓴다. (https://support.microsoft.com/en-us/office/database-design-basics-eb2159cf-1e30-401a-8084-bd4f9c9ca1f5)
  - 원문: "add it as an additional column or columns to the table on the "many" side / using the same primary key in both tables / choose one of the tables (either one) and insert its primary key in the other table as a foreign key"
- [supported] MySQL TIMESTAMP는 세션 시간대에서 UTC로 바꿔 저장하고 조회할 때 되돌리며 범위는 1970년~2038-01-19(UTC)이다. DATETIME은 변환이 없고 범위는 1000~9999년이다. (https://dev.mysql.com/doc/refman/8.4/en/datetime.html)
  - 원문: "MySQL converts TIMESTAMP values from the current time zone to UTC for storage, and back from UTC to the current time zone for retrieval. (This does not occur for other types such as DATETIME.)"
- [supported] MySQL은 보통 쓰기 락 요청을 읽기 락 요청보다 우선하므로, 대기 중인 DDL 뒤의 조회도 밀릴 수 있다. (https://dev.mysql.com/doc/refman/8.4/en/metadata-locking.html)
  - 원문: "Write lock requests have higher priority than read lock requests."
- [supported] 컬럼 이름 변경은 새 컬럼 추가 → 양쪽 쓰기와 기존 값 복사 → 읽기 전환 → 옛 컬럼 삭제 순서로 나눈다. (처방에 제시된 순서(별도 출처 확인 안 함, 일반적인 관행))
  - 원문: "Start dual-writing before you start reading from the new columns. / For a large table, backfill in batches. / Now the application can begin reading from the new schema. / the old column can finally be removed." (문서에서 글자로 확인하지 못함)
