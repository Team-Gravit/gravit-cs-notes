## 배열 메서드와 고차 함수

반복문에는 배열을 어떻게 순회할지까지 적지만, 배열 메서드에는 **요소마다 할 일만 콜백으로 넘겨요**. 메서드마다 반환값과 원본 변경 여부가 달라서 이 두 가지를 기준으로 골라요.

<br>

<a id="higher-order-function"></a>

### 1. 고차 함수와 메서드 고르기

함수를 인수로 받거나 함수를 돌려주는 함수를 **고차 함수**(Higher-Order Function)라고 해요. `map`과 `filter`처럼 콜백을 받는 배열 메서드도 고차 함수예요.

| **하려는 일** | **메서드** | **돌려주는 값** |
| --- | --- | --- |
| **하나씩 바꾸기** | `map` | 길이가 같은 새 배열 |
| **조건에 맞는 것 고르기** | `filter` | 새 배열 |
| **하나 찾기** | `find` | 찾은 요소 또는 `undefined` |
| **조건 확인하기** | `some`, `every` | `true` 또는 `false` |
| **값 하나로 합치기** | `reduce` | 마지막 누적값 |
| **실행만 하기** | `forEach` | `undefined` |

`reduce`를 뺀 이 메서드들은 콜백의 형태가 같아요. 콜백은 **요소, 인덱스, 배열** 순서로 인수를 받고, 필요한 것만 앞에서부터 적으면 돼요.

```javascript
list.map((item, index, array) => {
  // 새 배열에 넣을 값을 return
});
```

> 💡 `["1", "2", "3"].map(parseInt)`의 결과는 `[1, NaN, NaN]`이에요. `parseInt`의 두 번째 매개변수는 몇 진법으로 읽을지 정하는데, 여기에 인덱스가 들어가기 때문이에요. `map(Number)`나 `map((s) => parseInt(s, 10))`으로 써요.

<br>

<a id="map-vs-foreach"></a>

### 2. `map`과 `forEach`

`map`은 **콜백의 반환값을 모아** 새 배열을 만들어요. 그래서 콜백에서 `return`을 빠뜨리면 그 자리에 `undefined`가 들어가요.

```javascript
const prices = [4500, 3000];

const labels = prices.map(
  (price) => `${price}원`,
);
console.log(labels);
// [ '4500원', '3000원' ]

const wrong = prices.map((price) => {
  `${price}원`; // return이 없음
});
console.log(wrong);
// [ undefined, undefined ]
```

`forEach`는 콜백의 반환값을 사용하지 않고 항상 `undefined`를 돌려줘요. 저장이나 출력처럼 실행하는 것이 목적일 때 써요. 새 배열이 필요 없는데 `map`을 쓰면 읽는 사람이 결과를 어디에 쓰는지 찾게 돼요.

> ⚠️ `forEach`는 `break`로 중간에 멈출 수 없고, 콜백 안의 `await`도 기다리지 않아요. 멈추거나 차례로 기다려야 하면 `for...of`를 써요(unit14 참고).

<br>

<a id="filter-vs-find"></a>

### 3. `filter`와 `find`

`filter`는 조건에 맞는 요소를 **모두** 모으고, `find`는 **첫 번째 하나**를 찾으면 멈춰요. 찾지 못했을 때의 결과도 달라요.

```javascript
const users = [
  { id: 1, name: "모리" },
  { id: 2, name: "코코" },
];

const user = users.find(
  (user) => user.id === 2,
);
console.log(user.name); // 코코

const isNew = (user) => user.id > 2;
console.log(users.find(isNew));
// undefined
console.log(users.filter(isNew));
// []
```

`find`의 결과는 `undefined`일 수 있으니 프로퍼티를 읽기 전에 확인해야 해요. `filter`는 항상 배열을 돌려주고, 빈 배열도 참 같은 값이라 `if (result)`로는 결과가 있는지 구분할 수 없어요. 대신 `result.length > 0`으로 확인해요.

<br>

<a id="some-vs-every"></a>

### 4. `some`과 `every`

`some`은 **하나라도** 맞으면 `true`, `every`는 **모두** 맞아야 `true`예요. 둘 다 결과가 정해지면 나머지 요소는 확인하지 않아요.

```javascript
const cart = [
  { name: "라떼", soldOut: false },
  { name: "빵", soldOut: true },
];

const isOut = (item) => item.soldOut;

console.log(cart.some(isOut));
// true
console.log(cart.every(isOut));
// false
```

> ⚠️ 빈 배열에서 `some`은 `false`, `every`는 `true`예요. 약관에 모두 동의했는지 `every`로 확인한다면, 약관 목록을 아직 불러오지 못했을 때도 통과돼요. 배열이 비어 있는지 함께 확인해야 해요.

<br>

<a id="reduce"></a>

### 5. `reduce`로 합치기

`reduce`는 콜백과 초깃값을 받아요. 다른 메서드와 달리 콜백의 첫 번째 인수가 요소가 아니라 **누적값**이에요.

```javascript
list.reduce(
  (acc, item, index, array) => {
    // 다음 누적값을 return
  },
  initialValue,
);
```

