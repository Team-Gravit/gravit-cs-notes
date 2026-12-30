## 예외 처리와 응답 규약

API 서버에서 예외는 "어디서 잡아 어떤 형식으로 응답할 것인가"가 통일되지 않으면 클라이언트마다 다른 에러 파싱 로직을 갖게 되고, 내부 스택 트레이스가 그대로 노출되는 보안 문제로도 이어진다. 스프링 MVC는 **HandlerExceptionResolver**와 **@ControllerAdvice**로 예외를 한 곳에서 응답으로 변환하는 구조를 제공하므로, 이 위에 **예외 계층·에러 응답 표준·로깅 원칙**을 설계하는 방법을 정리한다.

<br>

### 1. 스프링 MVC의 예외 처리 흐름

컨트롤러(또는 인터셉터·ArgumentResolver)에서 던져진 예외는 `DispatcherServlet`이 잡아 **HandlerExceptionResolver 체인**에 넘긴다. 체인은 순서대로 시도하며, 먼저 처리에 성공한 리졸버의 결과를 응답으로 사용한다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-spring/unit09/resolver-chain.png" width="100%">

| **규칙** | **내용** |
| --- | --- |
| **적용 범위** | `@ExceptionHandler`는 컨트롤러 안에 두면 그 컨트롤러에만, `@ControllerAdvice`에 두면 전역에 적용. 둘 다 매칭되면 **컨트롤러 내부가 우선** |
| **여러 핸들러 매칭** | 한 컨트롤러·한 Advice 안에서는 예외 클래스 계층에서 **가장 가까운(구체적인) 타입**이 선택됨. Advice가 여러 개면 `@Order` 순서로 처리할 수 있는 첫 Advice를 먼저 고르고, 그 안에서만 비교함 |
| **필터 예외** | DispatcherServlet 밖이므로 체인을 타지 않고 바로 `BasicErrorController`로 감 (unit04 참고) |

`ExceptionHandlerExceptionResolver`는 기동 시 `@ControllerAdvice` 빈의 `@ExceptionHandler` 메서드를 예외 타입별로 캐싱해 두고, 예외 발생 시 `@Order` 순서대로 Advice를 살펴 그 예외를 처리할 수 있는 첫 Advice에서 가장 구체적인 핸들러를 골라 호출한다. 이 리졸버가 체인의 **첫 번째**라서 ②·③보다 항상 우선한다.

**값으로 추적하기** — `OrderNotFoundException`(→ `BusinessException`의 자식)이 던져졌고, 전역 핸들러에 `BusinessException`용과 `Exception`용이 둘 다 있는 경우:

| **단계** | **결과** |
| --- | --- |
| ① 리졸버가 핸들러 후보 수집 | `handleBusiness`, `handleUnknown` 둘 다 매칭 |
| ② 예외 클래스와의 거리 비교 | `BusinessException`은 한 단계, `Exception`은 세 단계 위 → `handleBusiness` 선택 |
| ③ 반환값 직렬화 | `ErrorCode.ORDER_NOT_FOUND`의 상태(404)와 본문 |

```json
// HTTP/1.1 404 Not Found
{ "code": "O001", "message": "주문을 찾을 수 없습니다", "timestamp": "2026-12-12T10:00:00", "traceId": "a1b2c3", "errors": [] }
```

<br>

### 2. @RestControllerAdvice

```java
@RestControllerAdvice(basePackages = "com.app.api")   // 범위 제한: basePackages, annotations, assignableTypes
@Slf4j
public class GlobalExceptionHandler {

    @ExceptionHandler(BusinessException.class)
    public ResponseEntity<ErrorResponse> handleBusiness(BusinessException e) {
        log.warn("business error: {}", e.getErrorCode());      // 스택 없이 WARN (6절)
        return ResponseEntity.status(e.getErrorCode().getStatus())
                .body(ErrorResponse.of(e.getErrorCode()));
    }

    @ExceptionHandler(MethodArgumentNotValidException.class)   // @RequestBody @Valid 실패
    public ResponseEntity<ErrorResponse> handleValidation(MethodArgumentNotValidException e) {
        return ResponseEntity.badRequest()
                .body(ErrorResponse.of(ErrorCode.INVALID_INPUT, e.getBindingResult()));
    }

    @ExceptionHandler(Exception.class)                         // 최후 방어선
    public ResponseEntity<ErrorResponse> handleUnknown(Exception e) {
        log.error("Unhandled exception", e);                   // 내부 정보는 로그로만
        return ResponseEntity.internalServerError()
                .body(ErrorResponse.of(ErrorCode.INTERNAL_ERROR));
    }
}
```

