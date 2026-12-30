## 유틸리티 타입과 매핑 타입

**유틸리티 타입(Utility Type)**은 기존 타입을 변형해 새 타입을 만드는 내장 제네릭 타입이다. 대부분 **매핑 타입(Mapped Type)**과 조건부 타입으로 만들어져 있다. 이름을 외우기보다 "어떻게 만들어졌는가"를 알아야 팀 도메인에 맞는 변환을 직접 작성할 수 있다.

<br>

### 1. 타입을 복제하지 않고 파생한다

DTO·응답·수정 요청 타입을 손으로 복사해 두면 원본이 바뀔 때 동기화가 빠진다. 원본 하나에서 **파생**하면 필드 추가·변경이 자동으로 따라온다.

```typescript
interface User { id: number; name: string; email: string; password: string }

// 복제: User에 필드를 추가해도 아래 둘은 그대로 → 조용히 어긋남
interface CreateUserDto { name: string; email: string; password: string }
interface UserResponse { id: number; name: string; email: string }

// 파생: 원본이 바뀌면 같이 바뀜
type CreateUserDto2 = Omit<User, "id">;
type UserResponse2 = Omit<User, "password">;
type UserPatch = Partial<Pick<User, "name" | "email">>;
```

| **원하는 것**                       | **도구**                                |
| ----------------------------------- | --------------------------------------- |
| **일부 필드만 선택·제외**           | `Pick` / `Omit`                         |
| **선택적·필수·읽기 전용 전환**      | `Partial` / `Required` / `Readonly`     |
| **키 집합 → 객체 (빠짐없이 강제)**  | `Record<Union, V>`                      |
| **유니온에서 멤버 거르기**          | `Exclude` / `Extract` / `NonNullable`   |
| **함수·Promise에서 타입 꺼내기**    | `ReturnType` / `Parameters` / `Awaited` |
| **키 이름 변환·값 기준 필터링**     | 매핑 타입 + `as` + 템플릿 리터럴        |
| **깊은(중첩) 변환**                 | 내장 없음 — 재귀 매핑 타입을 직접 작성  |

<br>

### 2. 매핑 타입의 원리

매핑 타입은 **키 집합을 순회하며 키마다 프로퍼티를 하나씩 만드는** 문법이다. `for...in`을 타입 수준으로 옮긴 것이다.

```typescript
type Flags<K extends string> = { [P in K]: boolean };
type FeatureFlags = Flags<"darkMode" | "beta">;   // { darkMode: boolean; beta: boolean }
type Copy<T> = { [P in keyof T]: T[P] };          // 기존 객체의 키 순회: keyof T + T[P] (unit02 참고)
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-typescript/unit06/mapped-type-iteration.png" width="100%">

**제어자(modifier) 조작** — 매핑 중 `readonly`와 `?`를 붙이거나(`+`, 생략하면 `+`) 떼어낼(`-`) 수 있다.

```typescript
type Mutable<T> = { -readonly [P in keyof T]: T[P] };   // readonly 제거
type Concrete<T> = { [P in keyof T]-?: T[P] };            // ? 제거 → Required와 동일
```

> 💡 `[P in keyof T]`처럼 **`keyof T`를 그대로 순회하는 매핑 타입을 동형(homomorphic) 매핑 타입**이라 한다. 동형 매핑은 원본의 `readonly`·`?`를 **자동으로 물려받고**, `T`가 배열·튜플이면 결과도 배열·튜플이 되며, 원시 타입은 그대로 통과시킨다. `[P in "a" | "b"]`처럼 임의의 유니온을 순회하면 물려받을 원본이 없다. 단 `Pick`처럼 `K extends keyof T`인 `K`를 순회하면 `readonly`·`?`를 물려받는다. 내장 `Partial`·`Readonly`·`Pick`이 이 성질에 의존한다.

<br>

### 3. 객체 변형 유틸리티 — Partial·Required·Readonly·Pick·Omit

| **타입**          | **동작**                           | **구현 (핵심)**                                        |
| ----------------- | ---------------------------------- | ------------------------------------------------------ |
| **`Partial<T>`**  | 모든 프로퍼티를 **선택적**으로     | `{ [P in keyof T]?: T[P] }`                            |
| **`Required<T>`** | 모든 프로퍼티를 **필수**로         | `{ [P in keyof T]-?: T[P] }`                           |
| **`Readonly<T>`** | 모든 프로퍼티를 **읽기 전용**으로  | `{ readonly [P in keyof T]: T[P] }`                    |
| **`Pick<T, K>`**  | `K`에 해당하는 프로퍼티만 **선택** | `{ [P in K]: T[P] }` (`K extends keyof T`)             |
| **`Omit<T, K>`**  | `K`에 해당하는 프로퍼티를 **제외** | `Pick<T, Exclude<keyof T, K>>` (`K extends keyof any`) |

```typescript
type UserUpdate = Partial<Omit<User, "id">>;   // 수정 요청: id 제외, 나머지 선택적
```

> ⚠️ `Pick`의 `K`는 `keyof T`로 제약되어 없는 키를 넘기면 오류지만, **`Omit`의 `K`는 `keyof any`(`string | number | symbol`)로 느슨하다.** `Omit<User, "pasword">`는 조용히 통과해 `password`가 응답에 남는다. 엄격하게 하려면 `type StrictOmit<T, K extends keyof T> = Omit<T, K>`를 쓴다.

**`Partial`의 함정** — `Partial<T>`는 "프로퍼티가 없어도 됨"일 뿐, `undefined`를 명시적으로 넣는 것도 허용한다(`exactOptionalPropertyTypes`가 꺼져 있을 때). `{ ...entity, ...patch }`에서 `patch.name = undefined`이면 기존 값이 `undefined`로 **덮어써진다**.

<br>

### 4. 유니온 유틸리티 — Record·Exclude·Extract·NonNullable

| **타입**             | **동작**                                      | **구현**                                         |
| -------------------- | --------------------------------------------- | ------------------------------------------------ |
| **`Record<K, V>`**   | 키 `K` 전부에 값 `V`를 가진 객체              | 매핑 타입 `{ [P in K]: V }`                      |
| **`Exclude<T, U>`**  | 유니온 `T`에서 `U`에 대입 가능한 멤버 **제거**| 조건부 타입 `T extends U ? never : T`            |
| **`Extract<T, U>`**  | 유니온 `T`에서 `U`에 대입 가능한 멤버만 **추출**| 조건부 타입 `T extends U ? T : never`          |
| **`NonNullable<T>`** | `null`·`undefined` 제거                       | 교차 타입 `T & {}` (4.8+, 이전에는 조건부 타입)  |

```typescript
type Status = "idle" | "loading" | "done" | "error";

