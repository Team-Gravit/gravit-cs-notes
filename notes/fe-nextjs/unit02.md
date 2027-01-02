## 서버·클라이언트 컴포넌트 경계

서버 컴포넌트(RSC) 이전에는 모든 컴포넌트 코드가 JS로 브라우저에 내려와 실행됐고, 데이터도 브라우저가 API를 불러 와야 했다. App Router는 컴포넌트를 기본적으로 **서버에서 한 번 실행**하고 결과만 보낸다. 브라우저 JS가 줄고 DB·비밀 키에 직접 닿는 대신, 파일 최상단에 `"use client"`를 선언한 모듈부터는 **클라이언트 컴포넌트**가 된다.

이 경계가 어디까지 번지는지, 경계를 넘는 값에 어떤 제약이 있는지 알아야 "왜 이 훅이 서버 컴포넌트에서 안 되는가", "왜 이 함수를 props로 넘기면 에러가 나는가"를 설계 단계에서 피할 수 있다. (Next.js 16 공식 문서 기준)

<br>

### 1. 두 종류의 컴포넌트가 하는 일

| **항목**           | **서버 컴포넌트 (기본값)**                       | **클라이언트 컴포넌트 (`"use client"`)**            |
| ------------------ | ------------------------------------------------ | --------------------------------------------------- |
| **실행 위치**      | **서버에서만** 실행 (빌드 시 또는 요청 시)       | 서버에서 **1회 사전 렌더링** + 브라우저에서 실행    |
| **번들 포함 여부** | 클라이언트 JS 번들에 **포함되지 않음**           | 번들에 포함되어 브라우저로 전송됨                   |
| **가능한 작업**    | DB·파일 시스템 접근, 비밀 키 사용, `async/await` | `useState`·`useEffect`, 이벤트 핸들러, 브라우저 API |
| **쓸 수 없는 것**  | 상태, 이펙트, 이벤트 핸들러, 브라우저 API        | 서버 전용 API(DB·비밀 키)                           |
| **출력물**         | HTML + **RSC 페이로드**(직렬화된 트리)           | HTML(사전 렌더링) + 하이드레이션용 JS               |

서버 컴포넌트에서 `useState`·`useEffect`·`onClick`·`window`를 쓸 수 없는 이유는 서버에서 한 번 실행되고 끝나기 때문이다. 브라우저에서 다시 렌더링되지 않으니 상태 변화에 반응할 일도, 이벤트를 받을 DOM도, 이펙트를 실행할 브라우저도 없다.

> 💡 "클라이언트 컴포넌트는 브라우저에서만 실행된다"는 흔한 오해다. 클라이언트 컴포넌트도 **서버에서 한 번 HTML로 사전 렌더링**된 뒤 브라우저에서 하이드레이션(unit07 참고)된다. `window` 접근 코드가 서버에서 터지는 이유가 이것이다.

RSC 페이로드는 서버 컴포넌트의 렌더 결과, 클라이언트 컴포넌트가 들어갈 자리 표시와 JS 파일 참조, 서버에서 클라이언트로 넘긴 props를 담은 직렬화된 트리다.

<br>

### 2. `"use client"`의 전파 범위

### 2-1. 파일이 아니라 "모듈 그래프의 경계"를 선언한다

`"use client"`는 "이 컴포넌트를 클라이언트에서 실행하라"가 아니라, **"이 모듈과 여기서 import하는 모듈은 클라이언트 번들에 포함하라"**는 선언이다. 하위 모듈은 지시자가 없어도 클라이언트 쪽으로 평가된다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/fe-nextjs/unit02/client-boundary-graph.png" width="100%">

- 지시자는 **경계에 있는 파일에만** 쓴다. 그 아래 파일마다 반복할 필요가 없다.
- 코드 전체가 클라이언트로 간다. 컴포넌트만이 아니라 `formatDate` 같은 유틸 함수도 같다.
- 한 모듈이 서버 코드에서도 클라이언트 코드에서도 import되면 **양쪽에서 각각 평가**된다(공유 모듈).

<br>

### 2-2. 경계는 "import"로만 번진다 — children 패턴

