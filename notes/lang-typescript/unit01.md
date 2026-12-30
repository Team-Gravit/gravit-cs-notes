## 구조적 타이핑

TypeScript의 타입 시스템은 이름이 아니라 **구조(모양)**로 타입의 호환 여부를 판단하는 **구조적 타이핑(Structural Typing)**을 따른다. "왜 이 값이 저 타입에 대입되는가(또는 안 되는가)"를 설명하려면 호환성 규칙과 초과 프로퍼티 검사(Excess Property Check)의 동작 원리를 정확히 알아야 한다.

<br>

### 1. 명목적 타이핑 vs 구조적 타이핑

Java·C#·Swift처럼 **선언된 이름(명목, Nominal)**으로 타입을 구분하는 언어에서는 두 클래스의 필드가 완전히 같아도 서로 다른 타입이다. 반면 TypeScript는 JavaScript의 **덕 타이핑(Duck Typing)** 관행을 정적으로 옮긴 언어라서, "필요한 프로퍼티를 모두 갖고 있으면 그 타입"으로 취급한다.

```typescript
interface Point {
  x: number;
  y: number;
}

class Vector {
  constructor(public x: number, public y: number) {}
}

const p: Point = new Vector(1, 2); // OK — Point가 요구하는 x, y를 모두 가짐
const q: Point = { x: 1, y: 2 };    // OK — 이름 없는 객체 리터럴도 구조만 맞으면 됨
```

| **항목**          | **명목적 타이핑 (Java 등)**          | **구조적 타이핑 (TypeScript)**              |
| ----------------- | ------------------------------------ | ------------------------------------------- |
| **호환 판단 기준** | 선언 이름·상속 관계                  | **프로퍼티 이름과 타입의 집합**             |
| **같은 모양 다른 이름** | 서로 **다른** 타입                | 서로 **같은** 타입으로 취급                 |
| **장점**          | 의도치 않은 혼용 차단                | 유연한 조합, 기존 JS 코드와 자연스럽게 결합 |
| **단점**          | 어댑터·보일러플레이트 증가           | `UserId`와 `OrderId`처럼 의미가 다른 값이 섞일 수 있음 |

> 💡 면접에서 "TypeScript는 왜 구조적 타이핑을 택했는가"를 묻는다면, TypeScript가 **기존 JavaScript 코드베이스에 점진적으로 타입을 입히는 것**을 목표로 설계됐다는 점을 짚어야 한다. 명목적 타이핑이었다면 이미 존재하는 수많은 객체 리터럴에 일일이 타입 이름을 붙여야 했을 것이다.

<br>

### 1-1. 실무에서 얻는 이점

구조만 맞으면 되므로, 함수는 **자신이 실제로 쓰는 프로퍼티만** 요구하는 최소 타입에 의존할 수 있다. 구체 클래스를 import하지 않아도 되어 모듈 사이 결합이 줄고, 테스트에서는 필요한 멤버만 가진 객체를 목(mock)으로 넘길 수 있다.

```typescript
interface Mailer {
  send(to: string, body: string): void;
}

class SmtpMailer { // Mailer를 import하지도, implements하지도 않음
  send(to: string, body: string) { /* SMTP 전송 */ }
  close() {}
}

function notify(mailer: Mailer, user: string) {
  mailer.send(user, "가입을 환영합니다");
}

notify(new SmtpMailer(), "a@b.c");                // OK — 구조가 맞음
const sent: string[] = [];
notify({ send: (to) => sent.push(to) }, "a@b.c"); // OK — close() 없이 필요한 멤버만 가진 목
```

**`implements`는 왜 쓰는가**: 위처럼 안 써도 호환은 된다. `class SmtpMailer implements Mailer`는 새 타입을 만드는 것이 아니라, 클래스가 인터페이스를 만족하는지 **클래스 선언 자리에서 검사**하라는 의도 표시다. 인터페이스에 멤버가 추가되거나 시그니처가 바뀌면 `implements`가 있을 때는 클래스에서 바로 오류가 나고, 없을 때는 그 클래스를 `Mailer` 자리에 넘기는 먼 호출부에서야 오류가 난다. 단, `implements`는 클래스 본문의 타입 추론을 바꾸지 않는다. 메서드 매개변수 타입이 인터페이스에서 자동으로 채워지지 않는다.

