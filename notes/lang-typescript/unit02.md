## 제네릭과 제약

**제네릭(Generic)**은 타입을 매개변수로 받아 "여러 타입에서 동작하되 타입 정보는 잃지 않는" 코드를 만드는 도구다. 실무 타입 설계의 핵심은 제네릭 자체보다 **`extends` 제약·`keyof`·조건부 타입**으로 타입 매개변수를 얼마나 정확하게 좁히느냐에 있다.

<br>

### 1. 제네릭이 필요한 이유

`any`를 쓰면 어떤 타입이든 받을 수 있지만 **들어간 타입과 나오는 타입의 관계**가 끊긴다. 제네릭은 그 관계를 유지한다.

```typescript
// 안티패턴: 입력 타입 정보가 사라짐
function firstAny(arr: any[]): any {
  return arr[0];
}
const a = firstAny([1, 2, 3]); // a: any → 이후 오타·잘못된 호출을 못 잡음

// 개선: 타입 매개변수 T가 입력과 출력을 연결
function first<T>(arr: T[]): T | undefined {
  return arr[0];
}
const b = first([1, 2, 3]);       // b: number | undefined (T = number로 추론)
const c = first(["a", "b"]);      // c: string | undefined
```

`T`는 호출 시점에 **인수로부터 추론**되므로 `first<number>(...)`처럼 명시할 필요가 거의 없다. 제네릭은 함수뿐 아니라 인터페이스·타입 별칭·클래스에도 적용된다(`Array<T>`, `Promise<T>`, `Map<K, V>`).

> 💡 "제네릭 대신 `any`나 `unknown`을 쓰면 안 되는 이유"는 단골 질문이다. 핵심은 **입력과 출력 사이의 타입 관계 보존**이다. `unknown`은 안전하지만 반환값을 매번 좁혀야 하고, `any`는 검사를 아예 포기한다(unit04 참고).

<br>

### 2. `extends` 제약(Constraint)

타입 매개변수에 아무 제약이 없으면 컴파일러는 `T`를 **"어떤 타입이든 될 수 있는 값"**으로 취급해 `.length` 같은 멤버 접근을 허용하지 않는다. `T extends X`는 "T는 최소한 X의 구조를 갖는다"는 약속이다.

```typescript
// 오류: T에 length가 있다는 보장이 없음
function logLength<T>(value: T) {
  console.log(value.length); // 'length' 속성이 'T' 형식에 없습니다.
}

// 개선: 구조적 제약 — length: number를 가진 타입만 허용
function logLengthSafe<T extends { length: number }>(value: T): T {
  console.log(value.length);
  return value;
}
logLengthSafe("문자열");      // OK
logLengthSafe([1, 2, 3]);     // OK
logLengthSafe(42);            // 오류 — number에는 length가 없음
```

제약은 구조적 타이핑(unit01)으로 판단되므로 `{ length: number }`만 만족하면 어떤 타입이든 통과한다. 본문 안에서 `T`는 제약 타입의 멤버만 쓸 수 있지만, 반환 타입을 `T`로 두면 호출부에서는 **원래 타입 그대로** 유지된다(`logLengthSafe("문자열")`의 반환은 `string`). 제약과 반환을 모두 `X`로 두면 제네릭의 의미가 없으므로 그냥 매개변수 타입을 `X`로 선언하면 된다.

| **선언**                           | **의미**                                                 | **사용 예**                                |
| ---------------------------------- | -------------------------------------------------------- | ------------------------------------------ |
| **`<T>`**                          | 아무 타입. 본문에서 `T`의 멤버 접근 불가                 | 컨테이너·식별 함수                         |
| **`<T extends object>`**           | 원시값 제외 — 객체·배열·함수는 통과                      | 객체를 순회·복제하는 유틸                  |
| **`<T extends string \| number>`** | 특정 유니온으로 한정                                     | 키로 쓸 수 있는 값                         |
| **`<T extends Base>`**             | `Base` 구조를 가진 타입                                  | 엔티티 공통 필드(`id`)를 다루는 리포지토리 |
| **`<T = string>`**                 | **기본값**(제약 아님). 타입 인수를 생략했거나 추론 후보가 없을 때 쓰임 | 옵션형 제네릭 인터페이스                   |

기본값은 제약이 있으면 그 제약을 만족해야 하고(`<T extends HTMLElement = HTMLDivElement>`), 기본값이 있는 타입 매개변수 뒤에는 필수 타입 매개변수를 둘 수 없다(`<T = string, U>`는 오류).

