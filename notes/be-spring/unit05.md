## 트랜잭션 추상화

스프링은 JDBC·JPA·JTA 등 기술마다 다른 트랜잭션 API를 **PlatformTransactionManager** 인터페이스로 추상화하고, `@Transactional` 애노테이션과 AOP 프록시로 서비스 코드에서 트랜잭션 코드를 걷어낸다. 편리한 만큼 **전파 속성·롤백 규칙·프록시 한계**를 모르면 "롤백이 안 된다", "트랜잭션이 안 걸린다" 같은 장애로 이어진다.

<br>

### 1. 왜 추상화가 필요한가

```java
// 안티패턴: JDBC 트랜잭션 코드가 비즈니스 로직에 섞임
Connection con = dataSource.getConnection();
try {
    con.setAutoCommit(false);
    orderDao.save(con, order);
    stockDao.decrease(con, order.getItemId());
    con.commit();
} catch (Exception e) {
    con.rollback();
    throw e;
} finally {
    con.close();
}

// 개선: 선언적 트랜잭션 — 기술(JDBC/JPA)과 무관한 코드
@Transactional
public void placeOrder(Order order) {
    orderRepository.save(order);
    stockService.decrease(order.getItemId());
}
```

커넥션을 DAO 메서드마다 파라미터로 넘기는 문제는 **트랜잭션 동기화(TransactionSynchronizationManager)**로 푼다. 커넥션을 `ThreadLocal`에 보관하고, 같은 스레드의 리포지토리가 꺼내 쓴다.

| **구현체**                    | **대상**                                              |
| ----------------------------- | ----------------------------------------------------- |
| **DataSourceTransactionManager** | JDBC, MyBatis                                      |
| **JpaTransactionManager**     | JPA (내부적으로 JDBC 커넥션도 함께 동기화). 스프링 부트는 JPA를 쓰면 자동 등록 |
| **JtaTransactionManager**     | 여러 자원에 걸친 분산 트랜잭션                        |

<br>

### 2. @Transactional의 동작 — 프록시와 TransactionInterceptor

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-spring/unit05/proxy-flow.png" width="100%">

그림에서 볼 곳은 ②와 ③이다. 프록시가 커넥션을 `ThreadLocal`에 묶어 두기 때문에, 원본 메서드 안의 리포지토리는 커넥션을 받지 않고도 같은 트랜잭션에서 실행된다. 프록시 생성 원리는 unit02 참고.

| **항목**       | **규칙**                                                                              |
| -------------- | ------------------------------------------------------------------------------------- |
| **붙이는 위치** | 클래스에 붙이면 모든 public 메서드에 적용, 메서드에 붙이면 클래스 설정을 덮어씀. 인터페이스보다 **구체 클래스에 붙이는 것을 권장** |
| **JDK 프록시** | public 메서드만                                                                       |
| **CGLIB 프록시** | **Spring 6.0부터 protected·패키지 접근 메서드도** 지원. `private`은 어떤 경우에도 적용 안 됨 |

> ⚠️ 트랜잭션도 프록시이므로 **self-invocation**(같은 클래스 내부에서 `this.method()` 호출)에서는 애노테이션이 무시된다. `public void a() { b(); }` 에서 `b()`에 `@Transactional(REQUIRES_NEW)`를 붙여도 새 트랜잭션은 생기지 않는다. 해결법은 unit02 참고.

<br>

### 3. 전파 속성(Propagation)

전파 속성은 **이미 트랜잭션이 진행 중인 상태에서 `@Transactional` 메서드를 호출했을 때** 어떻게 할지를 결정한다.

| **속성**            | **기존 트랜잭션 있음**                   | **기존 트랜잭션 없음**    |
| ------------------- | ---------------------------------------- | ------------------------- |
| **REQUIRED** (기본) | **참여** (같은 물리 트랜잭션)             | 새로 생성                 |
| **REQUIRES_NEW**    | 기존을 **보류**하고 독립된 새 트랜잭션 생성 | 새로 생성                 |
| **NESTED**          | 세이브포인트 생성 (부분 롤백 가능)        | REQUIRED처럼 새로 생성    |
| **SUPPORTS**        | 참여                                      | 트랜잭션 없이 실행        |
| **NOT_SUPPORTED**   | 기존을 보류하고 트랜잭션 없이 실행         | 트랜잭션 없이 실행        |
| **MANDATORY**       | 참여                                      | **예외** 발생             |
| **NEVER**           | **예외** 발생                             | 트랜잭션 없이 실행        |

