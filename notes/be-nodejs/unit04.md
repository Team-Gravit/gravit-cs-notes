## 모듈 시스템

Node.js에는 원래부터 있던 **CommonJS(CJS)**와 ECMAScript 표준인 **ESM(ECMAScript Modules)**이 공존한다. CJS의 `require()`는 함수 호출이라 코드를 실행해 봐야 의존 관계를 알 수 있다. 그래서 번들러가 안 쓰는 코드를 걷어 내기 어렵고, 브라우저와 문법도 달랐다. ESM은 `import`/`export` 선언으로 의존 그래프를 실행 전에 확정해 이 문제를 풀었다. 최근 라이브러리가 ESM 전용으로 넘어가면서 두 시스템을 섞는 **상호운용(interop)** 오류가 실무에서 자주 터진다.

<br>

### 1. 두 시스템 한눈에 비교

| **항목**         | **CommonJS**                   | **ESM**                                    |
| ---------------- | ------------------------------ | ------------------------------------------ |
| **문법**         | `require()` / `module.exports` | `import` / `export`                        |
| **로딩 방식**    | **동기**, 실행 중 어디서나 호출 | **비동기**, 정적 선언 (동적은 `import()`)  |
| **바인딩**       | `exports` 객체 공유, 원시값은 대입할 때 복사 | **라이브 바인딩** (참조)                   |
| **순환 참조**    | 미완성 `exports` 객체를 받음   | 링킹 때 연결, 초기화 전 접근 시 오류       |
| **최상위 await** | 불가                           | 가능 (Node 14.8+)                          |
| **파일 정보**    | `__filename`, `__dirname`      | `import.meta.url` (`.dirname`은 20.11+)    |
| **strict mode**  | 선택                           | 항상                                       |
| **트리 셰이킹**  | 어려움                         | 가능 (정적 분석)                           |
| **생태계**       | 기존 패키지 대다수             | 최신 패키지의 표준, 브라우저와 동일        |

<br>

### 2. CommonJS의 동작 원리

Node.js는 각 파일을 **함수로 감싸서(module wrapper)** 실행한다. 그래서 파일 최상단 변수가 전역이 되지 않고, `require`·`module`·`__dirname`이 "그냥 있는" 것처럼 보인다. 사실은 이 함수의 **인자**다.

```javascript
// Node.js가 내부적으로 파일을 감싸는 형태
(function (exports, require, module, __filename, __dirname) {
  // 파일 내용
});
```

```javascript
// math.js
let count = 0;
function increment() { count++; }
module.exports = { count, increment };

// app.js
const math = require('./math');
math.increment();
console.log(math.count); // 0 — 내보낸 시점의 값이 복사됨
```

- **동기 로딩**: 파일을 읽고 실행한 뒤 `module.exports`를 즉시 반환한다. 조건문 안에서도 호출할 수 있다
- **캐시**: 한 번 로드한 모듈은 `require.cache`에 저장되어 같은 객체를 돌려준다. 모듈 스코프가 사실상 싱글톤이 된다
- **`exports`는 별칭**: `module.exports`를 가리키는 변수일 뿐이다

> ⚠️ `exports.foo = 1`은 동작하지만 `exports = { foo: 1 }`은 지역 변수만 바꾼다. 객체 전체를 내보낼 때는 `module.exports = {...}`를 쓴다.

<br>

### 3. ESM의 동작 원리

ESM 모듈은 함수로 감싸지 않는다. 주입받을 인자 자리가 없으니 `require`·`__dirname`도 없고, 모듈 정보는 `import.meta` 객체가 준다. strict mode가 기본이며 최상위 `this`는 `undefined`다.

`import`는 파일 최상단에서 문자열 경로로만 선언할 수 있다. 그래서 **ESM은 실행 전에 의존 그래프가 확정되어 순환 참조 감지와 트리 셰이킹이 가능하다.**

### 3-1. 3단계 로딩과 순환 참조

