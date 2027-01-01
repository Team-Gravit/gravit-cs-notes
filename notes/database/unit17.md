## 동시성 제어 — 격리 수준·락·MVCC

unit13(트랜잭션)의 후속 문서로, 여러 트랜잭션이 **동시에 실행될 때 생기는 문제와 이를 제어하는 수단**을 다룬다. 이상 현상 → 격리 수준 → 락 → MVCC → 스냅샷의 빈틈(Write Skew) 순서로 본다.

| **수단** | **동작** | **대가** |
| --- | --- | --- |
| **락** | 접근을 막아 실행 순서를 강제한다 | 대기, **교착 상태**(Deadlock, 데드락) |
| **MVCC** | 옛 버전을 보관해 읽기에 자기 시점의 버전을 보여 준다 | 버전 보관·정리 비용. 같은 행을 쓰는 두 트랜잭션은 여전히 락으로 순서를 정한다 |
| **낙관적 검사** | 락 없이 진행하고 갱신 때 버전을 비교한다 | 충돌하면 재시도 |

<br>

<a id="why-concurrency-control"></a>

### 1. 동시성 제어가 필요한 이유

- DBMS는 처리량을 높이려고 트랜잭션을 **동시에** 실행한다
- 제어 없이 동시에 실행하면 서로의 중간 결과를 읽거나 덮어써서 **데이터 정합성**이 깨진다
- 재고 1개인 상품을 두 주문이 동시에 읽고 각자 0으로 써서 **둘 다 성공**하는 경우가 예다. 한쪽 갱신이 사라진 것(Lost Update)이다
- 모든 트랜잭션을 순차 실행하면 안전하지만 한 번에 하나만 처리해 느리다. 그래서 **정합성과 성능의 균형**이 목표다
- 락만으로 막으면 읽기도 쓰기를 기다려, 조회가 많은 서비스에서 대기가 쌓인다. **MVCC**는 읽기를 락에서 빼내려고 나왔다

> 💡 "격리 수준을 낮추면 어떤 문제가 생기는가"는 아래 이상 현상을 타임라인으로 그려 설명하면 분명해진다.

<br>

<a id="read-anomalies"></a>

### 2. 동시성 이상 3종

<a id="dirty-read"></a>

### 2-1. Dirty Read

다른 트랜잭션이 **아직 커밋하지 않은 값**을 읽는 현상이다. 그림의 ④처럼 상대가 롤백하면 존재한 적 없는 값으로 일하게 된다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/database/unit17/dirty-read.png" alt="트랜잭션 B가 A의 커밋 전 값 200을 읽은 뒤 A가 롤백해, B는 존재한 적 없는 값을 계속 쓴다" width="100%">

<br>

<a id="non-repeatable-read"></a>

### 2-2. Non-Repeatable Read

한 트랜잭션 안에서 **같은 행을 두 번 읽었는데 값이 달라지는** 현상이다. ②에서 B가 UPDATE 후 커밋했기 때문이다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/database/unit17/non-repeatable-read.png" alt="트랜잭션 A가 x를 100으로 읽은 뒤 B가 200으로 바꿔 커밋해, A가 다시 읽으면 200이 나온다" width="100%">

<br>

<a id="phantom-read"></a>

### 2-3. Phantom Read

한 트랜잭션 안에서 같은 조건으로 두 번 조회했는데 **조건에 맞는 행의 집합이 달라지는** 현상이다. 대표 예는 B가 INSERT 후 커밋해 없던 행이 나타나는 것이다. 읽었던 한 행의 값을 다시 보는 앞의 현상과 달리 **어떤 행이 걸리는가**가 바뀐다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/database/unit17/phantom-read.png" alt="트랜잭션 A가 age가 20보다 큰 행을 2개 조회한 뒤 B가 행을 넣고 커밋해, A의 같은 조회가 3행이 된다" width="100%">

<br>

<a id="isolation-levels"></a>

### 3. 격리 수준과 이상 현상

격리 수준이 높을수록 이상 현상은 줄고 동시 처리 성능은 떨어진다. 각 수준의 정의는 unit13을 참고한다. 아래 표를 읽기 위한 말 두 가지를 먼저 정리한다.

