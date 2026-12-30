## 인터페이스와 타입 별칭

객체의 모양을 정의하는 두 문법 **인터페이스(`interface`)**와 **타입 별칭(`type`)**은 대부분 바꿔 쓸 수 있지만, 두 상황에서 갈린다. Express의 `Request`처럼 **라이브러리가 선언한 타입에 내 필드를 덧붙여야 할 때**는 같은 이름의 `interface`를 한 번 더 선언하는 방법(선언 병합)뿐이고, `string | number`처럼 **유니온·튜플·타입 연산 결과에 이름을 붙여야 할 때**는 `type`뿐이다. 여기에 확장 중 충돌이 드러나는 시점이 달라 선택 기준이 생긴다.

<br>

### 1. 공통점 — 객체 타입을 정의하는 두 방법

```typescript
interface UserI {
  id: number;
  name: string;
  greet(): string;
}

type UserT = {
  id: number;
  name: string;
  greet(): string;
};

// 구조가 같으므로 서로 대입 가능 (구조적 타이핑, unit01 참고)
const a: UserI = { id: 1, name: "김철수", greet: () => "안녕" };
const b: UserT = a;
```

- 둘 다 객체·함수 타입, 제네릭, `readonly`, 선택적 프로퍼티(`?`), 인덱스 시그니처를 표현할 수 있다
- 둘 다 런타임 코드로 남지 않는다 (타입 소거, unit07 참고)

<br>

### 2. 차이 ① — 표현 범위

| **표현**                           | **`interface`** | **`type`**         |
| ---------------------------------- | --------------- | ------------------ |
| **객체 모양**                      | O               | O                  |
| **유니온·교차·튜플·원시 타입 별칭** | **X**           | **O**              |
| **매핑·조건부·템플릿 리터럴 타입** | **X**           | **O**              |
| **선언 병합**                      | **O**           | **X**              |
| **확장**                           | `extends`       | `&`로 대체         |

이 구분은 문법 구조에서 나온다. `interface X { ... }`는 `=`로 타입 식을 받지 않고 중괄호 안에 멤버를 선언한다. `type X = ...`의 우변에는 타입 식을 쓸 수 있고, 별칭은 그 식에 이름을 붙일 뿐이다. 그래서 유니온·조건부·매핑 타입에는 `type`을 쓴다.

```typescript
type ID = string | number;                       // 유니온
type Point = [number, number];                   // 튜플
type Keys = keyof UserT;                         // "id" | "name" | "greet" (타입 연산 결과)
type Flags<T> = { [K in keyof T]: boolean };     // 매핑 타입
type IsStr<T> = T extends string ? true : false; // 조건부 타입
type EventName = `on${Capitalize<string>}`;      // 템플릿 리터럴 타입

interface Bad = string | number;                 // 오류 — interface는 =로 타입 식을 받지 않는다
```

**인터페이스도 타입 연산의 입력으로는 쓴다.** 연산 결과가 `type`으로 나올 뿐이다. API 응답을 `interface`로 정의해 두고 일부 필드만 고르거나 전부 선택적으로 만들 때 이렇게 한다. (유틸리티 타입은 unit06 참고)

```typescript
interface UserRes { id: number; name: string; email: string }

type UserPreview = Pick<UserRes, "id" | "name">; // 일부 필드만 선택
type UserPatch = Partial<UserRes>;                // 전부 선택적으로
interface Draft extends Partial<UserRes> {}       // 객체 타입에 대한 extends 예시
```

> ⚠️ `interface`는 **멤버를 정적으로 알 수 있는 객체 타입**만 `extends`한다. 유니온처럼 멤버를 정적으로 알 수 없는 타입은 `extends`할 수 없어 오류가 난다. 이런 합성은 `type`과 `&`로 해야 한다.

<br>

### 3. 멤버 수식어 — `?`와 `readonly`

| **수식어**   | **역할**                              | **쓰는 곳**                                        |
| ------------ | ------------------------------------- | -------------------------------------------------- |
| **`?`**      | 프로퍼티가 없어도 된다. 읽으면 `T \| undefined` | 선택 옵션, 부분 수정 요청, 응답에 없을 수 있는 필드 |
| **`readonly`** | 대입 금지                           | `id`처럼 생성 후 바뀌면 안 되는 값, 설정 객체       |

```typescript
interface Profile {
  readonly id: number;   // 생성 후 바꾸지 않는다
  nickname: string;
  age?: number;          // 키가 없어도 된다
}
const p: Profile = { id: 1, nickname: "철수" };  // age 생략 OK
p.id = 2;                                         // 오류 — 읽기 전용
```

