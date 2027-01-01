## 프로토타입과 클래스

**프로토타입**(Prototype)은 객체에 없는 프로퍼티를 대신 찾아보는 다른 객체예요. JavaScript의 `class`도 프로토타입을 사용해서 메서드를 공유하고 상속해요.

<br>

<a id="prototype-chain"></a>

### 1. 프로토타입 체인

모든 객체는 프로토타입을 하나 가리키거나 `null`을 가리켜요. `Object.create(defaults)`는 `defaults`를 프로토타입으로 하는 빈 객체를 만들어요. 내 설정에 없는 것을 기본 설정에서 찾게 할 때 쓸 수 있어요.

```javascript
const defaults = {
  theme: "light",
  describe() {
    return `${this.theme} 테마`;
  },
};

const mine = Object.create(defaults);
mine.theme = "dark";

// mine에는 describe가 없어서
// 프로토타입인 defaults에서 찾음
console.log(mine.describe());
// dark 테마
```

`describe`는 `defaults`에서 찾았지만 `this`는 `mine`이라서 `dark`가 나와요. `this`는 메서드를 찾은 곳이 아니라 **점 앞의 객체**로 정해지기 때문이에요(unit10 참고).

프로토타입도 객체라서 자기 프로토타입이 있어요. 이렇게 이어진 줄을 **프로토타입 체인**(Prototype Chain)이라고 해요. `mine.toString`을 읽으면 다음 순서로 찾아요.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-javascript/unit11/prototype-chain.png" alt="mine.toString을 읽으면 mine, defaults, Object.prototype 순서로 찾고 Object.prototype에서 발견한다" width="100%">

`{ }`로 만든 객체의 프로토타입은 `Object.prototype`이고, 그다음은 `null`이에요. `null`에 닿을 때까지 찾지 못하면 결과는 `undefined`예요.

배열에서 `map`을 호출할 수 있는 것도 같은 이유예요. `[1, 2]` 자신에는 `map`이 없지만, 배열의 프로토타입인 `Array.prototype`에 있어요.

<br>

<a id="property-read-vs-write"></a>

### 2. 읽기와 쓰기의 차이

프로퍼티를 읽을 때는 체인을 따라가지만, **값을 넣을 때는 점 앞의 객체에 저장해요**. 프로토타입의 값은 바뀌지 않아요. 단, 프로토타입에 같은 이름의 setter가 있으면 저장하지 않고 setter를 실행해요.

```javascript
const defaults = { theme: "light" };
const mine = Object.create(defaults);

// mine에 없어서 defaults에서 찾음
console.log(mine.theme); // light

// mine에 theme이 새로 생김
mine.theme = "dark";
console.log(mine.theme); // dark
console.log(defaults.theme); // light
```

`mine`과 `defaults`에 모두 `theme`이 있으면 `mine`의 값을 읽어요. 이렇게 객체가 직접 가진 프로퍼티 때문에 프로토타입에 있는 같은 이름의 프로퍼티가 읽히지 않는 것을 **섀도잉**(Shadowing)이라고 해요.

> 💡 객체가 직접 가진 프로퍼티인지는 `Object.hasOwn(mine, "theme")`으로 확인해요. `in`은 프로토타입에 있는 것도 `true`예요.

<br>

<a id="constructor-and-new"></a>

### 3. 생성자 함수와 `new`

`new`를 붙여 호출해서 객체를 만드는 함수를 **생성자 함수**, 만들어진 객체를 **인스턴스**(Instance)라고 해요. `class`가 없던 때에는 이렇게 만들었어요.

```javascript
function User(name) {
  this.name = name;
}
User.prototype.greet = function () {
  return `${this.name}, 반가워요`;
};

const user = new User("모리");
console.log(user.greet());
// 모리, 반가워요
```

`new User("모리")`는 다음 순서로 실행돼요.

1. 빈 객체를 만들어요
2. 그 객체의 프로토타입을 `User.prototype`으로 정해요
3. 그 객체를 `this`로 해서 `User`를 실행해요. `this.name`에 `"모리"`가 들어가요
4. 그 객체를 돌려줘요. `User`가 다른 객체를 `return`하면 그 객체가 결과예요

이름이 비슷한 두 가지를 구분해야 해요.

| **이름** | **누가 가지나** | **하는 일** |
| --- | --- | --- |
| **`prototype` 프로퍼티** | `User` 같은 생성자 | 앞으로 만들 인스턴스의 프로토타입이 됨 |
| **객체의 프로토타입** | `user` 같은 모든 객체 | 없는 프로퍼티를 찾아볼 곳 |

