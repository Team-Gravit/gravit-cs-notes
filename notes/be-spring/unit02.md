## AOP와 프록시 동작

**AOP(Aspect-Oriented Programming, 관점 지향 프로그래밍)**는 트랜잭션·로깅·보안처럼 여러 클래스에 흩어지는 공통 관심사(cross-cutting concern)를 핵심 로직에서 분리해 한 곳에서 관리하는 기법이다. 스프링 AOP는 **프록시(Proxy) 객체**로 구현되므로, 프록시가 어떻게 만들어지고 어디서 호출을 가로채는지 알아야 `@Transactional`·`@Cacheable`·`@Async`가 "동작하지 않는" 상황을 설명할 수 있다.

<br>

### 1. 왜 AOP인가 — 핵심 용어

AOP가 없으면 공통 로직이 서비스 메서드마다 복사된다.

```java
public Order createOrder(OrderRequest req) {
    long start = System.nanoTime();             // 모든 메서드에 복사되는 부가 코드
    try {
        return doCreate(req);                   // 핵심 로직은 이 한 줄
    } finally {
        log.info("took {} ns", System.nanoTime() - start);
    }
}
```

측정 방식을 바꾸려면 모든 메서드를 고쳐야 하고, 핵심 로직은 부가 코드에 묻힌다. AOP는 이 부분을 Aspect 한 곳(아래 `ExecutionTimeAspect`)으로 빼고, **어디에 적용할지**만 표현식으로 지정한다.

| **용어**       | **의미**                                       | **스프링에서의 예시**                      |
| -------------- | ---------------------------------------------- | ------------------------------------------ |
| **Aspect**     | 공통 관심사를 모듈화한 단위 (Advice + Pointcut) | `@Aspect` 클래스                           |
| **Join Point** | Advice를 적용할 수 있는 지점                   | 스프링 AOP는 **메서드 실행**만 지원        |
| **Pointcut**   | Join Point 중 실제로 적용할 대상을 고르는 표현식 | `execution(* com.app..*Service.*(..))`     |
| **Advice**     | 실제로 수행되는 부가 기능 코드                 | `@Before`, `@Around`, `@AfterReturning` 등 |
| **Target**     | Advice가 적용되는 원본 객체                    | `OrderService` 인스턴스                    |
| **Weaving**    | Aspect를 대상 코드에 결합하는 과정             | 스프링 AOP는 **런타임 프록시 방식**        |

```java
@Aspect
@Component
public class ExecutionTimeAspect {

    @Around("execution(* com.app.order.service..*(..))")
    public Object measure(ProceedingJoinPoint pjp) throws Throwable {
        long start = System.nanoTime();
        try {
            return pjp.proceed();                       // 원본 메서드 호출
        } finally {
            long elapsed = (System.nanoTime() - start) / 1_000_000;
            log.info("{} took {} ms", pjp.getSignature().toShortString(), elapsed);
        }
    }
}
```

> 💡 AspectJ는 컴파일·로드 시점에 바이트코드를 직접 수정(weaving)하므로 필드 접근·생성자 호출까지 가로챌 수 있다. 스프링 AOP는 AspectJ의 **포인트컷 표현식 문법만 빌려 쓰고**, 실제 적용은 프록시로 한다. "스프링 AOP와 AspectJ 차이"를 물으면 이 지점을 답한다.

<br>

### 2. 프록시 패턴 — AOP가 동작하는 원리

프록시는 원본 객체와 **같은 타입으로 보이는 대리 객체**다. 클라이언트는 프록시를 원본으로 알고 호출하고, 프록시는 부가 기능을 수행한 뒤 원본에 위임한다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-spring/unit02/proxy-call.png" width="100%">

컨테이너는 빈 초기화 마지막 단계(`postProcessAfterInitialization`, unit01 참고)에서 포인트컷에 매칭되는 빈을 프록시로 감싸 **프록시를 빈으로 등록**한다. 그래서 다른 빈에 주입되는 것은 항상 프록시이며, `@Transactional`·`@Cacheable`·`@Async`·`@PreAuthorize`·`@Retryable`이 모두 이 구조 위에서 동작한다.

