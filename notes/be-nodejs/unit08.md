## 에러 핸들링과 프로세스 안정성

Node.js는 프로세스 하나가 수천 개의 요청을 동시에 처리하므로, 처리되지 않은 예외 하나가 **모든 연결을 함께 끊어 버린다**. 이 유닛은 에러의 종류와 전파 방식, 에러 클래스 설계, `uncaughtException`·`unhandledRejection`의 동작, 크래시 방지 계층, 외부 호출 장애 대비, 그리고 배포 시 요청을 잃지 않는 **우아한 종료(Graceful Shutdown)**를 다룬다.

<br>

### 1. 에러의 두 종류

| **구분**            | **운영 오류 (Operational Error)**                     | **프로그래머 오류 (Programmer Error)**                |
| ------------------- | ----------------------------------------------------- | ----------------------------------------------------- |
| **정의**            | 정상 프로그램이 런타임에 만나는 **예상 가능한** 실패     | 코드의 **버그**                                        |
| **예시**            | DB 연결 실패, 타임아웃, 잘못된 입력, 파일 없음, 404      | `undefined.foo`, 타입 오류, 잘못된 인자 전달            |
| **대응**            | 재시도·대체 응답·사용자에게 4xx/5xx 반환                 | **즉시 실패시키고 고침**. 상태를 신뢰할 수 없음          |
| **프로세스 종료**   | 하지 않음                                              | 종료 후 재시작이 정석                                   |

- 이 구분(Joyent의 에러 처리 가이드)이 모든 전략의 출발점이다. 운영 오류는 요청 단위로 처리하고, 프로그래머 오류는 프로세스를 재시작한다
- "모든 에러를 잡아서 계속 실행"하면 버그 이후의 **오염된 상태**(반쯤 쓰인 파일, 잠긴 커넥션, 어긋난 카운터)로 계속 서비스하게 된다

<br>

### 2. 비동기 코드에서 에러가 전파되는 방식

```javascript
// ① 동기: try/catch가 동작
try { JSON.parse('{bad'); } catch (e) { /* 잡힘 */ }

// ② 콜백: try/catch가 무력함 — 콜백은 나중에 다른 스택에서 실행됨
try {
  fs.readFile('x', (err, data) => { if (err) throw err; }); // 여기서 throw → uncaughtException
} catch (e) { /* 절대 도달하지 않음 */ }

// ③ Promise / async-await: 거부(rejection)가 체인을 따라 전파, await에 try/catch 가능
async function load() {
  try { return await fs.promises.readFile('x'); }
  catch (e) { throw new AppError('LOAD_FAILED', { cause: e }); } // 원인을 cause로 보존 (Node 16.9+)
}
```

| **방식** | **에러가 가는 곳** | **놓치면** |
| --- | --- | --- |
| **콜백** | 첫 인자(error-first 규약) | 콜백 안 `throw`는 잡을 곳이 없음 |
| **Promise** | `.catch()` 또는 `await`+`try/catch` | 잡히지 않은 거부 → `unhandledRejection` |
| **EventEmitter** | `'error'` 이벤트 | 리스너가 없으면 `emit('error')`를 호출한 자리에서 에러가 **동기로 throw**됨. 감싸는 `try/catch`가 없으면 `uncaughtException`이 되고, 그 리스너도 없으면 스택을 출력한 뒤 프로세스가 종료됨. 스트림·소켓 에러는 보통 호출이 끝난 뒤 발생해 `try/catch`로 못 잡으므로 `'error'` 리스너를 단다 |

- 에러를 소비하지 않고 관찰만 하려면 `events.errorMonitor` 심볼로 리스너를 달 수 있지만, 일반 `'error'` 리스너가 없으면 (`uncaughtException` 리스너가 없는 한) 여전히 크래시한다
- DB 커넥션 풀도 EventEmitter다. 예를 들어 node-postgres의 `Pool`은 유휴 연결에서 난 에러를 `'error'` 이벤트로 내보내므로, `pool.on('error', ...)` 핸들러가 없으면 DB 재시작 같은 일시 장애가 프로세스 크래시로 번질 수 있다
- `pipe()`는 읽기 쪽에서 에러가 나도 쓰기 쪽 스트림을 자동으로 닫지 않아(공식 문서) 직접 정리하지 않으면 메모리·자원이 샌다. 에러 전파와 정리를 함께 처리하는 `pipeline()`과 스트림 에러 처리는 unit05에서 다룬다

