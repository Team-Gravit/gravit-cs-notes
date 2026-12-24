## 이벤트 루프와 논블로킹 I/O

Node.js는 **단일 스레드**로 JavaScript를 실행하면서도 수만 개의 동시 연결을 처리한다. 그 비밀은 I/O를 기다리지 않는 **논블로킹 I/O(Non-blocking I/O)**와, 완료된 작업의 콜백을 순서대로 실행하는 **이벤트 루프(Event Loop)**에 있다. 이 유닛은 이벤트 루프의 페이즈별 실행 순서, libuv 스레드 풀의 역할, 이벤트 루프 지연(lag), `await`·`Promise.all`의 동시성을 정리한다.

<br>

### 1. 블로킹 I/O와 논블로킹 I/O

| **구분**          | **I/O 도중 스레드**             | **동시 요청 처리 방식**                         |
| ----------------- | ------------------------------- | ----------------------------------------------- |
| **블로킹 I/O**    | 끝날 때까지 멈춰 기다림         | 요청마다 스레드를 늘림 (생성·컨텍스트 스위칭 비용) |
| **논블로킹 I/O**  | 운영체제에 요청만 하고 다음 코드 실행 | 스레드 하나가 완료 **이벤트(콜백)**를 차례로 처리 |

```javascript
const fs = require('node:fs');

// 블로킹: 파일을 다 읽을 때까지 아래 줄이 실행되지 않음
const data = fs.readFileSync('big.log', 'utf8');
console.log('1. 동기 읽기 완료');

// 논블로킹: 요청만 던지고 즉시 다음 줄 실행
fs.readFile('big.log', 'utf8', (err, content) => {
  console.log('3. 비동기 읽기 완료');
});
console.log('2. 읽기 요청 후 바로 실행');
```

> 💡 "Node.js는 싱글 스레드인가?"의 정확한 답은 "**JavaScript 실행은 싱글 스레드이지만, 프로세스 전체는 멀티 스레드**"다. libuv 스레드 풀과 V8의 GC 스레드 등이 백그라운드에서 함께 동작한다.

<br>

### 2. Node.js 런타임 구조

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-nodejs/unit01/runtime-structure.png" width="100%">

- **V8**: JavaScript를 실행하는 엔진. 콜 스택이 하나뿐이라 한 번에 한 함수만 실행함
- **libuv**: C로 작성된 크로스 플랫폼 비동기 I/O 라이브러리. 이벤트 루프와 스레드 풀을 제공함
- 소켓 같은 작업은 운영체제의 비동기 API(Linux `epoll`, macOS `kqueue`, Windows `IOCP`)로 감시하고, 비동기 API가 없는 작업은 스레드 풀로 보냄

> ⚠️ 이벤트 루프 하나는 CPU 코어 하나만 쓴다. 멀티코어를 쓰려면 프로세스를 늘리는 cluster나 `worker_threads`가 필요하다 (unit03 참고).

<br>

### 3. 이벤트 루프의 페이즈

이벤트 루프는 **6개 페이즈(phase)**를 순서대로 순회한다. 각 페이즈는 자신의 콜백 큐(FIFO)를 처리한 뒤 다음 페이즈로 넘어간다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-nodejs/unit01/event-loop-phases.png" width="100%">

<br>

### 3-1. 페이즈별 역할

| **페이즈**            | **실행되는 콜백**                       | **비고**                                        |
| --------------------- | --------------------------------------- | ----------------------------------------------- |
| **timers**            | `setTimeout`, `setInterval`             | 지정 시간이 **지난** 타이머만 실행. 정확한 시각 보장 없음 |
| **pending callbacks** | 일부 시스템 작업의 콜백                 | 예: TCP 연결 오류(`ECONNREFUSED`) 보고           |
| **idle, prepare**     | 내부 처리                               | 애플리케이션 코드와 무관                         |
| **poll**              | I/O 완료 콜백 (파일, 소켓, DB 응답 등)   | 큐가 비면 **여기서 대기**함                       |
| **check**             | `setImmediate`                          | poll 페이즈가 끝나면 바로 실행                   |
| **close callbacks**   | `'close'` 이벤트 핸들러                 | 소켓·핸들 종료 시                                |

<br>

### 3-2. poll 페이즈의 대기 규칙

