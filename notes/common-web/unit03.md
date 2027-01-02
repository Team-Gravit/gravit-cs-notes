## 이벤트 루프와 실행 순서

**이벤트 루프(Event Loop)**는 콜 스택이 비면 대기 중인 콜백을 큐에서 꺼내 실행하는 장치다. JavaScript는 **단일 스레드**지만 이 장치 덕분에 타이머·네트워크·사용자 입력을 기다리면서도 다른 일을 할 수 있다.

<br>

### 1. 왜 이벤트 루프가 필요한가

브라우저의 **메인 스레드** 하나가 JavaScript 실행, 화면 렌더링, 입력 처리를 모두 맡는다. 네트워크 응답을 콜 스택에서 그대로 기다리면, 응답이 올 때까지 클릭도 화면 갱신도 처리할 수 없다.

| **기다리는 방법** | **결과** |
| --- | --- |
| **그 자리에서 대기(블로킹)** | 대기 시간만큼 화면이 멈춤 |
| **여러 스레드가 JS 실행** | 같은 DOM을 동시에 고칠 수 있어 동기화가 필요 (operating-system unit08 참고) |
| **대기는 맡기고 콜백으로 받기** | 스레드 하나로도 멈추지 않음. **이벤트 루프 방식** |

<br>

### 2. 구성 요소

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-web/unit03/event-loop-structure.png" width="100%">

콜 스택은 JavaScript 엔진(V8 등)에 있지만, Web API·큐·이벤트 루프는 **호스트 환경(브라우저, Node.js)**이 제공한다. 객체가 저장되는 힙도 엔진 쪽에 있다.

| **구성 요소** | **역할** | **예시** |
| --- | --- | --- |
| **콜 스택** | 실행 중인 함수를 쌓는 곳. 비어야 다음 작업 진행 | 함수 호출·반환 |
| **Web API** | 비동기 작업의 대기를 브라우저가 대신 처리 | `setTimeout`, `fetch`, DOM 이벤트, `IntersectionObserver` |
| **태스크 큐** | 태스크(매크로태스크)가 대기. 한 번에 **하나씩** 꺼냄 | `setTimeout` 콜백, 이벤트 핸들러, I/O 완료 |
| **마이크로태스크 큐** | 현재 태스크 직후 **빌 때까지 전부** 실행 | `Promise.then`, `queueMicrotask`, `MutationObserver` |

> 💡 "싱글 스레드인데 어떻게 비동기 처리를 하나요?"의 핵심은 **"JS 실행은 한 스레드지만, 타이머·네트워크 대기는 브라우저가 맡고 완료된 콜백만 큐를 거쳐 콜 스택으로 돌아온다"**이다.

<br>

### 3. 태스크와 마이크로태스크

### 3-1. 처리 규칙

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-web/unit03/loop-cycle.png" width="100%">

핵심 차이는 **"하나만"과 "전부"**다. 그래서 마이크로태스크가 마이크로태스크를 계속 추가하면 ②가 끝나지 않아 렌더링과 다음 태스크가 **무한히 미뤄진다**.

<br>

### 3-2. 실행 순서 예제

```javascript
console.log('1: script start');

setTimeout(() => console.log('5: setTimeout'), 0);

Promise.resolve()
  .then(() => console.log('3: promise 1'))
  .then(() => console.log('4: promise 2'));

console.log('2: script end');

// 출력 순서: 1 → 2 → 3 → 4 → 5
```

스크립트 실행 자체가 하나의 태스크다. 그 안에서 예약한 마이크로태스크(3, 4)가 모두 끝나야 다음 태스크(5)로 넘어간다.

`async/await`도 같은 규칙이다. `await` 뒤의 코드는 마이크로태스크로 이어서 실행된다.

```javascript
async function run() {
  console.log('A');
  await null;          // 함수를 중단하고 호출한 곳으로 돌아감
  console.log('C');    // 마이크로태스크로 재개
}
run();
console.log('B');
// 출력: A → B → C
```

<br>

### 4. 타이머는 정확하지 않다

### 4-1. 지연 시간은 최솟값

`setTimeout(fn, 100)`은 100ms 뒤에 **실행**한다는 뜻이 아니다. 100ms가 지나면 콜백이 태스크 큐에 들어갈 수 있게 되고, 앞선 작업이 끝나야 실행된다. `setTimeout(fn, 0)`도 "즉시"가 아니라 **현재 태스크와 마이크로태스크가 모두 끝난 뒤의 새 태스크**다.

여기에 브라우저의 제한이 더해진다.

| **상황** | **지연** |
| --- | --- |
| **타이머 중첩 깊이가 5를 넘음** | 최소 **4ms**로 강제 (HTML 명세) |
| **백그라운드 탭** | 부하·배터리를 아끼려고 Chrome은 숨겨진 페이지의 타이머를 약 **1초**에 한 번 확인하고, 5분 넘게 숨겨지는 등의 조건이 겹치면 **1분**에 한 번만 확인 |

