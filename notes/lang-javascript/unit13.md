## Promise

`Promise`는 **나중에 정해질 결과를 나타내는 객체**예요. 서버 응답처럼 시간이 걸리는 작업은 결과 대신 Promise를 먼저 돌려주고, 결과가 정해지면 등록해 둔 콜백을 실행해요.

<br>

<a id="callback-hell"></a>

### 1. 콜백 지옥

서버에 사용자 정보를 요청하면 JavaScript는 응답을 기다리지 않고 다음 줄을 실행해요. 이렇게 끝나기를 기다리지 않고 진행하는 방식을 **비동기**(Asynchronous)라고 해요. 응답이 온 뒤에 할 일은 콜백으로 넘겨 둬요(unit04 참고).

앞 요청의 결과가 다음 요청에 필요하면 **콜백 안에 콜백**이 들어가요. 사용자를 불러오고, 그 사용자의 주문을 찾고, 그 주문의 배송 상태를 확인하는 코드예요. 세 함수의 콜백은 첫 번째 인수로 오류를, 두 번째 인수로 결과를 받아요.

```javascript
loadUser(1, (err, user) => {
  if (err) return showError(err);

  loadOrder(user, (err, order) => {
    if (err) return showError(err);

    loadStatus(order, (err, text) => {
      if (err) return showError(err);
      showStatus(text);
    });
  });
});
```

단계가 늘 때마다 코드가 안으로 깊어지는 이 모양을 **콜백 지옥**(Callback Hell)이라고 해요.

깊은 들여쓰기보다 더 큰 문제는 **오류 처리**예요. `if (err)`를 단계마다 적어야 하고, 한 곳이라도 빠뜨리면 그 단계의 실패를 놓쳐요.

<br>

<a id="promise-chaining"></a>

### 2. Promise로 이어 쓰기

`getUser`, `getOrder`, `getStatus`는 같은 일을 하지만 콜백을 받지 않고 Promise를 돌려주는 함수예요. 돌려받은 Promise의 `then`에는 **성공했을 때**, `catch`에는 **실패했을 때** 실행할 콜백을 넘겨요.

```javascript
getUser(1)
  .then((user) => getOrder(user))
  .then((order) => getStatus(order))
  .then((text) => showStatus(text))
  .catch((err) => showError(err));
```

이렇게 `then`과 `catch`를 이어 쓰는 것을 **Promise 체이닝**(Promise Chaining)이라고 해요. 콜백은 여전히 쓰지만 **콜백을 넘기는 곳**이 달라졌어요.

| **비교** | **콜백** | **Promise** |
| --- | --- | --- |
| **콜백을 넘기는 곳** | 작업을 시작하는 함수 | 돌려받은 Promise의 `then`, `catch` |
| **다음 작업을 적는 곳** | 콜백 안 | 다음 `then` |
| **오류 처리** | 단계마다 | 마지막 `catch` 한 곳 |

<br>

<a id="promise-states"></a>

### 3. 세 가지 상태

| **상태** | **뜻** | **실행되는 콜백** |
| --- | --- | --- |
| **대기**(pending) | 결과가 아직 정해지지 않음 | 없음 |
| **이행**(fulfilled) | 성공해서 값이 정해짐 | `then`에 넘긴 콜백 |
| **거부**(rejected) | 실패해서 이유(보통 `Error` 객체)가 정해짐 | `catch`에 넘긴 콜백 |

Promise는 `new Promise()`로 직접 만들 수도 있어요. 이때 넘기는 함수를 **실행 함수**(Executor)라고 해요. 실행 함수는 `resolve`와 `reject`를 받아요. `resolve(값)`을 호출하면 이행되고, `reject(오류)`를 호출하면 거부돼요.

```javascript
function makeLatte(hasMilk) {
  return new Promise(
    (resolve, reject) => {
      if (hasMilk) resolve("라떼");
      else reject(new Error("품절"));
    },
  );
}

makeLatte(true).then((message) => {
  console.log(message); // 라떼
});
makeLatte(false).catch((e) => {
  console.log(e.message); // 품절
});
```