| **단계**   | **하는 일**                                                  | **이때 알 수 있는 것**                         |
| ---------- | ------------------------------------------------------------ | ---------------------------------------------- |
| **로딩**   | 구문 분석, `import`/`export` 선언을 모아 의존 그래프를 만듦  | 본문은 아직 실행되지 않음                      |
| **링킹**   | 바인딩을 만들고 연결. 함수 선언은 여기서 초기화됨            | 없는 이름을 import하면 실행 전에 오류로 잡힘   |
| **평가**   | 의존 모듈부터 차례로 본문 실행. `let`/`const`/`class`가 이때 초기화됨 | 최상위 `await` 사용 가능              |

모든 모듈이 링크된 뒤에야 평가가 시작된다. 그래서 `import` 선언은 코드 위치와 상관없이 호이스팅되고, 의존 모듈이 먼저 평가된다.

순환 참조에서 두 시스템이 갈린다. CJS는 아직 채워지지 않은 `exports` 객체를 받아 값이 `undefined`로 보이고, ESM은 초기화되지 않은 바인딩에 접근하는 순간 `ReferenceError`가 난다.

```javascript
// a.mjs (진입점)
import { b } from './b.mjs';
export const a = 1;

// b.mjs — a.mjs의 본문은 아직 실행 전
import { a } from './a.mjs';
console.log(a); // ReferenceError: Cannot access 'a' before initialization
export const b = 2;
```

`a`가 `function` 선언이었다면 링킹 때 이미 초기화되어 호출할 수 있다. 순환 자체가 곧 오류는 아니다. 초기화 전에 **값을 읽는 순간**만 오류다.

### 3-2. 라이브 바인딩

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-nodejs/unit04/binding-copy-vs-live.png" width="100%">

CJS에서 원시값은 `module.exports`에 대입한 시점의 값으로 고정되고, ESM은 내보낸 쪽 변수를 같이 본다. 두 번째 칸에서 `app.mjs`는 변수를 읽을 뿐이라 `count = 5`처럼 직접 바꿀 수 없다(읽기 전용).

```javascript
// math.mjs
export let count = 0;
export function increment() { count++; }

// app.mjs
import { count, increment } from './math.mjs';
increment();
console.log(count); // 1
```

<br>

### 4. 파일이 어느 시스템으로 해석되는가

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-nodejs/unit04/module-type-decision.png" width="100%">

- 가까운 `package.json`이 아예 없으면 `.js`는 CommonJS다
- **구문 감지**: `type`이 없는 `.js`에서 CJS로는 오류가 나는 구문(`import`/`export`, `import.meta`, 최상위 `await` 등)을 만나면 ESM으로 다시 해석한다. 21.1 / 20.10에서 플래그로 들어왔고 22.7 / 20.19부터 기본으로 켜져 있다. 동적 `import()`는 CJS에서도 유효한 문법이라 감지 대상이 아니다
- 패키지 제작자는 `package.json`의 `"exports"`에 `"import"`·`"require"` 조건을 두어 두 시스템에 각각 다른 진입점을 제공한다 (**듀얼 패키지**)
- TypeScript는 `tsconfig`의 `module`·`moduleResolution` 설정이 이 규칙과 맞물려야 한다. 소스는 `import`로 써도 컴파일 결과가 CJS일 수 있으니 출력물 기준으로 판단한다

<br>

### 5. 모듈을 찾는 규칙

### 5-1. `require()` 경로 형태별 탐색 순서

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-nodejs/unit04/require-resolution.png" width="100%">

- ①이 가장 먼저라서 `require('fs')`는 `node_modules/fs`가 있어도 항상 내장 모듈을 돌려준다. `node:fs`처럼 `node:` 접두사를 붙이면 내장 모듈임이 이름에서 분명해진다
- ②는 경로로 파일을 찾는다. `require('./utils')`는 `./utils` 파일 → `./utils/` 폴더 순으로 시도한다
- ③은 이름 뒤에 하위 경로를 붙일 수 있다. `require('lodash/fp')`는 `lodash` 패키지 안의 `fp`를 찾는다