<br>

### 4-2. setInterval과 재귀 setTimeout

`setInterval`은 콜백이 끝났는지와 상관없이 주기를 맞추려 한다. 스레드가 하나라 콜백이 겹쳐 실행되지는 않지만, 콜백이 주기보다 길면 다음 실행이 밀린다. Node.js는 다음 시각을 콜백 **시작 시점**부터 재므로 실행이 간격 없이 이어진다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-web/unit03/interval-vs-timeout.png" width="100%">

재귀 `setTimeout`은 작업이 **끝난 뒤** 다음 타이머를 예약하므로 실행 사이의 간격이 보장된다. 대신 시작 주기는 작업 시간만큼 길어진다.

```javascript
async function poll() {
  try {
    await refresh();          // 요청이 끝날 때까지 기다린 뒤
  } finally {
    setTimeout(poll, 5000);   // 5초 후 다음 실행을 예약
  }
}
```

`setInterval`에 비동기 요청을 넣으면 응답을 기다리지 않고 다음 요청을 보내므로, 요청이 겹치고 응답 순서가 뒤바뀔 수 있다.

<br>

### 4-3. 정확한 카운트다운 만들기

콜백이 불릴 때마다 `남은 초 - 1`을 하면 지연이 그대로 누적된다. **종료 시각을 정해 두고 매번 현재 시각과의 차이를 계산**하면, 콜백이 늦게 불려도 표시되는 값은 맞는다.

```javascript
const endAt = Date.now() + 60_000;   // 종료 시각
let timerId;

function tick() {
  clearTimeout(timerId);             // 타이머가 겹치지 않게
  const left = Math.max(0, endAt - Date.now());
  label.textContent = Math.ceil(left / 1000);
  if (left > 0) timerId = setTimeout(tick, 250);
}
tick();

// 탭으로 돌아오면 타이머를 기다리지 않고 바로 갱신
document.addEventListener('visibilitychange', () => {
  if (!document.hidden) tick();
});
```

<br>

### 5. 비동기 에러는 어디서 잡히나

### 5-1. setTimeout 콜백의 에러

```javascript
try {
  setTimeout(() => { throw new Error('실패'); }, 0);
} catch (e) {
  // 실행되지 않음
}
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-web/unit03/trycatch-stack.png" width="100%">

에러는 던져진 시점의 콜 스택을 따라 전파된다. 따라서 `try-catch`는 **콜백 안에** 있어야 한다.

<br>

### 5-2. await가 있을 때와 없을 때

```javascript
try {
  await request();   // 거부되면 이 줄에서 throw → catch가 잡음
} catch (e) { /* 처리 */ }

try {
  request();         // Promise만 받고 try를 빠져나감
} catch (e) { /* 나중에 거부돼도 오지 않음 */ }
```

`await`는 거부(rejection)를 **그 위치의 throw로 바꿔** 준다. `await`가 없으면 `.catch()`를 붙여야 한다.

<br>

### 5-3. 처리되지 않은 거부

거부된 Promise에 핸들러가 없어도 바로 문제 삼지는 않는다. 브라우저는 **마이크로태스크 체크포인트**에서 아직 핸들러가 붙지 않은 Promise를 모아 두고, 별도의 태스크로 `unhandledrejection` 이벤트를 발생시킨다. 그 뒤에 `setTimeout` 안에서 `.catch()`를 붙이면 보통 이미 늦다.

```javascript
window.addEventListener('unhandledrejection', (event) => {
  reportError(event.reason);   // 에러 모니터링 서버로 전송하는 함수
});
```

이 이벤트는 누락을 찾는 **마지막 안전망**이다. 발견한 곳에는 `await` + `try-catch`나 `.catch()`를 추가한다. Node.js에서는 `process`의 `unhandledRejection` 이벤트가 같은 역할을 한다 (be-nodejs unit08 참고).

<br>

### 6. 렌더링은 언제 일어나는가

브라우저는 보통 화면 주사율(60Hz면 약 16.7ms)에 맞춰 렌더링 기회를 만든다. 매 태스크마다 렌더링하지는 않으며, 실행 중인 태스크가 끝나야 렌더링할 수 있다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-web/unit03/render-timeline.png" width="100%">

렌더링 단계는 **rAF 콜백 → 스타일 계산 → 레이아웃 → 페인트 → 합성** 순서다 (unit01 참고).

| **구분** | **requestAnimationFrame(rAF)** | **setTimeout** |
| --- | --- | --- |
| **실행 시점** | 다음 렌더링 **직전** | 지연이 지난 뒤의 태스크 |
| **스타일 변경** | 그 프레임에 바로 반영 | 화면 주기와 어긋나 한 프레임에 두 번 실행되거나 건너뛸 수 있음 |

그래서 애니메이션에는 rAF를 쓴다. 콜백은 등록할 때마다 한 번만 실행되므로, 계속 움직이려면 콜백 안에서 다시 등록한다.

스타일을 바꿔도 그 태스크가 끝나기 전에는 화면에 그려지지 않는다.

```javascript
// 안티패턴: 태스크가 끝날 때까지 스피너가 화면에 안 보임
button.addEventListener('click', () => {
  spinner.hidden = false;
  heavyComputation();
  spinner.hidden = true;
});