<br>

### 2. 타입 호환성 규칙

### 2-1. 객체 타입 — 부분 집합이면 대입 가능

타입 `S`를 타입 `T`에 대입하려면, **T가 요구하는 모든 프로퍼티를 S가 호환되는 타입으로 갖고 있어야** 한다. S가 프로퍼티를 더 갖는 것은 문제가 되지 않는다. 즉 "더 구체적인(정보가 많은) 타입"이 "덜 구체적인 타입"에 대입된다. 이 규칙은 프로퍼티 단위로 **재귀적으로** 적용되어 중첩 객체도 같은 방식으로 비교된다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-typescript/unit01/assign-direction.png" width="100%">

그림에서 검은 화살표 방향(많은 쪽 → 적은 쪽)만 허용되고, 빨간 점선처럼 거꾸로 가면 없는 프로퍼티 때문에 오류가 난다.

```typescript
interface Named { name: string }
interface Person { name: string; age: number }

const person: Person = { name: "김철수", age: 30 };
const named: Named = person; // OK — age가 남아도 무방

const back: Person = named;  // 오류 — Named에는 age가 없음
```

<br>

### 2-2. 함수 타입 — 매개변수와 반환값의 방향이 다르다

함수 타입의 호환성은 **반환값은 공변(covariant)**, **매개변수는 반공변(contravariant)**으로 검사된다. 단 `strictFunctionTypes`(`strict`에 포함, strict 모드에서 기본 켜짐)에서도 **메서드 표기는 예외**다.

| **대상**                          | **검사 방식**   | **이유**                                         |
| --------------------------------- | --------------- | ------------------------------------------------ |
| **매개변수 개수**                 | 적은 쪽이 허용  | JS에서 남는 인수는 무시되므로. `arr.forEach((x) => ...)`가 `(value, index, array)` 자리에 들어가는 이유 |
| **매개변수 타입 (함수 타입 표기 `(x: T) => void`)** | **반공변** | 더 넓은 타입을 받는 함수가 안전함 |
| **매개변수 타입 (메서드 표기 `m(x: T): void`)**     | **양변(bivariant)** | 아래 참고 |
| **반환 타입**                     | 공변            | 더 구체적인 값을 돌려주는 함수가 안전함          |

```typescript
type Handler = (e: MouseEvent) => void;

const onEvent = (e: Event) => console.log(e.type);
const h1: Handler = onEvent;         // OK — 더 넓은 매개변수(Event)를 받는 함수는 안전함

const onClick = (e: MouseEvent) => console.log(e.clientX);
const h2: (e: Event) => void = onClick; // 오류 — Event에는 clientX가 없을 수 있음
```

메서드를 양변으로 남겨 둔 이유는 TypeScript 2.6 릴리스 노트에 적혀 있다. 메서드를 제외해야 `Array<T>` 같은 제네릭 클래스·인터페이스가 계속 대체로 공변처럼 관계 맺기 때문이다. 흔한 패턴(`Array<Dog>`를 `Array<Animal>`에 대입)을 허용하려는 **의도적 타협**이다.

> ⚠️ **흔한 오해**: "`compare(a: T): number`와 `compare: (a: T) => number`는 같은 표기"라는 생각. 실제로는 앞쪽만 양변이라서 `Comparer<Dog>`를 `Comparer<Animal>`에 대입하는 코드가 통과하고, 뒤쪽은 오류가 난다. 라이브러리 콜백 타입에서 안전성이 중요하면 **함수 타입 프로퍼티** 표기를 써야 반공변 검사를 받는다.

<br>

### 2-3. 그 밖의 호환성 규칙