// Record로 "모든 상태에 대해 빠짐없이" 매핑 강제 — 키가 빠지면 컴파일 오류
const statusLabel: Record<Status, string> = {
  idle: "대기", loading: "로딩 중", done: "완료", error: "오류",
};
```

**`Exclude`가 유니온의 멤버마다 적용되는 이유** — 검사 대상 `T`가 다른 타입으로 감싸이지 않은 **타입 매개변수 그대로**이고, 거기에 유니온이 들어오면 조건부 타입이 멤버마다 따로 평가되어 `never`가 된 멤버가 사라진다(분배 조건부 타입, unit02 참고).

> 💡 `Omit`은 `keyof T`를 먼저 계산하므로 `T`의 유니온을 분배하지 않는다. `Omit<A | B, K>`는 `A`와 `B`의 **공통 키만** 남긴 뒤 제외해서 유니온 구조가 사라진다. 멤버마다 적용하려면 `T extends unknown ? Omit<T, K> : never`처럼 분배 래퍼를 직접 만든다.

<br>

### 5. 함수·Promise에서 타입 꺼내기 — ReturnType·Parameters·Awaited

세 타입은 **조건부 타입의 `infer`**로 만든다. `extends` 뒤의 패턴에 맞으면 `infer` 자리의 타입을 변수에 담아 돌려주고, 안 맞으면 else 분기로 간다(`infer` 기본은 unit02 참고). 원리를 보이려고 줄인 버전이다.

```typescript
type GetReturn<F> = F extends (...args: never[]) => infer R ? R : never;   // ReturnType의 원리
type GetParams<F> = F extends (...args: infer P) => any ? P : never;       // Parameters의 원리
type Unwrap<T> = T extends Promise<infer U> ? Unwrap<U> : T;               // Awaited의 원리 (재귀)

type R = GetReturn<(a: boolean, b: boolean) => boolean[]>;   // boolean[]
type P = GetParams<(a: string, b: number) => void>;          // [a: string, b: number]
type S = Unwrap<Promise<Promise<string>>>;                   // string
```

`Awaited`(4.5+)는 `await`와 `.then()`이 `Promise`를 재귀적으로 벗기는 동작을 모델링한 타입이라 유니온도 다룬다(`Awaited<boolean | Promise<number>>`는 `boolean | number`).

**오버로드 함수에 적용하면** `infer`는 **마지막 시그니처**에서만 추론한다. 인자 타입 목록으로 오버로드를 골라 주지 않는다.

```typescript
declare function parse(x: string): number;
declare function parse(x: number): string;
type Parsed = ReturnType<typeof parse>;   // string (마지막 시그니처)