클라이언트 컴포넌트가 서버 컴포넌트를 **import하면** 그 모듈은 클라이언트 모듈 그래프에 들어간다. 서버 컴포넌트로 남지 않는다. 그래서 서버 전용 코드가 클라이언트에서 실행되는 문제가 생긴다.

- `server-only`를 import한 모듈이면 빌드 단계에서 에러가 난다.
- 없으면 코드가 클라이언트 번들에 들어가고, 비밀 환경 변수는 빈 문자열이 되어 조용히 오동작한다(7절).
- `async` 서버 컴포넌트였다면 `async` 클라이언트 컴포넌트가 되어 에러가 난다(7절).

```tsx
// ❌ 안티패턴: 클라이언트 컴포넌트가 서버 전용 컴포넌트를 import
"use client";
import { ServerOnlyList } from "./server-only-list"; // 클라이언트 그래프로 편입

export function Panel() {
  return <div><ServerOnlyList /></div>;
}
```

```tsx
// ✅ 개선: 서버 컴포넌트는 children으로 "구멍"에 끼워 넣는다
"use client";
import { useState } from "react";

export function Panel({ children }: { children: React.ReactNode }) {
  const [open, setOpen] = useState(true);
  return (
    <div>
      <button onClick={() => setOpen((v) => !v)}>토글</button>
      {open && children}
    </div>
  );
}

// app/page.tsx (서버 컴포넌트)
// <Panel><ServerOnlyList /></Panel>
```

| **단계** | **일어나는 일**                                                              |
| -------- | ---------------------------------------------------------------------------- |
| **1**    | 서버 컴포넌트 `Page`가 `<ServerOnlyList />`를 서버에서 먼저 렌더링한다       |
| **2**    | 그 결과(React 엘리먼트)가 `Panel`의 `children` props로 RSC 페이로드에 담긴다 |
| **3**    | `Panel`은 받은 결과를 자리에 끼우기만 한다. `ServerOnlyList` 코드는 번들에 없다 |

`children`으로 받은 컴포넌트는 `Panel`의 모듈 그래프에 들어가지 않는다. 그래서 `Panel`의 state가 바뀌어 다시 그려져도 서버 컴포넌트는 다시 실행되지 않는다.

> 💡 "서버 컴포넌트는 클라이언트 컴포넌트를 import할 수 있지만, 클라이언트 컴포넌트는 서버 컴포넌트를 import할 수 없다. 대신 children으로 받는다"로 기억하면 대부분의 상황에 대응할 수 있다.

<br>

### 2-3. 서드파티 라이브러리는 래퍼로 감싼다

`useState`를 쓰지만 `"use client"`가 없는 라이브러리를 서버 컴포넌트에서 바로 쓰면 에러가 난다. 서버 컴포넌트에서는 훅이 있는 모듈인지 알 수 없기 때문이다. 얇은 래퍼 파일에 지시자를 붙이면 라이브러리가 그 **클라이언트 모듈 그래프 안으로** 들어가 동작한다.

```tsx
// app/carousel.tsx
"use client";
import { Carousel } from "acme-carousel";
export default Carousel;
```

- 라이브러리와 그 의존성 **전체가 클라이언트 번들**에 들어간다. 큰 라이브러리일수록 비용이 크다.
- 서버 컴포넌트가 래퍼에 넘기는 props도 3절의 직렬화 제약을 받는다. 렌더 콜백 같은 함수 props는 넘길 수 없다.
- 라이브러리를 만드는 쪽이 진입점에 `"use client"`를 달아 두면 사용자가 래퍼를 만들지 않아도 된다.

<br>

### 3. 직렬화 제약 — 경계를 넘는 props의 조건

서버 컴포넌트가 클라이언트 컴포넌트에 넘기는 props는 RSC 페이로드에 담겨 네트워크로 전달된다. 그래서 React가 **직렬화할 수 있는 값**이어야 한다. JSON보다 지원 범위는 넓다.

