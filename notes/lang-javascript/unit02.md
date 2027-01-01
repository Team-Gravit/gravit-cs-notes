## 타입 변환과 비교

JavaScript는 타입이 다른 값을 함께 계산하거나 비교하면 **한쪽의 타입을 자동으로 바꾸기도 해요**. 바뀌는 규칙을 알면 `"10" + 5`가 왜 `"105"`인지 설명하고, 알맞은 비교 방법과 기본값을 고를 수 있어요.

<br>

<a id="explicit-conversion"></a>

### 1. 직접 바꾸기

타입을 바꾸는 것을 **타입 변환**(Type Conversion)이라고 해요. `Number()`, `String()`, `Boolean()`을 쓰면 원하는 타입으로 직접 바꿀 수 있어요.

이 중 `Number()`의 결과가 가장 헷갈려요.

| **넣은 값** | **`Number()` 결과** |
| --- | --- |
| **`"12"`, `" 12 "`** | `12` |
| **`"12px"`** | `NaN` |
| **`""`, `" "`** | `0` |
| **`true`, `false`** | `1`, `0` |
| **`null`** | `0` |
| **`undefined`** | `NaN` |

앞에 있는 숫자만 읽고 싶을 때는 `parseInt`를 써요. 뒤의 `10`은 10진수로 읽으라는 뜻이에요.

```javascript
console.log(Number("12px")); // NaN
console.log(parseInt("12px", 10));
// 12
```

> ⚠️ 사용자가 `<input>`을 비워 두면 값은 `""`이고, `Number()`로 바꾸면 `0`이 돼요. "입력하지 않음"과 "0을 입력함"을 구분해야 한다면 바꾸기 전에 빈 문자열인지 확인해야 해요.

<br>

<a id="plus-vs-minus"></a>

### 2. 더하기와 빼기의 차이

직접 바꾸지 않아도 연산자가 타입을 바꿀 때가 있어요. 이것을 **자동 형변환**(Type Coercion)이라고 해요. `+`와 `-`는 바꾸는 방향이 달라요.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-javascript/unit02/plus-minus.png" alt="문자열 10에 5를 더하면 이어 붙인 문자열 105가 되고, 5를 빼면 숫자 5가 된다" width="100%">

`+`는 덧셈과 문자열 이어 붙이기를 모두 맡아서, **한쪽이라도 문자열이면 이어 붙여요**. `-`, `*`, `/`는 계산만 하므로 양쪽을 숫자로 바꿔요.

웹 화면에서 사용자가 `<input>`에 `3000`을 입력하면, 코드에서는 숫자가 아니라 **문자열** `"3000"`으로 받아요. 그대로 더하면 이런 버그가 생겨요.

```javascript
// 사용자가 <input>에 입력한 값
const price = "3000";
const fee = 500;

console.log(price + fee); // 3000500
console.log(Number(price) + fee);
// 3500
```

> 💡 `+`는 왼쪽부터 차례로 계산해요. 그래서 `1 + 2 + "개"`는 `"3개"`지만 `"개수: " + 1 + 2`는 `"개수: 12"`예요.

<br>

<a id="truthy-falsy"></a>

### 3. 참 같은 값과 거짓 같은 값

`if`의 조건에는 `true`와 `false`가 아닌 값도 넣을 수 있어요. 조건에서 거짓으로 취급되는 값을 **거짓 같은 값**(Falsy), 참으로 취급되는 값을 **참 같은 값**(Truthy)이라고 해요.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-javascript/unit02/truthy-falsy.png" alt="거짓 같은 값은 false, null, undefined, 0, -0, 0n, 빈 문자열, NaN 여덟 개이고 빈 배열과 빈 객체를 포함한 나머지는 참 같은 값이다" width="100%">

배열과 객체는 비어 있어도 참 같은 값이에요. 문자열은 `""`만 거짓 같은 값이라 `"0"`과 공백 `" "`도 참으로 취급돼요. 배열이 비었는지는 `length`로 확인해요.

```javascript
const cart = [];

console.log(Boolean(cart)); // true
console.log(cart.length === 0);
// true
```

<br>

<a id="loose-vs-strict-equality"></a>

### 4. `==`와 `===`

`===`는 타입이 다르면 **바로 `false`를 돌려줘요**. `==`는 **타입을 바꾼 뒤에 비교해요**.

| **`==`로 비교하는 값** | **비교 방법** | **결과가 `true`인 예** |
| --- | --- | --- |
| **타입이 같음** | `===`와 같음 | `1 == 1` |
| **숫자와 문자열** | 문자열을 숫자로 바꿈 | `0 == ""` |
| **boolean과 다른 타입** | boolean을 숫자로 바꿔 다시 비교 | `"1" == true` |
| **`null`과 `undefined`** | 바꾸지 않음. 둘끼리만 같음 | `null == undefined` |

빈 배열은 조건에서 참으로 취급되는데, `false`와 `==`로 비교해도 `true`가 나와요. 조건과 `==`의 변환 규칙이 다르기 때문이에요.

```javascript
const list = [];

console.log(Boolean(list)); // true
console.log(list == false); // true
```

`if (list)`는 `list`를 boolean으로 바꿔 `true`로 봐요. 반면 `==`는 정해진 순서대로 **한 번에 한쪽만** 바꾸고, 타입이 같아질 때까지 다시 비교해요.

| **비교** | **바꾸는 것** |
| --- | --- |
| **`[] == false`** | boolean을 숫자로. `false` → `0` |
| **`[] == 0`** | 배열을 원시 값으로. `[]` → `""` |
| **`"" == 0`** | 문자열을 숫자로. `""` → `0` |
| **`0 == 0`** | 타입이 같으니 비교해서 `true` |

