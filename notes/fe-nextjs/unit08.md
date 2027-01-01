## 라우팅·레이아웃과 미들웨어

App Router는 `app/` 디렉터리의 **폴더 구조가 곧 URL 구조**이고, 폴더 안의 예약 파일(`page`·`layout`·`template`·`loading`·`error`·`not-found`)이 세그먼트별 UI 역할을 정한다. 여기에 라우트가 렌더링되기 **전에** 실행되는 미들웨어가 더해진다. 미들웨어가 없으면 "로그인 안 했으면 `/login`으로" 같은 규칙을 페이지마다 복사하게 되고, 렌더링을 시작한 뒤에야 사용자를 돌려보내게 된다. 미들웨어는 이 규칙을 렌더링 앞의 한 곳에서 처리하는 자리다.

<br>

### 1. 파일 규칙

| **파일**            | **쓰는 상황**                                         | **비고**                                  |
| ------------------- | ----------------------------------------------------- | ----------------------------------------- |
| **`page.tsx`**      | 세그먼트의 고유 UI. 있어야 URL로 접근 가능            | `route.ts`도 없으면 폴더는 경로 조직용    |
| **`layout.tsx`**    | 하위 세그먼트가 공유하는 UI(내비게이션 바 등)         | 루트 레이아웃은 `<html>`·`<body>` 필수    |
| **`template.tsx`**  | 레이아웃과 같지만 바로 아래 세그먼트가 바뀔 때마다 새로 마운트되어야 할 때 | 4절 참고                                  |
| **`loading.tsx`**   | 데이터가 준비되는 동안 즉시 보여줄 UI                 | 세그먼트를 `Suspense`로 감쌈              |
| **`error.tsx`**     | 렌더링 중 던져진 에러의 대체 UI                       | 클라이언트 컴포넌트. `reset()` 제공       |
| **`not-found.tsx`** | `notFound()` 호출 시 UI                               | 루트에 두면 전역 404                      |
| **`route.ts`**      | HTTP 핸들러(API). `GET`·`POST` 등 메서드별로 export   | `page.tsx`와 같은 세그먼트에 공존 불가    |

<br>

### 2. 중첩 순서와 loading·error·not-found의 영향 범위

한 세그먼트의 특수 파일은 아래 순서로 자동 중첩되고, 자식 세그먼트는 부모 세그먼트의 `page` 자리에 들어간다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/fe-nextjs/unit08/segment-nesting.png" width="100%">

그림에서 **빨간 상자(`error.tsx`)의 경계선이 어디에 그어졌는지** 보면 영향 범위가 정해진다. 에러 경계는 자기 **안쪽** 컴포넌트의 에러만 잡는 React Error Boundary라서, 바깥에 있는 같은 세그먼트의 `layout`·`template` 에러는 잡지 못한다.

| **파일**          | **대신 보여주는 범위**                                    | **밖에 있는 것**                         |
| ----------------- | --------------------------------------------------------- | ---------------------------------------- |
| **`loading.tsx`** | 같은 세그먼트의 `page`와 자식 세그먼트가 준비될 때까지   | `layout`은 이미 그려져 있어 그대로 보임  |
| **`error.tsx`**   | 같은 세그먼트의 `page`와 자식 세그먼트(자식 `layout` 포함) | 같은 세그먼트의 `layout`·`template`      |
| **`not-found.tsx`** | 같은 세그먼트 아래에서 호출된 `notFound()`              | 같은 세그먼트의 `layout`                 |

- 경계는 **가장 가까운 바깥쪽 파일**이 담당한다. `app/dashboard/settings/`에 `error.tsx`가 없으면 `app/dashboard/error.tsx`가, 그것도 없으면 `app/error.tsx`가 잡는다.
- 에러가 `layout`에서 나면 같은 세그먼트의 `error.tsx`가 아니라 **부모 세그먼트의 `error.tsx`**가 잡는다. 에러 UI가 부모의 레이아웃 안에 그려지므로 상위 내비게이션은 유지된다.
- 부모가 없는 **루트 레이아웃**의 에러는 `app/global-error.tsx`가 맡는다. 이 파일은 루트 레이아웃을 대체하므로 `<html>`·`<body>`를 직접 그려야 하고, `metadata` export는 쓸 수 없다. 15.2부터는 개발 모드에서도 표시된다.