- **스냅샷**: 특정 시점에 커밋된 데이터의 모습이다 (5절)
- **공유(S) 락·배타(X) 락**: S 락은 여럿이 함께 쥘 수 있고, X 락은 다른 S·X 락을 막는다 (4-1)

| **격리 수준** | **표준에서 남는 이상 현상** | **InnoDB의 읽기 방식** |
| --- | --- | --- |
| **READ UNCOMMITTED** | Dirty, Non-Repeatable, Phantom | 커밋 여부를 따지지 않고 읽는다 |
| **READ COMMITTED** | Non-Repeatable, Phantom | **문장마다 새 스냅샷**을 읽는다 |
| **REPEATABLE READ** | Phantom | **첫 읽기의 스냅샷**을 트랜잭션 끝까지 쓴다 |
| **SERIALIZABLE** | 없음 | 일반 SELECT도 공유 락을 잡는다(autocommit이 꺼져 있을 때) |

READ UNCOMMITTED는 사용이 권장되지 않고, SERIALIZABLE은 가장 엄격하며 성능이 가장 낮다. 기본값은 MySQL(InnoDB)이 REPEATABLE READ, PostgreSQL·Oracle이 READ COMMITTED다. READ COMMITTED가 Non-Repeatable Read를 허용하는 이유는 문장마다 스냅샷을 새로 뜨기 때문이고, REPEATABLE READ가 막는 이유는 스냅샷을 고정하기 때문이다.

Dirty Read를 막는 일반 원리는 두 가지다. 락 기반 방식은 쓰는 쪽이 쥔 X 락 때문에 읽기가 대기하고, MVCC 기반 방식은 커밋된 버전만 골라 읽는다. InnoDB의 일관된 읽기는 스냅샷이 만들어지기 전에 커밋된 상태만 보므로 Dirty Read가 생기지 않는다.

표준은 REPEATABLE READ에서 Phantom을 허용하지만 DBMS의 실제 동작은 다르다.

- **InnoDB 일반 SELECT**: **고정된 스냅샷**을 읽어 새 행이 보이지 않는다
- **InnoDB 잠금 읽기**(`FOR UPDATE` 등): 넥스트 키 락(4-3)이 범위 안 삽입을 막는다
- **PostgreSQL**: REPEATABLE READ에서도 Phantom을 허용하지 않는다. READ UNCOMMITTED는 READ COMMITTED처럼 동작한다

> ⚠️ InnoDB에서 일반 SELECT 뒤에 `FOR UPDATE`·`FOR SHARE`나 UPDATE·DELETE를 하면 최신 커밋 상태를 대상으로 한다. 첫 조회에 없던 행이 나타나거나 수정될 수 있고, 수정한 행은 이후 일반 SELECT에도 보인다.

Lost Update는 위 표에 없고 DBMS마다 다르다. PostgreSQL REPEATABLE READ는 스냅샷 뒤에 남이 갱신해 커밋한 행을 쓰려 하면 오류로 중단하지만, InnoDB REPEATABLE READ의 UPDATE는 그 행에도 적용되어 앱이 읽은 값으로 계산한 결과가 덮어쓸 수 있다(4-5).

<br>

<a id="lock-control"></a>

### 4. 락(Lock) 기반 제어

<a id="statement-locks"></a>

### 4-1. 어떤 문장이 어떤 락을 거는가

| **문장** | **거는 락** | **다른 트랜잭션** |
| --- | --- | --- |
| **일반 SELECT** | 없음 (스냅샷 읽기) | 쓰기와 서로 기다리지 않는다 |
| **SELECT ... FOR SHARE** | 읽은 행에 공유(S) 락 | 읽기·S 락은 가능, 쓰기는 대기 |
| **SELECT ... FOR UPDATE**, UPDATE, DELETE | 배타(X) 락 | 같은 행의 잠금 읽기·쓰기는 대기 |

**공유 락(S-Lock)은 읽기(SELECT)에, 배타 락(X-Lock)은 쓰기(INSERT·UPDATE·DELETE)에 쓰인다.** S끼리는 공존해 동시 읽기가 가능하고, S–X와 X–X는 충돌해 한쪽이 기다린다. InnoDB에서 읽기가 S 락을 거는 대표적인 경우는 `FOR SHARE`와 SERIALIZABLE의 일반 SELECT다. 외래 키 검사와 `INSERT ... SELECT`의 원본 테이블 읽기(READ COMMITTED가 아닐 때)도 S 락을 건다.

