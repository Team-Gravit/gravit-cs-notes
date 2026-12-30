## 스레드와 커넥션 자원 관리

스프링 부트 애플리케이션의 처리량은 결국 **톰캣 스레드 풀**과 **DB 커넥션 풀**이라는 두 유한 자원을 얼마나 효율적으로 쓰느냐에 달려 있다. 트랜잭션·시큐리티 컨텍스트가 **스레드에 묶여 있다**는 사실을 모르면 `@Async`에서 트랜잭션이 사라지고, 트랜잭션 안의 외부 호출이 커넥션 풀을 고갈시켜 서비스 전체가 멈추는 장애로 이어진다.

<br>

### 1. 요청 하나가 점유하는 자원

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-spring/unit11/request-resource-hold.png" width="100%">

두 막대의 길이를 비교해 보자. 스레드는 블로킹 I/O(DB·외부 API) 중에도 놓지 못하므로 느린 I/O가 많을수록 스레드가 빨리 소진된다. 커넥션은 **트랜잭션 시작 시 획득, 종료 시 반환**이 원칙이라 트랜잭션이 길면 커넥션도 오래 묶인다 (unit05 참고).

| **자원**             | **스프링 부트 기본값**                                 | **초과 시 동작**                                              |
| -------------------- | ------------------------------------------------------ | ------------------------------------------------------------- |
| **톰캣 워커 스레드** | `server.tomcat.threads.max=200`, `min-spare=10`        | 연결은 `max-connections`(기본 8192)까지 받아 스레드를 기다림 → 그 뒤 `accept-count`(기본 100) 큐 → 가득 차면 연결 거부 |
| **HikariCP 커넥션**  | `maximum-pool-size=10`, `connection-timeout=30000`(ms) | 30초 대기 후 `SQLTransientConnectionException`                |
| **@Async 실행기**    | `applicationTaskExecutor`: core 8, 큐 무제한           | 8개가 차면 큐에 쌓임 → `max-size`로 늘지 않고 지연·메모리만 증가 |

> 💡 "서버가 느려지는데 CPU는 놀고 있다"는 증상은 대개 **스레드가 I/O 대기로 묶여 있거나 커넥션 획득을 기다리는 상태**다. 스레드 덤프에서 `HikariPool.getConnection` 대기가 보이면 커넥션 고갈, 외부 소켓 읽기 대기가 보이면 타임아웃 미설정을 의심한다.

<br>

### 2. 커넥션 풀 고갈 시나리오

| **시나리오**                 | **고갈되는 이유**                                    | **근본 해결**                          |
| ---------------------------- | ---------------------------------------------------- | -------------------------------------- |
| **① 트랜잭션 안의 외부 호출** | 외부 응답을 기다리는 동안 커넥션을 쥐고 있음         | 트랜잭션 범위를 DB 작업으로만 축소     |
| **② REQUIRES_NEW 중첩**      | 바깥이 쥔 커넥션을 안 놓고 안쪽 커넥션을 또 요청     | 한 요청이 커넥션 둘을 잡는 구조 제거   |
| **③ OSIV로 점유 연장**       | 컨트롤러·직렬화 단계까지 커넥션이 반환되지 않음      | OSIV 끄고 조회·변환을 트랜잭션 안에서  |

**시나리오 ① 트랜잭션 안의 외부 호출**

```java
// 안티패턴: 결제 API 호출 동안 커넥션을 붙잡음
@Transactional
public void order(OrderRequest req) {
    Order order = orderRepository.save(Order.from(req));
    PaymentResult result = paymentClient.pay(order); // 외부 HTTP
    order.confirm(result);
}

// 개선: 트랜잭션을 DB 작업으로만 좁히고 외부 호출은 밖에서
public void order(OrderRequest req) {
    Long id = txTemplate.execute(
        s -> orderRepository.save(Order.from(req)).getId());
    PaymentResult result = paymentClient.pay(id);
    txTemplate.executeWithoutResult(s ->
        orderRepository.findById(id).orElseThrow().confirm(result));
}
```