**일부 UI만 먼저 보여주기**: `loading.tsx`는 세그먼트 전체를 하나의 `Suspense`로 감싸므로 **스트리밍 단위가 세그먼트**가 되고, 느린 데이터 하나가 페이지 전체의 로딩 화면을 만든다. 느린 컴포넌트만 기다리게 하려면 그 컴포넌트만 `page` 안에서 `Suspense`로 직접 감싼다. 경계를 나누는 설계는 unit03, 스트리밍 전송 원리는 unit07을 참고한다.

<br>

### 3. 라우팅 패턴

| **패턴**              | **폴더 표기**              | **용도**                                         |
| --------------------- | -------------------------- | ------------------------------------------------ |
| **동적 세그먼트**     | `[id]`                     | `/posts/42`. `params`로 값 수신 (15부터 `await params`) |
| **캐치올**            | `[...slug]`                | `/docs/a/b/c`. `[[...slug]]`는 `/docs`도 포함    |
| **라우트 그룹**       | `(marketing)`              | URL 영향 없이 레이아웃 공유·폴더 정리            |
| **병렬 라우트**       | `@modal`, `@sidebar`       | 한 레이아웃에 독립 슬롯 여러 개. 슬롯마다 자체 로딩·에러를 가짐 |
| **인터셉팅 라우트**   | `(.)photo/[id]`            | 내비게이션 시 모달, 새로고침 시 전체 페이지      |
| **프라이빗 폴더**     | `_components`              | 라우팅에서 제외                                  |

```tsx
// app/(shop)/products/[id]/page.tsx
export default async function ProductPage({
  params,
  searchParams,
}: {
  params: Promise<{ id: string }>;
  searchParams: Promise<{ tab?: string }>;
}) {
  const { id } = await params;                 // 15: Promise, 14: 객체
  const { tab = "info" } = await searchParams; // 읽으면 동적 렌더링
  const product = await getProduct(id);
  if (!product) notFound();                    // 가까운 not-found.tsx
  return <Product data={product} tab={tab} />;
}

export async function generateStaticParams() {
  const ids = await getPopularProductIds();
  return ids.map((id) => ({ id }));            // 빌드 때 미리 만들 경로
}
```

> 💡 라우트 그룹은 "로그인 전/후 레이아웃이 다른데 URL 깊이는 같아야 하는" 상황의 답이다. `(auth)/login`과 `(app)/dashboard`에 각자 `layout.tsx`를 두면 URL은 `/login`, `/dashboard`로 유지된다.

<br>

### 3-1. generateStaticParams — 동적 라우트를 빌드 때 만들기

동적 세그먼트는 원래 요청이 올 때마다 렌더링해야 하지만, `generateStaticParams`가 값 목록을 주면 **빌드 때 그 경로의 HTML을 미리 만들어** 둔다. 요청 시점에 렌더링·데이터 조회를 하지 않고 만들어 둔 결과를 내려주므로 응답이 빠르고 서버 부하가 적다. 목록에 없는 경로는 설정에 따라 다르게 처리된다.

| **설정**                           | **빌드 때**         | **목록에 없는 경로 요청**                  |
| ---------------------------------- | ------------------- | ------------------------------------------ |
| **기본 (`dynamicParams` 생략)**    | 목록만 생성         | **첫 방문 때 렌더링**해 이후 정적으로 제공 |
| **`dynamicParams = false`**        | 목록만 생성         | **404**                                    |
| **`return []`**                    | 아무것도 안 만듦    | 모든 경로를 첫 방문 때 렌더링              |