- **REQUIRES_NEW**: 본 작업이 롤백돼도 남아야 하는 실패 이력·감사 로그에 쓴다.
- **MANDATORY / NEVER**: 호출 조건을 코드로 강제할 때 쓴다.
- **SUPPORTS**: 트랜잭션이 없어도 실행되지만, 트랜잭션이 아예 없는 것과는 다르다. 동기화가 있는 매니저에서는 그 범위 동안 커넥션·Hibernate Session 같은 자원을 공유한다.

**물리 트랜잭션과 논리 트랜잭션**

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-spring/unit05/physical-logical.png" width="100%">

REQUIRED로 참여한 `inner1()`은 논리 트랜잭션만 따로 갖고 물리 트랜잭션(커넥션 A)은 `outer()`와 같다. REQUIRES_NEW인 `inner2()`는 커넥션 B를 하나 더 쥐고 따로 커밋·롤백한다.

**NESTED는 JDBC 세이브포인트에 기대는 방식이다.**

- `DataSourceTransactionManager`는 기본으로 지원한다. 롤백은 세이브포인트까지만 일어나고 바깥 트랜잭션은 이어진다
- `JpaTransactionManager`는 `nestedTransactionAllowed`가 기본 `false`다. `true`로 켜면 JDBC 세이브포인트를 쓰지만 **JPA 자체는 중첩 트랜잭션을 지원하지 않아** 영속성 컨텍스트의 엔티티 상태는 되돌아가지 않는다. JPA에서는 NESTED 대신 REQUIRES_NEW로 분리하는 편이 안전하다

> ⚠️ REQUIRES_NEW는 **바깥 트랜잭션의 커넥션을 쥔 채로** 커넥션을 하나 더 얻는다. 동시 스레드 수만큼 바깥 트랜잭션이 커넥션을 쥐고 안쪽 커넥션을 기다리면 풀이 비지 않아 **데드락**이 난다. 스프링 문서는 풀 크기를 동시 스레드 수보다 최소 1 크게 잡으라고 권한다 (unit11 참고).

<br>

### 4. 롤백 규칙

| **예외 종류**                                                  | **기본 동작** | **변경 방법**                        |
| -------------------------------------------------------------- | ------------- | ------------------------------------ |
| **RuntimeException 및 하위** (`IllegalStateException` 등)      | **롤백**      | `noRollbackFor = XxxException.class` |
| **Error 및 하위** (`OutOfMemoryError` 등)                      | **롤백**      | -                                    |
| **Checked Exception** (`IOException`, 커스텀 `Exception` 상속) | **커밋**      | `rollbackFor = Exception.class`      |

기본 규칙은 EJB 관례를 따른다. 체크 예외는 "호출자가 처리할 수 있는 비즈니스 결과"로 보고, 그 시점까지의 작업을 보존한 채 커밋한다. 그래서 체크 예외를 **롤백이 필요한 실패**로 쓰면 앞선 쓰기가 그대로 커밋된다.

```
withdraw(from)  → UPDATE 실행 (아직 커밋 전)
deposit(to)     → ReceiverClosedException(체크 예외) 발생
프록시          → 체크 예외는 롤백 대상이 아님 → commit
결과            → 출금만 반영되고 입금은 없음 (부분 저장)
```

```java
// 문제: 체크 예외 → 프록시가 commit, 출금만 반영됨
@Transactional
public void transfer(Long from, Long to, long amount) throws ReceiverClosedException {
    accountRepository.withdraw(from, amount);
    accountRepository.deposit(to, amount);
}

// 해결 ①: 롤백 대상을 명시
@Transactional(rollbackFor = ReceiverClosedException.class)

// 해결 ②: 비즈니스 예외를 RuntimeException 기반으로 설계 → 설정 없이 롤백
public class ReceiverClosedException extends RuntimeException { }
```

