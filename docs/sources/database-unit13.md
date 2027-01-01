# 출처 기록: database/unit13

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `c65b07add381`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 63 · 조건 빠짐 5 · 과장 5 · 근거 못 찾음 1 · 빠진 개념 1 · 그림 오류 0 · 흐름 3 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 공식 | [MySQL 8.4 Reference Manual - Transaction Isolation Levels](https://dev.mysql.com/doc/refman/8.4/en/innodb-transaction-isolation-levels.html) (8.4) | 76행, 98행, 106행, 118행, 125행, 126행, 128행, 130행 |
| 공식 | [PostgreSQL Documentation - Transaction Isolation](https://www.postgresql.org/docs/current/transaction-iso.html) (current) | 89행, 95행, 103행, 119행, 121행, 129행, 131행 |
| 공식 | [MySQL 8.4 Reference Manual - InnoDB Error Handling](https://dev.mysql.com/doc/refman/8.4/en/innodb-error-handling.html) (8.4) | 17행, 75행, 176행, 187행 |
| 공식 | [MySQL 8.4 Reference Manual - Undo Logs](https://dev.mysql.com/doc/refman/8.4/en/innodb-undo-logs.html) (8.4) | 59행, 66행 |
| 공식 | [MySQL 8.4 Reference Manual - InnoDB Multi-Versioning](https://dev.mysql.com/doc/refman/8.4/en/innodb-multi-versioning.html) (8.4) | 66행, 211행 |
| 공식 | [MySQL 8.4 Reference Manual - START TRANSACTION, COMMIT, and ROLLBACK](https://dev.mysql.com/doc/refman/8.4/en/commit.html) (8.4) | 201행 |
| 공식 | [MySQL 8.4 Reference Manual - Consistent Nonlocking Reads](https://dev.mysql.com/doc/refman/8.4/en/innodb-consistent-read.html) (8.4) | 106행, 108행, 124행 |
| 공식 | [MySQL 8.4 Reference Manual - SAVEPOINT](https://dev.mysql.com/doc/refman/8.4/en/savepoint.html) (8.4) | 24행, 31행 |
| 공식 | [MySQL 8.4 Reference Manual - autocommit, Commit, and Rollback](https://dev.mysql.com/doc/refman/8.4/en/innodb-autocommit-commit-rollback.html) (8.4) | 22행, 23행, 35행, 74행, 200행, 202행, 209행 |
| 공식 | [Oracle Database Concepts - Data Concurrency and Consistency](https://docs.oracle.com/en/database/oracle/oracle-database/19/cncpt/data-concurrency-and-consistency.html) (19c) | 116행, 117행 |
| 공식 | [MySQL 8.4 Reference Manual - Deadlock Detection](https://dev.mysql.com/doc/refman/8.4/en/innodb-deadlock-detection.html) (8.4) | 직접 근거 아님 |
| 공식 | [PostgreSQL Documentation - Tutorial: Transactions](https://www.postgresql.org/docs/current/tutorial-transactions.html) (current) | 직접 근거 아님 |
| 공식 | [MySQL 8.4 Reference Manual - How to Minimize and Handle Deadlocks](https://dev.mysql.com/doc/refman/8.4/en/innodb-deadlocks-handling.html) (8.4) | 188행 |
| 공식 | [MySQL 8.4 Reference Manual - InnoDB System Variables](https://dev.mysql.com/doc/refman/8.4/en/innodb-parameters.html) (8.4) | 62행 |
| 공식 | [MySQL 8.4 Reference Manual - Glossary](https://dev.mysql.com/doc/refman/8.4/en/glossary.html) (8.4) | 3행, 59행, 61행, 82행, 123행, 178행, 185행 |
| 공식 | [PostgreSQL source - README-SSI](https://raw.githubusercontent.com/postgres/postgres/master/src/backend/storage/lmgr/README-SSI) (master) | 137행, 148행, 152행, 159행, 161행 |
| 공식 | [SQL Server Transaction Locking and Row Versioning Guide](https://learn.microsoft.com/en-us/sql/relational-databases/sql-server-transaction-locking-and-row-versioning-guide?view=sql-server-ver17) (sql-server-ver17) | 60행, 73행, 145행, 169행, 173행, 174행, 188행 |
| 공식 | [Oracle Database Administrator's Guide - Distributed Transactions Concepts](https://docs.oracle.com/en/database/oracle/oracle-database/19/admin/distributed-transactions-concepts.html) (19c) | 221행 |
| 공식 | [MySQL 8.4 Reference Manual - XA Transactions](https://dev.mysql.com/doc/refman/8.4/en/xa.html) (8.4) | 221행 |
| 공식 | [MySQL 8.4 Reference Manual - InnoDB and the ACID Model](https://dev.mysql.com/doc/refman/8.4/en/mysql-acid.html) (8.4) | 72행 |
| 교재 | [Database System Concepts 공식 슬라이드 17장 트랜잭션](https://www.db-book.com/slides-dir/PDF-dir/ch17.pdf) (7판) | 46행, 51행 |
| 교재 | [Database System Concepts 공식 슬라이드 18장 동시성 제어](https://www.db-book.com/slides-dir/PDF-dir/ch18.pdf) (7판) | 148행, 152행 |

## 고칠 곳

- **17행 조건 빠짐**: COMMIT;   -- 둘 다 반영. 중간에 오류가 나면 ROLLBACK
  - InnoDB에서는 대부분의 오류가 그 문장만 롤백하므로, 오류 뒤 전체를 취소하려면 애플리케이션이 직접 ROLLBACK을 실행해야 하고 그대로 COMMIT하면 앞 문장만 반영된다고 밝힌다. (인용문을 글자로 확인하지 못함)
- **46행 과장**: 마지막 연산까지 실행했고 Commit 명령이 도착한, 커밋을 마치기 직전
  - 기준은 Commit 명령의 도착이 아니라 마지막 문장의 실행이므로 '마지막 문장까지 실행했지만 아직 커밋을 마치지 않은 상태'로 고친다.
- **62행 조건 빠짐**: 변경 로그를 디스크(HDD·SSD 같은 비휘발성 저장소)에 기록한 뒤 커밋을 완료한다
  - InnoDB에서는 기본 설정일 때의 동작이고, 로그 flush를 늦추는 설정에서는 장애 때 커밋된 트랜잭션도 잃을 수 있다고 짧게 덧붙인다. (인용문을 글자로 확인하지 못함)
- **66행 과장**: 이전 상태를 저장하는 별도 장소가 아니다
  - 공식 문서는 변경된 행의 이전 버전 정보가 롤백 세그먼트라는 자료 구조에 저장된다고 하므로, 부정문을 빼고 "undo 로그를 담는 저장 구조"라고만 쓴다. (인용문을 글자로 확인하지 못함)
- **106행 조건 빠짐**: READ COMMITTED의 InnoDB는 갭 락도 끄기 때문에
  - 외래 키 검사와 중복 키 검사를 빼고는 갭 락을 쓰지 않는다고 쓴다. (인용문을 글자로 확인하지 못함)
- **125행 과장**: 트랜잭션 시작(첫 읽기) 시점의 스냅샷을 일관되게 읽는다
  - START TRANSACTION 시점과 첫 읽기 시점은 다르므로 "트랜잭션 시작"을 지우고 "첫 읽기 시점의 스냅샷"으로 통일한다. (인용문을 글자로 확인하지 못함)
- **126행 과장**: 직렬 실행과 같은 결과를 보장하며, 동시 처리 성능이 떨어질 수 있어 거의 쓰지 않는다
  - "거의 쓰지 않는다" 대신 "MySQL 문서는 XA 트랜잭션 같은 특수한 상황에 주로 쓴다고 설명한다"처럼 범위를 밝힌다. (인용문을 글자로 확인하지 못함)
- **148행 조건 빠짐**: 이 규칙을 지키면 직렬 가능한 실행만 나온다
  - 이미 있는 행만 잠그면 나중에 삽입되는 행(팬텀)은 막지 못하므로, 조건 범위까지 잠글 때 성립한다고 덧붙인다.
- **152행 조건 빠짐**: Strict 2PL은 **배타 락**만 끝까지 쥐면 되고
  - PostgreSQL 문서처럼 접근한 모든 데이터의 락을 커밋까지 쥐는 방식을 strict 2PL이라고 부르는 곳도 있으므로, 이 구분은 교재 기준이라고 밝힌다.
- **188행 과장**: **같은 순서**로 접근하면 대기가 원을 이루지 못한다
  - 같은 행 하나만 다뤄도 둘 다 S 락을 쥔 채 X 락으로 바꾸려 하면 데드락이 나므로, "서로 다른 순서로 접근해 생기는 데드락을 막는다"로 낮추고 읽고 쓸 행은 처음부터 X 락을 잡는다고 덧붙인다.

## 빠진 개념

- **트랜잭션 안에서 문장 하나가 실패했을 때의 일반 동작(InnoDB는 그 문장만 롤백, PostgreSQL은 트랜잭션이 중단 상태가 되어 이후 명령을 거부)**: 원자성을 배운 독자는 오류가 나면 DB가 알아서 전체를 되돌린다고 생각하기 쉽다. 노트는 락 대기 시간 초과만 다루므로 중복 키 같은 흔한 오류 뒤에 COMMIT하면 어떻게 되는지 답이 없다.

## 근거를 찾지 못한 곳

- 72행: 트리거는 특정 이벤트가 일어나면 자동 실행되는 프로그램일 뿐 일관성의 기본 장치가 아니다

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [overstated] 오류 뒤 전체를 취소하려면 애플리케이션이 ROLLBACK을 실행해야 한다. InnoDB는 대부분의 오류에서 그 문장만 롤백하므로 그대로 COMMIT하면 앞 문장만 반영된다 (https://dev.mysql.com/doc/refman/8.4/en/innodb-error-handling.html)
- [supported] 롤백 세그먼트는 undo 로그를 담는 저장 구조다 (부정문 삭제) (https://dev.mysql.com/doc/refman/8.4/en/innodb-multi-versioning.html (처방의 인용 기준, 직접 열지 않음))
- [supported] 서로 다른 순서 때문에 생기는 교착 상태를 막는다. S 락에서 X 락으로 바꾸는 교착 상태는 남으므로 읽고 쓸 행은 처음부터 X 락을 잡는다 (https://learn.microsoft.com/en-us/sql/relational-databases/sql-server-transaction-locking-and-row-versioning-guide?view=sql-server-ver17 (처방의 인용 기준, 직접 열지 않음))
- [unverifiable] 마지막 문장까지 실행했지만 아직 커밋을 마치지 않음 (https://www.db-book.com/slides-dir/PDF-dir/ch17.pdf (PDF를 읽지 못해 처방의 인용 기준))
- [supported] InnoDB는 innodb_flush_log_at_trx_commit=1(기본)일 때의 동작이며, 0·2에서는 장애 때 커밋한 트랜잭션을 잃을 수 있다 (https://dev.mysql.com/doc/refman/8.4/en/innodb-parameters.html)
- [supported] 외래 키 검사와 중복 키 검사를 빼고는 갭 락을 쓰지 않는다 (https://dev.mysql.com/doc/refman/8.4/en/innodb-transaction-isolation-levels.html)
- [supported] 첫 읽기 시점의 스냅샷 (https://dev.mysql.com/doc/refman/8.4/en/innodb-transaction-isolation-levels.html)
- [supported] MySQL 문서는 XA 트랜잭션이나 동시성·교착 상태 문제 조사 같은 특수한 상황에 주로 쓴다고 설명한다 (https://dev.mysql.com/doc/refman/8.4/en/innodb-transaction-isolation-levels.html)
- [supported] 조건 범위까지 잠글 때 성립한다. 이미 있는 행만 잠그면 팬텀은 막지 못한다 (https://raw.githubusercontent.com/postgres/postgres/master/src/backend/storage/lmgr/README-SSI)
- [supported] 교재 기준의 구분이며, PostgreSQL 소스 문서처럼 접근한 모든 데이터의 락을 커밋까지 쥐는 방식을 strict 2PL이라 부르는 곳도 있다 (https://raw.githubusercontent.com/postgres/postgres/master/src/backend/storage/lmgr/README-SSI)
- [supported] InnoDB는 중복 키 등 대부분의 오류에서 그 문장만 롤백하고, 교착 상태에서는 트랜잭션 전체를 롤백한다 (https://dev.mysql.com/doc/refman/8.4/en/innodb-error-handling.html)
- [supported] PostgreSQL은 트랜잭션 안에서 오류가 나면 중단 상태가 되어 COMMIT·ROLLBACK 계열 외의 명령을 거부한다. COMMIT해도 롤백되고, ROLLBACK TO로 벗어날 수 있다 (https://www.postgresql.org/docs/current/tutorial-transactions.html)
- [supported] innodb_flush_log_at_trx_commit의 기본값은 1이며, 0·2에서는 장애 때 커밋한 트랜잭션을 잃을 수 있다 (https://dev.mysql.com/doc/refman/8.4/en/innodb-parameters.html)
- [supported] PostgreSQL REPEATABLE READ에서는 팬텀이 없어도 직렬화 이상(Write Skew 등)이 날 수 있다 (https://www.postgresql.org/docs/current/transaction-iso.html)
- [supported] 둘 다 S 락을 쥔 채 X 락을 요청하면 교착 상태가 되므로, 읽고 쓸 행은 처음부터 X 락을 잡는다 (https://learn.microsoft.com/en-us/sql/relational-databases/sql-server-transaction-locking-and-row-versioning-guide?view=sql-server-ver17 (처방의 인용 기준, 직접 열지 않음))