한번 이행되거나 거부되면 **상태와 결과가 바뀌지 않아요**. `resolve`를 호출한 뒤에 `reject`를 호출해도 무시돼요. 결과가 정해진 뒤에 `then`을 붙여도 같은 결과를 받을 수 있어요.

> 💡 `resolve`에 다른 Promise를 넘기면 그 Promise의 결과를 따라가요. 넘긴 Promise가 거부되면 `resolve`를 호출했어도 거부돼요.

<br>

<a id="promise-timing"></a>

### 4. 실행 함수와 `then` 콜백의 실행 시점

아래 코드의 `make`가 실행 함수예요. 실행 함수는 `new Promise()`를 호출하는 **즉시** 실행돼요. 반면 `then`에 넘긴 콜백은 **지금 실행 중인 동기 코드가 모두 끝난 뒤** 실행돼요.

```javascript
function make(resolve) {
  console.log("커피 제조 시작");
  resolve("라떼");
}

const order = new Promise(make);

order.then((menu) => {
  console.log(`${menu} 받기`);
});

console.log("진동벨 받기");
```

```
커피 제조 시작
진동벨 받기
라떼 받기
```

`order`가 이미 이행됐어도 `then`의 콜백은 **비동기로** 실행돼요. 그래서 아래에 있는 동기 코드인 `console.log("진동벨 받기")`가 먼저 실행돼요. 자세한 순서는 이벤트 루프가 정해요(common-web unit03 참고).

작업은 `then`을 붙이기 전에 이미 시작돼요. 필요할 때 시작하려면 `const startOrder = () => new Promise(make)`처럼 **함수로 감싸고** 그때 호출해요.

<br>

<a id="then-return-value"></a>

### 5. `then`이 돌려주는 값

`then`은 항상 **새 Promise**를 돌려줘요. 그래서 뒤에 `then`을 또 붙일 수 있어요. 새 Promise의 결과는 콜백이 무엇을 하는지에 따라 정해져요.

| **콜백이 하는 일** | **새 Promise의 결과** |
| --- | --- |
| **값을 돌려줌** | 그 값으로 이행 |
| **아무것도 돌려주지 않음** | `undefined`로 이행 |
| **Promise를 돌려줌** | 그 Promise를 기다렸다가 같은 결과 |
| **오류를 던짐** | 그 오류로 거부 |

콜백이 Promise를 돌려주면 다음 `then`은 그 작업이 끝날 때까지 기다려요. 그래서 `getUser`, `getOrder`, `getStatus`를 안으로 넣지 않고 아래로 이어 쓸 수 있어요.

값을 돌려주면 다음 `then`이 그 값을 받아요. 아래의 `Promise.resolve(4500)`은 `4500`으로 이행된 Promise를 만들어요.

```javascript
const price = Promise.resolve(4500);

price
  .then((won) => won * 2)
  .then((total) => {
    console.log(`두 잔 ${total}원`);
    // 두 잔 9000원
  });
```

이어 쓰지 않고 `price`에 `then`을 따로 붙이면 콜백마다 `price`의 값을 받아요. 앞 콜백이 계산한 값은 앞의 `then`이 돌려준 새 Promise에 들어 있기 때문이에요.

```javascript
const price = Promise.resolve(4500);

price.then((won) => won * 2);
price.then((won) => {
  console.log(`한 잔 ${won}원`);
  // 한 잔 4500원
});
```

<br>

<a id="missing-return"></a>

### 6. `return`을 빠뜨린 버그

콜백에서 Promise를 만들고 돌려주지 않으면 다음 `then`은 **그 Promise를 기다리지 않아요**. 화살표 함수에 `{ }`를 쓰면서 `return`을 빠뜨릴 때 자주 생겨요.

```javascript
function getPoint(name) {
  return new Promise((resolve) => {
    setTimeout(() => {
      resolve(300);
    }, 10);
  });
}

Promise.resolve("모리")
  .then((name) => {
    getPoint(name); // return 없음
  })
  .then((point) => {
    console.log(`적립금 ${point}원`);
    // 적립금 undefined원
  });
```