인기 글 10개만 빌드하고 나머지는 첫 방문 때 만드는 식의 혼합이 가능하다. 반드시 **배열을 반환**해야 하며, 그렇지 않으면 라우트가 동적으로 렌더링된다. 위 표는 Cache Components를 쓰지 않을 때를 기준으로 한다. Cache Components에서는 `dynamicParams`를 쓸 수 없고 최소 1개를 반환해야 하며, 빈 배열은 빌드 에러다. 이미 만든 페이지의 갱신은 재검증(unit05)의 몫이다.

<br>

### 3-2. searchParams — 렌더링과 상태 위치

`page`에서 `searchParams`를 읽으면 요청이 와야 값을 알 수 있으므로 **그 페이지는 동적 렌더링**이 된다(unit01 참고). `searchParams`는 `page`의 prop으로 제공된다. 필터·정렬 같은 상태를 URL에 둘지 클라이언트 state에 둘지는 아래 기준으로 나눈다.

| **질문**                                 | **URL 쿼리**                        | **클라이언트 state**       |
| ---------------------------------------- | ----------------------------------- | -------------------------- |
| 링크 공유·북마크·새로고침 후 복원이 필요한가 | 필요함 (`?sort=price&page=2`)       | 불필요                     |
| 서버가 이 값으로 데이터를 가져오는가     | `searchParams` prop으로 서버 조회   | 클라이언트에서 따로 조회   |
| 검색 엔진이 이 상태의 결과를 색인해야 하는가 | 쿼리별 URL이 크롤링 대상이 됨     | 색인되지 않음              |
| 입력 중 텍스트·모달 열림 같은 일시 상태인가 | 부적합 (URL이 지저분해짐)         | 적합                       |

공식 문서의 구분도 같다. 값으로 **데이터를 불러올 때**는 `searchParams` prop을, 이미 불러온 목록을 **클라이언트에서만** 거를 때는 `useSearchParams`를 쓴다.

<br>

### 4. 레이아웃 vs 템플릿

### 4-1. 핵심 차이 — 인스턴스가 유지되는가

레이아웃은 내비게이션할 때 **리렌더링되지 않고 인스턴스가 유지**된다. 이동 시 라우터가 바뀐 세그먼트만 새로 받아 오기 때문이다(부분 렌더링). 템플릿은 바로 아래 세그먼트가 바뀔 때마다 **새 인스턴스로 마운트**된다(더 깊은 세그먼트나 쿼리만 바뀌면 유지된다). React에서 `key`가 바뀌면 같은 컴포넌트도 새로 마운트되는 것과 같은 효과다.

| **항목**           | **`layout.tsx`**               | **`template.tsx`**                         |
| ------------------ | ------------------------------ | ------------------------------------------ |
| **내비게이션 시**  | 인스턴스 유지, 리렌더링 없음   | 새 인스턴스 마운트 (언마운트 → 마운트)     |
| **DOM**            | 재사용                         | 새로 생성                                  |
| **`searchParams`** | `page`의 prop으로 제공         | `page`의 prop으로 제공                     |
| **적합한 용도**    | 내비게이션 바, 사이드바, Provider | 진입 애니메이션, 페이지별 로깅, 폼 초기화 |

같은 위치에 둘 다 있으면 **레이아웃이 템플릿을 감싼다**. 상태·이펙트를 쓰려면 클라이언트 컴포넌트여야 한다(unit02 참고). 아래는 `/dashboard/a` → `/dashboard/b`로 이동할 때의 값 추적이다(둘 다 클라이언트 컴포넌트, `count` 상태와 마운트 `useEffect`를 가정).

| **단계**                 | **layout**                          | **template**                                |
| ------------------------ | ----------------------------------- | ------------------------------------------- |
| **`/dashboard/a` 진입**  | `count=0`, effect 1회               | `count=0`, effect 1회                       |
| **버튼 3번 클릭**        | `count=3`                           | `count=3`                                   |
| **`/dashboard/b` 이동**  | `count=3` **유지**, effect 실행 없음 | `count=0` **초기화**, cleanup 후 effect 재실행 |

