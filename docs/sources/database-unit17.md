# 출처 기록: database/unit17

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `a71b8052e26b`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 55 · 조건 빠짐 6 · 과장 1 · 근거 못 찾음 1 · 빠진 개념 3 · 그림 오류 0 · 흐름 2 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 공식 | [MySQL 8.4 Reference Manual – Transaction Isolation Levels](https://dev.mysql.com/doc/refman/8.4/en/innodb-transaction-isolation-levels.html) (8.4) | 57행, 58행, 59행, 60행, 70행, 97행, 118행, 124행, 136행, 179행 |
| 공식 | [MySQL 8.4 Reference Manual – InnoDB Locking](https://dev.mysql.com/doc/refman/8.4/en/innodb-locking.html) (8.4) | 8행, 70행, 81행, 82행, 84행, 97행, 101행, 105행, 106행, 114행, 115행, 116행, 118행 |
| 공식 | [MySQL 8.4 Reference Manual – Consistent Nonlocking Reads](https://dev.mysql.com/doc/refman/8.4/en/innodb-consistent-read.html) (8.4) | 68행, 70행, 86행, 159행 |
| 공식 | [MySQL 8.4 Reference Manual – Locks Set by Different SQL Statements in InnoDB](https://dev.mysql.com/doc/refman/8.4/en/innodb-locks-set.html) (8.4) | 80행, 84행, 97행, 214행 |
| 공식 | [MySQL 8.4 Reference Manual – InnoDB Multi-Versioning](https://dev.mysql.com/doc/refman/8.4/en/innodb-multi-versioning.html) (8.4) | 158행, 162행 |
| 공식 | [MySQL 8.4 Reference Manual – Locking Reads](https://dev.mysql.com/doc/refman/8.4/en/innodb-locking-reads.html) (8.4) | 202행 |
| 공식 | [MySQL 8.4 Reference Manual – How to Minimize and Handle Deadlocks](https://dev.mysql.com/doc/refman/8.4/en/innodb-deadlocks-handling.html) (8.4) | 192행, 200행, 203행 |
| 공식 | [MySQL 8.4 Reference Manual – InnoDB Error Handling](https://dev.mysql.com/doc/refman/8.4/en/innodb-error-handling.html) (8.4) | 직접 근거 아님 |
| 공식 | [PostgreSQL Documentation – Transaction Isolation](https://www.postgresql.org/docs/current/transaction-iso.html) (current) | 29행, 37행, 45행, 64행, 70행, 148행, 174행, 179행, 182행, 218행 |
| 공식 | [PostgreSQL Documentation – Explicit Locking](https://www.postgresql.org/docs/current/explicit-locking.html) (current) | 124행, 178행, 188행, 192행, 204행 |
| 공식 | [PostgreSQL Documentation – Constraints](https://www.postgresql.org/docs/current/ddl-constraints.html) (current) | 180행 |
| 공식 | [PostgreSQL Documentation – Routine Vacuuming](https://www.postgresql.org/docs/current/routine-vacuuming.html) (current) | 160행 |
| 공식 | [PostgreSQL Documentation – System Columns](https://www.postgresql.org/docs/current/ddl-system-columns.html) (current) | 직접 근거 아님 |
| 공식 | [Oracle Database Concepts – Data Concurrency and Consistency](https://docs.oracle.com/en/database/oracle/oracle-database/19/cncpt/data-concurrency-and-consistency.html) (19c) | 57행, 66행 |
| 공식 | [Jakarta EE Tutorial – Controlling Concurrent Access to Entity Data with Locking](https://jakarta.ee/learn/docs/jakartaee-tutorial/current/persist/persistence-locking/persistence-locking.html) (current) | 9행, 134행 |
| 교재 | [A Critique of ANSI SQL Isolation Levels](https://www.microsoft.com/en-us/research/wp-content/uploads/2016/02/tr-95-51.pdf) (1995) | 직접 근거 아님 (열지 못함) |
| 교재 | [Database System Concepts 공식 슬라이드 18장 동시성 제어](https://www.db-book.com/slides-dir/PDF-dir/ch18.pdf) (7판) | 124행 |

## 고칠 곳

- **45행 조건 빠짐**: **같은 범위를 두 번 조회했는데 없던 행이 나타나는** 현상이다
  - 조건에 맞는 행의 집합이 달라지는 현상이라고 정의하고, 행이 늘어나는 INSERT는 대표 예로 든다.
  - 원문: "A transaction re-executes a query returning a set of rows that satisfy a search condition and finds that the set of rows satisfying the condition has changed due to another recently-committed transaction."
  - 출처: [PostgreSQL Documentation – Transaction Isolation](https://www.postgresql.org/docs/current/transaction-iso.html)
- **70행 조건 빠짐**: 예외는 스냅샷만 읽던 트랜잭션이 이어서 UPDATE·DELETE를 하는 경우다
  - 일반 SELECT 뒤에 FOR UPDATE·FOR SHARE를 실행해도 최신 상태를 읽어 첫 조회에 없던 행이 나타날 수 있다고 예외에 더한다.
  - 원문: "This is because a non-locking `SELECT` statement presents the state of the database from a read view which consists of transactions committed before the read view was created, and before the current transaction's own writes, while the locking statements use the most recent state of the database"
  - 출처: [MySQL 8.4 Reference Manual – Transaction Isolation Levels](https://dev.mysql.com/doc/refman/8.4/en/innodb-transaction-isolation-levels.html)
- **84행 과장**: `FOR SHARE`(SERIALIZABLE에서는 일반 SELECT도)로 한정된다
  - '한정된다'를 빼고, 외래키 검사와 (READ COMMITTED가 아닐 때의) INSERT ... SELECT 원본 테이블 읽기도 S 락을 건다고 적는다.
  - 원문: "If a `FOREIGN KEY` constraint is defined on a table, any insert, update, or delete that requires the constraint condition to be checked sets shared record-level locks on the records that it looks at to check the constraint."
  - 출처: [MySQL 8.4 Reference Manual – Locks Set by Different SQL Statements in InnoDB](https://dev.mysql.com/doc/refman/8.4/en/innodb-locks-set.html)
- **124행 조건 빠짐**: 배타 락을 커밋까지 쥐는 규칙(Strict 2PL, unit13 참고)을 따르면 직렬 가능성은 보장되지만
  - InnoDB는 READ COMMITTED에서도 수정한 행의 X 락을 끝까지 쥐지만 Phantom이 생기므로, 읽기에도 공유 락을 걸고 2단계 규칙을 지킬 때(범위 조건은 갭까지 잠글 때) 보장된다고 조건을 적는다.
  - 원문: "Because gap locking is disabled, phantom row problems may occur, as other sessions can insert new rows into the gaps."
  - 출처: [MySQL 8.4 Reference Manual – Transaction Isolation Levels](https://dev.mysql.com/doc/refman/8.4/en/innodb-transaction-isolation-levels.html)
- **136행 조건 빠짐**: | 먼저 쥔 쪽이 끝날 때까지 대기 | 갱신된 행이 0개 → 재시도 |
  - REPEATABLE READ에서는 같은 트랜잭션에서 다시 SELECT해도 옛 version이 나오므로, 재시도는 트랜잭션을 끝내고 새 트랜잭션에서 다시 읽는 것부터 한다고 적는다.
  - 원문: "Consistent reads within the same transaction read the snapshot established by the first read."
  - 출처: [MySQL 8.4 Reference Manual – Transaction Isolation Levels](https://dev.mysql.com/doc/refman/8.4/en/innodb-transaction-isolation-levels.html)
- **148행 조건 빠짐**: `WHERE version`을 빼고 UPDATE하면 Lost Update가 그대로 생긴다
  - 바로 위 코드의 stock = stock - 1은 최신 행에서 계산되어 차감이 사라지지 않으므로, 앱이 읽은 값으로 계산한 결과(SET stock = 0 등)를 그대로 쓸 때 Lost Update가 생긴다고 조건을 밝힌다.
  - 원문: "Because each command is affecting only a predetermined row, letting it see the updated version of the row does not create any troublesome inconsistency."
  - 출처: [PostgreSQL Documentation – Transaction Isolation](https://www.postgresql.org/docs/current/transaction-iso.html)
- **160행 조건 빠짐**: undo 대신 행에 버전 정보(xmin/xmax)를 직접 저장하는 방식으로 구현한다
  - InnoDB 행에도 트랜잭션 ID가 있어 이 문장만으로는 차이가 드러나지 않으므로, PostgreSQL은 옛 버전 행 자체를 테이블에 남겨 두고 VACUUM으로 나중에 치운다고 적는다.
  - 원문: "In PostgreSQL, an `UPDATE` or `DELETE` of a row does not immediately remove the old version of the row."
  - 출처: [PostgreSQL Documentation – Routine Vacuuming](https://www.postgresql.org/docs/current/routine-vacuuming.html)

## 빠진 개념

- **Lost Update를 격리 수준이 막아 주는지(DBMS별 차이)**: 1절이 Lost Update를 첫 동기로 들지만 격리 수준 표에는 없어, REPEATABLE READ로 막히는지라는 질문에 답이 없다. PostgreSQL RR은 뒤에 쓴 쪽을 오류로 중단하지만, InnoDB RR의 UPDATE는 스냅샷 뒤에 커밋된 행에도 그대로 적용되어 앱이 계산한 값을 덮어쓸 수 있다.
  - 원문: "because a repeatable read transaction cannot modify or lock rows changed by other transactions after the repeatable read transaction began."
  - 출처: [PostgreSQL Documentation – Transaction Isolation](https://www.postgresql.org/docs/current/transaction-iso.html)
- **갭 락끼리는 충돌하지 않는다**: 6절은 없는 행의 삽입을 갭 락으로 막는다고 하지만, 두 트랜잭션이 같은 갭에 함께 락을 쥘 수 있어 FOR UPDATE가 상대의 읽기를 세우지 못한다. 이후 둘 다 INSERT하면 서로 기다려 데드락이 될 수 있다는 점이 바로 이어지는 질문이다.
  - 원문: "Gap locks can co-exist. A gap lock taken by one transaction does not prevent another transaction from taking a gap lock on the same gap."
  - 출처: [MySQL 8.4 Reference Manual – InnoDB Locking](https://dev.mysql.com/doc/refman/8.4/en/innodb-locking.html)
- **락 타임아웃과 데드락의 롤백 범위 차이**: 8절이 '일관성이 의심되면 ROLLBACK'이라고만 해 이유를 알 수 없다. InnoDB 기본 설정에서 타임아웃은 기다리던 문장만 되돌리고 앞선 변경과 락은 남지만, 데드락은 트랜잭션 전체를 되돌린다.
  - 원문: "A lock wait timeout causes `InnoDB` to roll back the current statement (the statement that was waiting for the lock and encountered the timeout)."
  - 출처: [MySQL 8.4 Reference Manual – InnoDB Error Handling](https://dev.mysql.com/doc/refman/8.4/en/innodb-error-handling.html)

## 근거를 찾지 못한 곳

- 203행: 자주 갱신되는 행은 트랜잭션 끝쪽에서 건드린다

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] 일반 SELECT 뒤의 FOR UPDATE·FOR SHARE도 최신 커밋 상태를 대상으로 해 첫 조회에 없던 행이 나타날 수 있다 (9절 표도 함께 수정) (https://dev.mysql.com/doc/refman/8.4/en/innodb-consistent-read.html , https://dev.mysql.com/doc/refman/8.4/en/innodb-transaction-isolation-levels.html)
  - 원문: "the locking statements use the most recent state of the database to use locking / a DELETE or UPDATE statement issued from another concurrent REPEATABLE READ transaction could affect those just-committed rows, even though the session could not query them."
- [supported] 둘은 대표적인 경우이고, 외래 키 검사와 READ COMMITTED가 아닐 때의 INSERT ... SELECT 원본 읽기도 S 락을 건다 (https://dev.mysql.com/doc/refman/8.4/en/innodb-locks-set.html)
  - 원문: "any insert, update, or delete that requires the constraint condition to be checked sets shared record-level locks / If the transaction isolation level is READ COMMITTED, InnoDB does the search on S as a consistent read (no locks). Otherwise, InnoDB sets shared next-key locks on rows from S."
- [overstated] 읽기에도 공유 락을 걸고 2단계 규칙을 지키며 범위 조건은 갭까지 잠가야 보장된다. InnoDB READ COMMITTED는 X 락을 끝까지 쥐어도 Phantom이 생긴다 (https://dev.mysql.com/doc/refman/8.4/en/innodb-transaction-isolation-levels.html)
  - 원문: "Because gap locking is disabled, phantom row problems may occur, as other sessions can insert new rows into the gaps."
- [supported] 재시도는 새 트랜잭션에서 다시 읽는 것부터 한다. REPEATABLE READ에서는 같은 트랜잭션의 SELECT가 옛 version을 읽는다 (https://dev.mysql.com/doc/refman/8.4/en/innodb-transaction-isolation-levels.html)
  - 원문: "Consistent reads within the same transaction read the snapshot established by the first read."
- [overstated] stock = stock - 1은 최신 행에서 계산되어 차감이 사라지지 않는다. 앱이 읽은 값으로 계산한 결과를 버전 조건 없이 쓸 때 생긴다 (https://www.postgresql.org/docs/current/transaction-iso.html)
  - 원문: "it will attempt to apply its operation to the updated version of the row. / a repeatable read transaction cannot modify or lock rows changed by other transactions after the repeatable read transaction began."
- [supported] 같은 조건의 조회에서 조건에 맞는 행의 집합이 달라지는 현상이며, INSERT로 행이 늘어나는 것은 대표 예다 (https://www.postgresql.org/docs/current/transaction-iso.html)
  - 원문: "finds that the set of rows satisfying the condition has changed due to another recently-committed transaction."
- [supported] UPDATE·DELETE 뒤에도 옛 버전 행 자체를 테이블에 남기고 VACUUM이 나중에 치운다 (https://www.postgresql.org/docs/current/routine-vacuuming.html)
  - 원문: "an UPDATE or DELETE of a row does not immediately remove the old version of the row. ... The space it occupies must then be reclaimed for reuse by new rows ... This is done by running VACUUM."
- [supported] PostgreSQL RR은 스냅샷 뒤에 남이 갱신해 커밋한 행을 쓰려 하면 오류로 중단하지만, InnoDB RR의 UPDATE는 그 행에도 적용되어 앱이 계산한 값이 덮어쓸 수 있다 (https://www.postgresql.org/docs/current/transaction-iso.html , https://dev.mysql.com/doc/refman/8.4/en/innodb-consistent-read.html)
  - 원문: "ERROR: could not serialize access due to concurrent update / a DELETE or UPDATE statement issued from another concurrent REPEATABLE READ transaction could affect those just-committed rows"
- [not_supported] 갭 락끼리는 충돌하지 않으며, 두 트랜잭션이 같은 갭을 FOR UPDATE한 뒤 둘 다 INSERT하면 교착 상태가 될 수 있다 (교착 상태 부분은 문서의 갭 락·삽입 의도 락 설명에서 추론) (https://dev.mysql.com/doc/refman/8.4/en/innodb-locking.html)
  - 원문: "Gap locks can co-exist. A gap lock taken by one transaction does not prevent another transaction from taking a gap lock on the same gap. / their only purpose is to prevent other transactions from inserting to the gap."
- [supported] InnoDB는 교착 상태면 트랜잭션 전체를 롤백하고, 락 타임아웃이면 기본 설정에서 기다리던 문장만 롤백한다 (https://dev.mysql.com/doc/refman/8.4/en/innodb-error-handling.html)
  - 원문: "A transaction deadlock causes InnoDB to roll back the entire transaction. / A lock wait timeout causes InnoDB to roll back the current statement (the statement that was waiting for the lock and encountered the timeout)."
