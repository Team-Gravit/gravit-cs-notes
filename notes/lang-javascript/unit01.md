## 자료형과 원시 값

JavaScript의 값은 **원시 값**(Primitive Value)과 **객체**(Object) 두 종류로 나뉘어요. 값의 종류를 알면 `typeof null`이나 `0.1 + 0.2`처럼 예상과 다른 결과가 왜 나오는지 설명할 수 있어요.

<br>

<a id="value-kinds"></a>

### 1. 값의 두 종류

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-javascript/unit01/type-map.png" alt="원시 값은 string, number, boolean, null, undefined, bigint, symbol 일곱 가지이고 배열과 함수는 객체에 속한다" width="100%">

둘을 가르는 기준은 **만든 뒤에 내용을 바꿀 수 있는가**예요. 배열과 함수도 별도의 종류가 아니라 객체예요.

| **구분** | **원시 값** | **객체** |
| --- | --- | --- |
| **담는 것** | 값 하나 | 이름을 붙인 여러 값 |
| **내용 변경** | 불가능 | 가능 |
| **`===` 비교** | 값이 같으면 `true` (`NaN` 제외) | 같은 객체일 때만 `true` (unit05 참고) |

<br>

<a id="primitive-types"></a>

### 2. 원시 값 일곱 가지

| **타입** | **나타내는 것** | **예시** |
| --- | --- | --- |
| **string** | 글자 | `"안녕"` |
| **number** | 정수와 소수 | `10`, `0.5`, `NaN` |
| **boolean** | 참과 거짓 | `true`, `false` |
| **undefined** | 값이 아직 없음 | `undefined` |
| **null** | 비어 있음을 직접 표시 | `null` |
| **bigint** | 아주 큰 정수 | `10n` |
| **symbol** | 다른 값과 겹치지 않는 고유한 값 | `Symbol("id")` |

정수와 소수의 타입이 다른 언어도 있지만, JavaScript는 둘 다 `number`로 다뤄요.

```javascript
console.log(typeof 10); // number
console.log(typeof 0.5); // number
console.log(10 === 10.0); // true
```

타입은 변수가 아니라 **값**에 붙어요. 그래서 숫자를 담았던 변수에 문자열을 다시 담을 수 있어요.

```javascript
let answer = 42;
console.log(typeof answer); // number
answer = "마흔둘";
console.log(typeof answer); // string
```

<br>

<a id="undefined-vs-null"></a>

### 3. `undefined`와 `null`

둘 다 "값이 없다"를 나타내지만 누가 넣는지가 달라요. `undefined`는 주로 **JavaScript가 채워 넣고**, `null`은 주로 **개발자가 일부러 넣어요**.

```javascript
// 1. 값을 넣지 않은 변수
let nickname;
console.log(nickname); // undefined

// 2. 없는 프로퍼티
const user = { name: "모리" };
console.log(user.age); // undefined

// 3. return이 없는 함수
function greet() {}
console.log(greet()); // undefined

// 4. 선택한 사람이 없다고 직접 표시
let selected = null;
console.log(selected); // null
```

JSON으로 바꿀 때도 차이가 나요. 값이 `undefined`인 프로퍼티는 **빠지고**, `null`은 **남아요**.

```javascript
const profile = {
  name: "모리",
  phone: undefined,
  email: null,
};
console.log(JSON.stringify(profile));
// {"name":"모리","email":null}
```

> ⚠️ 서버에 "이메일을 지워 달라"는 뜻으로 `undefined`를 보내면 프로퍼티가 사라져 서버가 알 수 없어요. 비운다는 뜻을 전하려면 서버와 약속한 뒤 `null`을 보내세요.

<br>

<a id="typeof"></a>

### 4. `typeof`로 확인하기

`typeof`는 값의 종류를 문자열로 알려 줘요. 대부분 이름 그대로 나오지만 **`null`, 배열, 함수**는 주의해야 해요.

| **값** | **`typeof` 결과** | **정확히 확인하는 방법** |
| --- | --- | --- |
| **`null`** | `"object"` | `value === null` |
| **`[1, 2]`** | `"object"` | `Array.isArray(value)` |
| **`() => {}`** | `"function"` | `typeof value === "function"` |

`null`은 객체가 아니에요. `"object"`가 나오는 이유는 JavaScript 첫 구현에서 생긴 동작이 지금까지 남았기 때문이에요. 바로잡자는 제안도 있었지만 받아들여지지 않았어요.

그래서 객체인지 확인할 때 `typeof`만 쓰면 `null`이 통과해요.

```javascript
const value = null;

console.log(typeof value); // object
// 그래도 value.name을 읽으면 오류

const isObject =
  value !== null &&
  typeof value === "object";
console.log(isObject); // false
```

이 조건은 배열도 통과해요. 반대로 함수는 객체인데도 `typeof` 결과가 `"function"`이라 통과하지 못해요.

<br>

<a id="number-pitfalls"></a>

### 5. `number`에서 자주 틀리는 것

<a id="nan"></a>

### 5-1. 자기 자신과도 다른 `NaN`

`NaN`(Not a Number)은 숫자로 나타낼 수 없는 계산 결과예요. 이름과 달리 타입은 `number`이고, **자기 자신과도 같지 않아요.**

```javascript
// 숫자로 바꿀 수 없는 문자열
const price = Number("3000원");
console.log(price); // NaN
console.log(typeof price); // number
console.log(price === NaN); // false
console.log(Number.isNaN(price));
// true
console.log(price + 500); // NaN
```