<br>

### 3. JDK Dynamic Proxy vs CGLIB

| **항목**               | **JDK Dynamic Proxy**                              | **CGLIB**                                         |
| ---------------------- | -------------------------------------------------- | ------------------------------------------------- |
| **생성 방식**          | `java.lang.reflect.Proxy` — **인터페이스 구현체**   | 바이트코드 조작으로 **대상 클래스의 서브클래스**  |
| **전제 조건**          | 대상이 **인터페이스를 구현**해야 함                | 클래스·메서드가 `final`이 아니어야 함             |
| **주입 가능 타입**     | 인터페이스 타입으로만                              | 구체 클래스·인터페이스 타입 모두 (서브클래스라서) |
| **호출 가로채기**      | `InvocationHandler.invoke()`                       | `MethodInterceptor.intercept()`                   |
| **가로챌 수 있는 메서드** | 인터페이스에 선언된 `public` 메서드             | `public`·`protected`(필요하면 패키지 접근도). `private`·`final` 불가 |
| **기본 선택**          | Spring Framework: 인터페이스가 있으면 JDK, 없으면 CGLIB | **Boot 2.0+ 기본은 CGLIB** (`spring.aop.proxy-target-class=true`) |

CGLIB 프록시 인스턴스는 **Objenesis**로 생성하므로 원본 생성자가 두 번 호출되지 않는다(JVM이 생성자 우회를 허용하지 않으면 두 번 호출될 수 있다). Boot가 CGLIB를 기본으로 쓰므로 인터페이스 타입·구체 클래스 타입 어느 쪽으로 주입받아도 동작한다.

> ⚠️ `final` 클래스·`final` 메서드에는 CGLIB 프록시(AOP·`@Transactional`)를 적용할 수 없다.

<br>

### 4. self-invocation — 프록시가 우회되는 지점

프록시는 **외부에서 들어오는 호출**만 가로챈다. 원본 객체 안에서 `this.other()`로 자기 메서드를 부르면, `this`는 프록시가 아니라 원본이므로 Advice가 적용되지 않는다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-spring/unit02/self-invocation.png" width="100%">

```java
@Service
public class OrderService {

    public void placeOrder(Order order) {
        // ... 주문 저장
        saveHistory(order);          // 내부 호출 → @Transactional(REQUIRES_NEW) 무시됨
    }

    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public void saveHistory(Order order) { /* ... */ }
}
```

**해결 방법과 선택 기준**

| **방법**                        | **설명**                                                                 | **평가**                                  |
| ------------------------------- | ------------------------------------------------------------------------ | ----------------------------------------- |
| **별도 빈으로 분리**            | `saveHistory`를 `OrderHistoryService`로 옮겨 프록시를 거치게 함          | **가장 권장** — 책임 분리로 설계도 개선됨 |
| **자기 자신 주입**              | `ObjectProvider<OrderService>` 또는 `@Lazy`로 프록시를 주입받아 `self.saveHistory()` 호출 | 동작하지만 순환 구조가 어색함 (unit01 참고) |
| **`AopContext.currentProxy()`** | `@EnableAspectJAutoProxy(exposeProxy = true)` 후 현재 프록시 조회        | 코드가 AOP 인프라에 의존하게 됨           |
| **AspectJ 위빙**                | 컴파일·로드 시점에 바이트코드를 직접 수정                                | 프록시 한계는 없지만 빌드·설정 복잡도 증가 |

> 💡 self-invocation은 `@Transactional`뿐 아니라 `@Cacheable`, `@Async`, `@Retryable`, `@PreAuthorize` 등 **프록시 기반 애노테이션 전부**에 해당한다. "캐시가 안 먹어요", "비동기가 동기로 도는데요" 문제의 상당수가 이 원인이다.

<br>

### 5. Advice 종류와 실행 순서

