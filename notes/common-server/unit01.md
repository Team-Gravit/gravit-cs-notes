## 트랜잭션과 격리 수준

**트랜잭션(Transaction)**은 "전부 성공하거나 전부 실패해야 하는" 작업의 논리적 단위이며, **격리 수준(Isolation Level)**은 동시에 실행되는 트랜잭션끼리 서로의 작업에 얼마나 영향을 받게 할지를 정하는 규칙이다. 돈·재고·좌석처럼 "가끔 값이 이상하게 꼬이는" 장애는 이 두 개념으로 설계 단계에서 막는다.

<br>

### 1. 트랜잭션과 ACID

트랜잭션이 보장해야 하는 네 가지 성질을 **ACID**라고 부른다.

| **성질** | **의미** | **보장하는 수단** |
| --- | --- | --- |
| **원자성 (Atomicity)** | 전부 반영되거나 전부 취소됨 | 변경 전 상태로 되돌리는 **롤백** (InnoDB·Oracle은 Undo 로그 사용) |
| **일관성 (Consistency)** | 트랜잭션 전후로 데이터 규칙이 지켜짐 | 제약 조건 + **애플리케이션 로직** |
| **격리성 (Isolation)** | 동시에 실행되는 트랜잭션끼리 간섭하지 않음 | **격리 수준**·락·MVCC |
| **지속성 (Durability)** | 커밋된 결과는 장애가 나도 남음 | Redo 로그(WAL)의 **디스크 동기화** |

- 격리성은 **성능과 맞바꿔 강도를 조절하는 성질**임. 가장 강한 수준은 트랜잭션을 하나씩 순서대로 실행한 것과 같은 결과를 보장함
- PK·FK·CHECK 같은 제약 조건으로 표현하지 못하는 업무 규칙(예: 이체 전후 총액이 같아야 함)은 개발자가 지켜야 함

```sql
-- 계좌 이체: 두 UPDATE가 하나의 단위여야 한다
START TRANSACTION;
UPDATE account SET balance = balance - 10000 WHERE id = 1;
UPDATE account SET balance = balance + 10000 WHERE id = 2;
COMMIT;   -- 둘 중 하나라도 실패하면 ROLLBACK
```

**커밋의 보장은 DB 한 대 안까지다**

DB를 복제해 두어도 **비동기 복제**라면 방금 커밋한 데이터가 복제본 조회에 안 보이거나, 원본 DB 장애 때 유실될 수 있다(unit07 참고).

주문 DB와 결제 DB처럼 **DB가 둘이면** 트랜잭션 하나로 묶이지 않으므로, 2PC(2단계 커밋)나 보상 트랜잭션을 쓰는 Saga 같은 별도의 방법이 필요하다(unit04 참고).

> 💡 면접에서 "ACID를 설명해 보세요"는 정의 암기보다 **각 성질이 어떤 메커니즘으로 보장되는지**(롤백, 로그, 락)를 함께 말할 수 있는지를 본다.

<br>

### 2. 격리 수준과 이상 현상

격리성을 완벽히 지키려고 트랜잭션을 한 번에 하나씩 실행하면 처리량이 크게 떨어진다. 그래서 SQL 표준은 **어느 이상 현상까지 감수할지**를 4단계로 나눈다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-server/unit01/isolation-levels.png" width="100%">

<br>

### 2-1. 세 가지 대표 이상 현상

세 현상 모두 **트랜잭션 A가 읽는 데이터에 B가 끼어드는** 구조다. 무엇이 끼어드느냐만 다르다.

| **이상 현상** | **끼어드는 것** | **A가 겪는 일** |
| --- | --- | --- |
| **Dirty Read** | B의 **커밋 전** 변경 | 롤백되면 없던 값을 읽은 셈 |
| **Non-Repeatable Read** | B의 **UPDATE·커밋** | 같은 행, 다른 값 |
| **Phantom Read** | B의 **INSERT·커밋** | 같은 조건, 다른 행 수 |

**Dirty Read**

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-server/unit01/dirty-read.png" width="100%">

**Non-Repeatable Read**

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-server/unit01/non-repeatable-read.png" width="100%">

**Phantom Read**

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-server/unit01/phantom-read.png" width="100%">

<br>

### 2-2. 격리 수준은 어떻게 구현되는가

