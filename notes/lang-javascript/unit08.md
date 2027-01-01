## 객체·Map·Set 선택

키로 값을 찾을 때는 객체나 `Map`을, 중복 없이 값을 모을 때는 `Set`을 써요. 키의 타입과 순서, JSON으로 바꿀 일이 있는지에 따라 알맞은 것이 달라져요.

<br>

<a id="choosing-collection"></a>

### 1. 고르는 기준

| **상황** | **알맞은 것** | **예** |
| --- | --- | --- |
| **프로퍼티 이름이 정해져 있음** | 객체 | 사용자 정보, API 응답 |
| **키를 실행 중에 자주 추가하고 삭제함** | `Map` | 접속자별 상태 |
| **문자열이 아닌 키가 필요함** | `Map` | 객체를 키로 사용 |
| **중복 없이 모으고 있는지 확인함** | `Set` | 선택한 항목의 ID |
| **객체에 딸린 정보를 따로 저장함** | `WeakMap` | 객체별 계산 결과 |

정해진 모양의 데이터라면 객체로 충분해요. `Map`은 키와 값을 계속 넣고 빼는 **저장소**가 필요할 때 골라요.

<br>

<a id="object-keys"></a>

### 2. 객체 키의 타입과 순서

객체의 키는 **문자열이나 심볼**이에요. 숫자를 키로 적어도 문자열로 바뀌어요. 순서에도 규칙이 있어서, `"3"`처럼 0 이상의 정수 모양인 키는 **작은 수부터 앞에** 오고 나머지 문자열은 추가한 순서를 따라요.

```javascript
const menus = {};
menus[20] = "라떼"; // 인기 1위
menus[3] = "모카"; // 인기 2위
menus.event = "쿠키";

console.log(Object.keys(menus));
// [ '3', '20', 'event' ]
```

서버가 인기순으로 준 목록을 ID가 키인 객체로 바꾸면 이렇게 순서가 달라져요. 순서가 중요하면 배열이나 `Map`을 사용해야 해요.

> ⚠️ 빈 객체에도 `toString`처럼 물려받은 프로퍼티가 있어요(unit11 참고). 그래서 `"toString" in {}`은 `true`예요. 직접 넣은 키인지는 `Object.hasOwn(menus, key)`로 확인해요.

<br>

<a id="map"></a>

### 3. `Map`

`Map`은 키와 값의 짝을 저장해요. 키의 타입을 바꾸지 않고, 항상 **추가한 순서**를 지켜요.

```javascript
const visits = new Map();
visits.set("모리", 3);
visits.set("코코", 1);

console.log(visits.get("모리")); // 3
console.log(visits.has("보리"));
// false
console.log(visits.size); // 2
```

| **비교** | **객체** | **`Map`** |
| --- | --- | --- |
| **키의 타입** | 문자열, 심볼 | 모든 값 |
| **순서** | 정수 모양의 키가 먼저 | 추가한 순서 |
| **개수** | `Object.keys(obj).length` | `map.size` |
| **`for...of`** | 바로 쓸 수 없음 | `[키, 값]`을 차례로 꺼냄 |
| **JSON 변환** | 가능 | 직접 바꿔야 함 |

> ⚠️ **값은 `set`으로 넣어야 해요**: `visits["모리"] = 3`으로 적어도 오류는 나지 않지만 `Map`의 데이터가 아니라 객체의 프로퍼티로 저장돼요. `get`과 `has`로 찾을 수 없고 `size`도 늘지 않아요.

<br>

<a id="object-as-key"></a>

### 4. 객체를 키로 쓸 때

일반 객체를 다른 객체의 키로 쓰면 `"[object Object]"`라는 문자열로 바뀌어요. 서로 다른 객체도 **같은 키**가 되어 값이 덮어써져요.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-javascript/unit08/object-key.png" alt="객체에서는 id가 1인 객체와 2인 객체가 모두 [object Object] 키로 겹치고, Map에서는 각각 다른 키가 된다" width="100%">

`Map`은 객체를 그대로 키로 써요. 이때 내용이 아니라 **같은 객체인지**로 키를 찾아요(unit05 참고).

```javascript
const user = { id: 1 };
const status = new Map();
status.set(user, "접속 중");

console.log(status.get(user));
// 접속 중
console.log(status.get({ id: 1 }));
// undefined
```

`{ id: 1 }`을 새로 만들면 내용이 같아도 다른 객체라 찾지 못해요. 서버에서 데이터를 다시 받을 때마다 객체가 새로 만들어진다면, 객체 대신 `user.id`를 키로 쓰는 편이 안전해요.

