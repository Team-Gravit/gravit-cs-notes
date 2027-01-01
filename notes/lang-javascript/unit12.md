## 오류 처리

오류가 나면 실행이 그 자리에서 멈추고, 오류는 처리할 코드를 만날 때까지 **호출한 쪽으로 전달돼요**. 오류 처리는 어디에서 받아서 무엇을 할지 정하는 일이에요.

<br>

<a id="try-catch"></a>

### 1. `try`와 `catch`

`try`에는 오류가 날 수 있는 코드를, `catch`에는 오류가 났을 때 할 일을 넣어요. `catch`로 오류를 받는 것을 **오류를 잡는다**고 해요. `JSON.parse`는 JSON 형식이 아닌 문자열을 받으면 오류를 내요.

```javascript
function readTheme(text) {
  try {
    const data = JSON.parse(text);
    // 위에서 오류가 나면 실행 안 됨
    return data.theme;
  } catch (e) {
    return "light";
  }
}

const saved = '{"theme":"dark"}';
console.log(readTheme(saved)); // dark

const broken = "{theme";
console.log(readTheme(broken));
// light
```

`broken`을 넘기면 `JSON.parse`에서 멈추고 바로 `catch`로 가요. `try`의 남은 줄은 실행하지 않아요. 오류가 나지 않으면 `catch`를 건너뛰어요. 오류 객체가 필요 없으면 `(e)`를 빼고 `catch { }`로 써도 돼요.

> ⚠️ 괄호를 빠뜨린 것처럼 **코드 자체의 문법이 틀리면** 같은 파일의 `try...catch`로 잡을 수 없어요. 코드를 실행하기 전에 오류가 나서 `try`도 시작되지 않기 때문이에요.

<br>

<a id="error-propagation"></a>

### 2. 오류 전파

`throw`는 오류를 직접 내는 문법이에요. 오류가 난 함수에 `catch`가 없으면 그 함수를 끝내고, **그 함수를 호출한 곳**에서 `catch`를 찾아요. 이렇게 오류가 호출한 쪽으로 전달되는 것을 **오류 전파**라고 해요.

```javascript
const prices = { 라떼: 4500 };

function getPrice(menu) {
  if (!Object.hasOwn(prices, menu)) {
    const text = `${menu} 가격 없음`;
    throw new Error(text);
  }
  return prices[menu];
}

function makeReceipt(menu) {
  // getPrice의 오류를 받지 않음
  const price = getPrice(menu);
  return `${menu} ${price}원`;
}

try {
  makeReceipt("홍차");
} catch (e) {
  console.log(e.message);
  // 홍차 가격 없음
}
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-javascript/unit12/error-path.png" alt="getPrice에서 난 오류가 makeReceipt로, 다시 try...catch로 전달되어 처리된다" width="100%">

`makeReceipt`도 `getPrice(menu)`에서 멈추기 때문에 영수증을 만드는 줄은 실행되지 않아요. `catch`로 받은 뒤에는 `try...catch` 다음 줄부터 정상으로 실행돼요.

끝까지 받는 곳이 없으면 브라우저는 콘솔에 오류를 표시하고 실행 중이던 코드를 중단해요. Node.js는 기본적으로 프로세스를 종료해요(be-nodejs unit08 참고).

<br>

<a id="error-object"></a>

### 3. `Error` 객체

`throw` 뒤에는 어떤 값이든 올 수 있지만, **`Error` 객체를 던지는 편이 안전해요**. `throw "실패"`처럼 문자열을 던지면 받은 쪽에서 `e.message`가 `undefined`이고, 오류가 발생한 위치도 담기지 않아요.

`new Error()`에는 `message`와 `cause`를 넣을 수 있어요. **둘 다 생략할 수 있어요.**

```javascript
const origin = new Error("연결 끊김");
const err = new Error("저장 실패", {
  cause: origin,
});

console.log(err.message); // 저장 실패
console.log(err.cause === origin);
// true
```

| **프로퍼티** | **담긴 것** | **값이 정해지는 방법** |
| --- | --- | --- |
| **`name`** | 오류의 종류 | 클래스마다 정해져 있음. 기본값은 `"Error"` |
| **`message`** | 사람이 읽을 설명 | 첫 번째 인수. 생략하면 빈 문자열 |
| **`cause`** | 이 오류를 일으킨 원래 오류 | 두 번째 인수인 객체의 `cause`. 생략하면 프로퍼티가 없음 |
| **`stack`** | 오류가 난 곳까지 함수를 호출한 순서 | 브라우저나 Node.js가 채움 |

`stack`은 맨 위가 오류가 난 곳이고, 아래로 갈수록 먼저 호출한 곳이에요. 앞의 영수증 코드를 `price.js`로 저장해 Chrome에서 실행하면 이렇게 나와요.

```
Error: 홍차 가격 없음
    at getPrice (price.js:6:11)
    at makeReceipt (price.js:13:17)
    at price.js:18:3
