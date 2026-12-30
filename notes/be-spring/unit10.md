## 인증·인가 필터 체인

스프링 시큐리티는 컨트롤러가 아니라 **서블릿 필터 체인**에서 인증(Authentication, 누구인가)과 인가(Authorization, 무엇을 할 수 있는가)를 처리한다. 컨트롤러·인터셉터에서 직접 검사하면 핸들러 매핑이 끝난 뒤에야 실행되고 엔드포인트마다 검사가 흩어져 누락되기 쉽다. 필터 체인은 모든 요청의 맨 앞에서 정책을 한 곳에 모은다. 필터 순서와 인증 정보의 저장 위치, 직접 만든 필터의 자리를 알아야 "로그인이 됐는데 403이 난다", "필터가 두 번 실행된다", "preflight가 401로 막힌다" 같은 문제를 구조적으로 풀 수 있다.

| **궁금한 것** | **절** |
| --- | --- |
| 필터 순서, 인증 정보 저장 위치 | 1~3 |
| JWT 필터 배치, 인가 | 4, 5 |
| CORS, 비밀번호 저장 | 6, 7 |

<br>

### 1. 전체 구조 — DelegatingFilterProxy와 FilterChainProxy

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-spring/unit10/filter-chain-structure.png" width="100%">

| **구성 요소** | **역할** |
| --- | --- |
| **DelegatingFilterProxy** | 서블릿 컨테이너에 등록된 표준 필터. `springSecurityFilterChain` 빈에 위임하는 다리 |
| **FilterChainProxy** | 시큐리티의 진입점. 요청과 매칭되는 **첫 번째 체인 하나**만 적용 |
| **SecurityFilterChain** | 실제 보안 필터 목록. `WebSecurityConfigurerAdapter`는 5.7에서 deprecated, **6.0에서 제거**되어 체인 **빈 등록**만 쓴다 |

체인이 여러 개면 `@Order`로 순서를 정한다. `securityMatcher`가 없는 체인은 모든 요청에 매칭되므로 맨 뒤에 둔다.

```java
@Bean
@Order(1)
public SecurityFilterChain apiChain(HttpSecurity http,
        JwtAuthenticationFilter jwtFilter) throws Exception {
    http
        .securityMatcher("/api/**")
        .csrf(AbstractHttpConfigurer::disable)
        .cors(Customizer.withDefaults())
        .sessionManagement(s -> s.sessionCreationPolicy(
            SessionCreationPolicy.STATELESS))
        .authorizeHttpRequests(auth -> auth
            .requestMatchers("/api/auth/**").permitAll()
            .requestMatchers("/api/admin/**").hasRole("ADMIN")
            .anyRequest().authenticated())
        .addFilterBefore(jwtFilter,
            UsernamePasswordAuthenticationFilter.class)
        .exceptionHandling(e -> e
            .authenticationEntryPoint(new JsonEntryPoint())    // 401
            .accessDeniedHandler(new JsonDeniedHandler()));    // 403
    return http.build();
}
```

> 💡 Spring Security 6부터 설정은 **람다 DSL**(`.csrf(c -> ...)`)이 표준이다. 구버전 자료의 `.and()` 체이닝은 6.1에서 deprecated되었고 7.0에서 제거되어 람다 DSL이 필수다. `authorizeRequests()`도 `authorizeHttpRequests()`로 대체되었다.

<br>

### 2. 주요 필터 순서

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-spring/unit10/filter-order.png" width="100%">

대표 필터만 추린 순서다. 인증 필터는 자기가 맡은 요청(예: `POST /login`)이 아니면 **그냥 통과**시키고, 인증이 안 된 요청을 최종적으로 막는 것은 **AuthorizationFilter**다.

| **필터** | **하는 일** |
| --- | --- |
| **SecurityContextHolderFilter** | 저장소(세션 등)에서 `SecurityContext`를 지연 로드 |
| **CorsFilter** | `cors()` 설정 시 preflight에 직접 응답 (6절) |
| **CsrfFilter** | 활성화 시 CSRF 토큰 검증 |
| **LogoutFilter** | `/logout` 요청 처리 |
| **UsernamePasswordAuthenticationFilter** | 폼 로그인(`POST /login`) 처리. 커스텀 JWT 필터는 보통 이 앞에 끼운다 (4절) |
| **BasicAuthenticationFilter** | HTTP Basic 인증 처리 |
| **AnonymousAuthenticationFilter** | 인증이 없으면 익명 `Authentication`을 채움 |
| **ExceptionTranslationFilter** | **자기보다 뒤**에서 던진 인증·인가 예외를 401/403으로 변환 |
| **AuthorizationFilter** | `authorizeHttpRequests` 규칙 검사. 5.5에서 도입, 6.0부터 기본이며 `FilterSecurityInterceptor`를 대체 |

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-spring/unit10/denial-routing.png" width="100%">