| **Advice**          | **실행 시점**              | **특징**                                              |
| ------------------- | -------------------------- | ----------------------------------------------------- |
| **@Before**         | 대상 메서드 실행 전        | 인자 조회 가능. 예외를 던지면 이후 실행(원본 포함)을 막을 수 있음 |
| **@AfterReturning** | 정상 반환 후               | 반환값 조회 가능 (수정은 불가)                        |
| **@AfterThrowing**  | 예외 발생 후               | 예외 로깅·변환에 사용                                 |
| **@After**          | 정상·예외 무관하게 종료 후 | `finally`에 해당                                      |
| **@Around**         | 실행 전후 전체를 감쌈      | **가장 강력** — 실행 여부·인자·반환값 모두 제어       |

한 Aspect 안에서 여러 종류가 같은 메서드에 걸리면 우선순위는 `@Around` > `@Before` > `@After` > `@AfterReturning` > `@AfterThrowing`이다. 높은 우선순위가 들어갈 때 먼저, 나올 때 나중에 실행되므로 아래 순서가 된다. 같은 종류의 Advice 두 개 사이의 순서는 정의되어 있지 않다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-spring/unit02/advice-chain.png" width="100%">

그림에서 `@After`가 `@AfterReturning`·`@AfterThrowing` **뒤에** 오는 점을 보면 된다. `@After`는 `finally` 의미라서 정상·예외 어느 쪽이든 마지막에 실행된다.

`@Around`는 `proceed()`를 0번·1번·여러 번 호출해도 문법상 합법이라 실수도 가장 많다.

| **실수**                      | **결과**                                                              | **방지**                                        |
| ----------------------------- | --------------------------------------------------------------------- | ----------------------------------------------- |
| **`proceed()`를 호출하지 않음** | 원본이 실행되지 않고, 호출자는 Advice가 돌려준 값(없으면 null)을 정상 결과로 받음 | 캐시 히트·차단처럼 의도한 경우만 허용, 테스트로 원본 실행 여부 검증 |
| **예외를 잡고 삼킴**          | 호출자가 예외를 못 봄. 이 Advice가 **트랜잭션 안쪽**이면 트랜잭션 Advice에는 정상 종료로 보여 **커밋**됨 | `catch`했다면 반드시 다시 던지기. 기록만 필요하면 `finally`나 `@AfterThrowing` |
| **`proceed()` 결과를 반환하지 않음** | 호출자가 원본 반환값 대신 null을 받음                          | `return pjp.proceed()` 형태 유지                |

스프링 문서도 "요구를 충족하는 가장 약한 Advice를 쓰라"고 권한다. 실행 전 검사만 필요하면 `@Around` 대신 `@Before`로 충분하다.

<br>

### 6. 여러 Aspect의 순서 — @Order

여러 Aspect가 같은 메서드에 걸리면 `@Order`(또는 `Ordered`) 값이 **낮을수록 우선순위가 높아 바깥쪽**에서 실행된다. 들어갈 때 먼저, 나올 때 나중이다. 지정하지 않으면 순서는 정의되어 있지 않아, 순서에 의미가 있는 Aspect에는 `@Order`를 명시해야 한다.

순서가 중요한 이유는 **Aspect가 감싸는 구간**이 달라지기 때문이다. 트랜잭션 Advice도 하나의 Advice라서 로깅 Aspect와의 위치에 따라 결과가 달라진다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-spring/unit02/aspect-order.png" width="100%">

| **배치**                       | **달라지는 것**                                                                     | **실무 영향**                                       |
| ------------------------------ | ----------------------------------------------------------------------------------- | --------------------------------------------------- |
| **로깅이 바깥, 트랜잭션이 안쪽** | 소요 시간에 커밋 시간 포함. 커밋 시점 예외(제약 위반 등)도 로깅 Aspect가 포착        | 로그에 찍힌 결과가 최종 결과와 일치                 |
| **트랜잭션이 바깥, 로깅이 안쪽** | 로그 시점은 커밋 전. 커밋이 실패해도 "성공" 로그가 남음. Advice 안의 DB 작업은 같은 트랜잭션에 묶여 **롤백 시 함께 사라짐** | 감사 로그 저장은 안쪽에 두면 안 됨 |
| **인증·권한 Aspect**           | 트랜잭션보다 바깥이면 권한 없는 호출을 트랜잭션을 열기 전에 차단                    | 불필요한 트랜잭션 시작 방지                         |

