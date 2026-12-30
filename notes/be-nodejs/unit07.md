## 요청 처리 파이프라인

NestJS는 HTTP 요청이 컨트롤러 핸들러에 닿기까지 **미들웨어 → 가드 → 인터셉터 → 파이프 → 핸들러**를 거치고, 어디서든 예외가 나면 **예외 필터**가 받는다. 이 구성요소가 없으면 인증 확인, 입력 검증, 로깅, 에러 응답 형식을 모든 핸들러가 직접 되풀이해야 하고, 라우트 하나에서 빠뜨리면 그 라우트만 뚫린다. 어느 일을 어느 단계에 맡길지 판단하려면 **실행 순서와 책임 경계**를 알아야 한다.

<br>

### 1. 전체 실행 순서

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-nodejs/unit07/pipeline-order.png" width="100%">

그림에서 볼 곳은 오른쪽 빨간 화살표다. 예외가 어느 단계에서 나든 마지막은 예외 필터이고, 예외가 난 지점 **뒤의 단계는 실행되지 않는다**.

| **단계**             | **바인딩 범위 순서**                        | **접근할 수 있는 정보**                 |
| -------------------- | ------------------------------------------- | --------------------------------------- |
| **① 미들웨어** — 요청 전처리 | 전역 → 모듈                                 | `req`, `res`만. **어떤 핸들러인지 모름** |
| **② 가드** — 인가 판단   | 전역 → 컨트롤러 → 메서드                    | `ExecutionContext` (핸들러 메타데이터)  |
| **③ 인터셉터(전)** — 전후 가공 | 전역 → 컨트롤러 → 메서드                | `ExecutionContext` + `CallHandler`      |
| **④ 파이프** — 변환·검증   | 전역 → 컨트롤러 → 메서드 → 파라미터         | 파라미터 값과 메타데이터                |
| **⑥ 인터셉터(후)**   | **메서드 → 컨트롤러 → 전역 (역순)**         | RxJS 스트림                             |
| **⑦ 예외 필터** — 예외를 응답으로 | **메서드 → 컨트롤러 → 전역 (구체적인 것 우선)** | `ArgumentsHost`                  |

순서는 NestJS 공식 요청 수명주기 문서 기준이다. 가드가 인터셉터보다 먼저이므로, 인증에 실패한 요청은 인터셉터의 로깅·캐싱과 파이프의 검증에 도달하지 않는다. **거부할 요청에는 비용을 쓰지 않는** 구조다.

<br>

### 2. 요청 하나를 따라가기

전역 가드(`AuthGuard`), 메서드 가드(`RolesGuard`), 전역·컨트롤러·메서드 인터셉터(G·C·M), `ParseIntPipe`가 모두 로그를 남기는 환경에서 `GET /users/42`를 보낸 결과다.

```
미들웨어      GET /users/42
가드          AuthGuard (전역) 통과 → req.user 설정
가드          RolesGuard (메서드) 통과
인터셉터 G 전
인터셉터 C 전
인터셉터 M 전
파이프        ParseIntPipe "42" → 42
핸들러        findOne(42)
인터셉터 M 후
인터셉터 C 후
인터셉터 G 후
```

전(前)은 전역 → 메서드, 후(後)는 메서드 → 전역이다. 인터셉터가 `next.handle()`로 다음 인터셉터를 감싸는 **양파 구조**라서, 가장 안쪽 M이 응답을 먼저 가공한다. 같은 요청이 실패할 때는 실패 지점마다 도달하는 단계가 달라진다.

| **실패 위치**         | **실행되지 않는 단계**              | **예외 경로**                                        |
| --------------------- | ----------------------------------- | ---------------------------------------------------- |
| 미들웨어에서 예외     | 가드 이후 전부                      | **전역 필터만** (라우트가 정해지기 전)               |
| 가드 거부 (`false`·예외) | 인터셉터·파이프·핸들러           | 인터셉터의 `catchError`를 **거치지 않고** 필터로     |
| `/users/abc` 파이프 실패 | 핸들러                           | 인터셉터 G·C·M 전 로직은 이미 실행, `catchError` → 필터 |
| 핸들러 예외           | 인터셉터의 `map`·`tap` 후처리       | 인터셉터 `catchError` → 필터                         |

> ⚠️ "모든 에러를 인터셉터에서 로깅"하려다 401·403이 빠지는 실수가 흔하다. 가드의 예외는 인터셉터를 거치지 않으므로 에러 로깅은 필터에서 해야 한다.

