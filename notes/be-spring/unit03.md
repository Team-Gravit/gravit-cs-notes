## 요청 처리 흐름

스프링 MVC는 **DispatcherServlet**이라는 단일 서블릿이 모든 HTTP 요청을 받아 컨트롤러를 찾고(HandlerMapping), 호출하고(HandlerAdapter), 결과를 응답으로 변환하는 **프런트 컨트롤러(Front Controller) 패턴**으로 동작한다. 이 흐름을 단계별로 알아야 "`@RequestBody`는 어디서 변환되는가", "404는 누가 던지는가", "인터셉터는 어느 시점에 끼어드는가"에 답할 수 있다.

<br>

### 1. 서블릿 컨테이너와 DispatcherServlet

**서블릿(Servlet)**은 자바 웹 표준의 요청 처리 단위이고, 톰캣 같은 **서블릿 컨테이너**가 소켓 연결·스레드 할당·`HttpServletRequest/Response` 생성을 맡는다. 스프링 이전에는 URL마다 서블릿을 만들어 `web.xml`에 매핑했고, 인코딩·예외·뷰 렌더링 같은 공통 처리가 서블릿마다 중복됐다. DispatcherServlet은 `HttpServlet`을 상속한 **하나의 서블릿**으로 모든 요청을 받고, 실제 처리는 컨트롤러 빈에 위임한다. 공통 처리는 한 곳에, 비즈니스 처리는 컨트롤러에 둔 구조다. 스프링 부트에서는 DispatcherServlet이 자동 설정으로 기본 `/` 경로에 매핑되고, 경로는 `spring.mvc.servlet.path`로 바꿀 수 있다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-spring/unit03/servlet-spring-relation.png" width="100%">

그림에서 볼 것은 두 가지다. 컨테이너가 둘이고 계층이 다르다. 톰캣은 요청 처리에 쓸 **스레드와 Request/Response**를 제공하고, 스프링 컨테이너(ApplicationContext)는 DispatcherServlet이 찾아 호출하는 **빈**을 제공한다. 그리고 이 스레드는 톰캣에서 DispatcherServlet을 거쳐 컨트롤러까지 한 줄로 이어진다.

> 💡 "서블릿 컨테이너와 스프링의 관계"를 물으면, 톰캣이 요청을 받아 **DispatcherServlet(서블릿)**에 넘기고, DispatcherServlet이 **ApplicationContext**에서 컨트롤러 빈을 찾아 호출한다고 답한다. 스레드는 톰캣이 소유하고 스프링은 그 스레드 위에서 동작한다.

요청 하나는 톰캣 스레드 풀의 스레드 하나가 Filter → DispatcherServlet → 컨트롤러까지 메서드 호출로 이어서 처리하고, 호출이 반환돼야 응답이 완성되므로 동기 처리다. 동시에 처리할 수 있는 요청 수는 풀 크기가 상한이고, DB·외부 API를 기다리는 동안에도 스레드가 묶인다. 풀 고갈과 완화책은 unit11, 컨트롤러 싱글톤을 여러 스레드가 공유하므로 필드에 요청별 상태를 두면 안 된다는 점은 unit01 참고.

<br>

### 2. 전체 요청 처리 흐름

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-spring/unit03/dispatch-flow.png" width="100%">

`doDispatch()`가 이 순서를 코드로 구현한 메서드이고, 각 단계는 **인터페이스에 위임**돼 있어 구현체를 바꿀 수 있다. 그림에서 볼 것은 ①~② 두 단계가 "누가, 어떻게 호출할지"를 정한 뒤에야 ③ 이후에 실행이 시작된다는 점, 그리고 예외가 나도 ⑦은 실행된다는 점이다.

요청 하나를 따라가 보자. 인터셉터 호출 규칙(`preHandle`이 `false`일 때의 중단 범위 등)은 unit04 참고. 여기서는 `afterCompletion`이 핸들러 예외와 무관하게 실행된다는 점만 알면 된다. 락·MDC 같은 리소스 정리를 보장하려는 설계다.