ESM의 `import`는 같은 모양이지만 더 엄격하다. 상대·절대 경로에 **확장자를 반드시 써야** 하고(`'./utils.js'`), 폴더만 적어서 `index.js`를 찾아 주지도 않는다. 패키지 이름(bare specifier)은 ESM도 `node_modules`를 거슬러 올라가며 찾고 `"exports"`를 따른다.

### 5-2. 상위 폴더로 거슬러 올라가는 이유

모듈 파일이 놓인 폴더부터 시작해 루트까지 올라가며 각 폴더의 `node_modules`를 확인한다. 공식 문서가 밝히는 목적은 프로그램이 **의존성을 로컬화해 서로 충돌하지 않게** 하는 것이다. 패키지마다 자기 `node_modules`에 필요한 버전을 둘 수 있다.

- 앱은 `lodash@4`, 앱이 쓰는 라이브러리 A는 `lodash@3`이 필요하면 두 버전이 각자 가까운 `node_modules`에 공존한다. A 안의 `require('lodash')`는 가장 가까운 3을, 앱은 4를 본다
- 대가는 **같은 패키지의 사본이 둘 이상** 생긴다는 점이다. 서로 다른 파일이므로 각각 따로 로드되어 모듈 상태가 둘로 갈린다. 한쪽에서 만든 객체를 다른 쪽 클래스로 `instanceof` 검사하면 `false`가 나오는 식이다
- 어느 폴더에 무엇을 설치할지는 패키지 매니저의 몫이고, Node.js는 설치된 결과를 위 규칙대로 찾기만 한다

### 5-3. `main`과 `exports`

| **항목**           | **`main`**                              | **`exports`**                                     |
| ------------------ | --------------------------------------- | ------------------------------------------------- |
| **진입점**         | 하나                                    | 하위 경로별·조건별(`import`/`require`/`node`/`default`)로 여럿 |
| **내부 파일 접근** | `pkg/lib/x.js`처럼 경로를 알면 접근 가능 | 목록에 없는 경로는 `ERR_PACKAGE_PATH_NOT_EXPORTED` |
| **둘 다 있을 때**  | —                                       | 패키지 이름으로 불러올 때 `exports`가 우선        |

```json
{
  "name": "my-lib",
  "main": "./cjs/index.cjs",
  "exports": {
    ".": {
      "import": "./esm/index.mjs",
      "require": "./cjs/index.cjs"
    },
    "./package.json": "./package.json"
  }
}
```

- **이점**: 공개할 경로만 열어 내부 구조를 숨기고, 내부 파일 이름을 바꿔도 사용자가 깨지지 않는다. `import`/`require`로 서로 다른 파일을 줄 수 있다
- **주의 ①**: 조건은 위에서부터 먼저 맞는 것이 이긴다. 가장 구체적인 조건을 앞에, `default`는 마지막에 둔다
- **주의 ②**: 기존에 `pkg/lib/x.js`를 직접 가져다 쓰던 사용자는 `exports` 도입 순간 막힌다. 호환성이 깨지는 변경으로 다뤄야 한다. `package.json`도 열어 두지 않으면 `require('pkg/package.json')`이 실패한다
- **주의 ③**: 강한 보호는 아니다. 파일의 절대 경로로 직접 `require`하면 로드된다
- `main`은 `exports`를 모르는 오래된 도구를 위해 함께 둔다

<br>

### 6. 상호운용(Interop)

### 6-1. ESM에서 CommonJS 불러오기

ESM에서 CJS 모듈을 `import`하면 `module.exports` 전체가 **default export**로 들어온다.

```javascript
// legacy.cjs
module.exports = { parse() {}, version: '1.0' };

// app.mjs
import legacy from './legacy.cjs';        // module.exports 객체 전체
import { parse } from './legacy.cjs';     // 이름이 감지될 때만 가능
import * as ns from './legacy.cjs';       // ns.default === module.exports
```