1. 첫 번째 콜백은 `getPoint`를 호출만 하고 끝나요
2. 돌려준 값이 없으니 다음 `then`은 `getPoint`를 기다리지 않고 `undefined`를 받아요
3. `getPoint`의 결과 `300`은 받는 곳이 없어 사라져요

`return getPoint(name);`으로 고치거나 `(name) => getPoint(name)`으로 줄여 써요.

> ⚠️ `return`을 빠뜨리면 **실패도 놓쳐요**. `getPoint`가 돌려준 Promise는 체이닝에 연결되지 않아서, 거부되어도 마지막 `catch`가 받지 못해요.

<br>

<a id="rejection-and-recovery"></a>

### 7. 실패의 전달과 복구

Promise가 거부되면 `then`의 콜백을 건너뛰고 다음에 나오는 `catch`로 가요. `then`의 콜백에서 오류를 던져도 마찬가지예요.

```javascript
// 항상 품절이라고 가정
function checkStock(menu) {
  const e = new Error(`${menu} 품절`);
  return Promise.reject(e);
}
const pay = () => "결제 완료";
const recommend = (e) => {
  console.log(e.message); // 홍차 품절
  return "라떼 추천";
};
const show = (message) => {
  console.log(message); // 라떼 추천
};

checkStock("홍차")
  .then(pay)
  .catch(recommend)
  .then(show);
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-javascript/unit13/rejection-path.png" alt="checkStock이 거부되면 then(pay)를 건너뛰고 catch(recommend)가 실행되며, 돌려준 값이 then(show)로 전달된다" width="100%">

`catch`도 `then`처럼 새 Promise를 돌려줘요. `recommend`가 오류 없이 값을 돌려줬기 때문에 새 Promise는 **이행**되고, 뒤에 있는 `show`가 실행돼요.

> ⚠️ **로그만 남기는 `catch`**: `catch`에서 로그만 남기면 `undefined`로 이행되어 다음 `then`이 실행돼요. 실패로 남겨야 하면 `throw e`로 다시 던져야 해요.

`then`의 두 번째 인수로도 실패를 받을 수 있어요. 하지만 `then(pay, recommend)`로 쓰면 `pay`에서 난 오류는 같은 `then`의 `recommend`가 받지 못해요. 앞에서 난 실패를 모두 받으려면 `catch`를 뒤에 이어 써요.

로딩 표시를 끄는 것처럼 성공하든 실패하든 할 일은 `finally`에 넣어요.

```javascript
Promise.resolve("주문 목록")
  .finally(() => {
    console.log("로딩 끝"); // 로딩 끝
  })
  .then((result) => {
    console.log(result); // 주문 목록
  });
```

`finally`의 콜백은 `"주문 목록"`을 받지 않지만, 그 값은 **다음 `then`에 그대로 전달돼요**. 실패했을 때는 오류가 다음 `catch`로 전달돼요.

<br>

<a id="unhandled-rejection"></a>

### 8. 처리되지 않은 거부

Promise가 거부됐는데 이어 쓴 끝까지 `catch`가 없는 것을 **처리되지 않은 거부**(Unhandled Rejection)라고 해요. 이때 브라우저는 `unhandledrejection` 이벤트를 발생시키고 콘솔에 오류를 표시해요. Node.js는 기본적으로 프로세스를 종료해요(be-nodejs unit08 참고).

`try...catch`로 감싸기만 해서는 받을 수 없어요.

```javascript
try {
  // 거부된 Promise를 돌려줌
  checkStock("홍차");
} catch (e) {
  // 실행되지 않음
}
```

`checkStock`은 오류를 던지지 않고 거부된 Promise를 **돌려줬기** 때문이에요. `.catch()`를 붙이거나, `try` 안에서 `await`로 기다려야 해요(unit14 참고).

Promise를 돌려주는 함수를 호출했다면 그 자리에서 `catch`까지 붙이거나, Promise를 `return`해서 호출한 쪽에 맡겨요.

```javascript
// 직접 처리하기
function showUser() {
  getUser(1)
    .then((user) => show(user.name))
    .catch((err) => showError(err));
}

