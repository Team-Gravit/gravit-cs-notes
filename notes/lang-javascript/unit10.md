## this 바인딩

`this`는 함수를 호출할 때 정해지는 값이에요. 일반 함수의 `this`는 **어디서 선언했는지**가 아니라 **어떻게 호출했는지**에 따라 달라져요. `this`에 값이 연결되는 것을 **바인딩**(Binding)이라고 해요.

<br>

<a id="method-call"></a>

### 1. 메서드 호출과 `this`

객체의 프로퍼티에 담긴 함수를 **메서드**라고 해요. 메서드를 호출하면 괄호 안의 인수와 함께 `this`도 전달돼요. 이때 `this`는 **점 바로 앞의 객체**예요.

`this`를 받는 것은 **함수**이고, 들어가는 값은 보통 **객체**예요. `mori.greet()`에서는 함수 `greet`가 객체 `mori`를 `this`로 받아요.

```javascript
function greet() {
  return `${this.name}, 반가워요`;
}

const mori = { name: "모리", greet };
const coco = { name: "코코", greet };

console.log(mori.greet());
// 모리, 반가워요
console.log(coco.greet());
// 코코, 반가워요
```

`mori`와 `coco`에는 같은 함수가 들어 있어요. `mori.greet()`에서는 `mori`가, `coco.greet()`에서는 `coco`가 `this`로 전달되어 결과가 달라요. 함수의 선언만 보고는 `this`를 알 수 없고, **호출하는 코드**를 봐야 해요.

> 💡 점이 여러 개면 마지막 점의 앞을 봐요. `shop.owner.greet()`에서 `this`는 `shop.owner`예요.

<br>

<a id="plain-call"></a>

### 2. 일반 호출과 엄격 모드

점 없이 `greet()`로 호출하면 `this`로 전달할 객체가 없어요. 결과는 **엄격 모드**(Strict Mode)인지에 따라 달라요.

| **환경** | **`this`** | **`this.name`을 읽으면** |
| --- | --- | --- |
| **엄격 모드** | `undefined` | `TypeError` |
| **엄격 모드가 아님** | 전역 객체 | 오류 없이 엉뚱한 값 |

모듈과 클래스 안의 코드는 항상 엄격 모드예요. 전역 객체는 브라우저에서는 `window`이고, 어디서나 `globalThis`로 읽을 수 있어요. 이 노트의 예제는 엄격 모드를 기준으로 해요.

<br>

<a id="lost-this"></a>

### 3. `this`가 사라지는 버그

메서드를 변수에 담으면 **함수만 담기고**, 어느 객체의 메서드였는지는 남지 않아요. 아래 `greet() { }`는 `greet: function () { }`를 짧게 쓴 메서드 선언이에요.

```javascript
const mori = {
  name: "모리",
  greet() {
    return `${this.name}, 반가워요`;
  },
};

const greet = mori.greet;
try {
  greet();
} catch (e) {
  console.log(e.name); // TypeError
}
```

오류가 나는 과정은 이래요.

1. `mori.greet`에는 호출하는 괄호가 없어서, 함수만 꺼내 `greet`에 담아요
2. `greet()`에는 점이 없어서 `this`가 `undefined`예요
3. `this.name`은 `undefined.name`을 읽는 것이라 `TypeError`가 나요

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-javascript/unit10/lost-this.png" alt="mori.greet()으로 호출하면 this가 mori이고, 꺼낸 함수를 greet()으로 호출하면 this가 undefined이다" width="100%">

`onClick(mori.greet)`처럼 **콜백으로 넘길 때**도 같은 일이 생겨요. 매개변수에 함수만 담기고, `onClick`은 그 함수를 점 없이 호출하기 때문이에요.

가장 짧은 해결 방법은 **점을 붙여 호출하는 함수로 감싸는 것**이에요.

```javascript
const mori = {
  name: "모리",
  greet() {
    return `${this.name}, 반가워요`;
  },
};
const onClick = (fn) => fn();

const result = onClick(
  () => mori.greet(),
);
console.log(result);
// 모리, 반가워요
```

`onClick`은 감싼 함수를 호출하고, 그 안에서 `mori.greet()`이 실행돼요. 점 앞에 `mori`가 있으니 `this`도 `mori`예요. `function () { return mori.greet(); }`로 감싸도 결과는 같아요.

> ⚠️ 콜백을 받는 쪽이 `this`를 정해서 호출하기도 해요. `addEventListener`에 넘긴 일반 함수의 `this`는 이벤트를 등록한 요소이고, 브라우저의 `setTimeout`은 `window`를 `this`로 넘겨요. 이때는 오류 없이 엉뚱한 값이 나올 수 있어요.

<br>

<a id="bind"></a>

### 4. `bind`로 `this` 고정하기

`bind`는 `this`가 고정된 **새 함수**를 만들어요. `mori.greet.bind(mori)`는 "`this`를 `mori`로 고정한 `greet`"이에요.

```javascript
const mori = {
  name: "모리",
  greet() {
    return `${this.name}, 반가워요`;
  },
};

const greet = mori.greet.bind(mori);
console.log(greet());
// 모리, 반가워요
```

점 없이 호출했지만 `this`는 고정해 둔 `mori`예요. 그래서 `onClick(greet)`처럼 콜백으로 넘겨도 사라지지 않아요. 한 번 고정한 `this`는 다시 `bind`해도 바뀌지 않아요.

<br>

<a id="call-and-apply"></a>

### 5. `call`과 `apply`

