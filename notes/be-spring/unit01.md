## IoC/DI와 빈 생명주기

**제어의 역전(IoC, Inversion of Control)**과 **의존성 주입(DI, Dependency Injection)**은 객체의 생성·조립·소멸 책임을 개발자 코드에서 스프링 컨테이너로 넘기는 설계 원칙으로, 스프링의 모든 기능(AOP·트랜잭션·시큐리티)이 이 위에서 동작한다. 컨테이너가 빈(Bean)을 어떤 순서로 만들고 연결하고 폐기하는지 알아야 순환 참조·프록시·스코프 문제를 원인부터 설명할 수 있다.

<br>

### 1. IoC와 DI — 왜 제어를 넘기는가

| **구분** | **의미** | **예시** |
| --- | --- | --- |
| **IoC** | 객체를 누가 만들고 연결하는지의 **제어 흐름을 컨테이너로 역전**하는 원칙 | 서블릿 컨테이너가 `doGet()` 호출, 템플릿 메서드 패턴 |
| **DI** | IoC를 구현하는 기법. 의존 객체를 생성자·세터·필드로 **밖에서 넣어 줌** | 생성자 주입 |

- 전통적인 코드는 `new OrderService(new OrderRepository())`처럼 **사용하는 쪽이 의존 객체를 직접 생성**해서, 구현체가 바뀌면 사용하는 코드도 함께 고쳐야 한다
- 의존 타입을 인터페이스로 선언하고 DI로 구현체를 받으면 구현 교체와 Mock 주입이 쉽고, 객체 조립 코드가 설정 한 곳에 모인다

```java
// 안티패턴: 사용하는 쪽이 구현체를 직접 생성 → 결합도 높음, 테스트 시 교체 불가
public class OrderService {
    private final OrderRepository repository = new JdbcOrderRepository();
}

// 개선: 인터페이스에 의존하고 구현체는 컨테이너가 주입
@Service
public class OrderService {
    private final OrderRepository repository;

    public OrderService(OrderRepository repository) {   // 생성자가 하나면 @Autowired 생략 가능 (Spring 4.3+)
        this.repository = repository;
    }
}
```

> 💡 "IoC와 DI의 차이"는 단골 질문이다. IoC는 **원칙(무엇)**, DI는 **기법(어떻게)**이라고 구분하고, DI 외에도 프레임워크가 내 코드를 호출하는 구조는 모두 IoC라고 답하면 된다.

<br>

### 2. ApplicationContext — 스프링 컨테이너

**BeanFactory**는 빈을 생성·조회하는 최소 기능의 컨테이너이고, **ApplicationContext**는 BeanFactory를 상속하며 메시지 국제화, 이벤트 발행, 환경 변수(`Environment`), 리소스 로딩, AOP 통합을 제공한다. 스프링 부트의 `SpringApplication.run()`이 반환하는 것도 ApplicationContext다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-spring/unit01/container-startup.png" width="100%">

그림에서 볼 것은 ②다. 컨테이너는 객체를 바로 만들지 않고 **BeanDefinition(설계도)**을 먼저 모은다. 그래서 ③에서 설계도를 고칠 수 있고(프로퍼티 값 치환 등), ④에서야 객체가 만들어진다.

- 싱글톤 빈은 기본적으로 **기동 시점에 미리 생성(pre-instantiation)**되므로 설정 오류·순환 참조를 시작 단계에서 바로 발견할 수 있다
- 빈 정의에 `@Lazy`를 붙이면 그 빈이 처음 필요해질 때까지 생성을 미룰 수 있으나, 오류 발견 시점도 함께 늦어진다

**ApplicationContext가 BeanFactory에 더하는 기능**

| **기능** | **쓰는 상황** |
| --- | --- |
| **MessageSource** | 로케일별 메시지 파일(`ResourceBundle` 기반)에서 코드로 문구를 꺼내는 다국어(i18n) 처리 |
| **ApplicationEventPublisher** | 주문 완료 같은 사실을 알리고, 메일·알림 등 후속 처리를 **발행자 코드 수정 없이** 리스너로 분리 |
| **ResourceLoader** | `classpath:`·파일·URL 위치의 자원을 같은 방식으로 읽기 |
| **Environment** | 프로퍼티 값과 활성 프로파일 조회 |

이벤트는 호출 관계를 한 방향으로 끊어 주기 때문에 이후 순환 참조 해결책으로도 쓰인다.

