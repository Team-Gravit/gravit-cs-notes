## async/await

`async/await`는 Promise를 **위에서 아래로 읽는 동기 코드처럼** 쓰는 문법이에요. Promise를 대신하지는 않아요. `async` 함수도 Promise를 돌려주고 `await`도 Promise를 기다려요(unit13 참고).

<br>

<a id="then-chain-limits"></a>

### 1. `then`을 이어 쓸 때의 불편

`then`을 이어 쓰면 다음 콜백은 **바로 앞 단계의 값만** 받아요. 아래에서 `showOrder`는 사용자와 주문이 모두 필요한데 주문만 받아요.

```javascript
getUser(1)
  .then(getOrder) // user를 받음
  .then(showOrder); // order만 받음
```

둘 다 쓰려면 `user`를 받은 콜백 안에서 `then`을 한 번 더 써야 해요. 필요한 값이 늘수록 코드가 다시 안쪽으로 깊어져요.

```javascript
getUser(1).then((user) =>
  getOrder(user).then((order) => {
    // 안쪽이라 user도 사용 가능
    showOrder(user, order);
  }),
);
```

`await`를 쓰면 결과를 변수에 담아 두고 필요한 곳에서 사용할 수 있어요.

```javascript
async function openOrder() {
  const user = await getUser(1);
  const order = await getOrder(user);
  showOrder(user, order);
}
```

`await`는 Promise의 결과를 기다렸다가 **이행된 값**을 꺼내요. 함수 안에서 `await`를 쓰려면 그 함수 앞에 `async`를 붙여야 해요.

<br>

<a id="async-return-value"></a>

### 2. `async` 함수가 돌려주는 값

`async` 함수는 **항상 Promise**를 돌려줘요. 함수 안에서 한 일에 따라 Promise의 결과가 정해져요.

| **함수 안에서 한 일** | **돌려받은 Promise** |
| --- | --- |
| **값을 `return`** | 그 값으로 이행 |
| **`return` 없이 끝남** | `undefined`로 이행 |
| **Promise를 `return`** | 그 Promise와 같은 결과 |
| **오류를 잡지 않음** | 그 오류로 거부 |

숫자를 `return`해도 호출한 쪽은 숫자가 아니라 Promise를 받아요. 값을 꺼내려면 `await`나 `then`을 써야 해요.

```javascript
async function getPrice() {
  return 4500;
}

const wrong = getPrice() + 500;
console.log(wrong);
// [object Promise]500

async function printPrice() {
  const price = await getPrice();
  console.log(price + 500); // 5000
}
printPrice();
```

`getPrice() + 500`은 Promise 객체에 500을 더한 코드예요. Promise 객체는 `+`로 더할 때 문자열 `"[object Promise]"`로 바뀌고 500도 문자열로 이어 붙어요(unit02 참고).

<br>

<a id="await-pause-scope"></a>

### 3. `await`가 멈추는 범위

`await`는 프로그램 전체가 아니라 **`await`가 있는 `async` 함수만** 멈춰요. 그동안 함수를 호출한 쪽은 다음 줄을 실행해요.

```javascript
async function orderLatte() {
  console.log("주문 접수");
  const menu = await "라떼";
  console.log(`${menu} 받기`);
}

orderLatte();
console.log("자리 잡기");
```

```
주문 접수
자리 잡기
라떼 받기
```

1. `orderLatte`를 호출하면 `await`를 만날 때까지 **동기로** 실행해요
2. `await`에서 함수를 멈추고 호출한 쪽으로 돌아가요
3. 기다리던 결과가 나오고 **실행 중인 동기 코드도 모두 끝나면** 멈춘 곳부터 이어서 실행해요

`"라떼"`처럼 Promise가 아닌 값은 이미 이행된 Promise로 바꿔서 기다려요. 결과가 이미 있어도 함수는 한 번 멈춰요. 멈춘 뒤의 코드는 `then`에 넘긴 콜백처럼 동기 코드가 끝난 뒤에 실행되기 때문이에요(common-web unit03 참고).

`async`만 붙이고 `await`를 쓰지 않으면 함수는 멈추지 않고 **끝까지 동기로** 실행돼요. 오래 걸리는 계산에 `async`를 붙여도 호출한 쪽은 계산이 끝날 때까지 다음 줄로 넘어가지 못해요.

`await`는 `async` 함수 안이나 모듈의 가장 바깥에서 쓸 수 있어요(unit15 참고). `async`가 없는 함수에서 쓰면 `SyntaxError`가 나요. `async` 함수 안에 있는 콜백이라도 콜백에 `async`가 없으면 마찬가지예요.

<br>

<a id="async-error-handling"></a>

### 4. `try...catch`로 실패 잡기