| **격리 수준** | **남는 이상 현상** | **구현 방식(일반적)** |
| --- | --- | --- |
| **READ UNCOMMITTED** | Dirty, Non-Repeatable, Phantom | 커밋 전 값도 읽게 둠 |
| **READ COMMITTED** | Non-Repeatable, Phantom | **문장 단위** 스냅샷 |
| **REPEATABLE READ** | Phantom | **트랜잭션 단위** 스냅샷 |
| **SERIALIZABLE** | 없음 | 범위 락 또는 직렬화 충돌 감지 |

- **스냅샷**은 특정 시점까지 커밋된 데이터의 모습임. READ COMMITTED는 SELECT마다 새로 찍어서 그사이의 커밋이 보이고, REPEATABLE READ는 트랜잭션의 **첫 조회 때 찍은 것**을 계속 써서 같은 값이 보임
- 스냅샷은 보통 **MVCC(다중 버전 동시성 제어)**로 구현함. 행의 이전 버전을 보관하므로 읽기가 쓰기를 기다리지 않음

> ⚠️ 위 표는 SQL 표준 기준이다. 실제 DBMS는 표준보다 **더 엄격하게** 동작하기도 하므로(3절), "표준에서는 ~, MySQL에서는 ~"처럼 구분해서 답해야 한다.

<br>

### 2-3. 표에 없는 이상 현상 — Lost Update

두 트랜잭션이 같은 값을 읽고 각자 계산해 덮어쓰면 **한쪽의 갱신이 사라진다**.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-server/unit01/lost-update.png" width="100%">

스냅샷은 **내가 읽는 값**을 고정할 뿐, 남이 그 행을 바꾸는 것은 막지 않는다. 일반 SELECT는 락을 걸지 않아 둘 다 10을 읽고, UPDATE의 행 락은 쓰기 순서만 세울 뿐 이미 계산해 둔 9를 고치지 못한다. MySQL은 REPEATABLE READ에서도 이 문제가 생기며, PostgreSQL의 REPEATABLE READ는 나중에 갱신한 쪽을 에러로 롤백시켜 막는다.

```sql
-- 안티패턴: 애플리케이션에서 읽고 계산해서 덮어쓰기
SELECT stock FROM product WHERE id = 1;      -- 10
UPDATE product SET stock = 9 WHERE id = 1;

-- 개선: DB가 현재 값을 기준으로 원자적으로 갱신
UPDATE product SET stock = stock - 1
WHERE  id = 1 AND stock >= 1;   -- 갱신 행이 0이면 재고 부족
```

락·버전으로 막는 방법은 **unit03(동시성 제어와 락)**에서 다룬다.

<br>

### 3. DBMS별 기본값과 실제 동작 차이

| **DBMS** | **기본 격리 수준** | **주목할 특징** |
| --- | --- | --- |
| **MySQL (InnoDB)** | **REPEATABLE READ** | 스냅샷과 넥스트 키 락으로 Phantom까지 대응 |
| **PostgreSQL** | **READ COMMITTED** | RR에서 Phantom도 차단. READ UNCOMMITTED는 READ COMMITTED로 동작 |
| **Oracle** | **READ COMMITTED** | REPEATABLE READ 미지원(READ COMMITTED·SERIALIZABLE만 제공) |
| **SQL Server** | **READ COMMITTED** | 기본은 락 기반, 옵션으로 스냅샷 방식 선택 |

**MySQL이 Phantom을 막는 두 가지 방법**

| **읽기 종류** | **막는 원리** |
| --- | --- |
| **일반 SELECT** | 락 없이 첫 조회의 스냅샷을 읽음. 남이 INSERT해도 내 눈에 안 보임 |
| **잠금 읽기** (`FOR UPDATE`·`FOR SHARE`) | **넥스트 키 락**이 인덱스 레코드와 그 앞의 빈틈을 잠가 INSERT를 대기시킴 |

일반 SELECT는 INSERT 자체를 막지 않는다. "예약이 0건이면 추가"처럼 조회 결과를 믿고 써야 한다면 잠금 읽기를 써야 한다. 단, 유니크 인덱스로 한 행을 찾을 때는 빈틈 없이 그 레코드만 잠근다.

**SERIALIZABLE의 비용**