**예외 정책은 두 가지 중에서 고른다.**

| **방식**                          | **장점**                                          | **단점**                                                                 |
| --------------------------------- | ------------------------------------------------- | ------------------------------------------------------------------------ |
| **비즈니스 예외를 언체크로 통일** | 설정 없이 롤백. `rollbackFor` 누락 사고가 없음     | 시그니처에 드러나지 않고, 호출자가 처리하도록 컴파일러가 강제하지 못함   |
| **체크 예외 + `rollbackFor`**     | 시그니처에 의도가 보이고 호출자에게 처리를 강제함  | 트랜잭션 메서드마다 붙여야 하고, 빠뜨리면 **조용히 커밋**됨              |

실무에서는 언체크로 통일하고 예외 계층을 설계하는 쪽이 일반적이다 (unit09, 체크·언체크 구분은 lang-java unit05 참고).

- 롤백 여부는 **예외가 프록시까지 전파됐는지**로 판단한다. 메서드 안에서 `catch`로 삼키면 프록시는 정상 종료로 보고 커밋한다
- 예외를 잡되 롤백은 하고 싶다면 `TransactionAspectSupport.currentTransactionStatus().setRollbackOnly()`를 호출하거나 `TransactionTemplate`을 쓴다

<br>

### 5. 참여한 트랜잭션의 rollback-only 함정

REQUIRED로 참여한 내부 메서드는 논리 트랜잭션 범위를 따로 갖고, 롤백 표시(rollback-only)도 따로 남긴다. 그런데 물리 트랜잭션은 하나라서 이 표시가 바깥의 commit까지 막는다.