`call`과 `apply`는 새 함수를 만들지 않고 `this`를 정해서 **바로 호출해요**. 첫 번째 인수가 `this`가 되고, 나머지는 함수의 인수로 전달돼요.

```javascript
function pay(menu, price) {
  const text = `${menu} ${price}원`;
  return `${this.name} 님, ${text}`;
}
const mori = { name: "모리" };

const a = pay.call(mori, "빵", 3000);
console.log(a);
// 모리 님, 빵 3000원

const args = ["빵", 3000];
console.log(pay.apply(mori, args));
// 모리 님, 빵 3000원
```

| **메서드** | **하는 일** | **함수의 인수** |
| --- | --- | --- |
| **`bind`** | `this`를 고정한 새 함수를 만듦 | 만들 때나 호출할 때 |
| **`call`** | `this`를 정해서 바로 호출 | 하나씩 |
| **`apply`** | `this`를 정해서 바로 호출 | 배열로 |

<br>

<a id="arrow-this"></a>

### 6. 화살표 함수의 `this`

일반 함수는 호출될 때마다 자기 `this`를 받아요. 화살표 함수는 `this`를 받지 않고, 자기를 **감싼 함수**의 `this`를 사용해요. 스코프에서 바깥 변수를 찾는 것과 같은 방식이에요(unit09 참고).

```javascript
const cart = {
  discount: 500,
  prices: [4500, 3000],

  // cart.getPrices()로 호출하면
  // getPrices의 this는 cart
  getPrices() {
    return this.prices.map(
      // 자기 this가 없어서
      // getPrices의 this를 사용
      (n) => n - this.discount,
    );
  },

  getWrong() {
    return this.prices.map(
      // map이 점 없이 호출하니
      // 이 함수의 this는 undefined
      function (n) {
        return n - this.discount;
      },
    );
  },
};

console.log(cart.getPrices());
// [ 4000, 2500 ]
// cart.getWrong()은 TypeError
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-javascript/unit10/arrow-this.png" alt="map에 넘긴 콜백이 일반 함수면 this가 undefined이고, 화살표 함수면 바깥 메서드의 this인 cart이다" width="100%">

화살표 함수가 **어느 함수의 `this`를 쓸지**는 선언한 위치로 정해지고, **그 `this`가 무엇인지**는 감싼 함수를 호출할 때 정해져요. `getPrices`를 꺼내서 점 없이 호출하면 화살표 함수의 `this`도 `undefined`예요.

반대로 **메서드 자체를 화살표 함수로 만들면** `this`가 그 객체를 가리키지 않아요.

```javascript
const mori = {
  name: "모리",
  greet: () => this.name,
};

try {
  mori.greet();
} catch (e) {
  console.log(e.name); // TypeError
}
```

`this`는 함수가 받는 값이라, 객체의 `{ }`로 감싸도 생기지 않아요. `greet`를 감싼 함수가 없으니 파일 맨 바깥의 `this`를 사용하는데, 모듈에서는 이 값이 `undefined`예요. `this`를 쓰는 메서드는 `greet() {}`로 만들어야 해요.

<br>

<a id="this-rules"></a>

### 7. `this`를 판단하는 순서

여러 조건에 해당하면 **위에 있는 것이 우선해요**.

| **확인할 것** | **예** | **`this`** |
| --- | --- | --- |
| **화살표 함수인가** | `() => this` | 감싼 함수의 `this` |
| **`new`로 호출했나** | `new User()` | 새로 만든 객체 (unit11 참고) |
| **`bind`로 만든 함수인가** | `greet.bind(mori)`로 만든 함수 | 고정해 둔 `mori` |
| **`call`, `apply`로 호출했나** | `greet.call(mori)` | 첫 번째 인수인 `mori` |
| **점 앞에 객체가 있나** | `mori.greet()` | 점 앞의 `mori` |
| **모두 아님** | `greet()` | `undefined` (엄격 모드) |

화살표 함수는 자기 `this`가 없어서 `bind`, `call`, `apply`로도 `this`를 바꿀 수 없고, `new`로 호출하면 `TypeError`가 나요.

메서드를 다른 객체에 옮기면 옮긴 객체가 점 앞에 와요. `bind`로 고정한 함수는 옮겨도 바뀌지 않아요.

```javascript
const mori = {
  name: "모리",
  getName() {
    return this.name;
  },
};
const coco = { name: "코코" };

coco.getName = mori.getName;
console.log(coco.getName()); // 코코

const { getName } = mori;
coco.getName = getName.bind(mori);
console.log(coco.getName()); // 모리
```

두 번 모두 `coco.getName()`으로 호출했어요. 두 번째는 점 앞에 `coco`가 있지만 `bind`로 고정한 `this`가 우선해서 `모리`가 나와요.

<br>

<a id="summary"></a>

### 8. 정리

| **질문** | **핵심 답변** |
| --- | --- |
| **일반 함수의 `this`는 언제 정해지나?** | 호출할 때. 선언한 위치와는 관계없음 |
| **`mori.greet()`에서 `this`는?** | 점 앞의 객체인 `mori` |
| **메서드를 콜백으로 넘기면 왜 `this`가 사라지나?** | 함수만 전달되고 점 앞의 객체는 전달되지 않음 |
| **사라진 `this`를 고치는 방법은?** | 점을 붙여 호출하는 함수로 감싸거나 `bind`로 고정 |
| **`call`, `apply`, `bind`의 차이는?** | `call`과 `apply`는 바로 호출, `bind`는 새 함수를 돌려줌 |
| **화살표 함수의 `this`는?** | 자기 것이 없어서 감싼 함수의 `this`를 사용 |