`TransactionTemplate`의 쓰임은 unit05를 참고한다. 외부 호출에 타임아웃이 없으면 상대 장애가 그대로 이쪽 풀 고갈로 번진다(§6).

**시나리오 ② REQUIRES_NEW 중첩 — 풀 데드락**

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-spring/unit11/pool-deadlock.png" width="100%">

풀 크기가 10이고 동시 요청이 10개면, 모두 바깥 트랜잭션으로 커넥션을 하나씩 쥔 채 안쪽 `REQUIRES_NEW`의 커넥션을 기다린다. 반납해 줄 쪽이 없으므로 `connection-timeout`(30초)이 지나 누군가 실패하고 커넥션을 내놓을 때까지 모두 멈춘다.

HikariCP 위키의 데드락 회피 기준은 **풀 크기 ≥ Tn × (Cm − 1) + 1**이다. Tn은 동시에 활성인 최대 스레드 수, Cm은 스레드 하나가 동시에 잡는 최대 커넥션 수다. 이는 데드락을 피하는 **최소** 크기일 뿐 최적값은 아니다. 근본 해결은 `REQUIRES_NEW`를 줄이거나 이벤트로 분리하는 것이다.

**시나리오 ③ OSIV와 트래픽 폭주**

`spring.jpa.open-in-view=true`(기본)에서는 트랜잭션이 끝나도 세션이 열려 있어, 한 번 얻은 커넥션을 **지연 로딩이 없어도 요청이 끝날 때까지 반환하지 않는다** (unit06 참고). 평소엔 티가 나지 않다가 트래픽이 몰리면 다음 순서로 번진다.

1. 요청마다 커넥션 점유 시간이 "트랜잭션"에서 "응답 직렬화까지"로 늘어 풀 10개가 빨리 찬다
2. 새 요청은 `connection-timeout`(30초) 동안 커넥션을 기다린다
3. 기다리는 동안 톰캣 스레드도 묶이므로 200개가 소진된다
4. 새 요청은 스레드를 얻지 못해 조회와 무관한 API까지 전부 멈추고, 연결이 `max-connections`(8192)와 `accept-count`(100)까지 차면 거부된다

OSIV를 끄면 트랜잭션 밖의 지연 로딩이 `LazyInitializationException`이 되므로, 서비스 계층에서 fetch join(unit07)이나 DTO 변환으로 필요한 데이터를 트랜잭션 안에서 다 꺼내야 한다. 그만큼 쿼리 설계 부담이 늘어나는 것이 대가다.

> ⚠️ 외부 HTTP 호출·메시지 발행에는 **반드시 연결·읽기 타임아웃**을 설정한다. 타임아웃이 없는 외부 호출 하나가 트랜잭션 안에 있으면, 상대 시스템 장애가 커넥션 풀 고갈 → 톰캣 스레드 고갈로 전파되어 **무관한 API까지 전부 멈춘다**.

<br>

### 3. 트랜잭션과 스레드 경계

스프링 트랜잭션은 커넥션·`EntityManager`를 **`ThreadLocal`(TransactionSynchronizationManager)** 에 바인딩한다. 따라서 트랜잭션은 **스레드 하나의 범위**를 넘지 못한다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-spring/unit11/threadlocal-boundary.png" width="100%">

③의 스레드 B는 A의 ThreadLocal을 볼 수 없어 트랜잭션 없이 실행되고(자동 커밋 또는 예외), 그래서 ④에서 A가 롤백해도 B의 저장은 되돌려지지 않는다. 원자성이 깨지는 지점이다. 자식 스레드로 엔티티를 넘겨 지연 로딩하면, 부모의 세션이 이미 닫혔을 때는 `LazyInitializationException`이 나고 아직 열려 있으면 스레드 안전하지 않은 세션을 두 스레드가 함께 쓰게 된다. `SecurityContextHolder`(unit10), MDC 로그 컨텍스트, `RequestContextHolder`도 새 스레드에서는 비어 있다.

