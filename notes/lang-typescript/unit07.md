## 컴파일과 런타임 경계

TypeScript의 타입은 **컴파일 타임에만 존재하고 JavaScript로 변환되는 순간 모두 사라진다(타입 소거, Type Erasure)**. 이 경계를 모르면 "타입을 붙였으니 안전하다"고 착각해 API 응답·사용자 입력 같은 **런타임 데이터**를 검증 없이 신뢰하게 되고, 그 지점에서 TypeError가 난다.

<br>

### 1. 타입 소거 — 타입은 실행되지 않는다

`tsc`(또는 esbuild·swc·Babel)는 타입 표기·인터페이스·타입 별칭·제네릭·`as` 단언을 **모두 제거**하고 순수 JavaScript만 남긴다. 검사는 변환 전에 한 번 수행될 뿐, 결과 코드에는 검사 로직이 들어가지 않는다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-typescript/unit07/erasure-pipeline.png" width="100%">

그림에서 오류가 보고되는 곳은 초록 상자(타입 검사) 하나뿐이다. 빨간 상자(실행)로 넘어간 JS에는 타입 정보가 없다.

```typescript
interface User { id: number; name: string }

function greet(user: User): string {
  return `안녕하세요, ${user.name}님`;
}

const raw = JSON.parse('{"id": 1}') as User;  // 단언: 검사도 변환도 없음
greet(raw);  // 컴파일 통과 → 런타임 "안녕하세요, undefined님"
```

```javascript
// 컴파일 결과 (tsc --target es2022): 타입 관련 코드가 전부 사라짐
function greet(user) {
  return `안녕하세요, ${user.name}님`;
}
const raw = JSON.parse('{"id": 1}');
greet(raw);
```

> 💡 "TypeScript는 런타임에 타입을 검사하는가?"의 답은 **"아니다"**이다. TypeScript는 **정적 타입 검사기 + 변환기**이며, 생성된 JS는 타입 없는 JS와 똑같이 동작한다. 이 유닛 전체의 출발점이다.

<br>

### 2. 타입 소거가 만드는 제약

| **하고 싶은 것**                          | **왜 안 되는가**                        | **대안**                                          |
| ----------------------------------------- | --------------------------------------- | ------------------------------------------------- |
| **`value instanceof SomeInterface`**      | 인터페이스는 런타임에 없음              | 클래스로 정의하거나 **타입 서술 함수**(unit03)    |
| **`typeof value === "User"`**             | `typeof`는 `"string"`·`"object"` 등 정해진 JS 타입 문자열만 반환| 판별자 프로퍼티(`kind`) 비교                      |
| **제네릭 `T`로 분기 `if (T === string)`** | `T`는 실행 시 존재하지 않음             | 생성자·판별자 같은 **값**을 인수로 넘겨 런타임에 판단 (`new Array<T>()`는 요소 타입을 검사하지 않음) |
| **`as`로 값을 변환**                      | 단언은 컴파일러에게 하는 말일 뿐        | `Number(x)`, `String(x)` 같은 **실제 변환 함수**  |
| **타입만으로 기본값 생성**                | 타입에서 값을 만들 수 없음              | 스키마(값)에서 타입을 **파생** (7절)              |

interface 검사의 대안은 클래스 정의, 타입 서술 함수, 판별자 프로퍼티(`kind`) 비교, 스키마다. 모두 런타임에 남는 값(클래스·프로퍼티·함수)으로 검사한다.

```typescript
// 안티패턴: 타입 단언을 "변환"으로 오해
const input = "42" as unknown as number;
console.log(input + 1);  // 컴파일은 number + number → 런타임 "421"

// 개선: 실제 변환 + 검증
const parsed = Number("42");
if (Number.isNaN(parsed)) throw new Error("숫자가 아닙니다");
console.log(parsed + 1);  // 43
```

> ⚠️ `as`는 **컴파일러의 판단을 덮어쓰는 도구**이지 캐스팅이 아니다. `x as unknown as T` 같은 이중 단언은 컴파일러가 완전히 손을 떼는 것이라, 실제로 `T`인지는 개발자의 책임이다. 단언이 필요한 지점은 대개 **런타임 검증이 필요한 지점**과 겹친다.

<br>

### 3. 런타임에 흔적을 남기는 문법

모든 TypeScript 문법이 "지워지기만" 하지는 않는다. 일부는 **JS 코드를 생성**하며, 번들러·런타임 호환성에서 이 차이가 중요하다.