일반 SELECT는 락을 걸지도, 상대의 락에 막히지도 않는다(SERIALIZABLE 제외). 락과 무관하게 스냅샷을 읽기 때문이다. 반면 `FOR SHARE`·`FOR UPDATE`는 **가장 최신 커밋 값**을 읽으려고 상대의 락이 풀릴 때까지 기다린다. 블로킹과 2PL은 unit13을 참고한다.

<br>

<a id="lock-granularity"></a>

### 4-2. 락의 단위와 인텐션 락

| **단위** | **장점** | **단점** |
| --- | --- | --- |
| **행 락** | 다른 행은 동시에 쓸 수 있어 동시성이 높다 | 락이 많아지면 관리 비용이 크다 |
| **테이블 락** | 락 하나로 단순하다 | 그 테이블의 쓰기가 전부 직렬화된다 |

InnoDB는 **행 단위**로 잠그되, 정확히는 **인덱스 레코드**에 락을 건다. 그래서 조건 컬럼에 쓸 인덱스가 없으면 테이블 전체를 훑으며 **훑은 모든 레코드에 락**을 걸고, 다른 사용자의 INSERT도 막는다. REPEATABLE READ 기준으로 WHERE 조건에서 제외되는 행이어도 같다.

> ⚠️ `UPDATE orders SET status = 'X' WHERE customer_name = 'kim'`에서 `customer_name`에 인덱스가 없으면 사실상 테이블 락처럼 동작한다. 인덱스로 범위를 좁히는 것이 락 범위를 줄이는 첫걸음이다(인덱스는 unit14 참고).

행 락과 테이블 락이 공존하면 문제가 생긴다. 누가 테이블 전체에 X 락을 요청했을 때, 행 락을 쥔 트랜잭션이 있는지 **모든 행을 뒤져야** 하기 때문이다. 그래서 행 락을 걸기 전에 테이블에 **인텐션 락**(`FOR SHARE`는 IS, `FOR UPDATE`는 IX)을 먼저 걸어 "이 테이블에 행 락을 걸었거나 걸 예정"이라고 표시한다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/database/unit17/intention-lock.png" alt="트랜잭션 A가 테이블 IX와 행 X 락을 쥐면, B의 테이블 X 락 요청은 행을 검사하지 않고 IX와 충돌해 대기한다" width="100%">

- 인텐션 락끼리는 충돌하지 않는다. 막는 것은 **테이블 전체를 잠그는 요청**(`LOCK TABLES ... WRITE` 등)뿐이다
- 테이블 S 락은 IX와, 테이블 X 락은 모든 락과 충돌한다. 그림의 ③은 행을 검사하지 않고 표지 하나로 충돌을 안다

<br>

<a id="lock-ranges"></a>

### 4-3. InnoDB가 잠그는 범위

| **락** | **잠그는 범위** | **막는 것** |
| --- | --- | --- |
| **레코드 락** | 인덱스 레코드 하나 | 그 행의 수정·삭제 |
| **갭 락** | 레코드 사이의 빈 구간 | 그 구간에 INSERT |
| **넥스트 키 락** | 레코드 + 그 앞의 갭 | 수정·삭제와 범위 안 INSERT |

REPEATABLE READ에서 InnoDB는 검색과 인덱스 스캔에 **넥스트 키 락**을 쓴다. 갭까지 잠그므로 `WHERE age > 20 ... FOR UPDATE`로 읽은 범위에 다른 트랜잭션이 새 행을 넣을 수 없고, 이것이 잠금 읽기에서 Phantom이 막히는 이유다. 유니크 인덱스로 행 하나를 정확히 찾으면 갭 없이 그 레코드만 잠근다. READ COMMITTED로 낮추면 갭 락이 꺼지고 외래 키·중복 키 검사에만 쓰인다.

