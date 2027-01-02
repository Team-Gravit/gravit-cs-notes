# 출처 기록: database/unit12

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `e778a4e36e44`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 46 · 틀림 2 · 조건 빠짐 4 · 근거 못 찾음 3 · 빠진 개념 1 · 그림 오류 1 · 흐름 3 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 공식 | [Database normalization description](https://learn.microsoft.com/en-us/troubleshoot/microsoft-365-apps/access/database-normalization-description) (2026-06-19 갱신) | 3행, 77행, 239행 |
| 공식 | [Understand star schema and the importance for Power BI](https://learn.microsoft.com/en-us/power-bi/guidance/star-schema) (2026-12-16 갱신) | 273행 |
| 공식 | [Online Analytical Processing - Azure Architecture Center](https://learn.microsoft.com/en-us/azure/architecture/data-guide/relational-data/online-analytical-processing) (2026-11-13 갱신) | 270행, 269행, 275행 |
| 공식 | [Working with DB instance read replicas (Amazon RDS)](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_ReadRepl.html) (latest) | 275행 |
| 교재 | [Database System Concepts 공식 슬라이드 7장 정규화](https://www.db-book.com/slides-dir/PDF-dir/ch7.pdf) (7판) | 10행, 26행, 40행, 54행, 57행, 59행, 69행, 77행, 139행, 168행, 182행, 210행, 212행, 위치 못 찾음·그림, 216행, 218행, 223행, 248행, 261행 |
| 교재 | [William Kent, A Simple Guide to Five Normal Forms in Relational Database Theory (저자 사이트)](https://www.bkent.net/Doc/simple5.htm) (1982) | 7행, 8행, 9행, 16행, 27행, 28행, 32행, 44행, 45행, 46행, 48행, 114행, 116행, 133행, 139행, 149행, 232행, 235행, 240행 |

## 고칠 곳

- **8행 조건 빠짐**: 복합키의 일부만으로 정해지는 속성이 있는가?
  - 2NF가 따지는 대상은 주요 속성이 아닌 속성이므로 '후보키의 일부만으로 정해지는, 어떤 후보키에도 속하지 않는 속성이 있는가?'로 고친다. 지금 질문대로면 6절 표가 후보키 (학생번호, 교수)와 교수 → 특강이름 때문에 2NF 위반으로 잘못 판정되어 '3NF는 만족한다'는 설명과 충돌한다.
  - 원문: "a non-key field is a fact about a subset of a key"
  - 출처: [William Kent, A Simple Guide to Five Normal Forms in Relational Database Theory (저자 사이트)](https://www.bkent.net/Doc/simple5.htm)
- **10행 틀림**: 후보키가 아닌 결정자
  - 결정자가 최소가 아닌 슈퍼키여도 BCNF 위반이 아니므로, 같은 행의 질문과 맞춰 '슈퍼키가 아닌 결정자'로 고친다.
  - 원문: "is a superkey for R"
  - 출처: [Database System Concepts 공식 슬라이드 7장 정규화](https://www.db-book.com/slides-dir/PDF-dir/ch7.pdf)
- **69행 조건 빠짐**: 확정한 FD는 키와 UNIQUE 제약으로 선언한다
  - 키와 UNIQUE로 선언할 수 있는 것은 결정자가 그 테이블의 슈퍼키인 FD뿐이고, '교수 → 특강이름'처럼 슈퍼키가 아닌 결정자의 FD는 분해해서 결정자를 키로 만들어야 선언할 수 있다고 덧붙인다.
  - 원문: "SQL does not provide a direct way of specifying functional dependencies other than superkeys"
  - 출처: [Database System Concepts 공식 슬라이드 7장 정규화](https://www.db-book.com/slides-dir/PDF-dir/ch7.pdf)
- **114행 조건 빠짐**: 모든 속성이 기본키 **전체**에 종속되게 한다
  - '주요 속성이 아닌 모든 속성이 각 후보키 전체에 종속되게 한다'로 고치고, 후보키가 하나일 때는 그 키가 곧 기본키라고 덧붙인다.
  - 원문: "a non-key field must provide a fact about the key"
  - 출처: [William Kent, A Simple Guide to Five Normal Forms in Relational Database Theory (저자 사이트)](https://www.bkent.net/Doc/simple5.htm)
- **위치 못 찾음·그림 조건 빠짐**: 공통 속성이 한쪽의 키여야 조인이 원본을 되살린다
  - 키 조건은 항상 충분조건이지만 필요조건인 것은 제약이 모두 함수 종속일 때뿐이므로, 그림 문구를 '공통 속성이 한쪽의 키이면 조인이 원본을 되살린다'로 고쳐 본문의 '이면'과 맞춘다.
  - 원문: "the dependencies are a necessary condition only if all constraints are functional dependencies"
  - 출처: [Database System Concepts 공식 슬라이드 7장 정규화](https://www.db-book.com/slides-dir/PDF-dir/ch7.pdf)
- **261행 틀림**: | **수직/수평 분할**   | 자주 쓰는 부분만 읽는다
  - 역정규화는 정규형을 낮춰 중복을 들이는 일인데 분할은 테이블을 합치지도 중복을 더하지도 않으므로, 이 행을 빼거나 '역정규화와 별개인 물리 설계 기법(unit20 참고)'이라고 표 밖에 적는다.
  - 원문: "Use denormalized relation containing attributes of course as well as prereq"
  - 출처: [Database System Concepts 공식 슬라이드 7장 정규화](https://www.db-book.com/slides-dir/PDF-dir/ch7.pdf)
- **그림 database/unit12/lossless-join.png**: 행 수와 가짜 행은 모두 맞다. 맨 아래 문구 '공통 속성이 한쪽의 키여야 조인이 원본을 되살린다'만 본문과 맞게 '공통 속성이 한쪽의 키이면 조인이 원본을 되살린다'로 바꿔야 한다.

## 빠진 개념

- **BCNF 다음 단계가 있는 이유 (제4정규형과 다치 종속)**: 노트가 BCNF에서 끝나면서 '정규형은 높을수록 좋다'는 오해를 다루므로 BCNF로 중복이 다 없어지는지가 바로 궁금해진다. 직원의 기술과 언어처럼 서로 독립인 여러 값을 한 테이블에 두면 BCNF여도 중복이 남는다는 점과, 실무에서는 거의 쓰지 않는다는 점만 알면 된다.
  - 원문: "Under fourth normal form, a record type should not contain two or more independent multi-valued facts about an entity." (문서에서 글자로 확인하지 못함)
  - 출처: [William Kent, A Simple Guide to Five Normal Forms in Relational Database Theory (저자 사이트)](https://www.bkent.net/Doc/simple5.htm)

## 근거를 찾지 못한 곳

- 84행: 하나의 컬럼은 **같은 타입**의 값을 가진다
- 85행: 각 컬럼이 **유일한 이름**을 가진다
- 86행: 컬럼의 **순서가 상관없어야** 한다

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] 후보 키의 일부만으로 정해지는, 어떤 후보 키에도 속하지 않는 속성이 있는가? (https://www.bkent.net/Doc/simple5.htm)
  - 원문: "Second normal form is violated when a non-key field is a fact about a subset of a key." (문서에서 글자로 확인하지 못함)
- [not_supported] 주요 속성이 아닌 모든 속성이 각 후보 키 전체에 종속되게 하며, 후보 키의 일부가 이런 속성의 결정자가 되어서는 안 된다. 후보 키가 하나면 그 키가 기본 키다 (8절 '2NF와 3NF' 행도 함께 수정) (https://www.bkent.net/Doc/simple5.htm)
  - 원문: "a non-key field must provide a fact about the key, us the whole key, and nothing but the key." (문서에서 글자로 확인하지 못함)
- [supported] 슈퍼 키가 아닌 결정자 (https://www.db-book.com/slides-dir/PDF-dir/ch7.pdf)
  - 원문: "A relation schema R is in BCNF with respect to a set F of functional dependencies"
- [supported] 결정자가 그 테이블의 슈퍼 키인 FD만 키·UNIQUE로 선언하고, 그렇지 않은 FD는 분해해 결정자를 키로 만들어야 선언할 수 있다 (https://www.db-book.com/slides-dir/PDF-dir/ch7.pdf)
  - 원문: "SQL does not provide a direct way of specifying functional dependencies other than superkeys."
- [not_supported] 중복을 더하지 않는, 역정규화와 별개인 물리 설계 기법 (unit20 참고) (https://www.db-book.com/slides-dir/PDF-dir/ch7.pdf)
- [supported] BCNF여도 서로 독립인 여러 값(다치 종속)을 한 테이블에 두면 중복이 남을 수 있고, 4NF는 (직원, 기술)과 (직원, 언어)로 나눈다 (https://www.bkent.net/Doc/simple5.htm)
  - 원문: "Under fourth normal form, a record type should not contain two or more independent multi-valued facts about an entity." (문서에서 글자로 확인하지 못함)
- [supported] 복합 외래 키가 (교수, 특강이름)을 참조하려면 참조되는 쪽에 그 조합의 기본 키·UNIQUE 제약(또는 부분 인덱스가 아닌 유니크 인덱스)이 필요하다 (https://www.postgresql.org/docs/current/ddl-constraints.html)
  - 원문: "A foreign key must reference columns that either are a primary key or form a unique constraint, or are columns from a non-partial unique index."
- [not_supported] 특강이름을 학생 쪽 테이블에도 두는 방법은 중복을 다시 허용하며, 두 테이블의 값은 복합 외래 키로 맞춘다 (처방의 흐름 지적 반영 (설계에서 따라 나오는 내용, 별도 문서 확인 없음))