| **문법**                                      | **런타임 산출물**                   | **주의**                                              |
| --------------------------------------------- | ----------------------------------- | ----------------------------------------------------- |
| **`interface`·`type`·표기·제네릭·`as`**       | 없음 (완전 소거)                    | 타입 전용                                             |
| **`enum`**                                    | 이름→값 객체(IIFE) 생성. 숫자 멤버만 값→이름도 추가 | 값이므로 `import`가 실제 로드를 유발                  |
| **`const enum`**                              | 사용처에 리터럴 인라인, 선언은 제거 | `isolatedModules` 환경에서 제약 있음 (아래)           |
| **`namespace`**                               | IIFE 객체 생성                      | ES 모듈 시대에는 거의 안 씀. 타입만 담으면 소거       |
| **매개변수 프로퍼티** `constructor(public x)` | `this.x = x` 대입 코드 생성         | 클래스 필드 초기화 순서와 얽힘                        |
| **데코레이터**                                | 호출 코드 생성                      | 5.0 표준 데코레이터와 `experimentalDecorators`는 타입 검사·출력 방식이 다름 |

TypeScript 5.0부터 데코레이터는 플래그 없이 표준(ECMAScript) 문법으로 동작한다. 레거시 `--experimentalDecorators`는 계속 존재하지만, 표준 데코레이터는 `--emitDecoratorMetadata`와 호환되지 않고 매개변수 데코레이팅도 허용하지 않는다.

`const enum`은 기본적으로 사용처가 리터럴로 바뀌고 enum 참조가 JS에서 사라진다. 그런데 파일 하나만 보는 변환기는 다른 파일에 선언된 enum 값을 몰라 인라인할 수 없다. 그래서 `isolatedModules`는 ambient `const enum` 멤버 참조를 오류로 막고, `preserveConstEnums`의 기본값을 `true`로 바꿔 선언을 JS에 남긴다.

```typescript
enum Role { Admin = "ADMIN", User = "USER" }  // 런타임 객체 → Object.values(Role) 가능
type RoleT = "ADMIN" | "USER";                 // 소거됨 → 런타임에 목록을 못 얻음

// 런타임 목록과 타입을 함께 얻는 관용구: 값에서 타입을 파생
const ROLES = ["ADMIN", "USER"] as const;
type Role2 = (typeof ROLES)[number];           // "ADMIN" | "USER"
```

> 💡 Node.js는 TS 파일을 **타입만 지워서 직접 실행**하는 타입 스트리핑을 제공한다(`v22.6.0`에서 도입, `v22.18.0`·`v23.6.0`부터 기본 활성, `v24.12.0`·`v25.2.0`에서 Stable). 타입 검사는 하지 않고 타입을 공백으로 바꿀 뿐이라, `enum`·런타임 코드가 있는 `namespace`·매개변수 프로퍼티·데코레이터처럼 **변환이 필요한 문법은 오류**가 난다. TypeScript 5.8의 **`erasableSyntaxOnly`**는 이런 문법을 컴파일 단계에서 미리 금지한다.

<br>

### 4. import는 컴파일 결과에서 어떻게 되는가

`import`는 값과 타입을 구분하지 않고 쓸 수 있어서, 변환기가 어느 줄을 지울지 판단해야 한다. 기본 `tsc`는 **값으로 쓰이지 않고 타입으로만 쓰인 import를 지운다(import elision)**. 아래는 `verbatimModuleSyntax`(5.0)를 켰을 때의 변환 규칙이다.

| **작성한 구문**                  | **JS 출력**                   | **효과**                          |
| -------------------------------- | ----------------------------- | --------------------------------- |
| **`import type { A } from "a"`** | 통째로 삭제                   | 모듈이 로드되지 않음              |
| **`import { b, type c } from "bcd"`** | `import { b } from "bcd"` | `type` 붙은 이름만 삭제           |
| **`import { type x } from "x"`** | `import {} from "x"`          | 이름은 지우고 모듈 로드는 유지    |
| **`import { b } from "bcd"`**    | 그대로 유지                   | `b`가 타입이면 컴파일 오류        |

이 옵션은 "보이는 그대로 출력"을 보장한다. `type` 없는 import·export는 남기고 `type`이 붙은 것은 지우므로, 어떤 도구로 변환해도 결과가 같다. `importsNotUsedAsValues`와 `preserveValueImports`는 이 옵션으로 대체되며 deprecated이다.

**파일 단위 변환기는 어떻게 판단하는가** — esbuild·Babel은 파일을 하나씩 변환해 "이 이름이 타입인지 값인지" 알 수 없다. TypeScript 5.0 문서도 import 제거(elision)가 다른 파일의 정보에 의존한다고 설명한다. 그래서 이런 도구는 파일 안에서 이름이 쓰였는지 같은 **사용 여부 휴리스틱**으로 지울 대상을 정한다. 이 휴리스틱이 틀리는 지점이 생긴다.

