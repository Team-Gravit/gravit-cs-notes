## 변수 선언과 호이스팅

JavaScript에서는 `const`, `let`, `var`로 변수를 선언해요. 무엇으로 선언했는지에 따라 **값을 다시 담을 수 있는지**, **선언하기 전에 읽으면 어떻게 되는지**가 달라져요.

<br>

<a id="declaration-keywords"></a>

### 1. 세 가지 선언 방식

`const`와 `let`은 한 가지만 달라요. `let`에는 값을 다시 담을 수 있고, `const`에는 담을 수 없어요. `var`는 예전부터 있던 방식이라 규칙이 많이 달라요.

| **성질** | **`const`, `let`** | **`var`** |
| --- | --- | --- |
| **사용할 수 있는 범위** | 블록 | 함수 전체 (unit09 참고) |
| **같은 이름으로 다시 선언** | 불가능 | 가능 |
| **선언하기 전에 읽기** | `ReferenceError` | `undefined` |

새 코드에서는 **`const`를 기본으로** 쓰고, 나중에 다른 값을 담아야 할 때만 `let`을 써요. 그러면 `const`를 본 사람은 이 변수에 다른 값이 담기지 않는다는 것을 바로 알 수 있어요. `var`는 요즘 잘 사용하지 않지만 오래된 코드에서 볼 수 있어요.

<br>

<a id="reassign-vs-redeclare"></a>

### 2. 다시 대입하기와 다시 선언하기

**대입**은 이미 있는 변수에 값을 담는 일이고, **선언**은 변수를 새로 만드는 일이에요.

```javascript
let count = 1; // 선언
count = 2; // 대입
console.log(count); // 2
```

`var`는 같은 이름으로 다시 선언해도 오류가 나지 않아요. 앞에서 만든 변수에 값이 덮어써져요.

```javascript
var user = "모리";
// 코드가 길어져 앞의 user를 잊음
var user = "코코";
console.log(user); // 코코
```

같은 스코프에서 `let`이나 `const`로 이렇게 쓰면 `SyntaxError`가 나요. 이 오류는 **코드를 실행하기 전에** 발견돼서 실수를 바로 알 수 있어요.

<br>

<a id="const-limits"></a>

### 3. `const`가 막는 것과 막지 않는 것

`const`로 선언한 변수에 다시 대입하면 `TypeError`가 나요. 나중에 값을 담을 수 없으니 선언할 때 값도 함께 넣어야 해요.

하지만 `const`는 **변수에 다른 값을 담는 것**만 막아요. 담긴 객체나 배열의 내용은 바꿀 수 있어요.

```javascript
const cart = ["사과"];
cart.push("우유");
console.log(cart.length); // 2

try {
  cart = [];
} catch (e) {
  console.log(e.name); // TypeError
}
```

`push`는 같은 배열에 값을 더하지만, `cart = []`는 `cart`에 다른 배열을 담으려고 해요. 객체의 내용까지 바꾸지 못하게 하는 방법은 unit05에서 다뤄요.

<br>

<a id="hoisting"></a>

### 4. 호이스팅

JavaScript는 스코프의 코드를 실행하기 전에 **그 안의 선언을 먼저 처리해요**. 그래서 선언이 위로 끌어 올려진 것처럼 동작하는데, 이것을 **호이스팅**(Hoisting)이라고 해요.

`var`로 선언한 변수는 이때 `undefined`로 준비돼요. 선언한 줄보다 먼저 읽어도 오류가 나지 않아요.

```javascript
console.log(message); // undefined
var message = "안녕";
console.log(message); // 안녕
```

미리 처리하는 것은 **선언뿐**이에요. `"안녕"`을 담는 일은 그 줄을 실행할 때 일어나요.

> ⚠️ **코드가 옮겨지는 것은 아니에요**: 코드는 적힌 자리에 그대로 있어요. 실행하기 전에 어떤 변수가 있는지 먼저 확인할 뿐이에요.

<br>

<a id="temporal-dead-zone"></a>

### 5. 선언 전에 읽을 수 없는 구간

