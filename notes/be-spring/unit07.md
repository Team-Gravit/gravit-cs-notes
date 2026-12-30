## 연관관계와 N+1

JPA는 객체의 참조(`order.getMember()`)를 SQL 조인으로 번역해 주지만, **언제 연관 데이터를 가져올지**(로딩 전략)를 잘못 설정하면 목록 하나를 조회하는 데 수백 개의 쿼리가 나가는 **N+1 문제**가 생긴다. 연관관계의 방향과 지연·즉시 로딩의 동작을 이해하고, fetch join·EntityGraph·batch size와 컬렉션 페이징 함정까지 알아야 JPA 성능 문제를 진단하고 고칠 수 있다.

<br>

### 1. 연관관계 매핑과 기본 로딩 전략

| **애노테이션** | **기본 FetchType** | **비고**                                        |
| -------------- | ------------------ | ----------------------------------------------- |
| **@ManyToOne** | **EAGER**          | 가장 흔한 매핑, FK를 가진 쪽이 연관관계 주인    |
| **@OneToOne**  | **EAGER**          | FK가 없는 쪽(mappedBy)은 LAZY가 잘 동작하지 않음 (3절) |
| **@OneToMany** | LAZY               | 컬렉션, mappedBy로 주인 지정                    |
| **@ManyToMany**| LAZY               | 실무에서는 중간 엔티티로 풀어 쓰는 것을 권장    |

| **로딩 방식**        | **동작**                                                                 |
| -------------------- | ------------------------------------------------------------------------ |
| **지연 로딩(LAZY)**  | 연관 엔티티 자리에 **프록시 객체**를 넣어 두고, 실제 필드에 접근할 때 SELECT를 실행함 |
| **즉시 로딩(EAGER)** | 엔티티를 조회할 때 연관 엔티티까지 **함께** 조회함. 어떻게 가져오는지는 조회 방법에 따라 다름 (4절) |

```java
@Entity
public class Order {
    @Id @GeneratedValue
    private Long id;

    @ManyToOne(fetch = FetchType.LAZY)          // 기본값 EAGER를 반드시 LAZY로 변경
    @JoinColumn(name = "member_id")
    private Member member;

    @OneToMany(mappedBy = "order", cascade = CascadeType.ALL, orphanRemoval = true)
    private List<OrderItem> orderItems = new ArrayList<>();

    public void addItem(OrderItem item) {         // 양방향 편의 메서드
        orderItems.add(item);
        item.setOrder(this);
    }
}
```

> 💡 "모든 연관관계를 LAZY로 두고, 필요한 곳에서만 fetch join으로 가져온다"가 JPA의 기본 원칙이다. EAGER는 "어디서 어떤 쿼리가 나갈지 예측할 수 없다"는 점이 가장 큰 문제이며, 면접에서 "왜 LAZY를 기본으로 하는가"를 물으면 이 예측 가능성을 답한다.

<br>

### 2. 연관관계 방향 — ManyToOne 단방향을 기본으로

**연관관계 주인**은 외래 키를 관리하는 쪽이다. 주인이 아닌 쪽(`mappedBy`)을 바꿔도 DB에는 반영되지 않으므로, 양방향이면 **양쪽을 모두 세팅하는 편의 메서드**를 둔다. 방향에 따라 저장 시 SQL이 달라진다.

| **매핑**                              | **자식 저장 시 SQL**                  | **비고**                          |
| ------------------------------------- | ------------------------------------- | --------------------------------- |
| **@ManyToOne 단방향** (자식 → 부모)    | 자식 INSERT에 FK가 포함됨 (1회)       | **기본 선택**                      |
| **@OneToMany 단방향** (부모 → 자식)    | 자식 INSERT (FK는 null) → **UPDATE로 FK 채움** | 자식 수만큼 UPDATE가 추가됨 |
| **양방향** (ManyToOne 주인 + OneToMany) | ManyToOne 쪽이 FK를 기록함             | 컬렉션은 조회·탐색용               |

OneToMany 단방향에서 UPDATE가 생기는 이유는 **자식 엔티티가 FK에 대응하는 필드를 갖고 있지 않기 때문**으로 설명되는 것이 일반적이다(공식 문서가 명시한 이유는 아니다). 자식은 자기 부모를 모르니 INSERT에 FK 값을 넣기 어렵고, FK는 부모의 컬렉션이 관리한다. 그래서 flush 때 컬렉션을 보고 `UPDATE child SET parent_id = ?`를 따로 내보내는 것으로 이해할 수 있다. 이 구조에서는 FK 컬럼이 NOT NULL이면 첫 INSERT가 실패할 수도 있다. `@JoinColumn`을 생략한 OneToMany 단방향은 기본값이 **조인 테이블**이라 테이블이 하나 더 생긴다.