```java
// 안티패턴: 트랜잭션 안에서 병렬 저장 → 자식 스레드는 트랜잭션 밖
@Transactional
public void importAll(List<Row> rows) {
    rows.parallelStream()                     // ForkJoinPool 스레드
        .forEach(r -> repository.save(Row.toEntity(r)));
}
// 개선: 단일 스레드 배치 INSERT(unit08). 병렬이 꼭 필요하면
// 작업마다 독립 트랜잭션으로 설계하고 실패 보상을 명시적으로 처리
```

**풀 스레드는 재사용되므로 ThreadLocal을 비워야 한다.** 톰캣 스레드와 실행기 스레드는 요청이 끝나도 죽지 않고 다음 요청을 처리한다. 값을 비우지 않으면 다음 요청이 앞 요청의 값(다른 사용자의 인증 정보, 엉뚱한 traceId)을 그대로 보고, 스레드가 살아 있는 동안 값이 계속 참조되어 메모리 누수도 된다.

| **ThreadLocal 값**              | **누가 비우는가**                          |
| ------------------------------- | ------------------------------------------ |
| **트랜잭션 바인딩**             | 트랜잭션이 끝날 때 스프링이 해제           |
| **SecurityContext**             | 시큐리티 필터가 요청 끝에 비움 (unit10)    |
| **MDC·직접 만든 ThreadLocal**   | **직접** — `finally`에서 `MDC.clear()`, `remove()` |

<br>

### 4. @Async — 비동기 처리의 동작과 함정

```java
@Configuration
@EnableAsync
public class AsyncConfig {
    @Bean(name = "mailExecutor")
    public ThreadPoolTaskExecutor mailExecutor() {
        ThreadPoolTaskExecutor ex = new ThreadPoolTaskExecutor();
        ex.setCorePoolSize(4);
        ex.setMaxPoolSize(8);
        ex.setQueueCapacity(100);   // 무제한 큐 대신 상한 지정
        ex.setRejectedExecutionHandler(
            new ThreadPoolExecutor.CallerRunsPolicy());
        ex.setThreadNamePrefix("mail-");
        ex.setTaskDecorator(task -> {           // 컨텍스트 전파
            Map<String, String> mdc = MDC.getCopyOfContextMap();
            return () -> {
                if (mdc != null) MDC.setContextMap(mdc);
                try { task.run(); } finally { MDC.clear(); }
            };
        });
        ex.initialize();
        return ex;
    }
}

@Service
public class MailService {
    @Async("mailExecutor")
    public CompletableFuture<Void> sendWelcome(Long memberId) {
        // ...  void보다 Future 반환이 예외 추적에 유리
        return CompletableFuture.completedFuture(null);
    }
}
```

| **함정**                                | **원인**                                            | **대응**                                                        |
| --------------------------------------- | --------------------------------------------------- | --------------------------------------------------------------- |
| **동기로 실행됨**                       | self-invocation, `private` 메서드, 빈이 아닌 객체 (unit02) | 별도 빈으로 분리                                          |
| **트랜잭션이 안 걸림 / 부모와 따로 커밋** | 다른 스레드 → ThreadLocal 없음                    | 비동기 메서드에 `@Transactional`을 두고 **독립 트랜잭션**으로 설계 |
| **인증·MDC 정보가 사라짐**              | ThreadLocal 미전파                                  | `TaskDecorator`, `DelegatingSecurityContextAsyncTaskExecutor`   |
| **`void` 메서드의 예외가 사라짐**       | 호출자에게 전파되지 않음                            | `AsyncUncaughtExceptionHandler` 등록 또는 `CompletableFuture` 반환 |
| **큐가 무한히 쌓임**                    | 기본 실행기의 큐 용량이 무제한                      | 큐 상한 + 거부 정책, 전용 실행기 분리                           |
| **커밋 전에 비동기 작업이 먼저 실행됨** | `@Async` 호출이 커밋보다 먼저 시작                  | `@TransactionalEventListener(AFTER_COMMIT)` + `@Async`          |