기다리던 Promise가 거부되면 `await`는 그 자리에서 **오류를 던져요**. 그래서 동기 코드처럼 `try...catch`로 받을 수 있어요.

```javascript
// 거부된 Promise를 돌려줌
async function getUser() {
  throw new Error("응답 없음");
}

async function getName() {
  try {
    const user = await getUser();
    return user.name;
  } catch (e) {
    console.log(e.message);
    // 응답 없음
    return "손님";
  }
}

getName().then((name) => {
  console.log(`${name}, 반가워요`);
  // 손님, 반가워요
});
```

`getName`에 `try...catch`가 없으면 `getName()`이 돌려준 Promise가 거부돼요. 오류는 `getName()`을 기다리는 쪽에 전달돼요. `await`로 기다리면 `try...catch`로, `then`을 이어 쓰면 `catch` 메서드로 받아요.

> 💡 `fetch`는 서버가 404나 500으로 응답해도 **이행돼요**. 네트워크가 끊겨 응답을 받지 못하면 `TypeError`로 거부돼요. 응답이 성공인지는 `response.ok`로 확인하고, 실패라면 오류를 직접 던져야 `catch`로 가요.

<br>

<a id="missing-await"></a>

### 5. `await`를 빠뜨려 놓친 오류

`try` 안에서 `await` 없이 Promise를 돌려주면 `catch`가 오류를 받지 못해요.

```javascript
// 항상 실패한다고 가정
async function save() {
  throw new Error("저장 실패");
}

async function trySave() {
  try {
    return save(); // await 없음
  } catch (e) {
    return "나중에 다시 저장";
  }
}

trySave().catch((e) => {
  console.log(`놓침: ${e.message}`);
  // 놓침: 저장 실패
});
```

`save()`는 오류를 던지지 않고 거부된 Promise를 돌려줘요. `trySave`는 그 결과를 기다리지 않고 `try`를 끝내서 `catch`가 실행되지 않아요. 그래서 `trySave()`가 돌려준 Promise도 같은 오류로 거부돼요.

`return await save();`로 고치면 `await`가 `try` 안에서 오류를 던져요. 그래서 `catch`가 받고 `"나중에 다시 저장"`을 돌려줘요.

`save();`처럼 호출만 해도 실패를 놓쳐요. 받는 곳이 없어 **처리되지 않은 거부**(Unhandled Rejection)가 되면 브라우저는 콘솔에 오류를 표시하고, Node.js는 기본적으로 프로세스를 종료해요.

> 💡 방문 기록 전송처럼 일부러 기다리지 않을 때는 `sendLog().catch(reportError)`처럼 `catch`를 붙여요. 기다리지는 않아도 실패는 받을 수 있어요.

<br>

<a id="sequential-vs-concurrent"></a>

### 6. 차례로 실행과 동시에 실행

`await`를 연달아 쓰면 앞 작업이 끝난 뒤에 다음 작업을 시작해요. 아래 두 요청은 각각 100ms가 걸린다고 가정해요.

```javascript
// 차례로: 약 200ms
async function loadInOrder() {
  const profile = await getProfile();
  const orders = await getOrders();
  return { profile, orders };
}

// 동시에: 약 100ms
async function loadTogether() {
  const [profile, orders] =
    await Promise.all([
      getProfile(),
      getOrders(),
    ]);
  return { profile, orders };
}
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-javascript/unit14/sequential-concurrent.png" alt="차례로 실행하면 프로필이 도착한 뒤 주문을 요청해 200ms가 걸리고, 동시에 실행하면 둘 다 100ms에 도착한다" width="100%">

| **상황** | **방법** |
| --- | --- |
| **앞의 결과가 다음 작업에 필요함** | `await`를 차례로 |
| **서로의 결과가 필요 없음** | `Promise.all`로 동시에 |

> ⚠️ **먼저 호출하고 하나씩 기다리기**: 두 함수를 먼저 호출하고 `await`를 하나씩 붙여도 작업은 동시에 진행돼요. 하지만 나중에 기다리는 작업이 먼저 실패하면 그 실패를 제때 받지 못해요.

```javascript
async function loadRisky() {
  // 300ms 뒤 성공
  const p = getProfile();
  // 100ms 뒤 실패
  const o = getOrders();

  await p; // 300ms까지 멈춤
  await o; // 실패를 받는 곳
}
```

100ms에 `o`가 거부될 때 함수는 아직 `await p`에 멈춰 있어요. `await o`를 실행하기 전이라 `o`는 처리되지 않은 거부가 돼요. `loadRisky()`에 `catch`를 붙여도 마찬가지예요.

`await Promise.all([p, o])`로 바꾸면 처음부터 두 Promise를 함께 기다려서 100ms에 바로 실패를 받아요.

<br>

<a id="await-in-loop"></a>

### 7. 반복문과 `forEach`

`forEach`는 콜백이 돌려준 Promise를 **기다리지 않아요**. 콜백에 `async`를 붙여도 전송이 끝나기 전에 다음 줄로 넘어가요.

```javascript
// 전송에 10ms가 걸린다고 가정
function send(name) {
  return new Promise((resolve) => {
    setTimeout(resolve, 10);
  });
}