그래도 컬렉션 쪽을 열어야 하는 경우가 있다.

- 부모가 자식 전체를 도메인 규칙으로 다룰 때 (주문 금액 합계, 항목 수 제한 같은 불변식)
- 자식이 부모와 **생명주기를 함께**할 때 (`cascade`, `orphanRemoval`)

`cascade`와 `orphanRemoval`은 컬렉션의 변화를 DELETE까지 이어 주므로, 자식이 **그 부모에게만 속할 때**만 쓴다. 다른 엔티티도 자식을 참조하면 의도치 않게 지워지거나 FK 위반이 난다 (동작 상세는 unit08 참고).

<br>

### 3. LAZY 프록시의 동작과 주의점

프록시는 **엔티티를 상속한 가짜 객체**다. 식별자만 들고 있다가 처음 필드에 접근하면 영속성 컨텍스트를 통해 실제 엔티티를 로딩해 위임한다.

| **상황**                         | **증상**                                             | **대응**                                  |
| -------------------------------- | ---------------------------------------------------- | ----------------------------------------- |
| **영속성 컨텍스트 종료 후 접근** | `LazyInitializationException`                        | 트랜잭션 안에서 fetch join (unit06 참고)  |
| **`getClass()`·`==`로 타입 비교** | 프록시는 서브클래스라 원본 클래스와 다름             | `instanceof` 사용                         |
| **필드 직접 접근**               | 프록시 자신의 필드는 비어 있음                       | getter로 접근                             |
| **강제 초기화·원본 꺼내기**      | 필요한 시점에 SELECT가 나가야 함                     | `Hibernate.initialize()`, `Hibernate.unproxy()` |

엔티티 클래스가 `final`이면 상속할 수 없어 프록시를 만들 수 없다. `equals()`를 `getClass()` 비교로 구현하면 프록시와 원본이 다르다고 나오므로 `instanceof`로 비교한다.

**@OneToOne 양방향에서 LAZY가 무시되는 이유**

프록시를 만들려면 "연관 객체가 있는지 없는지"를 미리 알아야 한다. 연관 객체가 없는데 프록시를 넣으면 `null`이어야 할 자리에 프록시가 들어가기 때문이다.

- **FK를 가진 쪽(ManyToOne, OneToOne 주인)**: 이미 읽은 행의 FK 컬럼이 null인지 보면 알 수 있다. null이면 null, 값이 있으면 프록시를 넣는다
- **FK가 없는 쪽(mappedBy)**: FK가 상대 테이블에 있어서 이 행만으로는 알 수 없다. 존재 여부를 확인하려고 **즉시 SELECT**를 하고, 그 결과로 실제 엔티티를 채운다. 결국 EAGER처럼 동작한다

피하는 설계 방법은 다음과 같다.

| **방법**                                | **효과**                                                          |
| --------------------------------------- | ----------------------------------------------------------------- |
| **FK를 가진 쪽에서만 참조 (단방향)**     | 프록시 가능. 반대편은 `findByOrderId`처럼 Repository로 직접 조회  |
| **필요한 곳에서만 fetch join**           | 쿼리를 명시하므로 숨은 추가 SELECT가 없음                         |
| **관계 재설계**                          | 항상 함께 쓰이면 한 테이블로 합치고, 선택적이면 FK를 자주 조회하는 쪽에 둠 |
| **Hibernate 바이트코드 향상**            | 프록시 대신 필드 단위로 지연 로딩 (Hibernate 전용)                |

<br>

### 4. N+1 문제의 발생 과정

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-spring/unit07/n-plus-one-timeline.png" width="100%">

그림에서 ①은 1회, ②는 주문 수 N만큼 반복된다. 이름 그대로 목록 조회 **1회** + 연관 엔티티 조회 **N회**다. LAZY는 ②처럼 접근하는 시점에, EAGER는 JPQL 실행 직후에 N번 나간다.

**JPQL이 EAGER를 무시하는 이유**

