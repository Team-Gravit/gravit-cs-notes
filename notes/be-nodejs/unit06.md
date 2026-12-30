## 모듈과 프로바이더 스코프

NestJS는 **모듈(Module)** 단위로 코드를 묶고, **DI(Dependency Injection) 컨테이너**가 **프로바이더(Provider)**의 생성·연결·수명을 맡는다. 서비스가 `new UsersRepository()`로 의존 객체를 직접 만들면 서비스마다 인스턴스가 따로 생겨 캐시와 커넥션이 쪼개지고, 테스트에서 가짜 객체로 바꿀 수도 없다. DI 컨테이너는 이 두 문제를 풀지만, 인스턴스가 몇 개 만들어지는지는 모듈 구성과 스코프에 달려 있다. 이 유닛은 커스텀 프로바이더, 스코프 3종, 인스턴스가 늘어나는 조건, 생명주기 훅, 순환 종속(Circular Dependency)을 다룬다.

<br>

### 1. 모듈과 DI 컨테이너

```typescript
@Module({
  imports: [DatabaseModule],           // 다른 모듈의 export를 가져옴
  controllers: [UsersController],      // HTTP 진입점
  providers: [UsersService, UsersRepository], // 이 모듈이 소유·생성
  exports: [UsersService],             // 다른 모듈에서 쓸 수 있게 공개
})
export class UsersModule {}
```

- 부팅 시 Nest는 모듈 그래프를 순회하며 생성자 파라미터(TypeScript 메타데이터)로 **의존성 그래프**를 만들고 인스턴스를 생성함
- 모듈은 **캡슐화** 단위임. `exports`하지 않은 프로바이더는 다른 모듈에서 주입할 수 없음
- **모듈 자체가 싱글톤**임. 여러 모듈이 같은 모듈을 `imports`해도 그 모듈의 프로바이더는 인스턴스 하나를 공유함 (인스턴스가 늘어나는 경우는 §5)
- `@Global()` 모듈은 `imports` 없이 어디서나 주입되지만, 공식 문서도 전부 global로 만드는 것을 권장하지 않음. 설정·로거 정도에만 쓰고 루트 모듈에서 한 번만 등록함

**모듈 re-export**: `exports`에는 프로바이더뿐 아니라 `imports`한 모듈도 넣을 수 있다.

```typescript
@Module({
  imports: [DatabaseModule, ConfigModule],
  exports: [DatabaseModule, ConfigModule], // CoreModule만 import해도 둘 다 사용 가능
})
export class CoreModule {}
```

- **유용한 경우**: 여러 모듈이 늘 함께 쓰는 기반 모듈(DB, 설정)을 묶어 `imports` 줄을 줄일 때
- **남용의 비용**: 프로바이더가 어느 모듈에서 오는지 `imports`를 따라가도 알 수 없어, 의존 관계를 추적하려면 re-export 체인을 끝까지 열어 봐야 함. `@Global()`의 불투명함과 같은 문제임

<br>

### 2. 커스텀 프로바이더

**직접 `new` vs DI 컨테이너**

| **항목**      | **직접 `new`**                  | **DI 컨테이너**                       |
| ------------- | ------------------------------- | ------------------------------------- |
| **인스턴스**  | 호출한 곳마다 생성              | 등록 단위로 하나를 공유 (기본)         |
| **구현 교체** | 사용하는 코드를 모두 수정       | 토큰에 다른 구현을 지정                |
| **의존 연결** | 사용처가 생성 순서·설정을 알아야 함 | 생성자의 타입·토큰으로 자동 연결     |

**등록 형태 4종**

```typescript
providers: [
  UsersService,                                  // 클래스 (축약형)
  { provide: 'CONFIG', useValue: { retry: 3 } }, // 값
  { provide: MAILER, useClass: isProd ? SesMailer : ConsoleMailer },
  { provide: 'DB', inject: [ConfigService],
    useFactory: async (cfg) => connect(cfg.get('DB_URL')) },
  { provide: 'Alias', useExisting: UsersService }, // 별칭
]
```