ESM의 이름 있는 import는 링킹 때 이름이 확정돼야 한다. 그런데 CJS의 export는 실행해야 정해진다. 그래서 Node.js가 CJS 소스를 정적으로 훑어 export 이름을 짐작한다. 짐작이 맞으면 `{ parse }`가 동작하고, 반복문처럼 런타임에 계산되는 export는 놓쳐 `SyntaxError: Named export not found`가 난다. 이때는 default로 받아 구조 분해한다.

### 6-2. CommonJS에서 ESM 불러오기

- 전통적 방법은 **동적 `import()`**: `const mod = await import('esm-only-pkg')`. 비동기라 async 함수 안에서 쓴다
- **`require(esm)`**: Node **22.12 / 20.19 이상**에서는 플래그 없이 `require()`로 ESM을 동기 로드한다. 불러오는 모듈 그래프에 **최상위 await가 하나라도 있으면 `ERR_REQUIRE_ASYNC_MODULE`**이 나므로 그때는 `import()`를 쓴다
- 이보다 낮은 버전에서는 `ERR_REQUIRE_ESM`이 발생한다. "ESM 전용 패키지(chalk 5, node-fetch 3 등)를 CJS에서 require했더니 오류"가 이 상황이다

```javascript
// CJS 프로젝트에서 ESM 전용 패키지를 쓰는 두 가지 방법
async function main() {
  const { default: chalk } = await import('chalk'); // ① 어느 버전에서나 동작
  console.log(chalk.green('ok'));
}

// ② Node 22.12+ / 20.19+ : 최상위 await가 없는 ESM은 동기 require 가능
// const { default: chalk } = require('chalk');
```

> ⚠️ 상호운용 오류는 대부분 "누가 CJS이고 누가 ESM인지" 파악을 못 해서 생긴다. 오류가 나면 먼저 `package.json`의 `"type"`, 파일 확장자, 패키지의 `"exports"` 조건을 확인하고, 그다음 Node 버전을 본다.

### 6-3. ESM에서 사라진 변수 대체하기

`__filename`·`__dirname`·`require`는 2절의 wrapper 인자였다. ESM에는 wrapper가 없으니 같은 기능을 `import.meta`와 내장 모듈로 얻는다.

| **CJS**      | **ESM 대체**                                          | **비고**                                    |
| ------------ | ----------------------------------------------------- | ------------------------------------------- |
| `__filename` | `import.meta.filename`                                | 20.11+ / 21.2+, 이전은 `fileURLToPath` 사용 |
| `__dirname`  | `import.meta.dirname`                                 | 20.11+ / 21.2+                              |
| `require`    | `module.createRequire(import.meta.url)`               | CJS 전용 패키지 로드용                      |
| JSON `require` | `import x from './a.json' with { type: 'json' }`    | `with` 속성이 필수, default export만 있음   |

```javascript
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';
import { createRequire } from 'node:module';

const __filename = fileURLToPath(import.meta.url);
const __dirname = dirname(__filename);
const require = createRequire(import.meta.url);
```

`import.meta.url`은 경로가 아니라 `file:///app/src/main.mjs` 같은 **URL 문자열**이다. 그래서 `new URL(import.meta.url).pathname`으로 경로를 얻으면 공백이 `%20`으로 남고, Windows에서는 `C:\...`가 아니라 `/C:/...`가 된다. `fileURLToPath`가 퍼센트 인코딩 해제와 플랫폼별 경로 변환을 해 준다. 파일을 읽기만 한다면 `readFileSync(new URL('./data.txt', import.meta.url))`처럼 URL 객체를 `fs`에 그대로 넘겨도 된다.

JSON import는 22.12 / 20.18.3부터 실험 상태가 아니다.

<br>

### 7. 정적 구조와 트리 셰이킹

