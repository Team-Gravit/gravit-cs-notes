## 함수와 콜백

JavaScript에서 함수는 숫자나 문자열처럼 **값**이에요. 변수에 담고 다른 함수에 넘길 수 있어서 버튼 클릭이나 배열 처리처럼 "이때 이 일을 해 줘"라고 맡기는 코드를 쓸 수 있어요.

<br>

<a id="function-forms"></a>

### 1. 함수를 만드는 세 가지 방법

| **방법** | **모양** | **특징** |
| --- | --- | --- |
| **함수 선언문** | `function add(a, b) {}` | 선언보다 위에서 호출 가능 (unit03 참고) |
| **함수 표현식** | `const add = function (a, b) {}` | 변수의 규칙을 따름 |
| **화살표 함수** | `const add = (a, b) => {}` | 짧고, 자기만의 `this`가 없음 (unit10 참고) |

화살표 함수는 모양만 짧은 것이 아니라 `this`를 다루는 방식도 달라요. 그래서 객체의 메서드를 화살표 함수로 만들면 다른 결과가 나올 수 있어요.

화살표 함수에서 `{ }`를 빼면 계산한 값을 바로 돌려줘요. `{ }`를 쓰면 **`return`을 직접 적어야 해요**.

```javascript
const add = (a, b) => a + b;
const addWrong = (a, b) => {
  a + b;
};

console.log(add(1, 2)); // 3
console.log(addWrong(1, 2));
// undefined
```

> ⚠️ **객체를 바로 돌려줄 때**: `() => { name: "모리" }`의 `{ }`는 객체가 아니라 함수의 본문으로 읽혀요. `() => ({ name: "모리" })`처럼 괄호로 감싸야 해요.

<br>

<a id="default-parameters"></a>

### 2. 매개변수와 기본값

**매개변수**는 함수를 만들 때 적는 이름이고, **인수**는 호출할 때 넘기는 값이에요. JavaScript는 둘의 개수가 달라도 오류를 내지 않아요. 모자란 매개변수는 `undefined`가 되고, 남는 인수는 무시돼요.

인수를 넘기지 않았을 때 쓸 **기본값**(Default Parameter)은 매개변수 뒤에 `=`로 정해요.

```javascript
function greet(name = "손님") {
  return `${name}, 반가워요`;
}

console.log(greet("모리"));
// 모리, 반가워요
console.log(greet());
// 손님, 반가워요
console.log(greet(null));
// null, 반가워요
```

기본값은 인수가 **`undefined`일 때만** 쓰여요. `null`은 "비어 있음"을 직접 넘긴 것이라 그대로 들어가요.

> 💡 기본값은 미리 만들어 두지 않고, 호출했을 때 필요하면 그때마다 새로 만들어요. `(item, list = [])`처럼 써도 이전 호출에서 쓴 배열이 남아 있지 않아요. 함수를 정의할 때 기본값을 한 번만 만드는 Python과 달라요.

<br>

<a id="rest-parameters"></a>

### 3. 나머지 매개변수

인수가 몇 개 올지 모를 때는 **나머지 매개변수**(Rest Parameter) `...`를 써요. 남은 인수를 모두 **배열 하나로** 모아 줘요.

```javascript
function order(table, ...menus) {
  const list = menus.join(", ");
  return `${table}번 테이블: ${list}`;
}

console.log(order(3, "커피", "빵"));
// 3번 테이블: 커피, 빵
```

남은 것을 모으는 문법이라 **마지막 매개변수에만** 쓸 수 있어요. 남은 인수가 없으면 빈 배열이 돼요.

> 💡 오래된 코드에서는 모든 인수가 담긴 `arguments`를 볼 수 있어요. 배열처럼 생겼지만 배열이 아니라 `map` 같은 메서드가 없고, 화살표 함수에는 자기만의 `arguments`가 없어요. 새 코드에서는 나머지 매개변수를 쓰는 편이 좋아요.

<br>

<a id="function-as-value"></a>

### 4. 함수도 값

함수 이름 뒤에 괄호가 없으면 **함수 자체**를, 괄호가 있으면 **실행한 결과**를 뜻해요.

```javascript
const save = () => "저장함";

const copied = save; // 함수를 담음
const result = save(); // 결과를 담음

console.log(typeof copied);
// function
console.log(result); // 저장함
console.log(copied()); // 저장함
```

함수를 값으로 다룰 수 있어서 이런 일을 할 수 있어요.

| **할 수 있는 일** | **예** |
| --- | --- |
| **변수에 담기** | `const copied = save` |
| **다른 함수에 인수로 넘기기** | `list.forEach(print)` |
| **함수에서 돌려주기** | `return () => count` (unit09 참고) |

