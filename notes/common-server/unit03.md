## 동시성 제어와 락

여러 요청이 **같은 데이터를 동시에 바꾸려 할 때** 순서를 세우거나 충돌을 걸러내는 것이 **동시성 제어(Concurrency Control)**다. 재고·좌석·포인트처럼 **정확히 하나만 성공해야 하는** 갱신은 DB의 기본 격리 수준(unit01)만으로는 지켜지지 않아 별도의 제어가 필요하다. DB 동작은 MySQL(InnoDB)과 PostgreSQL 기준이다.

| **데이터가 있는 곳** | **수단** | **절** |
| --- | --- | --- |
| **DB 한 대** | 원자적 UPDATE, 비관적 락, 낙관적 락 | 2~6 |
| **서버 한 대의 메모리** | CAS, 뮤텍스, 세마포어 | 7 |
| **여러 서버·여러 DB** | 분산 락 | unit04 |

<br>

### 1. 문제 상황 — 재고 차감 시나리오

재고 1개가 남은 상품을 두 사용자가 동시에 주문한다.

```java
// 안티패턴: 읽기 → 검증 → 쓰기 (Check-Then-Act)
@Transactional
public void order(Long productId) {
    Product p = productRepository.findById(productId).orElseThrow();
    if (p.getStock() < 1) throw new SoldOutException();
    p.setStock(p.getStock() - 1);   // 두 요청 모두 0을 저장
}
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-server/unit03/oversell.png" width="100%">

두 번 팔았는데 재고는 1만 줄어드는 **갱신 손실(Lost Update)**이고, 결과는 **초과 판매**다. 트랜잭션으로 묶어도 MySQL과 PostgreSQL의 기본 격리 수준에서는 막히지 않으며, SERIALIZABLE로 올리면 막는 대신 대기·롤백과 재시도 비용이 따른다(unit01 참고).

> 💡 보통은 격리 수준을 기본값으로 두고, 문제가 되는 갱신만 **읽기와 쓰기 사이를 원자적으로 묶는** 아래 방법으로 보호한다.

<br>

### 2. 가장 단순한 해법 — 원자적 UPDATE

조건 검사와 갱신을 **한 문장**에 넣어, DB가 **현재 값을 기준으로** 처리하게 한다.

```sql
UPDATE product
SET    stock = stock - 1
WHERE  id = 1 AND stock >= 1;  -- 갱신 행 수 0이면 재고 부족
```

- 락을 직접 걸지 않아도 한 요청만 성공함. UPDATE가 행의 배타 락을 자동으로 잡아, 두 번째 요청은 기다렸다가 **갱신된 값(0)**으로 조건을 평가해 실패함
- **읽어서 계산하는 로직이 없을 때** 가장 빠르고 간단한 선택
- 주문 생성·이력 기록을 같은 트랜잭션에 넣으면 실패 시 함께 롤백됨

<br>

### 3. 비관적 락 (Pessimistic Lock)

**"충돌이 자주 난다"**고 가정하고, **읽는 시점에 락을 건다.** 대표적인 `SELECT ... FOR UPDATE`는 읽은 행에 **배타 락(X-Lock)**을 건다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-server/unit03/pessimistic-lock.png" width="100%">

```java
// JPA: 조회할 때 SELECT ... FOR UPDATE 실행
@Lock(LockModeType.PESSIMISTIC_WRITE)
@Query("SELECT p FROM Product p WHERE p.id = :id")
Optional<Product> findByIdForUpdate(@Param("id") Long id);
```

- **장점**: 충돌을 미리 막으므로 충돌에 따른 재시도 로직이 필요 없음
- **단점**: 같은 행의 요청은 줄을 서므로 락을 오래 쥘수록(외부 API 호출 등) 처리량이 떨어짐
- **범위**: MySQL은 스캔한 인덱스 범위를 잠그므로, 알맞은 인덱스가 없으면 무관한 행까지 대기함 (unit02)

**락 대기 타임아웃**을 두지 않거나 길게 잡으면 기다리는 요청이 스레드와 커넥션을 쥔 채 쌓여 커넥션 풀 고갈로 번질 수 있다(unit10 참고).

> ⚠️ `FOR UPDATE`는 **트랜잭션 안에서만** 의미가 있다. 자동 커밋 상태에서는 문장이 끝나는 순간 락이 풀린다.

<br>

### 4. 낙관적 락 (Optimistic Lock)

**"충돌은 드물다"**고 가정하고, 읽을 때는 락을 걸지 않는다. 대신 **버전(version) 컬럼**을 두고, 갱신할 때 읽은 버전 그대로인지 확인해 충돌을 **감지**한다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-server/unit03/optimistic-lock.png" width="100%">

```sql
UPDATE product
SET    stock = 0, version = version + 1
WHERE  id = 1 AND version = 7;  -- 0행이면 누가 먼저 바꿈
```

JPA는 `@Version` 필드가 있으면 이 조건을 자동으로 붙이고, 0행이면 예외를 던진다. 재시도는 **새 트랜잭션에서 다시 읽어야** 하므로 트랜잭션 바깥에 둔다.

```java
// Product 엔티티에는 @Version private Long version;
@Retryable(
    retryFor = ObjectOptimisticLockingFailureException.class,
    maxAttempts = 3)