poll 페이즈는 이벤트 루프의 심장이다. 큐 상태에 따라 아래처럼 움직인다.

| **poll 큐 상태** | **조건**                | **동작**                                              |
| ---------------- | ----------------------- | ----------------------------------------------------- |
| **콜백 있음**    | -                       | 큐가 빌 때까지, 또는 시스템 한도에 이를 때까지 동기적으로 실행 |
| **비어 있음**    | `setImmediate` 예약됨   | 기다리지 않고 **check 페이즈로 이동**                 |
| **비어 있음**    | 예약된 것 없음          | 새 I/O가 도착하거나 **가장 가까운 타이머 만료 시각**까지 대기 |

대기 덕분에 할 일이 없을 때 CPU를 쓰지 않는다. 반대로 콜백 하나가 오래 걸리면 다음 페이즈와 타이머가 모두 밀린다 (6절).

<br>

### 4. libuv 스레드 풀의 역할

운영체제가 비동기 API를 제공하지 않는 작업은 libuv가 **스레드 풀**의 워커 스레드에서 대신 실행하고, 완료되면 결과를 poll 큐로 전달한다.

| **구분**            | **처리 방식**                         | **대표 작업**                                                          |
| ------------------- | ------------------------------------- | ---------------------------------------------------------------------- |
| **이벤트 루프 직접** | epoll / kqueue / IOCP (스레드 불필요) | TCP·UDP 소켓, HTTP 요청, 파이프, `dns.resolve*` (네트워크로 DNS 질의)   |
| **스레드 풀 위임**  | libuv 워커 스레드 (기본 4개)          | `fs.*`(동기 함수·`fs.FSWatcher` 제외), `dns.lookup`, `crypto.pbkdf2`·`scrypt`·`randomBytes`, `zlib` |

- 풀 크기는 환경 변수 `UV_THREADPOOL_SIZE`로 정한다. 기본값은 4, 최대는 1024다. libuv 문서는 **프로세스 시작 시점**에 설정하라고 하므로, 코드 안에서 `process.env`를 바꾸지 말고 실행 명령에서 지정한다
- 작업이 풀 크기보다 많으면 나머지는 큐에서 **대기**한다

pbkdf2 작업 8개를 동시에 요청해 보자. 코어가 4개 이상이고 작업 하나가 T ms 걸린다면, 기본 풀(4)에서는 4개씩 묶여 끝난다.

```javascript
const crypto = require('node:crypto');
const start = Date.now();

for (let i = 0; i < 8; i++) {
  crypto.pbkdf2('pw', 'salt', 100_000, 64, 'sha512', () => {
    console.log(`작업 ${i} 완료: ${Date.now() - start}ms`);
  });
}
```

```
node app.js                       작업 0~3 ≈ T ms, 작업 4~7 ≈ 2T ms   (스레드 4개가 두 번 돔)
UV_THREADPOOL_SIZE=8 node app.js  작업 0~7 ≈ T ms                     (스레드 8개가 한 번에)
```

> 💡 `dns.lookup`은 OS의 `getaddrinfo`를 스레드 풀에서 호출하지만, `dns.resolve*`는 네트워크로 직접 질의하므로 풀을 쓰지 않는다. 호스트명 조회가 몰리면 풀이 차서 파일 I/O까지 느려질 수 있다.

<br>

### 5. setTimeout(0) vs setImmediate 실행 순서

두 함수는 서로 다른 페이즈(timers, check)에서 실행되므로, **어디서 호출했는가**에 따라 순서가 달라진다.

```javascript
// (1) 메인 모듈에서 호출: 순서가 실행마다 달라질 수 있음
setTimeout(() => console.log('timeout'), 0);
setImmediate(() => console.log('immediate'));

// (2) I/O 콜백 안에서 호출: 항상 immediate → timeout
require('node:fs').readFile(__filename, () => {
  setTimeout(() => console.log('timeout'), 0);
  setImmediate(() => console.log('immediate'));
});
```

- (1)은 루프 진입 시점에 타이머가 만료됐는지가 프로세스 성능에 따라 달라 **비결정적**이다. 지연이 1보다 작으면 1ms로 보정된다
- (2)는 I/O 콜백이 poll에서 실행되므로, 바로 다음 check의 `setImmediate`가 다음 루프의 timers보다 **항상 먼저** 실행된다
- 마이크로태스크(`process.nextTick`, Promise)는 이 페이즈 순서와 별개로 콜백 사이에 끼어든다 → unit02 참고