<br>

### 3. 미들웨어(Middleware)

Express 미들웨어와 같은 `(req, res, next)` 시그니처다. 라우트 매칭 **이전**에 실행되므로 어떤 컨트롤러·핸들러가 처리할지 알 수 없고, 데코레이터 메타데이터도 읽을 수 없다.

```typescript
@Injectable()
export class RequestIdMiddleware implements NestMiddleware {
  use(req: Request, res: Response, next: NextFunction) {
    req.headers['x-request-id'] ??= randomUUID();
    next(); // 호출하지 않으면 요청이 응답 없이 멈춤
  }
}

export class AppModule implements NestModule {
  configure(consumer: MiddlewareConsumer) {
    consumer
      .apply(RequestIdMiddleware)
      .exclude('health')        // 일부 경로만 제외
      .forRoutes(UsersController); // 또는 경로 문자열
  }
}
```

- **적용 범위**: `forRoutes()`에는 경로 문자열·컨트롤러 클래스, `exclude()`에는 제외할 경로를 줘서 일부 경로에만 적용한다
- **전역 등록**: `app.use()`에 넘기는 전역 미들웨어는 DI 컨테이너에 접근할 수 없어 함수형으로 쓴다. DI가 필요하면 클래스 미들웨어를 `configure()`로 모듈에 바인딩한다
- **예외 경로**: 미들웨어에서 던진 예외도 예외 계층으로 가지만, 라우트 핸들러가 정해지기 전이라 **전역 필터만** 적용된다
- **적합한 일**: 요청 ID 부여, 원시 바디 파싱, 압축, `helmet` 같은 Express 생태계 통합
- **부적합한 일**: 핸들러별 권한 판단(메타데이터를 모름), 응답 변환(핸들러 결과에 접근 불가)

> 💡 면접에서 "미들웨어와 가드의 차이"를 물으면 **`ExecutionContext` 유무**로 답한다. 미들웨어는 Express 호환용 저수준 훅이고, 가드는 어떤 핸들러가 실행될지 알기 때문에 데코레이터 기반의 선언적 인가가 가능하다.

<br>

### 4. 가드(Guard)와 인증 로직의 위치

가드의 `canActivate()`가 `true`면 통과, `false`면 `ForbiddenException`(403), 예외를 던지면 그 예외가 필터로 간다. 인증(JWT 검증)을 라우트마다 넣지 않고 파이프라인 한 곳으로 모으는 이유는 **빠뜨릴 수 없게 만들기 위해서**다. 정책이 바뀌어도 한 곳만 고치면 된다. 모으는 위치는 둘 중 하나다.

| **기준**         | **미들웨어에서 인증**                  | **가드에서 인증**                              |
| ---------------- | -------------------------------------- | ---------------------------------------------- |
| 적용 단위        | 경로 패턴 (`forRoutes`·`exclude`)      | 전역 등록 + 핸들러·클래스 데코레이터           |
| 예외 처리        | 전역 필터만                            | 메서드 → 컨트롤러 → 전역 필터                  |
| 공개 라우트 지정 | 경로 문자열로 제외                     | `@Public()` 같은 메타데이터를 `Reflector`로 읽음 |

가드는 **기본은 거부하고 공개할 곳만 표시**할 수 있어, 새 라우트를 추가해도 실수로 열리지 않는다. 그래서 인증과 인가는 가드에 두는 것이 관례다.

```typescript
@Injectable()
export class AuthGuard implements CanActivate {
  constructor(private jwt: JwtService, private reflector: Reflector) {}

  async canActivate(ctx: ExecutionContext): Promise<boolean> {
    const isPublic = this.reflector.getAllAndOverride<boolean>(
      'isPublic', [ctx.getHandler(), ctx.getClass()]);
    if (isPublic) return true;

    const req = ctx.switchToHttp().getRequest<Request>();
    const [type, token] = req.headers.authorization?.split(' ') ?? [];
    if (type !== 'Bearer' || !token) throw new UnauthorizedException();
    try {
      req['user'] = await this.jwt.verifyAsync(token); // 뒤로 넘김
    } catch {
      throw new UnauthorizedException(); // 401
    }
    return true;
  }
}
// 등록: { provide: APP_GUARD, useClass: AuthGuard }
```

검증한 사용자 정보는 `req.user`에 붙여 뒤 단계로 넘긴다. 같은 요청 객체를 모든 단계가 공유하므로, 뒤의 가드·인터셉터·핸들러가 읽을 수 있다. 핸들러에서는 `req`를 직접 꺼내는 대신 `createParamDecorator`로 만든 `@CurrentUser()` 같은 파라미터 데코레이터로 읽는 것이 깔끔하다.

