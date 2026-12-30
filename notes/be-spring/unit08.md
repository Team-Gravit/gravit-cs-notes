## JPA 쓰기와 식별자 전략

JPA의 쓰기 작업은 영속성 컨텍스트를 거치는 것(persist·remove·변경 감지)과 **컨텍스트를 우회해 DB에 직접 실행하는 것**(벌크 연산)이 섞여 있어, 둘 사이의 불일치를 모르면 갱신한 값이 조회에 반영되지 않는 버그가 생긴다. 여기에 **식별자 생성 전략**은 INSERT 시점과 배치 성능, `equals/hashCode` 설계를 좌우하고, **영속성 전이(Cascade)**는 부모-자식 생명주기와 삭제 순서를 결정한다. 이 흐름을 한 번에 정리한다.

<br>

### 1. save()의 실제 동작 — persist인가 merge인가

Spring Data JPA의 `SimpleJpaRepository.save()`는 엔티티가 **새 것인지(isNew)** 판단해 `persist()` 또는 `merge()`를 호출한다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-spring/unit08/save-isnew-branch.png" width="100%">

isNew는 위에서부터 차례로 검사한다. 앞 조건이 해당하면 뒤는 보지 않는다.

| **순서** | **검사**                                      | **새 엔티티가 되는 조건**                 |
| -------- | --------------------------------------------- | ----------------------------------------- |
| 1        | `Persistable<ID>` 구현                         | `isNew()` 반환값이 `true` (개발자가 지정)  |
| 2        | `@Version` 필드가 **래퍼 타입**                | 값이 `null`                                |
| 3        | `@Id` 필드                                    | 참조형이면 `null`, 기본형(`long`)이면 `0`  |

- 기본형 `@Version`(`long version`)은 첫 버전이 `0`이라서 새 것 판단에 쓰이지 않는다. 이 경우 `@Id`로 넘어간다
- 래퍼 타입 `@Version` 없이 **ID를 직접 할당**하면(UUID·문자열·주문번호) `@Id`가 항상 non-null이라 새 엔티티도 merge 경로로 간다. merge는 영속성 컨텍스트에 없으면 DB에서 조회하므로 INSERT 한 건에 **SELECT가 추가될 수 있다**

```java
// 해결: Persistable로 새 엔티티 여부를 직접 알려 준다
@Entity
public class Coupon implements Persistable<String> {
    @Id private String code;
    @CreatedDate private LocalDateTime createdAt;

    @Override
    public boolean isNew() { return createdAt == null; }   // 저장 전이면 persist로 유도
}
```

- `merge()`의 반환값이 영속 객체이고 인자 객체는 준영속으로 남는다는 점, 그리고 `null` 필드까지 덮어쓴다는 점은 unit06 참고

<br>

### 2. 벌크 연산과 영속성 컨텍스트 불일치

JPQL의 `update`/`delete`는 **영속성 컨텍스트를 거치지 않고 DB에 바로 실행**된다. 따라서 1차 캐시에 이미 올라온 엔티티는 벌크 연산 결과를 모른다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-spring/unit08/bulk-stale-cache.png" width="100%">

③에서 `findById(1)`을 다시 호출해도 1차 캐시에 있으므로 SELECT가 나가지 않는다. 낡은 값을 막으려면 벌크 직후 컨텍스트를 비워야 한다.

```java
// 옵션 없는 @Modifying은 컨텍스트를 그대로 둔다. flush + clear로 DB와 맞춘다
@Modifying(flushAutomatically = true, clearAutomatically = true)
@Query("update Member m set m.age = m.age + 1 where m.age < :age")
int bulkAgePlus(@Param("age") int age);
```

| **옵션**                       | **시점**  | **막는 문제**                                                        |
| ------------------------------ | --------- | -------------------------------------------------------------------- |
| `flushAutomatically = true`    | 벌크 전   | 아직 DB에 안 나간 변경이 벌크 연산과 엇갈리거나 덮이는 것             |
| `clearAutomatically = true`    | 벌크 후   | 1차 캐시의 낡은 엔티티. 이후 조회는 DB에서 새로 읽음                  |