401과 403을 가르는 기준은 **현재 `Authentication`이 익명인가**다. `ExceptionTranslationFilter`보다 **앞**에 있는 커스텀 필터가 던진 예외는 이 분기를 타지 않고 서블릿 컨테이너로 전파된다(4절).

<br>

### 3. 인증 객체와 저장 위치

| **구성 요소** | **역할** |
| --- | --- |
| **Authentication** | `principal`(사용자), `credentials`(비밀번호 등), `authorities`(권한), `authenticated` 플래그 |
| **SecurityContext** | `Authentication`을 담는 컨테이너 |
| **SecurityContextHolder** | `SecurityContext`를 **ThreadLocal**에 보관하는 정적 접근점 (기본 전략) |
| **SecurityContextRepository** | 요청 사이에 컨텍스트를 **영속화**하는 저장소 |
| **AuthenticationManager** | 인증 요청을 받아 `AuthenticationProvider`에 위임 (`ProviderManager`) |
| **AuthenticationProvider** | 실제 검증 (`DaoAuthenticationProvider` = `UserDetailsService` + `PasswordEncoder`) |

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-spring/unit10/securitycontext-lifecycle.png" width="100%">

| **저장소 구현** | **저장 위치** | **쓰이는 때** |
| --- | --- | --- |
| `HttpSessionSecurityContextRepository` | HTTP 세션 | 폼 로그인 같은 세션 인증 (Stateful) |
| `RequestAttributeSecurityContextRepository` | 요청 속성 | `STATELESS` 설정 시 쓰이며, 한 요청 안에서 디스패치가 바뀌어도 컨텍스트를 유지 |
| `NullSecurityContextRepository` | 저장 안 함 | OAuth처럼 세션과 연결하지 않을 때 |

- 6.x의 기본은 `RequestAttribute`와 `HttpSession`을 함께 쓰는 `DelegatingSecurityContextRepository`다
- `STATELESS`면 세션에 저장하지 않으므로 **매 요청마다 토큰을 검증해 Holder를 채워야** 한다
- 6부터 `SecurityContextHolderFilter`는 컨텍스트를 **읽기만** 하고 자동 저장하지 않는다(`requireExplicitSave`). 폼 로그인 필터는 성공 시 직접 저장하지만, 컨트롤러나 커스텀 필터에서 직접 인증했다면 `saveContext()`를 **명시적으로 호출**해야 세션에 유지된다. 무상태 JWT는 영향이 없다

> ⚠️ `@Async`·`CompletableFuture`·별도 스레드 풀의 코드는 인증 정보를 볼 수 없다. `DelegatingSecurityContextExecutor`(또는 `DelegatingSecurityContextAsyncTaskExecutor`)로 실행기를 감싸 전파한다 (unit11 참고).

<br>

### 4. JWT 필터 구현과 배치

```java
@RequiredArgsConstructor
public class JwtAuthenticationFilter
        extends OncePerRequestFilter {
    private final JwtTokenProvider tokenProvider;
    private final HandlerExceptionResolver resolver;

    @Override
    protected void doFilterInternal(HttpServletRequest req,
            HttpServletResponse res, FilterChain chain)
            throws ServletException, IOException {
        String token = resolveToken(req);   // Bearer xxx
        if (token == null) {
            chain.doFilter(req, res);       // 판단은 인가 단계로
            return;
        }
        try {
            Authentication auth = tokenProvider.authenticate(token);
            SecurityContext ctx =
                SecurityContextHolder.createEmptyContext();
            ctx.setAuthentication(auth);
            SecurityContextHolder.setContext(ctx);
            chain.doFilter(req, res);
        } catch (JwtException e) {
            resolver.resolveException(req, res, null, e);
        }
    }
}
```

- 필터는 `AuthorizationFilter`**보다 앞**에서 Holder를 채워야 한다. 관례적인 자리는 `addFilterBefore(jwtFilter, UsernamePasswordAuthenticationFilter.class)`다
- **토큰이 없으면 예외 없이 통과**시킨다. `permitAll` 경로도 이 필터를 지나므로 여기서 401을 내면 공개 API까지 막힌다
- **잘못된 토큰**(만료·위조)은 `ExceptionTranslationFilter`보다 앞이라 `EntryPoint`를 타지 않는다. `HandlerExceptionResolver`로 `@ControllerAdvice`에 넘기거나 직접 응답을 쓴다 (unit04·unit09 참고)

