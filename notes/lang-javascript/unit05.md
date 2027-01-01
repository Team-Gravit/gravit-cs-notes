## 참조와 복사

객체를 다른 변수에 담으면 객체가 하나 더 생기는 것이 아니라, 두 변수가 **같은 객체를 가리켜요**. 이 규칙을 알면 한쪽만 고쳤는데 다른 쪽도 바뀌는 버그를 막을 수 있어요.

<br>

<a id="value-vs-reference"></a>

### 1. 변수에 담기는 것

원시 값을 담은 변수에는 **값**이 들어 있고, 객체를 담은 변수에는 객체가 어디 있는지 가리키는 **참조**(Reference)가 들어 있어요. 배열과 함수도 객체라서 같은 규칙을 따라요.

```javascript
let a = 1;
let b = a;
b = 2;
console.log(a); // 1

const mine = { menu: "라떼" };
const yours = mine;
yours.menu = "모카";
console.log(mine.menu); // 모카
```

`yours = mine`은 객체가 아니라 **참조를 복사해요**. 객체는 여전히 하나라서, `yours`로 고친 내용이 `mine`에서도 보여요.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-javascript/unit05/value-or-reference.png" alt="원시 값은 a와 b가 1과 2를 따로 가지고, 객체는 mine과 yours가 같은 객체 하나를 가리킨다" width="100%">

<br>

<a id="object-comparison"></a>

### 2. 객체 비교

객체를 `===`로 비교하면 내용이 아니라 **같은 객체를 가리키는지** 확인해요. 내용이 똑같아도 따로 만든 객체라면 `false`예요.

```javascript
const first = { id: 1 };
const second = { id: 1 };
const same = first;

console.log(first === second);
// false
console.log(first === same); // true
console.log(first.id === second.id);
// true
```

같은 대상인지 알고 싶으면 `id`처럼 대상을 구분하는 프로퍼티를 비교해요. 내용까지 같은지 알고 싶으면 프로퍼티를 하나씩 비교하고, 안쪽에 객체가 있으면 그 안까지 비교해야 해요. 이것을 **깊은 비교**(Deep Equality)라고 해요.

<br>

<a id="pass-object"></a>

### 3. 함수에 객체 넘기기

함수에 객체를 넘길 때도 **참조가 복사되어** 매개변수에 담겨요. 그래서 매개변수로 객체를 고치는지, 다른 객체를 담는지에 따라 결과가 달라요.

```javascript
function change(user) {
  user.name = "코코"; // 객체를 고침
  user = { name: "보리" }; // 새 객체
}

const me = { name: "모리" };
change(me);
console.log(me.name); // 코코
```

| **함수 안에서 한 일** | **바깥의 `me`** |
| --- | --- |
| **`user.name = "코코"`** | 같은 객체를 고쳤으니 함께 바뀜 |
| **`user = { … }`** | 매개변수에 다른 객체를 담았을 뿐, 그대로 |

> 💡 면접에서 "JavaScript는 객체를 참조에 의해 전달하나요?"라고 묻기도 해요. 참조에 의한 전달이라면 `user = { … }`로 `me`까지 바뀌어야 해요. JavaScript는 항상 값을 복사해서 넘기는 **값에 의한 전달**(Pass by Value)이고, 객체일 때는 복사되는 값이 참조예요.

<br>

<a id="shallow-copy"></a>

### 4. 얕은 복사

객체를 새로 만들려면 전개 구문 `...`을 써요. 객체는 `{ ...order }`, 배열은 `[...list]`로 복사해요. 이렇게 하면 **가장 바깥 한 겹만** 새로 만들어지는데, 이것을 **얕은 복사**(Shallow Copy)라고 해요.

```javascript
const order = {
  menu: "라떼",
  options: { shot: 1 },
};
const copy = { ...order };

copy.menu = "모카";
copy.options.shot = 2;

console.log(order.menu); // 라떼
console.log(order.options.shot); // 2
```

`menu`는 따로 바뀌었지만 `options`는 원본까지 바뀌었어요. `options`에 담긴 것은 참조이고, 전개 구문은 그 **참조를 복사했기** 때문이에요.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-javascript/unit05/shallow-copy.png" alt="얕은 복사 뒤 order와 copy는 menu를 각자 가지지만 options는 같은 객체를 함께 사용한다" width="100%">

`Object.assign`과 배열의 `slice`도 얕은 복사예요.

<br>

<a id="deep-copy"></a>

### 5. 깊은 복사