```java
record OrderPlaced(Long orderId) {}

@Service
@RequiredArgsConstructor
public class OrderService {
    private final ApplicationEventPublisher publisher;

    @Transactional
    public void place(Order order) {
        // ... 주문 저장
        publisher.publishEvent(new OrderPlaced(order.getId()));   // 4.2+: ApplicationEvent를 상속하지 않아도 됨
    }
}

@Component
class MailListener {
    @EventListener
    void on(OrderPlaced event) { /* 주문 확인 메일 발송 */ }
}
```

> ⚠️ 리스너는 **기본적으로 동기**로 호출된다. `publishEvent()`는 모든 리스너가 끝날 때까지 블록되고, 리스너는 발행자의 스레드와 트랜잭션 컨텍스트 안에서 실행된다. 느린 후속 작업을 분리하려면 리스너에 `@Async`를 붙이는데, 이때는 리스너 예외가 발행자에게 전달되지 않는다 (unit11 참고).

<br>

### 3. 빈 스코프(Scope)

| **스코프** | **생존 범위** | **비고** |
| --- | --- | --- |
| **singleton** | 컨테이너당 **인스턴스 1개** (기본값) | 상태(필드)를 가지면 스레드 안전성 문제 |
| **prototype** | 조회할 때마다 **새 인스턴스** | 컨테이너는 생성·주입까지만 관리, **소멸 콜백 호출 안 함** |
| **request** | HTTP 요청 하나 (웹) | 요청별 데이터(추적 ID 등) |
| **session** | HTTP 세션 하나 (웹) | 로그인 사용자 정보 |
| **application** | ServletContext 하나 (웹) | 싱글톤과 유사하나 서블릿 컨텍스트 단위 |

**함정: 싱글톤이 prototype을 주입받으면** 주입은 싱글톤이 만들어질 때 **딱 한 번**만 일어난다. 그 뒤로는 같은 인스턴스가 계속 쓰인다.

```java
@Component @Scope("prototype")
class Counter { int n; }

@Service
class FixedService {
    private final Counter counter;                       // 생성 시점에 한 번 주입
    FixedService(Counter counter) { this.counter = counter; }
    int hit() { return ++counter.n; }                    // 호출마다 1 → 2 → 3 (같은 인스턴스)
}

@Service
class FreshService {
    private final ObjectProvider<Counter> provider;      // 조회 시점을 늦춤
    FreshService(ObjectProvider<Counter> provider) { this.provider = provider; }
    int hit() { return ++provider.getObject().n; }       // 호출마다 1 → 1 → 1 (매번 새 인스턴스)
}
```

해결은 두 가지다. 위처럼 `ObjectProvider`로 **꺼내는 시점을 늦추거나**, `@Scope(proxyMode = ScopedProxyMode.TARGET_CLASS)`로 **프록시를 주입**받아 실제 호출 시점에 진짜 빈을 찾게 한다. request 스코프 빈을 싱글톤에 넣을 때도 같은 원리다.

```java
@Component
@Scope(value = "request", proxyMode = ScopedProxyMode.TARGET_CLASS)
public class RequestLogger {
    private final String traceId = UUID.randomUUID().toString();   // 요청마다 다른 값
    public String traceId() { return traceId; }
}
```

> ⚠️ 싱글톤 빈에 요청별 상태를 **인스턴스 필드**로 저장하면 여러 스레드가 같은 객체를 공유하므로 데이터가 뒤섞인다. 싱글톤 빈은 무상태(stateless)로 설계하고, 요청 단위 데이터는 지역 변수·파라미터·request 스코프 빈으로 다룬다.

<br>

### 4. 빈 생명주기 콜백

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-spring/unit01/bean-lifecycle.png" width="100%">

그림에서 볼 것은 ①과 ⑤의 차이다. ①의 생성자가 호출되는 시점에는 원본 객체뿐이고, AOP 프록시는 ⑤에서 BeanPostProcessor가 원본을 감싸 **교체**하면서 만들어진다 (unit02 참고).

같은 빈에 콜백을 여러 방식으로 걸면 순서가 정해져 있다 (같은 메서드 이름이 여러 방식에 걸려 있으면 한 번만 실행된다).

| **단계** | **실행 순서** |
| --- | --- |
| **초기화** | `@PostConstruct` → `InitializingBean.afterPropertiesSet()` → `@Bean(initMethod)` |
| **소멸** | `@PreDestroy` → `DisposableBean.destroy()` → `@Bean(destroyMethod)` |

