# 출처 기록: database/unit02

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `f0640eb5346d`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 26 · 조건 빠짐 3 · 과장 2 · 근거 못 찾음 1 · 빠진 개념 2 · 그림 오류 1 · 흐름 3 · 인용 불일치 1

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 표준 | [Jakarta Persistence 3.2 Specification](https://jakarta.ee/specifications/persistence/3.2/jakarta-persistence-spec-3.2) (3.2) | 106행 |
| 공식 | [MySQL 8.4 Reference Manual - FOREIGN KEY Constraints](https://dev.mysql.com/doc/refman/8.4/en/create-table-foreign-keys.html) (8.4) | 47행, 49행, 61행, 63행 |
| 공식 | [MySQL 8.4 Reference Manual - Multiple-Column Indexes](https://dev.mysql.com/doc/refman/8.4/en/multiple-column-indexes.html) (8.4) | 94행, 125행 |
| 공식 | [MySQL 8.4 Reference Manual - Range Optimization (Skip Scan)](https://dev.mysql.com/doc/refman/8.4/en/range-optimization.html) (8.4) | 94행 |
| 공식 | [MySQL 8.4 Reference Manual - Locking Reads](https://dev.mysql.com/doc/refman/8.4/en/innodb-locking-reads.html) (8.4) | 100행 |
| 공식 | [PostgreSQL 18 Documentation - Constraints](https://www.postgresql.org/docs/18/ddl-constraints.html) (18) | 18행, 19행, 48행, 63행, 90행, 94행, 123행 |
| 공식 | [erwin Help - Identifying Relationships in a Logical Model](https://bookshelf.quest.com/bookshelf/9.7.00/Bookshelf_Files/HTML/ERwin%20Help/Identifying_Relationships_in_a_Logical_Model.html) (9.7) | 3행, 15행, 22행 |
| 공식 | [CA ERwin Help - Optional Non-Identifying Relationships in the Physical Model](https://ftpdocs.broadcom.com/cadocs/0/CA%20ERwin%20Data%20Modeler%20r9%201-ENU/Bookshelf_Files/HTML/ERwin%20Help/Optional_Non-Identifying_Relationships_in_the_Physical_Model.html) (r9.1) | 69행, 74행, 76행 |
| 공식 | [CA ERwin Help - Mandatory Non-Identifying Relationships in the Physical Model](https://ftpdocs.broadcom.com/cadocs/0/CA%20ERwin%20Data%20Modeler%20r9%201-ENU/Bookshelf_Files/HTML/ERwin%20Help/Mandatory_Non-Identifying_Relationships_in_the_Physical_Model.html) (r9.1) | 3행, 16행, 73행, 116행 |
| 공식 | [Java SE 21 API - java.lang.Record](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/lang/Record.html) (21) | 직접 근거 아님 |
| 공식 | [ER/Studio Data Architect - IDEF1X Notation](https://docwiki.embarcadero.com/ERStudioDA/211/en/IDEF1X_Notation) (21.1) | 직접 근거 아님 (열지 못함) |
| 공식 | [Jakarta Persistence 3.2 API - EntityManager](https://jakarta.ee/specifications/persistence/3.2/apidocs/jakarta.persistence/jakarta/persistence/entitymanager) (3.2) | 직접 근거 아님 (열지 못함) |

## 고칠 곳

- **63행 과장**: 식별 관계가 보장하는 것은 "부모 없이 자식을 만들 수 없다"까지다
  - FK는 생성뿐 아니라 삭제 때도 작동해 옵션이 없으면 자식이 있는 부모의 삭제를 거부하므로, "부모 없는 자식이 생기거나 남지 않게 하는 것까지 보장하고, 부모를 지울 때 거부할지 함께 지울지는 ON DELETE가 정한다"로 고친다.
  - 원문: "For an `ON DELETE` or `ON UPDATE` that is not specified, the default action is always `NO ACTION`."
  - 출처: [MySQL 8.4 Reference Manual - FOREIGN KEY Constraints](https://dev.mysql.com/doc/refman/8.4/en/create-table-foreign-keys.html)
- **63행 과장**: 그래서 식별 관계에는 보통 `CASCADE`를 함께 둔다
  - "자식이 부모의 구성 요소라 혼자 존재할 수 없으면 CASCADE가 어울리고, 연결 테이블처럼 부모가 독립된 대상이면 RESTRICT도 쓴다"로 조건을 붙인다.
  - 원문: "But products and orders are different things, and so making a deletion of a product automatically cause the deletion of some order items could be considered problematic."
  - 출처: [PostgreSQL 18 Documentation - Constraints](https://www.postgresql.org/docs/18/ddl-constraints.html)
- **94행 조건 빠짐**: `line_no`만으로 조회하는 쿼리는 이 인덱스로 읽을 구간을 좁힐 수 없다
  - "일반적으로 좁힐 수 없다"로 낮추고, 조건이 맞으면 스킵 스캔으로 일부 건너뛰는 예외가 있다고 unit14 참고에 덧붙인다.
  - 원문: "Using this strategy decreases the number of accessed rows because MySQL skips the rows that do not qualify for each constructed range."
  - 출처: [MySQL 8.4 Reference Manual - Range Optimization (Skip Scan)](https://dev.mysql.com/doc/refman/8.4/en/range-optimization.html)
- **106행 조건 빠짐**: 복합키를 쓰면 키 클래스에 `equals`와 `hashCode`를 직접 구현하고
  - "키 클래스에는 equals와 hashCode가 있어야 한다. 일반 클래스면 직접 구현하고, Jakarta Persistence 3.2처럼 record를 키 클래스로 쓸 수 있으면 자동으로 제공된다"로 고친다.
  - 원문: "the primary key class may be any Java record type"
  - 출처: [Jakarta Persistence 3.2 Specification](https://jakarta.ee/specifications/persistence/3.2/jakarta-persistence-spec-3.2)
- **116행 조건 빠짐**: | 자식이 부모 없이 의미가 있는가        | 없다 (주문 없는 주문상세)
  - 부모가 꼭 필요한 자식은 필수 비식별 관계(FK NOT NULL)로도 표현되므로, 이 질문은 FK의 NULL 허용 여부를 정하는 기준으로 옮기고 식별 관계 선택은 "부모 키 범위 안에서 식별하는가"로 판단하게 한다.
  - 원문: "Therefore, the foreign key cannot be null."
  - 출처: [CA ERwin Help - Mandatory Non-Identifying Relationships in the Physical Model](https://ftpdocs.broadcom.com/cadocs/0/CA%20ERwin%20Data%20Modeler%20r9%201-ENU/Bookshelf_Files/HTML/ERwin%20Help/Mandatory_Non-Identifying_Relationships_in_the_Physical_Model.html)
- **그림 database/unit02/key-propagation.png**: ①의 'FK도 (order_id, line_no, opt_no) 3컬럼'을 'FK는 (order_id, line_no) 2컬럼'으로 바꿔야 한다. 그래야 ②의 'FK는 item_id 1컬럼'과 같은 관계(item_option → order_item)를 비교하게 되고, 본문의 '(order_id, line_no) 두 컬럼을 모두 들고 가야 한다'와도 맞는다. 또 ②에서는 item_option도 PK가 1개이므로 제목 '자식만 대리키를 두면'은 '자식부터 대리키를 두면'이 맞다.

## 빠진 개념

- **식별 관계의 FK에는 ON DELETE SET NULL을 쓸 수 없다**: 2절이 식별 관계에는 CASCADE, 비식별 관계에는 SET NULL을 보여 주지만 왜 식별 관계에서는 SET NULL을 고를 수 없는지 답이 없다. FK 컬럼이 PK라서 NULL이 될 수 없다는 점이 삭제 방식 차이의 핵심 이유다.
  - 원문: "If you specify a `SET NULL` action, _make sure that you have not declared the columns in the child table as `NOT NULL`_." (문서에서 글자로 확인하지 못함)
  - 출처: [MySQL 8.4 Reference Manual - FOREIGN KEY Constraints](https://dev.mysql.com/doc/refman/8.4/en/create-table-foreign-keys.html)
- **1:1 식별 관계 (부모 키 하나가 그대로 자식 PK)**: 노트의 식별 관계 예가 모두 복합키라서 식별 관계는 항상 복합키라고 잘못 알기 쉽다. 부모 키만으로 자식 PK를 이루면 컬럼 1개짜리 식별 관계가 되고 키 클래스도 필요 없다.

## 근거를 찾지 못한 곳

- 106행: 조회할 때 키 객체를 먼저 만들어야 하며

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] 부모 없는 자식이 생기거나 남지 않게 하는 것까지 보장한다. 부모 삭제를 거부할지 함께 지울지는 ON DELETE가 정하고, MySQL은 생략하면 NO ACTION이라 삭제를 거부한다 (https://dev.mysql.com/doc/refman/8.4/en/create-table-foreign-keys.html)
  - 원문: "MySQL rejects any INSERT or UPDATE operation that attempts to create a foreign key value in a child table if there is no matching candidate key value in the parent table. / For an ON DELETE or ON UPDATE that is not specified, the default action is always NO ACTION. / NO ACTION: ... For InnoDB, this is equivalent to RESTRICT; the delete or update operation for the parent table is immediately rejected"
- [overstated] 자식이 부모의 구성 요소라 혼자 존재할 수 없으면 보통 CASCADE를 두고, 연결 테이블처럼 부모가 독립된 대상이면 RESTRICT도 쓴다 (https://www.postgresql.org/docs/18/ddl-constraints.html (처방에 인용된 원문 기준, 이번에 직접 열지는 않음))
  - 원문: "When the referencing table represents something that is a component of what is represented by the referenced table and cannot exist independently, then CASCADE could be appropriate. If the two tables represent independent objects, then RESTRICT or NO ACTION is more appropriate"
- [supported] 키 클래스에는 equals와 hashCode가 있어야 한다. 일반 클래스면 직접 구현하고, record 키 클래스면 자동으로 제공된다 (https://jakarta.ee/specifications/persistence/3.2/jakarta-persistence-spec-3.2)
  - 원문: "The primary key class must define equals and hashCode methods. / Alternatively, the primary key class may be any Java record type"
- [supported] EntityManager.find처럼 기본 키로 엔티티를 찾을 때 키 객체를 만들어 넘긴다 (javadoc 원문은 열지 못함(404). 검색 결과 요약만 확인: https://www.objectdb.com/api/java/jpa/EntityManager/find(Class,Object,FindOption~))
  - 원문: "Find by primary key. Search for an entity of the specified class and primary key. / (IllegalArgumentException) if the second argument is not a valid type for that entity's primary key or is null" (문서에서 글자로 확인하지 못함)
- [supported] 이 질문은 FK의 NULL 허용 기준으로 3절에 옮김. 의미가 있으면 비식별 + NULL 허용, 없으면 식별 또는 필수 비식별(NOT NULL). 식별 관계 선택은 부모 키 범위 안의 식별 여부로 판단 (https://ftpdocs.broadcom.com/cadocs/0/CA%20ERwin%20Data%20Modeler%20r9%201-ENU/Bookshelf_Files/HTML/ERwin%20Help/Mandatory_Non-Identifying_Relationships_in_the_Physical_Model.html (처방에 인용된 원문 기준, 이번에 직접 열지는 않음))
  - 원문: "Therefore, the foreign key cannot be null. / this implies that an instance in the child entity can only exist if an associated parent instance also exists. / an instance of the child entity is not identified through its association with a parent entity" (문서에서 글자로 확인하지 못함)
- [supported] 일반적으로 좁힐 수 없고, 조건이 맞으면 스킵 스캔으로 일부를 건너뛰는 예외가 있다 (https://dev.mysql.com/doc/refman/8.4/en/range-optimization.html)
  - 원문: "A range scan is more efficient than a full index scan, but cannot be used in this case because there is no condition on f1, the first index column. The optimizer can perform multiple range scans, one for each value of f1, using a method called Skip Scan"
- [supported] '고를 수 있는 삭제 옵션'을 바꾼다 (https://dev.mysql.com/doc/refman/8.4/en/create-table-foreign-keys.html)
  - 원문: "If you specify a SET NULL action, make sure that you have not declared the columns in the child table as NOT NULL." (문서에서 글자로 확인하지 못함)
- [supported] 식별 관계의 FK에는 ON DELETE SET NULL을 쓸 수 없다 (FK 컬럼이 PK라 NULL 불가) (https://dev.mysql.com/doc/refman/8.4/en/create-table-foreign-keys.html)
  - 원문: "If you specify a SET NULL action, make sure that you have not declared the columns in the child table as NOT NULL." (문서에서 글자로 확인하지 못함)
- [supported] MySQL은 ON DELETE를 생략하면 NO ACTION이며 자식이 있는 부모의 삭제를 거부한다 (https://dev.mysql.com/doc/refman/8.4/en/create-table-foreign-keys.html)
  - 원문: "For an ON DELETE or ON UPDATE that is not specified, the default action is always NO ACTION."
- [supported] 부모 PK가 단일 컬럼인 1:1 식별 관계는 @OneToOne 연관에 @Id를 붙이며 키 클래스가 필요 없다 (https://jakarta.ee/specifications/persistence/3.2/jakarta-persistence-spec-3.2)
  - 원문: "If a dependent entity has a single primary key attribute annotated Id"
- [supported] Jakarta Persistence 3.2는 record를 키 클래스로 쓸 수 있다 (https://jakarta.ee/specifications/persistence/3.2/jakarta-persistence-spec-3.2)
  - 원문: "Alternatively, the primary key class may be any Java record type, in which case it need not have a constructor with no parameters."