> ⚠️ `async` 함수를 `forEach`나 이벤트 핸들러에 넘기면 반환된 Promise를 아무도 기다리지 않아 거부가 **조용히 unhandledRejection**이 된다. `app.get('/x', async (req, res) => {...})`에서 던진 예외도 Express 4는 잡지 못한다(Express 5·NestJS·Fastify는 처리함). 프레임워크가 비동기 핸들러 예외를 어떻게 다루는지 반드시 확인한다.

<br>

### 3. 에러 클래스 설계

운영 오류와 버그를 코드로 구분하려면 에러에 **의미를 담는 필드**가 필요하다.

| **필드** | **용도** |
| --- | --- |
| **`statusCode`** | 에러 핸들러가 HTTP 응답 코드로 바꿀 때 사용 |
| **`code`** | 클라이언트·로그가 분기하는 안정적인 문자열 (`'USER_NOT_FOUND'`) |
| **`isOperational`** | `true`면 응답만 보내고, `false`(버그)면 종료 경로로 보냄 |
| **`cause`** | 원래 에러. 감싸 던져도 원인과 스택이 사라지지 않음 |

```javascript
class AppError extends Error {
  constructor(code, { statusCode = 500, isOperational = true, cause } = {}) {
    super(code, { cause });            // cause 옵션: error.cause에 저장됨
    this.name = new.target.name;       // 로그에서 NotFoundError처럼 구분
    this.code = code;
    this.statusCode = statusCode;
    this.isOperational = isOperational;
  }
}
class NotFoundError extends AppError {
  constructor(code, opts) { super(code, { ...opts, statusCode: 404 }); }
}
```

- `class extends Error`는 `stack`을 생성 시점에 자동으로 만든다. `Error.captureStackTrace(obj)`는 임의 객체에 `stack`을 붙이는 V8 API로, 에러 클래스 밖의 객체가 스택을 가져야 할 때 쓴다
- 원인을 잃지 않으려면 `throw new AppError('X', { cause: e })`처럼 **감싸서 던지고**, 로깅 시 `cause`까지 출력해 원래 스택을 남긴다. 감싼 에러의 `stack`은 감싼 지점을, `cause.stack`은 실제 실패 지점을 가리킨다
- `AppError`가 아닌 에러(`TypeError` 등)는 **버그로 간주**한다

<br>

### 4. uncaughtException과 unhandledRejection

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-nodejs/unit08/uncaught-flow.png" width="100%">

- **`uncaughtException`**: 리스너가 없으면 스택을 stderr에 출력하고 종료 코드 1로 종료한다. 리스너가 있으면 리스너가 실행되고 프로세스는 계속된다
- **`unhandledRejection`**: 리스너가 있으면 리스너가 실행되고 프로세스는 계속된다. 리스너가 없으면 `uncaughtException`으로 승격되며, 이때 `uncaughtException` 리스너가 있으면 그쪽이 받아 **종료되지 않을 수 있다**
- **Node 15 이전**에는 미처리 거부가 경고만 출력했지만, **15부터 기본 모드가 `throw`**다(`--unhandled-rejections` 플래그의 `strict`·`warn`·`none` 등으로 바꿀 수 있으나 기본값을 유지한다)
- `uncaughtException`의 올바른 용도는 **자원을 동기적으로 정리한 뒤 프로세스를 종료**하는 것이다. 예외가 어디서 났는지 알 수 없으므로 이후 상태를 신뢰할 수 없고, 공식 문서도 이 이벤트 뒤에 정상 동작을 재개하는 것이 안전하지 않다고 경고한다. 아래 코드가 진행 중인 요청을 마무리하고 종료하는 것은 상한 시간을 둔 실무적 절충이다
- 핸들러 안에서 다시 throw된 예외는 잡히지 않고 프로세스가 0이 아닌 코드로 종료된다
- 종료 없이 관찰만 하려면 `'uncaughtExceptionMonitor'`(Node 13.7+)를 쓴다. 기본 종료 동작을 바꾸지 않는다