| **상황**                                | **문제**                                       | **대응**                              |
| --------------------------------------- | ---------------------------------------------- | ------------------------------------- |
| **타입만 쓴 import가 사라짐**           | 그 모듈의 **부수효과**(등록·폴리필)가 실행 안 됨 | `import "./register"` 또는 `verbatimModuleSyntax` |
| **`export { T } from "./types"`**       | `T`가 타입이면 JS에 없는 이름을 내보내려 함    | `export type { T }` (`isolatedModules`가 강제) |
| **`type` 없이 타입을 import (Node 스트리핑)** | 값 import로 취급되어 런타임 오류          | `import type` 또는 `verbatimModuleSyntax` |

`isolatedModules`는 위처럼 **단일 파일 변환기가 처리할 수 없는 구문을 오류로 바꿔 줄 뿐**, 3절의 `const enum` 선언을 남기는 것 말고는 출력 동작을 바꾸지 않는다. 값이 없는 타입을 `export { T }`로 다시 내보내는 것, ambient `const enum` 참조, import/export 없는 파일의 `namespace`가 대표적이다.

타입 import 제거는 **순환 참조**에도 영향을 준다. `import type`은 런타임 import가 아니므로 의존 관계 자체가 생기지 않아 순환에 참여하지 않는다. 반대로 `type` 없이 쓰고 `verbatimModuleSyntax`로 남긴 import는 실제 로드 순서에 들어가 순환이 터질 수 있다. 타입 전용 참조는 `import type`으로 적어 순환의 원인에서 빼는 것이 안전하다.

```typescript
import type { User } from "./types";      // 소거 대상 — 런타임 로드 없음
import { createUser } from "./service";   // 값 — 런타임에 로드됨
import { type Config, load } from "./cfg"; // load만 남고 Config는 삭제
```

<br>

### 5. 선언 파일과 `declare` — 타입이 실제 코드와 어긋날 때

**`declare`**는 "이 이름은 이미 어딘가에 존재한다"고 컴파일러에게 알리는 키워드다. JS 출력에는 아무것도 생기지 않는다. **`.d.ts`** 파일은 `declare`만 담은 선언 전용 파일이고, 컴파일러는 이를 **믿기만 할 뿐 실제 JS와 대조하지 않는다**.

```typescript
declare const config: { apiUrl: string };   // 선언만 — 값은 만들어지지 않음
console.log(config.apiUrl);                  // 컴파일 통과
// 런타임: ReferenceError: config is not defined
```

선언과 실제 값이 어긋나는 대표 상황과 대응은 다음과 같다.

| **상황**                                  | **증상**                                    | **대응**                                       |
| ----------------------------------------- | ------------------------------------------- | ---------------------------------------------- |
| **`declare const`인데 실제 값이 없음**    | 컴파일 통과, 실행 시 `ReferenceError`       | 값의 출처(번들러 `define`, `<script>`)를 확인하고 실제 `import`로 대체 |
| **`@types` 버전이 라이브러리와 다름**     | 없는 메서드를 호출해도 통과, 또는 있는 API가 오류 | 아래 표기 규칙대로 버전을 맞추고 통합 테스트로 검증 |
| **자체 타입이 있는데 `@types`도 설치**    | 서로 다른 선언이 섞임                        | `@types` 제거 (DefinitelyTyped도 자체 타입이 생기면 패키지를 내린다) |

`@types/*`는 DefinitelyTyped가 **라이브러리와 별도 패키지**로 배포하는 선언 모음이다. 버전은 **major.minor만 라이브러리와 맞추고 patch는 독립**이다. `@types/node` 20.8.x는 `node` 20.8.x를 대상으로 한다. 라이브러리가 `package.json`의 `types`(또는 `typings`) 필드로 자체 타입을 포함하면 `@types`는 필요 없고, 타입이 코드와 같은 저장소에서 함께 배포되므로 어긋날 일이 줄어든다.

> ⚠️ `.d.ts`는 컴파일러가 **검증할 수 없는 약속**이다. 설치된 라이브러리 버전과 `@types`의 major.minor가 일치하는지 확인하고(`npm ls @types/...`), 선언을 믿고 호출하는 외부 API는 통합 테스트나 런타임 검증(7절)으로 확인한다.

<br>

### 6. 구조적 타이핑과 런타임 객체의 모양

`User` 타입으로 보이는 객체가 런타임에는 선언보다 **더 많은 프로퍼티**를 가질 수 있다. 구조적 타이핑에서는 필요한 프로퍼티만 있으면 대입이 되고, 변수를 거치면 초과 프로퍼티 검사도 걸리지 않기 때문이다(unit01 참고).

```typescript
interface User { id: number; name: string }

const row = { id: 1, name: "kim", passwordHash: "x9f..." };
const user: User = row;           // 변수 경유 → 초과 프로퍼티 검사 없음

Object.keys(user);                // 타입은 string[] ("id" | "name"이 아님)
JSON.stringify(user);             // passwordHash까지 그대로 직렬화
```