트랜잭션 Advice의 순서는 `@EnableTransactionManagement`의 `order`이며 기본값이 `Ordered.LOWEST_PRECEDENCE`다. 우선순위가 가장 낮아 **가장 안쪽**에 위치하는 값이다. 다만 `@Order`를 지정하지 않은 Aspect와 트랜잭션 사이의 순서는 정의되어 있지 않으므로, "대개 바깥"이라고 기대하지 말고 **필요한 Aspect에 `@Order`를 명시**한다. Aspect를 트랜잭션 안쪽에서 실행해야 하면 트랜잭션의 `order`를 그 Aspect의 `@Order`보다 작은 값으로 지정한다.

<br>

### 7. Pointcut 작성과 선택

Spring AOP는 AspectJ 지시자 중 메서드 실행에 맞는 것만 지원한다. 지원하지 않는 지시자(`call`, `get`, `set` 등)를 쓰면 `IllegalArgumentException`이 발생한다.

| **지시자**    | **고르는 기준**                    | **예시**                                |
| ------------- | ---------------------------------- | --------------------------------------- |
| **execution** | 메서드 시그니처(반환·이름·인자)    | `execution(* com.app..*Service.*(..))`  |
| **within**    | 타입·패키지 안의 모든 메서드       | `within(com.app.order..*)`              |
| **@annotation** | 메서드에 붙은 어노테이션         | `@annotation(com.app.aop.Timed)`        |
| **@within**   | 어노테이션이 붙은 클래스의 메서드  | `@within(org.springframework.stereotype.Service)` |

커스텀 어노테이션 방식과 패키지·시그니처 방식은 적용 대상을 **코드에 드러내느냐, 규칙으로 일괄 지정하느냐**가 다르다.

| **방식**                       | **장점**                                      | **단점**                                        |
| ------------------------------ | --------------------------------------------- | ----------------------------------------------- |
| **커스텀 어노테이션** (`@annotation`) | 적용 대상이 코드에 보임. 패키지 이동·이름 변경에 안전 | 붙이는 것을 잊으면 조용히 미적용                |
| **패키지·시그니처** (`execution`, `within`) | 코드 수정 없이 계층 전체에 일괄 적용 | 이름 규칙이 바뀌면 깨지고, 의도치 않은 메서드가 포함되기 쉬움 |

서비스 계층 전체의 로깅·측정처럼 **계층 규칙**이면 패키지 기반, `@Timed`·`@Retry`처럼 **일부 메서드만 선택**하려면 어노테이션 기반이 맞다. 스프링 문서는 좋은 포인트컷에 메서드 종류를 고르는 지시자(`execution`)와 범위를 좁히는 지시자(`within`)를 **함께** 쓰고, 작은 이름 붙은 포인트컷을 조합하라고 권한다.

**표현식이 너무 넓을 때**

| **결과**                          | **이유**                                                              |
| --------------------------------- | --------------------------------------------------------------------- |
| **불필요한 빈까지 프록시 생성**   | 매칭되는 빈마다 프록시 객체가 만들어져 기동 시간과 메모리가 늘어남    |
| **프록시 제약에 걸림**            | `final` 클래스는 프록시를 만들 수 없고, `final` 메서드는 Advice에서 조용히 빠짐 |
| **의도치 않은 동작**              | getter·내부용 메서드에도 로깅·권한 검사·재시도가 실행되고 다른 Aspect와 순서가 얽힘 |

**적용 확인과 점검 순서**

1. AspectJ가 클래스패스에 있는가 (Boot는 있으면 자동 활성화)
2. 대상이 스프링 빈인가 (`new`로 만든 객체는 대상이 아님)
3. 프록시가 만들어졌는가 — `AopUtils.isAopProxy(bean)`, 클래스 이름의 `$$SpringCGLIB`
4. 외부에서 호출했는가 (4절 self-invocation)
5. 프록시가 가로챌 수 있는 메서드인가 (가시성·`final`, 8절)
6. 포인트컷 표현식이 그 메서드와 매칭되는가 (패키지 경로, 어노테이션 타입)

