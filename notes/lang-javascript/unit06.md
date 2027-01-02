## 구조 분해와 전개 구문

**구조 분해**(Destructuring)는 배열이나 객체에서 필요한 값만 꺼내 변수에 담는 문법이고, **전개 구문**(Spread Syntax)은 배열이나 객체의 내용을 펼쳐 넣는 문법이에요. API 응답에서 값을 꺼내고 설정을 합칠 때 자주 써요.

<br>

<a id="destructuring"></a>

### 1. 배열과 객체의 구조 분해

| **대상** | **꺼내는 기준** | **모양** |
| --- | --- | --- |
| **배열** | 순서 | `const [a, b] = list` |
| **객체** | 프로퍼티 이름 | `const { name } = user` |

```javascript
const point = [37.5, 127];
const [lat, lng] = point;
console.log(lat); // 37.5

const user = { name: "모리", age: 3 };
const { age, name } = user;
console.log(name); // 모리
```

배열은 순서로 꺼내니 변수 이름을 마음대로 정할 수 있어요. 객체는 이름으로 꺼내니 적는 순서가 달라도 돼요. 원본은 둘 다 바뀌지 않아요.

없는 값을 꺼내면 오류 없이 `undefined`가 담겨요. 하지만 `const { name } = null`처럼 `=` 오른쪽 값이 `null`이나 `undefined`면 `TypeError`가 나요.

<br>

<a id="rename-and-default"></a>

### 2. 이름 바꾸기와 기본값

객체에서 꺼낸 값을 다른 이름의 변수에 담으려면 `:`를, 기본값을 정하려면 `=`를 써요.

```javascript
const response = {
  user_name: "모리",
  nickname: null,
};

const {
  user_name: userName,
  nickname = "별명 없음",
  level = 1,
} = response;

console.log(userName); // 모리
console.log(nickname); // null
console.log(level); // 1
```

`user_name: userName`은 **`user_name`을 꺼내 `userName`에 담는다**는 뜻이에요. 새로 생기는 변수는 `userName` 하나예요.

기본값은 꺼낸 값이 **`undefined`일 때만** 쓰여요. `nickname`은 `null`이라 기본값이 쓰이지 않았어요. `null`일 때도 다른 값을 쓰려면 꺼낸 뒤에 `nickname ?? "별명 없음"`처럼 처리해요.

> 💡 이름 바꾸기와 기본값은 함께 쓸 수 있어요. `{ user_name: userName = "손님" }`은 `user_name`이 `undefined`일 때 `userName`에 `"손님"`을 담아요.

<br>

<a id="nested-destructuring"></a>

### 3. 중첩 구조 분해

객체 안의 객체까지 한 번에 분해하는 것을 **중첩 구조 분해**(Nested Destructuring)라고 해요.

```javascript
const order = {
  menu: "라떼",
  address: { city: "서울" },
};

const { address: { city } } = order;
console.log(city); // 서울
```

`=` 왼쪽의 `{ address: { city } }`를 **패턴**(Pattern)이라고 해요. 패턴에서 `:` 왼쪽은 **읽을 프로퍼티의 이름**이고, 오른쪽은 값을 담을 변수나 또 다른 패턴이에요. `address`의 오른쪽에는 패턴이 있으니 `address` 변수는 선언되지 않고 `city`만 선언돼요. 결과는 `const city = order.address.city`와 같아요.

구조 분해가 값을 깊게 복사하는 것은 아니에요. 변수에 담을 때처럼 원시 값이면 값이, 객체면 참조가 복사돼요(unit05 참고).

> ⚠️ `address`가 없는 주문이 오면 `undefined`를 분해하다가 `TypeError`가 나요. 없을 수도 있는 값은 `order.address?.city`로 읽는 편이 안전해요.

<br>

<a id="parameter-destructuring"></a>

### 4. 함수 매개변수에서 분해하기

매개변수 자리에서 객체를 바로 분해할 수 있어요. 호출할 때 이름을 적으니 **순서를 외우지 않아도 되고**, 필요한 값만 넘길 수 있어요.

```javascript
function createRoom({
  title = "새 채팅방",
  max = 10,
} = {}) {
  return `${title} (최대 ${max}명)`;
}

console.log(createRoom({ max: 4 }));
// 새 채팅방 (최대 4명)
console.log(createRoom());
// 새 채팅방 (최대 10명)
```

기본값이 두 군데에 있어요.

| **적은 곳** | **쓰이는 때** |
| --- | --- |
| **`title = "새 채팅방"`** | `title`이 없거나 `undefined`일 때 |
| **맨 뒤의 `= {}`** | 인수가 없거나 `undefined`일 때 |

`= {}`가 없으면 `createRoom()`은 `undefined`를 분해하다가 `TypeError`가 나요.

<br>

<a id="spread-syntax"></a>

### 5. 전개 구문으로 펼치기

`...`를 붙이면 배열이나 객체의 내용을 **그 자리에 하나씩 펼쳐요**.

