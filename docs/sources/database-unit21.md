# 출처 기록: database/unit21

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `b33290d12004`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 40 · 조건 빠짐 8 · 과장 2 · 빠진 개념 2 · 그림 오류 0 · 흐름 2 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 공식 | [Apache Cassandra Documentation: Dynamo](https://cassandra.apache.org/doc/latest/cassandra/architecture/dynamo.html) (latest) | 71행, 104행, 126행, 120행 |
| 공식 | [Apache Cassandra Documentation: Guarantees](https://cassandra.apache.org/doc/latest/cassandra/architecture/guarantees.html) (latest) | 36행, 42행, 58행 |
| 공식 | [Apache Cassandra Documentation: Storage Engine](https://cassandra.apache.org/doc/latest/cassandra/architecture/storage-engine.html) (latest) | 27행 |
| 공식 | [Apache Cassandra Documentation: CQL Data Manipulation](https://cassandra.apache.org/doc/latest/cassandra/developing/cql/dml.html) (latest) | 120행 |
| 공식 | [Apache Cassandra Documentation: CQL Data Definition](https://cassandra.apache.org/doc/latest/cassandra/developing/cql/ddl.html) (latest) | 27행 |
| 공식 | [Apache Cassandra Documentation: Overview](https://cassandra.apache.org/doc/latest/cassandra/architecture/overview.html) (latest) | 185행 |
| 공식 | [MongoDB Manual: Transactions](https://www.mongodb.com/docs/manual/core/transactions/) (current) | 170행, 175행 |
| 공식 | [MongoDB Manual: Replication](https://www.mongodb.com/docs/manual/replication/) (current) | 62행 |
| 공식 | [MongoDB Manual: Read Concern](https://www.mongodb.com/docs/manual/reference/read-concern/) (current) | 직접 근거 아님 |
| 공식 | [MongoDB Manual: Embedded Data Versus References](https://www.mongodb.com/docs/manual/data-modeling/concepts/embedding-vs-references/) (current) | 136행, 137행, 138행 |
| 공식 | [MongoDB Manual: Data Modeling](https://www.mongodb.com/docs/manual/data-modeling/) (current) | 14행, 26행, 132행, 140행 |
| 공식 | [MongoDB Manual: $lookup](https://www.mongodb.com/docs/manual/reference/operator/aggregation/lookup/) (current) | 163행 |
| 공식 | [DynamoDB Developer Guide: Read consistency](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/HowItWorks.ReadConsistency.html) (latest) | 63행, 187행 |
| 공식 | [DynamoDB Developer Guide: Core components](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/HowItWorks.CoreComponents.html) (latest) | 25행 |
| 공식 | [DynamoDB Developer Guide: Choosing between relational (SQL) and NoSQL](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/SQLtoNoSQL.WhyDynamoDB.html) (latest) | 13행, 183행, 186행 |
| 공식 | [Redis: Sorted sets](https://redis.io/docs/latest/develop/data-types/sorted-sets/) (latest) | 202행 |
| 공식 | [Neo4j: What is a graph database](https://neo4j.com/docs/getting-started/graph-database/) (current) | 28행 |
| 공식 | [Apache HBase: Architecture Overview](https://hbase.apache.org/docs/architecture/overview) (current) | 직접 근거 아님 |
| 교재 | [Dynamo: Amazon's Highly Available Key-value Store (저자 공개 HTML)](https://www.allthingsdistributed.com/2007/10/amazons_dynamo.html) (SOSP 2007) | 90행, 106행, 116행, 117행 |
| 교재 | [Brewer, CAP Twelve Years Later: How the "Rules" Have Changed](https://www.infoq.com/articles/cap-twelve-years-later-how-the-rules-have-changed) (IEEE Computer 2012) | 40행, 44행 |
| 교재 | [Vogels, Eventually Consistent - Revisited](https://www.allthingsdistributed.com/2008/12/eventually_consistent.html) (2008 (CACM/ACM Queue 게재 글의 저자 공개본)) | 44행, 98행, 102행 |
| 교재 | [Kleppmann, A Critique of the CAP Theorem](https://ar5iv.labs.arxiv.org/html/1509.05393) (arXiv 1509.05393 (2015)) | 40행, 41행 |
| 교재 | [Preguiça, Baquero, Shapiro, Conflict-free Replicated Data Types (CRDTs)](https://ar5iv.labs.arxiv.org/html/1805.06358) (arXiv 1805.06358 (2018)) | 118행 |
| 교재 | [Characterizing and Adapting the Consistency-Latency Tradeoff in Distributed Key-value Stores](https://ar5iv.labs.arxiv.org/html/1509.02464) (arXiv 1509.02464 (2015)) | 81행, 82행, 84행 |
| 교재 | [Gilbert, Lynch, Brewer's Conjecture (PDF)](https://groups.csail.mit.edu/tds/papers/Gilbert/Brewer2.pdf) (2002) | 직접 근거 아님 (열지 못함) |
| 교재 | [Abadi, Consistency Tradeoffs in Modern Distributed Database System Design (PDF)](https://www.cs.umd.edu/~abadi/papers/abadi-pacelc.pdf) (IEEE Computer 2012) | 직접 근거 아님 (열지 못함) |

## 고칠 곳

- **25행 조건 빠짐**: 키 하나로만 접근하므로 해시로 노드에 쉽게 분산되고 메모리에 두기 좋다
  - 기본 접근이 키 단위라고 고치고, 대표 제품으로 든 DynamoDB는 정렬 키 범위 조회와 보조 인덱스 조회도 지원한다고 덧붙인다.
  - 원문: "A *secondary index* lets you query the data in the table using an alternate key, in addition to queries against the primary key."
  - 출처: [DynamoDB Developer Guide: Core components](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/HowItWorks.CoreComponents.html)
- **27행 조건 빠짐**: 행마다 다른 컬럼 집합을 가지는 넓은 컬럼 구조이고
  - 대표 제품인 Cassandra(CQL)는 테이블에 컬럼을 미리 정의한다고 밝히고, 행마다 컬럼이 자유롭다는 설명을 모든 컬럼형 제품에 적용하지 않는다(7절의 '동적 필드 허용'도 같은 조건이 필요하다).
  - 원문: "Every row in a CQL table will have the predefined columns defined at table creation."
  - 출처: [Apache Cassandra Documentation: CQL Data Definition](https://cassandra.apache.org/doc/latest/cassandra/developing/cql/ddl.html)
- **44행 과장**: 실제 선택지는 **CP 또는 AP** 둘뿐이다
  - 분단 중 한 요청에서 C와 A를 함께 보장할 수 없다는 뜻으로 좁히고, 시스템 전체가 둘 중 하나로 고정되는 것이 아니라 연산마다 선택이 다를 수 있다고 적는다.
  - 원문: "all three properties are more continuous than binary"
  - 출처: [Brewer, CAP Twelve Years Later: How the "Rules" Have Changed](https://www.infoq.com/articles/cap-twelve-years-later-how-the-rules-have-changed)
- **62행 조건 빠짐**: HBase, MongoDB(기본 설정)
  - MongoDB는 프라이머리 하나가 쓰기를 맡아 통상 CP로 분류되지만, 기본 읽기(local)로는 분단 중 옛 프라이머리에서 옛 값을 읽을 수 있고, 이를 막으려면 linearizable 읽기가 필요하다고 덧붙인다.
  - 원문: "When this occurs, clients that connect to the former primary may observe stale data despite having requested read preference"
  - 출처: [MongoDB Manual: Replication](https://www.mongodb.com/docs/manual/replication/)
- **63행 조건 빠짐**: Cassandra, DynamoDB
  - DynamoDB에도 MongoDB처럼 '(기본 설정)'을 붙이고, 요청에서 강한 일관성 읽기를 고를 수 있다고 3-2절의 예로 든다.
  - 원문: "Both tables and LSIs provide two read consistency options: *eventually consistent* (default) and *strongly consistent* reads."
  - 출처: [DynamoDB Developer Guide: Read consistency](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/HowItWorks.ReadConsistency.html)
- **118행 조건 빠짐**: 병합 연산이 교환·결합·멱등이라 어떤 순서로 합쳐도 같은 결과가 나오게 만든 자료구조
  - 이 조건은 상태를 주고받아 합치는 상태 기반 CRDT의 것이라고 한정한다. 연산을 전파하는 방식은 동시 연산의 교환 가능성을 조건으로 쓴다.
  - 원문: "concurrent effector operations commute"
  - 출처: [Preguiça, Baquero, Shapiro, Conflict-free Replicated Data Types (CRDTs)](https://ar5iv.labs.arxiv.org/html/1805.06358)
- **126행 과장**: 벡터 클럭과 CRDT는 "시계를 믿지 않고 인과 관계나 병합 법칙으로 해결한다"는 점이 같다
  - CRDT는 수렴을 보장할 뿐이고 LWW 계열 CRDT처럼 타임스탬프에 의존하는 것도 있다고 고친다. '시계를 믿지 않는다'는 벡터 클럭과 카운터 같은 일부 CRDT에만 적용한다.
  - 원문: "Cassandra uses a Last-Write-Wins Element-Set conflict-free replicated data type for each CQL row"
  - 출처: [Apache Cassandra Documentation: Dynamo](https://cassandra.apache.org/doc/latest/cassandra/architecture/dynamo.html)
- **137행 조건 빠짐**: 거의 바뀌지 않는다
  - 변경 빈도 기준은 여러 문서에 중복 저장한 데이터에만 적용된다고 밝힌다. 한 문서에만 속하고 함께 갱신되는 데이터는 자주 바뀌어도 임베딩이 맞을 수 있다.
  - 원문: "However, frequently updating duplicate data can cause heavy workloads and performance issues."
  - 출처: [MongoDB Manual: Embedded Data Versus References](https://www.mongodb.com/docs/manual/data-modeling/concepts/embedding-vs-references/)
- **138행 조건 빠짐**: 중복 때문에 여러 곳을 고쳐야 한다
  - '같은 데이터를 여러 문서에 복사했을 때'라는 조건을 붙이고, 한 문서에만 포함된 데이터는 단일 문서 쓰기로 원자적으로 고칠 수 있다고 적는다.
  - 원문: "You have data that's often updated together."
  - 출처: [MongoDB Manual: Embedded Data Versus References](https://www.mongodb.com/docs/manual/data-modeling/concepts/embedding-vs-references/)
- **163행 조건 빠짐**: 참조: 상품은 별도 컬렉션에 두고 ID로 연결한다 (조회마다 추가 쿼리)
  - 추가 쿼리를 보내거나 $lookup으로 서버에서 조인한다고 고치고, 어느 쪽이든 임베딩보다 읽기 비용이 늘 수 있다고 적는다.
  - 원문: "Performs a left outer join to a collection in the _same_ database to filter in documents from the foreign collection for processing."
  - 출처: [MongoDB Manual: $lookup](https://www.mongodb.com/docs/manual/reference/operator/aggregation/lookup/)

## 빠진 개념

- **CP 시스템이 분단 중 어느 쪽을 계속 동작시키는가 (과반 쪽만 쓰기 허용)**: 추적에서 A는 쓰기를 받고 B는 거부한다. 왜 A는 되고 B는 안 되는지, 양쪽이 모두 쓰기를 받으면 어떻게 되는지가 바로 이어지는 질문인데 답이 없다.
  - 원문: "In some circumstances, two nodes in a replica set may _transiently_ believe that they are the primary, but at most, one of them will be able to complete writes with { w: "majority" } write concern."
  - 출처: [MongoDB Manual: Replication](https://www.mongodb.com/docs/manual/replication/)
- **끝없이 늘어나는 데이터는 임베딩하지 않는다**: 임베딩 기준이 '항상 같이 읽는가, 바뀌는가'뿐이라, 댓글처럼 계속 쌓이는 1:N 데이터를 문서 하나에 넣어도 된다고 오해할 수 있다.
  - 원문: "Your embedded data grows without bounds."
  - 출처: [MongoDB Manual: Embedded Data Versus References](https://www.mongodb.com/docs/manual/data-modeling/concepts/embedding-vs-references/)

## 근거를 찾지 못한 곳

- 없음

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] 기본 접근이 키 단위다. DynamoDB는 정렬 키 범위 조회와 보조 인덱스 조회도 지원한다 (https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/HowItWorks.CoreComponents.html)
  - 원문: "To retrieve only a subset of songs by a particular artist, you can provide a value for Artist along with a range of values for SongTitle. / A secondary index lets you query the data in the table using an alternate key, in addition to queries against the primary key."
- [supported] 넓은 컬럼 구조다. HBase는 행마다 다른 컬럼을 둘 수 있지만 Cassandra CQL은 컬럼을 테이블에 미리 정의한다. 7절의 '동적 필드 허용'에도 예외가 있다고 적었다 (https://cassandra.apache.org/doc/latest/cassandra/developing/cql/ddl.html , https://hbase.apache.org/docs/datamodel)
  - 원문: "Every row in a CQL table will have the predefined columns defined at table creation. / column qualifiers are mutable and may differ greatly between rows."
- [supported] 분단 중 한 요청에서 C와 A를 함께 보장할 수 없다는 뜻의 선택이며, 연산마다 다를 수 있다 (https://www.infoq.com/articles/cap-twelve-years-later-how-the-rules-have-changed)
  - 원문: "the choice between C and A can occur many times within the same system at very fine granularity / can change according to the operation or even the specific data or user involved"
- [not_supported] 통상 CP로 분류되지만 local 읽기는 분단 중 옛 프라이머리에서 옛 값을 줄 수 있고, linearizable 읽기로 막는다 (https://www.mongodb.com/docs/manual/replication/ , https://www.mongodb.com/docs/manual/reference/read-concern-linearizable/)
  - 원문: "clients that connect to the former primary may observe stale data despite having requested read preference primary"
- [supported] DynamoDB(기본 설정)로 한정했다. 기본은 최종적 일관성 읽기이고, ConsistentRead로 강한 일관성 읽기를 고를 수 있다 (글로벌 보조 인덱스는 불가) (https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/HowItWorks.ReadConsistency.html)
  - 원문: "Eventually consistent is the default read consistent model for all read operations. / Strongly consistent reads from a global secondary index or a DynamoDB stream are not supported."
- [supported] 이 조건은 상태 기반 방식의 것이고, 연산을 전파하는 방식은 동시 연산의 교환 가능성이 조건이다 (https://ar5iv.labs.arxiv.org/html/1805.06358 (처방의 인용에 의존, 직접 열지 않음))
  - 원문: "replicas will converge to the same state if concurrent effector operations commute / the merge function must be commutative, associative, and idempotent" (문서에서 글자로 확인하지 못함)
- [not_supported] CRDT가 보장하는 것은 수렴이다. 카운터 같은 일부는 시계를 믿지 않지만 LWW 계열(Cassandra CQL 행)은 타임스탬프에 의존한다 (https://cassandra.apache.org/doc/latest/cassandra/architecture/dynamo.html)
  - 원문: "Cassandra uses a Last-Write-Wins Element-Set conflict-free replicated data type for each CQL row / Cassandra’s correctness does depend on these clocks"
- [supported] 여러 문서에 복사한 데이터의 기준이다. 한 문서에만 속하고 함께 갱신되는 데이터는 자주 바뀌어도 임베딩이 맞을 수 있다 (https://www.mongodb.com/docs/manual/data-modeling/concepts/embedding-vs-references/)
  - 원문: "if the duplicated data is updated often, using a reference to link related data may be a better approach. / You have data that's often updated together."
- [supported] 여러 문서에 복사했을 때만 그렇다. 한 문서 안의 데이터는 단일 문서 쓰기로 원자적으로 고친다 (https://www.mongodb.com/docs/manual/data-modeling/concepts/embedding-vs-references/)
  - 원문: "In MongoDB, a write operation is atomic on the level of a single document."
- [supported] 추가 쿼리를 보내거나 $lookup으로 서버에서 조인한다. 어느 쪽이든 임베딩보다 읽기 비용이 늘 수 있다 (https://www.mongodb.com/docs/manual/reference/operator/aggregation/lookup/ (처방의 인용에 의존, 직접 열지 않음))
  - 원문: "Performs a left outer join to a collection in the same database / Unindexed or correlated-subquery $lookup operations on large collections can slow down query performance."
- [overstated] 과반 방식의 CP는 과반과 연결된 쪽만 쓰기를 받는다. MongoDB에서는 소수 쪽 프라이머리가 세컨더리로 내려오고 과반 쪽이 새 프라이머리를 선출한다 (https://www.mongodb.com/docs/manual/core/replica-set-elections/)
  - 원문: "new writes to the former primary will eventually roll back / When the primary detects that it can only see a minority of voting nodes in the replica set, the primary steps down and becomes a secondary." (문서에서 글자로 확인하지 못함)
- [supported] linearizable 읽기는 프라이머리에서 문서 하나를 읽을 때 보장되며 더 느리다 (https://www.mongodb.com/docs/manual/reference/read-concern-linearizable/)
  - 원문: "Linearizable read concern guarantees only apply if read operations specify a query filter that uniquely identifies a single document."
- [supported] 끝없이 늘어나는 데이터는 임베딩하지 않고 참조한다 (https://www.mongodb.com/docs/manual/data-modeling/concepts/embedding-vs-references/)
  - 원문: "Your embedded data grows without bounds."
- [supported] HBase는 행마다 컬럼 한정자가 다를 수 있다 (https://hbase.apache.org/docs/datamodel)
  - 원문: "Though column families are fixed at table creation, column qualifiers are mutable and may differ greatly between rows."