**자주 하는 실수**

- 미들웨어에서 `next()`를 빠뜨림 — 요청이 응답 없이 멈춘다
- `RolesGuard`가 `AuthGuard`보다 먼저 실행됨 — `req.user`가 비어 있다. 전역 가드가 컨트롤러 가드보다 먼저 돌고, `@UseGuards(A, B)`는 나열 순서대로 실행된다
- `x-user-id` 같은 클라이언트 헤더를 그대로 신뢰함 — 서명 검증을 통과한 토큰의 payload만 사용자 정보로 쓴다
- 인증 실패(401)와 권한 부족(403)을 구분하지 않음 — `false` 반환은 403이므로 인증 실패는 `UnauthorizedException`을 던진다

인가는 같은 방식으로 `@Roles('admin')` 같은 메타데이터(`SetMetadata`)를 `Reflector.getAllAndOverride`로 읽는다. 메서드 → 클래스 순으로 조회하고, `req.user.roles`와 비교해 `false`(403)를 돌려준다.

> ⚠️ 전역 가드를 `app.useGlobalGuards()`로 등록하면 모듈 바깥에서 인스턴스를 만들기 때문에 의존성을 주입받지 못한다(`JwtService`를 쓰는 `AuthGuard` 같은 경우). DI가 필요하면 `APP_GUARD` 토큰으로 모듈에 등록한다.

<br>

### 5. 인터셉터(Interceptor)

인터셉터는 핸들러 실행을 감싸 **전과 후 모두**에 개입하고, 핸들러가 반환한 값을 받아 가공할 수 있다. `intercept(ctx, next)`에서 `next.handle()`을 호출하면 RxJS `Observable`이 반환되고, 여기에 연산자를 붙여 응답을 가공한다.

```typescript
@Injectable()
export class LoggingInterceptor implements NestInterceptor {
  intercept(ctx: ExecutionContext, next: CallHandler) {
    const started = Date.now();            // (전) 핸들러 실행 전
    return next.handle().pipe(             // 핸들러 호출
      map((data) => ({ success: true, data })), // (후) 응답 통일
      timeout(5000),                       // 5초 초과 시 TimeoutError
      catchError((err) => throwError(() =>
        err instanceof TimeoutError ? new RequestTimeoutException() : err)),
      tap(() => console.log(`${Date.now() - started}ms`)),
    );
  }
}
```

- **적합한 일**: 응답 포맷 통일, 실행 시간 로깅, 캐시(`CacheInterceptor`), 타임아웃, 민감 필드 제거(`ClassSerializerInterceptor`)
- `next.handle()`을 호출하지 않고 `of(cachedValue)`를 반환하면 핸들러를 건너뛰고 즉시 응답한다(캐시 히트)
- `catchError`는 `next.handle()` 아래에서 난 예외, 즉 **파이프와 핸들러의 예외**만 잡는다. 가드는 `next.handle()` 호출 전이라 범위 밖이다

<br>

### 6. 파이프(Pipe)

파이프는 핸들러 **파라미터 단위**로 동작하며 **변환**(`"42"` → `42`)과 **검증**(조건 미달이면 `BadRequestException`)을 맡는다.

```typescript
@Get(':id')
findOne(@Param('id', ParseIntPipe) id: number) {} // "abc" → 400

app.useGlobalPipes(new ValidationPipe({
  whitelist: true,            // DTO에 검증 데코레이터 없는 속성 제거
  forbidNonWhitelisted: true, // 그런 속성이 오면 예외
  transform: true,            // 요청 값을 DTO 인스턴스·기본 타입으로 변환
}));

export class CreateUserDto {
  @IsEmail() email: string;
  @Length(8, 64) password: string;
}
```

- DTO 검증, 타입 변환, ID 존재 확인(`:id`로 받은 값이 저장소에 있는지 보고 없으면 404)은 파이프에 적합하다. 파라미터 값 하나를 받아 변환하거나 거부하는 일이기 때문이다
- 같은 파라미터에 파이프가 여러 개면 나열 순서대로 값이 흘러간다
- `ValidationPipe`는 **타입 메타데이터**를 보고 검증하므로, DTO를 인터페이스나 제네릭으로 선언하면 TypeScript가 메타데이터를 내보내지 않아 검증이 동작하지 않는다. 구체 클래스를 쓴다
- 가드 뒤에 실행되므로 인증 안 된 요청의 바디를 검증하느라 CPU를 쓰지 않는다