<br>

### 6. 타이머 지연과 이벤트 루프 지연(lag)

`setTimeout(fn, 100)`은 "100ms 뒤 정확히"가 아니라 "**최소** 100ms 뒤, 루프가 비는 대로"다. 콜 스택을 오래 잡는 작업이 있으면 타이머는 그만큼 늦게 실행된다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-nodejs/unit01/event-loop-lag.png" width="100%">

**이벤트 루프 지연(lag)**은 이 어긋남, 곧 루프가 처리해 주기까지 기다린 시간이다. HTTP 요청·DB 응답·타이머가 모두 같은 루프를 지나므로, lag은 **모든 요청이 공통으로 겪는 추가 대기**다. 코드를 보지 않고도 서버가 막혀 있는지 알려 주기 때문에 서버 상태 지표로 쓴다.

Node.js는 `perf_hooks`에 측정 도구를 제공한다.

| **도구**                         | **알려 주는 것**                                         |
| -------------------------------- | -------------------------------------------------------- |
| `monitorEventLoopDelay()`        | 지연의 분포 히스토그램 (min·max·mean·`percentile()`, 단위 ns) |
| `performance.eventLoopUtilization()` | 루프가 일한 시간(`active`)과 쉰 시간(`idle`), 비율 `utilization` |

```javascript
const { monitorEventLoopDelay } = require('node:perf_hooks');

const h = monitorEventLoopDelay({ resolution: 20 }); // 샘플링 간격 20ms (기본 10ms)
h.enable();

setInterval(() => {
  console.log(`lag p99 = ${(h.percentile(99) / 1e6).toFixed(1)}ms, max = ${(h.max / 1e6).toFixed(1)}ms`);
  h.reset();
}, 10_000);
```

운영에서는 평균보다 **p99·max**를 메트릭으로 내보내 알림을 건다. 한 번의 긴 블로킹은 평균에는 묻히지만 p99·max에는 드러난다. lag이 오르면 어떤 콜백이 루프를 잡고 있는지 프로파일링으로 찾는다 (unit03 참고).

<br>

### 7. await와 Promise.all: 논블로킹을 코드로 쓰기

`await`는 스레드를 멈추지 않는다. `await`를 만나면 **그 async 함수의 실행만 중단**하고 콜 스택을 비운다. 이벤트 루프는 그동안 다른 콜백을 처리하고, Promise가 완료되면 이어서 실행한다 (실행 순서의 세부는 unit02 참고). 코드는 순차로 읽히지만 내부는 논블로킹이다.

문제는 **서로 의존하지 않는 호출을 순차로 `await`할 때** 생긴다. 스레드는 놀지 않아도 요청 하나의 응답 시간이 호출 시간의 합이 된다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-nodejs/unit01/await-vs-promise-all.png" width="100%">

```javascript
// 순차: A가 끝나야 B를 시작 (100ms + 100ms)
const user = await fetchUser(id);
const orders = await fetchOrders(id);

// 동시: 둘 다 먼저 시작하고 함께 기다림 (max(100, 100) = 100ms)
const [user2, orders2] = await Promise.all([fetchUser(id), fetchOrders(id)]);
```

다만 `fetchOrders(id)`가 `user`의 결과를 필요로 하면 순차가 맞다. 동시 실행은 입력이 서로 독립일 때만 쓴다.

<br>

### 7-1. Promise.all vs Promise.allSettled

| **구분**          | **Promise.all**                            | **Promise.allSettled**                          |
| ----------------- | ------------------------------------------ | ----------------------------------------------- |
| **하나가 실패하면** | 즉시 reject (첫 실패 이유)                 | 전부 끝날 때까지 기다림                         |
| **결과**          | 성공 값의 배열 (입력 순서대로)             | `{status, value 또는 reason}` 객체의 배열       |
| **쓰는 곳**       | 하나라도 없으면 의미 없는 묶음 (user + orders) | 일부 실패를 허용하는 묶음 (여러 채널 알림 발송) |