- `clear()`는 관리 중인 엔티티를 모두 준영속으로 만든다. 그 전에 조회해 둔 엔티티 변수를 수정해도 DB에 반영되지 않는다
- 벌크 연산은 **엔티티 생명주기 콜백·`@Version` 증가·Cascade가 적용되지 않으므로**, 이런 부가 동작이 필요하면 엔티티를 조회해 변경 감지로 처리해야 한다

<br>

### 3. 식별자 생성 전략

| **전략**       | **ID가 정해지는 시점 · INSERT 시점**                                  | **배치 INSERT · 비고**                                  |
| -------------- | --------------------------------------------------------------------- | ------------------------------------------------------- |
| **IDENTITY**   | DB가 INSERT 때 부여(AUTO_INCREMENT). **persist() 즉시 INSERT**        | **불가**. INSERT를 해야 ID를 알 수 있다. MySQL의 AUTO_INCREMENT가 이 전략에 대응한다 |
| **SEQUENCE**   | persist 때 시퀀스에서 ID를 받음. INSERT는 flush 시 (쓰기 지연 유지)    | **가능**. PostgreSQL·Oracle·H2 등 시퀀스 지원 DB에서 쓰며, `allocationSize`로 DB 왕복 감소 |
| **TABLE**      | 키 전용 테이블로 시퀀스를 흉내. INSERT는 flush 시                      | 가능. 시퀀스 없는 DB에서도 되지만 **락 경합으로 느림**   |
| **UUID**       | 애플리케이션이 UUID 생성. `GenerationType.UUID`는 **persist 때**, 생성자에서 직접 할당하면 **객체 생성 시점**. INSERT는 flush 시 | 가능. 분산 환경에 유리, 인덱스 크기·정렬에는 불리. JPA 3.1의 `GenerationType.UUID`는 Hibernate 6.2부터 지원 |
| **AUTO**       | 공급자(Hibernate)가 고름. ID 타입이 `UUID`면 UUID 생성, 숫자 타입(`Long`·`Integer`)이면 시퀀스 지원 DB에서 SEQUENCE, 시퀀스 미지원 DB에서는 시퀀스를 흉내 낸 테이블 사용 | 선택된 전략에 따름 |

- `@SequenceGenerator(allocationSize = 50)`처럼 ID 범위를 한 번에 받아 메모리에서 배분하면 DB 왕복이 준다. `allocationSize`(기본 50)는 **DB 시퀀스의 `INCREMENT BY`와 일치**해야 한다. 다르면 ID 충돌이나 큰 공백이 생긴다
- **IDENTITY는 쓰기 지연이 깨진다**: ID를 얻으려면 INSERT를 바로 실행해야 해서 Hibernate가 INSERT를 JDBC 배치로 묶을 수 없다. 영속성 컨텍스트는 ID를 키로 엔티티를 관리하므로 persist 시점에 ID가 필요하기 때문이다. 대량 INSERT가 필요하면 JDBC `batchUpdate`나 UUID·직접 채번을 검토한다

> 💡 "IDENTITY와 SEQUENCE의 차이"는 **"ID를 아는 시점이 달라 INSERT 시점이 다르고, 그래서 배치 INSERT 가능 여부가 갈린다"**로 답한다.

**UUID를 PK로 쓸 때의 비용**

- InnoDB 같은 DB는 PK 순서로 행을 저장하는 클러스터드 인덱스를 쓴다(database unit14 참고). 랜덤 UUID는 삽입 위치가 흩어져 **페이지 분할과 단편화**가 잦고, 인덱스 캐시 적중률도 떨어진다
- 36자 문자열로 저장하면 16바이트짜리 값을 36바이트 이상 쓰므로 PK와 모든 보조 인덱스가 커진다. 해결: `BINARY(16)`으로 저장
- 시간 순서가 앞에 오는 UUID를 쓰면 삽입 위치가 뒤쪽으로 모여 순차 PK와 비슷해진다