| **상황**                          | **호환 여부**   | **설명**                                                      |
| --------------------------------- | --------------- | ------------------------------------------------------------- |
| **선택적 프로퍼티(`a?: T`)**      | 없어도 대입 가능 | 대상 타입의 선택적 프로퍼티는 원본에 없어도 됨                |
| **`readonly` 프로퍼티**           | 호환에 영향 없음 | 호환성 검사에서 `readonly` 여부를 보지 않아 **양방향 대입 가능** |
| **클래스의 `private`·`protected`** | **같은 선언에서 유래해야 함** | 구조가 같아도 비공개 멤버가 다른 클래스 출신이면 호환 불가 → 사실상 명목적 타이핑 |
| **`enum`**                        | 서로 다른 enum은 불호환 | 숫자 enum은 `number`와 상호 호환되지만, enum끼리는 이름으로 구분함 |
| **제네릭 타입**                   | 인자를 대입한 결과 구조로 비교 | `Box<string>`과 `Box<number>`는 `value` 프로퍼티 타입이 달라 불호환. 타입 인자를 구조 안에서 **쓰는 만큼만** 비교됨 (아래 참고) |

**`readonly`는 허점이다**: 공식 문서는 `readonly`를 "개발 중 객체를 어떻게 써야 하는지 의도를 알리는 신호"로 설명하고, 호환성은 보지 않으므로 별칭을 통해 값이 바뀔 수 있다고 밝힌다. `readonly` 타입 변수를 가변 타입에 대입해 수정할 수 있다는 뜻이다.

```typescript
interface Person { name: string; age: number }
interface ReadonlyPerson { readonly name: string; readonly age: number }

const writable: Person = { name: "김철수", age: 42 };
const readonlyView: ReadonlyPerson = writable; // OK
const alias: Person = readonlyView;            // OK — readonly를 무시하고 가변 타입으로 되돌림
alias.age++;                                   // readonlyView.age도 43이 됨
```

**타입 인자를 안 쓰면 구분되지 않는다**: 공식 문서의 예시처럼 `interface Empty<T> {}`는 `Empty<number>`와 `Empty<string>`이 서로 대입된다. 구조 안에 `T`가 나타나지 않아 비교할 내용이 같기 때문이다. `interface Box<T> { value: T }`처럼 `T`를 프로퍼티·매개변수·반환에 쓰면 `Box<string>`과 `Box<number>`는 `value`의 타입이 달라 불호환이 된다. 타입 인자로 구분하고 싶은 제네릭이라면 반드시 구조 안에서 사용해야 하고, 쓸 곳이 없으면 아래 브랜드(4-1)처럼 표식 프로퍼티를 둔다.

**같은 라이브러리의 두 버전이 설치된 경우**: `node_modules`에 두 사본이 있어도 공개 멤버만 가진 타입은 구조가 같으면 서로 호환된다. 문제는 `private`·`protected` 멤버가 있는 클래스다. 선언 출처로 구분되므로 사본이 다르면 구조가 같아도 불호환 오류가 난다. `enum`은 이름과 멤버가 같은 사본끼리는 호환되지만, 버전 사이에 멤버가 달라졌으면 오류가 날 수 있다.
<br>

### 3. 초과 프로퍼티 검사(Excess Property Check)

구조적 타이핑대로라면 프로퍼티가 더 많은 객체는 항상 대입 가능해야 한다. 그런데 **객체 리터럴을 직접 대입할 때**만은 예외적으로 "타입에 없는 프로퍼티"가 오류로 잡힌다. 이것이 초과 프로퍼티 검사다.

```typescript
interface Options {
  title: string;
  color?: string;
}

const a: Options = { title: "제목", colour: "red" }; // 오류 — 'colour'는 Options에 없음 (오타 방지)

const tmp = { title: "제목", colour: "red" };
const b: Options = tmp; // OK — 변수를 거치면 "신선한" 리터럴이 아니므로 검사하지 않음
```