```javascript
// 안티패턴: 로그만 남기고 계속 실행 → 오염된 상태로 서비스, 메모리·커넥션 누수 누적
process.on('uncaughtException', (err) => logger.error(err));

// 개선: 기록 → 우아한 종료 시도 → 타임아웃 후 강제 종료. 재시작은 프로세스 매니저에 맡김
process.on('unhandledRejection', (reason) => {
  // reason은 Error가 아닐 수도 있으므로 Error로 감싸 던진다
  throw reason instanceof Error ? reason : new Error(`Unhandled rejection: ${String(reason)}`);
});
process.on('uncaughtException', (err) => {
  logger.fatal({ err }, 'uncaught exception, shutting down');
  shutdown(1); // 8절의 함수
});
```

> 💡 "프로세스를 죽이면 서비스가 끊기지 않나?"라는 질문에는 "**죽이지 않으면 더 큰 장애가 온다**"가 답이다. 클러스터·PM2·Kubernetes가 새 프로세스를 즉시 띄우고, 나머지 프로세스가 트래픽을 받는다. 단일 프로세스 운영 자체가 문제다.

<br>

### 5. 크래시 방지 계층

한 곳에서 모든 에러를 막지 않고, 계층마다 다른 종류의 실패를 맡는다.

| **계층**             | **수단**                                                       | **목적**                                     |
| -------------------- | -------------------------------------------------------------- | -------------------------------------------- |
| **입력 경계**        | 검증(파이프·스키마), 크기 제한, 타임아웃                          | 잘못된 입력이 깊은 곳에서 터지지 않게          |
| **요청 단위**        | 프레임워크 에러 핸들러, 예외 필터(unit07)                         | 운영 오류를 4xx/5xx 응답으로 변환             |
| **외부 의존성**      | 타임아웃, 재시도, 서킷 브레이커 (7절), 커넥션 풀 `'error'` 핸들러 (2절) | DB·외부 API 장애가 프로세스 장애로 번지지 않게 |
| **프로세스**         | `uncaughtException` 핸들러 + 우아한 종료 (8절)                    | 상태 오염 없이 빠르게 재시작                  |
| **인프라**           | 클러스터(unit03), PM2, Kubernetes 재시작·헬스체크                 | 프로세스 하나의 죽음을 서비스 장애가 아니게    |

- 프로세스 시작 시 **필수 설정·연결을 검증**하고 실패하면 즉시 종료한다(fail fast). 잘못된 설정으로 "떠 있지만 동작하지 않는" 상태가 가장 진단하기 어렵다
- `process.exitCode = 1`을 설정하고 자연 종료되게 두면 `process.exit()`의 강제성 없이 종료 코드를 남길 수 있다

<br>

### 6. 클라이언트 응답과 로그에 담는 정보

에러를 그대로 응답에 실으면 **스택의 파일 경로, 라이브러리 버전, SQL 조각, 내부 호스트명**이 공격자에게 공격 단서가 된다(정보 노출, web-security unit01 참고). 그래서 응답과 로그의 내용을 나눈다.

| **구분** | **응답 (클라이언트)** | **로그 (서버 내부)** |
| --- | --- | --- |
| **담는 것** | 상태 코드, `code`, 안전한 메시지, **요청 ID** | 스택, `cause` 체인, 요청 ID, 사용자·경로·파라미터 요약 |
| **버그(`isOperational=false`)** | 일반 문구 "Internal Server Error" | 전체 스택과 `fatal`/`error` 레벨 |