JPQL은 작성한 쿼리를 **그대로 SQL로 번역**한다. `select o from Order o`는 `orders` 테이블만 읽는 SQL이 되고, 글로벌 fetch 전략(`EAGER`)은 이 번역에 반영되지 않는다. 엔티티를 받은 뒤에야 EAGER 필드가 비어 있다는 걸 알고 개별 SELECT로 채운다. 반면 `find()`는 식별자로 하나를 로딩하는 경로라서 fetch 전략을 조인으로 풀어 한 번에 가져온다.

| **흔한 오해**                         | **실제**                                                                  |
| ------------------------------------- | ------------------------------------------------------------------------- |
| **EAGER로 바꾸면 N+1이 사라진다**      | JPQL은 EAGER를 조인으로 풀지 않아 오히려 즉시 N번 나감. 해결은 조회 방식으로 함 |
| **`join`을 쓰면 연관 엔티티도 로딩된다** | 일반 `join`은 조건 필터링만 함. 로딩은 `join fetch`만 함                   |
| **`find()`에서 안 나던 N+1이 JPQL에서도 안 난다** | `find()`는 조인으로 가져오지만 JPQL은 개별 SELECT로 채움          |

지연 로딩 시점에 영속성 컨텍스트가 닫혀 있으면 N+1 대신 `LazyInitializationException`이 발생한다 (OSIV·컨텍스트 범위는 unit06 참고).

<br>

### 5. 해결법 ① fetch join

JPQL의 `join fetch`는 연관 엔티티를 **한 번의 조인 쿼리로 함께 조회해 영속 상태로 만든다**.

```java
public interface OrderRepository extends JpaRepository<Order, Long> {

    @Query("select o from Order o join fetch o.member")               // ToOne fetch join
    List<Order> findAllWithMember();

    @Query("select o from Order o join fetch o.orderItems oi join fetch oi.item")   // 컬렉션 fetch join
    List<Order> findAllWithItems();
}
```

- 컬렉션 fetch join은 1:N 조인 결과로 **부모 행이 자식 수만큼 중복**됨. Hibernate 5까지는 `select distinct o`로 중복을 제거해야 했지만, **Hibernate 6부터는 중복 엔티티를 Hibernate가 항상 걸러 주어** `distinct`가 필요 없음
- fetch join 대상에는 별칭(alias)을 붙여 `where`에 쓰지 않는 것이 원칙 — 컬렉션 일부만 로딩된 엔티티가 영속 상태가 되어 데이터 정합성이 깨짐

> ⚠️ `List` 타입(bag) 컬렉션 두 개 이상을 동시에 fetch join하면 `MultipleBagFetchException`이 발생한다. 두 컬렉션을 한 쿼리에서 조인하면 행이 곱으로 늘어나는데(카테시안 곱), bag은 순서도 중복 구분 정보도 없어 어느 행이 진짜 원소인지 가려낼 수 없기 때문이다. 컬렉션 fetch join은 **하나만** 하고 나머지는 별도 쿼리나 batch size로 로딩한다. 컬렉션 타입을 `Set`으로 바꾸면 예외는 사라지지만 SQL의 카테시안 곱은 그대로이므로, 컬렉션이 작을 때만 쓸 수 있는 방법이다.

<br>

### 6. 해결법 ② @EntityGraph

JPQL을 직접 쓰지 않고 **애노테이션으로 함께 로딩할 속성을 선언**하는 방식이다. 메서드 이름 기반 쿼리에도 붙일 수 있다.

```java
public interface OrderRepository extends JpaRepository<Order, Long> {

    @EntityGraph(attributePaths = {"member", "delivery"})
    List<Order> findByStatus(OrderStatus status);          // 조인(보통 LEFT OUTER)으로 member, delivery 함께 로딩

    @EntityGraph(attributePaths = "member")
    @Query("select o from Order o where o.createdAt >= :since")
    List<Order> findRecent(@Param("since") LocalDateTime since);
}
```

| **항목**            | **fetch join (JPQL)**                 | **@EntityGraph**                              |
| ------------------- | ------------------------------------- | --------------------------------------------- |
| **조인 종류**       | 기본 **INNER JOIN** (`left join fetch` 가능) | 보통 **LEFT OUTER JOIN** (Hibernate 6은 필수 연관이면 INNER JOIN 가능) |
| **선언 위치**       | JPQL 문자열 안                        | 애노테이션 (메서드 이름 쿼리와 조합 가능)      |
| **복잡한 조건**     | 자유로움                              | 단순 로딩 선언에 한정                          |
| **컬렉션 다중 로딩**| `MultipleBagFetchException` 동일       | 동일하게 발생                                  |