- `@RestControllerAdvice` = `@ControllerAdvice + @ResponseBody`. 반환값이 `HttpMessageConverter`로 직렬화됨
- 여러 Advice가 있으면 `@Order`로 우선순위를 정함. 앞선 Advice가 상위 타입(예: `Exception`)을 처리하면 뒤 Advice의 더 구체적인 핸들러는 불리지 않으므로, 범위가 좁은 Advice를 앞에 둠
- `ResponseEntityExceptionHandler`를 상속한 `@ControllerAdvice`는 스프링 MVC 내부 예외 전체와 `ErrorResponseException`을 RFC 9457 본문으로 렌더링하며, 필요한 메서드만 오버라이드할 수 있음

> ⚠️ `Exception.class` 핸들러는 반드시 두되, 원인을 **로그로 남기고 응답에는 일반화된 메시지만** 내보낸다. `e.getMessage()`나 스택 트레이스를 그대로 담으면 내부 테이블명·경로가 노출된다. 또 이 핸들러가 있으면 `@PreAuthorize`가 던진 `AccessDeniedException`이 `ExceptionTranslationFilter`에 닿기 전에 여기서 먼저 잡혀 403 대신 **500**이 될 수 있다(핸들러 매칭 규칙에서 따라오는 추론). 이를 피하려면 별도 핸들러로 403을 내리거나 다시 던져야 한다. URL 인가 실패는 필터 단계의 `ExceptionTranslationFilter`가 처리한다 (unit10 참고).

<br>

### 3. 예외 계층 설계

**비즈니스 예외 하나 + 에러 코드 열거형** 조합이 실무에서 가장 흔하다. 예외 클래스를 무한히 늘리지 않으면서 상태 코드·메시지를 한 곳에서 관리할 수 있다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-spring/unit09/exception-hierarchy.png" width="100%">

```java
@Getter
@RequiredArgsConstructor
public enum ErrorCode {
    INVALID_INPUT(HttpStatus.BAD_REQUEST, "C001", "입력값이 올바르지 않습니다"),
    ORDER_NOT_FOUND(HttpStatus.NOT_FOUND, "O001", "주문을 찾을 수 없습니다"),
    INSUFFICIENT_STOCK(HttpStatus.CONFLICT, "O002", "재고가 부족합니다"),
    DUPLICATE_ORDER(HttpStatus.CONFLICT, "O003", "이미 처리된 주문입니다"),
    INTERNAL_ERROR(HttpStatus.INTERNAL_SERVER_ERROR, "S001", "일시적인 오류가 발생했습니다");

    private final HttpStatus status;
    private final String code;
    private final String message;
}

@Getter
public class BusinessException extends RuntimeException {     // 런타임 → 트랜잭션 롤백 (unit05)
    private final ErrorCode errorCode;

    public BusinessException(ErrorCode errorCode) {
        super(errorCode.getMessage());
        this.errorCode = errorCode;
    }

    public BusinessException(ErrorCode errorCode, Throwable cause) {   // 원인 보존 (5절)
        super(errorCode.getMessage(), cause);
        this.errorCode = errorCode;
    }
}
```

| **원칙** | **이유** |
| --- | --- |
| **`RuntimeException` 기반** | 서비스 시그니처가 `throws`로 오염되지 않고 `@Transactional` 기본 롤백 규칙에 맞음 |
| **에러 코드는 상태 코드보다 세밀하게** | HTTP 404 하나로는 "주문 없음"과 "회원 없음"을 구분할 수 없어 `O001` 같은 애플리케이션 코드를 둠 |
| **클래스는 필요할 때만 세분화** | 상태 코드는 `ErrorCode`가 정하므로 `OrderNotFoundException`은 호출부 가독성이 필요할 때만 만듦 |
| **흐름 제어에 예외를 쓰지 않음** | 존재 여부 확인은 `Optional`·`boolean` 반환으로 |

<br>

### 4. 에러 응답 표준화

