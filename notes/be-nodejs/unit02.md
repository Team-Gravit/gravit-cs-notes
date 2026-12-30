## 마이크로태스크와 매크로태스크

unit01의 이벤트 루프 페이즈는 큰 그림일 뿐, 실제 콜백 실행 순서를 결정하는 것은 **매크로태스크(Macrotask)**와 **마이크로태스크(Microtask)**라는 두 종류의 큐다. 이 규칙을 모르면 "콜백이 언제 도는지"를 예측할 수 없어서, 아직 초기화되지 않은 변수를 콜백이 읽거나 마이크로태스크 재귀로 I/O가 멈추는 버그를 만든다. `process.nextTick`과 Promise가 왜 타이머보다 먼저 실행되는지, 둘 사이의 우선순위는 어떻게 되는지부터 정리한다.

<br>

### 1. 두 종류의 태스크

| **구분**             | **매크로태스크**                                     | **마이크로태스크**                                                 |
| -------------------- | ---------------------------------------------------- | ------------------------------------------------------------------ |
| **대표 API**         | `setTimeout`, `setInterval`, `setImmediate`, I/O 콜백 | `process.nextTick`, `Promise.then/catch/finally`, `queueMicrotask` |
| **큐 위치**          | 이벤트 루프의 **각 페이즈 큐**                       | 페이즈와 무관한 **별도 큐 2개** (nextTick 큐, Promise 큐)          |
| **실행 시점**        | 해당 페이즈 차례가 왔을 때                           | **현재 실행 중인 JS가 끝난 직후**, 다음 매크로태스크 전            |
| **실행 단위**        | 타이머·`setImmediate` 콜백은 하나가 끝날 때마다 마이크로태스크부터 비운다 (Node 11~) | 큐가 **완전히 빌 때까지** 전부                                  |
| **새로 추가된 작업** | 다음 루프 순회에서 처리 (콜백 안에서 예약한 `setImmediate`가 그 예) | 지금 비우는 중에도 계속 실행 (기아 가능)                       |

마이크로태스크는 현재 실행 중인 JS가 끝날 때마다 끼어들어 큐를 비우므로 사실상 **가장 높은 우선순위**를 가진다.

<br>

### 2. 실행 규칙: 콜 스택이 비면 마이크로태스크부터

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-nodejs/unit02/microtask-drain-loop.png" width="100%">

순서는 **동기 코드 → nextTick 큐 → Promise 큐 → 매크로태스크 1개 → nextTick 큐 → Promise 큐 → …** 이다. 그림의 점선 화살표를 보면, Promise 콜백이 새 nextTick을 쌓았을 때 Promise 큐를 **끝까지 비운 뒤** 다시 nextTick 큐로 돌아간다. 반대로 nextTick 큐를 비우다 Promise가 쌓이면 nextTick 큐를 다 비운 뒤 Promise 큐로 넘어간다.

> ⚠️ 이 순서는 CommonJS 기준이다. ESM 최상위 코드에서는 둘의 상대 순서가 달라지므로 nextTick과 Promise의 순서에 의존하는 코드는 쓰지 않는 편이 안전하다 (unit04 참고).

<br>

### 2-1. Node 11에서 바뀐 것

Node 10 이하는 `process.nextTick`과 마이크로태스크를 타이머·`setImmediate` **리스트 전체가 끝난 뒤**(페이즈 사이)에 처리했다. Node 11부터는 **콜백 하나가 끝날 때마다** 비운다. 같은 코드의 결과가 달라지는 예는 다음과 같다.

```javascript
setTimeout(() => {
  console.log('t1');
  Promise.resolve().then(() => console.log('p1'));
}, 0);
setTimeout(() => console.log('t2'), 0);
// Node 10 이하: t1 → t2 → p1
// Node 11 이상: t1 → p1 → t2 (브라우저와 같음)
```

Node 11은 이 시점을 브라우저 동작에 맞췄다. 오래된 블로그의 실행 순서 예제는 이 변경 전 결과일 수 있다.

<br>

### 3. 실행 순서 예제

```javascript
console.log('1 동기');

setTimeout(() => console.log('6 timeout'), 0);
setImmediate(() => console.log('7 immediate'));

Promise.resolve().then(() => {
  console.log('4 promise');
  process.nextTick(() => console.log('5 nextTick in promise'));
});

process.nextTick(() => console.log('3 nextTick'));

console.log('2 동기');
```