| **형태**        | **선택 기준**                                         | **대표 상황**                          |
| --------------- | ----------------------------------------------------- | -------------------------------------- |
| **`useClass`**  | 같은 토큰에 **다른 구현 클래스**를 꽂을 때             | 환경별 구현(운영 SES / 개발 콘솔 출력) |
| **`useValue`**  | 이미 만들어진 값을 그대로 쓸 때                        | 상수, 설정 객체, 테스트용 목(mock)     |
| **`useFactory`** | 값을 **다른 프로바이더에서 계산**하거나 비동기로 만들 때 | 설정을 읽어 커넥션 생성, 조건부 생성 |
| **`useExisting`** | 새로 만들지 않고 **기존 인스턴스에 별칭**을 줄 때     | 같은 인스턴스를 다른 토큰으로 노출     |

**인터페이스 주입에 토큰이 필요한 이유**: TypeScript 인터페이스는 컴파일 후 사라지므로 Nest가 런타임에 참조할 수 없다. 그래서 문자열·`Symbol` 토큰(또는 추상 클래스)을 `provide`에 쓰고 `@Inject(TOKEN)`으로 받는다.

```typescript
export const MAILER = Symbol('MAILER');
export interface Mailer { send(to: string, body: string): Promise<void>; }

@Injectable()
export class SignupService {
  constructor(@Inject(MAILER) private readonly mailer: Mailer) {}
}
```

소비자는 토큰만 알고 구현 클래스를 모른다. 그래서 환경별 교체는 `provide: MAILER` 한 줄에서, 테스트 교체는 `overrideProvider`로 처리된다.

```typescript
const moduleRef = await Test.createTestingModule({ imports: [AppModule] })
  .overrideProvider(MAILER)
  .useValue({ send: jest.fn() })   // useClass, useFactory도 가능
  .compile();
```

**비동기 `useFactory`가 실패하면**: 팩토리가 반환한 Promise의 값이 곧 프로바이더이므로, reject되면 그것에 의존하는 프로바이더를 만들 수 없다. Nest는 팩토리의 Promise가 resolve될 때까지 의존 클래스 생성을 기다리므로, 부팅이 끝나지 못한다.

- 부팅 코드에서 시작 실패를 잡아 로그를 남기고 `process.exit(1)`로 **빨리 실패**하게 함. 재시작은 프로세스 관리자나 오케스트레이터(unit08 참고)에 맡김
- 외부 시스템이 잠깐 늦게 뜨는 환경이면 팩토리 안에서 횟수·대기 시간 상한을 두고 재시도하고, 끝내 실패하면 `throw`함

<br>

### 3. 프로바이더 스코프 3종

```typescript
@Injectable({ scope: Scope.REQUEST })   // DEFAULT | REQUEST | TRANSIENT
export class RequestContextService {
  constructor(@Inject(REQUEST) private readonly req: Request) {}
  get userId() { return this.req.headers['x-user-id']; }
}
```

| **스코프**      | **인스턴스 생성 시점**         | **적합한 경우**                                        |
| --------------- | ------------------------------ | ------------------------------------------------------ |
| **DEFAULT**     | 앱 부팅 시 한 번 → **앱 전체에 1개** | 대부분의 서비스·리포지토리 (상태 없음, 또는 공유해도 되는 상태) |
| **REQUEST**     | **HTTP 요청마다** 새로 생성, 응답 후 GC | 요청 정보(사용자, 테넌트, 트레이스 ID)를 상태로 가질 때 |
| **TRANSIENT**   | **주입받는 소비자마다** 새로 생성 | 소비자별로 독립 상태가 필요한 유틸 (로거 컨텍스트 등) |

`count++` 필드를 가진 서비스에 요청 3번이 들어오면 스코프별로 이렇게 달라진다.

```
DEFAULT   : 인스턴스 1개, count = 1 → 2 → 3      (요청끼리 공유)
REQUEST   : 인스턴스 3개, count = 1, 1, 1        (요청마다 새로)
TRANSIENT : 소비자 2곳이면 인스턴스 2개, 각자 자기 count
```