```javascript
const drinks = ["커피", "주스"];
const menu = [...drinks, "빵"];
console.log(menu.join(", "));
// 커피, 주스, 빵

const prices = [4500, 3000];
console.log(Math.max(...prices));
// 4500
```

`Math.max`는 배열이 아니라 숫자를 하나씩 받아요. `...prices`로 펼치면 `Math.max(4500, 3000)`으로 호출한 것과 같아요.

> ⚠️ **일반 객체는 배열에 펼칠 수 없어요**: `{ ...user }`는 되지만 `[...user]`나 `f(...user)`는 `TypeError`가 나요. `{ }` 안에는 이름과 값을 그대로 옮기면 되지만, 배열과 인수 목록에는 값을 차례로 놓아야 해요. 일반 객체에는 값을 차례로 꺼내는 방법이 정해져 있지 않아요. 배열이나 문자열처럼 그 방법이 정해진 값을 **이터러블**(Iterable)이라고 해요(unit16 참고).

<br>

<a id="merge-order"></a>

### 6. 합칠 때 남는 값

객체를 합칠 때 이름이 같은 프로퍼티가 있으면 **뒤에 적은 값**이 남아요.

```javascript
const defaults = {
  theme: "light",
  size: 14,
};
const saved = { theme: "dark" };

const settings = {
  ...defaults,
  ...saved,
};
console.log(settings.theme); // dark
console.log(settings.size); // 14
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-javascript/unit06/merge-order.png" alt="defaults의 light를 먼저, saved의 dark를 나중에 펼치면 settings의 theme에는 dark가 남는다" width="100%">

순서를 바꿔 `{ ...saved, ...defaults }`로 쓰면 저장한 설정이 기본값에 덮여요. **기본값은 앞에, 바꿀 값은 뒤에** 적어요.

> ⚠️ 뒤에 적은 값이 `undefined`여도 덮어써요. `saved`가 `{ theme: undefined }`라면 `"light"`가 남지 않고 `undefined`가 돼요. 구조 분해의 기본값과 다른 점이에요.

조건에 따라 프로퍼티를 넣을 때도 전개 구문을 써요. `false`를 객체에 펼치면 아무것도 추가되지 않아요.

```javascript
const isMember = false;
const order = {
  menu: "라떼",
  ...(isMember && { discount: 500 }),
};
console.log(JSON.stringify(order));
// {"menu":"라떼"}
```

<br>

<a id="rest-vs-spread"></a>

### 7. 나머지와 전개 구문의 차이

구조 분해에서 쓰는 `...`는 반대로 **꺼내고 남은 것을 모아요**. 그래서 마지막에만 적을 수 있어요. 특정 프로퍼티를 뺀 객체를 만들 때 유용해요.

```javascript
const account = {
  name: "모리",
  password: "1234",
};

const { password, ...rest } = account;
console.log(JSON.stringify(rest));
// {"name":"모리"}
```

`...`가 **값을 받는 자리**에 있는지, **값을 만들거나 넘기는 자리**에 있는지 보면 구분할 수 있어요.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-javascript/unit06/rest-or-spread.png" alt="나머지는 커피와 빵을 배열 하나로 모으고, 전개 구문은 배열을 커피와 빵으로 펼친다" width="100%">

| **`...`가 있는 자리** | **예** | **하는 일** |
| --- | --- | --- |
| **구조 분해의 왼쪽** | `const [a, ...rest] = list` | 모으기 |
| **함수의 매개변수** | `function f(...args) {}` | 모으기 |
| **배열이나 객체를 만들 때** | `[...list]`, `{ ...user }` | 펼치기 |
| **함수를 호출할 때** | `f(...list)` | 펼치기 |

> 💡 나머지로 모으거나 `[ ]`, `{ }` 안에 펼쳐 만든 것은 **얕은 복사**예요. 안에 담긴 객체는 원본과 함께 사용해요(unit05 참고).

<br>

<a id="summary"></a>

### 8. 정리

| **질문** | **핵심 답변** |
| --- | --- |
| **배열과 객체의 구조 분해는 무엇이 다른가?** | 배열은 순서로, 객체는 프로퍼티 이름으로 꺼냄 |
| **`{ a: b }`로 분해하면 생기는 변수는?** | `b`. `a`는 꺼낼 프로퍼티의 이름 |
| **꺼낸 값이 `null`이면 기본값이 쓰이나?** | 쓰이지 않음. `undefined`일 때만 쓰임 |
| **매개변수 뒤에 `= {}`를 적는 이유는?** | 인수 없이 호출해도 오류가 나지 않게 하려고 |
| **객체를 합칠 때 이름이 겹치면?** | 뒤에 적은 값이 남음. `undefined`여도 덮어씀 |
| **나머지와 전개 구문의 차이는?** | 받는 자리에서는 모으기, 만들거나 넘기는 자리에서는 펼치기 |
