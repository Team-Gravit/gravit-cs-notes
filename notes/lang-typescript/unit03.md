## 타입 좁히기

`string | number` 같은 넓은 타입의 값은 두 타입이 공통으로 가진 멤버만 쓸 수 있다. 좁히지 않고 `v.length`를 쓰면 `number`에는 `length`가 없어 컴파일 오류가 난다. **타입 좁히기(Narrowing)**는 컴파일러가 코드 흐름을 읽어 넓은 타입을 더 구체적인 타입으로 줄여 주는 과정이고, 이 원리를 알면 단언(`as`) 없이 안전한 코드를 쓸 수 있다. **판별 유니온(Discriminated Union)**과 **`satisfies`**는 이 원리를 설계 단계에서 활용하는 도구다.

<br>

### 1. 제어 흐름 분석(Control Flow Analysis)

TypeScript는 `if`·`return`·`throw`·논리 연산자를 따라가며 **각 지점에서 변수가 가질 수 있는 타입**을 계산한다. 같은 변수라도 위치에 따라 다른 타입으로 취급된다.

```typescript
function format(value: string | number | null) {
  if (value === null) {
    return "없음";                // value: null
  }
  if (typeof value === "string") { // 여기서 value: string | number
    return value.toUpperCase();    // value: string
  }
  return value.toFixed(2);         // value: number
}
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-typescript/unit03/narrowing-flow.png" width="100%">

그림에서 `null` 분기는 `return`으로 끝나므로 아래 코드에는 `null`이 아닌 경로만 이어진다. 분기가 끝나고 합류하는 지점에서는 각 경로의 타입이 다시 합쳐진다.

<br>

### 1-1. 좁히기가 유지되는 범위

좁히기는 **같은 함수 안의 분기**에서는 변수에 다시 대입하지 않는 한 유지된다. 문제는 콜백처럼 나중에 실행될 수 있는 함수 안이다. 컴파일러는 "콜백이 실행될 때 값이 바뀌었을 수 있는가"를 따져서 유지 여부를 정한다.

| **상황** | **좁히기** | **이유** |
| --- | --- | --- |
| **`const` 변수를 콜백에서 사용** | 유지 | 재대입이 불가능해 값이 바뀔 수 없다 |
| **`let`·매개변수, 마지막 대입 뒤에 만든 콜백 (5.4+)** | 유지 | 그 뒤로 값이 바뀔 일이 없다 |
| **`let`·매개변수, 콜백 안에서 대입이 있음** | 풀림 | 콜백이 언제 실행될지 몰라 값을 보장할 수 없다 |
| **`let`·매개변수, 마지막 대입 뒤에 만든 콜백 (5.3 이하)** | 풀림 | 대입 위치와 상관없이 재대입 가능성을 가정했다 |

`let`이 위험한 이유는 재대입이 어디서든 가능해서다. TypeScript 5.4는 호이스팅되지 않는 함수(화살표 함수·함수 표현식)가 **마지막 대입 뒤에 만들어졌고 함수 안에서 대입하지 않으면** 좁히기를 유지하도록 개선했다.

```typescript
function getUrls(url: string | URL, names: string[]) {
  if (typeof url === "string") {
    url = new URL(url);                    // 마지막 대입
  }
  return names.map(name => url.toString()); // 5.4+: url: URL, 5.3 이하: 오류
}