```tsx
// app/dashboard/template.tsx — /dashboard 바로 아래 세그먼트가 바뀔 때마다 진입 애니메이션 재실행
"use client";
import { motion } from "framer-motion";

export default function Template({ children }: { children: React.ReactNode }) {
  return (
    <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }}>
      {children}
    </motion.div>
  );
}
```

서버 레이아웃이 현재 경로를 알 수 없는 것은 재렌더링하지 않는 구조의 결과다. 활성 메뉴 강조는 `usePathname()`을 쓰는 작은 클라이언트 컴포넌트로 분리한다.

> ⚠️ "이동할 때 `useEffect`를 다시 실행하고 싶다"며 레이아웃 안에서 `key`를 바꾸거나 상태를 억지로 초기화하는 코드는 템플릿으로 바꾸면 대부분 해결된다.

<br>

**루트 레이아웃**(`app/layout.tsx`)은 필수이며 `<html>`·`<body>`를 직접 그린다. 폰트·전역 CSS·메타데이터(`export const metadata`)의 기본 위치이다(unit09 참고). 여기서 `cookies()`·`headers()`를 쓰면 **모든 라우트가 동적 렌더링**이 되므로(unit01 참고) 개인화는 하위 컴포넌트로 내린다.

<br>

### 5. 미들웨어 — 실행 시점과 반환값

**미들웨어(Middleware)**는 프로젝트 루트(또는 `src/`)의 `middleware.ts` 하나로 정의하며, 요청마다 **라우트가 렌더링되기 전에** 실행된다. 정적 페이지 요청에도 매번 돌기 때문에 무거운 로직을 두면 정적 렌더링의 이점이 줄어든다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/fe-nextjs/unit08/middleware-order.png" width="100%">

```tsx
// middleware.ts
export function middleware(req: NextRequest) {
  const token = req.cookies.get("session")?.value;
  const { pathname } = req.nextUrl;

  if (pathname.startsWith("/dashboard") && !token) {
    const url = req.nextUrl.clone();
    url.pathname = "/login";
    url.searchParams.set("next", pathname);
    return NextResponse.redirect(url);       // 기본 307
  }
  const res = NextResponse.next();           // 계속 진행
  res.headers.set("x-request-id", crypto.randomUUID());
  return res;
}

export const config = {
  // 정적 자산·이미지·파비콘은 제외
  matcher: ["/((?!_next/static|_next/image|favicon.ico).*)"],
};
```

`matcher`가 없으면 `_next/static`·이미지·`public/` 파일 요청까지 모두 미들웨어를 거치고, 인증 로직이 CSS·JS 요청을 막아 버릴 수 있다.

| **반환**                  | **동작**                                          | **쓰임**                          |
| ------------------------- | ------------------------------------------------- | --------------------------------- |
| **`NextResponse.redirect`** | 브라우저에 이동을 지시. **URL이 바뀜**            | 로그인 유도, 옛 URL 이전          |
| **`NextResponse.rewrite`**  | 같은 응답 안에서 **내부 경로만 바꿈**, URL 유지   | A/B 테스트, 다국어, 외부 프록시   |
| **`NextResponse.next`**     | 통과. 요청·응답 헤더와 쿠키는 수정 가능           | 헤더 주입, 쿠키 설정              |

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/fe-nextjs/unit08/redirect-vs-rewrite.png" width="100%">

`redirect`의 기본 상태 코드는 **307**이고 두 번째 인자로 301·302·303·307·308 중 하나를 지정할 수 있다. 영구 이동이면 `NextResponse.redirect(url, 308)`처럼 직접 넣는다.

**`next.config`의 `redirects`·`rewrites`와의 차이**