**`age?: number`와 `age: number | undefined`는 다르다.** 앞은 키 자체를 생략할 수 있고, 뒤는 키를 반드시 적되 값이 `undefined`여도 된다.

```typescript
interface A { age?: number }
interface B { age: number | undefined }
const a: A = {};                  // OK — 키 생략
const b: B = {};                  // 오류 — 'age'가 없음
const b2: B = { age: undefined }; // OK
```

컴파일러 옵션 `exactOptionalPropertyTypes`를 켜면 `age?: number`에 `undefined`를 대입하는 것도 오류가 되어 "키가 없음"과 "값이 `undefined`"가 엄격히 구분된다. `undefined`도 허용하려면 `age?: number | undefined`로 적는다.

**`readonly`는 컴파일 타임에만 작동한다.** JS 출력에는 흔적이 없고, 타입 검사 중에만 대입을 막는다. 값이 실제로 바뀌는 경우는 두 가지다.

```typescript
const writable: { id: number } = { id: 1 };
const view: { readonly id: number } = writable; // 허용 — 호환성 검사는 readonly 여부를 보지 않는다
writable.id++;                                  // view.id도 2가 된다 (별칭을 통한 변경)
(view as { id: number }).id = 9;                // 단언·any로 우회하면 막지 못한다
```

> ⚠️ `readonly`는 프로퍼티 **재대입**만 막고 내부 객체의 변경은 막지 못한다. 런타임에도 막으려면 JS의 `Object.freeze` 같은 별도 수단이 필요하다.

<br>

### 4. 차이 ② — 확장 방식: `extends` vs 교차 타입 `&`

인터페이스는 **`extends`**, 타입 별칭은 **교차 타입(`&`)**으로 확장한다. 인터페이스가 타입 별칭을 `extends`하거나 타입 별칭이 인터페이스를 `&`로 결합하는 혼합도 된다.

```typescript
interface Animal { name: string }

interface Dog extends Animal { bark(): void }   // 인터페이스 확장
type Cat = Animal & { meow(): void };           // 교차 타입

interface Puppy extends Dog, Cat {}             // 여러 타입 동시 확장, 혼합 가능
```

같은 이름의 프로퍼티가 **호환되지 않는 타입**으로 겹칠 때 두 방식은 반응이 다르다. 이것이 가장 중요한 실무 차이다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-typescript/unit05/extends-vs-intersection.png" width="100%">

그림에서 볼 것은 **오류가 나는 줄**이다. `extends`는 확장하는 선언에서 바로 알려 주고, `&`는 선언을 통과시킨 뒤 값을 쓰는 곳에서 `never` 오류로 나타난다.

```typescript
interface Base { value: string }

interface Ext extends Base {
  value: number; // 오류 — 'value' 형식이 'Base'의 같은 속성과 호환되지 않음
}

type Mixed = Base & { value: number };  // 선언은 통과 — value는 string & number = never
const m: Mixed = { value: 1 };          // 여기서야 오류 — number를 never에 대입 불가
```

`&`는 두 타입의 프로퍼티를 합집합으로 계산한 객체 타입을 만든다. 충돌이 있을 때 `&`의 결과는 두 가지다. 충돌한 프로퍼티의 타입은 `never`로 계산될 수 있다. 리터럴 타입으로 구분되는 판별 프로퍼티(`kind: "circle"`과 `kind: "square"`)가 충돌하면 **교차 타입 전체**가 `never`로 줄어든다(TS 3.9부터).

> ⚠️ 교차 타입의 충돌은 선언 시점이 아니라 사용 시점에 발견되고 메시지도 "`never`에 대입할 수 없다"는 식이라 원인을 찾기 어렵다. 합성 코드에서 정체불명의 `never`가 나오면 교차 타입의 프로퍼티 충돌을 먼저 의심한다.

<br>

### 5. 차이 ③ — 선언 병합(Declaration Merging)

**같은 이름의 인터페이스를 여러 번 선언하면 하나로 합쳐진다.** 타입 별칭은 같은 이름을 두 번 선언하면 중복 식별자 오류다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-typescript/unit05/declaration-merging.png" width="100%">

```typescript
interface Config { host: string }
interface Config { port: number }
const cfg: Config = { host: "localhost", port: 3000 }; // 두 선언이 합쳐짐

type Alias = { a: 1 };
type Alias = { b: 2 };          // 오류 — 'Alias' 식별자가 중복되었습니다.
```