```java
@Getter
@Builder
public class ErrorResponse {
    private final String code;                   // 애플리케이션 에러 코드 ("O001")
    private final String message;                // 사용자에게 보여줄 메시지
    private final LocalDateTime timestamp;
    private final String traceId;                // 로그와 연결하는 키 (6절)
    private final List<FieldError> errors;       // 검증 실패 시 필드별 상세, 없으면 빈 배열

    public static ErrorResponse of(ErrorCode c) { return of(c, List.of()); }

    public static ErrorResponse of(ErrorCode c, BindingResult br) {
        return of(c, br.getFieldErrors().stream()
                .map(fe -> new FieldError(fe.getField(),
                        String.valueOf(fe.getRejectedValue()), fe.getDefaultMessage()))
                .toList());
    }

    private static ErrorResponse of(ErrorCode c, List<FieldError> errors) {
        return ErrorResponse.builder().code(c.getCode()).message(c.getMessage())
                .timestamp(LocalDateTime.now()).traceId(MDC.get("traceId"))
                .errors(errors).build();
    }

    public record FieldError(String field, String value, String reason) {}
}
```

| **항목** | **자체 표준 (ErrorResponse)** | **Problem Details (RFC 9457)** |
| --- | --- | --- |
| **형식** | 팀이 정의한 JSON | `type`, `title`, `status`, `detail`, `instance` 표준 필드 + 확장 필드 |
| **Content-Type** | `application/json` | `application/problem+json` |
| **스프링 지원** | 직접 구현 | Spring 6.0부터 `ProblemDetail`·`ErrorResponse`. Boot는 `spring.mvc.problemdetails.enabled=true` |

RFC 9457은 RFC 7807을 대체한 최신 명세이고 스프링 문서도 9457을 따른다. 사내 규약이 이미 있으면 자체 표준, 신규·외부 공개 API면 Problem Details를 고른다.

```java
@ExceptionHandler(BusinessException.class)
public ProblemDetail handleBusiness(BusinessException e) {
    ProblemDetail p = ProblemDetail.forStatusAndDetail(
            e.getErrorCode().getStatus(), e.getMessage());
    p.setTitle(e.getErrorCode().name());
    p.setProperty("code", e.getErrorCode().getCode());     // 확장 필드
    return p;
}
```

- **HTTP 상태 코드는 의미대로**: 실패를 200으로 보내면서 본문에 `"success": false`를 담으면 캐시·모니터링·클라이언트 처리가 모두 어려워짐
- 성공·실패 응답의 **최상위 구조를 일관되게** 유지하고, 에러 코드 목록을 문서화해 클라이언트와 공유함

<br>

### 5. 검증 예외와 스프링 내부 예외

| **예외** | **발생 상황** | **상태** |
| --- | --- | --- |
| **MethodArgumentNotValidException** | `@RequestBody`·`@ModelAttribute`에 `@Valid` 실패 (`@ModelAttribute` 바로 뒤에 `BindingResult`가 없고, 다른 파라미터에 제약 애노테이션이 없을 때. `BindException`의 하위 클래스) | 400 |
| **HandlerMethodValidationException** | `@RequestParam`·`@PathVariable` 등에 붙은 제약(`@Min`, `@NotBlank`) 실패 (Spring 6.1+) | 400 |
| **ConstraintViolationException** | 컨트롤러·서비스 클래스에 `@Validated`가 있어 AOP 프록시가 검증한 경우 | 400 (서비스 계층이면 500 검토) |
| **HttpMessageNotReadableException** | JSON 문법 오류, 타입 불일치 등 본문을 읽지 못함 | 400 |
| **MissingServletRequestParameterException** | 필수 파라미터 누락 | 400 |
| **HttpRequestMethodNotSupportedException** | 지원하지 않는 HTTP 메서드 | 405 |
| **NoResourceFoundException** | 매핑 없는 경로 (Spring 6.1+) | 404 |

**두 검증 경로는 어디서 갈리는가** — 검증이 실행되는 위치가 달라 예외도 달라진다.

| **구분** | **@RequestBody + @Valid** | **@RequestParam·@PathVariable 제약** |
| --- | --- | --- |
| **검증 시점** | 인자를 만드는 ArgumentResolver 단계 | 메서드 파라미터 제약 검증 (6.1+는 MVC 내장) |
| **예외** | `MethodArgumentNotValidException` | `HandlerMethodValidationException` |
| **클래스에 `@Validated`가 있으면** | 영향 없음 | AOP 프록시 경로로 바뀌어 `ConstraintViolationException` |
| **실패 정보** | 필드 단위 `BindingResult` | 파라미터별 검증 결과 (`visitResults()`로 순회) |