- DEFAULT의 필드에 요청별 데이터를 저장하면 다른 사용자의 데이터가 섞임
- TRANSIENT는 한 소비자 안에서는 같은 인스턴스를 유지하고, 소비자끼리는 공유하지 않음
- REQUEST는 요청마다 의존 서브트리를 새로 만들어 **성능 비용**이 있음. 공식 문서는 현재 사용자·테넌트 같은 요청별 값에 `AsyncLocalStorage`도 대안으로 제시함

<br>

### 4. 스코프 버블링(Scope Bubbling)

스코프는 의존 그래프를 따라 **위로 전파**된다. REQUEST 프로바이더에 의존하는 프로바이더는 요청마다 새로 만들어야 하므로 **암묵적으로 REQUEST 스코프가 되고**, 컨트롤러까지 이어진다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-nodejs/unit06/scope-bubbling.png" width="100%">

- 그림에서 `UsersService`는 DEFAULT로 선언했지만 실제로는 요청마다 새로 생성됨. 그 필드 캐시는 요청이 끝나면 사라지고 다음 요청에서 비어 있음
- 반대로 DEFAULT 프로바이더가 TRANSIENT를 주입받는 것은 문제 없음. DEFAULT는 그대로 싱글톤이고, 만들어질 때 받은 전용 인스턴스를 계속 사용함
- **Durable 프로바이더**(`durable: true` + `ContextIdStrategy`)는 "테넌트별로 하나"처럼 요청보다 큰 단위로 REQUEST 인스턴스를 재사용해 비용을 줄임. 전략은 요청이 들어오기 전에 `ContextIdFactory.apply()`로 등록함

> ⚠️ 요청 스코프 프로바이더는 **부팅 시 `app.get(UsersService)`로 꺼낼 수 없다**. 요청 컨텍스트가 없기 때문이며, `moduleRef.resolve(UsersService, contextId)`로 컨텍스트를 지정해 얻어야 한다. 테스트 코드에서 자주 겪는 오류다.

<br>

### 5. 싱글톤이 깨지는 경우

"프로바이더는 싱글톤"이라는 전제가 무너지는 조건을 알면 "왜 캐시가 두 벌인가", "왜 카운터가 초기화되는가"를 빠르게 찾을 수 있다.

| **원인**                                  | **현상**                                      | **해결**                                       |
| ----------------------------------------- | --------------------------------------------- | ---------------------------------------------- |
| **같은 클래스를 여러 모듈 `providers`에 등록** | 등록한 모듈마다 **별도 인스턴스** (모듈은 싱글톤이지만 등록은 각각) | 한 모듈에서만 `providers` + `exports`, 나머지는 `imports` |
| **REQUEST 스코프 의존 (버블링)**           | 싱글톤이라 믿은 서비스가 요청마다 재생성        | 요청 데이터는 별도 REQUEST 프로바이더나 `AsyncLocalStorage`로 분리 |
| **TRANSIENT 선언**                         | 주입받는 곳마다 다른 인스턴스                  | 의도가 아니면 DEFAULT로                         |
| **`useFactory`에 `scope: Scope.TRANSIENT`** | 팩토리가 소비자마다 호출되어 매번 새 객체 생성 | 공유할 값이면 팩토리 밖에서 한 번 만들어 클로저로 반환 |
| **동적 모듈 `forRoot()`를 여러 모듈에서 호출** | 호출마다 별개의 모듈 객체와 프로바이더          | 한 번만 설정해 공유 (아래 참고)                 |

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-nodejs/unit06/provider-instances.png" width="100%">

```typescript
@Module({ providers: [CacheService], exports: [CacheService] })
export class CacheModule {}

@Module({ imports: [CacheModule], controllers: [UsersController] })
export class UsersModule {}   // OrdersModule도 같은 CacheModule을 import
```

**동적 모듈의 인스턴스 규칙**: Nest는 동적 모듈을 기본적으로 **객체 참조**로 구분한다. `forRoot()`나 `register()`를 호출할 때마다 새 `DynamicModule` 객체가 반환되므로, 옵션이 달라도 같아도 호출마다 별개의 모듈과 프로바이더가 생긴다.