| **순서** | **출력**            | **이유**                                                            |
| -------- | ------------------- | ------------------------------------------------------------------- |
| **1, 2** | 동기                | 콜 스택에서 즉시 실행                                               |
| **3**    | nextTick            | 스택이 비자마자 nextTick 큐가 Promise 큐보다 먼저 처리됨            |
| **4**    | promise             | nextTick 큐가 빈 뒤 Promise 큐 처리                                 |
| **5**    | nextTick in promise | Promise 큐를 비운 뒤 새로 쌓인 nextTick을 **매크로태스크 전에** 처리 |
| **6, 7** | timeout → immediate | 메인 모듈에서는 순서가 비결정적일 수 있음 (unit01 참고)             |

<br>

### 4. async/await와 여러 함수의 실행 순서

`async` 함수는 `await`를 만나는 즉시 호출자에게 제어를 돌려주고, 나머지 코드는 **Promise 마이크로태스크**로 예약된다. `await`는 값이 Promise가 아니어도 무조건 한 번 마이크로태스크 큐를 거친다.

```javascript
async function task(name) {
  console.log(name + '1');
  await null;
  console.log(name + '2');
  await null;
  console.log(name + '3');
}
task('a');
task('b');
// 출력: a1 b1 a2 b2 a3 b3
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-nodejs/unit02/promise-queue-interleave.png" width="100%">

그림에서 큐는 **먼저 들어온 것이 먼저** 나가고(FIFO), 재개된 함수가 다시 `await`하면 큐 **맨 뒤**에 선다. 그래서 두 함수가 `a2 b2 a3 b3`처럼 번갈아 실행된다. 줄을 서는 시점은 `await`한 Promise가 이행되는 순간이므로, 위 예는 이미 이행된 값이라 바로 줄을 선 경우다. I/O를 기다리는 `await`라면 이행된 순서대로 재개된다.

`async` 함수 안에서 던진 예외는 동기 `throw`가 아니라 **rejected Promise**가 되므로 `try/catch` 위치에 주의해야 한다. rejection은 마이크로태스크로 전달되므로 같은 이벤트 루프 턴 안에 `.catch`나 `await` + `try/catch`가 붙으면 처리된 것이고, 붙지 않으면 Node가 `unhandledRejection` 이벤트를 발행한다. 이 이벤트가 처리되지 않으면 기본 모드에서 uncaught exception으로 올라가며, `uncaughtException` 리스너가 없으면 프로세스가 종료된다. 판정 시점과 대응(리스너, 종료 전략)은 unit08을 참고한다.

<br>

### 5. process.nextTick vs Promise vs setImmediate

이름 때문에 가장 많이 헷갈리는 세 API다. 역설적으로 `setImmediate`가 가장 늦고 `nextTick`이 가장 빠르다.

| **API**                            | **분류와 실행 시점**                                              | **특징**                                          |
| ---------------------------------- | ----------------------------------------------------------------- | ------------------------------------------------- |
| **process.nextTick**               | 마이크로태스크 (Node 전용 큐). 현재 작업 직후, **가장 먼저**       | Node 고유. I/O에 양보하지 않음                    |
| **Promise.then / queueMicrotask**  | 마이크로태스크 (V8 큐). nextTick 큐 다음                          | Promise는 ECMAScript, `queueMicrotask`는 브라우저에서도 동작. 양보하지 않음 |
| **setImmediate**                   | **매크로태스크**. poll 페이즈가 끝난 직후의 check 페이즈 (같은 순회) | Node 고유. **I/O에 양보함**                       |

> ⚠️ 이름이 반대다. `setImmediate`는 "즉시"가 아니라 **check 페이즈**에서 실행되고, `process.nextTick`은 "다음 틱"이 아니라 **지금 이 작업이 끝나자마자** 실행된다. 역사적 이유로 이름이 뒤바뀐 채 굳어졌다.

<br>

### 6. 흔한 함정

### 6-1. 마이크로태스크 재귀로 인한 I/O 기아

마이크로태스크 큐는 **빌 때까지** 실행되므로, 재귀적으로 자신을 추가하면 이벤트 루프가 poll 페이즈에 도달하지 못한다. `Promise.resolve().then(spin)` 형태의 Promise 재귀도 똑같다.

```javascript
// 안티패턴: nextTick 재귀 → I/O·타이머 기아
function spin() {
  doSmallWork();
  process.nextTick(spin);
}

