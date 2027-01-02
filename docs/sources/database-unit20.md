# 출처 기록: database/unit20

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `60b4c629aa44`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 53 · 조건 빠짐 6 · 과장 5 · 근거 못 찾음 2 · 빠진 개념 5 · 그림 오류 0 · 흐름 2 · 인용 불일치 1

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 공식 | [MySQL 8.4 Reference Manual - Partition Pruning](https://dev.mysql.com/doc/refman/8.4/en/partitioning-pruning.html) (8.4) | 54행, 77행, 82행, 87행, 88행 |
| 공식 | [MySQL 8.4 - Partitioning Keys, Primary Keys, and Unique Keys](https://dev.mysql.com/doc/refman/8.4/en/partitioning-limitations-partitioning-keys-unique-keys.html) (8.4) | 71행 |
| 공식 | [MySQL 8.4 - Management of RANGE and LIST Partitions](https://dev.mysql.com/doc/refman/8.4/en/partitioning-management-range-list.html) (8.4) | 99행, 104행, 106행, 108행 |
| 공식 | [MySQL 8.4 - RANGE Partitioning](https://dev.mysql.com/doc/refman/8.4/en/partitioning-range.html) (8.4) | 50행, 67행 |
| 공식 | [MySQL 8.4 - LIST Partitioning](https://dev.mysql.com/doc/refman/8.4/en/partitioning-list.html) (8.4) | 52행 |
| 공식 | [MySQL 8.4 - Partitioning Types](https://dev.mysql.com/doc/refman/8.4/en/partitioning-types.html) (8.4) | 44행, 52행 |
| 공식 | [MySQL 8.4 - Overview of Partitioning](https://dev.mysql.com/doc/refman/8.4/en/partitioning-overview.html) (8.4) | 40행 |
| 공식 | [MySQL 8.4 - Partitioning Limitations Relating to Storage Engines](https://dev.mysql.com/doc/refman/8.4/en/partitioning-limitations-storage-engines.html) (8.4) | 직접 근거 아님 |
| 공식 | [Azure Architecture Center - Sharding pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/sharding) (2026-12-17 갱신) | 9행, 10행, 22행, 23행, 24행, 30행, 50행, 51행, 118행, 121행, 123행, 131행, 132행, 143행, 149행, 217행, 225행 |
| 공식 | [Vitess Docs - Sharding](https://vitess.io/docs/reference/features/sharding/) (현재판) | 31행, 114행, 123행 |
| 공식 | [MySQL 8.4 - Replication Implementation](https://dev.mysql.com/doc/refman/8.4/en/replication-implementation.html) (8.4) | 170행, 171행 |
| 공식 | [MySQL 8.4 - Semisynchronous Replication](https://dev.mysql.com/doc/refman/8.4/en/replication-semisync.html) (8.4) | 160행, 175행 |
| 공식 | [MySQL 8.4 - The Binary Log](https://dev.mysql.com/doc/refman/8.4/en/binary-log.html) (8.4) | 170행 |
| 공식 | [MySQL 8.4 - Binary Logging Formats](https://dev.mysql.com/doc/refman/8.4/en/binary-log-formats.html) (8.4) | 185행 |
| 공식 | [MySQL 8.4 - Advantages and Disadvantages of Statement-Based and Row-Based Replication](https://dev.mysql.com/doc/refman/8.4/en/replication-sbr-rbr.html) (8.4) | 184행 |
| 공식 | [MySQL 8.4 - Determination of Safe and Unsafe Statements in Binary Logging](https://dev.mysql.com/doc/refman/8.4/en/replication-rbr-safe-unsafe.html) (8.4) | 183행, 187행 |
| 공식 | [MySQL 8.4 - Replication](https://dev.mysql.com/doc/refman/8.4/en/replication.html) (8.4) | 32행, 159행, 161행, 162행 |
| 공식 | [MySQL 8.4 - Replication Threads](https://dev.mysql.com/doc/refman/8.4/en/replication-threads.html) (8.4) | 172행, 173행 |
| 공식 | [MySQL 8.4 FAQ: Replication](https://dev.mysql.com/doc/refman/8.4/en/faqs-replication.html) (8.4) | 22행, 159행 |
| 공식 | [MySQL 8.4 - Group Replication Summary](https://dev.mysql.com/doc/refman/8.4/en/group-replication-summary.html) (8.4) | 207행, 209행 |
| 공식 | [MySQL 8.4 - Group Replication Multi-Primary Mode](https://dev.mysql.com/doc/refman/8.4/en/group-replication-multi-primary-mode.html) (8.4) | 204행, 207행 |
| 공식 | [MySQL 8.4 - Group Replication Use Cases](https://dev.mysql.com/doc/refman/8.4/en/group-replication-use-cases.html) (8.4) | 206행, 218행 |

## 고칠 곳

- **22행 과장**: 서버를 더 붙이는 만큼 확장
  - '서버를 더 붙여 확장할 수 있으나 네트워크·쓰기 부하·서버 간 통신 비용이 한계가 된다'로 완화한다.
  - 원문: "In theory, by using a single-source/multiple-replica setup, you can scale the system by adding more replicas until you either run out of network bandwidth, or your update load grows to the point that the source cannot handle it."
  - 출처: [MySQL 8.4 FAQ: Replication](https://dev.mysql.com/doc/refman/8.4/en/faqs-replication.html)
- **24행 조건 빠짐**: 일부 서버가 죽어도 서비스 지속 가능
  - 복제본이 있으면 지속할 수 있지만, 샤딩만 했다면 죽은 샤드의 데이터는 쓸 수 없고 나머지 샤드만 동작한다는 조건을 붙인다.
  - 원문: "A failure in one partition doesn't necessarily prevent an application from accessing data in other partitions."
  - 출처: [Azure Architecture Center - Sharding pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/sharding)
- **44행 조건 빠짐**: 수평 파티셔닝의 분할 기준은 세 가지다.
  - '대표적인 분할 기준은 세 가지'로 바꾸고, 뒤에 설명 없이 나오는 KEY 파티션은 MySQL이 해시 함수를 제공하는 해시 계열이라고 한마디 덧붙인다.
  - 원문: "This type of partitioning is similar to partitioning by `HASH`, except that only one or more columns to be evaluated are supplied, and the MySQL server provides its own hashing function."
  - 출처: [MySQL 8.4 - Partitioning Types](https://dev.mysql.com/doc/refman/8.4/en/partitioning-types.html)
- **67행 조건 빠짐**: PARTITION p2025 VALUES LESS THAN (2026)
  - 이 정의로는 2026년 이후 행의 INSERT가 오류가 난다고 밝히고, 다음 기간 파티션을 미리 추가하거나 MAXVALUE 파티션을 두어야 한다고 적는다.
  - 원문: "Under this scheme, there is no rule that covers a row whose `store_id` is greater than 20, so an error results because the server does not know where to place it."
  - 출처: [MySQL 8.4 - RANGE Partitioning](https://dev.mysql.com/doc/refman/8.4/en/partitioning-range.html)
- **87행 조건 빠짐**: 범위 비교처럼 값 목록으로 바꿀 수 있는 조건
  - 값 목록으로 바꿀 수 있는 조건 외에, YEAR()처럼 파티션 식이 값의 크기 순서를 유지하면 넓은 범위 비교도 프루닝된다고 덧붙인다(위 예시 쿼리가 이 경우다).
  - 원문: "This type of optimization can be applied whenever the partitioning expression consists of an equality or a range which can be reduced to a set of equalities, or when the partitioning expression represents an increasing or decreasing relationship." (문서에서 글자로 확인하지 못함)
  - 출처: [MySQL 8.4 Reference Manual - Partition Pruning](https://dev.mysql.com/doc/refman/8.4/en/partitioning-pruning.html)
- **118행 조건 빠짐**: 어느 샤드에 저장할지 정하는 기준 컬럼이다. 두 조건을 만족해야 한다.
  - 값이 바뀌지 않아야 한다는 조건을 더하고(값이 바뀌면 행을 다른 샤드로 옮겨야 함), 균등 분산 항목에 값의 종류가 많아야 한다는 점을 덧붙인다.
  - 원문: "An effective shard key is immutable, has high cardinality, distributes data and load evenly, and aligns with your dominant query patterns so that most requests resolve against a single shard."
  - 출처: [Azure Architecture Center - Sharding pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/sharding)
- **159행 과장**: 대부분의 서비스는 쓰기보다 읽기 비중이 압도적이라 효과가 크다
  - '읽기가 많고 쓰기가 적은 서비스일수록 효과가 크다'로 바꾼다.
  - 원문: "MySQL replication is most beneficial for a system that processes frequent reads and infrequent writes."
  - 출처: [MySQL 8.4 FAQ: Replication](https://dev.mysql.com/doc/refman/8.4/en/faqs-replication.html)
- **162행 과장**: **쓰기는 늘지 않는다**: 모든 쓰기는 Primary 한 대로 들어가고
  - 읽기를 덜어 낸 만큼 Primary의 쓰기 여유는 생기지만, 쓰기 처리량의 상한은 여전히 Primary 한 대의 성능이라고 구분해 적는다.
  - 원문: "This model can improve the performance of writes (since the source is dedicated to updates), while dramatically increasing read speed across an increasing number of replicas."
  - 출처: [MySQL 8.4 - Replication](https://dev.mysql.com/doc/refman/8.4/en/replication.html)
- **206행 과장**: **쓰기 확장은 되지 않는다**: 모든 멤버가 같은 데이터를 갖는 복제이므로
  - '샤딩처럼 서버 수에 비례한 쓰기 확장은 기대하기 어렵다'로 완화한다.
  - 원문: "In certain situations, using a single source server makes it a single point of contention. Writing to an entire group may prove more scalable under certain circumstances."
  - 출처: [MySQL 8.4 - Group Replication Use Cases](https://dev.mysql.com/doc/refman/8.4/en/group-replication-use-cases.html)
- **225행 과장**: 확장 전략에는 권장 순서가 있다.
  - 고정된 순서가 아니라 일반적인 출발점이며 병목에 따라 고른다고 밝힌다(읽기 부하면 캐시·레플리케이션, 큰 테이블 관리면 파티셔닝, 쓰기·저장 용량이면 샤딩).
  - 원문: "Your bottleneck is read volume, not write volume or storage capacity. Read replicas and caching layers can offload read traffic without the cross-shard query complexity that sharding introduces."
  - 출처: [Azure Architecture Center - Sharding pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/sharding)
- **225행 조건 빠짐**: 샤딩은 그 한계에 닿은 뒤에야 필요하고
  - 쓰기 한계뿐 아니라 저장 용량이 한 서버를 넘고 스케일 업으로도 해결되지 않을 때도 샤딩이 필요하다고 적는다.
  - 원문: "The total data volume exceeds the storage capacity of a single database instance, and no vertical scaling option addresses the shortfall."
  - 출처: [Azure Architecture Center - Sharding pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/sharding)

## 빠진 개념

- **리샤딩 비용을 줄이는 방법: 일관된 해싱과 가상 샤드**: 나머지 연산에서 75%가 이동한다는 계산 바로 뒤에 '그럼 어떻게 줄이나'라는 질문이 나오는데 답이 없다.
  - 원문: "Consistent hashing reduces this impact by arranging the hash space so that only a small fraction of keys move when the shard count changes."
  - 출처: [Azure Architecture Center - Sharding pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/sharding)
- **샤딩과 레플리케이션의 결합(샤드마다 복제본)**: 세 전략을 따로 비교만 해서 하나를 골라야 하는 것처럼 보인다. 샤드 하나가 죽었을 때의 대처도 빠져 있다.
  - 원문: "Sharding is a popular approach to achieve write scale-out. Use MySQL Group Replication to implement highly available shards, where each shard maps to a replication group."
  - 출처: [MySQL 8.4 - Group Replication Use Cases](https://dev.mysql.com/doc/refman/8.4/en/group-replication-use-cases.html)
- **반동기(semi-synchronous) 복제**: 비동기 복제에서 커밋된 변경이 유실될 수 있다고 설명하지만, 이를 줄이는 방법과 그 대가(커밋 대기)가 없다.
  - 원문: "The source waits until at least one replica has received and logged the events (the required number of replicas is configurable), and then commits the transaction."
  - 출처: [MySQL 8.4 - Semisynchronous Replication](https://dev.mysql.com/doc/refman/8.4/en/replication-semisync.html)
- **MySQL 파티션 테이블의 외래키 제약**: orders처럼 다른 테이블과 참조 관계인 테이블이 예시인데, InnoDB에서는 외래키가 있거나 참조되는 테이블을 파티셔닝할 수 없다. 유니크 키 경고만으로는 도입 가능 여부를 잘못 판단한다.
  - 원문: "InnoDB tables which have or which are referenced by foreign keys cannot be partitioned."
  - 출처: [MySQL 8.4 - Partitioning Limitations Relating to Storage Engines](https://dev.mysql.com/doc/refman/8.4/en/partitioning-limitations-storage-engines.html)
- **MySQL binlog의 기본 포맷은 Row**: 세 포맷을 비교하면서 기본값을 말하지 않는다. 'Mixed: 기본은 Statement'라는 표 내용 때문에 MySQL 기본이 Statement라고 오해할 수 있다.
  - 원문: "In _row-based logging_ (the default), the source writes events to the binary log that indicate how individual table rows are affected."
  - 출처: [MySQL 8.4 - Binary Logging Formats](https://dev.mysql.com/doc/refman/8.4/en/binary-log-formats.html)

## 근거를 찾지 못한 곳

- 149행: 무작위 UUID는 인덱스 삽입 위치가 흩어져 불리할 수 있다
- 198행: 쓰기 직후의 조회는 Primary에서 읽기, 지연에 민감한 기능은 Primary 고정

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] 복제본이 있으면 지속할 수 있다. 샤딩만 했다면 죽은 샤드의 데이터는 쓸 수 없고 나머지 샤드만 동작한다 (https://learn.microsoft.com/en-us/azure/architecture/patterns/sharding)
  - 원문: "If one instance fails, only the data in that partition is unavailable. Operations continue in other partitions. / Replicate each partition to provide added protection against failure. If a single replica fails, queries are directed to a working copy." (문서에서 글자로 확인하지 못함)
- [supported] 2026년 이후 행의 INSERT는 오류가 나므로 파티션을 미리 추가하거나 MAXVALUE 파티션을 둔다 (https://dev.mysql.com/doc/refman/8.4/en/partitioning-range.html)
  - 원문: "there is no rule that covers a row whose `store_id` is greater than 20, so an error results because the server does not know where to place it."
- [supported] 값의 종류가 많아야 하고 값이 불변이어야 한다는 조건을 더했다 (https://learn.microsoft.com/en-us/azure/architecture/patterns/sharding)
  - 원문: "An effective shard key is immutable, has high cardinality, distributes data and load evenly, and aligns with your dominant query patterns so that most requests resolve against a single shard."
- [overstated] 일반적인 출발점이며 병목에 따라 고른다. 복제·샤딩 전에 스케일 업으로 해결되는지도 확인한다 (https://learn.microsoft.com/en-us/azure/architecture/patterns/sharding)
  - 원문: "The total data volume exceeds the storage capacity of a single database instance, and no vertical scaling option addresses the shortfall. / Your bottleneck is read volume, not write volume or storage capacity. Read replicas and caching layers can offload read traffic"
- [supported] 서버를 더 붙여 확장할 수 있으나 네트워크·쓰기 부하·서버 간 통신 비용이 한계가 된다 (https://dev.mysql.com/doc/refman/8.4/en/faqs-replication.html)
  - 원문: "you can scale the system by adding more replicas until you either run out of network bandwidth, or your update load grows to the point that the source cannot handle it."
- [supported] 대표적인 기준이 세 가지이며, KEY 파티션은 MySQL이 해시 함수를 제공하는 해시 계열이다 (https://dev.mysql.com/doc/refman/8.4/en/partitioning-types.html)
  - 원문: "This type of partitioning is similar to partitioning by `HASH`, except that only one or more columns to be evaluated are supplied, and the MySQL server provides its own hashing function."
- [supported] YEAR()처럼 파티션 식이 크기 순서를 유지하면 넓은 범위 비교도 프루닝된다 (https://dev.mysql.com/doc/refman/8.4/en/partitioning-pruning.html)
  - 원문: "This type of optimization can be applied whenever the partitioning expression consists of an equality or a range which can be reduced to a set of equalities, or when the partitioning expression represents an increasing or decreasing relationship." (문서에서 글자로 확인하지 못함)
- [supported] 읽기가 많고 쓰기가 적은 서비스일수록 효과가 크다 (https://dev.mysql.com/doc/refman/8.4/en/faqs-replication.html)
  - 원문: "MySQL replication is most beneficial for a system that processes frequent reads and infrequent writes."
- [supported] 읽기를 덜어 낸 만큼 Primary의 쓰기 여유는 생기지만 상한은 Primary 한 대의 성능이다 (https://dev.mysql.com/doc/refman/8.4/en/replication.html)
  - 원문: "all writes and updates must take place on the source server. ... This model can improve the performance of writes (since the source is dedicated to updates)"
- [supported] 샤딩처럼 서버 수에 비례한 쓰기 확장은 기대하기 어렵다 (https://dev.mysql.com/doc/refman/8.4/en/group-replication-use-cases.html)
  - 원문: "Not directly, but MySQL Group replication is a shared nothing full replication solution, where all servers in the group replicate the same amount of data."
- [supported] 데이터가 한 서버의 저장 용량을 넘고 스케일 업으로도 해결되지 않을 때도 필요하다 (https://learn.microsoft.com/en-us/azure/architecture/patterns/sharding)
  - 원문: "The total data volume exceeds the storage capacity of a single database instance, and no vertical scaling option addresses the shortfall."
- [supported] 일관된 해싱은 샤드 수가 바뀔 때 일부 키만 옮긴다. 가상 샤드는 많은 논리 샤드를 적은 서버에 배치해 전체 재해싱 없이 일부만 옮긴다 (https://learn.microsoft.com/en-us/azure/architecture/patterns/sharding)
  - 원문: "Consistent hashing reduces this impact by arranging the hash space so that only a small fraction of keys move when the shard count changes. / Map many logical partitions to fewer physical shards. When a shard is overloaded, redistribute its virtual partitions to new physical shards without rehashing the entire dataset."
- [supported] 반동기 복제는 복제본 최소 하나가 수신·기록을 응답한 뒤 커밋 결과를 돌려준다. 최소 왕복 시간만큼 느려지고, 타임아웃이면 비동기로 돌아간다 (https://dev.mysql.com/doc/refman/8.4/en/replication-semisync.html)
  - 원문: "The source waits until at least one replica has received and logged the events (the required number of replicas is configurable), and then commits the transaction."
- [supported] 샤드마다 복제본(복제 그룹)을 두어 샤딩과 복제를 결합할 수 있다 (https://dev.mysql.com/doc/refman/8.4/en/group-replication-use-cases.html)
  - 원문: "Use MySQL Group Replication to implement highly available shards, where each shard maps to a replication group."
- [supported] InnoDB는 외래 키가 있거나 외래 키로 참조되는 테이블을 파티셔닝할 수 없다 (https://dev.mysql.com/doc/refman/8.4/en/partitioning-limitations-storage-engines.html)
  - 원문: "InnoDB tables which have or which are referenced by foreign keys cannot be partitioned."
- [supported] MySQL 8.4의 binlog 기본 포맷은 Row다 (https://dev.mysql.com/doc/refman/8.4/en/binary-log-formats.html)
  - 원문: "In row-based logging (the default), the source writes events to the binary log that indicate how individual table rows are affected."
- [supported] 행이 많은 테이블에서는 DROP PARTITION이 DELETE보다 훨씬 효율적일 수 있다 (https://dev.mysql.com/doc/refman/8.4/en/partitioning-range.html)
  - 원문: "For a table with a great many rows, this can be much more efficient than running a `DELETE` query such as `DELETE FROM employees WHERE YEAR(separated) <= 1990;`."