```java
@Transactional
public void outer() {
    try {
        inner();                        // 다른 빈의 REQUIRED 메서드, RuntimeException을 던짐
    } catch (RuntimeException e) {
        log.warn("무시하고 진행", e);   // 잡았으니 커밋되겠지?
    }
}   // 정상 종료 → 프록시가 commit 시도 → 표시를 보고 rollback → UnexpectedRollbackException
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-spring/unit05/rollback-only-trace.png" width="100%">

오른쪽 상태 칸이 ③에서 `true`로 바뀐 뒤 되돌아가지 않는 것을 보면 된다. 바깥은 롤백을 스스로 결정하지 않았는데 롤백되므로, 호출자가 커밋된 줄 오해하지 않도록 스프링이 예외로 알린다.

안쪽 실패를 바깥이 흡수하려면 안쪽을 **REQUIRES_NEW로 분리**한다. 독립된 물리 트랜잭션이라 안쪽 롤백이 바깥에 영향을 주지 않는다. `inner()`가 같은 클래스 안에 있으면 self-invocation으로 전파 속성이 무시되므로 다른 빈에 둬야 한다.

<br>

### 6. readOnly와 기타 속성

`@Transactional(readOnly = true)`는 여러 계층에 **최적화 힌트**를 전달한다.

| **계층**          | **readOnly = true의 효과**                                                                                       |
| ----------------- | ---------------------------------------------------------------------------------------------------------------- |
| **Hibernate**     | 세션을 read-only 기본값으로 두고 플러시 모드를 `MANUAL`로 바꿈 → 변경 감지(더티 체킹) 대상에서 빠지고 커밋 때 플러시 안 함 |
| **JDBC 드라이버** | `Connection.setReadOnly(true)` → 드라이버에 주는 힌트                                                            |
| **DB 라우팅**     | `LazyConnectionDataSourceProxy`가 첫 Statement까지 커넥션 획득을 미뤄서, 라우팅 DataSource가 readOnly 플래그를 보고 **읽기 복제본(Replica)** 으로 분기할 수 있음 |

- Hibernate 쪽에서는 읽기 전용 트랜잭션에서 엔티티를 수정해도 UPDATE가 나가지 않는다. 예외 없이 조용히 무시되므로 주의
- JDBC에 직접 쓰는 경우는 다르다. 스프링 문서도 readOnly가 힌트일 뿐이고 **쓰기 시도가 반드시 실패하는 것은 아니라고** 명시한다
- 그 외 속성: `isolation`(격리 수준, 기본은 DB 기본값), `timeout`(초 단위, 초과 시 롤백), `transactionManager`(다중 DB 환경에서 매니저 지정). `isolation`·`timeout`은 새로 시작하는 트랜잭션(REQUIRED·REQUIRES_NEW)에서만 의미가 있다

**복제본으로 라우팅할 때의 함정**

| **상황**                                           | **결과**                                                                                                  | **대응**                                                     |
| -------------------------------------------------- | --------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------ |
| 쓰기 직후 readOnly 메서드로 조회                    | 비동기 복제에서는 복제 지연 때문에 방금 쓴 데이터가 안 보일 수 있음 (database unit20 참고)                | 쓰기 직후 조회는 쓰기 트랜잭션 안에서 처리                   |
| readOnly 바깥 트랜잭션 안에서 쓰기 메서드(REQUIRED) 호출 | 참여하는 쪽의 readOnly 설정은 **조용히 무시**되고 바깥의 readOnly가 적용됨. 쓰기는 미반영되거나 복제본이 거부 | 읽기·쓰기 서비스 분리, 또는 `validateExistingTransaction=true`로 불일치를 예외로 거부 |
| readOnly 안에서 REQUIRES_NEW 쓰기                   | 새 트랜잭션은 읽기·쓰기라 기본 DB로 가지만, 커넥션을 하나 더 점유                                          | 꼭 필요한 곳에만 사용                                        |

> 💡 조회 메서드에 `readOnly = true`를 붙이는 이유는 "더티 체킹 생략으로 메모리·CPU 절약, 플러시 방지, 읽기 DB 분기 힌트" 세 가지다. 플러시와 변경 감지 자체는 unit06, 격리 수준의 의미는 `database/unit17` 참고.

<br>

### 7. 프록시 기반 트랜잭션의 한계와 프로그래밍 방식

| **현상**                    | **원인**                                                       | **대응**                                          |
| --------------------------- | -------------------------------------------------------------- | ------------------------------------------------- |
| 내부 호출에서 트랜잭션 안 걸림 | self-invocation은 프록시를 거치지 않음                         | 다른 빈으로 분리 (unit02)                         |
| `private`·`final`에 적용 불가 | CGLIB는 서브클래스라 오버라이드할 수 없음. JDK 프록시는 인터페이스 메서드만(구현이 `final`이어도 적용) | 메서드 가시성 확인                                |
| 빈이 아닌 객체에서 트랜잭션 안 걸림 | `new`로 직접 만든 객체는 컨테이너가 프록시로 감싸지 않아 `@Transactional`이 적용되지 않음 | 스프링이 관리하는 빈으로 주입받아 사용              |
| 새 스레드에서 트랜잭션 없음   | 자원이 `ThreadLocal`에 묶여 `@Async`·`CompletableFuture`는 호출자 트랜잭션에 참여 안 함 | 스레드 경계 설계 (unit11)                         |
| 예외를 잡았는데 커밋됨        | 프록시는 전파된 예외만 보고 판단                                | 다시 던지거나 `setRollbackOnly()`                 |
| 커넥션 풀 고갈               | 트랜잭션 범위 = 커넥션 점유 시간. 안에서 외부 API·파일 I/O를 하면 그만큼 붙잡음 | 외부 호출은 트랜잭션 **밖**으로 분리              |

| **항목**      | **선언적 (`@Transactional`)**           | **프로그래밍 (`TransactionTemplate`)**              |
| ------------- | --------------------------------------- | --------------------------------------------------- |
| **경계 단위** | 메서드 전체                             | 코드 블록 단위                                      |
| **프록시 한계** | self-invocation·가시성 영향을 받음     | 프록시를 쓰지 않아 영향 없음                        |
| **쓰는 때**   | 대부분의 서비스 메서드                  | 외부 호출을 사이에 끼운 분리, 한 메서드 안의 여러 트랜잭션, 조건부 경계 |

```java
@RequiredArgsConstructor
public class OrderFacade {
    private final TransactionTemplate txTemplate;
    private final OrderService orderService;
    private final PaymentClient paymentClient;

