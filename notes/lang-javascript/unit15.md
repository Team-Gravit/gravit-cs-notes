## 모듈

**모듈**(Module)은 자기만의 스코프를 가진 코드 단위이고, 보통 파일 하나가 모듈 하나예요. 밖에서 쓸 것만 `export`로 내보내고, 필요한 것만 `import`로 가져와요.

<br>

<a id="shared-globals"></a>

### 1. 전역 변수를 함께 쓰는 불편

`<script>`로 불러온 일반 스크립트는 파일을 나눠도 **전역 스코프를 함께 써요**. 함수 바깥에서 선언한 변수와 함수는 어느 파일에서나 보여요. 아래처럼 세 파일을 차례로 불러온다고 해 봐요.

```html
<script src="cart.js"></script>
<script src="coupon.js"></script>
<script src="main.js"></script>
```

```javascript
// cart.js
function getTotal() {
  return 9000;
}

// coupon.js
function getTotal() {
  return 1000;
}

// main.js
// 9000이 아니라 1000을 표시
showTotal(getTotal());
```

두 `getTotal`은 파일이 달라도 모두 **전역 함수**라서, `coupon.js`의 `getTotal`이 `cart.js`의 것을 덮어썼어요. 오류도 나지 않아 화면의 금액이 틀린 것을 보고서야 알게 돼요. `const`로 선언한 이름이 겹치면 나중에 불러온 파일이 `SyntaxError`로 아예 실행되지 않아요. 파일이 늘어나면 불편도 커져요.

- **이름**: 다른 파일에서 이미 쓴 이름인지 직접 확인해야 해요
- **순서**: `main.js`보다 `cart.js`를 먼저 불러오도록 사람이 맞춰야 해요
- **출처**: `main.js`만 봐서는 `getTotal`이 어느 파일에 있는지 알 수 없어요

<br>

<a id="export-and-import"></a>

### 2. `export`와 `import`

모듈에서는 1절처럼 함수 바깥에 선언해도 전역이 되지 않고 **그 파일 안에서만** 보여요. `export`를 붙인 것만 다른 파일에서 가져올 수 있어요.

```javascript
// cart.js
const FEE = 3000; // 밖에서 못 씀

export function getTotal(price) {
  return price + FEE;
}

// main.js
import { getTotal } from "./cart.js";

console.log(getTotal(9000)); // 12000
```

`main.js`에 어느 파일의 무엇을 쓰는지 적혀 있어서, 필요한 파일은 브라우저가 찾아 먼저 실행해요. HTML에는 시작할 파일 하나만 적어요.

```html
<script type="module" src="main.js">
</script>
```

`type="module"`이 없는 스크립트에서 `import` 문을 쓰면 `SyntaxError`가 나요. 모듈은 항상 엄격 모드로 실행돼요. 스크립트를 내려받고 실행하는 시점도 일반 스크립트와 달라요(common-web unit04 참고).

브라우저에서는 `"./cart.js"`처럼 `./`나 `../`로 시작하고 확장자까지 적어요. React 프로젝트에서 보는 `import { useState } from "react"`는 경로 대신 **설치한 패키지의 이름**을 적은 코드예요. 이렇게 이름만 적거나 확장자를 뺀 코드는 보통 **번들러**(Bundler)가 실제 파일을 찾아 처리해요. 번들러는 여러 모듈을 배포할 파일로 묶는 도구예요.

Node.js가 파일을 찾는 규칙과 예전 방식인 CommonJS는 따로 다뤄요(be-nodejs unit04 참고).

> 💡 HTML 파일을 더블클릭해 `file://`로 열면 모듈을 불러오지 못해요. 개발 서버를 켜고 `http://localhost`로 열어야 해요.

<br>

<a id="named-vs-default-export"></a>

### 3. named export와 default export

내보내는 방법은 두 가지예요. **named export**는 이름을 붙여 여러 개를 내보내고, **default export**는 파일을 대표하는 값 하나를 내보내요.

