# 출처 기록: database/unit04

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `45ab0092d2cc`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 32 · 조건 빠짐 1 · 과장 2 · 근거 못 찾음 4 · 빠진 개념 0 · 그림 오류 0 · 흐름 3 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 표준 | [RFC 9562: Universally Unique IDentifiers (UUIDs)](https://www.rfc-editor.org/rfc/rfc9562.html) (RFC 9562 (RFC 4122 대체)) | 121행, 122행, 139행, 129행, 130행, 137행 |
| 공식 | [PostgreSQL Documentation: 5.5 Constraints](https://www.postgresql.org/docs/current/ddl-constraints.html) (19 (current)) | 66행, 72행, 78행, 103행 |
| 공식 | [PostgreSQL Documentation: 11.6 Unique Indexes](https://www.postgresql.org/docs/current/indexes-unique.html) (19 (current)) | 68행, 156행 |
| 공식 | [PostgreSQL Documentation: Comparison Functions and Operators](https://www.postgresql.org/docs/current/functions-comparison.html) (19 (current)) | 66행 |
| 공식 | [MySQL 8.4 Reference Manual: 17.6.2.1 Clustered and Secondary Indexes](https://dev.mysql.com/doc/refman/8.4/en/innodb-index-types.html) (8.4) | 5행, 70행, 133행 |
| 공식 | [MySQL 8.4 Reference Manual: The Physical Structure of an InnoDB Index](https://dev.mysql.com/doc/refman/8.4/en/innodb-physical-structure.html) (8.4) | 137행 |
| 공식 | [MySQL 8.4 Reference Manual: CREATE TABLE Statement](https://dev.mysql.com/doc/refman/8.4/en/create-table.html) (8.4) | 64행, 85행, 107행, 122행, 154행 |
| 공식 | [MySQL 8.4 Reference Manual: Optimizing Storage Layout for InnoDB Tables](https://dev.mysql.com/doc/refman/8.4/en/optimizing-innodb-storage-layout.html) (8.4) | 70행 |
| 공식 | [MySQL 8.4 Reference Manual: Configuring the Merge Threshold for Index Pages](https://dev.mysql.com/doc/refman/8.4/en/index-page-merge-threshold.html) (8.4) | 직접 근거 아님 |
| 공식 | [ULID Specification](https://github.com/ulid/spec) (master) | 120행, 131행 |
| 공식 | [OWASP Insecure Direct Object Reference Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Insecure_Direct_Object_Reference_Prevention_Cheat_Sheet.html) (현재판) | 145행 |
| 교재 | [Database Design 2nd Edition, Chapter 8 The Entity Relationship Data Model](https://opentextbc.ca/dbdesign01/chapter/chapter-8-entity-relationship-model/) (2판) | 직접 근거 아님 (열지 못함) |
| 교재 | [A Practical Introduction to Databases: 3.3 Normalization](https://runestone.academy/ns/books/published/practical_db/PART3_RELATIONAL_DATABASE_THEORY/03-normalization/normalization.html) | 직접 근거 아님 (열지 못함) |
| 교재 | [Database System Concepts 공식 슬라이드 2장 관계형 모델](https://www.db-book.com/slides-dir/PDF-dir/ch2.pdf) (7판) | 5행, 18행, 42행, 44행, 34행 |

## 고칠 곳

- **120행 조건 빠짐**: UUID 128비트(16바이트), ULID 문자 26자
  - ULID도 값 자체는 UUID와 같은 128비트(16바이트)이고 26자는 문자열로 표기했을 때의 길이라고 적는다.
  - 원문: "128-bit compatibility with UUID"
  - 출처: [ULID Specification](https://github.com/ulid/spec)
- **139행 과장**: 랜덤 키의 장점(분산 생성, 추측 어려움)을 대부분 유지하면서
  - 6절 표의 '추측하기 어렵다'와 이 문장을 '일련번호보다 추측하기 어렵지만 추측이 어렵다는 점을 보안 근거로 삼으면 안 된다'로 낮춘다.
  - 원문: "Implementations SHOULD NOT assume that UUIDs are hard to guess."
  - 출처: [RFC 9562: Universally Unique IDentifiers (UUIDs)](https://www.rfc-editor.org/rfc/rfc9562.html)
- **131행 과장**: 사전순 = 시간순
  - 밀리초 단위로만 사전순이 시간순과 맞고, 같은 밀리초 안의 순서는 단조 증가 생성 방식을 쓰지 않으면 보장되지 않는다고 적는다.
  - 원문: "Within the same millisecond, sort order is not guaranteed"
  - 출처: [ULID Specification](https://github.com/ulid/spec)

## 빠진 개념

- 없음

## 근거를 찾지 못한 곳

- 45행: 기본키로 뽑히지 않은 나머지 후보키
- 68행: 동시에 들어온 두 요청이 둘 다 확인을 통과할 수 있어서 막지 못한다
- 103행: 기본키를 자연키로 잡았다가 값이 바뀌면 그 값을 참조하는 모든 행을 함께 바꿔야 한다
- 122행: 노드마다 카운터가 달라 충돌 위험

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [overstated] 일련번호보다 추측하기 어렵다. RFC 9562는 UUID가 추측하기 어렵다고 가정하지 말라고 하므로 보안 근거로 삼으면 안 된다 (https://www.rfc-editor.org/rfc/rfc9562.html)
  - 원문: "Implementations SHOULD NOT assume that UUIDs are hard to guess. For example, they MUST NOT be used as security capabilities"
- [supported] 밀리초 단위로 사전순이 시간순이며, 같은 밀리초 안의 순서는 단조 증가 생성 방식을 쓰지 않으면 보장되지 않는다 (https://github.com/ulid/spec)
  - 원문: "Within the same millisecond, sort order is not guaranteed"
- [supported] 둘 다 128비트(16바이트)이고 26자는 ULID를 문자열로 표기한 길이다 (https://github.com/ulid/spec)
  - 원문: "Canonically encoded as a 26 character string, as opposed to the 36 character UUID"
- [supported] 하나 이상 (여러 개 가능). 본문 표와 그림을 함께 고쳤다 (처방의 흐름 지적 (후보 키 정의에 따른 표현 정정, 외부 출처 확인 없음))
  - 원문: "Every relation without NULL values will have at least one candidate key / a relation can have multiple candidate keys" (문서에서 글자로 확인하지 못함)
- [supported] InnoDB의 페이지는 행을 모아 저장하는 고정 크기 단위다 (기본 16KB이며 노트에는 수치를 넣지 않음) (https://dev.mysql.com/doc/refman/8.4/en/innodb-physical-structure.html)
  - 원문: "Every tablespace in a MySQL instance has the same page size. By default, all tablespaces have a page size of 16KB"
- [not_supported] 가득 찬 페이지 중간에 끼워 넣으려면 행 일부를 새 페이지로 나눠 옮겨야 한다 (처방의 설명을 따름. 위 MySQL 문서에서는 순차·랜덤 삽입의 페이지 채움률 차이만 확인했고 분할 과정 설명은 찾지 못함)
  - 원문: "If records are inserted in a random order, the pages are from 1/2 to 15/16 full." (문서에서 글자로 확인하지 못함)
- [overstated] UUID는 가능하면 128비트 바이너리로 저장한다 (기존 문장을 확인) (https://www.rfc-editor.org/rfc/rfc9562.html)
  - 원문: "Thus, where feasible, UUIDs SHOULD be stored within database applications as the underlying 128-bit binary value."