`user`의 프로토타입은 `user.prototype`이 아니라 `Object.getPrototypeOf(user)`로 확인해요. 이 값이 `User.prototype`과 같은 객체예요. 개발자 도구에서는 `[[Prototype]]`으로 보여요.

<br>

<a id="class-structure"></a>

### 4. `class`가 만드는 구조

`class`로 쓰면 생성자와 메서드를 한곳에 선언할 수 있어요. 만들어지는 구조는 3절의 생성자 함수와 거의 같아요.

```javascript
class User {
  constructor(name) {
    this.name = name;
  }
  greet() {
    return `${this.name}, 반가워요`;
  }
}

const mori = new User("모리");
const coco = new User("코코");

console.log(typeof User); // function
// 둘 다 User.prototype의 greet
const { greet } = mori;
console.log(greet === coco.greet);
// true
```

`constructor`에서 `this`에 넣은 `name`은 인스턴스마다 있고, `greet`는 `User.prototype`에 하나만 있어요. **메서드는 인스턴스에 복사되지 않아요.**

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-javascript/unit11/shared-method.png" alt="mori와 coco는 name을 각자 가지고, greet 메서드는 User.prototype에 있는 하나를 함께 사용한다" width="100%">

그렇다고 `class`가 생성자 함수를 짧게 쓴 것만은 아니에요. 다음 동작이 달라요.

| **상황** | **생성자 함수** | **`class`** |
| --- | --- | --- |
| **`new` 없이 호출** | 일반 함수처럼 실행됨 | `TypeError` |
| **엄격 모드** | 파일이나 함수의 설정을 따름 | 항상 엄격 모드 |
| **선언보다 먼저 사용** | 함수 선언문이면 가능 | `ReferenceError` (unit03 참고) |

<br>

<a id="class-fields"></a>

### 5. 클래스 필드와 화살표 함수

클래스 본문에 `이름 = 값`으로 쓰는 것을 **클래스 필드**라고 해요. 필드는 `prototype`이 아니라 **인스턴스마다** 만들어져요. 필드에 화살표 함수를 넣으면 메서드를 꺼내도 `this`가 사라지지 않아요.

```javascript
class User {
  constructor(name) {
    this.name = name;
  }
  // 필드의 this는 새 인스턴스이고
  // 화살표 함수가 그 this를 사용
  greet = () => {
    return `${this.name}, 반가워요`;
  };
}

const mori = new User("모리");
const coco = new User("코코");

const { greet } = mori;
console.log(greet());
// 모리, 반가워요

// 인스턴스마다 다른 함수
console.log(greet === coco.greet);
// false
```

콜백으로 넘길 함수만 화살표 함수 필드로 만들고, 나머지는 메서드로 선언하면 함수를 불필요하게 만들지 않아요.

<br>

<a id="inheritance-and-super"></a>

### 6. 상속과 `super`

`class Admin extends User`는 `Admin.prototype`의 프로토타입을 `User.prototype`으로 정해요. 그래서 `Admin`에 없는 메서드는 `User`에서 찾아요. 같은 이름의 메서드를 다시 선언하면 `Admin`의 것이 먼저 발견되는데, 이를 **오버라이딩**(Overriding)이라고 해요.

```javascript
class User {
  constructor(name) {
    this.name = name;
  }
  greet() {
    return `${this.name}, 반가워요`;
  }
}

class Admin extends User {
  constructor(name, team) {
    super(name); // User의 생성자 실행
    this.team = team;
  }
  greet() {
    // User의 greet를 먼저 실행
    const text = super.greet();
    return `${text} (${this.team})`;
  }
}

const team = "운영팀";
const admin = new Admin("모리", team);
console.log(admin.greet());
// 모리, 반가워요 (운영팀)
```

자식의 생성자에서는 **`this`를 쓰기 전에 `super()`를 호출해야 해요**. `extends`를 쓴 클래스는 객체를 직접 만들지 않고 부모의 생성자에 맡겨요. `super()`가 끝나야 `this`가 생기므로, 먼저 `this`를 쓰면 `ReferenceError`가 나요.

자식에 `constructor`를 쓰지 않으면 받은 인수를 그대로 `super()`에 넘기는 생성자가 자동으로 만들어져요.

<br>

<a id="static-and-private"></a>

### 7. 정적 메서드와 비공개 필드

`static`을 붙인 **정적 메서드**(Static Method)는 인스턴스를 만들지 않고 **클래스 이름으로 바로 호출해요**. 인스턴스가 아직 없거나, 특정 인스턴스의 값이 필요 없는 일에 사용해요. `Array.isArray(value)`도 정적 메서드예요.

```javascript
class User {
  constructor(name) {
    this.name = name;
  }
  static isValidName(name) {
    return name.length >= 2;
  }
}

// 아직 만든 user가 없어도 호출 가능
const ok = User.isValidName("모리");
console.log(ok); // true
```