**병합 규칙**

| **대상**             | **규칙**                                                                   |
| -------------------- | -------------------------------------------------------------------------- |
| **프로퍼티**         | 합집합이 된다. 같은 이름은 타입이 같아야 하고, 다르면 오류                 |
| **같은 이름의 메서드** | 오버로드로 쌓이고 **나중에 선언된 쪽이 앞**에 온다. 단, 매개변수가 문자열 리터럴 하나인 시그니처는 맨 위로 올라간다 |
| **범위**             | 같은 스코프(모듈 또는 전역)에서만 합쳐진다. 모듈 파일에서 전역 타입을 확장하려면 `declare global { ... }`가 필요하다 |

전역 `Window`에 필드를 붙이는 것도 같은 원리다. 스크립트 파일에서 `interface Window { myAppVersion: string }`를 선언하면 `lib.dom.d.ts`의 `Window`와 병합되고, 모듈 파일에서는 `declare global { interface Window { ... } }`로 감싸야 한다.

라이브러리 타입을 확장하는 전형적인 형태(모듈 보강, Module Augmentation)는 다음과 같다.

```typescript
import "express";

declare module "express-serve-static-core" {
  interface Request {
    user?: { id: number; role: string }; // 미들웨어가 채워 넣는 필드
  }
}
```

> 💡 선언 병합은 **라이브러리 사용자가 타입을 확장하는 공식 통로**다. Express의 `Request`, Vue의 `ComponentCustomProperties`, styled-components의 `DefaultTheme`가 모두 사용자가 병합으로 채우도록 인터페이스로 선언되어 있다. 반대로 **내 타입이 외부에서 몰래 바뀌는 것을 막고 싶다면** 타입 별칭이 안전하다.

<br>

### 6. 그 밖의 실무 차이

| **항목**                   | **`interface`**                                | **`type`**                                         |
| -------------------------- | ---------------------------------------------- | -------------------------------------------------- |
| **컴파일러 성능**          | 인터페이스 사이의 타입 관계가 캐시된다         | 교차 타입은 전체로는 캐시되지 않는다               |
| **암시적 인덱스 시그니처** | 없음 — `Record<string, unknown>`에 대입 **불가** | 있음 — 객체 리터럴 타입 별칭은 대입 가능          |

성능 행의 근거는 TypeScript 위키의 성능 가이드다. 인터페이스는 충돌을 탐지하는 **하나의 평평한 객체 타입**을 만들어 `extends`를 교차 타입보다 권장한다.

```typescript
interface Point { x: number; y: number }
type PointT = { x: number; y: number };

function log(obj: Record<string, unknown>) {}
declare const p: Point;
declare const pt: PointT;
log(pt); // OK — 타입 별칭은 암시적 인덱스 시그니처를 가짐
log(p);  // 오류 — 인터페이스는 암시적 인덱스 시그니처를 갖지 않음
```

> 💡 인터페이스가 `Record<string, unknown>`에 대입되지 않는 이유는 선언 병합과 연결된다. **다른 파일에서 병합되어 호환되지 않는 프로퍼티가 추가될 수 있으므로** 컴파일러가 "모든 키가 `unknown`"이라고 단정하지 못한다. 타입 별칭은 닫혀 있어 단정할 수 있다.

<br>

### 7. `implements` — 클래스가 지키는 계약

`class C implements I`는 **클래스가 `I`의 모양을 만족하는지 검사**하라는 선언이다. 만족하지 않으면 클래스 선언에서 오류가 난다. 대상은 인터페이스와 객체 타입 별칭이며, 멤버를 정적으로 알 수 없는 **유니온 별칭은 `implements`할 수 없다**(TS2422).

```typescript
interface Logger { log(msg: string): void }

class ConsoleLogger implements Logger {  // 계약 확인
  log(msg: string) { console.log(msg); }
}
class Broken implements Logger {}        // 오류 — 'log'가 없음
```

`implements`는 **검사만 하고 클래스의 타입을 바꾸지 않는다.** 인터페이스의 선택적 프로퍼티를 `implements`해도 그 프로퍼티는 클래스에 생기지 않는다. 그래서 컴파일 후에는 아무 흔적도 남지 않는다(인터페이스가 소거되므로).