`ThreadPoolTaskExecutor`는 **core → 큐 → max** 순서로 확장한다. 스프링 부트 문서도 "무제한 큐는 풀을 늘리지 않으므로 `max-size`를 무시한다"고 설명한다. 큐가 무제한이면 max 설정은 의미가 없다. 이름 없는 `@Async`는 직접 등록한 `Executor` 빈이 없으면 자동 구성된 `applicationTaskExecutor`로, 위처럼 `mailExecutor` 하나만 등록했으면 그 실행기로 간다. 용도별 실행기를 분리하고 이름을 지정해야 한 작업의 지연이 다른 작업을 막지 않는다.

> 💡 "@Async와 @Transactional을 같이 쓰면?"의 답은 **"다른 스레드이므로 호출자 트랜잭션에 참여하지 않는다. 비동기 메서드 안에서 새 트랜잭션이 시작되며, 커밋 이후에 실행되게 하려면 `@TransactionalEventListener(AFTER_COMMIT)`를 조합한다"**이다.

<br>

### 5. 자원 설정 기준

| **설정**                      | **기준**                                                                      |
| ----------------------------- | ----------------------------------------------------------------------------- |
| **HikariCP maximum-pool-size** | 무조건 키우지 않음. PostgreSQL 쪽 출발점 공식 `코어 수 × 2 + 유효 디스크 수`(HikariCP 위키 인용)에서 시작해 부하 테스트로 조정 |
| **connection-timeout**        | 기본 30초는 장애 전파 시간이 김. 수 초 수준으로 낮춰 **빠르게 실패**하고 알림   |
| **leak-detection-threshold**  | 기본 0(꺼짐), 최소 2000ms. 개발·스테이징에서 켜서 반환되지 않는 커넥션을 로그로 잡음 |
| **max-lifetime**              | 기본 30분. DB·인프라의 연결 시간 제한보다 **몇 초 짧게** 설정해 끊긴 커넥션 사용을 방지 |
| **톰캣 threads.max**          | CPU 코어·I/O 비율·커넥션 풀 크기와 함께 결정. 스레드만 늘리면 커넥션 대기만 증가 |
| **@Transactional(timeout)**   | 긴 트랜잭션에 상한을 두어 커넥션 점유 시간을 제한                              |

풀 크기를 200으로 키워 "고갈"을 해결하려는 시도는 DB 쪽 컨텍스트 스위칭만 늘려 처리량을 오히려 떨어뜨린다. 고갈의 원인은 대부분 **커넥션 점유 시간**이므로 트랜잭션 범위와 외부 호출 위치를 먼저 본다.

<br>

### 6. 타임아웃 값과 재시도

**타임아웃은 "정상 요청을 몇 % 잘라도 되는가"로 정한다.** 대상 서비스의 응답 시간 분포에서 허용할 오탐(정상인데 실패 처리)률을 정하고, 그에 맞는 백분위 값에 여유를 더한다. AWS Builders' Library의 예는 오탐 0.1%를 허용하면 p99.9를 기준으로 삼는 것이다.

| **구분**                      | **너무 짧으면**                         | **너무 길면**                                  |
| ----------------------------- | --------------------------------------- | ---------------------------------------------- |
| **커넥션 획득 (connection-timeout)** | 순간 피크에도 정상 요청이 실패         | 스레드가 대기에 묶여 장애가 전파됨 (기본 30초)  |
| **외부 호출 읽기 타임아웃**   | 느릴 뿐인 정상 응답을 실패로 보고 재시도를 부름 | 스레드·커넥션을 오래 점유해 풀이 고갈됨        |