| **이름 관례**     | **의도**                                     | **중복 인스턴스 대응**                            |
| ----------------- | -------------------------------------------- | ------------------------------------------------- |
| **`forRoot`**     | 한 번 설정해 여러 곳에서 재사용               | 루트에서 한 번만 호출, 필요하면 공유 모듈에서 re-export |
| **`forFeature`**  | `forRoot` 설정을 쓰되 호출 모듈에 맞게 일부 조정 | 설정을 다시 만들지 않으므로 중복 아님             |
| **`register`**    | 호출한 모듈 전용 설정                         | 모듈마다 따로 갖는 것이 의도                      |

- 반환된 `DynamicModule`을 변수에 담아 여러 모듈에서 import하면 같은 객체이므로 하나로 합쳐짐
- 모듈 ID 생성 방식을 바꾸는 `moduleIdGeneratorAlgorithm` 옵션으로 정의가 같은 동적 모듈을 하나로 합치게 할 수도 있음

> 💡 Node.js의 모듈 캐시(unit04)는 "파일 단위 싱글톤"이고, Nest의 DEFAULT 스코프에서는 같은 클래스를 `providers`에 각각 등록한 모듈 수만큼 인스턴스가 생긴다. 클래스 정의가 하나여도 두 모듈이 각각 등록하면 컨테이너가 `new`를 두 번 호출한다.

<br>

### 6. 생명주기 훅과 종료

프로바이더 클래스에 훅 메서드를 구현하면 Nest가 시점에 맞춰 호출한다.

| **훅**                       | **호출 시점**                                  | **주로 하는 일**                  |
| ---------------------------- | ---------------------------------------------- | --------------------------------- |
| **`onModuleInit`**           | 해당 모듈의 의존성이 해결된 직후                | 연결 확인, 초기 데이터 로드        |
| **`onApplicationBootstrap`** | 모든 모듈 초기화 후, 연결 수신(listen) 전        | 다른 모듈이 준비돼야 하는 시작 작업 |

종료 쪽에는 `onModuleDestroy` → `beforeApplicationShutdown` → `onApplicationShutdown` 훅이 있고, 각 시점과 정리 방법은 unit08 참고.

- 초기화 훅은 가장 깊이 import된 모듈과 global 모듈부터, 루트 모듈이 마지막임. 종료 훅은 반대 순서임
- 훅이 Promise를 반환하면 Nest가 끝날 때까지 기다림. **생성자는 동기 구간이라 `await`할 수 없고** 정리 시점에 대응하는 자리도 없어서, 연결 수립과 정리는 훅에 둠
- REQUEST 스코프 클래스에서는 훅이 호출되지 않음. 요청마다 만들어지고 응답 뒤 GC되어 앱 생명주기와 묶이지 않기 때문임

> ⚠️ 종료 훅은 시그널(SIGTERM 등)로 종료될 때 기본으로는 호출되지 않는다. 켜지 않으면 `onModuleDestroy`에 넣은 풀 `close()`가 실행되지 않은 채 프로세스가 끝난다. 활성화 방법과 우아한 종료 전체 구성은 unit08 참고.

<br>

### 7. 순환 종속(Circular Dependency)

`A → B → A`처럼 프로바이더끼리 서로를 주입하면, 공식 문서 설명대로 `forwardRef` 없이는 Nest가 필요한 메타데이터가 모자라 인스턴스를 만들지 못한다. `Nest can't resolve dependencies of ... (argument at index [n])` 오류는 주입할 클래스가 `undefined`로 읽힐 때 나며, 두 파일이 서로 `import`하는 **파일 순환**이 대표 원인이다. 같은 오류에 토큰 이름이 함께 나오면 순환이 아니라 대개 프로바이더 등록·`exports`·`imports` 누락이다. 원인이 다르면 해결책도 다르고, 두 순환이 겹치면 원인 파악이 더 어려우므로 구분해서 본다.