| **항목**       | **`next.config`**                          | **미들웨어**                                   |
| -------------- | ------------------------------------------ | ---------------------------------------------- |
| **규칙 형태**  | 경로 패턴(+ `has`·`missing` 조건) **선언** | 요청마다 실행되는 **코드**                     |
| **판단 재료**  | 경로·헤더·쿠키·쿼리 매칭                   | 쿠키 값 해석, 계산, 랜덤 배정 등 자유로운 로직 |
| **적합한 일**  | 고정된 옛 URL → 새 URL                     | 로그인 여부·언어·실험 그룹에 따른 분기         |

실행 순서는 `next.config`의 `headers` → `redirects` → **미들웨어** → `beforeFiles` rewrites → 파일시스템 라우트(`public/`·`_next/static/`·`app/`) → `afterFiles` rewrites → 동적 라우트(`/blog/[slug]`) → `fallback` rewrites다(Next.js 공식 문서의 실행 순서). 단순한 정적 규칙은 선언형으로 두고, 요청 내용을 보고 정해야 하는 것만 미들웨어로 올린다.

<br>

### 6. 미들웨어 설계 사례

**다국어 라우팅** — 언어 결정은 우선순위로 나눈다. ① URL 접두사(`/ko/...`) ② 사용자가 고른 언어를 저장한 쿠키 ③ `Accept-Language` 헤더 ④ 기본 언어. 접두사가 없는 첫 방문만 결정된 언어로 `redirect`하고, 접두사가 있으면 그대로 통과시킨다.

**A/B 테스트** — 사용자마다 그룹이 요청마다 바뀌면 같은 사람이 `/pricing`에서 A와 B를 번갈아 보게 된다. 그래서 첫 요청에서 그룹을 정해 **쿠키에 저장**하고, 이후에는 쿠키를 읽어 같은 그룹을 유지한다. 주소를 그대로 두려고 `rewrite`를 쓴다.

```tsx
export function middleware(req: NextRequest) {
  if (req.nextUrl.pathname !== "/pricing") return NextResponse.next();

  const bucket = req.cookies.get("ab")?.value
    ?? (Math.random() < 0.5 ? "a" : "b");
  const url = req.nextUrl.clone();
  if (bucket === "b") url.pathname = "/pricing-b";

  const res = NextResponse.rewrite(url);
  res.cookies.set({ name: "ab", value: bucket, maxAge: 60 * 60 * 24 * 30 });
  return res;
}
```

> ⚠️ 같은 URL이 쿠키에 따라 다른 내용을 주므로, CDN·브라우저 캐시가 쿠키를 구분하지 않으면 한 그룹의 응답이 다른 사용자에게 나갈 수 있다. 캐시 키 구분은 common-web unit09를 참고한다.

**무한 리다이렉트 루프** — 리다이렉트 목적지가 다시 같은 규칙에 걸리면 생긴다.

| **원인**                                  | **예**                                                       | **예방**                                      |
| ----------------------------------------- | ------------------------------------------------------------ | --------------------------------------------- |
| **목적지가 보호 대상에 포함**             | 토큰 없으면 `/login`으로 보내는데 `/login`도 검사 대상       | 목적지 경로는 조건에서 제외하거나 `matcher`에서 뺌 |
| **서로 모순되는 두 규칙**                 | 쿠키가 있으면 `/login` → `/dashboard`, 쿠키가 만료·무효면 `/dashboard` → `/login` | 두 곳이 같은 검증 함수를 쓰고, 무효 쿠키는 삭제 |
| **접두사 검사 누락**                      | `/about` → `/ko/about`으로 보냈는데 `/ko/about`도 "접두사 없음"으로 판정 | 이미 목적지 형태이면 `next()`로 통과          |

