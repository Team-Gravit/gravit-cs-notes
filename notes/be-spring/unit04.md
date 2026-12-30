## 요청 전후 처리 계층

인증·로깅·인코딩·추적 ID처럼 **모든 요청에 반복되는 처리**를 컨트롤러마다 붙이면 코드가 중복되고 빠뜨리기 쉽다. 스프링 MVC는 이를 컨트롤러 밖에서 처리하는 **필터(Filter)·인터셉터(Interceptor)·ArgumentResolver** 세 지점을 제공한다. 필터는 요청이 스프링에 닿기 전의 서블릿 객체를 다루고, 인터셉터는 "어떤 컨트롤러 메서드가 실행되는가"를 알아야 할 때 쓴다. 두 요구가 달라서 계층이 나뉜다.

<br>

### 1. 세 계층의 위치와 선택 기준

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-spring/unit04/layers-flow.png" width="100%">

요청은 필터 → DispatcherServlet → 인터셉터 → ArgumentResolver → 컨트롤러 순으로 실행되고, 응답은 안쪽에서 바깥쪽으로, 즉 인터셉터 → 필터 순서로 되돌아 나간다. 필터 예외가 `@ControllerAdvice`에 안 잡히는 이유도 이 경계다.

| **계층**             | **실행 위치와 접근 정보**                                                 | **적합한 작업**                          |
| -------------------- | ------------------------------------------------------------------------- | ---------------------------------------- |
| **필터**             | 서블릿 스펙, DispatcherServlet **바깥**. 핸들러를 모르고 Request/Response를 **래퍼로 바꿔 넘길 수 있음** | 인코딩 처리, 본문 재사용(캐싱), 응답 압축, 추적 ID, CORS, 시큐리티 |
| **인터셉터**         | 스프링 MVC, DispatcherServlet **안**. `HandlerMethod`를 알지만 받은 객체를 교체할 수 없음 | 애노테이션 기반 인증·인가 분기, 성능 측정 |
| **ArgumentResolver** | 컨트롤러 메서드 호출 직전에 파라미터 값을 만들 때 실행. `MethodParameter` 접근 | 로그인 사용자·헤더 값 **파라미터 주입**   |

- 스프링과 무관한 전역 처리이거나 DispatcherServlet에 닿기 전에 요청을 차단해야 하면 필터를 쓴다
- 어떤 컨트롤러 메서드가 실행될지 정보를 보고 판단해야 하면 인터셉터를 쓴다
- 서비스 메서드 단위 공통 처리(트랜잭션·캐시)는 이 세 계층이 아니라 AOP다 (unit02 참고)
- 요청이 DispatcherServlet에 도달해 핸들러를 찾는 과정은 unit03 참고

<br>

### 2. 필터(Filter)

- 필터는 서블릿 스펙이라 스프링 MVC를 몰라도 동작한다
- `chain.doFilter()`를 호출하지 않으면 요청이 거기서 끝난다 → 인증 실패 시 직접 응답을 써서 차단할 수 있음
- `chain.doFilter(wrapped, response)`처럼 **래퍼를 넘기면** 이후 계층(다른 필터, 인터셉터, 컨트롤러)이 모두 래퍼를 받는다. 인터셉터는 `preHandle(request, response, handler)`로 받은 객체를 쓸 뿐 다음 단계에 다른 객체를 넘길 방법이 없다
- `OncePerRequestFilter`를 상속하면 `forward` 등으로 같은 요청이 다시 들어와도 필터 로직이 **한 번만** 실행됨
- 스프링 시큐리티의 `FilterChainProxy`도 서블릿 필터 하나로 등록되어 동작함 (unit10 참고)

```java
@Configuration
public class FilterConfig {
    @Bean
    FilterRegistrationBean<TraceIdFilter> traceFilter() {
        var bean = new FilterRegistrationBean<>(new TraceIdFilter());
        bean.addUrlPatterns("/api/*");
        bean.setOrder(Ordered.HIGHEST_PRECEDENCE); // 낮을수록 먼저
        return bean;
    }
}
```

