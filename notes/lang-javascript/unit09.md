## 스코프와 클로저

함수는 **자기가 만들어진 자리의 변수**를 기억해요. 함수와 그 바깥 변수가 이어진 것을 **클로저**(Closure)라고 해요. 클로저를 알면 버튼 클릭이나 타이머처럼 나중에 실행되는 함수가 어떤 값을 읽을지 예측할 수 있어요.

<br>

<a id="scope"></a>

### 1. 변수를 사용할 수 있는 범위

**스코프**(Scope)는 변수를 사용할 수 있는 범위예요. `let`과 `const`로 선언한 변수는 **선언한 `{ }` 안에서만** 사용할 수 있어요.

```javascript
const price = 3000;

if (price > 1000) {
  const fee = 500;
  console.log(price + fee); // 3500
}

// 여기서 fee를 읽으면 ReferenceError
```

`{ }` 안에서는 바깥의 `price`를 사용할 수 있지만, 바깥에서는 안에 있는 `fee`를 사용할 수 없어요.

| **스코프** | **범위** |
| --- | --- |
| **블록** | `if`, `for` 등의 `{ }` 안 |
| **함수** | 함수 하나. 매개변수도 포함 |
| **모듈** | 모듈 파일 하나 (unit15 참고) |
| **전역** | 프로그램 전체 |

> ⚠️ **블록을 무시하는 `var`**: `var`로 선언한 변수는 블록이 아니라 **함수 전체**에서 사용할 수 있어요.

```javascript
function check() {
  if (true) {
    var a = 1;
  }
  console.log(a); // 1
}
check();
```

세 가지 선언 방식의 다른 차이는 unit03에서 다뤄요.

<br>

<a id="scope-chain"></a>

### 2. 바깥 변수를 찾는 순서

변수를 사용하면 **지금 있는 스코프부터 바깥으로 한 칸씩** 나가며 찾아요. 이렇게 이어진 스코프를 **스코프 체인**(Scope Chain)이라고 해요.

```javascript
const shop = "그래빗 카페";

function order(menu) {
  if (menu === "커피") {
    const size = "톨";
    return `${shop} ${menu}(${size})`;
  }
}

console.log(order("커피"));
// 그래빗 카페 커피(톨)
```

`if` 블록 안에서 `shop`을 찾는 과정은 이래요.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-javascript/unit09/scope-chain.png" alt="if 블록에서 shop을 찾을 때 블록, 함수 order, 파일의 가장 바깥 순서로 나가며 찾는다" width="100%">

- 찾으면 거기서 멈춰요. 이름이 같은 변수가 여러 개면 **가장 가까운 것**을 사용해요
- 가장 바깥까지 가도 없으면 `ReferenceError`가 나요

함수 안에 없는 변수는 함수를 **호출한 곳이 아니라 만든 곳**의 스코프에서 찾아요. 이 규칙을 **렉시컬 스코프**(Lexical Scope)라고 해요.

```javascript
const place = "바깥";

function read() {
  return place;
}

function run() {
  const place = "run 안";
  return read();
}

console.log(run()); // 바깥
```

`read`를 호출한 곳은 `run` 안이지만, 만든 곳은 `run`의 바깥이에요. 그래서 `run`의 `place`는 찾아보지 않아요.

<br>

<a id="closure"></a>

### 3. 함수가 끝나도 남는 변수

`makeCounter`는 호출이 끝났는데도 그 안의 `count`가 계속 살아 있어요.

```javascript
function makeCounter() {
  let count = 0;
  return () => {
    count += 1;
    return count;
  };
}

const a = makeCounter();
const b = makeCounter();
console.log(a()); // 1
console.log(a()); // 2
console.log(b()); // 1
```

함수를 호출하면 두 가지가 만들어져요.

| **이름** | **담는 것** | **함수가 끝나면** |
| --- | --- | --- |
| **실행 컨텍스트** | 어디까지 실행했는지 같은 진행 정보 | 콜 스택에서 빠짐 |
| **렉시컬 환경** | 그 호출에서 만든 변수 | **사용하는 함수가 있으면 남음** |

콜 스택은 실행 중인 함수를 쌓아 두는 곳이에요. `makeCounter`가 끝나면 콜 스택에서는 빠지지만, 돌려준 함수가 `count`를 사용해야 하니 `count`가 담긴 렉시컬 환경은 남아요. 렉시컬 환경은 JavaScript 명세가 동작을 설명하려고 정한 이름이라, 코드에서 직접 꺼내 볼 수는 없어요.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-javascript/unit09/counter-env.png" alt="a와 b는 서로 다른 count를 기억해서 a의 count는 2, b의 count는 1이다" width="100%">

`a`를 두 번 호출해도 `b`의 `count`는 그대로예요. `makeCounter`를 호출할 때마다 렉시컬 환경이 따로 만들어지기 때문이에요.

> 💡 안쪽 함수를 돌려줄 때만 클로저가 생기는 것은 아니에요. JavaScript의 모든 함수는 만들어질 때 바깥 변수와 이어져요. 함수가 만들어진 곳을 벗어나 실행될 때 그 효과가 눈에 띄는 거예요.

<br>

<a id="closure-captures-variable"></a>