마지막 줄처럼 `NaN`이 섞인 계산은 대부분 다시 `NaN`이 돼요. 화면에 `NaN`이 보이면 계산식보다 **처음 숫자로 바꾼 곳**부터 확인하세요.

> 💡 `isNaN("3000원")`은 `true`지만 `Number.isNaN("3000원")`은 `false`예요. 앞의 것은 값을 숫자로 바꾼 뒤 검사하고, 뒤의 것은 지금 값이 `NaN`인지만 봐요. 변환 규칙은 unit02에서 다뤄요.

<a id="decimal-error"></a>

### 5-2. 소수 계산의 오차

`number`는 값을 2진수로 저장해요. 2진수에서 소수점 아래 자리는 1/2, 1/4, 1/8처럼 **절반씩 작아지는 수**를 나타내요. 이 수들을 더해 딱 맞게 만들 수 있는 소수만 정확히 저장돼요.

| **소수** | **2진수** | **정확히 저장** |
| --- | --- | --- |
| **0.5** | `0.1` (1/2) | 가능 |
| **0.75** | `0.11` (1/2 + 1/4) | 가능 |
| **0.1** | `0.000110011…` 끝없이 반복 | 불가능 |

10진수로 1/3을 적으면 0.333…이 끝없이 이어지는 것과 같아요. 저장할 수 있는 자릿수는 정해져 있어서 `0.1`은 가장 가까운 값으로 저장돼요. 그래서 계산하면 작은 오차가 드러나요.

```javascript
console.log(0.1 + 0.2);
// 0.30000000000000004
console.log(0.1 + 0.2 === 0.3);
// false
console.log(0.5 + 0.25 === 0.75);
// true
```

JavaScript만의 문제는 아니에요. 같은 저장 방식(IEEE 754 배정밀도)을 쓰는 다른 언어에서도 생겨요.

| **상황** | **해결 방법** |
| --- | --- |
| **금액 계산** | 소수 대신 가장 작은 단위의 정수로 계산. 1.25달러는 125센트 |
| **두 소수 비교** | 차이가 허용 범위보다 작은지 확인 |
| **화면 표시** | `toFixed(2)`로 자릿수 맞추기. 결과는 **문자열** |

<a id="big-integer"></a>

### 5-3. 너무 큰 정수

`number`가 안전하게 다루는 가장 큰 정수는 `Number.MAX_SAFE_INTEGER`, 약 9,007조예요. 이 범위를 넘으면 서로 다른 정수가 같은 값이 될 수 있어요.

```javascript
const a = 9007199254740992;
const b = 9007199254740993;
console.log(a === b); // true

const c = 9007199254740992n;
const d = 9007199254740993n;
console.log(c === d); // false
```

숫자 뒤에 `n`을 붙인 **bigint**는 큰 정수도 정확히 다뤄요. 다만 소수를 담을 수 없고, `1n + 1`처럼 `number`와 섞어 계산하면 `TypeError`가 나요.

> ⚠️ 서버가 큰 정수 ID를 JSON 숫자로 보내면 `JSON.parse`에서 값이 바뀔 수 있어요. 계산하지 않는 큰 ID는 **문자열**로 주고받는 편이 안전해요.

<br>

<a id="immutable-string"></a>

### 6. 바꿀 수 없는 문자열

원시 값은 만든 뒤에 내용을 바꿀 수 없어요. 이런 성질을 **불변성**(Immutability)이라고 해요. 문자열 메서드도 원래 값을 고치지 않고 **새 문자열을 돌려줘요**.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-javascript/unit01/string-immutable.png" alt="toUpperCase는 새 문자열 KIM을 돌려주고 name에 담긴 kim은 그대로다" width="100%">

`"KIM"`이 새로 생겼을 뿐, `name`에는 여전히 `"kim"`이 담겨 있어요. `name`의 값을 바꾸려면 새 문자열을 `name`에 다시 담아야 해요.

```javascript
let name = "kim";
name.toUpperCase();
console.log(name); // kim

name = name.toUpperCase();
console.log(name); // KIM
```

> ⚠️ **값이 바뀐 것과 변수가 바뀐 것은 달라요**: 마지막 코드도 `"kim"`을 고친 게 아니에요. 변수 `name`에 새 문자열 `"KIM"`을 담았을 뿐이에요.

> 💡 원시 값은 객체가 아닌데도 `"kim".length`를 쓸 수 있어요. 프로퍼티를 읽는 순간 JavaScript가 값을 잠깐 객체로 감싸 주기 때문이에요. `null`과 `undefined`는 감쌀 객체가 없어 `TypeError`가 나요.

<br>

<a id="summary"></a>

### 7. 정리

| **질문** | **핵심 답변** |
| --- | --- |
| **배열의 타입은?** | 객체. `Array.isArray`로 확인 |
| **`typeof null`이 `"object"`인 이유는?** | 첫 구현의 동작이 남은 것. `null`은 원시 값 |
| **`NaN`은 어떻게 확인하나?** | `===` 대신 `Number.isNaN` 사용 |
| **`0.1 + 0.2`가 `0.3`이 아닌 이유는?** | 2진수로 `0.1`을 정확히 저장할 수 없음 |
| **`toUpperCase()`를 호출했는데 값이 그대로인 이유는?** | 새 문자열을 돌려줄 뿐 원래 값은 바꾸지 않음 |
