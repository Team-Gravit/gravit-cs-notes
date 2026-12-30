## any·unknown·never

`any`·`unknown`·`never`는 TypeScript 타입 체계의 **양 끝**에 있는 특수 타입이다. 셋의 차이는 "어떤 값을 담을 수 있는가"와 "담긴 값으로 무엇을 할 수 있는가"의 조합이다. 이를 구분해야 타입 검사를 끄지 않고 외부 데이터·예외·완전성 검사를 다룰 수 있다.

<br>

### 1. 타입 계층에서의 위치

타입을 "가능한 값의 집합"으로 보면 `unknown`은 **모든 값을 포함하는 전체 집합(최상위 타입, Top Type)**, `never`는 **값이 하나도 없는 공집합(최하위 타입, Bottom Type)**이다. `any`는 이 계층 밖에서 **검사를 끄는 탈출구**로 동작한다. `never`는 TypeScript 2.0, `unknown`은 3.0에서 추가됐다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-typescript/unit04/type-hierarchy.png" width="100%">

| **타입**      | **다른 타입에 대입**                          | **담긴 값으로 할 수 있는 일**  |
| ------------- | --------------------------------------------- | ------------------------------ |
| **`any`**     | `never`를 빼고 어디든 가능                    | 제한 없음 (검사 생략)          |
| **`unknown`** | `unknown`·`any`에만 가능                      | **좁히기 전에는 비교·`typeof` 검사 정도** |
| **`never`**   | **어디든 가능** (공집합은 모든 집합의 부분집합) | 해당 없음 (값이 존재하지 않음) |

반대 방향도 정리하면, 무엇이든 `unknown`에 담을 수 있고, `never`에는 `never` 자신 말고는 담을 수 없다. 그림의 화살표가 **대입이 허용되는 방향**이다.

<br>

### 2. `any` — 타입 검사를 끄는 스위치

`any` 값은 어떤 멤버에 접근하든, `never`를 뺀 어떤 타입에 대입하든 오류가 나지 않는다. 문제는 `any`가 **전염된다**는 점이다. `any`에서 파생된 값은 대부분 `any`가 되어, 안전성이 조용히 사라진다.

```typescript
function parseConfig(raw: string) {
  const cfg = JSON.parse(raw);   // any
  return cfg.server.port;        // 반환 타입도 any
}
parseConfig("{}").toFixed(2);    // 컴파일 통과, 런타임 TypeError
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-typescript/unit04/any-contagion.png" width="100%">

그림의 위쪽 두 박스처럼 `any`는 파생값으로 계속 이어지고, **타입을 명시한 자리**에서만 끊긴다.

| **전염 경로**         | **예**                              | **결과**                 |
| --------------------- | ----------------------------------- | ------------------------ |
| **프로퍼티 접근**     | `cfg.server.port`                   | `any`                    |
| **호출 결과**         | `cfg.items.map(f)`                  | `any`                    |
| **객체 리터럴에 담기** | `{ port: cfg.port }`                | `{ port: any }`          |
| **제네릭 추론**       | `identity(cfg)`                     | `T`가 `any`로 추론       |
| **반환 타입 추론**    | 반환 표기 없는 함수                 | 호출부 전체가 `any`      |

반대로 `const p: number = cfg.port`처럼 **변수·반환 타입을 명시하면** 그 지점부터는 `number`다. 단, 값이 실제로 `number`인지는 검사되지 않고 **믿는 것**이므로, 검증 없이 표기만 붙이면 오류가 런타임으로 미뤄질 뿐이다.

**`any`가 생기는 경로**: `let x: any`, `noImplicitAny`가 꺼진 상태의 타입 없는 매개변수, `JSON.parse`의 반환값, `as any` 단언.

> ⚠️ **흔한 오해**: "`any`와 `unknown`은 둘 다 최상위 타입이니 비슷하다." 실제로 `unknown`은 위로만 대입되어 전염되지 않고, `any`는 어디로든 흘러 들어가 검사를 끈다. `strict`에 포함된 **`noImplicitAny`**는 암시적 `any`를 오류로 만든다. 꺼 두면 `any`가 곳곳에 숨어든다. 불가피하게 쓴다면 **한 줄로 범위를 최소화**하고 `// eslint-disable-next-line @typescript-eslint/no-explicit-any` 같은 주석으로 의도를 남긴다.

<br>

### 3. `unknown` — "모르는 값"을 안전하게 담는 타입

`unknown`은 `any`처럼 모든 값을 받지만, **좁히기(unit03) 없이는 멤버 접근·호출·산술 연산을 할 수 없다**. "값의 정체는 나중에 확인한다"는 계약을 타입으로 강제한다. 앞의 `parseConfig`는 `unknown`으로 받고 검증해 좁히면 안전해진다.