<br>

### 3. `keyof`와 인덱스 접근 타입

**`keyof T`**는 객체 타입 `T`의 **프로퍼티 이름들의 유니온**을 만든다. **`T[K]`(인덱스 접근 타입)**는 그 키에 해당하는 프로퍼티의 타입을 꺼낸다. 두 가지를 제약과 조합하면 "객체와 그 객체의 실제 키만 받는" 함수를 만들 수 있다.

```typescript
interface User {
  id: number;
  name: string;
  email: string;
}
type UserKey = keyof User; // "id" | "name" | "email"

// K는 반드시 T의 키 중 하나여야 하고, 반환 타입은 그 키의 값 타입
function getProp<T, K extends keyof T>(obj: T, key: K): T[K] {
  return obj[key];
}

const user: User = { id: 1, name: "김철수", email: "kim@example.com" };
const id = getProp(user, "id");     // number
const name = getProp(user, "name"); // string
getProp(user, "age");               // 오류 — "age"는 keyof User에 없음
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-typescript/unit02/keyof-lookup.png" width="100%">

그림에서 `K`가 왼쪽 세 키 중 하나로만 좁혀지고, 그 선택이 오른쪽 반환 타입을 정하는 흐름을 보면 된다. 마지막 줄(`"age"`)처럼 유니온 밖의 키는 호출 시점에 막힌다.

> ⚠️ `keyof`의 결과는 `string`만이 아니다. 인덱스 시그니처 `[key: string]: T`를 가진 타입에서 `keyof`는 **`string | number`**가 된다(JS에서 숫자 키는 문자열로 변환되므로). 문자열 키만 필요하면 `keyof T & string`으로 교차시켜야 한다.

<br>

### 4. 조건부 타입 기초

타입 수준에서 분기하고(4-1), 유니온에 분산되며(4-2), 부분 타입을 꺼내는(4-3) 세 가지가 기본이다.

<br>

### 4-1. `T extends U ? X : Y`

**조건부 타입(Conditional Type)**은 타입 수준의 삼항 연산자다. `T`가 `U`에 대입 가능하면 `X`, 아니면 `Y`로 평가된다. 제네릭 인수에 따라 반환 타입을 바꿔야 할 때 사용한다.

```typescript
type IsString<T> = T extends string ? "yes" : "no";

type A = IsString<"hello">; // "yes"
type B = IsString<number>;  // "no"

// 실무 예: id를 문자열로 주면 string 결과, 숫자로 주면 number 결과
type IdType<T> = T extends string ? { id: string } : { id: number };
function toEntity<T extends string | number>(id: T): IdType<T> {
  return { id } as IdType<T>;
}
```

<br>

### 4-2. 분산(Distributive) 조건부 타입

검사 대상 `T`가 **단독 타입 매개변수**이고 유니온이 들어오면, 조건부 타입은 유니온의 **각 멤버에 개별 적용**된 뒤 결과가 다시 유니온으로 합쳐진다. 내장 `Exclude`·`Extract`가 이 성질로 구현되어 있다.

```typescript
type ToArray<T> = T extends unknown ? T[] : never;
type R1 = ToArray<string | number>;   // string[] | number[]  (분산됨)

type ToArrayNonDist<T> = [T] extends [unknown] ? T[] : never;
type R2 = ToArrayNonDist<string | number>; // (string | number)[]  (분산 안 됨)

type MyExclude<T, U> = T extends U ? never : T;
type R3 = MyExclude<"a" | "b" | "c", "a">; // "b" | "c"  — never는 유니온에서 사라짐
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-typescript/unit02/distributive.png" width="100%">

> 💡 분산 조건부 타입이 `never`를 만나면 결과도 `never`가 된다(빈 유니온에 분산하면 빈 유니온). `IsNever<T> = T extends never ? true : false`에서 `IsNever<never>`가 `true`가 아니라 `never`가 되는 유명한 함정이 여기서 나오며 (`IsNever<string>`은 `false`), 튜플로 감싸 `[T] extends [never]`로 써야 의도대로 동작한다.

<br>

### 4-3. `infer` — 타입 안에서 타입 꺼내기

조건부 타입의 `extends` 절에서 **`infer R`**을 쓰면 매칭되는 위치의 타입을 변수 `R`로 잡아낼 수 있다. 내장 `ReturnType`·`Parameters`·`Awaited`가 이 방식이다(유틸리티 타입은 unit06 참고).

