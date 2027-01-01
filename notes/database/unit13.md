## 트랜잭션(Transaction)

**데이터베이스의 상태를 바꾸는 작업을 하나의 논리적 단위로 묶은 것**이다. 묶인 SQL은 모두 반영되거나 모두 취소되고, 중간까지만 반영된 상태는 남지 않는다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/database/unit13/transfer-atomic.png" alt="계좌 이체 중 A에서 차감한 뒤 서버 장애가 나면 돈이 사라지지만, 트랜잭션으로 묶으면 롤백이 undo로 A의 잔액을 복구한다" width="100%">

계좌 이체는 "A에서 빼기"와 "B에 더하기"가 한 쌍이다. 그림의 ②처럼 둘 사이에서 서버가 죽으면 1만원이 사라진다. 트랜잭션으로 묶으면 ③처럼 롤백이 A의 차감을 되돌린다.

<br>

<a id="tx-operations"></a>

### 1. 트랜잭션 연산

```sql
START TRANSACTION;
UPDATE account SET balance = balance - 10000 WHERE id = 'A';
UPDATE account SET balance = balance + 10000 WHERE id = 'B';
COMMIT;   -- 둘 다 반영. 중간에 오류가 나면 애플리케이션이 ROLLBACK 실행
```

| **연산** | **하는 일** |
| --- | --- |
| **COMMIT** | 성공을 선언하고 결과를 DB에 최종 반영한다 |
| **ROLLBACK** | 실패를 선언하고 트랜잭션 시작 전의 일관된 상태로 되돌린다 |
| **SAVEPOINT** | 중간에 저장 지점을 만든다. `ROLLBACK TO SAVEPOINT 이름`은 그 지점까지만 취소하고 트랜잭션은 이어 간다 |

```sql
START TRANSACTION;
INSERT INTO orders (id, user_id) VALUES (1, 7);
SAVEPOINT after_order;
INSERT INTO coupon_use (order_id, coupon_id) VALUES (1, 99);   -- 실패
ROLLBACK TO SAVEPOINT after_order;   -- 주문 INSERT는 남는다
COMMIT;
```

**트랜잭션 안에서 문장 하나가 실패하면** DB마다 다르게 동작한다.

| **DB와 상황** | **취소되는 범위** | **트랜잭션** |
| --- | --- | --- |
| **InnoDB**: 중복 키 등 대부분의 오류 | 그 문장만 | 열려 있다 |
| **InnoDB**: 교착 상태(Deadlock, 데드락) | 전체 | 끝난다 |
| **PostgreSQL**: 오류 | 이후 명령을 거부(`COMMIT`·`ROLLBACK` 계열 제외) | 중단(aborted) 상태 |

> ⚠️ InnoDB에서는 중복 키처럼 문장만 롤백되는 오류 뒤에 그대로 `COMMIT`하면 성공한 앞 문장만 반영된다. 전체를 취소하려면 애플리케이션이 직접 `ROLLBACK`해야 한다. PostgreSQL의 중단 상태에서는 `ROLLBACK TO SAVEPOINT`나 전체 롤백으로 벗어나며, `COMMIT`해도 롤백된다.

> 💡 상태를 바꾸는 문장은 INSERT·UPDATE·DELETE다. SELECT는 읽기만 하지만 역시 트랜잭션 안에서 실행된다(7절). 명령어 분류(TCL)는 unit15를 참고한다.

<br>

<a id="tx-states"></a>

### 2. 트랜잭션의 상태

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/database/unit13/tx-states.png" alt="트랜잭션은 활동에서 부분 완료를 거쳐 완료되거나, 오류나 장애로 실패한 뒤 롤백되어 철회된다" width="100%">

| **상태** | **뜻** |
| --- | --- |
| **활동(Active)** | 실행 중 |
| **부분 완료(Partially Committed)** | 마지막 문장까지 실행했지만 아직 커밋을 마치지 않음 |
| **완료(Committed)** | 커밋을 마쳐 결과가 확정됨 |
| **실패(Failed)** | 더는 정상적으로 진행할 수 없음 |
| **철회(Aborted)** | 롤백으로 실행 이전 상태로 돌아감 |

그림에서 실패로 가는 길은 두 갈래다. 실행 중 오류와 커밋 직전 장애이고, 어느 쪽이든 롤백을 거쳐 철회로 끝난다.

<br>

<a id="acid"></a>

### 3. ACID — 네 가지 보장