안쪽 객체까지 모두 새로 만드는 것을 **깊은 복사**(Deep Copy)라고 해요. 브라우저와 Node.js가 제공하는 `structuredClone`을 써요.

```javascript
const order = {
  options: { shot: 1 },
};
const copy = structuredClone(order);

copy.options.shot = 2;
console.log(order.options.shot); // 1
```

오래된 코드에서는 JSON 문자열로 바꿨다가 다시 객체로 만드는 방법을 볼 수 있어요. JSON으로 나타낼 수 없는 값은 바뀌거나 사라져요.

| **값** | **`structuredClone`** | **`JSON`으로 복사** |
| --- | --- | --- |
| **`Date`** | `Date`로 복사 | 문자열로 바뀜 |
| **`undefined`** | 그대로 복사 | 프로퍼티가 사라짐 |
| **`Map`, `Set`** | 그대로 복사 | 빈 객체로 바뀜 |
| **함수** | 오류 | 프로퍼티가 사라짐 |

> ⚠️ `structuredClone`으로 클래스로 만든 객체를 복사하면 메서드를 쓸 수 없는 일반 객체가 돼요. 데이터만 담긴 객체에 쓰는 편이 안전해요.

<br>

<a id="object-freeze"></a>

### 6. `Object.freeze`로 막기

`const`는 변수에 다른 값을 담는 것만 막아요(unit03 참고). 객체의 내용을 바꾸지 못하게 하려면 `Object.freeze`를 써요.

```javascript
const config = Object.freeze({
  lang: "ko",
  theme: { dark: false },
});

try {
  config.lang = "en";
} catch (e) {
  console.log(e.name); // TypeError
}

config.theme.dark = true;
console.log(config.theme.dark);
// true
```

`freeze`도 **가장 바깥 한 겹만** 막아요. 안쪽의 `theme`은 여전히 바꿀 수 있어요.

> ⚠️ **오류 없이 무시될 수도 있어요**: 모듈과 클래스에서는 `TypeError`가 나지만, 엄격 모드가 아닌 오래된 스크립트에서는 아무 일도 일어나지 않은 것처럼 지나가요.

<br>

<a id="immutable-update"></a>

### 7. 원본을 바꾸지 않고 고치기

만든 뒤에 값이 바뀌지 않는 성질을 **불변성**(Immutability)이라고 해요. 불변성을 지키며 객체를 고치려면 원본은 그대로 두고, **바꿀 값을 담고 있는 객체들만** 새로 만들어요. `order.options.shot`을 바꾼다면 `order`와 `options`를 새로 만들고, 나머지 값은 원본의 것을 그대로 넣어요.

```javascript
const order = {
  menu: "라떼",
  options: { shot: 1, ice: true },
};

const next = {
  ...order,
  options: {
    ...order.options,
    shot: 2,
  },
};

console.log(order.options.shot); // 1
console.log(next.options.shot); // 2
```

배열도 새 배열을 만들어요.

| **하려는 일** | **원본을 바꿈** | **새 배열을 만듦** |
| --- | --- | --- |
| **추가** | `list.push(x)` | `[...list, x]` |
| **삭제** | `list.splice(i, 1)` | `list.filter(…)` |
| **수정** | `list[i] = x` | `list.map(…)` |

모두 깊은 복사하면 바뀌지 않은 부분까지 새로 만들어요. 필요한 곳만 새로 만들면 나머지는 그대로 함께 써도 되고, `===`만으로 **어디가 바뀌었는지** 알 수 있어요. React가 상태의 변경을 확인할 때 이 방법을 써요(fe-react unit03 참고).

<br>

<a id="summary"></a>

### 8. 정리

| **질문** | **핵심 답변** |
| --- | --- |
| **객체를 다른 변수에 담으면?** | 참조가 복사되어 같은 객체를 가리킴 |
| **내용이 같은 두 객체를 `===`로 비교하면?** | 따로 만든 객체라면 `false` |
| **함수에 넘긴 객체가 바뀌는 때는?** | 내용을 고칠 때. 매개변수에 새 객체를 담으면 그대로 |
| **전개 구문으로 복사할 때의 한계는?** | 가장 바깥 한 겹만 복사. 안쪽 객체는 함께 사용 |
| **안쪽까지 복사하려면?** | `structuredClone` 사용. 함수가 있으면 오류 |
| **`const`와 `Object.freeze`의 차이는?** | `const`는 변수를, `freeze`는 객체의 바깥 한 겹을 막음 |