```java
@SpringBootTest
class OrderServiceAopTest {
    @Autowired OrderService service;

    @Test
    void 프록시가_적용된다() {
        assertThat(AopUtils.isAopProxy(service)).isTrue();
    }
}
```

> 💡 단위 테스트에서 `new OrderService()`로 만든 객체에는 Aspect가 적용되지 않는다. 적용 여부를 검증하려면 `@SpringBootTest`로 빈을 주입받거나 `AspectJProxyFactory`로 직접 감싸고, Aspect의 효과(로그·메트릭·예외 전파)를 assert한다.

<br>

### 8. 프록시 기반 AOP의 한계와 비용

| **한계**                | **원인**                                                                  | **비고**                              |
| ----------------------- | ------------------------------------------------------------------------- | ------------------------------------- |
| **메서드 실행만 가로챔** | 프록시는 메서드 호출만 중개                                              | 필드·생성자는 AspectJ 위빙            |
| **self-invocation**     | 내부 호출은 `this`(원본)로 가므로 프록시를 거치지 않음                    | 4절                                   |
| **가시성 제약**         | JDK는 인터페이스의 public만, CGLIB는 `public`·`protected`(필요하면 패키지 접근도)를 가로채고 `private`·`final`은 불가 | `@Transactional`은 Spring 6.0부터 CGLIB에서 `protected`·패키지 접근 메서드도 지원 |
| **빈에만 적용**         | `new`로 만든 객체는 프록시가 아님                                         |                                       |
| **초기화 중에는 없음**  | 프록시는 초기화 이후에 만들어지므로 생성자·`@PostConstruct` 안의 호출에는 Advice가 없음 |                       |

**프록시 ≠ 원본이라서 생기는 문제**

- 원본 안에서 `this`를 콜백으로 등록하면 그 참조는 프록시가 아니라 원본이라 Advice가 적용되지 않고, 프록시와 원본을 `==`로 비교하면 `false`다
- JDK 프록시는 인터페이스만 구현하므로 구체 클래스 타입으로 캐스팅하면 `ClassCastException`이 난다. Boot 기본인 CGLIB는 서브클래스라서 둘 다 가능하다
- `getClass()`는 원본이 아니라 `$$SpringCGLIB$$` 서브클래스를 돌려준다. 원본 클래스가 필요하면 `AopUtils.getTargetClass(bean)`을 쓴다

**성능과 주의점**

포인트컷에 매칭되는 빈이 없으면 프록시 자체가 만들어지지 않는다. 매칭되는 빈의 메서드는 Advice 체인을 지나 원본에 위임되고, 같은 빈의 매칭되지 않는 메서드도 프록시를 한 번 거치되 적용되는 Advice는 없다. 프록시 호출 자체의 추가 비용은 이 위임뿐이라 대개 무시할 만하고, 비용은 Advice 안에서 하는 일(동기 로그 I/O 등)에서 생긴다. 그래서 포인트컷은 필요한 메서드만 매칭되도록 좁게 잡는다.

<br>

### 9. 면접·실무 체크포인트

- 스프링 AOP는 **런타임 프록시** 방식이며, AspectJ의 포인트컷 문법만 빌려 쓴다
- JDK Dynamic Proxy는 **인터페이스 기반**, CGLIB는 **서브클래스 기반**이며 Boot는 **CGLIB가 기본값**이다
- 프록시는 **외부 호출만** 가로채므로 `this.method()` 내부 호출에서는 `@Transactional`·`@Cacheable`·`@Async`가 무시된다 → **별도 빈으로 분리**
- 한 Aspect 안의 순서는 Advice 종류가, Aspect 사이의 순서는 `@Order`가 정한다. 낮은 값이 바깥쪽이다
- `@Around`는 `proceed()` 호출과 예외 전파를 책임져야 하고, 가능하면 더 약한 Advice를 쓴다
- 트랜잭션 프록시의 구체적 동작(전파·롤백 규칙)은 **unit05** 참고
