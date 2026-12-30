## CPU 바운드 작업 처리

Node.js의 이벤트 루프(unit01)는 I/O 대기에는 강하지만, **CPU를 오래 점유하는 계산**이 끼어들면 모든 요청이 함께 멈춘다. 이 유닛은 이벤트 루프 블로킹을 **진단**하는 방법과, 작업을 분리하는 수단인 **분할 실행**·**워커 스레드(Worker Threads)**·**클러스터(Cluster)**·**자식 프로세스(Child Process)**·**작업 큐**의 선택 기준, 그리고 워커 풀을 운영할 때의 크기·과부하·장애 처리를 다룬다.

<br>

### 1. I/O 바운드 vs CPU 바운드

| **구분**           | **I/O 바운드**                | **CPU 바운드**                                            |
| ------------------ | ----------------------------- | --------------------------------------------------------- |
| **병목**           | 디스크·네트워크·DB 응답 대기   | **연산 자체** (CPU 사이클)                                 |
| **예시**           | HTTP 호출, DB 쿼리, 파일 읽기  | 이미지 리사이징, 암호화, 대용량 JSON 파싱, 정렬·집계, 압축 |
| **Node.js 적합성** | 매우 높음 (논블로킹 I/O)       | **낮음** — 단일 스레드가 독점됨                            |
| **대응**           | 비동기 API, 커넥션 풀          | 분할 실행, 워커 스레드, 클러스터, 외부 서비스              |

이벤트 루프는 "콜백 하나가 짧다"는 가정 위에서 동작한다. 동기 계산 하나가 루프를 점유하면 그동안 만료된 타이머와 도착한 요청이 모두 줄을 선다.

**예시 추적**: 100ms마다 도는 타이머가 있는 서버에서, t=0에 요청 A가 500ms짜리 동기 계산을 시작하고 t=150에 요청 B가 도착한다.

| **시각(ms)** | **이벤트 루프**                      | **대기 중**                 |
| ------------ | ------------------------------------ | --------------------------- |
| 0            | 요청 A 계산 시작 (동기)              | —                           |
| 100          | 계산 중 — 타이머 실행 불가           | 타이머                      |
| 150          | 계산 중                              | 타이머, 요청 B              |
| 500          | A 종료 → 타이머 실행 (**지연 400ms**) | 요청 B (**350ms 대기**)     |

타이머와 요청 B는 계산이 끝날 때까지 한 번도 실행되지 못했다. 이 "타이머가 늦게 실행된 시간"이 다음 절의 이벤트 루프 지연이다.

<br>

### 2. 이벤트 루프 블로킹 진단

- **이벤트 루프 지연(Event Loop Delay)**: 타이머를 예약했는데 실제로 실행되기까지 밀린 시간. 위 예시의 400ms가 이 값이다
- **이벤트 루프 사용률(ELU)**: 루프가 대기하지 않고 일한 시간의 비율. 1.0에 가까우면 포화 상태
- 전형적 패턴: 헬스체크는 대체로 응답하지만 p99 지연만 급등하고, CPU 사용률은 코어 하나만 100%
- 서버가 가끔 몇 초씩 멈추는 원인은 대부분 특정 요청의 CPU 작업이다

```javascript
const { monitorEventLoopDelay, performance } = require('node:perf_hooks');

const h = monitorEventLoopDelay({ resolution: 20 }); // 20ms 간격 샘플링
h.enable();

let last = performance.eventLoopUtilization();
setInterval(() => {
  const now = performance.eventLoopUtilization();
  const elu = performance.eventLoopUtilization(now, last); // 최근 10초 구간
  last = now;
  console.log({
    p99ms: (h.percentile(99) / 1e6).toFixed(1),
    maxms: (h.max / 1e6).toFixed(1),
    utilization: elu.utilization.toFixed(2),
  });
  h.reset();
}, 10_000);
```