```

`price.js:6:11`은 6번째 줄의 11번째 글자라는 뜻이에요. `stack`은 표준이 아니라서 브라우저마다 형식이 달라요. 디버깅할 때 읽는 용도로만 쓰는 편이 안전해요.

JavaScript가 내는 오류는 `Error`를 상속한 클래스의 인스턴스예요.

| **종류** | **발생하는 경우** | **예** |
| --- | --- | --- |
| **`TypeError`** | 값의 타입에 맞지 않는 일을 함 | `null.theme` |
| **`ReferenceError`** | 없거나 아직 쓸 수 없는 변수를 읽음 | 선언하지 않은 `total` |
| **`SyntaxError`** | 코드나 JSON의 문법이 틀림 | `JSON.parse("{")` |
| **`RangeError`** | 허용 범위를 벗어난 값을 넘김 | `new Array(-1)` |

<br>

<a id="finally"></a>

### 4. `finally`

`finally`는 오류가 났는지와 관계없이 **마지막에 실행돼요**. `try`나 `catch`에서 `return`해도 실행되기 때문에 로딩 표시를 끄거나 연결을 닫는 정리 작업에 써요.

```javascript
let loading = false;

function load(text) {
  loading = true;
  try {
    return JSON.parse(text);
  } finally {
    loading = false;
  }
}

try {
  load("{");
} catch (e) {
  console.log(e.name); // SyntaxError
}
// 오류가 났어도 false로 돌아옴
console.log(loading); // false
```

`load`에는 `catch`가 없어요. 그래서 `finally`를 실행한 뒤에 오류가 호출한 쪽으로 전달돼요.

> ⚠️ **정리 작업만 넣기**: `finally`의 `return`은 앞의 `return`이나 오류를 덮어써요. 아래 코드는 결제에 실패했는데도 성공으로 끝나요.

```javascript
function pay() {
  try {
    throw new Error("결제 실패");
  } finally {
    return "결제 완료";
  }
}

// 전달되던 오류가 사라짐
console.log(pay()); // 결제 완료
```

<br>

<a id="catch-expected-errors"></a>

### 5. 처리할 오류만 잡기

`catch`는 `try`에서 난 **모든 오류**를 받아요. 처음에 만든 `readTheme`은 JSON이 깨졌을 때를 대비한 코드이지만, 다른 버그가 나도 `"light"`를 돌려줘서 문제를 알아채기 어려워요.

예상한 오류만 처리하고 나머지는 `throw e`로 **다시 던져요**. 오류의 종류는 `instanceof`로 확인해요(unit11 참고).

```javascript
function readTheme(text) {
  try {
    return JSON.parse(text).theme;
  } catch (e) {
    if (e instanceof SyntaxError) {
      return "light";
    }
    throw e; // 예상하지 못한 오류
  }
}

console.log(readTheme("{")); // light

try {
  // JSON.parse는 성공해서 null이 됨
  // null.theme을 읽다가 오류
  readTheme("null");
} catch (e) {
  console.log(e.name); // TypeError
}
```

`try...catch`를 모든 함수에 넣을 필요는 없어요. 다음 순서로 잡을 곳을 골라요.

| **이 함수에서** | **할 일** |
| --- | --- |
| **대신할 방법이 있음** | 잡아서 기본값을 쓰거나 다시 시도 |
| **설명을 더할 수 있음** | 새 오류를 만들어 `cause`에 원래 오류를 담고 던지기 |
| **할 수 있는 일이 없음** | `try...catch` 없이 그대로 두기 |

`try...catch`가 없으면 오류는 자동으로 호출한 쪽에 전달돼요. 끝까지 전달된 오류는 화면이나 요청을 담당하는 바깥쪽에서 한 번에 받아 안내하고 기록해요. React에서는 오류 경계가 렌더링 중에 난 오류를 받아요(fe-react unit09 참고).

<br>

<a id="custom-error"></a>

### 6. 사용자 정의 오류

`Error`를 상속하면 우리 서비스에서만 생기는 오류를 구분할 수 있어요. 필요한 정보도 프로퍼티로 담을 수 있어요.

```javascript
class InputError extends Error {
  constructor(message, field) {
    super(message);
    this.name = "InputError";
    this.field = field;
  }
}

function checkAge(age) {
  if (!Number.isInteger(age)) {
    throw new InputError(
      "나이는 정수로 입력하세요",
      "age",
    );
  }
}