> ⚠️ 필터 클래스에 `@Component`를 붙이면 스프링 부트가 컨테이너에 **자동 등록**한다. 이 필터를 시큐리티 체인에도 넣으면 **컨테이너와 시큐리티 체인에서 두 번** 호출될 수 있다(Spring Security 문서). 경로·순서를 제어하려면 `@Component` 없이 `FilterRegistrationBean`으로 등록하고, 빈이어야 한다면 `FilterRegistrationBean`의 `setEnabled(false)`로 컨테이너 등록을 끈다.

<br>

### 3. 요청 본문(body) 로깅

본문은 스트림이라 **한 번 읽으면 다시 읽을 수 없다.** 필터나 인터셉터에서 `getInputStream()`·`getReader()`로 먼저 읽어 로그를 남기면 컨트롤러의 `@RequestBody`가 읽을 내용이 없어 요청이 실패한다. 인터셉터는 객체를 교체할 수 없으므로 읽는 순간 끝이고, 그래서 필터에서 `ContentCachingRequestWrapper`로 감싼다. 이 래퍼는 **누군가 읽을 때 그 내용을 복사해 둘 뿐**, 스스로 읽지 않는다. 읽기 전에 `getContentAsByteArray()`를 부르면 빈 배열이다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-spring/unit04/body-cache-timeline.png" width="100%">

그림처럼 로그는 `chain.doFilter()`가 **반환된 뒤**(`finally`)에 남긴다. 필터가 감싼 요청이 인터셉터에도 그대로 전달되므로, 인터셉터의 `afterCompletion`에서 `WebUtils.getNativeRequest(request, ContentCachingRequestWrapper.class)`로 래퍼를 꺼내 읽는 것도 가능하다. 시큐리티처럼 뒤쪽 필터가 요청을 다시 감싸면 직접 캐스팅은 실패한다.

```java
public class BodyLoggingFilter extends OncePerRequestFilter {
    private static final int LIMIT = 2048;      // 캐시 상한(byte)

    @Override
    protected boolean shouldNotFilter(HttpServletRequest req) {
        String type = req.getContentType();
        return type == null || !type.startsWith("application/json")
            || req.getRequestURI().startsWith("/api/auth");
    }

    @Override
    protected void doFilterInternal(HttpServletRequest req,
            HttpServletResponse res, FilterChain chain)
            throws ServletException, IOException {
        var wrapped = new ContentCachingRequestWrapper(req, LIMIT);
        try {
            chain.doFilter(wrapped, res);
        } finally {                              // 컨트롤러가 읽은 뒤
            String body = new String(
                wrapped.getContentAsByteArray(), UTF_8);
            log.info("{} body={}", req.getRequestURI(), mask(body));
        }
    }
}
```

모든 본문을 남기면 메모리와 보안 문제가 생기므로 제한한다.

| **위험**                   | **제한 방법**                                                        |
| -------------------------- | -------------------------------------------------------------------- |
| 대용량·파일 업로드         | Content-Type이 JSON인 요청만 대상(multipart 제외), `cacheLimit`으로 복사량 제한 |
| 비밀번호·토큰 등 민감 정보 | 필드 마스킹(`password`, `token` → `***`), 로그인·결제 경로는 아예 제외 |

`cacheLimit`을 넘는 부분은 캐시되지 않는다.

<br>

### 4. 인터셉터(Interceptor)

```java
public class AuthInterceptor implements HandlerInterceptor {

    @Override
    public boolean preHandle(HttpServletRequest request,
            HttpServletResponse response, Object handler) {
        if (!(handler instanceof HandlerMethod hm)) {
            return true;                         // 정적 리소스 등은 통과
        }
        if (hm.hasMethodAnnotation(PublicApi.class)) {
            return true;                         // 메서드 애노테이션 확인
        }
        if (request.getSession(false) == null) {
            throw new UnauthorizedException("로그인이 필요합니다");
        }
        return true;
    }
}

@Configuration
public class WebConfig implements WebMvcConfigurer {
    @Override
    public void addInterceptors(InterceptorRegistry registry) {
        registry.addInterceptor(new AuthInterceptor())
                .addPathPatterns("/api/**")
                .excludePathPatterns("/api/auth/**", "/api/health")
                .order(1);                       // 기본값 0, 낮을수록 먼저
    }
}
```