> 💡 이 지표를 Prometheus 등으로 내보내 알림을 건다. APM도 비슷한 지표를 제공한다. 임계값은 서비스의 지연 목표(SLO)에서 역산해 정한다. 예를 들어 API의 p99 목표가 300ms라면 루프 지연이 그보다 한참 낮은 수준에서 먼저 경고해야 한다.

**원인 위치 찾기**

- `node --cpu-prof app.js`: 종료 시 `.cpuprofile` 생성 → Chrome DevTools Performance 탭에서 CPU를 오래 쓴 함수 확인
- `node --inspect`로 DevTools를 붙여 실시간 프로파일링, `clinic.js`(doctor·flame) 같은 종합 도구
- `blocked-at` 패키지는 루프 지연이 임계값을 넘으면 스택을 기록한다
- 의심 구간을 `performance.now()`로 감싸 직접 측정해도 충분하다

> ⚠️ `console.log`로 큰 객체를 찍거나 `JSON.stringify`로 직렬화하는 것도 CPU 작업이다. 프로파일 상위에 로깅·직렬화가 오는 경우가 의외로 많다.

<br>

### 3. 대응 전략 개요

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-nodejs/unit03/cpu-strategy-map.png" width="100%">

왼쪽은 작업의 성격, 오른쪽은 그에 맞는 수단이다. ①은 같은 스레드에서 양보하는 방식이고, ②~④는 계산을 다른 스레드·프로세스로 옮긴다. 각 수단은 이후 절에서 다룬다.

**① 분할 실행**은 가장 가벼운 방법이다. 긴 반복을 조각내고 조각 사이에 `setImmediate`로 I/O에 양보한다 (마이크로태스크로 양보하면 안 되는 이유는 unit02 참고).

```javascript
// 안티패턴: 100만 건을 한 번에 → 처리 시간 동안 모든 요청 정지
const sumAll = (items) =>
  items.reduce((acc, v) => acc + heavy(v), 0);

// 개선: 한 번에 최대 10ms만 쓰고 setImmediate로 양보
function sumSliced(items, budgetMs = 10) {
  return new Promise((resolve) => {
    let i = 0, acc = 0;
    (function next() {
      const start = performance.now();
      while (i < items.length &&
             performance.now() - start < budgetMs) {
        acc += heavy(items[i++]);
      }
      i < items.length ? setImmediate(next) : resolve(acc);
    })();
  });
}
```

**청크 크기는 건수가 아니라 시간으로 정한다.** 항목마다 처리 시간이 다르면 "1,000건씩"은 어떤 때는 1ms, 어떤 때는 1초가 된다. 위 코드처럼 청크당 시간 예산(`budgetMs`)을 두면 항목 비용이 들쭉날쭉해도 한 번의 점유 시간이 예산 근처로 제한된다. 단, 예산은 항목 사이에서만 검사하므로 항목 하나가 예산보다 오래 걸리면 그만큼 넘는다.

| **청크 크기**  | **효과**                                                    | **비용**                                      |
| -------------- | ----------------------------------------------------------- | --------------------------------------------- |
| **작게**       | 다른 요청의 대기가 짧음 (지연 ↓)                             | 양보할 때마다 루프를 한 바퀴 돌아 총 시간 ↑    |
| **크게**       | 양보 횟수가 적어 총 시간이 원본에 가까움                     | 한 번 점유하는 시간이 길어 지연 ↑              |

- 분할은 **총 처리 시간을 줄이지 않는다.** 양보할 때마다 다른 콜백 처리 시간이 끼어들므로 작업 완료는 오히려 늦어지고, 대신 다른 요청의 지연이 분산된다
- 예산은 허용 지연보다 충분히 작게 시작해, 2절의 루프 지연(p99)을 보며 조정한다. 작업량 자체가 크면 결국 스레드·프로세스 분리가 필요하다

<br>

### 4. 워커 스레드(worker_threads)