    public void placeOrder(OrderRequest req) {
        Long orderId = txTemplate.execute(status -> orderService.create(req));   // 트랜잭션 1: 짧게
        PaymentResult result = paymentClient.pay(orderId, req.amount());       // 외부 호출: 트랜잭션 밖
        txTemplate.executeWithoutResult(status -> orderService.confirm(orderId, result));  // 트랜잭션 2
    }
}
```

<br>

### 8. 커밋 후에만 실행할 후처리

알림·메시지 발행을 트랜잭션 안에서 하면, 이후 롤백됐을 때 이미 나간 메시지를 되돌릴 수 없다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-spring/unit05/after-commit-order.png" width="100%">

| **방법**                                                       | **동작**                                                                              | **주의**                                                                                 |
| -------------------------------------------------------------- | ------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------- |
| **`TransactionSynchronization.afterCommit()`**                 | `registerSynchronization`으로 등록하면 커밋 성공 직후 실행                            | 이 시점의 DB 작업은 끝난 트랜잭션에 얹히므로 **REQUIRES_NEW**를 써야 함. 예외는 호출자에게 전파되는데 이미 커밋된 뒤임 |
| **`@TransactionalEventListener`** (기본 `AFTER_COMMIT`)        | 트랜잭션 안에서 발행한 이벤트를 커밋 뒤에 리스너가 처리                                | 트랜잭션 밖에서 발행한 이벤트는 기본(`fallbackExecution=false`)으로 **버려짐**. 리스너 안의 DB 변경은 **REQUIRES_NEW**로 새 트랜잭션을 열지 않으면 커밋되지 않음 |
| **트랜잭셔널 아웃박스**                                        | 보낼 메시지를 업무 데이터와 같은 트랜잭션에 저장하고 별도 릴레이가 발행               | 커밋과 발송 사이에 프로세스가 죽어도 메시지가 남음 (common-server unit04 참고)            |

```java
@Transactional
public void placeOrder(Order order) {
    orderRepository.save(order);
    events.publishEvent(new OrderPlaced(order.getId()));   // 커밋될 때까지 대기
}

@TransactionalEventListener   // 커밋 성공 후에만 호출, 롤백되면 호출되지 않음
public void onOrderPlaced(OrderPlaced event) {
    notifier.send(event.orderId());
}
```

> ⚠️ 앞의 두 방법은 커밋과 발송이 서로 다른 시스템에 쓰는 일이라, **커밋 직후 프로세스가 죽으면 발송이 유실**된다. 유실이 허용되지 않으면 아웃박스를 쓴다.

<br>

### 9. 면접·실무 체크포인트

| **질문**                                | **핵심 답변**                                                                                       |
| --------------------------------------- | --------------------------------------------------------------------------------------------------- |
| **@Transactional은 어떻게 동작하는가?** | AOP 프록시 → `TransactionInterceptor`가 매니저로 시작·커밋·롤백, 커넥션은 **ThreadLocal 동기화**    |
| **체크 예외를 던지면 롤백되는가?**      | 기본은 **커밋**. `rollbackFor`로 지정하거나 비즈니스 예외를 런타임 예외 기반으로 설계                |
| **내부 예외를 잡았는데 왜 롤백되는가?** | 참여한 REQUIRED가 rollback-only를 표시 → 바깥 commit에서 `UnexpectedRollbackException`. REQUIRES_NEW로 분리 |
| **readOnly = true는 무슨 효과인가?**    | 더티 체킹·플러시 생략, JDBC 힌트, 복제본 라우팅 힌트. 참여하는 트랜잭션에서는 무시됨                  |
| **커밋 후에만 알림을 보내려면?**        | `@TransactionalEventListener`(AFTER_COMMIT), 유실이 안 되어야 하면 아웃박스                         |