디버깅은 브라우저 Network 탭에서 `Location` 헤더가 같은 경로를 오가는지 보거나, `curl -I -L --max-redirs 5 <URL>`로 몇 번째에서 반복되는지 확인한다. 브라우저는 반복이 일정 횟수를 넘으면 `ERR_TOO_MANY_REDIRECTS`를 띄운다. 미들웨어 안에서 `pathname`을 로그로 남기면 어느 경로가 되풀이되는지 바로 드러난다.

<br>

### 7. 미들웨어의 제약과 보안 경계

**런타임**: 14/15의 미들웨어는 기본이 **Edge 런타임**이다. Edge는 `fetch`·Web Crypto 같은 웹 표준 API만 제공하는 가벼운 격리 환경이라 `fs`·네이티브 모듈·TCP 소켓이 없고, 따라서 일반 DB 드라이버를 쓸 수 없다. Node.js 런타임 선택은 **15.2에서 실험, 15.5에서 안정화**됐고, **16에서는 `middleware.ts`가 `proxy.ts`로 바뀌어 Node.js 런타임이 기본**이다(`runtime` 설정 불가).

| **제약**            | **내용**                                                                                    |
| ------------------- | ------------------------------------------------------------------------------------------- |
| **파일 수**         | 프로젝트당 하나. 경로별 분기는 파일 안에서 처리                                              |
| **응답 본문**       | HTML 생성용이 아님. 리다이렉트·리라이트·헤더 조작이 본래 역할                                |
| **렌더링 컨텍스트** | 서버 컴포넌트·`cookies()` 등 렌더링 API 불가. `req.cookies`·`req.headers`만 사용            |
| **실행 비용**       | 매 요청 실행. 외부 API 호출(세션 검증 등)은 모든 페이지의 TTFB에 더해짐                     |

**보안 경계로 삼지 말 것**

- 미들웨어는 "쿠키가 있는지" 같은 **낙관적(optimistic) 검사**로 리다이렉트를 빠르게 처리하는 용도다. 실제 인가는 **데이터에 접근하는 지점**(서버 컴포넌트·서버 액션·라우트 핸들러)에서 다시 한다. 서버 액션은 그것을 쓰는 라우트로의 POST 요청이라, `matcher`가 그 경로를 제외하면 미들웨어를 거치지 않는다(unit06 참고).
- **CVE-2025-29927**: 내부 헤더 `x-middleware-subrequest`를 붙이면 미들웨어를 건너뛸 수 있었다. 패치 버전은 **15.2.3 · 14.2.25 · 13.5.9 · 12.3.5**이다. Vercel 호스팅은 자동으로 보호되고, 패치가 어려운 자체 호스팅은 외부 요청의 이 헤더를 차단한다. 미들웨어만으로 보호한 시스템은 이 우회 한 번에 뚫렸다.

> ⚠️ **Edge 런타임에서의 세션 검증**: JWT 서명 검증처럼 Web Crypto로 되는 작업은 Edge에서도 가능하지만, DB 조회가 필요한 세션 검증은 미들웨어에서 직접 하지 말고 `fetch`로 별도 API를 부르거나(요청마다 한 번 더 왕복하므로 비용에 주의), 서버 컴포넌트로 미루거나, Node.js 런타임에서 한다.

<br>

### 8. 정리 — 면접·실무 체크포인트

| **질문**                                  | **핵심 답변**                                                                          |
| ----------------------------------------- | -------------------------------------------------------------------------------------- |
| **error.tsx가 같은 세그먼트 layout 에러를 못 잡는 이유는?** | 에러 경계가 layout 안쪽에 있기 때문. 부모의 `error.tsx`가, 루트는 `global-error.tsx`가 맡음 |
| **미들웨어에서 DB를 못 쓰는 이유는?**     | 14/15 기본이 Edge 런타임이라 Node.js API 없음. 15.5+는 Node 선택 가능, 16의 `proxy`는 기본 Node |
| **미들웨어로 인증을 끝내도 되는가?**      | 아니다. 낙관적 리다이렉트 용도이며 인가는 데이터 접근 지점에서 다시 수행                |