클라이언트 검증은 `curl` 같은 직접 요청으로 우회할 수 있으므로 서버 파이프가 마지막 검증선이다(인젝션 등 공격 유형은 web-security unit02 참고).

**검증 실패 응답**: `ValidationPipe`의 기본 응답은 `400 Bad Request`와 `{ statusCode, error, message: [...] }`(`message`는 배열)이다. 직접 던진 예외는 `message`가 문자열이고, `new HttpException('…', 400)`처럼 만들면 `error` 필드도 없어서 형식이 서로 다르다. 클라이언트가 한 가지 형식만 처리하도록 **예외 필터에서 최종 형식을 통일**한다. 검증 예외의 모양만 바꿀 때는 `exceptionFactory`로 던질 예외를 직접 만들 수 있다.

<br>

### 7. 예외 필터(Exception Filter)

파이프라인 어디서든 던져진 예외를 받아 HTTP 응답으로 바꾼다. 내장 필터는 `HttpException` 계열은 상태 코드·메시지 그대로, 그 외 예외는 **500** `{ statusCode: 500, message: "Internal server error" }`로 응답한다.

```typescript
@Catch() // 비우면 모든 예외, @Catch(HttpException)처럼 타입 지정 가능
export class AllExceptionsFilter implements ExceptionFilter {
  constructor(private readonly logger: Logger) {}

  catch(exception: unknown, host: ArgumentsHost) {
    const ctx = host.switchToHttp();
    const isHttp = exception instanceof HttpException;
    const status = isHttp ? exception.getStatus() : 500;

    if (status >= 500) this.logger.error(exception); // 4xx는 소음
    ctx.getResponse<Response>().status(status).json({
      statusCode: status,
      path: ctx.getRequest<Request>().url,
      message: isHttp ? exception.getResponse() : 'Internal server error',
    });
  }
}
// 등록: { provide: APP_FILTER, useClass: AllExceptionsFilter }
```

- **구체적인 필터가 우선인 이유**: 예외는 던져진 곳에서 바깥으로 올라가는 `try/catch` 중첩과 같다. 가장 가까운 메서드 필터가 먼저 보고, 맞으면 거기서 끝난다(필터에서 필터로 예외를 넘기지 않는다). 그래서 컨트롤러·전역 필터는 실행되지 않는다
- `@Catch(EntityNotFoundError)`처럼 ORM 예외를 도메인 예외로 변환하는 필터를 두면 서비스 계층이 HTTP 예외를 직접 던지지 않아도 된다
- 전역 필터도 `useGlobalFilters()`는 모듈 밖 등록이라 DI가 안 되고, `APP_FILTER`로 등록하면 DI를 쓸 수 있다
- 요청 처리 흐름 밖에서 난 예외(응답 후 실행되는 `setTimeout` 콜백, `await` 없이 버려진 Promise)는 필터까지 오지 않고 프로세스 수준 처리로 넘어간다 → unit08 참고

<br>

### 8. 선택 기준

| **하고 싶은 일**                              | **적합한 위치** | **이유**                                  |
| --------------------------------------------- | --------------- | ----------------------------------------- |
| 요청 ID 부여, 원시 바디 파싱, Express 플러그인 | **미들웨어**    | 라우트와 무관, 가장 먼저 실행             |
| 로그인 여부·역할·소유권 확인                  | **가드**        | 메타데이터 접근, 실패 시 뒤 단계 비용 절감 |
| 응답 포맷 통일, 실행 시간 측정, 캐시, 타임아웃 | **인터셉터**    | 전후 모두 개입, 핸들러 결과 접근          |
| DTO 검증, 타입 변환, ID 존재 확인             | **파이프**      | 파라미터 단위, 변환된 값을 핸들러에 전달  |
| 예외 → 응답 형식 변환, 에러 로깅              | **예외 필터**   | 모든 단계의 예외를 한곳에서 처리          |
| 트랜잭션 경계                                 | **서비스 계층** | 비즈니스 로직의 책임 (인터셉터로 감싸면 범위가 모호해짐) |

> 💡 전역 구성요소에 DI가 필요하면 `APP_GUARD`·`APP_INTERCEPTOR`·`APP_PIPE`·`APP_FILTER` 토큰으로 등록한다. 요청 스코프 가드처럼 프로바이더 스코프가 이 구성요소에 미치는 영향은 unit06 참고.