갭 락의 목적은 삽입 차단뿐이라 **갭 락끼리는 충돌하지 않는다.** 두 트랜잭션이 같은 빈 구간을 `FOR UPDATE`로 읽으면 둘 다 통과한다. 갭 락은 상대의 INSERT를 막으므로, 이어서 둘 다 그 구간에 INSERT하면 서로 기다리는 교착 상태가 생길 수 있다.

<br>

<a id="lock-serialization-cost"></a>

### 4-4. 락 기반 직렬화의 비용

배타 락을 커밋까지 쥐는 것이 Strict 2PL의 규칙이다(unit13 참고). InnoDB의 SERIALIZABLE은 (autocommit이 꺼져 있을 때) 읽기에도 공유 락을 걸고 범위 조건은 갭까지 잠근다. 반면 InnoDB의 READ COMMITTED는 수정한 행의 X 락을 끝까지 쥐어도 Phantom이 생길 수 있다.

이 방식에서는 **락을 쥐는 시간이 트랜잭션 길이와 같아진다.** 겹치는 행이 많고 트랜잭션이 길수록 대기가 쌓여 처리량이 떨어지고, 서로 다른 순서로 락을 걸면 교착 상태도 생긴다. 배타 락을 일찍 풀면 아직 커밋되지 않은 값을 남이 읽는 Dirty Read와 연쇄 롤백이 생기므로, 대부분의 DBMS는 커밋까지 쥔다.

<br>

<a id="pessimistic-vs-optimistic"></a>

### 4-5. 비관적 락 vs 낙관적 락

| **구분** | **비관적(Pessimistic)** | **낙관적(Optimistic)** |
| --- | --- | --- |
| **가정** | 충돌이 잦다 | 충돌이 드물다 |
| **방법** | 읽을 때 `FOR UPDATE`로 X 락 획득 | 락 없이 읽고 갱신 때 **버전을 비교** |
| **충돌 시** | 먼저 쥔 쪽이 끝날 때까지 대기 | 갱신된 행이 0개 → 재시도 |
| **대가** | 대기, 교착 상태 | 충돌이 잦으면 재시도 폭증 |

충돌이 잦은데 낙관적으로 가면 실패한 작업을 버리고 다시 하는 낭비가 커서, 처음부터 줄을 세우는 비관적 쪽이 싸다. 충돌이 드문데 비관적으로 가면 필요 없는 락 대기만 치른다.

```sql
-- 낙관적 락: 읽을 때 version = 7을 함께 읽어 둔다
UPDATE products
SET    stock = stock - 1, version = version + 1
WHERE  id = 1 AND version = 7;  -- 영향 행이 0이면 그 사이 누가 바꿨다 → 재시도
```

비교와 갱신이 **한 문장 안에서 원자적으로** 일어나므로 안전하다. 재시도는 트랜잭션을 끝내고 **새 트랜잭션에서 다시 읽는 것부터** 한다. REPEATABLE READ에서는 같은 트랜잭션에서 다시 SELECT해도 옛 version이 나오기 때문이다.

InnoDB와 PostgreSQL READ COMMITTED에서 `stock = stock - 1`은 최신 행에서 계산되어 `WHERE version`이 없어도 차감이 사라지지 않는다. Lost Update는 앱이 읽은 값으로 계산한 결과(`SET stock = 0` 등)를 버전 조건 없이 쓸 때 생길 수 있다.

<br>

<a id="mvcc"></a>

### 5. MVCC (다중 버전 동시성 제어)

**MVCC(Multi-Version Concurrency Control)**는 데이터를 바꿀 때 이전 버전을 보관하고, 읽는 트랜잭션에게는 **자기 스냅샷 시점에 맞는 버전**을 보여 주는 기법이다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/database/unit17/mvcc-version-chain.png" alt="TX45의 읽기는 미커밋 TX52가 만든 현재 행 x=200을 건너뛰고 undo의 커밋된 이전 버전 x=100을 읽는다" width="100%">