`worker_threads` 모듈은 **같은 프로세스 안에 별도의 V8 인스턴스와 이벤트 루프**를 가진 스레드를 만든다. 메인 스레드는 계속 요청을 받고, 계산은 워커가 맡는다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-nodejs/unit03/worker-offload-timeline.png" width="100%">

②의 500ms 동안 ③에서 요청 B가 바로 처리되는 것을 보라. 1절 예시와 달리 루프가 막히지 않는다.

```javascript
// main.js
const { Worker } = require('node:worker_threads');

function fibInWorker(n) {
  return new Promise((resolve, reject) => {
    const w = new Worker('./fib-worker.js', { workerData: n });
    w.once('message', resolve);
    w.once('error', reject);
    w.once('exit', (code) =>
      code !== 0 && reject(new Error(`exit ${code}`)));
  });
}

app.get('/fib/:n', async (req, res) => {
  res.json({ result: await fibInWorker(Number(req.params.n)) });
});
```

```javascript
// fib-worker.js
const { parentPort, workerData } = require('node:worker_threads');
const fib = (n) => (n < 2 ? n : fib(n - 1) + fib(n - 2));
parentPort.postMessage(fib(workerData));
```

**동작 특성**

- 워커는 힙을 공유하지 않고 `postMessage`로 데이터를 **구조적 복제(structured clone)**해 전달한다. 큰 객체는 복사 비용이 크다
- `ArrayBuffer`를 `transferList`에 넣으면 **소유권이 이전**되어 복사가 없다(보낸 쪽은 더 못 쓴다). `SharedArrayBuffer`는 양쪽이 접근하며 `Atomics`로 동기화한다
- Node 공식 문서는 호출마다 워커를 만드는 예시 뒤에 "실제로는 풀을 써라, 그렇지 않으면 워커 생성 비용이 이득을 넘을 것"이라고 안내한다. 위 예시는 설명용이고 실무에서는 `piscina` 같은 풀 라이브러리를 쓴다
- 워커는 CPU 작업에 쓰는 것이다. 문서도 I/O 중심 작업에는 내장 비동기 I/O가 워커보다 효율적이라고 밝힌다

<br>

### 5. 워커 풀 운영: 크기·과부하·장애

**풀 크기**: CPU 바운드 작업은 스레드가 코어보다 많아도 처리량이 늘지 않는다. 초과분은 같은 코어를 나눠 쓰며 컨텍스트 스위칭만 늘리고, 메인 스레드의 CPU까지 빼앗아 이벤트 루프 지연을 키운다. 그래서 **코어 수에서 메인 스레드 몫을 뺀 값 이하**로 잡는다. I/O를 섞어 쓰는 작업이면 더 늘릴 여지가 있다.

> 💡 코어 수는 `os.availableParallelism()`으로 구한다. 풀 라이브러리(piscina 등)의 스레드 수 기본값은 코어 수를 넘을 수 있으니 직접 확인하고 명시한다.

**컨테이너(쿠버네티스)**: `cpu` limit은 **CPU 스로틀링**으로 강제된다. limit에 가까워지면 커널이 컨테이너의 CPU 접근을 제한한다. 노드가 32코어여도 limit이 2라면 라이브러리가 32를 기준으로 스레드를 만들 수 있고, 그러면 스레드 수만큼 계산이 몰려 limit을 초과하는 순간 **메인 스레드까지 함께 멈춘다.** 풀 크기를 limit 기준으로 환경변수 등으로 명시하고, 스로틀링 지표도 함께 본다.

**과부하**: 풀이 포화되면 대기 큐가 쌓인다. piscina는 `maxQueue` 기본이 **무제한**이라, 방치하면 요청이 메모리에 쌓이며 지연이 끝없이 늘어난다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-nodejs/unit03/pool-overload.png" width="100%">