<br>

### 4. equals/hashCode와 식별자

식별자 전략은 엔티티의 `equals/hashCode` 설계에도 영향을 준다. `@GeneratedValue`로 ID를 받는 전략(IDENTITY·SEQUENCE·TABLE·UUID)에서는 `persist()` 전까지 ID가 `null`이라, ID 기반 `hashCode`가 저장 전후로 바뀌고 `null` ID끼리 `equals`가 `true`가 되는 문제가 생긴다. 생성자에서 UUID를 직접 할당해 생성 시점에 ID가 정해지면 이 문제가 없다. 비교 코드는 `getClass()` 대신 `instanceof`와 getter를 쓴다. 지연 로딩 프록시가 엔티티의 서브클래스이고 필드가 비어 있기 때문이다. 계약과 비교 필드 선택은 lang-java unit03, 프록시는 unit07 참고.

<br>

### 5. 배치 INSERT/UPDATE 설정

```yaml
spring:
  jpa:
    properties:
      hibernate:
        jdbc.batch_size: 100          # JDBC 배치 크기
        order_inserts: true           # 같은 테이블 INSERT를 모아 배치 효율 향상
        order_updates: true
  datasource:
    url: jdbc:mysql://localhost:3306/app?rewriteBatchedStatements=true   # MySQL: 여러 INSERT를 다중 VALUES로 재작성
```

- flush 시 쓰기 지연 저장소의 SQL을 JDBC `addBatch()`로 묶어 전송한다 (unit06 참고). MySQL은 `rewriteBatchedStatements=true`가 없으면 한 건씩 전송한다
- 대량 삽입 루프에서는 `batch_size` 단위로 `flush()` + `clear()`로 1차 캐시를 비운다

<br>

### 6. 영속성 전이(Cascade)와 고아 객체 제거

**Cascade**는 부모 엔티티에 대한 영속성 작업(persist·remove 등)을 **연관된 자식에게 전파**하는 기능이다.

| **옵션**                | **전파되는 작업**                       | **설명**                                                |
| ----------------------- | --------------------------------------- | ------------------------------------------------------- |
| **PERSIST·REMOVE·MERGE** | `persist()`·`remove()`·`merge()`       | 부모에 한 작업을 자식에게도 그대로 수행                  |
| **REFRESH / DETACH**    | `refresh()` / `detach()`                | 상태 동기화·분리 전파                                    |
| **ALL**                 | 위 전부                                 | 부모가 자식의 생명주기를 **완전히 소유**할 때만 사용     |
| **orphanRemoval=true**  | 컬렉션에서 **제거된 자식**을 DELETE      | Cascade와 별개 옵션. `REMOVE`는 부모 삭제 시에만, orphanRemoval은 부모 삭제 시와 **참조가 끊길 때** 모두 |

```java
@Entity
public class Order {
    @OneToMany(mappedBy = "order", cascade = CascadeType.ALL, orphanRemoval = true)
    private List<OrderItem> orderItems = new ArrayList<>();

    public void removeItem(OrderItem item) {
        orderItems.remove(item);       // orphanRemoval → flush 시 DELETE order_item
    }
}

// 부모만 save()해도 자식까지 INSERT (cascade PERSIST)
orderRepository.save(order);
```

**적용 기준**

- 자식이 **부모 없이는 의미가 없고**(주문-주문상품), **다른 엔티티가 자식을 참조하지 않을 때**만 `ALL + orphanRemoval`을 사용한다. 이 조합은 사실상 부모가 자식의 리포지토리 역할을 한다 (DDD의 애그리거트 개념)
- 자식이 여러 부모에서 공유되거나(회원-주문의 회원 쪽) 독립적인 생명주기를 가지면 Cascade를 쓰지 않는다

> ⚠️ Cascade는 **연관관계 주인과 무관**하다. `mappedBy` 쪽(비주인)에 걸어도 전파는 동작하지만, 자식의 FK(`item.setOrder(this)`)를 세팅하지 않으면 FK가 `null`인 채 INSERT된다. 양방향 편의 메서드로 양쪽을 모두 연결해야 한다 (unit07 참고).