같은 메서드의 다른 파라미터에 `@Min`·`@NotBlank` 같은 제약이 있으면 메서드 검증이 개별 검증을 대신하므로, `@RequestBody @Valid` 검증 실패도 `HandlerMethodValidationException`으로 나온다. 스프링 문서는 시그니처에 따라 둘 중 하나가 나올 수 있으므로 **두 예외를 모두 처리**하라고 안내한다. 6.1+에서 내장 검증을 쓰려면 컨트롤러의 클래스 레벨 `@Validated`를 제거해야 한다.

**검증 이전 단계의 오류** — `HttpMessageNotReadableException`이나 파라미터 누락은 컨트롤러 메서드가 호출되기 전에 던져진다. 핸들러를 만들지 않아도 `DefaultHandlerExceptionResolver`가 400으로 바꿔 주지만 본문이 우리 표준이 아니다. `ResponseEntityExceptionHandler`를 상속하거나 개별 핸들러에서 `ErrorCode.INVALID_INPUT`으로 변환해 형식을 맞춘다. 이때 `e.getMessage()`를 그대로 내리지 않는다. 파싱 예외 메시지에는 Jackson이 만든 내부 타입·필드 정보가 섞이므로 "요청 형식이 올바르지 않습니다" 같은 고정 문구를 쓰고, 필요하면 누락된 파라미터 이름(`getParameterName()`)처럼 **클라이언트가 고칠 수 있는 정보만** 담는다.

- `@ResponseStatus`를 예외 클래스에 붙이면 별도 핸들러 없이 상태가 정해지지만 본문 형식을 제어할 수 없어 표준 응답과 어울리지 않음

<br>

### 6. 인프라 예외 변환과 원인 보존

서비스 경계에서 인프라 예외를 비즈니스 예외로 바꿀 때는 **원인(cause)을 생성자에 넘겨 보존**한다.

```java
try {
    orderRepository.saveAndFlush(order);
} catch (DataIntegrityViolationException e) {
    throw new BusinessException(ErrorCode.DUPLICATE_ORDER, e);   // cause 유지
}
```

cause를 버리면 스택 트레이스가 변환 지점에서 끊겨, 어떤 제약 조건이 어떤 SQL에서 깨졌는지(근본 원인)를 로그에서 복원할 수 없다. 사용자 응답에는 일반화된 메시지만 나가고, 로그에는 `Caused by:` 체인이 남는 것이 목표다.

**DataAccessException 계층** — 스프링은 JDBC·JPA·Hibernate가 던지는 벤더·기술별 저수준 예외를 기술 독립적인 **언체크 `DataAccessException` 계층**으로 변환한다. 덕분에 서비스는 `SQLException`이나 Hibernate 예외 클래스에 의존하지 않고 `DataIntegrityViolationException`처럼 의미 있는 타입으로 분기할 수 있고, 저장 기술을 바꿔도 서비스 코드가 유지된다.

**유니크 위반을 409로** — 동시 요청에서는 "사전 조회 후 저장"이 안전하지 않다.

| **방식** | **동작** | **한계** |
| --- | --- | --- |
| **사전 조회(`exists`) 후 저장** | 두 요청이 동시에 "없음"을 보고 둘 다 INSERT | 경쟁 상태로 중복이 들어가거나 한쪽이 500 |
| **유니크 제약 + 예외 변환** | DB가 하나만 통과시키고 나머지에 `DataIntegrityViolationException` | 예외 시점·종류를 직접 다뤄야 함 |

최종 보장은 **DB 유니크 제약**이 맡고, 위반 예외를 `DUPLICATE_ORDER`(409)로 변환한다. 사전 조회는 흔한 경우를 빨리 거르는 보조 수단으로만 쓴다. 변환 위치도 중요하다. 쓰기 지연으로 INSERT가 flush·커밋 시점에 나가면 예외가 `save()` 호출 줄이 아니라 트랜잭션 종료 시점에 터져 서비스의 `try-catch`에 잡히지 않으므로, 위 코드처럼 `saveAndFlush`로 시점을 앞당기거나 `DataIntegrityViolationException` 핸들러를 전역에 둔다 (unit06 참고). 이때 NOT NULL 위반 등 다른 무결성 오류까지 409로 덮지 않도록 cause 체인의 제약 이름으로 구분한다.

<br>