```typescript
type ServerConfig = { server: { port: number } };

// 검증 함수 작성은 unit03(타입 서술)·unit07(런타임 검증) 참고
declare function isServerConfig(v: unknown): v is ServerConfig;

function parsePort(raw: string): number {
  const cfg: unknown = JSON.parse(raw);
  if (isServerConfig(cfg)) return cfg.server.port;   // 좁혀진 뒤에만 접근
  throw new Error("잘못된 설정 형식");
}
```

`unknown`은 `typeof`·`instanceof`·`null` 검사 같은 좁히기로 정체를 확인한 뒤에야 쓸 수 있다. 사용자 정의 타입 가드로 검증을 함수에 담을 수도 있다. 가장 단순한 `v is Record<string, unknown>` 가드는 외부에서 들어온 값이 객체인지 확인해, 이후 키로 접근할 수 있게 해 준다(작성법은 unit03 참고).

```typescript
function isRecord(v: unknown): v is Record<string, unknown> {
  return typeof v === "object" && v !== null;
}
```

| **`unknown`을 쓰는 곳**       | **이유**                                                              |
| ----------------------------- | --------------------------------------------------------------------- |
| **API 응답·`JSON.parse` 결과** | 런타임에 구조가 보장되지 않음 → 검증 후 사용 (unit07 참고)            |
| **`catch (e)`의 예외 객체**   | JS는 무엇이든 `throw`할 수 있음                                       |
| **범용 함수의 입력**          | `isEmpty(value: unknown)`처럼 무엇이든 받되 내부에서 안전하게 분기   |

`catch` 변수는 `useUnknownInCatchVariables`(TypeScript 4.4, `strict`에 포함)가 켜져 있으면 기본으로 `unknown`이다. 이 옵션을 끄면 `any`로 돌아간다.

> 💡 면접 한 줄 답: **"둘 다 무엇이든 담지만, `unknown`은 쓰기 전에 확인을 강제하고 `any`는 확인을 생략한다."** 여기에 "`unknown`은 다른 타입에 대입할 수 없어 전염되지 않는다"를 덧붙이면 충분하다.

<br>

### 4. `never` — 존재할 수 없는 값

`never`는 **어떤 값도 가질 수 없는 타입**이다. 다음 세 곳에서 등장한다.

<br>

### 4-1. 정상적으로 반환하지 않는 함수

항상 예외를 던지거나 무한 루프에 빠지는 함수의 반환 타입은 `never`다. 단 `function` 선언문은 `never`를 직접 적어야 하고, 적지 않으면 `void`로 추론된다. `void`(반환값이 없지만 정상 종료)와 구분해야 한다.

```typescript
function fail(message: string): never {
  throw new Error(message);        // 호출부 이후 코드는 도달 불가
}

function getPort(env: Record<string, string | undefined>): number {
  const raw = env.PORT ?? fail("PORT가 설정되지 않았습니다");
  return Number(raw);              // raw: string (string | never = string)
}
```

<br>

### 4-2. 좁히기 끝에 남는 타입 — 완전성 검사

유니온의 모든 멤버를 분기로 처리하면 남은 타입은 `never`가 된다. 이를 `never` 변수에 대입해 두면 멤버가 추가될 때 **컴파일 오류로 누락을 알려 준다**(자세한 내용은 unit03 참고).

```typescript
type Status = "idle" | "loading" | "done";

function label(s: Status): string {
  switch (s) {
    case "idle": return "대기";
    case "loading": return "로딩 중";
    case "done": return "완료";
    default: { const x: never = s; return x; } // "error" 추가 시 오류
  }
}
```

<br>

### 4-3. 타입 연산의 결과 — 제외와 금지

`never`는 유니온에서 사라지고(`string | never` → `string`), 교차 타입에서는 전체를 삼킨다(`string & number` → `never`). 이 성질로 조건부 타입이 **"제외"를 표현**한다(`Exclude<"a" | "b", "a">`는 `"b"`, unit06 참고). 프로퍼티를 `never`로 선언해 **쓸 수 없게 만들 수도 있다.**

```typescript
type WithoutPassword = { name: string; password?: never };
const u: WithoutPassword = { name: "a", password: "1234" }; // 오류
```

> ⚠️ **흔한 오해**: "`never`는 반환하지 않는 함수에만 쓴다." 실제로는 좁히기 끝, 모순되는 교차 타입, 조건부 타입의 제외 분기에도 나타난다. 예상 못 한 곳에서 `never`가 보이면 서로 **모순되는 교차 타입**이나 **분기를 모두 소진한 좁히기**가 원인이다.
<br>