| **비교** | **named export** | **default export** |
| --- | --- | --- |
| **내보내기** | `export const a = 1` | `export default a` |
| **파일 하나에** | 여러 개 | 하나만 |
| **가져오기** | `import { a }` | `import a` |
| **이름 바꾸기** | `import { a as b }` | `import b` |

한 파일에서 둘을 함께 쓸 수도 있어요.

```javascript
// coupon.js
export const DISCOUNT = 1000;

export default function use(price) {
  return price - DISCOUNT;
}

// main.js
import useCoupon, {
  DISCOUNT as discount,
} from "./coupon.js";

console.log(discount); // 1000
console.log(useCoupon(9000)); // 8000
```

named export는 `import`에 이름을 잘못 적었을 때 **코드를 실행하기 전에** `SyntaxError`가 나요. 어느 파일에서나 같은 이름으로 검색할 수도 있어요. default export는 가져오는 파일마다 다른 이름을 붙일 수 있어서, 팀에서 이름 규칙을 정해 두는 편이 안전해요.

> ⚠️ **구조 분해가 아닌 `{ }`**: `import { a }`는 구조 분해와 모양이 같지만 다른 문법이에요. `export default { a: 1 }`로 내보낸 객체에서 `import { a }`로 `a`를 꺼낼 수 없어요. `import obj`로 객체를 가져온 뒤 `obj.a`로 읽어요.

<br>

<a id="module-evaluated-once"></a>

### 4. 한 번만 실행되는 모듈

같은 모듈을 여러 파일에서 가져와도 코드는 **처음 한 번만** 실행돼요. 가져온 쪽은 모두 그때 만든 것을 함께 써요.

```javascript
// cart.js
export const items = [];

// menu.js
import { items } from "./cart.js";
items.push("라떼");

// main.js
import "./menu.js";
import { items } from "./cart.js";

console.log(items); // [ '라떼' ]
```

`import "./menu.js"`는 아무것도 꺼내지 않고 **실행만** 하는 문법이에요. `menu.js`와 `main.js`가 가져온 `items`는 같은 배열이라 `menu.js`에서 넣은 `"라떼"`가 `main.js`에서도 보여요.

> ⚠️ 서버에서는 한 프로세스가 받는 **모든 요청이 모듈에 둔 값을 함께 써요**. 로그인한 사용자처럼 요청마다 다른 값을 모듈의 변수에 담으면 다른 사람에게 보일 수 있어요. 이런 값은 함수의 인수로 넘기는 편이 안전해요.

<br>

<a id="live-binding"></a>

### 5. 값이 아니라 변수에 연결

`import`로 가져온 `stock`은 복사한 값이 아니라 **`stock.js`의 변수에 연결돼 있어요**. 그래서 `stock.js`에서 값을 바꾸면 `main.js`에서도 바뀐 값이 보여요. 이것을 **라이브 바인딩**(Live Binding)이라고 해요.

```javascript
// stock.js
export let stock = 3;

export function sell() {
  stock -= 1;
}

// main.js
import {
  stock,
  sell,
} from "./stock.js";

const before = stock; // 값을 복사
sell();

console.log(before); // 3
console.log(stock); // 2
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-javascript/unit15/live-binding.png" alt="가져온 stock은 stock.js의 변수에 연결되어 2로 바뀌고, before에는 복사한 3이 그대로 있다" width="100%">

가져온 `stock`은 **읽기 전용**이에요. `main.js`에서 `stock = 10`을 실행하면 `TypeError`가 나요. 값을 바꾸려면 `sell`처럼 내보낸 쪽의 함수를 호출해야 해요. 가져온 것이 객체라면 `const`로 선언한 객체처럼 안의 내용은 바꿀 수 있어요(unit03 참고).

<br>

<a id="top-level-await"></a>

### 6. 실행 순서와 최상위 `await`

`import` 문은 파일의 어디에 적어도 **먼저 처리돼요**. 가져올 모듈을 모두 실행한 다음에 자기 코드를 실행해요.

```javascript
// config.js
console.log("설정 준비");