객체 리터럴이 만들어지는 순간 그 타입은 **신선한(fresh) 객체 리터럴 타입**으로 표시된다. 신선한 타입을 명시된 타입에 대입할 때만 검사하고, 변수에 한 번 담기거나 함수의 반환값으로 나가면 신선함이 사라져 일반 구조적 호환성 규칙으로 돌아간다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-typescript/unit01/fresh-literal.png" width="100%">

> 💡 초과 프로퍼티 검사는 타입 안전성 규칙이라기보다 **"오타·잘못된 옵션 이름"을 잡기 위한 편의 기능**이다. 그래서 검사 대상을 "직접 작성한 리터럴"로 한정한다. 이 구분을 알고 있으면 "왜 어떤 경우엔 오류가 나고 어떤 경우엔 안 나는가"를 설명할 수 있다.

**초과 프로퍼티 검사를 우회·완화하는 방법**

| **방법**                          | **예시**                                | **적합한 상황**                              |
| --------------------------------- | --------------------------------------- | -------------------------------------------- |
| **인덱스 시그니처 추가**          | `[key: string]: unknown`                | 임의의 추가 필드를 허용해야 하는 설정 객체 (공식 문서가 권하는 방법) |
| **중간 변수 사용**                | `const tmp = {...}; const o: T = tmp;`  | 검사를 의도적으로 피할 때 (권장하지 않음)    |
| **타입 단언**                     | `{ ... } as Options`                    | 검사 무력화 — 오타도 함께 통과되므로 주의    |
| **스프레드로 조합**               | `{ ...base, extra: 1 }`                 | 결과는 신선한 리터럴이지만, 검사는 직접 쓴 `extra`에만 적용되고 `base`에서 펼쳐진 프로퍼티는 제외됨 |

> ⚠️ 모든 프로퍼티가 선택적인 타입(**약한 타입, weak type**)에는 별도 규칙이 있다. 원본과 겹치는 프로퍼티가 **하나도 없으면** 리터럴이 아니어도 오류가 발생한다. `{ title?: string; color?: string }` 타입에 `{ width: 10 }`을 담은 변수를 대입하면 실수로 판단해 거부한다.

<br>

### 4. 구조적 타이핑의 함정과 대응

### 4-1. 의미가 다른 같은 모양 — 브랜드 타입

`string` 기반의 `UserId`와 `OrderId`는 구조가 같아서 서로 섞여도 컴파일러가 잡지 못한다. `type` 별칭은 새 타입을 만드는 것이 아니라 **기존 타입에 붙인 다른 이름**일 뿐이기 때문이다. 이럴 때는 **브랜드(Brand) 타입**으로 명목적 타이핑을 흉내 낸다.

```typescript
// 안티패턴: 별칭만 다르고 구조는 동일 → 혼용 가능
type UserId = string;
type OrderId = string;
function findOrder(id: OrderId) {}
const uid: UserId = "u-1";
findOrder(uid); // 통과됨 — 버그 가능성

// 개선: 존재하지 않는 프로퍼티로 구조를 다르게 만듦
type Brand<T, B extends string> = T & { readonly __brand: B };
type SafeUserId = Brand<string, "UserId">;
type SafeOrderId = Brand<string, "OrderId">;

function findOrderSafe(id: SafeOrderId) {}
const sid = "u-1" as SafeUserId; // 단언은 더 구체적인 타입으로의 변환이라 허용됨
findOrderSafe(sid); // 오류 — __brand가 "UserId"라 "OrderId"와 불호환
```

`__brand`는 런타임에 존재하지 않는 **타입 전용 표식**이며, 값을 만들 때만 단언 또는 검증 함수를 거치게 하면 된다(런타임에는 그냥 `string`이다. 타입 소거는 unit07 참고).

<br>

### 4-2. 정보 손실과 키 순회

구조적 호환 덕분에 `Person`을 `Named`에 대입할 수 있지만, 그 뒤 `Named` 타입 변수에서는 `age`에 접근할 수 없다. 반대로 컴파일러는 값이 **선언되지 않은 프로퍼티를 더 가질 수 있다**고 가정해야 하므로 `Object.keys()`가 `keyof T`가 아닌 `string[]`을 반환한다.