**재시도는 과부하에서 부하를 더한다.** 이미 느린 서버에 타임아웃 난 요청이 다시 몰려 부하가 늘고, 그래서 더 많은 요청이 타임아웃 나는 악순환(retry storm)이 생긴다. 문제가 해결된 뒤에도 재시도 부하가 남아 복구를 늦춘다. 재시도가 계층마다 쌓이면 증폭이 곱셈이 된다. 5개 계층이 각각 3번씩 재시도하는 예에서 맨 아래 DB 부하는 243배(3⁵)가 된다.

| **대응**                | **하는 일**                                       |
| ----------------------- | ------------------------------------------------- |
| **지수 백오프**         | 재시도 간격을 늘리고 상한과 횟수를 제한           |
| **지터**                | 대기 시간에 무작위성을 더해 재시도가 한꺼번에 몰리지 않게 함 |
| **재시도 예산**         | 토큰이 남아 있을 때만 재시도해 증폭을 제한 (토큰 버킷) |
| **한 지점에서만 재시도** | 비용이 낮은 호출에서는 스택 전체에서 재시도 계층을 하나로 제한 |
| **서킷 브레이커**       | 오류율이 임계치를 넘으면 호출 자체를 차단. 다만 동작 모드가 늘어 테스트가 어려움 |

재시도는 **멱등하게 설계된 요청이어야** 안전하게 걸 수 있다. 위 대응은 AWS Builders' Library "Timeouts, retries and backoff with jitter"를 근거로 한다.

<br>

### 7. 가상 스레드(Virtual Thread)와의 관계

- **Spring Boot 3.2 + Java 21**부터 `spring.threads.virtual.enabled=true`로 톰캣 요청 처리와 `@Async`용 `applicationTaskExecutor`가 가상 스레드를 쓴다. 이때 `server.tomcat.threads.max`는 효과가 없고, `applicationTaskExecutor`는 풀이 아닌 `SimpleAsyncTaskExecutor`가 되어 `spring.task.execution.pool.*`도 적용되지 않는다
- 가상 스레드는 블로킹 I/O 시 캐리어 스레드를 반납하므로 "스레드 200개 한계"는 사실상 사라지지만, **DB 커넥션 풀 한계는 그대로**다. 요청이 커넥션 대기로 몰리는 병목이 더 두드러진다
- JDK 21에서는 `synchronized` 블록 안의 블로킹이 캐리어 스레드를 고정(pinning)해 일부 JDBC 드라이버·라이브러리에서 이점이 줄었다. JDK 24의 JEP 491이 이를 해결했다(네이티브 코드 호출·클래스 초기화 중 블로킹 등 일부 경우의 고정은 남음)
- ThreadLocal 기반 컨텍스트(트랜잭션·시큐리티)는 가상 스레드에서도 동일하게 동작하지만, 수백만 개의 가상 스레드가 각자 ThreadLocal을 가지면 메모리 부담이 된다

<br>

### 8. 면접·실무 체크포인트

- 요청 하나는 **톰캣 스레드 1개**를 처리 내내, **DB 커넥션 1개**를 트랜잭션 동안 점유한다. 두 풀의 크기와 점유 시간이 처리량을 결정한다
- 커넥션 풀 고갈의 3대 원인: **트랜잭션 안의 외부 호출**, **REQUIRES_NEW 중첩(풀 데드락)**, **OSIV로 인한 점유 연장**
- 트랜잭션·시큐리티·MDC는 **ThreadLocal**에 묶여 있어 `@Async`·`parallelStream`으로 넘어가면 **사라진다**. 풀 스레드는 재사용되므로 직접 만든 ThreadLocal은 `finally`에서 비운다
- `@Async`의 기본 실행기는 큐가 무제한이므로 **전용 실행기 + 큐 상한 + 거부 정책**을 지정한다
- 풀 크기를 키우기 전에 **점유 시간**(트랜잭션 범위, 타임아웃)을 먼저 줄이고, 재시도는 백오프·지터·예산과 함께, 비용이 낮은 호출이라면 한 지점에서만 붙인다
- 트랜잭션 전파·readOnly는 unit05, 영속성 컨텍스트와 OSIV는 unit06, 시큐리티 컨텍스트는 unit10 참고