정적 메서드는 `User.prototype`이 아니라 `User`에 있어요. 그래서 `user.isValidName`처럼 인스턴스에서 읽으면 `undefined`예요. 필드에도 `static`을 붙일 수 있어요.

이름이 `#`으로 시작하는 **비공개 필드**(Private Field)는 그 클래스의 본문 안에서만 읽고 바꿀 수 있어요.

```javascript
class Wallet {
  #money = 0;

  add(amount) {
    this.#money += amount;
    return `잔액 ${this.#money}원`;
  }
}

const wallet = new Wallet();
console.log(wallet.add(500));
// 잔액 500원
```

클래스 밖에서 `wallet.#money`라고 쓰면 실행하기 전에 `SyntaxError`가 나요. `extends`로 물려받은 자식 클래스에서도 `#money`를 직접 읽을 수 없고, 부모의 메서드를 거쳐야 해요.

> ⚠️ `_money`처럼 밑줄을 붙이는 것은 "밖에서 쓰지 말자"는 약속일 뿐이에요. 밖에서도 읽고 바꿀 수 있어요.

<br>

<a id="instanceof"></a>

### 8. `instanceof`

`admin instanceof User`는 `admin`의 프로토타입 체인에 **`User.prototype`이 있는지** 확인해요. 상속받은 클래스의 인스턴스는 부모로 확인해도 `true`예요.

```javascript
class User {}
class Admin extends User {}

const admin = new Admin();
const copy = { ...admin };

console.log(admin instanceof Admin);
// true
console.log(admin instanceof User);
// true

// copy의 프로토타입은
// Object.prototype
console.log(copy instanceof User);
// false
```

전개 구문은 객체가 직접 가진 프로퍼티만 복사하고 프로토타입은 옮기지 않아요. 그래서 `copy`에서는 `User`의 메서드도 호출할 수 없어요. `JSON.parse`로 만든 객체도 마찬가지예요.

<br>

<a id="inheritance-vs-composition"></a>

### 9. 상속과 조합 고르기

**조합**(Composition)은 필요한 기능을 가진 객체를 프로퍼티로 두고 사용하는 방법이에요. 상속은 부모의 메서드를 모두 물려받고, 조합은 필요한 것만 골라서 써요.

```javascript
class Order {
  constructor(payment) {
    this.payment = payment;
  }
  checkout(price) {
    // 넘겨받은 객체의 pay를 호출
    return this.payment.pay(price);
  }
}

const card = {
  pay(price) {
    return `카드로 ${price}원 결제`;
  },
};
const transfer = {
  pay(price) {
    return `이체로 ${price}원 결제`;
  },
};

const order1 = new Order(card);
console.log(order1.checkout(4500));
// 카드로 4500원 결제
const order2 = new Order(transfer);
console.log(order2.checkout(4500));
// 이체로 4500원 결제
```

`Order`는 결제 수단의 한 종류가 아니라 결제 수단을 **사용하는 쪽**이에요. 그래서 `card`를 상속하지 않고 넘겨받아요. 결제 수단을 추가할 때도 `pay`가 있는 객체를 새로 만들면 되고, `Order`는 고치지 않아요.

| **기준** | **상속** | **조합** |
| --- | --- | --- |
| **관계** | `Admin`은 `User`의 한 종류 | `Order`는 `payment`를 사용 |
| **부모나 부품을 고치면** | 모든 자식이 영향을 받음 | `pay`의 사용법이 같으면 그대로 |
| **실행 중에 바꾸기** | 어려움 | 다른 객체를 넣으면 됨 |

자식이 부모의 메서드를 **모두 그대로 쓸 수 있을 때만** 상속하고, 일부 기능만 필요하면 조합을 선택하는 편이 안전해요.

<br>

<a id="summary"></a>

### 10. 정리

| **질문** | **핵심 답변** |
| --- | --- |
| **객체에 없는 프로퍼티는 어떻게 찾나?** | 프로토타입을 차례로 따라가고, `null`에 닿으면 `undefined` |
| **`User.prototype`은 무엇인가?** | `new User()`로 만든 인스턴스의 프로토타입이 되는 객체 |
| **`new`는 무엇을 하나?** | 객체를 만들고, 프로토타입을 정하고, `this`로 넘겨 생성자를 실행 |
| **메서드는 인스턴스마다 복사되나?** | 아니요. `prototype`에 있는 하나를 공유 |
| **`super()`를 먼저 호출하는 이유는?** | 부모의 생성자가 끝나야 `this`가 생김 |
| **`instanceof`는 무엇을 확인하나?** | 프로토타입 체인에 그 클래스의 `prototype`이 있는지 |