`Object.keys`가 `(keyof T)[]`가 아니라 `string[]`을 돌려주는 것은 **의도된 설계**다. 값이 `T`보다 많은 키를 가질 수 있어 `keyof T`로 좁히면 런타임 현실과 어긋나기 때문이다. `for...in`의 키 변수도 `string`이다. `Object.keys(obj) as Array<keyof T>` 단언은 "초과 키가 없다"는 가정이 맞을 때만 정확하다.

타입만 믿고 이런 객체를 그대로 응답으로 내보내거나 저장하면 타입에 없는 필드가 새어 나갈 수 있으므로, 필요한 필드만 골라 새 객체를 만들어야 한다(web-security unit13 참고). 스키마 파서는 스키마에 없는 키를 처리하는 방식을 명시할 수 있어 이 방어를 자동화한다.

<br>

### 7. 런타임 검증이 필요한 지점

컴파일러가 보장하는 것은 **내 코드 안에서 타입이 일관되게 쓰였는가**뿐이다. 코드 바깥에서 들어오는 값은 어떤 타입 표기를 붙여도 실제 모양이 보장되지 않는다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-typescript/unit07/trust-boundary.png" width="100%">

HTTP 요청 본문, API 응답 JSON, 환경 변수·설정 파일, localStorage·URL, 사용자 입력은 신뢰 경계 바깥 값으로 모양이 보장되지 않는다. 외부 데이터는 `unknown`으로 받아 검증을 통과한 뒤에만 내부 타입으로 취급한다. 빨간 점선(`as User`)은 이 경계를 우회하는 길이다.

**7-1. 직접 작성하는 검증 — 타입 서술 함수**

작은 규모에서는 `unknown`(unit04)으로 받아 **타입 서술 함수**로 좁히면 충분하다.

```typescript
function isUser(v: unknown): v is User {
  if (typeof v !== "object" || v === null) return false;
  const o = v as Record<string, unknown>;
  return typeof o.id === "number" && typeof o.name === "string";
}

async function fetchUser(id: number): Promise<User> {
  const res = await fetch(`/api/users/${id}`);
  const body: unknown = await res.json();   // any가 아닌 unknown
  if (!isUser(body)) throw new Error("응답 형식이 올바르지 않습니다");
  return body;                               // 여기서부터 User로 보장
}
```

단점은 **타입 정의와 검증 로직이 이중으로 존재**해 필드를 추가할 때 한쪽을 빠뜨리기 쉽다는 점이다. 서술 함수 본문은 컴파일러가 검증하지 않는다(unit03 참고).

**7-2. 스키마 기반 검증 — 값에서 타입을 파생**

Zod·Valibot·io-ts는 **런타임 스키마(값)를 먼저 정의하고 거기서 타입을 추론**한다. 검증과 타입이 한 원천(Single Source of Truth)에서 나오므로 어긋나지 않는다.

```typescript
import { z } from "zod";

const UserSchema = z.object({
  id: z.number().int().positive(),
  name: z.string().min(1),
  email: z.string().email().optional(),
});
type User = z.infer<typeof UserSchema>;   // 스키마에서 타입 파생

async function fetchUser(id: number): Promise<User> {
  const res = await fetch(`/api/users/${id}`);
  return UserSchema.parse(await res.json());  // 실패 시 상세 오류와 throw
}
```

| **방식**              | **장점**                                  | **한계**                                       |
| --------------------- | ----------------------------------------- | ---------------------------------------------- |
| **`as` 단언**         | 코드가 없음                               | **검증 없음** — 신뢰 가능한 내부 값에만 사용   |
| **타입 서술 함수**    | 의존성 없음, 가벼움                       | 타입·검증 **이중 관리**, 필드 몇 개의 단순 구조에 적합 |
| **런타임 assert + JSDoc** | JS 프로젝트와 공존, 점진적 마이그레이션에 적합 | JSDoc 타입과 런타임 assert를 **따로 작성**해 이중 관리가 필요함 |
| **스키마 라이브러리** | **타입·검증 단일 원천**, 상세 오류, 변환  | 번들 크기·학습 비용. API 경계·폼·환경 변수의 기본 선택 |

> ⚠️ `tsc` 대신 esbuild·swc·Vite 같은 **변환 전용 도구**로만 빌드하면 타입 검사가 **아예 수행되지 않은 채** 배포될 수 있다. 이런 도구는 속도를 위해 타입을 지우기만 하므로, CI에서 `tsc --noEmit`을 따로 실행해야 한다. "빌드 성공 = 타입 오류 없음"이 아니다.

<br>

### 8. 관련 유닛

- `unknown`으로 받고 좁히는 원칙은 unit04, 타입 서술·단언 함수 문법은 unit03, 브랜드 타입은 unit01에서 다룬다.