- **InnoDB**: UPDATE는 행을 그 자리에서 바꾸고, 바뀌기 전 내용을 undo 로그에 남긴다. 행에는 마지막 변경 트랜잭션 ID(`DB_TRX_ID`)와 undo 레코드를 가리키는 포인터(`DB_ROLL_PTR`)가 붙어 있어 버전 체인이 된다
- **읽기**: 그림의 TX45는 최신 행(TX52)이 자기 스냅샷 시점에 **커밋되지 않았으므로** 건너뛰고 undo에서 x=100을 만든다. 기준은 ID 크기가 아니라 스냅샷 시점의 커밋 여부다. 이때 락을 걸지도, 상대의 락을 기다리지도 않는다
- **PostgreSQL**: UPDATE·DELETE를 해도 옛 버전 행 자체를 테이블에 남겨 두고(버전 정보 xmin/xmax로 구분), 나중에 VACUUM이 치운다

> ⚠️ MVCC는 이전 버전을 스냅샷이 필요로 하는 동안 보관한다. 오래 열린 트랜잭션은 **읽기 전용이어도** undo를 정리하지 못하게 막아 undo 영역을 키운다. InnoDB 문서도 읽기만 하는 트랜잭션까지 주기적으로 커밋하라고 권한다.

MVCC가 없애는 것은 **읽기와 쓰기의 충돌**이다. 같은 행을 쓰는 두 트랜잭션은 여전히 X 락으로 순서를 정하고, 아래의 Write Skew처럼 스냅샷끼리는 충돌을 모르는 문제도 남는다.

<br>

<a id="write-skew"></a>

### 6. Write Skew — 스냅샷 격리의 빈틈

**Write Skew**는 두 트랜잭션이 같은 데이터를 **읽고**, 서로 **다른 행을 수정**해서 각자는 규칙을 지켰는데 합치면 규칙이 깨지는 현상이다. 규칙이 "당직 의사는 1명 이상"일 때 의사 2명이 동시에 당직을 해제하는 경우가 전형적이다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/database/unit17/write-skew.png" alt="두 트랜잭션이 당직 2명을 각자 확인한 뒤 서로 다른 의사를 해제하고 커밋해 당직이 0명이 된다" width="100%">

둘 다 자기 스냅샷에서는 2명이므로 해제해도 1명이 남는다고 판단한다. 수정한 행이 서로 달라 X 락도 충돌하지 않고, 같은 행을 건드리지 않았으니 "동시에 같은 행을 갱신했다"는 검사에도 걸리지 않는다. PostgreSQL 문서도 REPEATABLE READ에서 비즈니스 규칙을 지키려면 명시적 락이 필요하다고 경고한다.

| **방지책** | **막는 원리** | **한계** |
| --- | --- | --- |
| **SELECT ... FOR UPDATE** | 조건에 맞는 행 전체에 X 락 → 상대의 같은 읽기가 대기하고, 풀리면 최신 값(1명)을 본다 | 잠글 **행이 있어야** 한다. 없는 행의 삽입을 막으려면 갭 락(InnoDB RR)이 필요하다(단, 갭 락끼리는 안 막는다, 4-3). PostgreSQL RR에서는 대기 뒤 직렬화 오류로 중단된다 |
| **SERIALIZABLE** | InnoDB는 (autocommit이 꺼진 트랜잭션에서) 읽기에 공유 락을 걸어 서로의 UPDATE를 막으므로 **교착 상태**가 날 수 있고, 그러면 한쪽이 롤백된다. PostgreSQL은 읽기 의존성을 추적해 위험한 순환이 생기면 한쪽을 중단한다 | 충돌하면 한쪽이 **실패**하므로 재시도가 필수다. 처리량도 낮아진다 |
| **DB 제약 조건** | UNIQUE·EXCLUDE·외래 키로 규칙을 DB가 직접 검사한다 | 여러 행을 보는 규칙은 CHECK로 못 쓴다. "당직 1명 이상"은 표현이 안 된다 |

PostgreSQL의 SERIALIZABLE(SSI)은 REPEATABLE READ와 똑같이 읽으면서 읽기 의존성만 기록하다가, 직렬 실행과 어긋날 조합이 생기면 한쪽을 중단한다. 이 감시용 락은 대기·교착 상태를 일으키지 않아 REPEATABLE READ보다 대기가 늘지 않는다(같은 행 쓰기는 여전히 기다릴 수 있다). 대신 중단된 트랜잭션은 **전체를 처음부터 재시도**해야 하므로 애플리케이션에 재시도 루프가 있어야 한다. 제약 조건이 맞는 경우는 "같은 회의실·같은 시간 중복 예약"처럼 UNIQUE(PostgreSQL은 시간 겹침까지 EXCLUDE)로 쓸 수 있는 규칙이다.