배열을 원시 값으로 바꾸면 안의 값을 쉼표로 이은 문자열이 돼요. `[1, 2]`는 `"1,2"`이고, 빈 배열은 이을 값이 없어 `""`예요.

이런 순서를 매번 따지지 않도록 **기본으로 `===`를 쓰는 편이 안전해요**. `==`는 `null`과 `undefined`를 한 번에 확인할 때만 쓰기도 해요.

```javascript
const isEmpty = (v) => v == null;

console.log(isEmpty(undefined));
// true
console.log(isEmpty(0)); // false
```

> ⚠️ **크기 비교에도 변환이 있어요**: `"10" < 9`는 숫자로 바꿔 비교해 `false`예요. 하지만 `"10" < "9"`처럼 둘 다 문자열이면 앞 글자부터 비교해 `true`가 돼요.

`null`도 크기를 비교할 때는 `0`으로 바뀌어요. 그래서 `null == 0`은 `false`인데 `null >= 0`은 `true`예요. `undefined`는 `NaN`으로 바뀌어서 숫자와 크기를 비교하면 항상 `false`예요. 값이 없을 수도 있다면 크기를 비교하기 전에 먼저 확인해야 해요.

<br>

<a id="object-is"></a>

### 5. `Object.is`로 비교하기

`Object.is`는 `===`처럼 타입을 바꾸지 않아요. 결과가 다른 경우는 두 가지뿐이에요.

| **비교하는 값** | **`===`** | **`Object.is`** |
| --- | --- | --- |
| **`NaN`과 `NaN`** | `false` | `true` |
| **`0`과 `-0`** | `true` | `false` |

`-0`은 `0`에 음수 부호가 붙은 값이에요. `-1 * 0`처럼 계산하면 나오지만, 평소에는 `0`과 구분할 일이 거의 없어요. 그래서 일반적인 비교에는 `===`를 쓰면 돼요.

`Object.is`는 React가 상태가 바뀌었는지 확인할 때 써요(fe-react unit03 참고).

<br>

<a id="default-value-operators"></a>

### 6. 기본값을 넣는 `||`와 `??`

두 연산자 모두 왼쪽 값을 쓸 수 없을 때 오른쪽 값을 돌려줘요. **무엇을 쓸 수 없는 값으로 보는지**가 달라요.

| **왼쪽 값** | **`\|\|`** | **`??`** |
| --- | --- | --- |
| **`null`, `undefined`** | 오른쪽 값 | 오른쪽 값 |
| **`0`, `""`, `false`, `NaN`** | 오른쪽 값 | **왼쪽 값** |

사용자가 일부러 정한 `0`이나 `false`가 기본값으로 바뀌면 안 되는 곳에는 `??`를 써야 해요.

```javascript
const volume = 0; // 소리를 끈 상태

console.log(volume || 50); // 50
console.log(volume ?? 50); // 0
```

`||`는 빈 문자열도 기본값으로 바꾸고 싶을 때 알맞아요. 이름이 `""`일 때 `"이름 없음"`을 보여 주는 경우예요.

> 💡 `a || b ?? c`처럼 섞어 쓰면 `SyntaxError`가 나요. `(a || b) ?? c`처럼 괄호로 순서를 정해야 해요. `(width ?? 100) * 2`처럼 계산과 함께 쓸 때도 괄호가 필요해요. 괄호가 없으면 `100 * 2`를 먼저 계산해서, `width`가 있을 때 2를 곱하지 않아요.

<br>

<a id="optional-chaining"></a>

### 7. `?.`로 안전하게 읽기

`null`이나 `undefined`의 프로퍼티를 읽으면 `TypeError`가 나요. **옵셔널 체이닝**(Optional Chaining) `?.`은 왼쪽 값이 `null`이나 `undefined`면 더 읽지 않고 `undefined`를 돌려줘요.

```javascript
const user = { name: "모리" };
// user.address.city는 TypeError

const city = user.address?.city;
console.log(city); // undefined
console.log(city ?? "주소 없음");
// 주소 없음
```

배열은 `list?.[0]`, 함수는 `onClose?.()`처럼 써요.

`?.`은 **바로 왼쪽 값만** 확인해요. `user?.address.city`는 `user`가 없을 때만 안전하고, `address`가 없으면 여전히 오류가 나요.

> ⚠️ 꼭 있어야 하는 값에도 `?.`을 붙이면 오류가 나야 할 곳에서 `undefined`가 조용히 넘어가요. **없을 수도 있는 값**에만 쓰는 편이 안전해요.

<br>

<a id="summary"></a>

### 8. 정리

| **질문** | **핵심 답변** |
| --- | --- |
| **`"10" + 5`와 `"10" - 5`가 다른 이유는?** | `+`는 문자열이 있으면 이어 붙이고, `-`는 숫자로 바꿔 계산 |
| **빈 배열은 조건에서 참인가, 거짓인가?** | 참으로 취급. 비었는지는 `list.length === 0`으로 확인 |
| **`==`와 `===`의 차이는?** | `==`는 타입이 다르면 변환한 뒤 비교 |
| **`Object.is`가 `===`와 다른 경우는?** | `NaN`끼리는 같고, `0`과 `-0`은 다름 |
| **`0`을 지키면서 기본값을 넣으려면?** | `\|\|` 대신 `??` 사용 |
| **`?.`은 언제 멈추나?** | 바로 왼쪽 값이 `null`이나 `undefined`일 때 |
