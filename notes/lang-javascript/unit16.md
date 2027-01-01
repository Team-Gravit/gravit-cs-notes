## 이터러블과 제너레이터

**이터러블**(Iterable)은 배열처럼 `for...of`로 값을 하나씩 꺼낼 수 있는 객체이고, **제너레이터**(Generator)는 그런 객체를 짧은 코드로 만드는 방법이에요. 둘을 알면 일반 객체에 `for...of`를 쓸 수 없는 이유를 설명하고 값을 필요한 만큼만 만들 수 있어요.

<br>

<a id="for-of-vs-for-in"></a>

### 1. `for...of`와 `for...in`

이름은 비슷하지만 꺼내는 것이 달라요. `for...of`는 **값**을, `for...in`은 **프로퍼티 이름**을 꺼내요.

```javascript
const prices = [4500, 3000];

for (const price of prices) {
  console.log(price + 500);
}
// 5000
// 3500

for (const i in prices) {
  console.log(i + 1);
}
// 01
// 11
```

배열도 객체라서 `0`, `1` 같은 번호가 프로퍼티 이름이에요. `for...in`은 프로퍼티 이름을 문자열로 꺼내니 `i`는 숫자가 아니라 `"0"`, `"1"`이에요. 그래서 `i + 1`은 덧셈이 아니라 문자열 이어 붙이기가 돼요(unit02 참고).

| **비교** | **`for...of`** | **`for...in`** |
| --- | --- | --- |
| **꺼내는 것** | 값 | 문자열로 된 프로퍼티 이름 |
| **쓸 수 있는 대상** | 배열, 문자열, `Map`, `Set` 같은 이터러블 | 객체 |
| **물려받은 프로퍼티** | 관계없음 | 함께 나올 수 있음 |

배열에는 `for...of`를 써요. 번호도 필요하면 `prices.entries()`로 `[번호, 값]`을 꺼내요.

일반 객체를 `for...of`에 넣으면 `TypeError`가 나요. `Object.entries`로 `[이름, 값]`이 담긴 배열을 만들면 하나씩 꺼낼 수 있어요.

```javascript
const stock = { latte: 3, mocha: 0 };

const entries = Object.entries(stock);
for (const [menu, count] of entries) {
  console.log(`${menu} ${count}잔`);
}
// latte 3잔
// mocha 0잔
```

<br>

<a id="iterable-and-iterator"></a>

### 2. 이터러블과 이터레이터

값을 처음부터 하나씩 꺼내는 것을 **순회**라고 해요. 배열 `menus`를 순회할 때는 두 객체가 일을 나눠 맡아요.

- **이터러블**: 순회할 수 있는 객체예요. 여기서는 `menus`예요
- **이터레이터**(Iterator): 값을 하나씩 꺼내 주는 객체예요. `menus`를 순회하기 시작할 때 만들어지고, **어디까지 꺼냈는지** 기억해요

둘은 가지고 있는 메서드로 구분해요.

| **이름** | **있어야 하는 메서드** | **메서드가 하는 일** |
| --- | --- | --- |
| **이터러블** | `Symbol.iterator` | 이터레이터를 돌려줌 |
| **이터레이터** | `next` | 다음 값을 꺼내 줌 |

`Symbol.iterator`는 다른 프로퍼티 이름과 겹치지 않도록 JavaScript가 미리 정해 둔 이름이에요. `for...of`는 이 메서드가 있으면 배열이 아니어도 순회해요.

`next()`는 `{ value, done }` 모양의 객체를 돌려줘요. `value`는 꺼낸 값이고, `done`은 **끝났는지**를 나타내요. `for...of`가 하는 일을 직접 해 보면 이래요.