<br>

<a id="deadlock"></a>

### 7. 교착 상태(Deadlock)

두 트랜잭션이 **서로가 쥔 락을 기다리며 무한 대기**하는 상태다. 그림에서 ③은 B가 쥔 계좌 2를, ④는 A가 쥔 계좌 1을 기다려 어느 쪽도 진행하지 못한다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/database/unit17/deadlock-order.png" alt="트랜잭션 A는 계좌 1, B는 계좌 2를 잠근 뒤 서로 상대의 계좌를 갱신하려다 둘 다 대기한다" width="100%">

발생 조건 4가지(상호 배제·점유 대기·비선점·순환 대기)는 operating-system unit09를 참고한다. DB에서는 DBMS가 대기 관계의 순환을 **감지**해 한쪽을 롤백하고, **락 타임아웃**(8절)은 일정 시간 뒤 대기를 끊는 보조 수단이다. 개발자는 **같은 순서로 락을 걸고 트랜잭션을 짧게** 유지해 예방한다. InnoDB의 희생자 처리와 재실행은 unit13을 참고한다.

<br>

<a id="lock-contention"></a>

### 8. 락 경합 줄이기와 타임아웃 대응

경합 완화의 방향은 락을 일찍 푸는 것이 아니라 **쥐는 양과 시간을 줄이는 것**이다. 읽기는 MVCC로 락에서 빼고(5절), 나머지는 아래처럼 설계한다.

| **설계** | **이유** |
| --- | --- |
| 조건 컬럼에 인덱스를 둔다 | 훑은 레코드마다 락이 걸리므로 범위를 좁힌다 |
| 잠금 읽기·범위 조건을 꼭 필요한 곳에만 쓴다 | 넥스트 키 락이 갭까지 막는다 |
| 트랜잭션을 짧게 두고 외부 호출은 밖에서 한다 | 락은 커밋까지 유지되므로 쥐는 시간이 곧 대기 시간이다 |
| 자주 갱신되는 행은 트랜잭션 끝쪽에서 건드린다 | 그 행의 락을 쥐는 시간이 줄어든다 |
| 여러 행·테이블은 항상 같은 순서로 접근한다 | 대기가 순환하지 않는다 |

락 타임아웃은 일정 시간 대기한 뒤 포기해 대기를 끊는 방식이다. 타임아웃 값만 늘리면 대기만 길어지므로, 먼저 누가 락을 쥐고 있는지(오래 열린 트랜잭션, 인덱스 없는 UPDATE) 원인을 찾는다.

InnoDB는 교착 상태면 트랜잭션 전체를 되돌리지만, 타임아웃이면 기본 설정에서 **기다리던 문장만** 되돌려 앞선 변경과 락이 남는다. 그래서 타임아웃으로 실패한 작업은 재시도하되, 일관성이 의심되면 ROLLBACK 후 처음부터 다시 실행하고 재실행해도 결과가 같도록 설계한다.

<br>

<a id="misconceptions"></a>

### 9. 자주 하는 오해

| **오해** | **실제** |
| --- | --- |
| MVCC를 쓰면 락이 전혀 없다 | **일반 읽기**만 락이 없다. 쓰기는 X 락을 잡고, 같은 행의 동시 갱신은 대기한다 |
| 낙관적 락은 락을 안 쓰니 충돌이 없다 | 충돌을 **나중에 발견**할 뿐이다. 갱신 문장은 행 락을 잡고, 영향 행 수를 확인해 재시도해야 안전하다 |
| REPEATABLE READ면 Phantom이 없다 | 표준은 허용한다. InnoDB는 스냅샷 읽기와 넥스트 키 락으로 막지만, 스냅샷 뒤의 잠금 읽기·UPDATE·DELETE에는 새 행이 걸릴 수 있다 |
| 격리 수준만 올리면 정합성 문제가 끝난다 | 스냅샷 기반 REPEATABLE READ에서도 Write Skew가 남고, SERIALIZABLE은 재시도 처리가 필요하다 |