// 개선: setImmediate로 매 반복마다 I/O에 양보
function spinFriendly() {
  doSmallWork();
  setImmediate(spinFriendly); // 다음 순회에서 재개
}
```

`setImmediate` 콜백 안에서 다시 예약한 `setImmediate`는 같은 순회가 아니라 다음 순회에서 실행되므로, 그 사이에 poll 페이즈의 I/O 콜백이 처리된다. 큰 배열을 나눠 처리하는 "청크 처리"처럼 I/O에 양보해야 하는 반복에는 마이크로태스크가 아닌 매크로태스크로 미뤄야 한다 (unit03 참고). `setTimeout(fn, 0)`도 양보는 하지만 지연이 최소 1ms로 보정되어 `setImmediate`가 더 적합하다.

<br>

### 6-2. 동기·비동기가 섞인 콜백 (Zalgo 문제)

같은 함수가 상황에 따라 콜백을 **동기적으로도, 비동기적으로도** 호출하면 호출 측의 상태 관리가 꼬인다. 호출 측은 "콜백은 나중에 불린다"고 가정하고 호출 뒤에 변수를 채우기 때문이다.

```javascript
// 안티패턴: 히트면 동기, 미스면 비동기 호출
function getUser(id, cb) {
  if (cache.has(id)) return cb(null, cache.get(id));
  db.find(id, cb);
}

let user = null;
getUser(1, () => console.log(user));
user = { id: 1 };
// 캐시 미스: { id: 1 } 출력 / 캐시 히트: null 출력
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-nodejs/unit02/sync-callback-timeline.png" width="100%">

그림의 ②처럼 캐시가 있을 때만 `cb`가 호출 측의 대입(③)보다 먼저 돌아 `null`을 읽는다. 개발·테스트 환경에서는 캐시가 비어 있어 통과하고, 운영에서 간헐적으로 터지는 전형적인 버그다. 해결은 어떤 경로든 **항상 비동기**로 통일하는 것이다.

```javascript
function getUser(id, cb) {
  if (cache.has(id)) {
    // 히트여도 nextTick으로 미뤄 항상 비동기
    return process.nextTick(cb, null, cache.get(id));
  }
  db.find(id, cb);
}
```

> 💡 `EventEmitter`를 상속한 클래스가 생성자 안에서 바로 `this.emit('ready')`를 호출하면 아직 리스너가 등록되기 전이라 이벤트가 유실된다. `process.nextTick(() => this.emit('ready'))`로 미루면 호출자가 `.on('ready', ...)`를 붙인 뒤에 발행된다. Node.js 공식 가이드가 nextTick의 대표 용도로 드는 사례다.

<br>

### 7. 선택 기준과 트레이드오프

| **상황**                              | **권장 API**                    | **트레이드오프**                                          |
| ------------------------------------- | ------------------------------- | --------------------------------------------------------- |
| 비동기 결과를 이어서 처리             | **`Promise` / `async-await`**   | 표준이며 에러 전파가 명확함                               |
| 콜백을 "항상 비동기"로 만들고 싶을 때 | **`process.nextTick`** 또는 **`queueMicrotask`** | 현재 작업 직후 실행. 재귀하면 I/O 기아 |
| 긴 작업을 잘게 나눠 I/O에 양보        | **`setImmediate`**              | 매 반복마다 poll 페이즈를 거치므로 그만큼 느림            |
| 일정 시간 뒤 실행                     | **`setTimeout`**                | "최소" 지연 시간일 뿐 (0은 1ms로 보정됨)                  |
| 브라우저와 코드를 공유하는 라이브러리 | **`queueMicrotask`**            | nextTick은 Node 전용                                      |

Zalgo처럼 "콜백을 항상 비동기로" 만드는 문제라면 `queueMicrotask`를 고르는 것이 기본이다. Node 공식 문서가 "nextTick의 고유 기능이 필요하지 않다면 `queueMicrotask`를 쓰라"고 권하며, 브라우저와 코드를 공유할 수 있다. `nextTick`은 CJS에서 Promise 콜백보다 먼저 실행되어야 할 때(생성자 직후 이벤트 발행 등)만 쓴다. `setImmediate`로도 비동기는 보장되지만 콜백이 poll 페이즈의 I/O 콜백 뒤로 밀려 지연이 크므로, "I/O에 양보해야 하는 반복"이 아니라면 고르지 않는다.

**핵심 정리**

- 타이머·`setImmediate` 콜백이 하나 끝날 때마다 **nextTick 큐 → Promise 큐**를 모두 비운 뒤 다음 매크로태스크로 넘어감 (Node 11부터, 브라우저와 같은 시점)
- 우선순위: **동기 코드 > nextTick > Promise > 타이머·I/O·setImmediate**
- 마이크로태스크 재귀는 I/O 기아를 일으키므로, 반복 양보에는 `setImmediate`를 사용함
- 콜백은 항상 동기 또는 항상 비동기로 통일함
- 페이즈 구조는 **unit01**, 비동기 예외 처리는 **unit08**을 참고할 것