public void orderWithRetry(Long productId) {
    orderService.order(productId); // 별도 빈의 @Transactional
}
```

- **장점**: 락 대기가 없어 충돌이 드문 환경에서 처리량이 높음
- **단점**: 재시도는 애플리케이션 책임이며, 충돌이 잦으면 재시도가 폭증해 비관적 락보다 느려짐
- **다른 용도**: 게시글 수정에서 남의 저장을 덮어쓰지 않고 사용자에게 충돌을 알림

> ⚠️ 재시도에는 **횟수·간격 제한**을 둔다. 선착순 이벤트처럼 한 행에 수천 요청이 몰리면 대부분 실패하므로 낙관적 락이 맞지 않는다.

<br>

### 5. 낙관적 락 vs 비관적 락 선택 기준

| **기준** | **비관적 락** | **낙관적 락** |
| --- | --- | --- |
| **전제** | 충돌이 **잦다** | 충돌이 **드물다** |
| **충돌 처리** | 읽을 때 **예방** (대기) | 쓸 때 **감지** (실패) |
| **충돌 재시도** | 불필요 | **필요** |
| **충돌이 적을 때** | 락 대기로 처리량 낮음 | 처리량 높음 |
| **충돌이 많을 때** | 순차 처리로 예측 가능 | 재시도 폭증으로 급락 |
| **데드락 위험** | 있음 (여러 행을 잠글 때) | 거의 없음 |
| **DB 자원** | 락·커넥션을 오래 점유 | 점유 시간 짧음 |
| **적합한 예** | 재고, 선착순 쿠폰, 계좌 이체 | 게시글·프로필 수정, 설정 변경, 읽기 위주 데이터 |

**판단 순서**

1. 읽어서 계산할 필요가 없다 → **원자적 UPDATE**
2. 한 행에 요청이 몰리고 순서대로 처리해야 한다 → **비관적 락** (짧은 트랜잭션, 락 타임아웃)
3. 충돌이 드물고 "다시 시도" 안내가 허용된다 → **낙관적 락**
4. 여러 서버·여러 DB에 걸친 자원이다 → **분산 락** (unit04)

<br>

### 6. 데드락 (Deadlock)

두 트랜잭션이 **서로가 가진 락을 기다리며 멈추는** 상태다. 한 트랜잭션에서 여러 행을 서로 다른 순서로 잠글 때 생긴다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-server/unit03/deadlock-rows.png" width="100%">

DBMS는 대기 그래프에서 순환을 감지하면 한쪽을 롤백하고 오류(MySQL은 `Deadlock found when trying to get lock`)를 반환한다. 애플리케이션은 이 오류를 잡아 **재시도**해야 한다.

| **예방 방법** | **설명** |
| --- | --- |
| **접근 순서 통일** | 항상 같은 순서(예: PK 오름차순)로 잠가 순환을 없앰 |
| **한 번에 잠그기** | `WHERE id IN (...) ORDER BY id FOR UPDATE` |
| **트랜잭션 짧게** | 락이 겹칠 확률을 낮춤. 외부 호출은 트랜잭션 밖으로 |
| **락 범위 축소** | 인덱스를 태워 필요한 행만 잠금 (unit02) |
| **락 타임아웃** | 긴 대기를 끊어 장애 전파를 막음 |

```java
// 요청에 담긴 순서가 아니라 PK 오름차순으로 잠금
requestedIds.stream()
    .sorted()
    .forEach(productRepository::findByIdForUpdate);