```
POST /api/orders   {"productId": 7, "qty": 2}      ← 톰캣 스레드 T1이 처리
① HandlerMapping    OrderController.create + 인터셉터 목록
② HandlerAdapter    RequestMappingHandlerAdapter 선택
④ ArgumentResolver  JSON → OrderCreateRequest(productId=7, qty=2)
   create() 실행 → ResponseEntity 201, 컨버터가 JSON을 응답 본문에 기록
⑤ postHandle        본문은 이미 기록된 뒤
⑦ afterCompletion   예외가 나도 실행
```

예외를 응답으로 바꾸는 과정은 unit09 참고.

> ⚠️ `@ResponseBody` 응답은 ④에서 ReturnValueHandler가 본문을 **이미 기록**한 뒤에 `postHandle`이 호출된다. 그래서 `postHandle`에서 응답 본문을 바꾸려 해도 늦다. 뷰 렌더링은 ⑥에서 일어나므로 모델은 `postHandle`에서 바꿀 수 있다.

<br>

### 3. HandlerMapping — 어떤 컨트롤러가 처리할지 찾기

HandlerMapping은 요청(URL·HTTP 메서드·헤더 등)을 보고 **처리할 핸들러 객체**를 반환한다. 여러 구현체가 우선순위 순서로 등록돼 있고, 먼저 매칭된 것이 요청을 처리한다.

| **구현체** | **매핑 기준** | **대표 대상** |
| --- | --- | --- |
| **RequestMappingHandlerMapping** | `@RequestMapping` 계열 애노테이션 | `@Controller`·`@RestController` 메서드 (**HandlerMethod**) |
| **BeanNameUrlHandlerMapping** | 빈 이름이 URL 패턴(`/hello`) | 레거시 `Controller` 인터페이스 구현체 |
| **SimpleUrlHandlerMapping** | 명시적 URL → 핸들러 | 정적 리소스(`ResourceHttpRequestHandler`) 등 |

- 반환값은 핸들러 하나가 아니라 **HandlerExecutionChain**이며, 매칭된 인터셉터 목록이 함께 들어 있다
- `RequestMappingHandlerMapping`은 기동 시 모든 `@RequestMapping` 메서드를 스캔해 `RequestMappingInfo → HandlerMethod` 맵을 만든다. 요청마다 클래스를 훑는 대신 이 맵에서 찾기 위해서다
- 컨트롤러와 정적 리소스는 같은 DispatcherServlet을 거치며 같은 HandlerMapping 목록에서 경쟁한다. 순서는 각 매핑의 `order`(작을수록 먼저)로 정해지고 **앞선 쪽이 이긴다.** 기본값은 `RequestMappingHandlerMapping`이 0, 정적 리소스 매핑이 `Integer.MAX_VALUE-1`이라 컨트롤러가 먼저 매칭되고 정적 리소스는 마지막 후보다. 그래서 `/**` 같은 넓은 컨트롤러 매핑을 두면 정적 파일 요청이 컨트롤러로 가 버린다
- 같은 요청 조건(경로 + HTTP 메서드 + 조건)이 두 메서드에 중복 선언되면 **애플리케이션 시작 시점**에 `IllegalStateException: Ambiguous mapping`으로 실패한다. 기동 때 `RequestMappingInfo` 맵에 등록하면서 이미 다른 메서드가 등록돼 있는지 검사하기 때문이다. 컴파일러는 애노테이션 값의 의미를 모르므로 컴파일 시점에는 드러나지 않는다. 등록 시점에 같지는 않지만 한 요청에 두 패턴이 똑같이 잘 맞는 경우는 요청 시점에 `Ambiguous handler methods mapped for`로 실패할 수 있다
- 경로 매칭은 Spring 5.3에서 도입된 `PathPatternParser`가 Boot 2.6부터 기본값이다. 이전의 `AntPathMatcher`와 달리 `**`를 패턴 **중간에 쓸 수 없다**(Spring 6까지는 끝에만, 7부터는 맨 앞에도 허용). 패턴끼리 구체성을 비교할 때 생기는 모호함을 없애기 위해서다. 예전 방식은 `spring.mvc.pathmatch.matching-strategy=ant-path-matcher`로 되돌린다

```java
@RestController
@RequestMapping("/api/orders")
public class OrderController {

    // RequestMappingInfo: GET + /api/orders/{id} + produces=application/json
    @GetMapping(value = "/{id}", produces = MediaType.APPLICATION_JSON_VALUE)
    public OrderResponse find(@PathVariable Long id) {   // 이 메서드 자체가 HandlerMethod
        return orderService.find(id);
    }
}
```