| **속성** | **보장하는 것** | **어떻게** |
| --- | --- | --- |
| **원자성(Atomicity)** | **All or Nothing**. 부분 실행되거나 중단된 채 남지 않고, 전부 반영되거나 전혀 반영되지 않는다 | 변경 전 값을 undo 로그에 남겨 롤백 때 되돌린다 |
| **일관성(Consistency)** | 실행 전후에 제약 조건을 모두 만족한다 | DBMS가 제약 조건 위반을 검사해 막는다(unit05). 업무 규칙은 개발자가 트랜잭션 경계로 지킨다 |
| **격리성(Isolation)** | 동시에 실행해도 서로 영향을 주지 않는 것처럼 보인다 | **Lock & Unlock** 기법. 작업 중인 영역에 락을 걸어 접근을 막고 끝나면 푼다(5절) |
| **지속성(Durability)** | 커밋된 결과는 장애가 나도 남는다 | 변경 로그를 디스크(HDD·SSD 같은 비휘발성 저장소)에 기록한 뒤 커밋을 완료한다 |

격리성에서 읽기는 MVCC로 락 없이 처리하기도 하고, 간섭 허용 범위는 격리 수준으로 정한다(4절, unit17).

지속성의 로그 기록은 InnoDB에서는 기본 설정(`innodb_flush_log_at_trx_commit=1`)일 때의 동작이다. 로그 flush를 늦추는 값(0, 2)에서는 장애 때 커밋한 트랜잭션도 잃을 수 있다.

**원자성과 undo 로그**

InnoDB의 undo 로그 레코드는 "트랜잭션의 마지막 변경을 어떻게 되돌릴지"를 담는다. 롤백은 이 레코드를 거꾸로 적용하는 것이고, 다른 트랜잭션이 변경 전 값을 읽어야 할 때도 같은 undo에서 꺼낸다. 롤백 세그먼트는 undo 로그를 담는 저장 구조다(undo 로그 → undo 로그 세그먼트 → 롤백 세그먼트 → undo 테이블스페이스).

**자주 하는 오해**

| **오해** | **실제** |
| --- | --- |
| 일관성은 트리거로 보장한다 | 트리거는 특정 이벤트가 일어나면 자동 실행되는 프로그램일 뿐 일관성의 기본 장치가 아니다. PK·FK·NOT NULL·CHECK 같은 **제약 조건**이 위반을 막는다. "이체 전후 총액 불변" 같은 업무 규칙은 DBMS가 모르므로 두 UPDATE를 한 트랜잭션에 묶는 개발자의 몫이다 |
| 일관성(C)과 격리성(I)은 같은 말이다 | C는 **한 트랜잭션** 전후의 규칙, I는 **여러 트랜잭션이 겹칠 때**의 간섭 문제다 |
| autocommit이 켜져 있으면 트랜잭션이 없다 | 문장 하나가 그 자체로 하나의 트랜잭션이다(7절) |
| 트랜잭션 안에서 오류가 나면 늘 전체가 롤백된다 | InnoDB는 락 대기 시간 초과 때 **그 문장만** 롤백하고 트랜잭션은 열려 있다(1절, 6절) |

<br>

<a id="isolation-level"></a>

### 4. 격리 수준(Isolation Level)

동시에 실행되는 트랜잭션이 서로의 변경을 **얼마나 볼 수 있게 할지** 정하는 설정이다. 모든 트랜잭션을 순서대로 처리하면 안전하지만 느리고, 격리를 느슨하게 하면 빠르지만 잘못된 값을 읽을 수 있다. 그래서 DBMS는 여러 격리 수준을 제공하고, 개발자가 상황에 맞게 골라 설정한다. 수준이 높아질수록 고립 정도가 높아지고 성능은 떨어진다. 락·MVCC 구현과 선택 기준은 unit17에서 다룬다.

<br>

<a id="read-anomalies"></a>

### 4-1. 이상 현상 세 가지

```
Dirty Read — 커밋되지 않은 값을 읽는다 (READ UNCOMMITTED)
T2: UPDATE account SET balance = 40000 WHERE id = 'A'   -- 원래 50000, 아직 커밋 전
T1: SELECT balance FROM account WHERE id = 'A'          → 40000
T2: ROLLBACK                                            -- 값은 50000으로 복귀
→ T1은 존재한 적 없는 40000을 읽었다

Non-Repeatable Read — 같은 행을 두 번 읽었는데 값이 다르다
T1: SELECT balance FROM account WHERE id = 'A'          → 50000
T2: UPDATE account SET balance = 40000 WHERE id = 'A'; COMMIT
T1: SELECT balance FROM account WHERE id = 'A'          → READ COMMITTED 40000 / REPEATABLE READ 50000

Phantom Read — 같은 범위를 두 번 읽었는데 행 수가 다르다
T1: SELECT COUNT(*) FROM account WHERE balance >= 40000 → 3
T2: INSERT INTO account (id, balance) VALUES ('D', 60000); COMMIT
T1: SELECT COUNT(*) FROM account WHERE balance >= 40000 → 표준 REPEATABLE READ는 4도 허용 / PostgreSQL·InnoDB 일반 SELECT는 3
```