> ⚠️ `Promise.all`이 reject돼도 **나머지 작업은 취소되지 않고 계속 실행**된다. 이후의 reject도 `unhandledrejection`을 일으키지 않고 무시된다. 취소가 필요하면 `AbortController` 같은 별도 장치를 써야 한다.

<br>

### 7-2. 대량 호출은 동시 실행 수를 제한한다

`Promise.all(items.map(fn))`은 모든 호출을 **한꺼번에 시작**한다. 항목이 수천 개면 다음 문제가 생긴다.

| **자원**                | **문제**                                                      |
| ----------------------- | ------------------------------------------------------------- |
| **DB 커넥션 풀**        | 풀 크기를 넘는 쿼리는 대기하다 타임아웃, 다른 요청까지 영향    |
| **외부 API**            | 호출 한도에 걸려 대량 실패                                    |
| **스레드 풀·소켓·메모리** | 파일·암호화는 풀 크기(4)씩만 실행되고, 열린 소켓과 결과가 메모리에 쌓임 |

해결은 **동시에 진행하는 개수에 상한**을 두는 것이다. 라이브러리(`p-limit` 등)를 쓰거나, 워커 몇 개가 공유 인덱스에서 항목을 하나씩 가져가게 직접 만든다. 고정 크기 배치(chunk)로 자르는 방식은 가장 느린 요청을 기다리므로 처리량이 떨어진다.

```javascript
async function mapLimit(items, limit, fn) {
  const results = new Array(items.length);
  let next = 0;

  async function worker() {
    while (next < items.length) {
      const i = next++; // await 사이가 아니라 동기 구간에서 증가하므로 중복 없음
      results[i] = await fn(items[i]);
    }
  }
  await Promise.all(Array.from({ length: Math.min(limit, items.length) }, worker));
  return results;
}

// 동시에 최대 10개만 진행
const users = await mapLimit(ids, 10, (id) => fetchUser(id));
```

<br>

### 8. 이벤트 루프를 막는 흔한 함정

| **함정**                                        | **문제**                                  | **개선**                                       |
| ----------------------------------------------- | ----------------------------------------- | ---------------------------------------------- |
| **동기 API 사용** (`readFileSync`, `execSync`)  | 요청 처리 중 모든 클라이언트가 함께 대기   | 서버 기동 시점(설정 로딩)에만 동기 API 허용    |
| **대용량 `JSON.parse` / 정규식 백트래킹**       | 수백 ms 동안 루프 정지, ReDoS 위험         | 스트림 파서, 정규식 단순화, 입력 크기 제한     |
| **긴 반복문·암호화·이미지 처리**                 | CPU 바운드 작업이 루프 독점                | 워커 스레드·클러스터로 분리 (unit03)            |
| **큰 파일을 `readFile`로 통째 로딩**             | 파일 크기만큼 메모리 사용, GC 부담         | 스트림으로 청크 단위 처리 (unit05)              |

```javascript
// 안티패턴: 요청마다 동기 파일 읽기 → 모든 요청이 직렬화됨
app.get('/report', (req, res) => {
  res.send(fs.readFileSync('report.html', 'utf8'));
});

// 개선: 비동기 API로 이벤트 루프를 즉시 반환
app.get('/report', async (req, res) => {
  res.send(await fs.promises.readFile('report.html', 'utf8'));
});
```

<br>

### 9. 정리

- JS 실행은 싱글 스레드, 대기는 OS와 libuv가 맡는 구조 덕분에 적은 스레드로 많은 연결을 처리함
- 페이즈 순서: **timers → pending callbacks → idle/prepare → poll → check → close callbacks**
- 네트워크 I/O는 커널 비동기 API로, **파일·`dns.lookup`·암호화·압축**은 스레드 풀(기본 4, `UV_THREADPOOL_SIZE`로 변경)로 처리됨
- 이벤트 루프 지연은 서버 전체가 겪는 대기다. `monitorEventLoopDelay`의 p99·max로 감시함
- `await`는 스레드가 아니라 함수만 멈춘다. 독립적인 호출은 `Promise.all`로 묶고, 대량이면 동시 실행 수를 제한함
- 마이크로태스크 순서는 **unit02**, CPU 작업 분리는 **unit03**, 큰 데이터 처리는 **unit05**를 참고할 것