URL은 있는데 HTTP 메서드가 맞지 않으면 `HttpRequestMethodNotSupportedException`이 던져지고 `DefaultHandlerExceptionResolver`가 **405**로 바꾼다. 본문 `Content-Type`을 처리할 컨버터가 없으면 `HttpMediaTypeNotSupportedException`이 **415**가 된다.

> ⚠️ 매칭되는 핸들러가 없으면 기본적으로 404 응답이 나간다. Spring 6.1부터는 `throwExceptionIfNoHandlerFound`가 기본 `true`(deprecated)라서 핸들러가 없으면 `NoHandlerFoundException`이, 정적 리소스가 없으면 `NoResourceFoundException`이 던져지고 둘 다 기본 404로 처리된다. 따라서 `@ExceptionHandler`로 직접 잡을 수 있다(6.1에서 `ResourceHttpRequestHandler`가 `sendError(404)` 대신 `NoResourceFoundException`을 던지도록 바뀌었다). 6.1 이전의 스프링 부트에서는 `spring.mvc.throw-exception-if-no-handler-found=true`를 설정하고, 모든 경로를 받는 정적 리소스 매핑(`/**`)도 꺼야(`spring.web.resources.add-mappings=false`) `NoHandlerFoundException`을 받을 수 있었다.

<br>

### 4. HandlerAdapter — 찾은 핸들러를 어떻게 호출할지

핸들러의 형태가 제각각(애노테이션 메서드, `Controller` 인터페이스, `HttpRequestHandler`)이라 DispatcherServlet이 직접 호출하지 않는다. **어댑터 패턴**으로 호출 방법을 추상화해서, 등록된 어댑터를 순회하며 `supports(handler)`가 `true`인 것을 골라 `handle()`을 호출한다. 핸들러 종류가 늘어도 DispatcherServlet 코드는 바뀌지 않는다.

| **구현체** | **지원 핸들러** | **비고** |
| --- | --- | --- |
| **RequestMappingHandlerAdapter** | `HandlerMethod` | **애노테이션 컨트롤러 전용**, 가장 복잡·중요 |
| **HttpRequestHandlerAdapter** | `HttpRequestHandler` | 정적 리소스, 서블릿 스타일 핸들러 |
| **SimpleControllerHandlerAdapter** | 레거시 `Controller` | `ModelAndView` 반환 |

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-spring/unit03/handler-adapter-handle.png" width="100%">

`handle()`은 등록된 ArgumentResolver를 순회하며 파라미터마다 처리할 수 있는 것을 골라 인자를 조립하고, 조립이 끝나면 컨트롤러 메서드를 **리플렉션으로 호출**한다. 반환값은 같은 방식으로 ReturnValueHandler를 골라 처리한다.

| **파라미터** | **담당 ArgumentResolver** |
| --- | --- |
| `@PathVariable` | `PathVariableMethodArgumentResolver` |
| `@RequestParam` | `RequestParamMethodArgumentResolver` |
| `@RequestBody` | `RequestResponseBodyMethodProcessor` (HttpMessageConverter 사용) |

- 컨트롤러 메서드에 도달하기 전에 `@Valid` 검증도 이 단계(ArgumentResolver 내부)에서 수행되고, 실패하면 `MethodArgumentNotValidException`이 던져진다
- `@RequestBody` JSON 변환의 실제 주체는 **HttpMessageConverter**(`MappingJackson2HttpMessageConverter`)다. 요청의 `Content-Type`과 파라미터 타입을 보고 컨버터를 고른다. 예를 들어 `application/json` 본문을 `OrderCreateRequest`로 받으면 Jackson 컨버터가 선택된다
- ArgumentResolver를 직접 구현해 로그인 사용자 같은 커스텀 파라미터를 주입하는 방법은 unit04 참고

<br>

### 5. 응답 처리 — @ResponseBody vs 뷰 렌더링