1절의 체인(`/api/auth/**` 공개, `/api/admin/**`는 ADMIN, 나머지는 인증 필요)으로 요청 몇 개를 따라가 보자.

| **요청** | **필터를 지나며 일어나는 일** | **결과** |
| --- | --- | --- |
| `POST /api/auth/login` 토큰 없음 | JwtFilter 통과 → 익명 채움 → `permitAll` 일치 | 컨트롤러 도달 |
| `GET /api/posts` 토큰 없음 | 익명 → `authenticated()` 불일치 → 거부 → 익명이라 EntryPoint | **401** |
| `GET /api/admin/users` kim(`ROLE_USER`) | Holder=kim → `hasRole("ADMIN")` 불일치 → 거부 → 로그인 사용자라 DeniedHandler | **403** |
| `GET /api/posts` 만료 토큰 | JwtFilter가 `JwtException` → resolver로 위임 (`EntryPoint`는 건너뜀) | Advice가 정한 응답 (보통 401) |
| `GET /api/admin/users` admin 토큰 | Holder=admin → `ROLE_ADMIN` 일치 | 컨트롤러 도달 |

> ⚠️ 필터를 `@Component`로 만들면 스프링 부트가 **서블릿 컨테이너 필터로도 자동 등록**해 체인 안과 밖에 **두 번 등록**된다. 일반 필터는 두 번 실행되고, 위처럼 `OncePerRequestFilter`를 상속하면 두 번째 실행은 건너뛰지만 체인이 맡지 않는 요청에서도 실행된다. `FilterRegistrationBean`으로 `setEnabled(false)`를 주거나, `@Component` 없이 설정 클래스에서 `new`로 만들어 `addFilterBefore`에만 넘긴다.

<br>

### 5. 인가 — URL 규칙과 메서드 보안

| **방식** | **위치** | **적합한 경우** |
| --- | --- | --- |
| **URL 기반** (`authorizeHttpRequests`) | `AuthorizationFilter` | 경로 단위의 굵은 정책 (`requestMatchers(...).hasRole(...)`) |
| **메서드 기반** (`@PreAuthorize`) | 서비스·컨트롤러 메서드 (AOP 프록시) | 리소스 소유자 같은 세밀한 규칙 (`@EnableMethodSecurity`) |

- `hasRole("ADMIN")`은 `hasAuthority("ROLE_ADMIN")`의 단축형이다. 기본 접두사 `ROLE_`을 붙여 비교하므로 `hasAuthority`에는 `ROLE_`을 직접 써야 한다
- `requestMatchers` 규칙은 **위에서 아래로 첫 매칭만** 적용된다
- 메서드 보안은 AOP 프록시라 self-invocation에서 무시된다 (unit02 참고)

**소유자 기반 인가**: URL 규칙은 요청의 메서드와 경로만 보므로 `PUT /api/posts/7`을 보낸 사람이 7번 글의 작성자인지 알 수 없다. 작성자는 DB에 있으므로 조회가 필요한 검사는 메서드 보안으로 옮긴다.

```java
@PreAuthorize("@postPolicy.isOwner(#postId, authentication)")
public void update(Long postId, PostUpdateRequest req) { ... }

@Component("postPolicy")
@RequiredArgsConstructor
public class PostPolicy {
    private final PostRepository postRepository;

    public boolean isOwner(Long postId, Authentication auth) {
        var user = (LoginUser) auth.getPrincipal();
        return postRepository
            .existsByIdAndAuthorId(postId, user.getId());
    }
}
```

`false`면 `AccessDeniedException`이 던져진다. `@ControllerAdvice`가 `Exception` 전체를 잡으면 403이 아닌 다른 응답이 나가므로, 이 예외는 따로 처리하거나 필터까지 올려 보낸다 (unit09 참고).

**인가가 우회되는 사례와 검증**