function printLater(value: string | undefined) {
  if (value === undefined) value = "missing!";
  setTimeout(() => { value = value; }, 500);        // 콜백 안의 대입
  setTimeout(() => value.toUpperCase(), 1000);       // 오류: value가 undefined일 수 있음
}
```

> ⚠️ 객체 프로퍼티는 더 조심해야 한다. `if (user.name !== null)` 뒤에 함수를 호출해도 컴파일러는 좁히기를 **풀지 않는다**(함수가 상태를 바꾸지 않는다는 낙관적 가정). 호출한 함수가 `user.name = null`을 실행해도 컴파일은 통과하고 런타임에 `TypeError`가 난다. `const name = user.name;`처럼 **지역 `const`로 꺼내서** 검사하고 그 변수만 사용하면 이후 호출의 영향을 받지 않는다.

<br>

### 2. 내장 타입 가드(Type Guard)

| **가드** | **좁힐 수 있는 대상** | **예시** |
| --- | --- | --- |
| **`typeof x === "..."`** | 원시 타입(`string`·`number`·`boolean`·`bigint`·`symbol`·`undefined`)과 `function`·`object` | `typeof v === "number"` |
| **`x instanceof C`** | 클래스 인스턴스(프로토타입 체인) | `err instanceof HttpError` |
| **`"key" in x`** | 프로퍼티 유무로 객체 유니온 분기 | `"swim" in animal` |
| **동등 비교(`===`, `!==`, `!= null`)** | 리터럴·`null`·`undefined` | `status === "done"` |
| **진릿값 검사(`if (x)`)** | falsy 값 제거 | `if (name) name.trim()` |
| **`Array.isArray(x)`** | 배열 여부 | `Array.isArray(input)` |

> ⚠️ `typeof null === "object"`이므로 `typeof v === "object"`로 좁혀도 `null`은 남는다. 컴파일러도 `object | null`로 좁히므로 `v !== null` 검사를 추가해야 한다.

<br>

### 2-1. 진릿값 검사와 동등 비교

진릿값 검사는 값이 비어 있는지가 아니라 **JavaScript에서 falsy인지**를 본다. `null`·`undefined` 외에 `0`·`""`·`false`·`NaN`도 함께 걸러지므로, 이 값들이 유효한 데이터이면 버그가 된다.

| **검사** | **걸러내는 값** | **쓰는 상황** |
| --- | --- | --- |
| **`if (x)`** | `null`, `undefined`, `0`, `""`, `false`, `NaN` | 객체·배열처럼 falsy가 의미 없는 타입 |
| **`x !== undefined`** | `undefined`만 | 선택적 값 (`0`·`""`·`false`는 유효) |
| **`x != null`** | `null`과 `undefined` 둘 다 | 둘 다 "값 없음"으로 취급할 때 |

```typescript
function label(count: number | undefined) {
  if (count) return `${count}개`;    // 버그: count가 0이어도 아래로 떨어진다
  return "없음";
}
// 수정: if (count !== undefined) return `${count}개`;

const scores = [90, undefined, 0].filter(s => !!s);  // 0점이 사라진다
```

`x != null`은 `null == undefined`만 참이라는 JavaScript 동등 규칙을 이용해 두 값을 한 번에 좁힌다. 이 때문에 `eqeqeq` 린트 규칙(느슨한 비교 금지)과 충돌하므로, 쓰려면 린트에서 `null` 비교만 예외로 허용해야 한다.

<br>

### 2-2. `catch` 변수와 `unknown` 좁히기

JavaScript는 `throw`로 어떤 값이든 던질 수 있어서 `catch`로 잡은 값이 `Error`라는 보장이 없다. 그래서 `strict`(`useUnknownInCatchVariables`, 4.4+)에서는 `catch` 변수가 `unknown`이고, 좁히기 전에는 `e.message`에 접근할 수 없다. 옵션이 꺼져 있거나 `catch (e: any)`로 쓰면 검사 없이 접근이 허용되어 위험한 값이 그대로 통과한다. `unknown`과 `any`의 차이는 unit04에서 다룬다.

```typescript
class HttpError extends Error {
  constructor(public status: number, message: string) { super(message); }
}

function handle(err: unknown) {
  if (err instanceof HttpError) return `HTTP ${err.status}`;  // err: HttpError
  if (err instanceof Error) return err.message;               // err: Error
  return String(err);                                         // err: unknown
}

try { run(); } catch (e) { console.error(handle(e)); }
```

`typeof`·`in`만으로 중첩된 객체(예: API 응답)를 검증하면 단계마다 검사가 쌓여 장황해진다. 이때는 검사를 함수로 묶는 사용자 정의 가드(3절)나 스키마 검증 라이브러리를 쓴다(unit07 참고).

<br>

### 3. 사용자 정의 타입 가드

### 3-1. 타입 서술(Type Predicate) — `x is T`

내장 가드로 표현하기 어려운 조건은 반환 타입을 **`매개변수 is 타입`**으로 선언한 함수로 만든다. 이 함수가 `true`를 반환한 분기에서 컴파일러는 인수를 해당 타입으로 좁힌다.

```typescript
interface Fish { swim(): void }
interface Bird { fly(): void }

function isFish(pet: Fish | Bird): pet is Fish {
  return (pet as Fish).swim !== undefined;
}