| **메서드**          | **호출 조건**                                                  | **용도**                      |
| ------------------- | -------------------------------------------------------------- | ----------------------------- |
| **preHandle**       | 컨트롤러 실행 전. `false`를 반환하면 이후 체인이 중단됨        | 인증·인가 확인, 요청 컨텍스트 |
| **postHandle**      | 핸들러가 **정상 실행된 뒤**, 뷰 렌더링 전. 예외가 나면 건너뜀  | 모델 공통 데이터 추가         |
| **afterCompletion** | 응답 완료 후 **예외 여부와 무관하게 항상 호출**되고 예외 객체(`ex`)를 전달받음. 단 `preHandle`이 `true`를 반환한 인터셉터만 | 자원 정리, ThreadLocal 해제   |

여러 인터셉터가 있을 때의 규칙은 다음과 같다.

- 실행 순서는 `order()` 값이 작은 것이 먼저이고, 값이 같으면 보통 **등록한 순서**대로 실행된다
- `preHandle`은 앞에서 뒤로, `postHandle`과 `afterCompletion`은 **뒤에서 앞으로** 호출된다
- `preHandle`이 `false`를 반환하면 컨트롤러와 **모든 `postHandle`이 건너뛰어지고**, `afterCompletion`은 앞서 `true`를 반환한 인터셉터만 역순으로 호출된다. `false`를 반환한 인터셉터 자신은 포함되지 않는다. 예를 들어 A는 `true`, B는 `false`를 반환하면 `A.afterCompletion`만 호출되고 C와 컨트롤러는 실행되지 않는다

- `afterCompletion`의 `ex`는 핸들러에서 던져진 예외인데, `@ControllerAdvice`처럼 예외 리졸버가 이미 처리한 예외는 담기지 않는다
- 핸들러 객체를 받으므로 **"어느 컨트롤러 메서드인가"에 따라 분기**하는 처리에 적합하다
- 인터셉터도 필터도 **빈으로 등록해야** 서비스·리포지토리 등 다른 빈을 주입받을 수 있다. 위 예시처럼 `new`로 만들면 필요한 빈을 생성자로 직접 넘겨야 한다
- 한 요청에서 호출 순서는 `preHandle` → 컨트롤러 → `postHandle` → 뷰 렌더링(뷰 기반일 때) → `afterCompletion`이다
- `postHandle`은 핸들러 실행 뒤·뷰 렌더링 전에 호출되어 `ModelAndView`에 모델을 더하는 용도다. 뷰를 쓰지 않는 `@RestController` 응답의 본문을 바꾸는 데에는 맞지 않는다 (unit03 참고)

<br>

### 5. ArgumentResolver — 커스텀 파라미터 주입

컨트롤러마다 `session.getAttribute("memberId")`를 꺼내 null을 검사하는 코드가 반복된다면, `HandlerMethodArgumentResolver`로 **파라미터 조립 자체를 공통화**한다.

```java
@Target(ElementType.PARAMETER)
@Retention(RetentionPolicy.RUNTIME)
public @interface LoginMember {}

public class LoginMemberResolver implements HandlerMethodArgumentResolver {
    @Override
    public boolean supportsParameter(MethodParameter p) {
        return p.hasParameterAnnotation(LoginMember.class)
            && p.getParameterType().equals(Long.class);
    }

    @Override
    public Object resolveArgument(MethodParameter p,
            ModelAndViewContainer mav, NativeWebRequest req,
            WebDataBinderFactory binder) {
        var request = req.getNativeRequest(HttpServletRequest.class);
        Long id = (Long) request.getSession().getAttribute("memberId");
        if (id == null) throw new UnauthorizedException();
        return id;
    }
}

@GetMapping("/me")                                  // 컨트롤러는 비즈니스만
public MemberResponse me(@LoginMember Long memberId) {
    return memberService.find(memberId);
}
```

- ArgumentResolver는 파라미터 값을 만들어 줄 뿐, 필터·인터셉터처럼 흐름을 막거나 통과시키는 계층이 아니다
- `WebMvcConfigurer.addArgumentResolvers()`로 등록하며, `supportsParameter()`가 `true`인 첫 리졸버가 사용됨
- 인터셉터가 검증한 값을 `request.setAttribute()`로 넘기고 리졸버가 꺼내 쓰는 조합이 흔하다. 두 계층의 역할이 **"차단"과 "주입"**으로 분리된다
- 스프링 시큐리티의 `@AuthenticationPrincipal`도 같은 원리의 리졸버다

<br>

### 6. 요청 추적 ID와 MDC