③처럼 큐에 한도를 두고, 넘으면 **즉시 거절**(HTTP 503 등)해 호출자가 재시도·우회하게 한다(로드 셰딩). `maxQueue: 'auto'`는 `maxThreads`의 제곱을 한도로 잡는다.

**워커 장애 대응**

| **상황**               | **대응**                                                              |
| ---------------------- | --------------------------------------------------------------------- |
| **예외로 종료**        | `'error'` 이벤트로 통지되며 워커는 종료됨 → 리스너를 반드시 달고 풀에서 새 워커로 교체 |
| **무한 루프·너무 긴 작업** | 타임아웃 후 `worker.terminate()` (워커의 JS 실행을 가능한 한 빨리 중단) → 교체   |
| **메모리 폭증**        | `resourceLimits`(`maxOldGenerationSizeMb` 등)로 한도를 두면 초과 시 해당 워커가 종료됨 (JS 힙 한도이며, 전역 메모리 부족이면 프로세스가 중단될 수 있음) |

- 워커가 죽어도 메인은 살아 있을 수 있지만, 이는 `'error'`를 처리했을 때의 이야기다. 리스너를 달지 않으면 메인 스레드에 예외가 전파될 수 있다
- 취소는 piscina의 `run()`에 `AbortSignal`을 넘기면 된다. 실행 중이면 해당 워커가 중단되고 프로미스가 거절된다
- 종료한 작업은 **멱등**하게 재시도할 수 있어야 한다(8절)

<br>

### 6. 클러스터(cluster)와 프로세스 매니저

`cluster` 모듈은 프로세스를 **코어 수만큼 복제(fork)**해 같은 포트로 들어오는 요청을 나눠 받게 한다. 한 프로세스가 막혀도 나머지 프로세스가 요청을 처리한다.

```javascript
const cluster = require('node:cluster');
const os = require('node:os');

if (cluster.isPrimary) {
  for (let i = 0; i < os.availableParallelism(); i++) {
    cluster.fork();
  }
  cluster.on('exit', (worker) => {
    console.log(`worker ${worker.process.pid} 종료 → 재시작`);
    cluster.fork(); // 크래시 시 자동 복구
  });
} else {
  require('./server'); // 각 워커가 동일한 포트로 listen
}
```

- 프라이머리가 연결을 받아 워커에 라운드 로빈으로 분배한다 (Windows는 기본적으로 운영체제가 분배)
- 프로세스 메모리가 분리되므로 **인메모리 세션·캐시·카운터가 워커마다 따로** 존재한다 → Redis 등 외부 저장소로 공유한다
- 실무에서는 PM2 클러스터 모드나 쿠버네티스 레플리카로 같은 효과를 얻는다. 컨테이너에서는 "컨테이너 1개 = 프로세스 1개"로 두고 오케스트레이터가 스케일하는 방식이 일반적이다

> ⚠️ 클러스터는 "느린 요청이 다른 요청을 막는 문제"를 **확률적으로만** 완화한다. 워커 8개 중 하나가 3초 막히면 그 워커에 배정된 요청들은 여전히 3초 기다린다. 특정 엔드포인트의 무거운 계산이 원인이라면 클러스터가 아니라 **워커 스레드나 작업 큐**로 옮긴다.

<br>

### 7. 수단 비교와 선택 기준

| **수단**          | **실행 단위·메모리**                                    | **용도와 장애 격리**                                        |
| ----------------- | ------------------------------------------------------- | ----------------------------------------------------------- |
| **worker_threads** | 같은 프로세스의 스레드, 힙 분리 (`SharedArrayBuffer`로 공유 가능). 구조적 복제·transfer로 통신해 프로세스 간 직렬화보다 부담이 작음 | **CPU 작업 오프로딩.** 워커 오류는 `'error'` 이벤트로 통지 |
| **cluster**        | 별도 Node 프로세스(같은 코드), IPC로 통신(메시지 직렬화) | **HTTP 처리량 확장.** 프로세스 단위로 격리·재시작           |
| **child_process**  | 별도 프로세스(임의 명령·스크립트), IPC·stdio로 통신(직렬화) | 외부 프로그램·다른 언어 실행. 완전 격리                     |