const pets: (Fish | Bird)[] = [];
const fishes = pets.filter(isFish); // Fish[] — filter 오버로드가 타입 서술을 인식
```

TypeScript 5.5부터는 다음 조건을 모두 만족하면 타입 서술을 **자동 추론**한다.

1. 반환 타입을 직접 쓰지 않았다
2. `return`이 하나뿐이고 암시적 반환이 없다
3. 매개변수를 변경하지 않는다
4. 매개변수의 좁히기와 연결된 `boolean` 식을 반환한다

타입 서술은 "`true`면 `T`이고, `false`면 `T`가 아니다"를 뜻하는 **양방향** 규칙이다. 그래서 `s => !!s`는 `false`일 때 `0`일 수 있어 추론되지 않고, `s => s !== undefined`는 추론된다.

<br>

### 3-2. 단언 함수(Assertion Function) — `asserts x is T`

조건이 틀리면 **예외를 던지는** 검증 함수는 `asserts 매개변수 is 타입`으로 선언한다. 호출 이후의 코드에서 인수가 좁혀진 채로 유지된다.

```typescript
function assertIsString(value: unknown): asserts value is string {
  if (typeof value !== "string") throw new TypeError("문자열이 아닙니다");
}

function shout(input: unknown) {
  assertIsString(input);
  return input.toUpperCase(); // input: string — 예외 없이 지나왔다면 문자열
}
```

> ⚠️ 타입 서술·단언 함수의 **본문은 컴파일러가 검증하지 않는다.** 공식 문서도 명시적 타입 서술은 타입 단언(`as`)만큼만 안전하다고 설명한다. `pet is Fish`를 선언해 놓고 엉뚱한 검사를 하면 잘못된 타입이 통과하므로 본문의 검사 로직을 테스트로 보호해야 한다.

<br>

### 4. 판별 유니온(Discriminated Union)

여러 객체 타입이 **공통 리터럴 프로퍼티(판별자, discriminant)**를 갖도록 설계하면, 그 프로퍼티 비교만으로 유니온 전체가 정확히 좁혀진다. 상태 머신·API 응답·이벤트처럼 "종류에 따라 데이터 모양이 달라지는" 모델링의 표준 패턴이다.

```typescript
// 안티패턴: 선택적 프로퍼티로 뭉뚱그림 — 어떤 조합이 유효한지 타입이 말해주지 않음
interface ShapeLoose { kind: "circle" | "square"; radius?: number; side?: number }

// 개선: 종류별로 타입을 나누고 kind를 판별자로 사용
interface Circle { kind: "circle"; radius: number }
interface Square { kind: "square"; side: number }
type Shape = Circle | Square;

function area(shape: Shape): number {
  switch (shape.kind) {
    case "circle": return Math.PI * shape.radius ** 2; // shape: Circle
    case "square": return shape.side ** 2;             // shape: Square
  }
}
```

| **설계 규칙** | **이유** |
| --- | --- |
| **판별자는 리터럴 타입** (`"circle"`, `true` 등) | `string`으로 선언하면 값을 구분할 수 없어 좁히기가 일어나지 않는다 |
| **모든 멤버에 같은 이름의 판별자** | 이름이 다르면 하나의 비교로 유니온을 가를 수 없다 |
| **구조 분해는 `const`로** (4.6+) | `const { kind, radius } = shape`처럼 `const`로 꺼내거나 대입하지 않는 매개변수를 분해해야 `kind` 검사가 `radius`를 좁힌다 |

<br>

### 4-1. 완전성 검사(Exhaustiveness Check)

`never`를 이용하면 모든 분기를 처리했는지 컴파일 타임에 강제할 수 있다. 유니온에 멤버가 추가되면 처리하지 않은 분기가 컴파일 오류로 드러난다(`never`의 의미는 unit04 참고).

```typescript
function assertNever(x: never): never {
  throw new Error(`처리되지 않은 케이스: ${JSON.stringify(x)}`);
}

function describe(shape: Shape): string {
  switch (shape.kind) {
    case "circle": return "원";
    case "square": return "정사각형";
    default: return assertNever(shape); // Triangle이 추가되면 여기서 오류
  }
}
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-typescript/unit03/exhaustive-check.png" width="100%">