차이는 **스냅샷을 언제 정하느냐**에서 나온다. READ COMMITTED의 일반 SELECT는 **실행될 때마다 새 스냅샷**을 읽어 Non-Repeatable Read를 허용하고, REPEATABLE READ는 **첫 읽기 시점의 스냅샷**을 트랜잭션 끝까지 쓴다. InnoDB는 스냅샷 시점에 커밋되지 않았던 변경을 만나면 undo 로그로 되돌린 이전 버전을 읽는다(MVCC는 unit17 참고).

InnoDB의 READ COMMITTED는 외래 키 검사와 중복 키 검사를 빼고는 갭 락을 쓰지 않는다. 그래서 다른 세션이 범위 사이에 새 행을 넣을 수 있다.

<br>

<a id="level-comparison"></a>

### 4-2. 수준별 허용 범위와 DBMS 차이

| **격리 수준** | **표준에서 허용하는 이상 현상** | **기본값인 DBMS** |
| --- | --- | --- |
| **READ UNCOMMITTED** | Dirty, Non-Repeatable, Phantom | - |
| **READ COMMITTED** | Non-Repeatable, Phantom | PostgreSQL, Oracle |
| **REPEATABLE READ** | Phantom | MySQL(InnoDB) |
| **SERIALIZABLE** | 없음 | - |

표는 "표준이 허용하는 최대 범위"이고 실제 DBMS는 더 엄격할 수 있다.

- **READ UNCOMMITTED**: 다른 트랜잭션의 커밋되지 않은 변경을 읽는다. 정합성 문제가 많아 사용을 권장하지 않는다.
- **READ COMMITTED**: 커밋된 데이터만 읽는다. 읽는 시점마다 최신 커밋을 본다.
- **REPEATABLE READ**: 첫 읽기 시점의 스냅샷을 일관되게 읽는다.
- **SERIALIZABLE**: 가장 엄격하며 직렬 실행과 같은 결과를 보장한다. 동시 처리 성능이 떨어질 수 있고, MySQL 문서는 XA 트랜잭션이나 동시성·교착 상태 문제 조사 같은 특수한 상황에 주로 쓴다고 설명한다.

같은 이름이어도 DBMS마다 동작이 다르다.

- **InnoDB의 REPEATABLE READ**: 일반 SELECT는 첫 읽기 스냅샷을 쓰고, `FOR UPDATE` 같은 잠금 읽기는 갭 락·넥스트 키 락으로 범위 안 삽입을 막아 팬텀을 대부분 막는다. 다만 한 트랜잭션에서 일반 SELECT와 잠금 문장을 섞으면 결과가 기대와 달라질 수 있어 문서도 권장하지 않는다.
- **PostgreSQL**: READ UNCOMMITTED를 지정해도 READ COMMITTED처럼 동작해 Dirty Read가 없고, REPEATABLE READ에서도 팬텀이 생기지 않는다. 그래도 직렬 실행과 다른 결과(Write Skew 등)는 날 수 있다(unit17 참고).
- **InnoDB의 SERIALIZABLE**: autocommit이 꺼져 있으면 일반 SELECT도 공유 락을 잡는 잠금 읽기(`SELECT ... FOR SHARE`)가 되어, 다른 트랜잭션이 바꾼 행을 읽을 때 기다리게 된다.
- **PostgreSQL의 SERIALIZABLE**: 읽기 의존성을 추적하다가 이상이 감지되면 기다리게 하지 않고 한쪽을 `could not serialize access ...` 오류(SQLSTATE 40001)로 중단시킨다. 애플리케이션이 트랜잭션 전체를 재시도해야 한다.

<br>

<a id="serializability-2pl"></a>

### 5. 직렬 가능성과 2PL

**직렬 가능성(Serializability)**은 동시에 실행한 결과가 트랜잭션들을 **어떤 순서로든 하나씩 차례로 실행한 결과와 같은** 성질이다. 한 번에 하나씩 실행하면 서로 끼어들 수 없으니 정확하다. 그 결과와 같다면 동시 실행도 정확하다고 본다. 어느 순서와도 같지 않은 결과가 나오면 직렬 불가능이다.