- 대표 도구: worker_threads는 piscina·workerpool, cluster는 PM2 클러스터 모드·k8s 레플리카, child_process는 `spawn`·`exec`·`fork`
- **짧고 나눌 수 있는 작업** → 분할 실행. 코드 변경이 가장 적다
- **특정 API의 무거운 계산**(이미지 처리, 해시, 압축, 대용량 파싱) → **워커 스레드 풀**
- **전체 처리량 부족, 코어가 놀고 있음** → 클러스터·레플리카 (상태를 외부 저장소로 빼는 것이 전제)
- **외부 바이너리(ffmpeg 등)** → `child_process.spawn`. 출력을 스트림으로 받아 메모리 폭증을 막는다 (unit05)
- 배타적이지 않다. 클러스터로 코어를 채우고 각 프로세스 안에서 워커 풀을 두는 조합이 흔하다

**요청-응답 안에서 끝낼지, 작업 큐로 뺄지**는 아래 기준으로 가른다.

| **판단 기준**        | **요청-응답 안에서 처리**           | **작업 큐로 분리**                        |
| -------------------- | ----------------------------------- | ----------------------------------------- |
| **소요 시간**        | 클라이언트·프록시 타임아웃보다 충분히 짧음 | 타임아웃에 근접하거나 초과 (수 초~수 분) |
| **결과 필요 시점**   | 응답 본문에 바로 필요               | 나중에 받아도 됨 (접수 후 알림·조회)      |
| **실패 시 재시도**   | 호출자가 다시 요청하면 충분          | 서버가 보장해야 함 (유실되면 안 됨)       |
| **트래픽 특성**      | 완만                                | 버스트가 커서 평탄화 필요                 |

짧은 계산은 큐를 두는 순간 인프라(브로커·워커 서비스)와 결과 전달 경로가 생겨 오히려 복잡해진다. 요청 안의 워커 풀로 충분한지 먼저 본다.

<br>

### 8. 작업 큐로 분리하면 생기는 문제

큐로 빼면 HTTP 요청과 작업의 생명주기가 분리되면서 새 문제가 생긴다. 워커가 죽으면 같은 작업이 재전달되므로 **작업은 멱등해야 하고**, 실패는 백오프 재시도와 DLQ로 다룬다(common-server/unit06 참고). 응답은 이미 돌려줬으므로 접수 시 작업 ID를 반환하고 클라이언트가 폴링하거나 웹훅·푸시로 결과를 받는다. 생산 속도가 소비 속도보다 빠르면 큐가 무한히 커지므로 5절의 큐 한도처럼 길이 한도를 두고 넘으면 접수를 거절한다(스트림에서의 백프레셔는 unit05 참고).

<br>

### 9. 정리

- 동기 계산 하나가 루프를 점유하면 그 시간만큼 모든 타이머·요청의 지연이 늘어난다. `monitorEventLoopDelay`·`eventLoopUtilization`으로 감지하고 `--cpu-prof`로 원인 함수를 찾는다
- 대응은 **분할 실행 → 워커 스레드 → 클러스터 → 자식 프로세스·작업 큐** 순으로 무거워진다. 분할은 총 시간을 줄이지 못하고, 클러스터는 느린 요청 문제를 해결하지 못한다
- 워커·프로세스 간 데이터는 복사되므로 큰 데이터는 transfer·공유 메모리·외부 저장소를 쓴다
- 워커는 **풀**로 재사용하고, 크기는 코어(컨테이너라면 CPU limit) 이하로, 큐에는 한도를, 작업에는 타임아웃을 둔다
- 큐로 분리하면 중복·재시도·결과 전달·백프레셔를 설계해야 하므로 멱등성이 전제다