```javascript
const menus = ["라떼", "모카"];

const iterator =
  menus[Symbol.iterator]();

console.log(iterator.next());
// { value: '라떼', done: false }
console.log(iterator.next());
// { value: '모카', done: false }
console.log(iterator.next());
// { value: undefined, done: true }
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-javascript/unit16/next-steps.png" alt="for...of가 next를 부를 때마다 라떼와 모카를 차례로 받고, 세 번째에 done이 true라서 반복을 끝낸다" width="100%">

`done`이 `true`가 되면 `for...of`는 반복을 끝내요. 마지막 `value`는 사용하지 않아요. 이터레이터는 값이 모두 몇 개인지 알려 주지 않아서, 끝까지 꺼내 봐야 개수를 알 수 있어요.

일반 객체에는 `Symbol.iterator`가 없어요. 프로퍼티의 이름을 꺼낼지, 값을 꺼낼지, 둘 다 꺼낼지 정해져 있지 않아서 `Object.keys`, `Object.values`, `Object.entries` 중에서 직접 골라요.

<br>

<a id="iterable-consumers"></a>

### 3. 이터러블을 받는 문법

`for...of` 말고도 값을 하나씩 꺼내 쓰는 문법과 함수가 있어요. 배열을 넣는 자리처럼 보이지만 문자열, `Map`, `Set`도 이터러블이라 똑같이 넣을 수 있어요. 아래의 `tags`는 `Set`이에요.

| **쓰는 곳** | **예** |
| --- | --- |
| **전개 구문** | `[...tags]`, `f(...tags)` |
| **배열의 구조 분해** | `const [first] = tags` |
| **배열로 바꾸기** | `Array.from(tags)` |
| **`Map`, `Set` 만들기** | `new Set(tags)` |
| **여러 Promise 기다리기** | `Promise.all(requests)` |

`map`이나 `filter`는 배열의 메서드라서 `Set`이나 `Map`에는 없어요. 먼저 배열로 바꾼 뒤에 사용해요.

```javascript
const names = ["할인", "신상"];
const tags = new Set(names);

const labels = [...tags].map(
  (tag) => `#${tag}`,
);
console.log(labels);
// [ '#할인', '#신상' ]
```

> 💡 `Array.from`은 이터러블이 아니어도 `length`와 번호로 된 프로퍼티가 있는 **유사 배열**(Array-like)을 받아요. `Array.from({ length: 3 }, (_, i) => i + 1)`은 `[1, 2, 3]`이에요. 전개 구문은 이터러블만 받아서 `[...{ length: 3 }]`은 `TypeError`가 나요.

<br>

<a id="custom-iterable"></a>

### 4. 직접 이터러블 만들기

`Symbol.iterator` 메서드를 넣으면 직접 만든 객체도 `for...of`로 순회할 수 있어요. 아래 `pages`는 첫 페이지와 마지막 페이지만 저장하고, 페이지 번호는 꺼낼 때 만들어요.

```javascript
const pages = {
  first: 1,
  last: 3,

  // 이터레이터를 만들어 돌려줌
  [Symbol.iterator]() {
    let page = this.first;
    const last = this.last;
    return {
      next() {
        const value = page;
        page += 1;
        const done = value > last;
        return { value, done };
      },
    };
  },
};

console.log([...pages]);
// [ 1, 2, 3 ]
console.log([...pages]);
// [ 1, 2, 3 ]
```

`Symbol.iterator`를 호출할 때마다 `page`가 새로 생겨요. 그래서 `pages`는 몇 번을 순회해도 처음부터 시작해요. `next`가 `page`를 계속 읽고 바꿀 수 있는 것은 클로저 덕분이에요(unit09 참고).

동작은 하지만 번호 세 개를 꺼내려고 쓴 코드가 길어요. **어디까지 꺼냈는지** 저장하고, 끝났는지 확인하고, `{ value, done }`을 만드는 일을 모두 직접 해야 하기 때문이에요.

<br>

<a id="generator-function"></a>

### 5. 제너레이터 함수

`function*`로 선언한 **제너레이터 함수**는 어디까지 꺼냈는지 저장하고 `{ value, done }`을 만드는 일을 대신 해 줘요. 꺼내 줄 값 앞에 `yield`만 적으면 돼요.

```javascript
function* makePages(first, last) {
  let page = first;
  while (page <= last) {
    yield page;
    page += 1;
  }
}

const pages = makePages(1, 3);
console.log([...pages]);
// [ 1, 2, 3 ]
```

제너레이터 함수를 호출하면 **본문을 실행하지 않고** 제너레이터 객체를 돌려줘요. `next()`를 호출해야 본문이 실행되고, `yield`를 만나면 값을 돌려주고 그 자리에서 멈춰요. 다시 `next()`를 호출하면 멈춘 곳부터 이어서 실행해요.

```javascript
function* makeCoffee() {
  console.log("원두를 갈아요");
  yield "원두 준비";
  console.log("물을 부어요");
  yield "커피 완성";
}

