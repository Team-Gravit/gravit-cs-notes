# 데이터베이스 용어

정하는 기준과 적용하는 과목은 [용어집 안내](README.md)에 있다. 여러 과목이 함께 쓰는 말은 [CS 공통 용어](cs.md)에 있다.

**참고한 문서**: [PostgreSQL 한국어 매뉴얼](https://www.postgresql.kr/docs/current/)와 [Microsoft Learn 한국어 문서](https://learn.microsoft.com/ko-kr/)의 SQL Server 부분. MySQL은 한국어 공식 문서가 없어, MySQL에만 있는 말(갭 락, 넥스트 키 락)은 영어 이름을 소리대로 적는다.

## 쓰는 말과 쓰지 않는 말

`tools/check_note.py`가 이 표의 마지막 칸을 읽어 검사한다. 쉼표로 나눠 적는다.

| **쓰는 말** | **영어** | **쓰지 않는 말** |
| --- | --- | --- |
| **기본 키** | primary key | 기본키, 주 키, 프라이머리 키 |
| **외래 키** | foreign key | 외래키 |
| **후보 키** | candidate key | 후보키 |
| **대체 키** | alternate key | 대체키 |
| **복합 키** | composite key | 복합키 |
| **슈퍼 키** | super key | 슈퍼키 |
| **유니크 키** | unique key | 고유 키 |
| **컬럼** | column | 칼럼 |
| **제약 조건** | constraint | 제약조건 |
| **보조 인덱스** | secondary index | 세컨더리 인덱스, 비클러스터형 인덱스 |
| **클러스터드 인덱스** | clustered index | 클러스터형 인덱스, 클러스터링 인덱스 |
| **복합 인덱스** | composite index | 결합 인덱스, 다중 컬럼 인덱스 |
| **커버링 인덱스** | covering index | 커버 인덱스, 포괄 인덱스 |
| **실행 계획** | execution plan | 실행계획 |
| **옵티마이저** | optimizer | 최적화기, 최적화 프로그램 |
| **풀 테이블 스캔** | full table scan | 테이블 풀 스캔, 전체 테이블 스캔 |
| **서브쿼리** | subquery | 서브 쿼리, 하위 쿼리, 부질의 |
| **집계 함수** | aggregate function | 집합 함수 |
| **내부 조인** | inner join | 이너 조인, 내부조인 |
| **외부 조인** | outer join | 아우터 조인, 외부조인 |
| **격리 수준** | isolation level | 고립 수준, 격리 레벨 |
| **격리성** | isolation | 고립성 |
| **공유 락** | shared lock | 공유 잠금 |
| **배타 락** | exclusive lock | 배타 잠금, 배타적 잠금 |
| **낙관적 락** | optimistic lock | 낙관적 잠금 |
| **비관적 락** | pessimistic lock | 비관적 잠금 |
| **넥스트 키 락** | next-key lock | 넥스트키 락 |
| **커넥션 풀** | connection pool | 연결 풀, 커넥션풀 |
| **역정규화** | denormalization | 반정규화, 비정규화 |
| **샤드 키** | shard key | 샤딩 키 |
| **복제** | replication | 레플리케이션 |
| **복제본** | replica | 레플리카, 리플리카 |

그대로 쓰는 말: 무결성, 테이블, 뷰, 스키마, 트랜잭션, 커밋, 롤백, 카디널리티, 선택도, 갭 락, 샤딩, 파티셔닝, 이상 현상

## 뜻을 구분해서 쓰는 말

| **말** | **쓰는 때** |
| --- | --- |
| **릴레이션·튜플·속성 / 테이블·행·컬럼** | 관계형 모델의 이론을 설명할 때는 릴레이션·튜플·속성, SQL과 실제 DB를 설명할 때는 테이블·행·컬럼 |
| **열 / 컬럼** | DB의 column은 컬럼. 열은 그림이나 표의 배치를 말할 때만 쓴다 |
| **정규화 전 / 역정규화** | 아직 정규화하지 않은 것은 정규화 전, 정규화한 것을 일부러 되돌리는 것은 역정규화 |
| **파티셔닝 / 샤딩** | 한 DB 서버 안에서 나누는 것은 파티셔닝, 여러 서버로 나누는 것은 샤딩 |
| **INNER JOIN / 내부 조인** | SQL 문법을 가리킬 때는 대문자 키워드, 뜻을 설명할 때는 내부 조인 |

## 공식 문서만으로 정하기 어려웠던 말

| **고른 말** | **공식 문서에서 쓰는 말** | **고른 이유** |
| --- | --- | --- |
| **컬럼** | PostgreSQL 칼럼, Microsoft 열과 컬럼 | 열은 표의 배치와 헷갈리고, 국내 DB 문서와 도구에서 컬럼을 널리 쓴다. 표준 표기는 칼럼이다 |
| **기본 키 등의 띄어쓰기** | Microsoft 기본 키, PostgreSQL 기본키 | 외래 키, 공개 키까지 모두 같은 규칙으로 띄어 쓸 수 있다 |
| **보조 인덱스 / 클러스터드 인덱스** | Microsoft 비클러스터형 인덱스와 클러스터형 인덱스 | MySQL(InnoDB) 기준으로 설명하므로 secondary index를 그대로 옮긴다 |
| **서브쿼리** | PostgreSQL 서브쿼리, Microsoft 하위 쿼리 | 사람이 번역한 PostgreSQL 매뉴얼을 따른다 |
| **옵티마이저** | PostgreSQL 최적화기, Microsoft 최적화 프로그램 | 문서마다 다르고, 도구와 오류 메시지의 optimizer와 바로 이어진다 |
| **역정규화** | Microsoft 비정규화 | 비정규화는 정규화하지 않은 상태로도 읽힌다 |
| **복제본** | Microsoft 복제본, PostgreSQL 리플리카 | 복제와 짝이 맞는다 |

2027-01-02에 확인한 것이다. 공식 문서의 번역이 바뀌면 다시 확인한다.