```typescript
type MyReturnType<T> = T extends (...args: any[]) => infer R ? R : never;

function fetchUser() {
  return { id: 1, name: "김철수" };
}
type FetchResult = MyReturnType<typeof fetchUser>; // { id: number; name: string }

type ElementOf<T> = T extends (infer E)[] ? E : T;
type E1 = ElementOf<string[]>; // string
type E2 = ElementOf<number>;   // number (배열이 아니면 그대로)
```

<br>

### 5. 제네릭 클래스·인터페이스 — 타입 매개변수를 어디에 둘까

함수 제네릭은 호출마다 `T`가 정해진다. 클래스·인터페이스 제네릭은 **인스턴스 하나가 같은 `T`를 끝까지 공유**한다. `Stack<number>`의 `push`로 넣은 값이 `pop`으로 나오므로 두 메서드가 같은 `T`여야 한다.

```typescript
class Stack<T> {
  private items: T[] = [];
  push(item: T): void { this.items.push(item); }
  pop(): T | undefined { return this.items.pop(); }
}
const s = new Stack<number>();
s.push(1);
s.push("a"); // 오류 — number만 받음

interface Entity { id: number }
interface Repository<T extends Entity> {
  findById(id: number): Promise<T | undefined>;
  save(entity: T): Promise<T>;
}
class InMemoryRepository<T extends Entity> implements Repository<T> {
  private store = new Map<number, T>();
  async findById(id: number) { return this.store.get(id); }
  async save(entity: T) { this.store.set(entity.id, entity); return entity; }
}
```

**타입 매개변수 위치 기준**

| **위치**           | **두는 기준**                                           | **예**                              |
| ------------------ | ------------------------------------------------------- | ----------------------------------- |
| **클래스·인터페이스** | 여러 멤버가 **같은 `T`를 공유**해야 할 때               | `Stack<T>`, `Repository<T>`         |
| **메서드**         | 한 호출 안에서만 입력과 출력을 이을 때. 호출마다 달라짐 | `Box<T>`의 `map<U>(fn: (v: T) => U)` |
| **두지 않음**      | 시그니처에 한 번만 등장하거나 아무것도 잇지 않을 때     | 8절 참고                            |

`Repository`의 `findById<T>(id): Promise<T>`처럼 메서드마다 `T`를 새로 두면 `T`가 반환에만 나와 호출자의 주장이 된다(6절). 엔티티 타입은 클래스에 한 번 고정하는 쪽이 안전하다. 또 `static` 멤버는 클래스의 `T`를 쓸 수 없어 필요하면 자기 타입 매개변수를 따로 둔다(클래스 제네릭은 인스턴스 쪽에만 적용되므로).

**`new T()`가 안 되는 이유와 대안**

`T`는 타입일 뿐 값이 아니다. 타입은 컴파일 후 지워지므로(타입 소거, unit07 참고) 런타임에는 `T`에 해당하는 값이 없어 `new T()`를 쓸 수 없다. 인스턴스가 필요하면 **생성할 방법을 값으로 받는다**.

```typescript
function create<T>(ctor: new () => T): T {
  return new ctor();        // ctor는 런타임에 존재하는 클래스 값
}
class Cat { meow() {} }
create(Cat).meow();          // T는 인수 Cat에서 Cat으로 추론

function build<T>(make: () => T): T {
  return make();            // 팩토리 함수 방식
}
```

| **방식**                      | **장점**                                      | **단점**                                        |
| ----------------------------- | --------------------------------------------- | ----------------------------------------------- |
| **생성자 시그니처 `new () => T`** | 클래스 이름만 넘기면 되고 `T`가 추론됨        | 생성자 매개변수 모양이 시그니처에 고정, 클래스만 가능 |
| **팩토리 함수 `() => T`**     | 인수·초기화 자유, 클래스가 아니어도 됨        | 호출부마다 생성 코드를 직접 작성                |

<br>

### 6. 응답 래퍼와 fetch 함수 설계

서버 응답 형태가 고정이고 `data`만 달라지면 **`ApiResponse<T>`**처럼 래퍼에 `T`를 둔다. 문제는 JSON을 읽어 오는 함수다.

```typescript
interface User { id: number; name: string }
interface ApiResponse<T> { data: T; error: string | null; status: number }

// 위험: T가 반환에만 등장 — 호출자가 "User라고 믿겠다"고 선언할 뿐
async function fetchJsonUnsafe<T>(url: string): Promise<T> {
  const res = await fetch(url);
  return (await res.json()) as T;
}
const user = await fetchJsonUnsafe<User>("/api/users/1"); // 컴파일러는 User로 간주
```