// 호출한 쪽에 맡기기
function getUserName() {
  return getUser(1)
    .then((user) => user.name);
}
```

`getUserName`은 Promise를 돌려주니, `getUserName()`을 호출한 쪽에서 `catch`를 붙일 수 있어요. `then`만 붙이고 `return`하지 않으면 실패를 아무도 받지 못해요.

<br>

<a id="promise-combinators"></a>

### 9. 여러 작업의 결과 받기

프로필과 주문 목록처럼 서로의 결과가 필요 없는 요청은 한꺼번에 보내는 편이 빨라요. 하나가 끝나기를 기다렸다가 다음 요청을 보내지 않아도 돼요. 이때 생기는 **Promise 여러 개의 결과**를 받는 메서드는 네 가지예요.

<br>

<a id="all-vs-allsettled"></a>

### 9-1. `all`과 `allSettled`

`Promise.all`은 **모두 이행되면** 결과를 배열로 줘요.

```javascript
function wait(ms, value) {
  return new Promise((resolve) => {
    setTimeout(() => {
      resolve(value);
    }, ms);
  });
}

Promise.all([
  wait(30, "프로필"),
  wait(10, "주문 목록"),
]).then(([profile, orders]) => {
  console.log(profile); // 프로필
  console.log(orders); // 주문 목록
});
```

주문 목록이 먼저 끝나도 결과는 **넘긴 순서**대로 들어 있어요. 두 작업이 함께 진행되어 전체 시간은 40ms가 아니라 30ms 정도 걸려요.

하나라도 거부되면 `Promise.all`은 나머지를 기다리지 않고 바로 거부돼요.

> ⚠️ `Promise.all`이 거부되어도 **나머지 작업은 멈추지 않아요**. 이미 보낸 요청은 끝까지 진행되고, 이어 둔 `then`도 실행돼요. `Promise.all`은 그 결과를 쓰지 않을 뿐이에요. 함께 보낸 저장 요청이 있다면 `all`이 거부된 뒤에도 저장될 수 있어요.

일부가 실패해도 나머지 결과가 필요하면 `Promise.allSettled`를 써요. 모든 결과가 정해질 때까지 기다리고, 작업마다 성공했는지 알려 줘요.

```javascript
const failed = new Error("응답 없음");

Promise.allSettled([
  Promise.resolve("프로필"),
  Promise.reject(failed),
]).then(([profile, ads]) => {
  console.log(profile.status);
  // fulfilled
  console.log(profile.value);
  // 프로필

  console.log(ads.status); // rejected
  console.log(ads.reason.message);
  // 응답 없음
});
```

`allSettled`는 작업이 실패해도 거부되지 않아요. `catch`로는 실패를 알 수 없으니 **`status`를 확인해야 해요**.

<br>

<a id="race-vs-any"></a>

### 9-2. `race`와 `any`

둘 다 결과 하나만 받아요. `race`는 성공이든 실패든 가장 먼저 **정해진** 결과를, `any`는 가장 먼저 **성공한** 결과를 따라가요. 같은 데이터를 서버 세 곳에 요청하는 코드로 비교해 봐요.

```javascript
function ask(ms, text, ok) {
  return new Promise(
    (resolve, reject) => {
      setTimeout(() => {
        if (ok) resolve(text);
        else reject(new Error(text));
      }, ms);
    },
  );
}

const requests = [
  ask(10, "1번 실패", false),
  ask(20, "2번 성공", true),
  ask(30, "3번 성공", true),
];