| **DBMS** | **동작** | **몰리면 생기는 일** |
| --- | --- | --- |
| **MySQL** | autocommit이 꺼진 트랜잭션 안의 일반 SELECT를 `FOR SHARE`로 바꿈 | 읽은 행에 **공유 락**이 걸려, 그 행을 고치려는 쓰기가 **대기** |
| **PostgreSQL** | 추가 대기 없이 트랜잭션 간 의존 관계를 감시 | 직렬화가 깨질 상황이면 에러로 **롤백** |

- PostgreSQL은 REPEATABLE READ와 SERIALIZABLE에서 `could not serialize access` 오류가 날 수 있으므로 트랜잭션 전체를 다시 실행하는 **재시도 로직**이 필요함
- 같은 코드도 DBMS에 따라 다르게 동작함. MySQL 기본값에서 같은 값이 나오던 "두 번 읽기"가 PostgreSQL 기본값에서는 달라질 수 있음

```sql
-- 현재 격리 수준 확인
SELECT @@transaction_isolation;    -- MySQL 8.x
SHOW transaction_isolation;        -- PostgreSQL

-- MySQL: 바로 다음 트랜잭션 하나만 변경 (시작 전에 실행)
SET TRANSACTION ISOLATION LEVEL SERIALIZABLE;
START TRANSACTION;
```

> 💡 격리 수준을 READ COMMITTED로 낮출 때는 복제 설정도 함께 확인한다. 복제는 unit07에서 다룬다.

<br>

### 4. 애플리케이션에서 트랜잭션 다루기

Spring의 `@Transactional` 같은 선언적 트랜잭션은 **프록시**가 커넥션을 빌려 `autocommit`을 끄고, 메서드가 끝나면 커밋/롤백한 뒤 반납하는 구조다.

```java
@Transactional(isolation = Isolation.READ_COMMITTED, timeout = 5)
public void transfer(Long from, Long to, long amount) {
    accountRepository.withdraw(from, amount);
    accountRepository.deposit(to, amount);
    // 정상 종료면 커밋, RuntimeException이면 롤백
}
```

**흔한 함정**

| **함정** | **왜 문제인가** | **대응** |
| --- | --- | --- |
| **긴 트랜잭션** | 외부 API 호출·파일 업로드 동안 커넥션과 락을 점유해 처리량 저하 (unit10) | 외부 호출은 트랜잭션 밖으로 |
| **체크 예외** | Spring 기본 규칙은 `RuntimeException`·`Error`만 롤백. 체크 예외는 던져져도 **커밋** | `rollbackFor`에 지정 |
| **자기 호출** | `this.method()`는 프록시를 거치지 않아 트랜잭션 미적용 | 다른 빈으로 분리 |

조회 전용 작업에는 `readOnly = true`를 준다. 읽기 전용 트랜잭션이라는 정보는 JDBC `Connection`에 read-only로 전달되고, Hibernate를 쓰면 자동 플러시와 변경 감지(Dirty Checking) 부담도 줄어든다. 읽기 라우팅을 구성했다면 Replica로 보내는 기준으로도 쓸 수 있다(unit07).

알림 이력 저장 같은 부가 작업이 기본 전파 속성(`REQUIRED`)으로 같은 트랜잭션에 합류하면, 거기서 난 `RuntimeException`을 바깥에서 잡아도 본 작업까지 롤백된다(be-spring unit05 참고). 분리하려고 `REQUIRES_NEW`를 쓸 때는 커넥션을 하나 더 점유해 풀 데드락이 생길 수 있다(be-spring unit11 참고).

<br>

### 5. 격리 수준 선택 기준

| **상황** | **권장 접근** |
| --- | --- |
| **일반 CRUD·조회 위주 서비스** | DBMS 기본값 유지 |
| **한 트랜잭션에서 같은 데이터를 여러 번 읽음** | REPEATABLE READ 또는 명시적 락 |
| **재고·잔액처럼 갱신 충돌이 치명적** | 격리 수준보다 **원자적 UPDATE·비관적/낙관적 락**(unit03) |
| **정산·회계처럼 절대 어긋나면 안 되는 배치** | SERIALIZABLE + 재시도, 동시성이 낮은 시간대에 실행 |
| **통계·대시보드처럼 약간의 오차 허용** | 낮은 격리 수준 + Replica 조회 |

> 💡 격리 수준을 높이면 대기나 재시도가 늘어난다. 전체를 올리기보다 **기본값을 두고, 정합성이 중요한 지점만** 원자적 UPDATE나 명시적 락으로 보호하는 편이 비용이 작다.