```

> 💡 데드락 로그(MySQL은 `SHOW ENGINE INNODB STATUS`)에서 **어떤 쿼리들이 어떤 순서로 충돌했는지** 확인해 접근 순서를 고치는 것이 근본 대책이다.

<br>

### 7. 서버 메모리 안의 동시성

서버의 변수도 같은 문제를 겪는다. `count++`는 **읽기 → 1 더하기 → 쓰기**의 세 단계라서 두 스레드가 동시에 실행하면 증가 한 번이 사라질 수 있어, **원자적 연산(Atomic Operation)**을 쓰거나 락으로 보호해야 한다(lang-java unit08 참고).

<br>

### 7-1. CAS — 락 없이 원자적으로

**CAS(Compare-And-Swap)**는 현재 값이 내가 읽은 값과 같을 때만 새 값으로 바꾸는 원자적 연산이며, Java의 `AtomicInteger`가 이를 사용한다(lang-java unit09 참고). 충돌하면 락은 풀릴 때까지 대기하지만 CAS는 실패를 돌려받고 다시 시도하며, 여러 변수를 묶을 수 있는 락과 달리 변수 하나만 보호한다.

많은 스레드가 한 변수에 몰리면 재시도(spin)가 폭증해 CPU를 낭비하므로, 재시도 사이에 잠깐 쉬거나(백오프) `LongAdder`로 경합을 분산한다. `LongAdder`의 합계는 정확한 순간값이 아니어서 **재고 한도 검사에는 맞지 않는다.**

<br>

### 7-2. 뮤텍스와 세마포어

**뮤텍스**는 한 번에 하나만(예: 만료된 토큰을 한 스레드만 갱신), **세마포어**는 허가(permit) 수만큼(예: 외부 API 동시 호출을 10개로 제한) 통과시킨다(operating-system unit08 참고).

뮤텍스는 획득한 스레드만 해제할 수 있지만 세마포어는 소유자가 없어, 허가가 1개여도 획득하지 않은 스레드의 반납을 막지 못한다. 허가를 기다리는 스레드가 쌓이지 않도록 타임아웃을 두는 방법은 unit10을 참고한다.

<br>

### 8. 애플리케이션 락의 한계

`synchronized`나 `ReentrantLock`으로 재고 차감을 감싸도 두 가지 틈이 남는다.

**① 커밋보다 락이 먼저 풀린다.** `@Transactional` 메서드에 `synchronized`를 붙이면, 커밋은 메서드가 끝난 뒤 프록시가 하기 때문이다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-server/unit03/unlock-before-commit.png" width="100%">

**② 서버가 2대 이상이면 서로의 락을 모른다.** 언어 수준의 락은 **한 프로세스 안에서만** 유효해, 스케일 아웃(unit10)하는 순간 깨진다.

따라서 정합성의 최종 방어선은 **DB의 원자적 UPDATE나 락**에 두고, 애플리케이션 락은 DB 부하를 줄이는 보조 수단으로 쓴다. 여러 서버가 공유하는 락이 필요하면 **분산 락(unit04)**을 검토한다.