const steps = makeCoffee();
console.log("주문을 받았어요");
console.log(steps.next().value);
console.log(steps.next().value);
console.log(steps.next().done);
```

```
주문을 받았어요
원두를 갈아요
원두 준비
물을 부어요
커피 완성
true
```

`makeCoffee()`를 먼저 호출했는데도 "주문을 받았어요"가 가장 먼저 나와요. 첫 번째 `next()`를 호출하기 전에는 본문이 한 줄도 실행되지 않아서예요.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-javascript/unit16/generator-pause.png" alt="makeCoffee를 호출하면 본문은 시작하지 않고, next를 부를 때마다 다음 yield까지 실행한 뒤 멈추며, 세 번째에 끝난다" width="100%">

멈춰 있는 동안에도 본문의 변수는 남아 있어요. 그래서 `makePages`는 어디까지 꺼냈는지를 지역 변수 `page`만으로 기억해요.

> ⚠️ **반복에 나오지 않는 `return` 값**: 제너레이터에서 `return 3`을 실행하면 `next()`의 결과는 `{ value: 3, done: true }`예요. `for...of`와 전개 구문은 `done`이 `true`일 때의 값을 사용하지 않으니 꺼내 줄 값은 모두 `yield`로 적어야 해요.

> 💡 객체의 메서드도 이름 앞에 `*`를 붙이면 제너레이터가 돼요. `*[Symbol.iterator]() { }` 안에서 `yield`를 쓰면 4절의 `pages`도 짧아져요. 화살표 함수로는 제너레이터를 만들 수 없어요.

<br>

<a id="lazy-evaluation"></a>

### 6. 필요한 만큼만 만들기

배열은 값을 **모두 만든 뒤에** 사용해요. 제너레이터는 달라고 할 때마다 하나씩 만들어서 몇 개가 필요한지 몰라도 돼요. 이렇게 필요할 때까지 계산을 미루는 것을 **지연 평가**(Lazy Evaluation)라고 해요.

이미 쓰는 별명을 피해 `모리1`, `모리2`처럼 번호를 붙여 추천하는 코드예요. 몇 번까지 만들어야 할지는 미리 알 수 없어요.

```javascript
function* makeNicknames(name) {
  let n = 1;
  while (true) {
    yield `${name}${n}`;
    n += 1;
  }
}

const used = ["모리1", "모리2"];
const nicks = makeNicknames("모리");

for (const nick of nicks) {
  if (!used.includes(nick)) {
    console.log(`추천 별명: ${nick}`);
    break;
  }
}
// 추천 별명: 모리3
```

`while (true)`인데도 끝없이 실행되지 않는 건 `yield`를 만날 때마다 본문이 멈추기 때문이에요. `모리3`에서 `break`했으니 `모리4`는 만들지 않아요.

별명을 **만드는 코드**와 그중에서 **고르는 코드**가 나뉘어 있어서 고르는 조건이 바뀌어도 `makeNicknames`는 고치지 않아요.

> ⚠️ 끝없이 값을 만드는 제너레이터를 `[...makeNicknames("모리")]`처럼 배열로 바꾸면 안 돼요. 전개 구문은 `done`이 `true`가 될 때까지 꺼내므로 끝나지 않고 메모리만 채워요.

<br>

<a id="single-use-generator"></a>

### 7. 한 번만 쓸 수 있는 제너레이터

배열은 몇 번이든 처음부터 순회할 수 있지만, 제너레이터 객체는 **한 번 끝나면 다시 시작하지 않아요**.

```javascript
function* makePages() {
  yield 1;
  yield 2;
}