요청마다 고유한 `traceId`를 로그에 남기려면 **필터**가 가장 알맞다. 필터는 가장 먼저 실행되어 시큐리티 필터와 다른 필터의 로그까지 같은 ID로 묶고, 응답 헤더에도 일찍 실을 수 있다. 인터셉터에서 만들면 DispatcherServlet 앞에서 찍힌 로그에는 ID가 없다.

```java
public class TraceIdFilter extends OncePerRequestFilter {
    @Override
    protected void doFilterInternal(HttpServletRequest req,
            HttpServletResponse res, FilterChain chain)
            throws ServletException, IOException {
        String id = UUID.randomUUID().toString().substring(0, 8);
        MDC.put("traceId", id);                  // 로그 패턴 %X{traceId}
        res.setHeader("X-Trace-Id", id);         // 클라이언트도 ID 확인
        try {
            chain.doFilter(req, res);
        } finally {
            MDC.clear();                         // 반드시 정리
        }
    }
}
```

MDC는 **ThreadLocal** 기반이라 현재 스레드에만 붙고, 두 가지 함정이 있다.

| **상황**                         | **문제**                                                                 | **해결**                                |
| -------------------------------- | ------------------------------------------------------------------------ | --------------------------------------- |
| 요청 종료 후 정리 누락           | 톰캣 스레드는 풀에서 **재사용**되어, 정리하지 않으면 재사용된 스레드에 이전 요청의 `traceId`가 남아 다음 요청의 로그에 찍힐 수 있음 | `finally`에서 `MDC.clear()`             |
| `@Async`·별도 스레드 풀로 작업 위임 | 작업이 다른 스레드에서 실행되어 ThreadLocal 값이 따라가지 않음 → `traceId`가 비어 있음 | 제출 시점에 MDC를 복사해 넘김 |

MDC를 복사해 실행 스레드에 넣는 방법(`TaskDecorator`)과 스레드 풀 설정은 unit11 참고.

<br>

### 7. 예외 처리 경계와 흔한 오해

필터 예외는 DispatcherServlet에 도달하기 전이므로 `@ControllerAdvice`가 잡지 못하고 톰캣의 오류 처리 → `/error` → `BasicErrorController`로 넘어간다. JSON 에러 응답을 주려면 **필터 안에서 직접 `response`에 쓰거나**, 예외를 잡아 `HandlerExceptionResolver.resolveException(req, res, null, e)`에 위임하면 `@ExceptionHandler`를 재사용할 수 있다. 인터셉터 `preHandle`과 리졸버가 던진 예외는 `DispatcherServlet` 안이므로 `@ControllerAdvice`가 처리한다 (unit09 참고).

| **흔한 오해**                              | **실제**                                                                | **대응**                         |
| ------------------------------------------ | ----------------------------------------------------------------------- | -------------------------------- |
| 필터 예외도 `@ControllerAdvice`가 잡는다   | DispatcherServlet 바깥이라 잡히지 않음                                  | 필터에서 직접 응답 또는 리졸버 위임 |
| `afterCompletion`은 항상 호출된다          | `preHandle`이 `true`였던 인터셉터만 호출됨                              | `false`를 반환하기 전에 만든 자원은 그 인터셉터 안에서 직접 정리 |
| `postHandle`에서 자원을 해제해도 된다      | 컨트롤러 예외 시 건너뛰므로 누수됨                                      | 해제는 `afterCompletion`에서     |
| 시큐리티 체인에 넣은 `@Component` 필터는 한 번만 실행된다 | 컨테이너에도 자동 등록되어 두 번 호출될 수 있음 | `@Component`를 빼거나 `setEnabled(false)` |

- 비동기 컨트롤러(`DeferredResult`, `Callable`)는 요청이 다시 디스패치되어 인터셉터 메서드가 **다시 호출**된다. 동시 처리 시작 시점의 훅은 `AsyncHandlerInterceptor.afterConcurrentHandlingStarted()`다

> 💡 "필터와 인터셉터의 차이"에는 **실행 위치·핸들러 접근·객체 교체 가능 여부·예외 처리 범위**를 들고, "인증은 어디에 두나"에는 "시큐리티를 쓰면 필터, 직접 구현하면 인터셉터 + ArgumentResolver 조합"이라고 답하면 된다.