<br>

### 7. 해결법 ③ batch size — 컬렉션에 적합

`hibernate.default_batch_fetch_size`(전역) 또는 `@BatchSize`(개별)를 설정하면, 지연 로딩이 일어날 때 **같은 타입의 프록시·컬렉션을 식별자 IN 절로 묶어서** 한 번에 가져온다.

```yaml
spring:
  jpa:
    properties:
      hibernate:
        default_batch_fetch_size: 100     # 한 번에 묶는 식별자 개수
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-spring/unit07/batch-fetch-compare.png" width="100%">

- 조인이 아니므로 **부모 데이터 중복·페이징 문제가 없음**
- 값이 클수록 쿼리 수는 줄지만 IN 목록이 길어지므로, 한 번에 다루는 부모 수에 맞춰 정함
- fetch join처럼 즉시 가져오는 것이 아니라 **지연 로딩이 발생하는 시점에** 묶어서 가져오므로, 영속성 컨텍스트가 살아 있어야 함
- 실무 권장 조합: **ToOne 관계는 fetch join, ToMany(컬렉션) 관계는 batch size**

<br>

### 8. 컬렉션 페이징 함정

컬렉션을 fetch join한 JPQL에 `Pageable`이나 `setFirstResult/setMaxResults`를 적용하면, Hibernate는 **모든 데이터를 메모리로 읽은 뒤 애플리케이션에서 페이징**한다. 조인된 행 수와 부모 수가 다르기 때문에 SQL `LIMIT`으로는 정확한 부모 개수를 자를 수 없기 때문이다. 이때 다음 경고가 남는다 (Hibernate 5에서는 `HHH000104`).

```text
WARN HHH90003004: firstResult/maxResults specified with collection fetch; applying in memory
```

```java
// 안티패턴: 컬렉션 fetch join + 페이징 → 전체 데이터를 메모리에 올림 (OOM 위험)
@Query("select o from Order o join fetch o.orderItems")
Page<Order> findAllWithItems(Pageable pageable);

// 개선: ToOne만 fetch join하고 페이징, 컬렉션은 batch size로 지연 로딩
@Query(value = "select o from Order o join fetch o.member",
       countQuery = "select count(o) from Order o")
Page<Order> findAllWithMember(Pageable pageable);
// + hibernate.default_batch_fetch_size: 100 → o.getOrderItems() 접근 시 IN 쿼리로 묶어 로딩
```

- `hibernate.query.fail_on_pagination_over_collection_fetch=true`를 켜면 경고 대신 예외를 던져 배포 전에 발견할 수 있음
- ToOne 관계는 행 수가 늘지 않으므로 fetch join + 페이징이 안전함

> 💡 "컬렉션 페이징은 어떻게 처리하는가"는 JPA 면접의 대표 심화 질문이다. **"ToOne은 fetch join, 컬렉션은 batch size, 그리고 페이징은 부모 기준으로"** 라는 공식을 이유(행 중복 → 메모리 페이징)와 함께 설명한다.

<br>

### 9. 선택 기준 정리

| **상황**                                    | **권장 방법**                                   | **이유**                                      |
| ------------------------------------------- | ----------------------------------------------- | --------------------------------------------- |
| **ToOne 연관 엔티티가 항상 필요**            | `join fetch` 또는 `@EntityGraph`                | 행 수 변화 없음, 쿼리 1회                      |
| **컬렉션 연관 + 페이징 없음**                | 컬렉션 하나만 `join fetch`, 나머지는 batch size | `MultipleBagFetchException`·중복 회피          |
| **컬렉션 연관 + 페이징 필요**                | ToOne만 fetch join + **batch size**             | 메모리 페이징 방지                             |
| **화면 전용 데이터, 엔티티 불필요**          | DTO 프로젝션 (`select new ...`, QueryDSL)        | 필요한 컬럼만 조회, 영속성 컨텍스트 부담 없음 |
| **조건에 따라 로딩 여부가 달라짐**           | LAZY + 필요한 메서드에서만 fetch join            | 예측 가능한 쿼리                               |

연관관계는 **모두 LAZY**로 두고 조회 메서드 단위로 로딩 방식을 정한다. 쿼리 로그와 테스트의 쿼리 횟수 검증으로 N+1을 조기에 잡는다. 쓰기 측 성능(벌크·배치 INSERT)과 cascade는 unit08 참고.