```javascript
app.use((err, req, res, next) => {
  const operational = err instanceof AppError && err.isOperational;
  logger.error({ err, requestId: req.id, path: req.path }, 'request failed'); // 구조화 로그
  res.status(operational ? err.statusCode : 500).json({
    code: operational ? err.code : 'INTERNAL_ERROR',
    requestId: req.id,   // 사용자가 문의할 때 이 ID로 로그를 찾는다
  });
  if (!operational) shutdown(1); // 버그면 응답 후 종료 경로로
});
```

- 요청 ID가 응답과 로그를 잇는 열쇠다. 구조화 로그 형식, 민감 정보 로깅 금지, 모니터링과 경보는 common-server unit12 참고
- 프레임워크 차원의 변환은 NestJS의 예외 필터(unit07)가 같은 역할을 한다

<br>

### 7. 외부 호출 장애가 번지지 않게 하기

외부 API·DB가 느려지면 응답을 기다리는 요청이 쌓이면서 소켓·메모리·커넥션이 점유되어 **서버 전체가 같이 느려진다**. 각 수단의 원리는 common-server unit04·unit10에서 다루고, 여기서는 Node.js에서의 구현을 본다.

| **수단** | **Node.js 구현** | **막는 장애** |
| --- | --- | --- |
| **타임아웃** | `fetch(url, { signal: AbortSignal.timeout(2000) })` | 무한 대기로 요청이 쌓임 |
| **취소 전파** | 같은 `signal`을 하위 호출·`pipeline`에 전달 | 타임아웃 뒤에도 일이 계속됨 |
| **재시도** | 멱등한 요청만, 지수 백오프+지터, 횟수 상한 | 일시 장애. 무분별하면 재시도 폭풍 |
| **서킷 브레이커** | 서킷 브레이커 라이브러리로 호출을 감쌈 | 죽은 상대에 계속 호출 |

```javascript
try {
  const res = await fetch(url, { signal: AbortSignal.timeout(2000) });
  return await res.json();
} catch (err) {
  if (err.name === 'TimeoutError') throw new AppError('UPSTREAM_TIMEOUT', { statusCode: 504, cause: err });
  throw err;
}
```

**타임아웃이 났는데 일은 계속되는 문제.** `Promise.race([작업, 타이머])`는 **기다리기를 포기할 뿐 작업을 멈추지 못한다**. 요청·쿼리·스트림은 소켓과 메모리를 계속 쓴다. 작업이 `AbortSignal`을 받도록 만들어 취소 신호를 넘겨야 하며, `fetch`와 `stream.pipeline`의 `signal` 옵션이 이 방식이다(abort되면 `pipeline`은 스트림들을 destroy). 직접 만든 비동기 작업은 반복 사이마다 `if (signal.aborted) throw signal.reason;`처럼 신호를 확인해 중간에 빠져나온다. 신호를 지원하지 않는 라이브러리는 결과를 버리고, 동시 실행 수에 상한을 둔다.

재시도의 위험(재시도 폭풍·멱등성)과 백오프·서킷 브레이커의 동작 원리는 common-server unit04·unit10 참고. Node.js에서는 재시도 루프마다 새 `AbortSignal.timeout()`을 만들어 시도별 타임아웃을 걸고, 전체 재시도 예산에도 별도 상한을 둔다.

**여러 호출 묶기**

| **상황** | **선택** | **이유** |
| --- | --- | --- |
| **전부 성공해야 의미가 있음** | `Promise.all` | 하나라도 거부되면 즉시 거부. 나머지는 **취소되지 않고 계속 실행**됨 |
| **일부 실패해도 나머지로 진행** | `Promise.allSettled` | 모두 끝난 뒤 각 `status`(`fulfilled`/`rejected`)를 받음 |

<br>

### 8. 우아한 종료(Graceful Shutdown)

배포·오토스케일링 시 오케스트레이터는 프로세스에 **SIGTERM**을 보내고, 유예 시간(Kubernetes 기본 30초)이 지나면 SIGKILL로 강제 종료한다. 그 사이에 진행 중인 요청을 끝내고 자원을 정리해야 한다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-nodejs/unit08/graceful-shutdown.png" width="100%">