async function fetchUser(id: number) { return { id, name: "김철수" }; }
type FetchedUser = Awaited<ReturnType<typeof fetchUser>>;   // { id: number; name: string }
```

**반환 타입을 선언할까, 추출할까**

| **상황**                              | **선택**                    | **이유**                                                  |
| ------------------------------------- | --------------------------- | --------------------------------------------------------- |
| **구현 결과를 다른 곳에서 재사용**    | `ReturnType`·`Awaited` 추출 | 구현이 바뀌면 파생 타입이 자동으로 따라옴                 |
| **모듈 밖으로 공개하는 API 함수**     | 반환 타입을 직접 선언       | 구현 실수가 계약을 조용히 바꾸지 못하고, 시그니처가 읽힘  |
| **오버로드 함수**                     | 추출 대신 타입을 따로 정의  | 마지막 시그니처만 잡혀 의도와 다른 타입이 나올 수 있음    |

추출한 타입은 구현을 고치면 계약도 함께 바뀐다. 호출부에서 오류가 터져도 원인이 구현 수정이라는 사실은 오류 위치에 드러나지 않는다.

<br>

### 6. 키 재지정(Key Remapping) — `as` 절

TypeScript 4.1부터 매핑 타입의 키 부분에 **`as` 절**을 붙여 키 이름을 바꾸거나 일부 키를 걸러낼 수 있다.

**키 이름 변환** — **템플릿 리터럴 타입**과 결합하면 `getName`·`onClick` 같은 규칙적인 이름을 만든다.

```typescript
type Getters<T> = {
  [P in keyof T as `get${Capitalize<string & P>}`]: () => T[P];
};
interface Person { name: string; age: number }
type PersonGetters = Getters<Person>;   // { getName: () => string; getAge: () => number }
```

`string & P`는 `keyof T`에 섞일 수 있는 `number`·`symbol` 키를 떼고 문자열 키만 템플릿에 넣기 위한 교차다. `Capitalize`·`Uncapitalize`·`Uppercase`·`Lowercase`는 문자열 변환용 내장 타입이다.

**키 필터링** — `as`가 `never`를 내놓으면 그 키는 결과에서 제거된다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-typescript/unit06/key-filter-as.png" width="100%">

```typescript
type MethodsOnly<T> = {
  [P in keyof T as T[P] extends Function ? P : never]: T[P];   // 값이 함수인 키만 유지
};
type RemoveKind<T> = {
  [P in keyof T as Exclude<P, "kind">]: T[P];                  // Omit의 매핑 타입 버전
};

interface Circle { kind: "circle"; radius: number; area(): number }
type CircleMethods = MethodsOnly<Circle>;   // { area(): number }
type CircleData = RemoveKind<Circle>;       // { radius: number; area(): number }
```

> ⚠️ 원본의 `readonly`·`?`가 결과에 중요하면 `-readonly`·`-?`·`+?`로 **명시**한다. 명시한 제어자는 항상 적용된다.

<br>

### 7. 내장으로 안 되면 직접 만든다

요구가 내장 하나로 안 풀리면 **내장 도구를 조합**하는 것부터 시작한다. 예를 들어 "특정 키만 선택적으로" 만들려면 ① 그 키를 `Pick`으로 떼어 `Partial`로 만들고, ② 나머지를 `Omit`으로 남겨, ③ 교차 타입으로 합친다.

```typescript
type PartialBy<T, K extends keyof T> = Omit<T, K> & Partial<Pick<T, K>>;
type Flat<T> = { [P in keyof T]: T[P] };   // 교차 타입을 객체 타입 하나로 펼침

type NewUser = Flat<PartialBy<User, "name" | "email">>;
// { id: number; password: string; name?: string; email?: string }
```

**타입이 복잡해질수록 생기는 문제**

| **문제**               | **원인**                                                 | **대응**                                        |
| ---------------------- | -------------------------------------------------------- | ----------------------------------------------- |
| **오류·툴팁이 읽기 어려움** | 중첩된 유틸리티가 풀리지 않은 채 메시지에 나온다    | 이름 붙인 중간 타입으로 쪼개고 `Flat`으로 펼침  |
| **컴파일이 느려짐**    | 재귀·분배 조건부 타입은 멤버 수와 깊이만큼 계산이 늘어난다 | 재귀 깊이가 깊은 타입은 피하고 입력 크기를 제한 |

<br>

### 8. 정리 — 면접·실무 체크포인트

- **매핑 타입**은 `[P in K]: V`로 키를 순회하고, `keyof T`를 그대로 순회하는 **동형 매핑**은 제어자·배열 구조를 물려받는다(`Pick`처럼 `K extends keyof T`를 순회하면 제어자만). `Omit`의 `K`는 느슨해 **오타를 못 잡는다**
- `Exclude`·`Extract`는 분배 조건부 타입, `NonNullable`은 4.8부터 `T & {}`, `Omit`은 분배되지 않는다
- `ReturnType`·`Parameters`·`Awaited`는 `infer` 기반이고, 오버로드는 **마지막 시그니처**만 본다
- 매핑·조건부 타입의 기반인 제네릭·`keyof`·`infer`는 **unit02**, 인터페이스·타입 별칭 선택은 **unit05**를 참고할 것