- 초기화 작업(캐시 예열, 외부 연결)은 **의존성 주입이 끝난 뒤** 실행돼야 하므로 생성자가 아니라 `@PostConstruct`에서 수행한다
- `@PostConstruct`/`@PreDestroy`는 Spring 6·Boot 3부터 `jakarta.annotation` 패키지를 쓴다 (Jakarta EE 9에서 `javax.annotation`을 대체)
- `@Bean` 메서드로 만든 객체에 public `close()`나 `shutdown()`이 있으면 스프링이 이를 소멸 콜백으로 **자동 추론**해 등록한다 (`AutoCloseable`·`Closeable` 구현체 포함). 원치 않으면 `@Bean(destroyMethod = "")`로 끈다. 스프링 부트가 아니라 Spring Framework의 동작이다

> 💡 프록시가 ⑤에서 만들어진다는 사실이 "생성자 안에서는 왜 `@Transactional`이 동작하지 않는가"의 답이다. 생성자·`@PostConstruct` 시점에는 프록시가 아직 없어 트랜잭션 어드바이스가 끼어들 곳이 없다. 같은 이유로 프록시가 호출을 원본에 위임하면, 원본 안의 `this`는 프록시가 아니라 **원본 자신**이다 (self-invocation은 unit02 참고).

<br>

### 5. 같은 타입의 빈이 여러 개일 때

`PaymentGateway` 하나를 주입받는 곳이 있는데 그 타입 빈이 둘 이상이고 고를 단서가 없으면, 컨테이너는 주입 대상을 정하지 못해 **`NoUniqueBeanDefinitionException`**으로 기동에 실패한다. 이 단서(해결 지표)는 세 가지다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-spring/unit01/candidate-selection.png" width="100%">

| **방법** | **쓰는 기준** | **특징** |
| --- | --- | --- |
| **@Primary** | "대부분 이 구현체를 쓴다"는 **기본값** | 빈 쪽에 한 번 선언, 주입 지점은 그대로 |
| **@Qualifier** | 주입 지점마다 **명시적으로 고르기** | 타입으로 고른 후보를 **좁히는 필터**라 한정자 값을 공유할 수 있음 |
| **이름 일치** | 다른 지표가 없을 때 필드·파라미터 이름과 빈 이름을 비교 | 변수명 변경에 깨지므로 의존하지 않는 편이 안전 |

- 이름 일치는 **다른 지표(qualifier·primary·fallback)가 전혀 없을 때만** 쓰이는 마지막 수단이다
- 실무 기준: 기본 구현이 있으면 `@Primary`, 특정 지점만 예외면 그 지점에 `@Qualifier`를 쓴다. Spring 6.2부터는 반대로 대체 후보에 `@Fallback`을 붙여 우선순위를 낮출 수 있다

**List·Map으로 한꺼번에 주입**

후보를 하나로 고르지 않고 **전부** 받을 수도 있다. `List<T>`·`Set<T>`·배열은 해당 타입의 모든 빈을, `Map<String, T>`는 **빈 이름을 키로** 모든 빈을 받는다. 조건에 따라 구현을 바꾸는 전략 패턴에 맞는다.

```java
public interface DiscountPolicy { int discount(int price); }

@Component("fixDiscount")
class FixDiscount implements DiscountPolicy { /* ... */ }

@Component("rateDiscount")
class RateDiscount implements DiscountPolicy { /* ... */ }

@Service
class DiscountService {
    private final Map<String, DiscountPolicy> policies;   // {"fixDiscount": ..., "rateDiscount": ...}
    DiscountService(Map<String, DiscountPolicy> policies) { this.policies = policies; }

    int apply(String policyName, int price) {
        return policies.get(policyName).discount(price);   // 새 정책 추가 시 이 코드는 수정 불필요
    }
}
```

- 구현체를 새로 추가해도 호출 코드를 고치지 않아 **개방-폐쇄 원칙**에 맞는다
- `List`로 받으면 `Ordered`·`@Order`·`@Priority`로 순서를 정하고, 지정하지 않으면 **빈 등록 순서**를 따른다. 필터 체인처럼 순서가 의미 있을 때 쓴다
- 컬렉션 주입점은 기본적으로 **일치하는 빈이 최소 하나**는 있어야 하며, 없으면 주입에 실패한다 (생성자 주입이 단일 생성자일 때는 빈 컬렉션이 주입될 수 있다)

<br>

### 6. 의존성 주입 방식과 생성자 주입을 쓰는 이유

| **항목** | **생성자 주입** | **세터 주입** | **필드 주입** |
| --- | --- | --- | --- |
| **불변성** | `final` 가능 → **불변 보장** | 불가 | 불가 |
| **필수 의존성** | 생성 시점에 **강제** | 누락 가능 | 누락 시 런타임 NPE |
| **순환 참조** | **기동 시점에 즉시 실패** | 허용 설정 시 잠복 | 허용 설정 시 잠복 |
| **테스트** | `new`로 직접 생성 가능 | 세터 호출 필요 | 리플렉션 필요 |
| **권장 여부** | **권장 (공식 문서 기준)** | 선택적 의존성에 한정 | 테스트 코드 외 비권장 |