async function sendAll(names) {
  names.forEach(async (name) => {
    await send(name);
    console.log(`${name}에게 전송`);
  });
  console.log("전송 완료");
}

sendAll(["모리", "코코"]);
```

```
전송 완료
모리에게 전송
코코에게 전송
```

`await`는 자기가 들어 있는 `async` 콜백만 멈춰요. 바깥의 `sendAll`은 멈추지 않아요. `sendAll`에서 기다리려면 둘 중 하나로 바꿔요.

```javascript
// 한 명씩 차례로
async function sendInOrder(names) {
  for (const name of names) {
    await send(name);
  }
}

// 모두 동시에
async function sendTogether(names) {
  await Promise.all(names.map(send));
}
```

`for...of`의 `await`는 `sendInOrder` 안에 바로 있어서 `sendInOrder`를 멈춰요. 그래서 한 명에게 전송이 끝나야 다음 사람에게 보내요. `map`은 `send`가 돌려준 Promise를 배열로 모으고, `Promise.all`이 그 배열을 기다려요.

> ⚠️ `filter`에 `async` 콜백을 넘기면 아무것도 걸러지지 않아요. 콜백이 항상 Promise를 돌려주는데, 객체인 Promise는 **참 같은 값**이기 때문이에요.

받는 사람이 수천 명이면 `sendTogether`는 요청 수천 개를 한꺼번에 보내요. 이때는 동시에 보낼 수를 제한해야 해요(be-nodejs unit01 참고).

<br>

<a id="abort-controller"></a>

### 8. `AbortController`로 취소하기

Promise에는 취소하는 메서드가 없어요. `fetch` 요청을 취소하려면 `AbortController`의 **신호**(signal)를 함께 넘겨요. 취소하는 쪽이 `abort()`를 호출하면 `fetch`는 이 신호로 취소를 알게 돼요.

검색어를 입력할 때마다 요청하면 이전 검색의 응답이 늦게 도착해 최신 결과를 덮어쓸 수 있어요. 새로 검색할 때 이전 요청을 취소하면 이런 문제를 막을 수 있어요.

```javascript
let controller;

async function search(url) {
  // 이전 요청이 있으면 취소
  controller?.abort();
  controller = new AbortController();
  const { signal } = controller;

  try {
    const res = await fetch(url, {
      signal,
    });
    if (!res.ok) {
      throw new Error("검색 실패");
    }
    // 본문을 읽어 객체로 변환
    const data = await res.json();
    showResult(data);
  } catch (e) {
    // 일부러 취소한 것은 오류가 아님
    if (e.name === "AbortError") {
      return;
    }
    throw e;
  }
}
```

`abort()`를 호출하면 기다리던 `fetch`가 `AbortError`로 거부돼요. 응답 본문을 읽는 중이었다면 `res.json()`이 거부돼요. 한번 취소한 신호는 다시 쓸 수 없어서 요청마다 `AbortController`를 새로 만들어요.

시간 제한만 필요하면 `signal`에 `AbortSignal.timeout(5000)`을 넘겨요. 5초가 지나면 `TimeoutError`로 거부돼요.

> ⚠️ 취소하면 브라우저는 응답을 더 기다리지 않지만, **서버가 이미 시작한 일까지 되돌리지는 못해요**. 결제나 저장 요청을 취소했다면 실제로 처리됐는지 서버에서 다시 확인해야 해요.

<br>

<a id="summary"></a>

### 9. 정리

| **질문** | **핵심 답변** |
| --- | --- |
| **`async` 함수가 숫자를 `return`하면?** | 그 숫자로 이행된 Promise를 돌려줌 |
| **`await`는 무엇을 멈추나?** | `await`가 있는 `async` 함수만 |
| **기다리던 Promise가 거부되면?** | `await` 자리에서 오류를 던짐 |
| **`try` 안에서 `return await`를 쓰는 이유는?** | 기다려야 `catch`가 실패를 받음 |
| **서로 필요 없는 작업 두 개는?** | `Promise.all`로 동시에 실행 |
| **`forEach`에서 `await`를 써도 기다리지 않는 이유는?** | `forEach`가 콜백의 Promise를 무시함 |
| **`fetch`를 취소하려면?** | `AbortController`의 신호를 넘기고 `abort()` 호출 |