| **항목**           | **`implements 인터페이스`**         | **`extends 추상 클래스`**              |
| ------------------ | ----------------------------------- | -------------------------------------- |
| **제공하는 것**    | 모양 검사만. 구현은 하나도 주지 않는다 | 모양과 구현(메서드 본문·필드)을 상속   |
| **런타임 존재**    | 없음 — `instanceof` 불가            | JS 클래스로 남아 `instanceof` 가능     |
| **개수**           | 여러 개 가능                        | 하나만 상속                            |

런타임에 객체가 인터페이스를 만족하는지 확인하려면 컴파일러가 아닌 **코드로 직접 검사**해야 한다. 값을 직접 살펴 판별하는 타입 서술 함수는 unit03, 외부 입력을 검증하는 방법은 unit07을 참고한다.

<br>

### 8. 선택 기준

| **상황**                                         | **권장**        | **이유**                                       |
| ------------------------------------------------ | --------------- | ---------------------------------------------- |
| **객체 모양 정의 (특히 공개 API·라이브러리)**    | **`interface`** | 확장·병합 가능, 이름으로 표시, 타입 관계 캐시  |
| **유니온·튜플·원시 타입·함수 시그니처에 이름 붙이기** | **`type`**      | 함수 시그니처는 `type`이 간결하고, 나머지는 인터페이스로 표현 불가 |
| **매핑·조건부·템플릿 리터럴 등 타입 연산 결과**  | **`type`**      | 인터페이스로 표현 불가                         |
| **외부 라이브러리 타입 확장**                    | **`interface`** | 선언 병합·모듈 보강이 유일한 수단              |
| **외부에서 변경되면 안 되는 닫힌 타입**          | **`type`**      | 병합이 불가능해 의도치 않은 확장 차단          |
| **상속 계층이 있는 도메인 모델**                 | **`interface`** | `extends`가 충돌을 선언 시점에 잡음            |

> ⚠️ **흔한 오해**: "`interface`가 `type`의 상위 호환이니 `interface`만 쓰면 된다", 혹은 반대로 "`type`이 더 강력하니 `interface`는 필요 없다". 둘 다 틀리다. 유니온·튜플·조건부는 `type`만 되고, 병합·충돌 조기 탐지·캐시는 `interface` 쪽 이점이다. 핸드북은 "`interface`로 시작해서 `type`의 기능이 필요할 때 `type`을 쓰라"는 휴리스틱을 제시하며, 팀 컨벤션을 통일하는 것이 가장 중요하다. 모든 것을 `type`으로 통일하는 것도 합리적인 선택이며, 선언 병합이 필요한 곳(라이브러리 타입 확장)만 `interface`를 쓰면 된다.

**interface에 의존하는 설계**는 `implements`와 이어진다. 소비하는 쪽이 구체 클래스 대신 인터페이스를 받으면 구현을 갈아 끼울 수 있다.

```typescript
class OrderService {
  constructor(private logger: Logger) {}  // 구체 클래스가 아니라 계약에 의존
}
new OrderService(new ConsoleLogger());    // 운영
new OrderService({ log() {} });           // 테스트 — 모양만 맞으면 가짜 객체를 넣을 수 있다
```

구조적 타이핑이라 가짜 객체에 `implements`를 적을 필요도 없다. 반대로 **구현이 하나뿐이고 교체할 지점도 없는데** 클래스마다 1:1로 인터페이스를 만들면 선언 두 곳을 함께 고쳐야 한다. 또 같은 이름의 인터페이스는 오류 없이 병합되므로 이름이 겹치면 의도치 않게 합쳐진다. 인터페이스는 **구현을 바꿔 끼우는 경계**(외부 시스템, 테스트 대역)에 둔다.

<br>

### 9. 정리 — 면접·실무 체크포인트

- **표현 범위**: `interface`는 `=`로 타입 식을 받지 않고 멤버를 선언하며, `type`은 어떤 타입 식에도 이름을 붙인다. 매핑·조건부 타입은 `type`만 되지만 `Pick<UserRes, ...>`처럼 인터페이스를 **입력**으로 받을 수는 있다
- **확장**: `interface extends`는 충돌을 선언 시점에, `type &`는 사용 시점에 `never`로 드러낸다
- **선언 병합**: `interface`만 가능하다. 라이브러리 타입 확장의 표준 수단이자 닫힌 타입에는 단점이다
- **`?`와 `readonly`**: `age?: number`는 키 생략, `age: number | undefined`는 값만 `undefined`다. `readonly`는 컴파일 타임 검사일 뿐이다
- **`implements`**: 모양 검사만 하고 런타임에 남지 않는다. 런타임 확인은 직접 작성하는 검사 코드가 필요하다