// main.js
console.log("앱 시작");
import "./config.js";
```

```
설정 준비
앱 시작
```

읽는 순서와 실행 순서가 달라 보이지 않도록 `import`는 파일의 맨 위에 모아 두는 편이 좋아요.

모듈의 가장 바깥에서는 `async` 함수 없이 `await`를 쓸 수 있어요. 이것을 **최상위 `await`**(Top-level await)라고 해요. `loadConfig`가 서버에서 설정을 받아 온다면, `config`를 가져온 모듈은 설정을 받은 뒤에 실행돼요.

```javascript
// config.js
import { loadConfig } from "./api.js";

export const config =
  await loadConfig();
```

응답이 느리면 이 모듈을 가져온 모듈도 모두 늦게 시작해요. `loadConfig`가 실패하면 가져온 모듈은 실행되지 않아요. 앱을 시작하기 전에 꼭 필요한 값에만 쓰는 편이 안전해요.

<br>

<a id="circular-dependency"></a>

### 7. 순환 참조

두 모듈이 서로를 가져오는 것을 **순환 참조**(Circular Dependency)라고 해요. 먼저 실행된 쪽이 **아직 준비되지 않은 값**을 읽으면 오류가 나요. HTML에서 `user.js`를 불러왔을 때 일어나는 일이에요.

```javascript
// order.js
import { name } from "./user.js";

// ReferenceError
export const order = `${name}의 라떼`;

// user.js
import { order } from "./order.js";

export const name = "모리";
showOrder(order);
```

1. `user.js`가 `order.js`를 가져오니, `user.js`의 코드보다 `order.js`의 코드가 먼저 실행돼요
2. `order.js`도 `user.js`를 가져오지만, 이미 처리 중인 모듈이라 기다리지 않아요
3. `order.js`가 `name`을 읽어요. `name`을 선언한 줄은 아직 실행되지 않아서 `ReferenceError`가 나요

`const`로 선언한 변수를 선언보다 먼저 읽은 것과 같은 오류예요(unit03 참고). HTML에서 `order.js`를 불러와도 이번에는 `user.js`가 `order`를 먼저 읽어서 오류가 나요.

함께 쓰는 값을 **다른 모듈로 옮기면** 순환이 사라져요.

```javascript
// profile.js
export const name = "모리";

// order.js
import { name } from "./profile.js";
export const order = `${name}의 라떼`;

// user.js
import { order } from "./order.js";