`fetchJsonUnsafe<User>`의 `T`는 입력과 아무것도 잇지 않는다. 호출부가 `<User>`를 적으면 컴파일러는 그대로 믿는다. 타입 단언 `as T`는 런타임 검사를 추가하지 않고 컴파일러에게 하는 약속일 뿐이기 때문이다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-typescript/unit02/as-t-runtime.png" width="100%">

그림처럼 서버가 필드를 빼먹거나 타입을 바꿔도 ②에서는 아무 오류가 없고, 문제는 ④처럼 **fetch에서 멀리 떨어진 곳에서 `TypeError`로** 드러난다. 더 나쁜 경우는 `id`가 문자열로 와도 예외 없이 잘못된 값이 저장·표시되는 것이다.

**줄이는 방법**: 반환에만 쓰이는 `T`를 두지 않고 `unknown`을 반환하는 것이 기본 대안이다. 호출자가 타입을 얻어야 한다면 한 가지 방법으로 **검증하는 파서를 인수로 넘긴다.** 그러면 `T`가 파서의 반환과 `fetchJson`의 반환 두 곳을 잇는다.

```typescript
async function fetchJson<T>(url: string, parse: (raw: unknown) => T): Promise<T> {
  const res = await fetch(url);
  return parse(await res.json());
}

function isUser(v: unknown): v is User {
  const u = v as Partial<User> | null;
  return typeof u === "object" && u !== null
    && typeof u.id === "number" && typeof u.name === "string";
}
const parseUser = (raw: unknown): User => {
  if (!isUser(raw)) throw new Error("invalid user");
  return raw;
};

const user = await fetchJson("/api/users/1", parseUser); // <User> 없이 T = User로 추론
```

타입 서술 함수(unit03 참고)로 직접 검사해도 되고, zod 같은 스키마 라이브러리의 파서를 `parse` 자리에 넘기면 스키마에서 타입이 파생된다(unit07 참고). 어느 쪽이든 **검증 실패가 fetch 지점에서 즉시 예외**로 드러난다.

<br>

### 7. 제네릭 타입 간 대입 — 변성(Variance)

`Dog`가 `Animal`의 하위 타입일 때 `Box<Dog>`를 `Box<Animal>`에 넣을 수 있는지는 **`T`가 타입 안에서 어디에 쓰이는가**로 정해진다.

| **`T`의 위치**       | **변성**            | **대입 가능한 방향**                              |
| -------------------- | ------------------- | ------------------------------------------------- |
| **출력에만** (반환·읽기) | 공변(`out`)       | `Getter<Dog>` → `Getter<Animal>`                  |
| **입력에만** (매개변수) | 반공변(`in`)      | `Setter<Animal>` → `Setter<Dog>` (반대는 오류)    |
| **입력과 출력 모두** | 불변(`in out`)      | `T`가 같을 때만                                   |

함수 타입의 매개변수가 반공변으로 검사되는 것은 `strictFunctionTypes`가 켜져 있을 때다. 그러면 `(a: Animal) => void`는 `(d: Dog) => void`에 대입되지만 반대는 오류다(unit01 참고). 하위 타입 `Dog`를 받는 함수는 `Animal` 전체를 처리하지 못하기 때문이다.

**배열은 예외로 완화되어 있다.** `Array<T>`는 `T`를 입력(`push`)과 출력(`pop`) 모두에 쓰므로 원칙대로면 불변이어야 한다. 하지만 TypeScript는 **메서드 표기의 매개변수는 반공변 검사에서 제외**한다(2.6의 의도적 타협). 그래서 `Array<Dog>`가 `Array<Animal>`에 대입된다.

```typescript
class Animal { name = "a" }
class Dog extends Animal { bark() {} }
class Cat extends Animal {}

const dogs: Dog[] = [new Dog()];
const animals: Animal[] = dogs;    // 허용 — 컴파일 통과
animals.push(new Cat());           // 허용 — 하지만 dogs[1]은 Cat
dogs[1].bark();                    // 런타임 TypeError: bark is not a function
```

편의를 얻는 대신 이런 버그를 감수하는 설계다. `T`를 읽기에만 쓰는 `ReadonlyArray<T>`는 출력에만 쓰이므로 공변이 안전하다.