생성자 주입을 기본으로 쓰는 이유는 **"잘못된 상태의 객체가 존재할 수 없게 만든다"**로 요약된다. 필드 주입은 `@Autowired`만 붙이면 편하지만 의존 객체 없이도 인스턴스가 만들어져 테스트에서 NPE가 나기 쉽다.

```java
// 필드 주입 (비권장): 의존성이 없는 상태로 생성 가능
@Service
public class PaymentService {
    @Autowired private PaymentGateway gateway;
}

// 생성자 주입 (권장): final로 불변, 롬복으로 생성자 생략 가능
@Service
@RequiredArgsConstructor
public class PaymentService {
    private final PaymentGateway gateway;
}
```

<br>

### 7. 순환 참조(Circular Reference)

A가 B를, B가 A를 필요로 하는 상태다. **인스턴스화와 주입이 분리되어 있는지**에 따라 컨테이너의 대응이 달라진다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-spring/unit01/circular-reference.png" width="100%">

- 생성자 주입은 인스턴스화 자체에 상대 객체가 필요하므로, 생성 중인 A를 다시 요구하는 순간 `BeanCurrentlyInCreationException`으로 **기동이 실패**한다
- 세터·필드 주입은 먼저 빈 객체를 만들어 두고 나중에 채우므로, 미완성 객체의 참조(early reference)를 임시 저장소를 통해 넘겨 순환을 **조용히 풀 수 있다**
- **Spring Boot 2.6부터 순환 참조는 기본 금지**다. 릴리스 노트는 의존 사이클을 끊도록 설정을 고치라고 권고하며, `spring.main.allow-circular-references=true`로 이전 동작(사이클을 자동으로 끊으려 시도)을 되살릴 수 있다
- 금지 이전에는 세터·필드 주입 덕에 순환이 에러 없이 통과했다. 그러나 순환 의존 자체가 한쪽을 **초기화가 끝나기 전에** 상대에게 넘기는 구조이고(공식 문서도 세터로 풀 수는 있으나 권장하지 않는다고 명시), 이를 조용히 허용하면 설계 문제가 드러나지 않는다. 릴리스 노트는 금지 이유를 밝히지 않고 사이클을 끊도록 권고만 한다

> ⚠️ 한쪽 주입 지점에 `@Lazy`를 붙이거나, 세터·필드 주입 순환을 `allow-circular-references=true`로 허용하면 기동은 되지만, 두 클래스가 서로의 책임을 나눠 갖고 있다는 **설계 신호를 무시하는 것**이다. 공통 로직을 제3의 클래스로 추출하거나, 이벤트(`ApplicationEventPublisher`)로 한 방향 의존을 끊는 것이 정석이다.

<br>

### 8. 면접·실무 체크포인트

| **질문** | **핵심 답변** |
| --- | --- |
| **IoC와 DI의 차이는?** | IoC는 제어 흐름을 넘기는 **원칙**, DI는 의존 객체를 외부에서 넣어 주는 **기법** |
| **BeanFactory와 ApplicationContext 차이는?** | ApplicationContext는 BeanFactory에 이벤트·국제화·환경·AOP 통합을 더한 것이고, 싱글톤을 **미리 생성**한다 |
| **초기화·소멸 콜백 순서는?** | 초기화 `@PostConstruct` → `afterPropertiesSet()` → `initMethod`, 소멸 `@PreDestroy` → `destroy()` → `destroyMethod` |
| **싱글톤에 프로토타입을 주입하면?** | 한 번 주입된 인스턴스가 고정됨 → `ObjectProvider`·**스코프 프록시**로 조회 시점을 늦춤 |
| **같은 타입 빈이 여럿이면?** | `NoUniqueBeanDefinitionException` → `@Qualifier` 좁히기 → `@Primary` → 이름 일치 순으로 해소 |
| **전략 패턴에서 구현체를 모두 받으려면?** | `Map<String, T>`(키=빈 이름) 또는 `List<T>`(`@Order`로 정렬)로 주입 |
| **@PostConstruct를 생성자 대신 쓰는 이유는?** | 생성자 시점엔 주입이 끝나지 않았기 때문. 프록시는 초기화 콜백보다도 뒤에 만들어진다 |
| **순환 참조는 어떻게 해결하는가?** | `@Lazy`는 임시방편, 책임 분리·이벤트로 **의존 방향을 한쪽으로** 정리 |