| **이름** | **뜻** |
| --- | --- |
| **`acc`** | 지금까지의 누적값(accumulator) |
| **`item`** | 현재 요소 |
| **`initialValue`** | 첫 호출에서 `acc`로 쓸 초깃값 |

콜백은 다른 메서드가 받는 세 인수 앞에 누적값을 하나 더 받아요. 보통은 앞의 두 개만 써요. 아래 예제에서는 누적값의 이름을 `sum`으로 지었어요.

```javascript
const prices = [4500, 3000, 2000];

const total = prices.reduce(
  (sum, price) => sum + price,
  0, // 초깃값
);
console.log(total); // 9500
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-javascript/unit07/reduce-steps.png" alt="초깃값 0에서 시작해 콜백의 결과 4500과 7500이 다음 계산으로 이어지고 마지막에 9500이 된다" width="100%">

초깃값을 빼면 첫 번째 요소가 누적값이 되고 두 번째 요소부터 계산해요. 이때 배열이 비어 있으면 `TypeError`가 나요. **초깃값은 항상 적는 편이 안전해요**.

<br>

<a id="mutating-methods"></a>

### 6. 원본을 바꾸는 메서드

요소를 바꾸거나 골라내는 메서드는 **원본을 고치는 것**과 **새 배열을 만드는 것**으로 나뉘어요.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-javascript/unit07/mutate-or-new.png" alt="push, splice, sort, reverse 등은 원본을 바꾸고 map, filter, slice, toSorted 등은 새 배열을 만든다" width="100%">

이름이 비슷한 `splice`와 `slice`를 헷갈리기 쉬워요. `splice`는 원본에서 요소를 빼거나 넣고, `slice`는 원하는 구간을 복사해요.

> ⚠️ **새 배열이어도 안쪽 객체는 같아요**: `map`이나 `filter`로 만든 배열에는 원본과 같은 객체가 담길 수 있어요. 콜백에서 `item.price = 0`처럼 객체를 고치면 원본에서도 바뀌니, `({ ...item, price: 0 })`으로 새 객체를 돌려줘야 해요(unit05 참고).

<br>

<a id="sort-default-order"></a>

### 7. 정렬의 기본 동작

`sort`와 `toSorted`에 비교 함수를 넘기지 않으면 요소를 **문자열로 바꿔** 비교해요. 문자열로는 `"10"`이 `"9"`보다 앞이라 숫자가 크기순으로 놓이지 않아요.

```javascript
const scores = [10, 9, 1];

console.log(scores.toSorted());
// [ 1, 10, 9 ]

const byValue = (a, b) => a - b;
console.log(scores.toSorted(byValue));
// [ 1, 9, 10 ]
```

비교 함수는 두 요소 중 무엇을 앞에 둘지 숫자로 알려 줘요.

| **반환값** | **순서** | **`a - b`일 때** |
| --- | --- | --- |
| **음수** | `a`가 앞 | `a`가 더 작음 |
| **양수** | `b`가 앞 | `a`가 더 큼 |
| **`0`** | 원래 순서 유지 | 같음 |

큰 수부터 놓으려면 `b - a`를, 한글 이름처럼 문자열을 비교하려면 `a.localeCompare(b)`를 돌려줘요.

> ⚠️ `sort`는 새 배열을 만들지 않고 **원본의 순서를 바꾼 뒤** 그 배열을 돌려줘요. `const sorted = scores.sort()`로 받아도 `sorted`와 `scores`는 같은 배열이에요. `toSorted`가 없는 오래된 환경에서는 `[...scores].sort()`처럼 복사한 뒤 정렬해요.

<br>

<a id="method-chaining"></a>

### 8. 메서드 이어 쓰기

`map`과 `filter`는 배열을 돌려주니 바로 다음 메서드를 이어 쓸 수 있어요. 위에서 아래로 읽으면 어떤 순서로 처리하는지 보여요.

```javascript
const orders = [
  { price: 4500, paid: true },
  { price: 3000, paid: false },
  { price: 2000, paid: true },
];

const total = orders
  .filter((order) => order.paid)
  .map((order) => order.price)
  .reduce((sum, n) => sum + n, 0);

console.log(total); // 6500
```

먼저 `filter`로 줄이면 뒤의 메서드가 처리할 요소도 줄어요. `forEach`는 `undefined`를 돌려주니 뒤에 이어 쓸 수 없어요.

<br>

<a id="summary"></a>

### 9. 정리

| **질문** | **핵심 답변** |
| --- | --- |
| **`map`과 `forEach`의 차이는?** | `map`은 반환값을 모은 새 배열, `forEach`는 `undefined` |
| **`map`의 결과에 `undefined`가 있다면?** | 콜백에서 `return`을 빠뜨렸는지 확인 |
| **찾지 못했을 때 `find`와 `filter`의 결과는?** | `undefined`와 빈 배열 |
| **빈 배열에 `every`를 쓰면?** | `true`. `some`은 `false` |
| **`reduce`에 초깃값을 적는 이유는?** | 빈 배열이어도 오류가 나지 않게 하려고 |
| **`[10, 9, 1].sort()`의 결과는?** | `[1, 10, 9]`. 문자열로 바꿔 비교 |
| **`sort`와 `toSorted`의 차이는?** | `sort`는 원본을 바꾸고 `toSorted`는 새 배열을 만듦 |