| **분류**                 | **예시**                                              | **경계 통과**          |
| ------------------------ | ----------------------------------------------------- | ---------------------- |
| **원시값·배열·일반 객체** | `string`, `number`, `boolean`, `null`, `bigint`, `{}` | **가능**               |
| **내장 컬렉션·날짜**     | `Date`, `Map`, `Set`, `TypedArray`                    | **가능**               |
| **JSX**                  | `<ServerComp />`, `children`                          | **가능**               |
| **Promise**              | `fetch(...).then((r) => r.json())` (이행된 값도 직렬화 가능해야 함. 클라이언트에서 `use()`로 언랩) | **가능**               |
| **서버 액션**            | `"use server"` 함수                                   | **가능** (참조로 전달) |
| **일반 함수·클래스 인스턴스** | `() => {}`, `new UserModel()`                    | **불가**               |

- **함수가 불가한 이유**: 페이로드는 값을 데이터로 옮기는 형식이다. 함수 본문은 서버 모듈 안에 있어서 값으로 옮길 수 없다. 서버 액션은 본문이 아니라 **참조 ID**만 전달해 이 문제를 피한다(unit06 참고).
- **클래스 인스턴스가 불가한 이유**: 데이터는 옮겨도 메서드가 달린 프로토타입은 클라이언트에 없다. 일반 객체로 바꿔 넘긴다.
- 전역 레지스트리에 등록한 `Symbol.for`는 되지만 `Symbol()`은 안 된다.

```tsx
// ❌ 서버 컴포넌트가 일반 함수를 props로 전달
// Error: Functions cannot be passed directly to Client Components
export default function Page() {
  return <SortableList onSort={(a, b) => a.localeCompare(b)} />;
}

// ✅ 정렬 "방식"을 값으로 넘기고, 함수는 클라이언트에서 정의
export default function Page() {
  return <SortableList sortBy="name" />;
}
```

<br>

### 4. 경계를 어디에 둘 것인가

### 4-1. 최대한 잎(leaf)으로 내리기

경계를 트리 위쪽에 두면 그 아래 전체가 클라이언트 번들로 들어간다. 상호작용이 필요한 **최소 단위**만 클라이언트로 분리한다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/fe-nextjs/unit02/boundary-position.png" width="100%">

- 데이터 페칭·마크다운 변환·날짜 포맷팅처럼 **상호작용 없는 로직은 서버에 남긴다**.
- 큰 글 본문(`Article`)은 서버에 남으면 번들에 0바이트로 기여한다.

<br>

### 4-2. Context Provider는 어디에 두는가

서버 컴포넌트에서는 `createContext`·`useContext`를 쓸 수 없다(공식 문서: "React context is not supported in Server Components"). 서버 컴포넌트는 서버에서(빌드 시 또는 요청 시) 렌더링되어 직렬화되고 브라우저에서 다시 렌더링되지 않는다. 값이 바뀌면 구독자를 다시 그리는 Context의 전제가 성립하지 않는다.

Provider는 **`children`을 받는 클라이언트 컴포넌트**로 따로 만들고, 서버 컴포넌트인 레이아웃에서 필요한 부분만 감싼다.

```tsx
// app/theme-provider.tsx
"use client";
import { createContext } from "react";
export const ThemeContext = createContext("light");

export default function ThemeProvider(
  { children, theme }: { children: React.ReactNode; theme: string }
) {
  return <ThemeContext.Provider value={theme}>{children}</ThemeContext.Provider>;
}

// app/layout.tsx (서버 컴포넌트) — <html>이 아니라 children만 감싼다
// <body><ThemeProvider theme="dark">{children}</ThemeProvider></body>
```

- 레이아웃 전체를 클라이언트로 만들지 않는다. Provider는 **가능한 한 깊이** 두어야 정적인 서버 부분을 Next.js가 최적화할 수 있다.
- `{children}`은 서버에서 렌더링된 결과이므로 Provider 안에 있어도 서버 컴포넌트로 남는다(2-2).
- 서버에서 가져온 초기값(로그인 사용자 등)은 위처럼 **props로 Provider에 넘긴다**. 값을 쓰는 쪽은 클라이언트 컴포넌트뿐이다.

<br>

### 4-3. 서버 컴포넌트끼리 같은 데이터를 공유할 때