트리 셰이킹은 번들러가 **어떤 export가 어디서 쓰이는지** 실행 없이 알아내 안 쓰는 코드를 지우는 최적화다. 의존 관계가 코드를 읽는 것만으로 정해져야 가능하다.

| **방식**                 | **의존 관계가 정해지는 시점**              | **번들러 입장**                                          |
| ------------------------ | ------------------------------------------ | -------------------------------------------------------- |
| `import { a } from './x'` | 파싱 시점 (최상위, 문자열 경로)           | 어떤 이름을 쓰는지 알 수 있어 안 쓰는 export를 제거 가능 |
| `require('./x')`         | 함수가 실행될 때                           | `if` 안에서 호출될 수 있고 인자도 변수일 수 있어 단정 불가 |
| `import(경로 표현식)`    | 표현식이 계산될 때                         | 대상 파일을 특정할 수 없어 최적화 혜택이 사라짐          |

CJS는 export가 실행 중에 만들어지는 객체라는 점도 걸린다. `module.exports`가 객체 하나이고 내용이 실행 중에 채워지므로, 그 객체의 어떤 프로퍼티가 안 쓰이는지 증명하기 어렵다.

> 💡 "왜 ESM은 정적이어야 하는가"에는 **트리 셰이킹과 순환 참조 처리**로 답한다. 실행 전에 의존 그래프와 export 이름이 확정되기 때문에 안 쓰는 export를 제거하고, 순환 구조에서도 바인딩을 미리 연결하며, 없는 이름 import를 실행 전에 잡을 수 있다.

<br>

### 8. 동적 import()

`import()`는 **함수처럼 호출하는 표현식**으로, Promise를 반환하며 CJS·ESM 어디서나 쓸 수 있다.

```javascript
// 조건부·지연 로딩: 무거운 모듈을 필요할 때만 읽어 부팅 시간을 줄임
async function exportPdf(doc) {
  const { PDFDocument } = await import('pdf-lib'); // 처음 호출 때 한 번만 로드
  return PDFDocument.create(doc);
}

// 플러그인 패턴: 경로를 런타임에 결정
const plugin = await import(`./plugins/${name}.mjs`);
plugin.default.register(app);
```

- 쓰임: **지연 로딩**(콜드 스타트 단축), 런타임 조건에 따른 **선택적 로딩**, CJS에서 **ESM 전용 패키지** 사용, 번들러의 **코드 스플리팅** 지점
- 반환값은 모듈 네임스페이스 객체라 `default`를 명시적으로 꺼내야 한다

<br>

### 9. 흔한 오해

| **오해**                         | **실제**                                                                                   |
| -------------------------------- | ------------------------------------------------------------------------------------------ |
| `.js`는 항상 CommonJS다          | 가까운 `package.json`의 `"type": "module"`이면 ESM이다. `type`이 없어도 구문 감지로 ESM이 될 수 있다 |
| `import`로 썼으니 ESM이다        | TypeScript 같은 도구가 CJS로 컴파일할 수 있다. 실행되는 출력물 기준으로 판단한다           |
| `import`는 쓴 줄에서 `require`처럼 실행된다 | `import` 선언은 호이스팅되고 의존 모듈이 먼저 평가된다. 본문 중간에서 실행되지 않는다 |
| CJS에서 ESM은 `await import()`만 된다 | 22.12 / 20.19부터 최상위 await 없는 ESM은 `require()`로도 불러온다                  |

<br>

### 10. 정리

- 파일 종류는 **확장자 → `"type"` → 구문 감지** 순, 모듈 위치는 **코어 → 경로 → `node_modules` 상향 탐색** 순으로 정해진다
- ESM → CJS는 `module.exports`가 default로, CJS → ESM은 `import()` 또는 `require(esm)`(22.12 / 20.19+)로 넘나든다
- 모듈 캐시 때문에 모듈 스코프 상태가 프로세스 전체에서 공유되는 점은 메모리 누수(unit09)와 NestJS 싱글톤(unit06) 이해의 기초가 된다