<br>

### 7. 삭제 — remove()의 시점과 FK 순서

`em.remove(entity)`는 영속 엔티티를 **삭제(removed) 상태**로 바꿀 뿐 DELETE를 바로 보내지 않는다. DELETE는 INSERT·UPDATE처럼 쓰기 지연 저장소에 쌓였다가 **flush·커밋 시점**에 나간다(unit06 참고). 준영속 엔티티는 `remove()`할 수 없어서, Spring Data의 `delete(entity)`가 먼저 `merge`로 영속 상태로 만든 뒤 `remove`한다.

같은 flush 안에서 SQL은 INSERT → UPDATE → DELETE 순으로 나간다. 그래서 같은 unique 값을 가진 행을 지우고 새로 넣으면, 코드 순서와 달리 INSERT가 먼저 나가 unique 위반이 날 수 있다. 이때는 `remove()` 뒤에 `flush()`를 직접 호출한다.

**연관관계가 있을 때**: FK 제약 때문에 **자식 행이 부모보다 먼저 지워져야** 한다.

| **상황**                                   | **결과**                                                           |
| ------------------------------------------ | ------------------------------------------------------------------ |
| 자식이 남은 채 부모만 `remove()`           | flush 때 FK 제약 위반 예외                                          |
| `cascade = REMOVE`                         | 자식 DELETE가 먼저, 부모 DELETE가 나중에 나감                       |
| 컬렉션에서 자식 제거 + `orphanRemoval`     | 그 자식만 DELETE                                                    |
| DB의 `ON DELETE CASCADE`에 맡김            | JPA는 모르므로 1차 캐시에 삭제된 자식이 남음 (§2와 같은 불일치)      |

`CascadeType.REMOVE`·`orphanRemoval`은 자식을 조회한 뒤 **한 건씩 DELETE**하므로 대량 삭제 시 성능에 주의한다.

| **메서드**               | **동작**                                          | **엔티티 없을 때**                                     |
| ------------------------ | ------------------------------------------------- | ------------------------------------------------------ |
| **delete(entity)**       | 준영속이면 merge 후 `remove()`                    | 아무 일도 하지 않음                                    |
| **deleteById(id)**       | `findById` 후 있으면 `delete()` → **SELECT + DELETE** | Spring Data 3.0부터 **조용히 무시** (2.x는 `EmptyResultDataAccessException`) |
| **deleteAll()**          | 전체 조회 후 하나씩 `remove()` (Cascade 동작)     | -                                                      |
| **deleteAllInBatch()**   | `delete from 엔티티명 x` 한 번. Cascade·1차 캐시 갱신 없음 → 자식 정리는 직접 | -                  |
| **@Modifying delete**    | JPQL 벌크 삭제, `clearAutomatically` 권장          | 삭제 건수 반환                                          |

<br>

### 8. 면접·실무 체크포인트

- `save()`는 **isNew**로 persist/merge를 고르고, 버전 필드 없이 ID를 직접 할당하면 merge 경로로 가서 SELECT가 추가될 수 있다 (`Persistable`로 해결)
- 벌크 연산은 **컨텍스트를 우회**하므로 `clearAutomatically`(필요 시 `flushAutomatically`)로 1차 캐시를 맞춘다
- **IDENTITY는 persist 즉시 INSERT**라 배치 불가, **SEQUENCE는 allocationSize**로 왕복을 줄이고 배치가 가능하다
- `@GeneratedValue` ID는 persist 전 `null`이라 ID 기반 `hashCode`가 흔들린다. 비즈니스 키나 생성자에서 할당한 UUID는 생성 시점에 정해진다
- `remove()`는 삭제 상태로 바꾸고 DELETE는 flush 때 나간다. 자식이 먼저 지워져야 한다
- 영속성 컨텍스트는 unit06, 조회 성능은 unit07 참고