| **순회 방식**               | **키 타입**         | **비고**                                         |
| --------------------------- | ------------------- | ------------------------------------------------ |
| **`Object.keys(obj)`**      | `string`            | 자기 소유의 열거 가능한 키만                     |
| **`Object.entries(obj)`**   | `string` (+ 값)     | 키·값을 한 번에 얻지만 키는 여전히 `string`      |
| **`for...in`**              | `string`            | 상속된 열거 가능 프로퍼티까지 순회               |
| **키 상수 배열 `as const`** | 리터럴 유니온       | 목록에 적은 키만 순회하므로 타입과 일치          |

세 방식 모두 키가 `string`이라서, `keyof T`로 접근하려고 `Object.keys(obj) as (keyof T)[]`처럼 **단언**하면 컴파일러의 가정을 우리가 덮어쓰는 셈이다. 구조적 타이핑에서는 객체가 타입보다 더 많은 키를 가질 수 있으므로 이 단언이 틀릴 수 있다.

```typescript
function upperAll(obj: Named) {
  for (const k of Object.keys(obj) as (keyof Named)[]) {
    console.log(obj[k].toUpperCase()); // k는 "name"뿐이라고 믿음 → string으로 추론
  }
}

const emp = { name: "김철수", age: 30 };
upperAll(emp); // 컴파일 OK, 런타임에 k가 "age"일 때 (30).toUpperCase → TypeError
```

단언 대신 읽기 전용으로 값 타입을 넓혀 읽거나, 순회할 키를 **상수 배열로 직접 명시**한다. 후자는 `Named`가 가질 수 있는 키가 아니라 실제로 처리할 키만 타입에 올린다.

```typescript
const NAMED_KEYS = ["name"] as const; // 타입: readonly ["name"]
for (const k of NAMED_KEYS) {
  console.log(named[k].toUpperCase()); // k는 "name" — 순회 대상이 목록으로 고정됨
}

(obj as Record<string, unknown>)[key]; // 타입을 포기하고 unknown으로 읽는 방법
```

<br>

### 5. 정리 — 면접·실무 체크포인트

| **질문**                                              | **핵심 답변**                                                                 |
| ----------------------------------------------------- | ----------------------------------------------------------------------------- |
| **구조적 타이핑이란? 실무 이점은?**                   | 이름이 아니라 **프로퍼티 구조**로 호환성을 판단. 필요한 멤버만 가진 목, 최소 구조에 의존해 결합 감소 |
| **어떤 방향으로 대입되는가?**                         | 프로퍼티가 **더 많은(좁은) 타입 → 더 적은(넓은) 타입**                        |
| **`implements`는 왜 쓰는가?**                         | 호환에 필수는 아니다. 클래스 쪽에서 계약 위반을 조기에 잡는 의도 표시           |
| **함수 매개변수는 왜 반대 방향인가?**                 | 매개변수는 **반공변**. 메서드 표기는 `Array<T>` 같은 패턴 때문에 양변 검사      |
| **객체 리터럴에서만 오류가 나는 이유는?**             | **초과 프로퍼티 검사**는 신선한 리터럴에만 적용되는 오타 방지 기능              |
| **같은 구조의 다른 의미를 구분하려면?**               | **브랜드 타입**으로 명목적 타이핑을 흉내 냄                                    |
| **`private` 멤버가 있으면 왜 구조가 같아도 불호환인가?** | 비공개 멤버는 **같은 선언 출처**여야 호환. 두 버전이 설치된 라이브러리도 이 경우 불호환 |
| **`readonly`·제네릭 타입 인자는 구분되는가?**         | `readonly`는 호환에 영향 없음. 타입 인자는 구조 안에서 쓸 때만 구분됨           |

- 타입 좁히기와 판별 유니온에서 구조적 타이핑이 어떻게 활용되는지는 **unit03**, 인터페이스와 타입 별칭의 확장 방식 차이는 **unit05**를 참고할 것