```
A의 잔액 100. T1은 +10, T2는 +20 (둘 다 읽고 쓴다)
T1: READ A → 100
T2: READ A → 100
T1: WRITE A = 110
T2: WRITE A = 120   → 최종 120
직렬 실행(T1→T2, T2→T1)은 모두 130 → 120은 어느 순서와도 달라 직렬 불가능 (Lost Update)
```

이런 실행을 막는 도구가 락이다. **락(Lock)**은 여러 커넥션이 같은 자원을 동시에 요청할 때 순서대로 하나의 커넥션만 변경하게 하는 동시성 제어 기능이다. 이미 걸린 락과 함께 걸릴 수 없는 락을 요청한 트랜잭션은 **블로킹**되어 기다린다.

| **이미 걸린 락** | **S(읽기, 공유) 요청** | **X(쓰기, 배타) 요청** |
| --- | --- | --- |
| **S 락** | 허용 | 대기 |
| **X 락** | 대기 | 대기 |

**2PL(Two-Phase Locking)**은 락을 **확장 단계**(걸기만 한다)와 **축소 단계**(풀기만 한다)로 나누고, **한 번 풀기 시작하면 새 락을 걸지 못하게** 하는 규칙이다. 이 규칙을 지키면 직렬 가능한 실행만 나온다. 단, 이미 있는 행만 잠그면 나중에 삽입되는 행(팬텀)은 막지 못하므로 조건 범위까지 잠글 때 성립한다.

위 Lost Update에 2PL을 적용해 보자. T1이 처음부터 X 락을 잡으면 T2는 A를 읽기 전에 기다린다. 둘 다 S 락을 쥔 채 X 락을 요청하면 교착 상태가 되어 한쪽이 롤백된다. 어느 쪽이든 120은 나오지 않는다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/database/unit13/two-phase-locking.png" alt="2PL은 락 수가 락 포인트까지 늘었다가 하나씩 줄고, Rigorous 2PL은 늘어난 락을 커밋·롤백 때 한꺼번에 푼다" width="100%">

위 그림의 **락 포인트**는 마지막 락을 건 시점이고, 이 선을 넘으면 푸는 일만 남는다. 아래 그림은 축소 단계 없이 모든 락을 끝에서 한꺼번에 푼다. 교재 구분으로는 Strict 2PL은 **배타 락**만 끝까지 쥐면 되고, 그림처럼 공유 락까지 끝까지 쥐는 방식은 Rigorous 2PL이다. PostgreSQL 소스 문서처럼 접근한 모든 데이터의 락을 커밋까지 쥐는 방식을 strict 2PL이라 부르는 곳도 있다.

| **프로토콜** | **락을 푸는 시점** | **막는 것** |
| --- | --- | --- |
| **2PL** | 축소 단계부터 하나씩 | 직렬 불가능한 실행 |
| **Strict 2PL** | 배타 락은 커밋·롤백 때 한꺼번에 | 추가로 **연쇄 롤백** |

연쇄 롤백은 이렇게 생긴다. 기본 2PL에서는 T1이 쓴 값의 배타 락을 커밋 전에 풀 수 있어서, T2가 그 값을 읽고 진행한 뒤 T1이 롤백하면 T2도 따라 롤백해야 한다. Strict 2PL은 커밋 전에는 T1의 변경을 아무도 못 읽으므로 이 연쇄가 없다.

> ⚠️ **2PL을 지켜도 교착 상태는 생긴다**: 규칙은 "언제 푸는가"만 정하고 "어떤 순서로 거는가"는 정하지 않는다. T1이 A→B, T2가 B→A 순서로 확장 단계에서 락을 걸면 서로 기다린다(6절).

<br>

<a id="blocking-deadlock"></a>

### 6. 블로킹과 교착 상태

락 대기는 락을 쥔 트랜잭션이 커밋·롤백하거나, 락 대기 시간 초과(Lock Timeout)가 나면 끝난다. 시간 초과가 났을 때 **무엇이 롤백되는지는 DBMS마다 다르다.** InnoDB는 기본적으로 시간이 초과된 **문장만** 롤백하고 트랜잭션은 열린 채로 남아서, 애플리케이션이 직접 ROLLBACK하거나 문장을 재시도해야 한다. 서버 옵션 `innodb_rollback_on_timeout`을 켜면 트랜잭션 전체를 롤백한다.

**교착 상태**는 서로가 쥔 락을 기다리느라 둘 다 영원히 진행하지 못하는 상태다(구조는 operating-system unit09 참고).