`let`과 `const`는 선언한 줄이 실행될 때까지 읽을 수도, 값을 담을 수도 없어요. 스코프가 시작될 때부터 선언한 줄이 실행되기 전까지를 **TDZ**(Temporal Dead Zone)라고 해요.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-javascript/unit03/before-declare.png" alt="선언 전에 읽으면 var는 undefined가 나오고 let과 const는 오류가 난다. 선언 뒤에는 모두 담은 값이 나온다" width="100%">

`undefined`가 조용히 나오면 잘못된 순서를 알아채기 어려워요. 오류가 나면 바로 찾을 수 있어요.

`let`과 `const`도 선언은 미리 처리돼요. 바깥에 같은 이름의 변수를 두면 확인할 수 있어요.

```javascript
const place = "바깥";

function read() {
  const copy = place; // 여기서 오류
  const place = "안";
  return copy;
}

try {
  read();
} catch (e) {
  console.log(e.name);
  // ReferenceError
}
```

안쪽 `place`를 미리 알지 못했다면 `copy`에는 `"바깥"`이 담겼을 거예요. 안쪽에 `place`가 있다는 것은 알지만 아직 읽을 수 없어서 오류가 났어요.

TDZ는 적힌 위치가 아니라 **실행하는 때**로 정해져요. 함수가 변수보다 위에 있어도, 선언이 끝난 뒤에 호출하면 읽을 수 있어요.

```javascript
const greet = () => message;
const message = "안녕";
console.log(greet()); // 안녕
```

> 💡 "`let`은 호이스팅되지 않는다"라고 설명하는 글도 있어요. 선언 전에 사용할 수 없다는 점을 강조한 말이에요. 면접에서는 "선언은 미리 처리되지만, 선언한 줄이 실행되기 전에는 읽을 수 없다"라고 답하면 정확해요.

<br>

<a id="function-hoisting"></a>

### 6. 함수의 호이스팅

`function`으로 시작하는 **함수 선언문**은 함수 전체가 미리 준비돼요. 그래서 선언보다 위에서 호출할 수 있어요.

```javascript
console.log(add(1, 2)); // 3

function add(a, b) {
  return a + b;
}
```

함수를 변수에 담으면 **변수의 규칙**을 따라요.

| **선언하는 방법** | **선언 전에 호출한 결과** |
| --- | --- |
| **`function add() {}`** | 실행됨 |
| **`const add = () => {}`** | `ReferenceError` |
| **`var add = () => {}`** | `TypeError` |

`var`는 `add`가 아직 `undefined`예요. `undefined`는 함수가 아니어서 호출할 수 없으니 `TypeError`가 나요.

<br>

<a id="declaration-errors"></a>

### 7. 오류 메시지로 원인 찾기

변수와 함수를 잘못 사용해서 난 오류는 메시지만 보고도 원인을 구분할 수 있어요. Chrome과 Node.js에서 나오는 메시지예요.

| **메시지** | **원인** |
| --- | --- |
| **`x is not defined`** | 사용할 수 있는 범위에 `x`가 없음 |
| **`Cannot access 'x' before initialization`** | `x`는 있지만 아직 선언한 줄이 실행되지 않음 |
| **`Assignment to constant variable.`** | `const` 변수에 다시 대입함 |
| **`Identifier 'x' has already been declared`** | 같은 스코프에서 다시 선언함 |
| **`x is not a function`** | `x`에 담긴 값이 함수가 아님 |

> ⚠️ `is not defined`와 `Cannot access`는 둘 다 `ReferenceError`지만 고치는 방법이 달라요. `is not defined`는 **이름이나 스코프**를, `Cannot access`는 **실행 순서**를 확인하세요.

<br>

<a id="summary"></a>

### 8. 정리

| **질문** | **핵심 답변** |
| --- | --- |
| **`const`와 `let`의 차이는?** | `const`는 다시 대입할 수 없음 |
| **`const` 배열에 값을 더할 수 있나?** | 가능. 변수에 다른 배열을 담는 것만 막음 |
| **호이스팅이란?** | 코드를 실행하기 전에 선언을 먼저 처리하는 것 |
| **`let`도 호이스팅되나?** | 선언은 미리 처리되지만, TDZ가 끝나기 전에는 읽을 수 없음 |
| **함수 선언문을 위에서 호출할 수 있는 이유는?** | 함수 전체가 미리 준비됨 |