### 5. 유니온·교차에서의 동작

집합으로 보면 유니온(`|`)은 합집합, 교차(`&`)는 교집합이다. `unknown`은 전체 집합, `never`는 공집합이므로 결과가 정해진다. `any`는 집합이 아니므로 **양쪽에서 모두 `any`가 이긴다**(`never & any`만 `never`다).

| **식**             | **결과**  | **집합으로 설명**                  |
| ------------------ | --------- | ---------------------------------- |
| `string \| unknown` | `unknown` | 전체 ∪ A = 전체                    |
| `string & unknown` | `string`  | 전체 ∩ A = A                       |
| `string \| never`   | `string`  | A ∪ ∅ = A                          |
| `string & never`   | `never`   | A ∩ ∅ = ∅                          |
| `string \| any`     | `any`     | 집합 밖, 다른 멤버를 흡수          |
| `string & any`     | `any`     | 집합 밖, 다른 멤버를 흡수          |

`unknown` 규칙은 TypeScript 3.0 릴리스 노트에 "교차에서는 모든 것이 `unknown`을 흡수하고, 유니온에서는 `unknown`이 모든 것을 흡수한다"로 적혀 있다.

**유니온에 `any`가 섞이면** 자동완성과 검사가 사라진다. `type Id = string | any`는 그냥 `any`이고, `Promise<User | any>`는 `Promise<any>`와 같다. `JSON.parse` 결과나 `Record<string, any>`의 값이 섞여 들어오는 경우가 흔하다. 막는 방법은 세 가지다.

1. 가능한 타입을 직접 나열한다(`string | number`)
2. 모르는 부분은 `any` 대신 `unknown`으로 받아 좁힌다
3. 린트 규칙 `@typescript-eslint/no-redundant-type-constituents`로 `| any`처럼 다른 멤버를 덮는 유니온을 잡고, `no-explicit-any`로 명시적 `any` 사용 자체를 막는다

<br>

### 6. 제네릭과 함께 쓸 때

매개변수와 반환에 `any`·`unknown`을 직접 쓰면 입력과 출력의 타입 정보가 사라진다. 입력 타입과 출력 타입이 이어져야 하면 `T`를 쓴다(제약은 unit02 참고). 참고로 `T extends any`는 TypeScript 3.9 이전에는 `T`를 `any`처럼 취급해 `arg.foo`가 오류 없이 통과했지만, 3.9부터는 함수 안에서 `x`의 멤버에 자유롭게 접근할 수 없다(멤버 접근 면에서는 `extends unknown`과 같다).

<br>

### 7. 선택 기준 — 어떤 상황에 무엇을 쓰는가

| **상황**                                   | **선택**          | **이유**                                           |
| ------------------------------------------ | ----------------- | -------------------------------------------------- |
| **외부에서 들어온 값(JSON·API·`catch`)**   | **`unknown`**     | 사용 전 검증을 강제, 전염 없음                     |
| **JS 마이그레이션 중 임시 우회**           | `any` (최소 범위) | 빠르게 컴파일 통과 후 점진적으로 제거              |
| **입력을 받아 같은 타입으로 돌려주는 함수** | 제네릭 `<T>`      | `any`·`unknown`은 타입 관계를 잃음 (unit02 참고)   |
| **예외를 던지고 끝나는 함수의 반환**       | **`never`**       | 이후 코드가 도달 불가임을 컴파일러가 인식          |
| **`switch`의 완전성 보장·프로퍼티 금지**   | **`never`**       | 멤버 추가 시 오류로 누락 감지, 유니온에서 사라짐   |

같은 함수를 `any`로 쓴 `pickAny`와 제네릭으로 쓴 `pick`을 비교하면 차이가 분명하다. `pick`은 키를 `keyof T`로 제한하고 반환 타입을 `T[K]`로 이어 주므로 오타와 타입 손실을 모두 막는다.

```typescript
function pickAny(obj: any, key: string): any { return obj[key]; }              // 안티패턴

function pick<T, K extends keyof T>(obj: T, key: K): T[K] { return obj[key]; } // 개선
```

<br>

### 8. 정리 — 면접·실무 체크포인트

- **`any`**는 전염되고, **`unknown`**은 좁히기 전에는 쓸 수 없으며, **`never`**는 값이 없다
- `void`는 정상 종료하되 반환값이 없고, `never`는 **정상 종료 자체가 없다**
- 유니온에서 `unknown`은 전체를 흡수하고 `never`는 사라지며, `any`는 유니온·교차 양쪽에서 흡수한다(`never & any`만 예외로 `never`)
- 타입 관계를 보존하려면 **제네릭**(unit02), 외부 데이터는 **런타임 검증**(unit07)과 함께 쓴다