// 개선: 한 프레임을 그리게 한 뒤 무거운 작업 실행
button.addEventListener('click', () => {
  spinner.hidden = false;
  requestAnimationFrame(() => {   // 렌더링 직전
    setTimeout(() => {            // 렌더링 뒤의 새 태스크
      heavyComputation();
      spinner.hidden = true;
    }, 0);
  });
});
```

> 💡 `rAF` 안에서 바로 무거운 작업을 하면 렌더링 직전이라 그 프레임이 또 밀린다. `setTimeout`으로 한 번 더 감싸야 작업이 렌더링 **뒤**로 간다.

<br>

### 7. 긴 태스크와 UI 멈춤

**50ms를 넘는 태스크(Long Task)**는 실행되는 동안 입력 처리와 렌더링을 막아, **INP** 지표를 악화시킨다 (unit10 참고). 해결책은 작업을 쪼개 중간에 양보하거나, 다른 스레드로 옮기는 것이다.

| **방법** | **원리** | **주의할 점** |
| --- | --- | --- |
| **setTimeout 분할** | 작업 단위마다 새 태스크로 넘김 | 순서는 직접 관리, 중첩되면 4ms 지연 |
| **scheduler.yield()** | 양보한 뒤 남은 작업을 우선해서 재개 | Safari 미지원 (Chrome 129+, Firefox 142+) |
| **requestIdleCallback** | 브라우저가 한가할 때 실행 | 실행 시점이 보장되지 않음 |
| **Web Worker** | 별도 스레드에서 계산 | DOM 접근 불가, 메시지로 결과 전달 |

우선순위를 지정해 태스크를 예약할 때는 `scheduler.postTask()`를 쓴다.

```javascript
// 큰 배열을 나눠 처리해 사이사이에 렌더링과 입력 처리를 허용
async function processInChunks(items, size = 500) {
  for (let i = 0; i < items.length; i += size) {
    items.slice(i, i + size).forEach(handle);
    await new Promise((r) => setTimeout(r, 0));  // 양보
  }
}
```

> ⚠️ **Promise만으로는 양보되지 않는다**: `await Promise.resolve()` 뒤의 코드는 마이크로태스크라서 렌더링보다 먼저 실행된다. 양보하려면 `setTimeout`, `MessageChannel`, `scheduler.yield()`처럼 **새 태스크로 이어지는 방법**을 써야 한다.

<br>

### 8. 브라우저와 Node.js의 차이

Node.js의 이벤트 루프는 libuv 기반이며 렌더링 단계가 없다. 대신 루프가 **timers → pending callbacks → poll → check → close callbacks** 같은 **페이즈(phase)**로 나뉜다 (be-nodejs unit01 참고).

브라우저와 같이 마이크로태스크는 콜백 하나가 끝날 때마다 비운다 (be-nodejs unit02 참고). Node 전용 `process.nextTick`은 Promise 콜백보다 먼저 실행되지만, ES 모듈 최상위에서는 Promise 콜백이 먼저 실행된다. `setImmediate`와 `setTimeout(fn, 0)`의 순서는 호출 위치에 따라 달라진다 (be-nodejs unit01 참고).

> ⚠️ 서버에서도 JS 실행은 한 스레드이므로, 한 요청의 CPU 작업이 길면 **다른 모든 요청의 콜백이 기다린다**. `worker_threads`나 별도 프로세스로 분리한다 (be-nodejs unit03 참고).

<br>

### 9. 정리

| **질문** | **핵심 답변** |
| --- | --- |
| **Promise.then이 setTimeout보다 먼저인 이유** | 마이크로태스크는 현재 태스크 직후 **전부** 실행하고, 그다음에야 다음 태스크를 꺼냄 |
| **타이머가 늦는 이유** | 지연은 최솟값이며, 콜 스택이 비어야 실행됨 |
| **try-catch가 콜백 에러를 못 잡는 이유** | 콜백은 `try`가 사라진 새 콜 스택에서 실행됨 |
| **UI가 멈추는 원인** | 긴 태스크나 끝나지 않는 마이크로태스크가 렌더링 기회를 막음 |