<br>

<a id="set"></a>

### 5. `Set`으로 중복 없애기

`Set`은 같은 값을 한 번만 저장해요. 배열을 넣었다가 다시 펼치면 중복이 사라져요.

```javascript
const tags = ["할인", "신상", "할인"];
const unique = [...new Set(tags)];
console.log(unique);
// [ '할인', '신상' ]
```

값이 있는지 자주 확인할 때도 알맞아요. 배열의 `includes`는 앞에서부터 하나씩 비교하지만, `Set`의 `has`는 평균적으로 대부분의 값을 비교하지 않고 찾아요(data-structure unit09 참고).

`Set`도 객체는 **같은 객체인지**로 비교해요. 내용이 같은 객체의 중복을 없애려면 `Map`에 ID를 키로 넣어요.

```javascript
const users = [
  { id: 1, name: "모리" },
  { id: 1, name: "모리" },
  { id: 2, name: "코코" },
];
console.log(new Set(users).size);
// 3

const byId = new Map(
  users.map((u) => [u.id, u]),
);
console.log(byId.size); // 2
```

ID가 같으면 나중에 넣은 객체가 남아요. 다시 배열이 필요하면 `[...byId.values()]`로 바꿔요.

> 💡 `Map`의 키와 `Set`의 값은 `===`와 거의 같은 방식으로 비교해요. 다만 `NaN`끼리는 같다고 봐요.

<br>

<a id="json-conversion"></a>

### 6. JSON으로 바꾸기

`Map`과 `Set`을 `JSON.stringify`에 바로 넣으면 내용이 빠진 `{}`가 돼요. 서버에 보내거나 `localStorage`에 저장하기 전에 **객체나 배열로 바꿔야 해요**.

```javascript
const visits = new Map();
visits.set("모리", 3);

console.log(JSON.stringify(visits));
// {}

const data = Object.fromEntries(
  visits,
);
console.log(JSON.stringify(data));
// {"모리":3}
```

반대로 객체는 `new Map(Object.entries(obj))`로 바꿔요. `Set`은 `[...set]`으로 배열을 만들어요.

> ⚠️ 객체로 바꾸면 키가 다시 문자열이 돼요. 숫자 `1`이 키였다면 `"1"`이 되고, 객체가 키였다면 `"[object Object]"`로 겹쳐요.

<br>

<a id="weakmap"></a>

### 7. `WeakMap`이 필요한 때

`Map`에 객체를 키로 넣으면, 그 객체를 다른 곳에서 더 쓰지 않아도 `Map`이 남아 있는 동안에는 **`Map`이 계속 참조해서** 메모리에서 회수되지 않아요. `WeakMap`은 키로 쓴 객체의 회수를 막지 않아요.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-javascript/unit08/weakmap.png" alt="키 객체를 다른 곳에서 쓰지 않을 때 Map에는 객체가 남아 있고 WeakMap에서는 회수될 수 있다" width="100%">

```javascript
const cache = new WeakMap();

function getTotal(order) {
  if (!cache.has(order)) {
    const total = order.price + 3000;
    cache.set(order, total);
  }
  return cache.get(order);
}

const order = { price: 4500 };
console.log(getTotal(order)); // 7500
```

`order`를 더 쓰지 않으면 계산해 둔 결과도 함께 회수될 수 있어요. 언제 회수될지는 정해져 있지 않아서, `WeakMap`에는 `size`가 없고 전체 키를 볼 수도 없어요. 키에는 문자열이나 숫자를 쓸 수 없어요.

그래서 목록을 보여 주거나 개수를 세야 하면 `Map`을 쓰고, 필요 없는 항목을 직접 지워요(be-nodejs unit09 참고).

<br>

<a id="summary"></a>

### 8. 정리

| **질문** | **핵심 답변** |
| --- | --- |
| **객체의 키로 숫자 `1`을 쓰면?** | 문자열 `"1"`로 바뀜 |
| **객체 키의 순서는?** | 정수 모양의 키가 작은 수부터, 나머지는 추가한 순서 |
| **`Map`이 객체보다 알맞은 때는?** | 키를 자주 추가하고 삭제하거나, 문자열이 아닌 키가 필요할 때 |
| **내용이 같은 객체를 `Set`에 넣으면?** | 따로 만든 객체라면 모두 저장됨 |
| **`Map`을 `JSON.stringify`에 넣으면?** | `{}`. `Object.fromEntries`로 먼저 바꿔야 함 |
| **`WeakMap`을 쓰는 이유는?** | 키로 쓴 객체가 메모리에서 회수되는 것을 막지 않으려고 |