| **사례** | **왜 뚫리나** | **대응** |
| --- | --- | --- |
| 넓은 규칙이 먼저 | `/api/**` `permitAll`이 `/api/admin/**` 앞이면 첫 매칭만 적용 | 구체적인 규칙을 위에 |
| 규칙에 없는 경로 | 컨트롤러는 `/api/v2/admin/**`인데 규칙은 `/api/admin/**` | 끝에 `anyRequest().authenticated()` 또는 `denyAll()` |
| 경로 표기 변형 | 끝 슬래시·대소문자·확장자 등을 규칙이 컨트롤러와 다르게 해석하면 구멍 | 변형 경로까지 테스트로 고정 |

```java
@Test
void 일반_사용자는_관리자_API가_403() throws Exception {
    mockMvc.perform(get("/api/admin/users")
            .with(user("kim").roles("USER")))
        .andExpect(status().isForbidden());
}

@Test
void 토큰_없으면_401() throws Exception {
    mockMvc.perform(get("/api/posts"))
        .andExpect(status().isUnauthorized());
}
```

<br>

### 6. CORS와 필터 체인

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-spring/unit10/cors-preflight-blocked.png" width="100%">

브라우저는 본 요청 전에 쿠키·`Authorization` 헤더가 없는 `OPTIONS` preflight를 보낸다. 인증 필터가 먼저 보면 미인증으로 거부하므로 **CORS는 인증보다 앞**에서 끝나야 한다(공식 문서도 같은 이유를 든다). `@CrossOrigin`·`WebMvcConfigurer` 같은 MVC 설정만 있으면 처리가 `DispatcherServlet` 안, 즉 `AuthorizationFilter` **뒤**라서 preflight가 401로 막힌다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-spring/unit10/cors-preflight-ok.png" width="100%">

해결은 `.cors(Customizer.withDefaults())`다. `CorsFilter`가 인증 앞에 들어가 preflight에 직접 응답한다. `CorsConfigurationSource` 빈이 없으면 MVC의 CORS 설정을 재사용하고, 빈이 둘 이상이면 자동 설정이 되지 않으므로 체인마다 `.cors(c -> c.configurationSource(...))`로 지정한다. `allowCredentials(true)`는 `allowedOrigins("*")`와 함께 쓸 수 없다. 허용 범위 같은 CORS 자체의 원리는 web-security/unit05를 참고한다.

<br>

### 7. 비밀번호 저장 — PasswordEncoder

`DaoAuthenticationProvider`는 `UserDetailsService`로 사용자를 읽고 `PasswordEncoder`로 비교한다. 가입 시 `encode(raw)`로 저장값을 만들고, 로그인 시 `matches(raw, stored)`로 검증한다. BCrypt·salt·cost 원리와 알고리즘 교체(`DelegatingPasswordEncoder`)는 web-security/unit09를 참고한다.

<br>

### 8. 세션 방식 vs 토큰 방식 — 필터 체인 관점 비교

| **항목** | **세션 (폼 로그인)** | **JWT (무상태)** |
| --- | --- | --- |
| **인증 필터** | `UsernamePasswordAuthenticationFilter` | 커스텀 `JwtAuthenticationFilter` |
| **컨텍스트 저장** | 세션 | 요청마다 재구성, 저장 안 함 |
| **CSRF** | **필요** (쿠키 자동 전송) | 보통 비활성화 (헤더 토큰은 자동 전송 안 됨) |
| **강제 만료** | 세션 무효화로 즉시 | 만료 전까지 유효 → 블랙리스트·짧은 만료 + 리프레시 토큰 |
| **수평 확장** | 세션 공유 저장소(Redis) 필요 | 서버 간 상태 공유 불필요 |

인증 방식 자체의 장단점은 web-security/unit06, 세션 공격은 web-security/unit07, CSRF는 web-security/unit04를 참고한다.

<br>

### 9. 면접·실무 체크포인트

- 체인은 **URL 매칭으로 하나만** 선택되고, 인증 정보는 `SecurityContextHolder`(ThreadLocal)에 담긴다
- 막는 것은 **AuthorizationFilter**, 401/403 변환은 **ExceptionTranslationFilter**(익명이면 401, 아니면 403)다
- JWT 필터는 `AuthorizationFilter`보다 앞에 두고, 토큰이 없으면 통과·잘못됐으면 명시적 401을 응답한다
- 필터를 `@Component`로 두면 **이중 등록**되고, Holder는 다른 스레드로 전파되지 않는다
- preflight는 인증 정보가 없으므로 CORS는 시큐리티 체인의 `CorsFilter`에서 처리하고, `allowCredentials(true)`에는 `*` origin을 쓰지 않는다
- 비밀번호는 `PasswordEncoder`의 `encode`/`matches`로 다룬다 (web-security/unit09 참고)