| **순서** | **트랜잭션 1** | **트랜잭션 2** |
| --- | --- | --- |
| **1** | A 행 UPDATE (X 락 획득) | - |
| **2** | - | B 행 UPDATE (X 락 획득) |
| **3** | B 행 UPDATE → 2가 쥔 락이라 대기 | - |
| **4** | - | A 행 UPDATE → 1이 쥔 락이라 대기 |

- **감지**: DBMS가 대기 관계의 순환을 찾아 한쪽을 희생시킨다. InnoDB는 희생된 **트랜잭션 전체**를 롤백하므로 애플리케이션은 트랜잭션 전체를 다시 실행한다.
- **예방**: 모든 트랜잭션이 행·테이블을 **같은 순서**로 접근하면 서로 다른 순서 때문에 생기는 교착 상태를 막는다. 트랜잭션을 짧게 유지하면 락을 쥐는 시간이 줄어 겹칠 확률도 낮아진다.
- **락 승격**: 같은 행 하나만 다뤄도 둘 다 S 락을 쥔 채 X 락으로 바꾸려 하면 교착 상태가 된다. 읽고 나서 쓸 행은 처음부터 X 락을 잡는다.

잠금 읽기(`SELECT ... FOR UPDATE` 등)는 꼭 필요할 때만 쓰고 트랜잭션 단위를 작게 구성하면 블로킹 자체도 줄어든다(락 경합을 줄이는 설계는 unit17 참고).

<br>

<a id="tx-boundary"></a>

### 7. 트랜잭션 경계와 길이

**시작과 끝은 누가 정하나**

| **방식** | **동작** |
| --- | --- |
| **autocommit 켜짐** (MySQL 기본) | 문장 하나가 하나의 트랜잭션이고 성공하면 바로 커밋된다 |
| **`START TRANSACTION` ~ `COMMIT`/`ROLLBACK`** | autocommit이 켜져 있어도 여러 문장을 하나로 묶는다. 이체처럼 둘 이상의 문장은 이렇게 묶는다 |
| **`SET autocommit = 0`** | 항상 트랜잭션이 열려 있고 `COMMIT`/`ROLLBACK`이 끝나면 새 트랜잭션이 시작된다. 커밋 없이 연결이 끊기면 롤백된다 |

**길이가 길어지면 생기는 일**

트랜잭션은 꼭 필요한 최소한의 코드에만 적용한다. 범위가 넓을수록 아래 자원을 오래 쥔다.

| **자원** | **문제** |
| --- | --- |
| **락** | 행 락은 커밋·롤백까지 유지되므로 같은 행을 쓰려는 트랜잭션이 줄줄이 블로킹된다 |
| **커넥션** | 커넥션은 개수가 제한적이라 트랜잭션이 끝날 때까지 점유하면 가용 커넥션이 부족해지고 풀이 고갈된다(unit19) |
| **undo 로그** | 스냅샷을 가진 트랜잭션이 열려 있으면 그 스냅샷이 필요할 수 있는 이전 버전을 지우지 못한다. 읽기만 하는 트랜잭션도 마찬가지이고, 롤백 세그먼트가 커져 undo 테이블스페이스를 채울 수 있다 |

**트랜잭션 안의 외부 호출**

외부 결제 API나 메시지 발송은 DB 롤백으로 **취소되지 않는다.** 호출이 느리면 그동안 락과 커넥션을 붙잡고, 타임아웃이 나면 처리 여부도 알 수 없다. 그래서 외부 호출은 트랜잭션 밖에서 하고, DB에는 결과만 짧게 반영한다. 메시지 발송처럼 DB 반영과 함께 처리해야 하는 경우의 outbox 패턴은 common-server unit04를 참고한다.

<br>

<a id="two-phase-commit"></a>

### 8. 분산 트랜잭션과 2PC

하나의 작업이 DB 두 곳에 걸치면 각자 커밋하다가 **한쪽만 커밋**될 수 있다. **2PC(Two-Phase Commit)**는 코디네이터가 참여자 전원에게 먼저 준비(prepare)를 확인하고, 전원 YES면 COMMIT을, 한 명이라도 NO면 ROLLBACK을 보내 원자성을 맞춘다. 준비를 마친 참여자는 락을 쥔 채 코디네이터의 결정을 기다리므로 코디네이터 장애나 느린 참여자가 있으면 대기가 길어질 수 있다. 2PC의 대안인 Saga와 보상 트랜잭션, 멱등성은 common-server unit04를 참고한다.