try {
  checkAge("스물");
} catch (e) {
  // 다른 오류는 처리하지 않음
  if (!(e instanceof InputError)) {
    throw e;
  }
  const { field, message } = e;
  console.log(`${field}: ${message}`);
  // age: 나이는 정수로 입력하세요
}
```

받는 쪽은 `field`를 보고 어느 입력 칸에 메시지를 보여 줄지 정할 수 있어요. `message`의 글자를 비교해서 오류를 구분하면 문구를 고칠 때 깨지니, **클래스나 별도의 프로퍼티로 구분하는 편이 안전해요**.

`this.name`을 정하지 않으면 `name`은 물려받은 `"Error"`로 남아요. 로그에서 종류를 알아볼 수 있도록 직접 정해요.

<br>

<a id="error-cause"></a>

### 7. `cause`로 원인 남기기

`JSON.parse`의 오류 메시지만 보면 **무엇을 읽다가** 실패했는지 알 수 없어요. 설명을 더한 새 오류를 던지고 원래 오류는 `cause`에 담아요.

```javascript
function loadSettings(json) {
  try {
    return JSON.parse(json);
  } catch (e) {
    // e를 cause에 담아 함께 전달
    const text = "설정을 읽지 못함";
    throw new Error(text, {
      cause: e,
    });
  }
}

try {
  loadSettings("{");
} catch (e) {
  console.log(e.message);
  // 설정을 읽지 못함
  console.log(e.cause.name);
  // SyntaxError
}
```

`cause` 없이 새 오류만 던지면 원래의 `message`와 `stack`이 사라져서 원인을 찾기 어려워요. `cause`에는 `Error`가 아닌 값도 담을 수 있으니, 다른 코드가 던진 오류라면 `instanceof Error`로 확인한 뒤에 읽는 편이 안전해요.

<br>

<a id="async-callback-error"></a>

### 8. 나중에 실행되는 콜백의 오류

`try...catch`는 `try` 블록을 **실행하는 동안** 난 오류만 받아요. 아래 코드의 `catch`는 오류를 받지 못해요.

```javascript
try {
  setTimeout(() => {
    JSON.parse("{"); // 잡히지 않음
  }, 1000);
} catch (e) {
  // 실행되지 않음
}
```

1. `setTimeout`은 콜백을 예약만 하고 바로 끝나요
2. `try` 블록도 오류 없이 끝나요
3. 1초 뒤에 콜백이 실행되어 오류가 나지만, 콜백을 호출한 것은 이 `try` 블록이 아니에요

콜백에서 난 오류는 **콜백 안에서** 잡아야 해요.

```javascript
setTimeout(() => {
  try {
    JSON.parse("{");
  } catch (e) {
    console.log(e.name);
    // SyntaxError
  }
}, 1000);
```

Promise의 실패는 전달되는 방법이 달라요. `.catch()`로 받거나(unit13 참고), `await`를 붙여 `try...catch`로 받아요(unit14 참고).

<br>

<a id="swallowed-error"></a>

### 9. 오류를 숨기는 코드

오류를 숨기면 화면은 멀쩡해 보이는데 결과가 틀려요. 원인도 남지 않아서 오류가 그대로 드러날 때보다 찾기 어려워요.

| **코드** | **생기는 문제** | **고치는 방법** |
| --- | --- | --- |
| **`catch { }`** | 실패한 사실이 어디에도 남지 않음 | 처리할 수 없으면 `try...catch`를 빼기 |
| **`catch`에서 로그만 남김** | 실패한 값으로 다음 코드가 계속 실행됨 | 로그를 남기고 `throw e` |
| **모든 오류에 기본값** | 버그도 정상으로 보임 | 예상한 오류만 처리하고 다시 던지기 |
| **`finally`의 `return`** | 전달되던 오류가 사라짐 | `finally`에는 정리 작업만 두기 |

> 💡 실패해도 괜찮아서 일부러 무시할 때도 있어요. 방문 기록 전송이 실패해도 화면은 보여 줘야 하는 경우예요. 이때는 `catch` 안에 무시하는 이유를 주석으로 남겨요.

<br>

<a id="summary"></a>

### 10. 정리

| **질문** | **핵심 답변** |
| --- | --- |
| **오류가 난 함수에 `catch`가 없으면?** | 함수를 끝내고 호출한 쪽에서 `catch`를 찾음 |
| **`throw "실패"`를 피하는 이유는?** | `message`와 `stack`이 없어 원인을 찾기 어려움 |
| **`new Error()`에 꼭 넣어야 하는 값은?** | 없음. `message`와 `cause` 모두 생략할 수 있음 |
| **`finally`에서 `return`하면?** | 앞의 `return`이나 오류를 덮어씀 |
| **예상하지 못한 오류를 받으면?** | `throw e`로 다시 던짐 |
| **새 오류로 감쌀 때 할 일은?** | 원래 오류를 `cause`에 담기 |
| **`try` 안의 `setTimeout` 콜백 오류가 안 잡히는 이유는?** | `try` 블록이 끝난 뒤에 콜백이 실행됨 |