const pages = makePages();
console.log([...pages]); // [ 1, 2 ]
console.log([...pages]); // []
```

오류 없이 빈 배열이 나와서 원인을 찾기 어려워요. 제너레이터 객체는 이터러블이면서 **이터레이터이기도 해요**. 배열은 순회할 때마다 새 이터레이터를 만들지만, 제너레이터 객체는 자기 자신을 돌려줘요. 그래서 다시 순회해도 이미 끝난 객체를 쓰게 돼요.

여러 번 쓸 값이라면 다음 중에서 골라요.

| **방법** | **알맞은 때** |
| --- | --- |
| **`const list = [...makePages()]`** | 값이 많지 않고 여러 번 읽음 |
| **`makePages()`를 다시 호출** | 처음부터 다시 만들어도 됨 |

`for...of`를 `break`나 `return`, 오류로 중간에 빠져나가도 제너레이터는 끝나요. 남은 값을 이어서 꺼낼 수 없어요. 이때 멈춰 있던 `yield`를 감싼 `finally`가 있으면 실행되므로, 파일이나 연결을 닫는 코드는 `finally`에 두면 돼요(unit12 참고).

<br>

<a id="async-iteration"></a>

### 8. 비동기 반복

서버에서 값을 나눠 받는다면 꺼낼 때마다 기다려야 해요. `async function*`로 만든 **비동기 제너레이터** 안에서는 `await`와 `yield`를 함께 쓸 수 있고, 값은 `for await...of`로 꺼내요.

주문 목록을 한 페이지씩 불러오는 코드예요. `loadPage`는 서버 요청을 대신하는 함수예요.

```javascript
const data = [
  ["라떼", "모카"],
  ["빵"],
];

async function loadPage(page) {
  console.log(`${page + 1}쪽 요청`);
  return data[page] ?? [];
}

async function* loadOrders() {
  let page = 0;
  while (true) {
    const list = await loadPage(page);
    if (list.length === 0) return;
    yield list;
    page += 1;
  }
}

async function showOrders() {
  const orders = loadOrders();
  for await (const list of orders) {
    const text = list.join(", ");
    console.log(`주문: ${text}`);
  }
}
showOrders();
```

```
1쪽 요청
주문: 라떼, 모카
2쪽 요청
주문: 빵
3쪽 요청
```

1쪽을 화면에 보여 준 뒤에 2쪽을 요청해요. 찾던 주문이 1쪽에 있다면 `break`로 빠져나와 2쪽은 요청하지 않을 수 있어요.

| **비교** | **일반 반복** | **비동기 반복** |
| --- | --- | --- |
| **메서드** | `Symbol.iterator` | `Symbol.asyncIterator` |
| **`next()`의 결과** | `{ value, done }` | `{ value, done }`으로 이행되는 Promise |
| **꺼내는 문법** | `for...of` | `for await...of` |

`for await...of`는 `await`처럼 `async` 함수 안이나 모듈의 가장 바깥에서 쓸 수 있어요. 불러오다 실패하면 반복문에서 오류가 나니 `try...catch`로 받아요. Node.js의 스트림도 이 문법으로 읽을 수 있어요(be-nodejs unit05 참고).

> ⚠️ `for await...of`는 앞의 값을 처리한 뒤에 다음 값을 꺼내요. 서로 기다릴 필요가 없는 요청이라면 `Promise.all`로 함께 시작하는 편이 빨라요(unit14 참고).

<br>

<a id="summary"></a>

### 9. 정리

| **질문** | **핵심 답변** |
| --- | --- |
| **`for...of`와 `for...in`의 차이는?** | `for...of`는 이터러블의 값, `for...in`은 객체의 프로퍼티 이름을 꺼냄 |
| **이터러블과 이터레이터의 차이는?** | 이터러블은 순회할 수 있는 객체, 이터레이터는 `next()`로 값을 하나씩 꺼내 주는 객체 |
| **일반 객체를 `for...of`로 순회할 수 없는 이유는?** | `Symbol.iterator`가 없음. `Object.entries`로 바꿔야 함 |
| **제너레이터 함수를 호출하면?** | 본문을 실행하지 않고 제너레이터 객체를 돌려줌 |
| **`yield`와 `return`의 차이는?** | `yield`는 값을 돌려주고 멈춤, `return`은 끝내고 그 값은 반복에 나오지 않음 |
| **제너레이터를 두 번 순회하면?** | 두 번째에는 값이 없음. 다시 호출하거나 배열에 담아야 함 |
| **`for await...of`를 쓰는 때는?** | 값을 하나 꺼낼 때마다 기다려야 할 때 |