### 7. 로깅 원칙과 추적

| **원칙** | **내용** |
| --- | --- |
| **한 곳에서 한 번만** | 로그는 예외가 **최종 처리되는 경계**(`@RestControllerAdvice`)에서만 남김. 서비스에서 `log.error` 후 다시 던지면 같은 예외가 계층마다 찍힘 |
| **중간 계층은 던지거나 감싸서 던짐** | 의미를 더하려면 cause를 달아 변환만 하고 로그는 남기지 않음 |
| **예외 객체를 마지막 인자로** | `log.error("msg", e)`로 넘겨야 스택 트레이스가 출력됨 |

예외 성격에 따라 레벨과 대응이 갈린다.

| **구분** | **예시** | **로그·알림** |
| --- | --- | --- |
| **비즈니스 예외** | 재고 부족, 주문 없음 | 정상 동작의 일부 → INFO·WARN, 스택 생략, 알림 없음(비율 급증만 모니터링) |
| **시스템 예외** | NPE, DB 장애, 외부 API 장애 | 코드·인프라 결함 → ERROR + 스택, 알림 대상 |

**응답과 로그 연결** — 에러 응답 하나만 보고 원인을 찾으려면 같은 키가 양쪽에 있어야 한다. 요청 진입점 필터가 요청마다 ID를 만들어 로그 컨텍스트(MDC)에 넣고 에러 응답에 같은 값을 `traceId` 필드로 내려주면, 고객이 받은 `traceId`로 로그를 검색해 스택까지 찾을 수 있다 (common-server unit12 참고).

<br>

### 8. 흔한 안티패턴

```java
// 안티패턴 ①: 컨트롤러마다 try-catch → 중복, 누락, 형식 불일치
@GetMapping("/{id}")
public ResponseEntity<?> find(@PathVariable Long id) {
    try {
        return ResponseEntity.ok(orderService.find(id));
    } catch (Exception e) {
        return ResponseEntity.status(500).body(e.toString());      // 내부 예외 정보 노출
    }
}

// 개선: 컨트롤러는 정상 흐름만, 예외는 @RestControllerAdvice가 표준 형식으로 변환
@GetMapping("/{id}")
public OrderResponse find(@PathVariable Long id) {
    return orderService.find(id);                                  // 없으면 OrderNotFoundException
}
```

- **②** 서비스에서 예외를 잡아 `null`을 반환 → 호출자가 NPE로 실패 원인을 잃음
- **③** 필터(JWT 검증 등)의 예외를 `@ControllerAdvice`가 잡을 거라 기대 → 필터는 체인 밖이므로 `HandlerExceptionResolver`에 직접 위임하거나 필터 안에서 응답을 써야 함 (unit04·unit10 참고)
- **④** 체크 예외를 던지면서 `@Transactional` 롤백을 기대 → 기본은 커밋됨 (unit05 참고)
- **⑤** 예외를 잡아 새 예외를 던지면서 cause를 빼먹음 → 근본 원인이 로그에서 사라짐

> 💡 "예외 처리 전략을 어떻게 설계했는가"는 프로젝트 경험 질문으로 자주 나온다. **"런타임 기반 BusinessException + ErrorCode enum + @RestControllerAdvice + 표준 ErrorResponse"** 네 가지를 구조로 설명하고, 인프라 예외 변환(cause 보존), 한 곳에서 한 번 로깅, traceId 연결, 필터 예외와 최후 방어선까지 언급하면 충분하다.

<br>

### 9. 정리

- 예외는 `HandlerExceptionResolver` 체인이 처리하며 `@ExceptionHandler`가 **첫 번째**로 시도된다. 필터 예외는 체인 밖이다
- 전역 핸들러는 `@RestControllerAdvice`에 두고, 컨트롤러는 정상 흐름만 작성한다
- 예외는 **`RuntimeException` 기반 + ErrorCode enum**으로 설계하고, 인프라 예외는 cause를 달아 변환한다
- 검증 예외는 `MethodArgumentNotValidException`과 `HandlerMethodValidationException`(필요 시 `ConstraintViolationException`)을 모두 처리한다
- 응답은 일관된 구조로 표준화하고 `traceId`로 로그와 연결한다. 신규 API는 RFC 9457 `ProblemDetail`을 검토한다
- 동시성 중복은 DB 유니크 제약이 최종 방어선이고, 로그는 경계에서 한 번만 남긴다