### 4. 값이 아니라 변수를 기억

클로저는 값을 복사해 두지 않아요. **변수 자체**와 이어져 있어서 실행하는 순간의 값을 읽어요.

```javascript
let price = 1000;
const getPrice = () => price;

price = 2000;
console.log(getPrice()); // 2000
```

함수를 만들 때 값을 복사했다면 `1000`이 나왔을 거예요.

<br>

<a id="loop-var-vs-let"></a>

### 5. 반복문의 `var`와 `let`

반복문 안에서 함수를 만들면 `var`와 `let`의 결과가 달라요.

```javascript
const fns = [];
for (var i = 0; i < 3; i += 1) {
  fns.push(() => i);
}
console.log(fns.map((fn) => fn()));
// [ 3, 3, 3 ]
```

`var`로 선언한 `i`는 **하나뿐**이에요. 이 `i`가 0, 1, 2를 거쳐 `3`이 되면 반복이 끝나요. 함수들은 그 뒤에 실행되니 모두 `3`을 읽어요.

`let`으로 바꾸면 **반복할 때마다 새로운 `i`가 생겨요**. 새 `i`는 이전 값을 이어받은 뒤 1 커져요. 함수마다 자기 `i`를 기억해서 `[ 0, 1, 2 ]`가 나와요. 풀어 쓰면 이런 모습이에요.

```javascript
const fns = [];
{ let i = 0; fns.push(() => i); }
{ let i = 1; fns.push(() => i); }
{ let i = 2; fns.push(() => i); }
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-javascript/unit09/loop-var-let.png" alt="var를 쓰면 함수 세 개가 값이 3인 i 하나를 함께 보고, let을 쓰면 함수마다 0, 1, 2인 i를 따로 본다" width="100%">

면접에서는 `setTimeout`으로 자주 물어요. 콜백은 반복문이 끝난 뒤에 실행되므로 같은 이유로 `var`는 `3, 3, 3`, `let`은 `0, 1, 2`를 출력해요. 콜백이 나중에 실행되는 이유는 common-web unit03에서 다뤄요.

<br>

<a id="private-state"></a>

### 6. 바깥에서 못 바꾸게 숨기기

바깥에서는 함수 안의 변수에 직접 접근할 수 없어요. 그 변수를 사용하는 함수만 돌려주면 **정해 둔 방법으로만** 값을 바꾸게 할 수 있어요.

```javascript
function makeWallet() {
  let money = 0;
  return {
    add(won) {
      if (won > 0) money += won;
    },
    get: () => money,
  };
}

const wallet = makeWallet();
wallet.add(5000);
wallet.add(-9000);
console.log(wallet.get()); // 5000
console.log(wallet.money);
// undefined
```

`add`와 `get`은 같은 호출에서 만들어져 **같은 `money`를 함께 사용해요**. 클래스에서는 `#money`처럼 비공개 필드로 숨길 수도 있어요(unit11 참고).

<br>

<a id="stale-closure"></a>

### 7. 오래된 값을 읽는 버그

클로저는 실행하는 순간의 값을 읽는데도 옛날 값이 나올 때가 있어요. **함수를 다시 호출하면 변수도 새로 생기기** 때문이에요. 먼저 만든 함수는 여전히 이전 호출의 변수와 이어져 있어요.

```javascript
let saved = null;

function render(count) {
  if (saved === null) {
    saved = () => count;
  }
  return saved();
}

console.log(render(1)); // 1
console.log(render(2)); // 1
```

`render(2)`의 `count`는 `2`지만, `saved`는 `render(1)`에서 만든 함수라 그때의 `count`를 읽어요.

| **상황** | **예** | **읽는 값** |
| --- | --- | --- |
| **같은 변수의 값이 바뀜** | `price = 2000` | 바뀐 값 `2000` |
| **다시 호출해 새 변수가 생김** | `render(2)` | 이전 호출의 값 `1` |

고치려면 호출할 때마다 **함수를 새로 만들거나**, 필요한 값을 **인수로 넘겨요**. React 컴포넌트도 화면을 다시 그릴 때마다 호출되는 함수라 같은 문제가 자주 생겨요(fe-react unit02 참고).

> ⚠️ 클로저가 남아 있으면 그 함수가 사용하는 변수도 메모리에 남아요. 다 쓴 타이머와 이벤트 리스너를 해제하지 않으면 큰 데이터가 계속 쌓일 수 있어요(be-nodejs unit09 참고).

<br>

<a id="summary"></a>

### 8. 정리

| **질문** | **핵심 답변** |
| --- | --- |
| **클로저란?** | 함수와, 그 함수가 만들어진 곳의 바깥 변수가 이어진 것 |
| **바깥 변수는 무엇으로 정해지나?** | 함수를 호출한 곳이 아니라 만든 곳 |
| **함수가 끝났는데 변수가 남는 이유는?** | 그 변수를 사용하는 함수가 아직 있음 |
| **반복문에서 `var`가 모두 같은 값인 이유는?** | 함수들이 `i` 하나를 함께 봄 |
| **클로저가 옛날 값을 읽는 이유는?** | 이전 호출에서 생긴 변수와 이어져 있음 |