> 💡 TypeScript 4.7부터 `type Getter<out T> = () => T`, `type Setter<in T> = (value: T) => void`처럼 **변성 주석(`in`/`out`)**을 직접 적을 수 있다. 실제 사용과 어긋나면(`out T`인데 `T`를 매개변수로도 씀) 컴파일 오류가 나므로, 의도를 문서화하고 실수를 잡는 용도다.

<br>

### 8. 제네릭 설계의 함정과 선택 기준

기준은 하나다. **타입 매개변수는 시그니처 안의 두 곳 이상을 연결할 때만 가치가 있다.** 한 곳에만 나오면 아무것도 잇지 않는다.

| **상황**                                   | **문제**                                                  | **개선**                                                       |
| ------------------------------------------ | --------------------------------------------------------- | -------------------------------------------------------------- |
| **한 번만 등장**                           | `<T>(x: T): void` — T가 입출력을 연결하지 않음            | 제네릭 제거, 제약 타입·`unknown`·구체 타입으로 선언            |
| **반환에만 등장**                          | `parse<T>(s: string): T` — 호출자의 단언이 됨             | `unknown` 반환, 또는 파서 인수에서 `T` 추론(6절)               |
| **제약 없이 멤버 접근**                    | `T`에 `.length` 등 접근 시 오류                           | `T extends { length: number }`처럼 **필요한 최소 구조**만 제약 |
| **제약과 반환이 같은 타입**                | `<T extends User>(u: T): User` — 제네릭 의미 상실         | 반환을 `T`로 돌려 호출부 타입 보존                             |
| **리터럴 타입을 유지하고 싶을 때**         | `["a", "b"]`가 `string[]`으로 넓혀짐                      | TypeScript 5.0+의 **`const` 타입 매개변수** `<const T>`        |
| **보조 인수가 추론에 끼어들 때**           | `colors: C[]`와 `defaultColor?: C`에서 목록에 없는 `"blue"`도 `C`의 후보가 되어 통과 | TypeScript 5.4+의 **`NoInfer<C>`**로 추론에서 제외 |

```typescript
// const 타입 매개변수: 인수를 readonly 튜플 리터럴로 추론
function tuple<const T extends readonly unknown[]>(...items: T): T {
  return items;
}
const t = tuple("a", "b"); // readonly ["a", "b"]  (const 없으면 [string, string])
```

> ⚠️ `const` 타입 매개변수는 **호출에 직접 쓴 리터럴 표현식**에만 작용한다. 미리 `const arr = ["a", "b"]`로 만든 변수를 넘기면 `string[]` 그대로다. 제약이 `string[]`처럼 가변 배열이면 `readonly` 후보가 맞지 않아 제약으로 되돌아가므로 `readonly string[]`로 써야 한다.

<br>

### 9. 정리 — 면접·실무 체크포인트

| **질문**                              | **핵심 답변**                                                                                         |
| ------------------------------------- | ----------------------------------------------------------------------------------------------------- |
| **제네릭 vs `any`, `extends` 제약**   | 제네릭은 **입력·출력 관계를 보존**하고, `extends`는 `T`가 갖출 **최소 구조를 약속**해 멤버 접근을 허용 |
| **조건부 타입·`infer`**               | `T extends U ? X : Y` 타입 분기. 유니온에 **분산**되고 `[T]`로 감싸면 차단. `infer`는 부분 타입 추출  |
| **`T`를 클래스에 둘까 메서드에 둘까** | 여러 멤버가 같은 `T`를 공유하면 클래스, 한 호출 안에서만 입출력을 이으면 메서드                       |
| **`new T()`가 안 되는 이유**          | `T`는 타입 소거로 런타임에 없다. 생성자(`new () => T`)나 팩토리 함수를 값으로 받는다                  |
| **`res.json() as T`의 위험**          | 런타임 검사 없는 단언이라 응답이 달라져도 통과, 런타임에 멀리서 터질 수 있음. `unknown` 반환이나 검증 파서 인수로 `T`를 연결한다    |
| **`Array<Dog>` → `Array<Animal>`**    | 허용된다. 메서드 매개변수는 반공변 검사에서 제외되어서이며, `push`로 인한 런타임 버그를 감수한 설계   |
| **불필요한 제네릭 판단 기준**         | 타입 매개변수가 **두 곳 이상을 연결하지 않으면** 제거                                                 |

- 조건부·매핑 타입으로 만들어진 내장 유틸리티 타입은 **unit06**, 타입 소거와 런타임 검증(zod 등)은 **unit07**, 함수 매개변수의 반공변 검사는 **unit01**을 참고할 것