| **항목** | **@ResponseBody / @RestController** | **뷰 이름 반환 (@Controller)** |
| --- | --- | --- |
| **반환값 처리** | ReturnValueHandler가 **즉시 응답 본문에 기록** | `ModelAndView`로 DispatcherServlet에 전달 |
| **변환 주체** | **HttpMessageConverter** (JSON·XML·문자열) | **ViewResolver** → `View.render()` |
| **Content-Type** | `Accept` 헤더와 컨버터 협상(Content Negotiation) | 템플릿 엔진이 결정 (`text/html`) |
| **postHandle 시점** | 이미 응답이 쓰인 뒤라 **본문 수정 불가** | 렌더링 전이라 모델 수정 가능 |

뷰 방식에서 **ViewResolver**와 **View**는 역할이 다르다. ViewResolver는 컨트롤러가 반환한 논리 뷰 이름(`"order/detail"`)을 실제 `View` 객체로 **해석**하고, View는 모델을 받아 응답(HTML 등)을 **렌더링**한다. 해석은 이름 → 객체, 렌더링은 객체 → 응답이라는 점에서 단계가 나뉜다.

`@ResponseBody`가 붙으면 ReturnValueHandler가 컨버터로 본문을 직접 쓰고 `ModelAndView`를 만들지 않는다. ViewResolver 단계는 **실행되지 않는다.** 그래서 REST API 서버는 ViewResolver 설정이 필요 없다. 다만 DispatcherServlet의 흐름(⑥)에는 이 자리가 남아 있어서, 두 방식을 섞으면 문제가 생긴다.

| **실수** | **일어나는 일** |
| --- | --- |
| `@RestController`에서 `"order/detail"` 반환 | 뷰 이름이 아니라 **문자열 본문**으로 응답에 기록됨 |
| `@Controller`에서 `@ResponseBody` 없이 문자열 반환 | 뷰 이름으로 취급되어 ViewResolver가 해석을 시도하고, 대응하는 뷰가 없으면 오류 |

```java
// ResponseEntity로 상태 코드·헤더·본문을 명시적으로 제어 (REST API에서 권장)
@PostMapping
public ResponseEntity<OrderResponse> create(@Valid @RequestBody OrderCreateRequest request) {
    OrderResponse created = orderService.create(request);
    return ResponseEntity
            .created(URI.create("/api/orders/" + created.id()))   // 201 + Location 헤더
            .body(created);
}
```

> 💡 `@RestController`는 `@Controller + @ResponseBody`의 조합일 뿐 별도의 처리 경로가 아니다. 같은 HandlerMapping·HandlerAdapter를 거치고 **ReturnValueHandler만 달라진다.**

<br>

### 6. 확장 지점 정리

스프링 MVC의 각 단계는 인터페이스이므로 원하는 지점을 골라 확장할 수 있다. 어떤 문제를 어디서 풀지가 선택 기준이다.

| **하고 싶은 일** | **확장 지점** | **등록 방법** |
| --- | --- | --- |
| **요청/응답 본문 감싸기, 인코딩, 로깅** | `Filter` | `FilterRegistrationBean`, `@Component` |
| **컨트롤러 호출 전후 공통 처리** | `HandlerInterceptor` | `WebMvcConfigurer.addInterceptors()` |
| **컨트롤러 파라미터에 커스텀 객체 주입** | `HandlerMethodArgumentResolver` | `WebMvcConfigurer.addArgumentResolvers()` |
| **JSON 직렬화 방식 변경** | `HttpMessageConverter` | `WebMvcConfigurer.configureMessageConverters()` |
| **예외를 응답으로 변환** | `HandlerExceptionResolver` | `@ControllerAdvice` + `@ExceptionHandler` |
| **CORS 정책** | `CorsConfiguration` | `WebMvcConfigurer.addCorsMappings()` |

<br>

### 7. 정리

- **HandlerMapping**은 "누가 처리할지"(핸들러 + 인터셉터 체인), **HandlerAdapter**는 "어떻게 호출할지"를 정한다
- 파라미터는 **ArgumentResolver**, 반환값은 **ReturnValueHandler**, 본문 변환은 **HttpMessageConverter**, 뷰는 **ViewResolver**가 맡는다
- 요청 전체가 **톰캣 스레드 하나**에서 동기적으로 진행되므로, 대기 시간도 스레드 점유로 이어진다 (unit11 참고)
- 필터·인터셉터·ArgumentResolver 중 무엇을 고를지는 unit04 참고