Promise.race(requests).catch((e) => {
  console.log(e.message); // 1번 실패
});
Promise.any(requests).then((text) => {
  console.log(text); // 2번 성공
});
```

`any`는 모두 거부되면 `AggregateError`로 거부돼요. 각 작업의 오류는 이 객체의 `errors` 배열에 들어 있어요.

`race`는 요청과 타이머를 함께 넣어 시간 제한을 만들 때 써요. 타이머가 먼저 끝나도 요청은 계속되니, 요청까지 멈추려면 `AbortController`로 취소해야 해요(unit14 참고).

<br>

<a id="combinator-comparison"></a>

### 9-3. 네 메서드 비교

앞의 `requests`를 네 메서드에 각각 넘겼을 때 결과가 정해지는 시점이에요.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-javascript/unit13/promise-methods.png" alt="1번 요청이 10ms에 실패하면 race와 all이 거부되고, 2번이 성공한 20ms에 any가, 3번까지 끝난 30ms에 allSettled가 이행된다" width="100%">

| **메서드** | **이행되는 때** | **거부되는 때** |
| --- | --- | --- |
| **`all`** | 모두 이행됨 | 하나라도 거부됨 |
| **`allSettled`** | 모두 결과가 정해짐 | 작업의 실패로는 거부되지 않음 |
| **`race`** | 가장 먼저 정해진 결과가 이행 | 가장 먼저 정해진 결과가 거부 |
| **`any`** | 하나라도 이행됨 | 모두 거부됨 |

네 메서드 모두 작업 수를 제한하지 않아요. 수백 개의 요청을 한꺼번에 보내야 하면 동시에 실행할 수를 직접 나눠야 해요(be-nodejs unit01 참고).

<br>

<a id="promisify"></a>

### 10. 콜백을 받는 함수를 Promise로 바꾸기

콜백을 받는 함수는 `new Promise()`로 감싸면 이어 쓸 수 있어요. 콜백 지옥에서 본 `loadUser`를 감싸서 Promise를 돌려주는 `getUser`로 만들어 봐요.

```javascript
function loadUser(id, callback) {
  setTimeout(() => {
    if (id === 1) {
      const user = { name: "모리" };
      callback(null, user);
    } else {
      callback(new Error("못 찾음"));
    }
  }, 10);
}

function getUser(id) {
  return new Promise(
    (resolve, reject) => {
      loadUser(id, (err, user) => {
        if (err) reject(err);
        else resolve(user);
      });
    },
  );
}

getUser(1).then((user) => {
  console.log(user.name); // 모리
});
```

감쌀 때는 세 가지를 확인해요.

- **성공과 실패를 모두 연결하기**: `reject`를 빠뜨리면 실패했을 때 계속 대기 상태로 남아요
- **나중에 실행되는 콜백에서는 `reject` 호출하기**: 실행 함수에서 바로 던진 오류는 거부로 바뀌지만, `setTimeout` 콜백에서 던진 오류는 바뀌지 않아요. 실행 함수가 끝난 뒤에 나기 때문이에요
- **한 번만 끝나는 작업인지 보기**: 클릭 이벤트처럼 여러 번 일어나는 일은 첫 번째 결과만 남아요

> 💡 `fetch`처럼 이미 Promise를 돌려주는 함수는 `new Promise()`로 다시 감싸지 않아요. `return fetch(url).then(…)`처럼 그대로 돌려주면 실패도 함께 전달돼요.

<br>

<a id="summary"></a>

### 11. 정리

| **질문** | **핵심 답변** |
| --- | --- |
| **콜백 지옥의 문제는?** | 단계마다 깊어지고 오류 처리가 반복됨 |
| **실행 함수는 언제 실행되나?** | `new Promise()`를 호출하는 즉시 |
| **이행된 Promise에 `then`을 붙이면?** | 지금 실행 중인 코드가 끝난 뒤 콜백 실행 |
| **`then`은 무엇을 돌려주나?** | 콜백의 결과로 정해지는 새 Promise |
| **콜백에서 `return`을 빠뜨리면?** | 다음 `then`이 기다리지 않고 `undefined`를 받음 |
| **`catch` 뒤의 `then`은 실행되나?** | `catch`가 오류를 다시 던지지 않으면 실행됨 |
| **`all`에서 하나가 실패하면?** | 바로 거부됨. 나머지 작업은 계속됨 |
| **`race`와 `any`의 차이는?** | `race`는 먼저 정해진 결과, `any`는 먼저 성공한 결과 |