console.log(order); // 모리의 라떼
```

순환 참조가 항상 오류를 내지는 않아요. 서로의 값을 모듈이 모두 실행된 뒤에 호출되는 함수 안에서만 읽으면 문제가 없어요. 하지만 함수 바깥에서 읽는 코드가 한 줄만 생겨도 오류가 나니, 순환을 없애는 편이 안전해요.

<br>

<a id="dynamic-import"></a>

### 8. 동적 `import()`

`import` 문은 `if`나 함수 안에서 쓸 수 없고, 경로도 정해진 문자열이어야 해요. 조건에 따라, 또는 필요한 순간에 가져오려면 `import()`를 써요. `import()`는 모듈의 내용을 담은 객체를 **Promise**로 돌려줘요.

```javascript
// 차트 보기 버튼을 누르면 실행
async function openChart(data) {
  try {
    const { drawChart } =
      await import("./chart.js");
    drawChart(data);
  } catch (e) {
    showError(e);
  }
}
```

처음 화면을 열 때는 `chart.js`를 내려받지 않아요. 버튼을 처음 누를 때 내려받고, 다시 누르면 이미 가져온 모듈을 써요. 네트워크 문제로 내려받지 못하면 Promise가 거부되니 실패도 처리해야 해요.

named export는 `drawChart`처럼 내보낸 이름으로 꺼내요. default export는 `default`라는 이름으로 들어 있어요. `default`는 예약어라 변수 이름으로 쓸 수 없으니 `const { default: Chart } = await import("./chart.js")`처럼 **꼭 이름을 바꿔** 꺼내요.

| **비교** | **`import` 문** | **`import()`** |
| --- | --- | --- |
| **쓰는 곳** | 모듈의 가장 바깥 | 함수나 `if` 안에서도 가능 |
| **가져오는 때** | 모듈을 실행하기 전 | 그 줄을 실행할 때 |
| **알맞은 코드** | 처음부터 필요한 코드 | 일부 사용자만 쓰는 큰 코드 |

번들러는 `import()`를 만나면 그 모듈을 별도 파일로 나눌 수 있어요. 이것을 **코드 분할**(Code Splitting)이라고 해요(fe-nextjs unit09 참고).

<br>

<a id="tree-shaking"></a>

### 9. 트리 셰이킹

번들러가 **쓰지 않는 코드를 번들에서 빼는 것**을 **트리 셰이킹**(Tree Shaking)이라고 해요. `import` 문은 실행하지 않고 읽기만 해도 무엇을 쓰는지 알 수 있어서 가능해요.

보통 배포용으로 빌드할 때 번들러가 **자동으로** 해요. 개발자가 할 일은 번들러가 쓰지 않는 코드를 알아볼 수 있게 작성하는 거예요.

```javascript
// format.js
export function formatPrice(n) {
  return `${n}원`;
}
export function formatDate(d) {
  return d.toLocaleDateString();
}

// main.js: formatDate는 번들에서 빠짐
import {
  formatPrice,
} from "./format.js";
```

어떻게 내보냈는지에 따라 빠지지 않기도 해요.

| **코드** | **번들 결과** |
| --- | --- |
| **named export로 하나씩 내보냄** | 쓰지 않는 함수가 빠짐 |
| **`export default { formatPrice, formatDate }`** | 하나만 써도 둘 다 남기 쉬움 |
| **가져오자마자 전역 변수를 바꿈** | 내보낸 것을 쓰지 않아도 그 코드는 남음 |

함수를 객체 하나에 담으면 번들러는 어떤 프로퍼티를 쓰지 않는지 확신하기 어려워요. 전역 변수를 바꾸는 코드처럼 가져오기만 해도 일어나는 **부수 효과**는 빼면 동작이 달라질 수 있어 남겨 둬요.

> ⚠️ 라이브러리는 `package.json`의 `"sideEffects": false`로 부수 효과가 없다고 알릴 수 있어요. 실제로는 있는데 이렇게 적으면 필요한 CSS나 초기화 코드가 번들에서 빠질 수 있어요.

<br>

<a id="summary"></a>

### 10. 정리

| **질문** | **핵심 답변** |
| --- | --- |
| **모듈의 변수는 어디까지 보이나?** | 그 파일 안. `export`한 것만 밖에서 가져올 수 있음 |
| **named export와 default export의 차이는?** | named export는 여러 개 가능. default export는 파일에 하나이고 가져올 때 이름을 정함 |
| **여러 파일에서 가져오면 여러 번 실행되나?** | 처음 한 번만 실행되고 모두 함께 씀 |
| **`import`는 값을 복사하나?** | 아니요. 내보낸 변수에 읽기 전용으로 연결 |
| **순환 참조에서 오류가 나는 때는?** | 아직 실행되지 않은 모듈의 `const`, `let` 값을 읽을 때 |
| **`import()`는 언제 쓰나?** | 나중에, 또는 일부 상황에서만 필요한 코드를 가져올 때 |
| **트리 셰이킹이 잘되게 하려면?** | named export로 하나씩 내보내고 부수 효과를 줄이기 |