<br>

<a id="callback"></a>

### 5. 콜백

다른 함수에 넘겨서 **그 함수가 대신 호출하게 하는 함수**를 **콜백**(Callback)이라고 해요. 언제, 어떤 인수로 호출할지는 콜백을 받은 쪽이 정해요.

```javascript
function repeat(times, callback) {
  for (let i = 1; i <= times; i++) {
    callback(i);
  }
}

const logs = [];
repeat(3, (n) => {
  logs.push(`${n}번째 알림`);
});
console.log(logs.join(", "));
// 1번째 알림, 2번째 알림, 3번째 알림
```

`repeat`은 몇 번 반복할지만 알고, 무엇을 할지는 **콜백으로 넘겨받아요**. 그래서 할 일이 바뀌어도 `repeat`은 고치지 않아도 돼요.

콜백은 항상 나중에 실행되는 것이 아니에요. **콜백을 받은 함수에 따라** 바로 실행되기도 해요.

```javascript
console.log("시작"); // 시작
["콜백"].forEach((text) => {
  console.log(text); // 콜백
});
console.log("끝"); // 끝
```

| **실행되는 때** | **예** |
| --- | --- |
| **바로** | `forEach`, `map` |
| **나중에** | `setTimeout`, 클릭 이벤트 (common-web unit03 참고) |

<br>

<a id="pass-vs-call"></a>

### 6. 넘기는 것과 호출하는 것

콜백에서 가장 흔한 실수는 함수를 넘기지 않고 **호출해 버리는 것**이에요.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-javascript/unit04/pass-or-call.png" alt="onClick에 save를 넘기면 클릭할 때 실행되고, save()를 넘기면 지금 실행된 결과가 넘어간다" width="100%">

`save()`라고 적으면 클릭하지 않았는데도 바로 저장돼요. 넘어간 것은 함수가 아니라 `save`가 돌려준 결과라서, 정작 클릭했을 때는 실행할 함수가 없어요.

인수를 함께 넘기고 싶을 때는 **화살표 함수로 감싸요**. 감싼 함수가 콜백이 되고, 안쪽의 `remove(3)`은 그 콜백이 호출될 때 실행돼요.

```javascript
const onClick = (fn) => fn();
const remove = (id) => `${id}번 삭제`;

console.log(onClick(() => remove(3)));
// 3번 삭제
```

<br>

<a id="pure-function"></a>

### 7. 순수 함수와 부수 효과

**순수 함수**(Pure Function)는 두 가지를 지키는 함수예요.

1. 같은 인수를 넘기면 항상 같은 결과를 돌려줘요
2. 함수 바깥의 값을 바꾸지 않아요

바깥의 값을 바꾸거나 화면, 서버, 파일을 다루는 일은 **부수 효과**(Side Effect)라고 해요.

```javascript
// 순수 함수
const addFee = (price) => price + 500;
console.log(addFee(1000)); // 1500
console.log(addFee(1000)); // 1500

// 바깥의 total을 바꿈
let total = 0;
const addTotal = (price) => {
  total += price;
  return total;
};
console.log(addTotal(1000)); // 1000
console.log(addTotal(1000)); // 2000
```

순수 함수는 인수만 보면 결과를 알 수 있어서 테스트하고 고치기 쉬워요. React도 화면을 그리는 함수가 순수하다고 보고 동작해요(fe-react unit01 참고).

> ⚠️ 부수 효과가 나쁜 것은 아니에요. 저장하고 화면에 보여 주는 일은 꼭 필요해요. 계산은 순수 함수로 따로 떼고, 부수 효과는 **한곳에 모으는 편이 안전해요**.

<br>

<a id="summary"></a>

### 8. 정리

| **질문** | **핵심 답변** |
| --- | --- |
| **화살표 함수에서 결과가 `undefined`인 이유는?** | `{ }`를 쓰고 `return`을 적지 않음 |
| **매개변수의 기본값은 언제 쓰이나?** | 인수가 `undefined`일 때. `null`일 때는 쓰이지 않음 |
| **콜백이란?** | 다른 함수에 넘겨서 그 함수가 대신 호출하게 하는 함수 |
| **콜백은 항상 나중에 실행되나?** | 받은 함수에 따라 다름. `forEach`는 바로 실행 |
| **`save`와 `save()`의 차이는?** | 함수 자체와 실행한 결과 |
| **순수 함수의 조건은?** | 같은 인수에 같은 결과, 바깥의 값을 바꾸지 않음 |