```javascript
const server = app.listen(3000);
let shuttingDown = false;
app.get('/health', (req, res) => res.sendStatus(shuttingDown ? 503 : 200)); // ① LB가 보고 제외

function shutdown(code = 0) {
  if (shuttingDown) return;          // 중복 신호 방지
  shuttingDown = true;

  const force = setTimeout(() => process.exit(code || 1), 10_000).unref(); // 유예 시간보다 짧게

  server.close(async () => {          // ① 새 연결 거부, 연결이 모두 닫히면 콜백
    let exitCode = code;
    try { await db.end(); }           // ④ 자원 정리. 실패해도 종료는 계속
    catch (err) { logger.error({ err }, 'db close failed'); exitCode = 1; }
    finally { clearTimeout(force); process.exit(exitCode); }
  });
  server.closeIdleConnections();      // ② 유휴 keep-alive 연결 닫기
}

process.on('SIGTERM', () => shutdown(0));
process.on('SIGINT', () => shutdown(0));
```

**시간 순서로 따라가기** (요청 A는 2초 더 필요, 연결은 응답 후 닫힌다고 가정)

| **시각** | **일어나는 일** | **결과** |
| --- | --- | --- |
| **t=0s** | SIGTERM → `shuttingDown=true`, `/health` 503, `close()` 호출, 10초 타이머 시작 | LB가 트래픽을 빼기 시작 |
| **t=0s** | 유휴 keep-alive 연결은 `closeIdleConnections()`로 닫힘 | A는 계속 처리 |
| **t=2s** | A 응답 완료 → 남은 연결 없음 → `close` 콜백 → `db.end()` 성공 | `exit(0)` |
| **t=10s** (A가 15초 걸리는 경우) | 타이머가 먼저 발동 | `exit(1)`, A는 끊김 |

- `server.close()`는 새 연결을 막고, Node 19 이상에서는 호출 시점의 유휴 연결도 닫는다(공식 문서 v19.0.0 변경 이력). Node 18.2 이상 19 미만에서는 `close()` 뒤에 `closeIdleConnections()`를 호출해야 유휴 keep-alive 연결이 정리된다(18.2 미만에는 이 메서드가 없다). 유휴 연결이 남아 있으면 `close` 콜백이 늦어져 종료가 지연될 수 있다
- 강제 종료 타이머는 Kubernetes의 유예 시간보다 짧게 둔다. `unref()`는 이 타이머가 정상 종료를 막지 않게 한다
- 위 예제는 503 전환과 동시에 새 연결을 거부한다. 로드밸런서가 먼저 트래픽을 빼게 하려면 503으로 바꾼 뒤 몇 초 기다렸다가 `close()`를 호출한다. Kubernetes에서는 `preStop` 훅으로 몇 초 대기해 엔드포인트 갱신 시간을 확보하는 방식이 흔하다
- NestJS는 `app.enableShutdownHooks()`를 호출하면 SIGTERM 시 `OnModuleDestroy → beforeApplicationShutdown → OnApplicationShutdown` 훅을 순서대로 실행하며, TypeORM·Prisma 등의 연결 종료를 여기서 처리한다
- 작업 큐 워커라면 "새 작업 가져오기 중단 → 처리 중인 작업 완료 → 종료" 순서가 동일하게 적용된다

> ⚠️ `process.exit()`는 이벤트 루프를 즉시 멈추므로 **아직 플러시되지 않은 로그·응답이 유실**된다(공식 문서: 대기 중인 비동기 작업이 있어도 가능한 한 빨리 종료). 정리 후 종료하고, 정리가 끝나지 않을 때만 타이머로 강제 종료한다. 종료 코드만 남기려면 `process.exitCode = 1`을 설정하고 자연 종료되게 둔다.

> ⚠️ **예외가 아닌 죽음**: 에러 로그 없이 메모리가 서서히 늘다 OOM으로 죽는 경우는 누수 문제이므로 unit09로 진단한다. 재시작은 프로세스 매니저·오케스트레이터의 책임이다.