| **원인**             | **증상**                                                          | **해결**                          |
| -------------------- | ----------------------------------------------------------------- | --------------------------------- |
| **DI 순환 (프로바이더)** | `forwardRef` 없이는 Nest가 인스턴스를 만들지 못함                  | `forwardRef` 또는 구조 개선        |
| **DI 순환 (모듈)**    | `imports` 배열의 모듈이 `undefined`라는 오류                       | 양쪽 모듈을 `forwardRef`로 감쌈    |
| **파일 import 순환**  | 런타임에 클래스가 `undefined`가 되어 `argument at index [n]` 오류  | 직접 경로 import, 상수는 별도 파일로 |

<br>

### 7-1. forwardRef로 우회하기

```typescript
@Injectable()
export class UsersService {
  constructor(
    @Inject(forwardRef(() => OrdersService))
    private readonly ordersService: OrdersService,
  ) {}
}
// OrdersService에서도 UsersService를 같은 방식으로 감싼다
```

- 프로바이더 순환은 **양쪽 모두** `forwardRef`로 감싸야 하고, 모듈 순환도 `imports: [forwardRef(() => OrdersModule)]`처럼 양쪽을 감쌈
- 인스턴스 생성 순서는 정해져 있지 않으므로 **생성자 안에서 상대 서비스를 호출하면 안 됨**
- `forwardRef`는 증상 완화임. 순환은 대개 책임 분리가 잘못됐다는 신호이므로 구조 개선을 먼저 검토함

<br>

### 7-2. 구조적으로 해결하기

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-nodejs/unit06/circular-fix.png" width="100%">

- **공통 모듈 추출**: 둘 다 필요로 하는 로직을 제3의 모듈로 빼고 양쪽이 그것만 의존함
- **이벤트 기반 역전**: 한쪽이 상대를 직접 호출하는 대신 이벤트를 발행(`@nestjs/event-emitter`)하고 상대가 구독함. 컴파일 시점 의존이 사라짐
- **호출 방향 단일화**: 한 방향 호출만 남기고, 반대 방향은 컨트롤러나 상위 서비스(파사드)로 올림
- **`ModuleRef`로 지연 조회**: 생성자 주입 대신 필요한 시점에 `moduleRef.get(OrdersService)`로 꺼내면 부팅 시 순환이 사라짐. 의존이 숨겨지므로 최후 수단임

> ⚠️ 배럴 파일(`index.ts`)은 DI 순환이 없어도 **파일 import 순환**을 만들어 `forwardRef`를 써도 `undefined` 오류가 날 수 있다. 순환 오류가 나면 배럴이 아닌 **직접 경로**로 import하는지 먼저 확인하고, `madge --circular` 같은 도구로 파일 순환을 검출한다.

<br>

### 8. 면접·실무 체크포인트

- 스코프 3종: **DEFAULT(앱당 1개) · REQUEST(요청당 1개) · TRANSIENT(소비자당 1개)**. REQUEST는 컨트롤러까지 버블링되므로 비용을 감안함
- DEFAULT 스코프에서는 같은 클래스를 `providers`에 각각 등록한 모듈 수만큼 인스턴스가 생김. 같은 모듈을 여러 곳에서 import하면 하나, 여러 모듈이 각각 등록하거나 동적 모듈을 호출마다 만들면 여러 개
- 인터페이스는 런타임에 없으므로 **토큰 + `@Inject`**로 주입하고, 구현 교체는 `useClass`·`useValue`·`overrideProvider`로 함
- 비동기 팩토리가 reject되면 의존 프로바이더를 만들 수 없어 부팅이 끝나지 못하므로, 빨리 실패시키고 재시작에 맡김
- 종료 훅은 시그널 종료에서 기본으로 꺼져 있음 (unit08 참고)
- 순환 종속은 `forwardRef`로 우회할 수 있지만 **공통 모듈 추출·이벤트 역전·호출 방향 단일화**로 구조를 고치는 것이 정답. 파일 순환(배럴 파일)은 별개 문제임
- 요청 처리 중 가드·인터셉터 등의 실행 순서는 **unit07** 참고