그림에서 `case`를 하나 처리할 때마다 남은 타입이 줄어든다. `Triangle`이 `Shape`에 추가되면 마지막 `default`에 `Triangle`이 남아 `never`에 대입할 수 없으므로 오류가 난다. 멤버가 `Circle | Square`뿐일 때는 남은 타입이 `never`라 통과한다.

<br>

### 5. `satisfies` — 검사는 하되 추론은 유지

TypeScript 4.9에서 추가된 **`satisfies`**는 "이 값이 타입 `T`를 만족하는지 검사하되, 변수의 타입은 **더 좁게 추론된 원래 타입**으로 유지"한다. 타입 표기(`: T`)는 변수 타입을 `T`로 취급해 값의 세부 모양을 잃게 하지만, `satisfies`는 좁힘 정보를 잃지 않는다.

```typescript
type Theme = Record<string, string | [number, number, number]>;

const theme1: Theme = { primary: "#0af", accent: [255, 0, 0] };
theme1.primary.toUpperCase(); // 오류 — 튜플일 수도 있다고 판단

const theme2 = { primary: "#0af", accent: [255, 0, 0] } satisfies Theme;
theme2.primary.toUpperCase(); // OK — primary: string
theme2.accent[0];             // OK — accent: [number, number, number]
theme2.secondary;             // 오류 — 추론된 타입에 없는 키
```

`satisfies`에도 **초과 프로퍼티 검사**가 적용된다. 객체 리터럴에 `T`에 없는 키(오타)가 있으면 그 자리에서 오류가 나고, 위처럼 존재하지 않는 키에 접근하는 것도 오류다. 타입 표기(`: Theme`)였다면 `theme1.secondary`는 `Record<string, ...>` 덕분에 오류 없이 통과해 버린다.

| **구문** | **변수의 타입** | **적합한 상황** |
| --- | --- | --- |
| **`const x: T = v`** | 선언한 `T` (값의 세부 모양 소실) | 외부에 `T`로 노출해야 할 때 |
| **`const x = v as T`** | `T` (값을 검증하지 않음) | 컴파일러보다 개발자가 더 잘 아는 특수 상황 |
| **`const x = v satisfies T`** | **`v`의 추론 타입** (좁게 유지) | 설정 객체·상수 맵처럼 키와 리터럴을 살릴 때 |

> ⚠️ `satisfies`와 `as`는 비슷해 보여도 정반대다. `as`는 타입을 덮어쓰기만 하므로 `const cfg = {} as { port: number }`는 컴파일을 통과하지만 `cfg.port`는 런타임에 `undefined`다. `satisfies`는 값이 `T`를 만족하지 않으면 오류를 낸다.

> 💡 `{ ... } as const satisfies Theme`처럼 쓰면 값은 읽기 전용 리터럴로 고정하면서 `Theme` 구조를 만족하는지 검사할 수 있다. 라우트 테이블·i18n 키 맵 같은 상수 정의에 유용하다.

<br>

### 6. 정리 — 면접·실무 체크포인트

| **질문** | **핵심 답변** |
| --- | --- |
| **좁히기는 어떻게 동작하는가** | **제어 흐름 분석** — 분기·반환·예외를 따라 각 지점의 가능한 타입을 계산 |
| **콜백에서 좁히기가 풀리는 경우** | 값이 바뀔 수 있을 때. `const`는 유지, `let`은 5.4+에서 마지막 대입 뒤에 만든 콜백까지 유지. 프로퍼티는 지역 `const`로 추출 |
| **진릿값 검사의 위험** | `0`·`""`·`false`도 걸러냄 → `!== undefined`나 `!= null`로 의도를 명시 |
| **사용자 정의 가드의 한계** | `x is T`·`asserts x is T`의 **본문은 검증되지 않으므로** 테스트 필요 |
| **판별 유니온과 완전성 검사** | 공통 **리터럴 판별자**로 분기, `default`의 `never` 대입으로 누락 분기를 컴파일 오류로 발견 |
| **`satisfies` vs 타입 표기·`as`** | `satisfies`는 검사하면서 **추론된 좁은 타입을 유지**. TypeScript 4.9+ |

- `unknown`을 좁혀서 쓰는 원칙과 `never`의 의미는 **unit04**, 런타임 데이터(JSON·API 응답)를 검증해 좁히는 방법은 **unit07**을 참고할 것