Context가 없으니 서버 컴포넌트는 **필요한 곳에서 직접 데이터 함수를 호출**한다. 같은 함수를 여러 컴포넌트가 불러도 한 번의 렌더링 안에서는 중복 실행되지 않도록 React `cache`로 감싸 두는 방식을 쓴다(unit04 참고).

<br>

### 5. 상호작용 뒤 서버 데이터 다시 그리기

클라이언트는 서버 컴포넌트를 직접 다시 실행할 수 없어서, 서버에 새 RSC 페이로드를 요청해 받아 오는 방식으로만 갱신한다. `router.refresh()`는 서버 컴포넌트를 다시 렌더링하되 영향받지 않은 클라이언트 컴포넌트의 state와 스크롤 위치는 유지하고, 서버 캐시는 무효화하지 않는다. 캐시를 비우는 방법은 unit05, 서버 액션으로 변경한 뒤 화면까지 갱신하는 흐름은 unit06을 참고한다.

<br>

### 6. 브라우저 전용 API와 사전 렌더링

클라이언트 컴포넌트도 서버에서 사전 렌더링되므로 `window`·`localStorage`를 렌더 중에 읽으면 서버에서 `ReferenceError`가 난다. 브라우저에서만 읽도록 옮기는 방법과 하이드레이션 미스매치는 unit07을 참고한다.

<br>

### 7. 자주 만나는 증상과 원인

| **증상**                                        | **원인**                                   | **해결**                                   |
| ----------------------------------------------- | ------------------------------------------ | ------------------------------------------ |
| **서버 컴포넌트에서 `useState`가 안 된다는 에러** | 서버 컴포넌트에서 훅 사용                  | 상호작용 부분만 분리해 `"use client"` 선언 |
| **함수를 클라이언트 컴포넌트에 직접 넘길 수 없다는 에러** | 일반 함수를 props로 전달           | 값으로 대체하거나 서버 액션으로 변경       |
| **`window is not defined`**                     | 사전 렌더링 중 브라우저 API 접근           | 브라우저에서만 읽도록 이동 (unit07 참고)   |
| **클라이언트 컴포넌트가 `async`라는 에러**      | 클라이언트 컴포넌트를 `async` 함수로 선언  | 서버에서 받아 props로 넘기거나 `use()` 사용(unit03 참고) |
| **`server-only` 모듈 import 에러**              | 서버 전용 모듈을 클라이언트에서 import     | 경계 재설계 (children 패턴)                |

서버 전용 모듈에는 `import "server-only"`를 선언해 잘못된 import를 **빌드 시점에 차단**한다.

> ⚠️ **환경 변수**: `NEXT_PUBLIC_` 접두사가 없는 환경 변수는 클라이언트 번들에서 `undefined`가 되는 것이 아니라 **빈 문자열**로 치환된다(공식 문서: "Next.js replaces them with an empty string"). 접두사가 붙은 변수는 `next build` 때 값이 JS 번들에 **하드코딩(인라인)**되므로 비밀 키에 절대 붙이면 안 되고, 빌드 뒤에 바꿔도 반영되지 않는다. `process.env[name]` 같은 동적 접근은 인라인되지 않는다.

<br>

### 8. 정리 — 면접·실무 체크포인트

- `"use client"`는 모듈 그래프의 **경계 선언**이다. 서버 컴포넌트는 import 대신 **`children`/props**로 끼운다.
- 경계를 넘는 props는 **직렬화 가능**해야 한다. 함수·클래스 인스턴스는 불가, 서버 액션·JSX·Promise(클라이언트에서 `use()`로 언랩)는 가능하다.
- 경계는 **잎 쪽으로** 내린다. Provider·서드파티 훅 라이브러리는 얇은 클라이언트 래퍼로 감싼다.
- 서버 컴포넌트에는 Context가 없다. 서버끼리는 `cache`로 같은 함수를 공유한다.
- 상호작용 뒤 갱신은 `router.refresh()`나 서버 액션의 재검증으로 한다(unit05·unit06 참고).
- 데이터 페칭은 unit03, 캐시는 unit04·05, 서버 액션은 unit06, 미스매치는 unit07을 참고한다.
