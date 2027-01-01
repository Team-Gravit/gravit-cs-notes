## 렌더링 전략 선택

Next.js는 한 애플리케이션 안에서 페이지(라우트)마다 **SSR·SSG·ISR·CSR**을 다르게 고를 수 있다. 블로그를 전부 SSG로 두면 글 한 줄을 고칠 때마다 재배포해야 하고, 전부 SSR로 두면 바뀌지 않는 글도 요청마다 서버가 다시 렌더링한다. "HTML을 언제, 어디서 만들 것인가"라는 선택이 초기 로딩 속도·데이터 신선도·서버 비용·SEO를 한꺼번에 정하므로 App Router(Next.js 14/15)의 판단 기준과 트레이드오프를 알아야 한다.

<br>

### 1. 렌더링 전략이란 — "HTML을 누가, 언제 만드는가"

| **전략**                                  | **HTML을 만드는 때·곳**                                         | **응답**                       |
| ----------------------------------------- | --------------------------------------------------------------- | ------------------------------ |
| **CSR**(Client-Side Rendering)            | 브라우저가 JavaScript를 실행한 뒤                               | 거의 빈 HTML                   |
| **SSR**(Server-Side Rendering)            | 요청이 올 때마다 서버가                                         | 완성된 HTML                    |
| **SSG**(Static Site Generation)           | 빌드 시점에 한 번                                               | 미리 만든 HTML (CDN 서빙)      |
| **ISR**(Incremental Static Regeneration)  | SSG처럼 만들어 두고, 주기가 지나거나 무효화되면 **다음 요청 때 재생성** | 캐시된 HTML                    |

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/fe-nextjs/unit01/strategy-timing.png" width="100%">

서버가 HTML을 만든 SSG·ISR·SSR은 브라우저에서 **하이드레이션**(unit07 참고)을 거쳐 동작하고, 순수 SPA 방식의 CSR은 이 단계 없이 JS가 화면을 처음부터 그린다. App Router의 CSR은 로딩 상태의 HTML을 하이드레이션한 뒤 브라우저에서 데이터를 채운다. 연보라 칸이 앞쪽에 있을수록 사용자가 기다리는 일이 줄어든다.

> 💡 App Router에는 이 네 가지가 별도 API로 존재하지 않는다. 라우트가 **정적(Static)으로 렌더링되는지, 동적(Dynamic)으로 렌더링되는지**가 기본 축이다. 정적 라우트에 재검증 주기를 붙이면 ISR, 클라이언트 컴포넌트에서 `useEffect`로 데이터를 가져오면 CSR이 된다.

<br>

### 2. App Router의 정적 렌더링과 동적 렌더링

### 2-1. 기본값은 정적 렌더링

서버 컴포넌트는 기본적으로 **빌드 시점에 정적으로 렌더링**된다. 결과 HTML과 RSC 페이로드는 전체 라우트 캐시(unit04 참고)에 저장되어 요청마다 재사용된다. 정적 라우트 안의 `fetch` 결과는 빌드 때 한 번 실행된 값이 HTML에 고정된다.

```tsx
// app/about/page.tsx — 데이터 의존성이 없으므로 빌드 시 정적 생성(SSG)
export default function AboutPage() {
  return <h1>회사 소개</h1>;
}
```

<br>

### 2-2. 동적 렌더링으로 전환되는 조건

다음 중 하나라도 쓰면 Next.js는 라우트를 **요청 시점 렌더링(SSR)**으로 전환한다.

| **전환 조건**                                              | **이유**                                                      |
| ---------------------------------------------------------- | ------------------------------------------------------------- |
| **`cookies()`, `headers()`**                               | 요청마다 값이 달라 빌드 시 알 수 없음                         |
| **`searchParams` 접근**                                    | URL 쿼리마다 결과가 달라짐                                    |
| **`fetch`에 `cache: 'no-store'` 또는 `revalidate: 0`**     | 캐시하지 않는 데이터를 쓰면 라우트 전체가 동적 렌더링됨       |
| **`export const dynamic = 'force-dynamic'`**               | 개발자가 명시적으로 강제함                                    |
| **`connection()` / `unstable_noStore()`**                  | 정적 생성에서 명시적으로 제외함 (요청이 들어올 때까지 렌더링을 미룸) |

두 API는 같은 일을 하지만 상태가 다르다. `connection()`은 15.0.0에서 안정화됐고, `unstable_noStore()`(14.0.0 도입)는 15.0.0부터 `connection()`으로 대체하도록 권장되는 legacy API다. 새 코드에는 `connection()`을 쓴다.

```tsx
// app/dashboard/page.tsx — cookies()를 읽는 순간 라우트 전체가 SSR로 전환
import { cookies } from "next/headers";

export default async function DashboardPage() {
  const cookieStore = await cookies(); // Next.js 15부터 비동기 API
  const theme = cookieStore.get("theme")?.value ?? "light";
  return <main data-theme={theme}>대시보드</main>;
}
```

> ⚠️ Next.js 15부터 `cookies()`, `headers()`, `params`, `searchParams`는 **Promise를 반환하는 비동기 API**로 바뀌었다. 14에서는 동기적으로 접근했으므로 코드 예시를 볼 때 버전을 확인해야 한다.

**`fetch` 캐시와 정적/동적 판정**: 현재 공식 문서 기준(Cache Components를 쓰지 않을 때)으로 `fetch`는 기본적으로 캐시되지 않는다(기본값 `auto no cache`, 상세는 unit04 참고). 그래도 옵션 없는 `fetch`만으로는 정적 라우트가 자동으로 동적 라우트가 되지 않는다. 라우트가 정적이면 `next build` 때 한 번 실행된 결과가 HTML에 고정되고, 쿠키·헤더 같은 요청 시점 API가 감지된 라우트에서만 요청마다 가져온다. 반면 `cache: 'no-store'`는 요청 시점 API가 없어도 요청마다 가져오게 하므로 라우트를 동적으로 만든다.

<br>

### 3. 전략별 성능과 트레이드오프

### 3-1. TTFB와 LCP

TTFB는 첫 바이트가 도착하는 시간, LCP는 가장 큰 콘텐츠가 화면에 그려지는 시간이다(common-web unit10 참고). 두 지표는 전략마다 **무엇을 기다리느냐**에 따라 갈린다.

| **전략**    | **TTFB**                                    | **LCP**                                                          |
| ----------- | ------------------------------------------- | ---------------------------------------------------------------- |
| **SSG**     | 가장 빠름 — 만들어 둔 파일을 CDN이 전달     | HTML에 콘텐츠가 있어 도착 직후 그림. 이미지·폰트 로딩이 병목     |
| **ISR**     | 캐시 적중·STALE 응답이면 SSG와 같음         | 같음. 목록에 없던 경로의 첫 요청만 SSR 수준                      |
| **SSR**     | 느림 — 서버가 데이터 조회·렌더링을 끝낼 때까지 첫 바이트를 못 보냄 | HTML에 콘텐츠가 있지만 TTFB가 밀린 만큼 늦어짐 |
| **CSR**     | 빠름 — 거의 빈 HTML이라 즉시 응답           | 가장 늦음 — JS 다운로드·실행 → API 호출 → 렌더링을 차례로 거쳐야 LCP 요소가 생김 |

CSR은 첫 바이트가 빠를 뿐, 사용자가 보는 화면은 가장 늦게 나온다는 점이 핵심이다.

**SEO**: SSG·ISR·SSR은 HTML에 콘텐츠가 들어 있어 SEO에 우수하다. 구글은 JS를 실행하는 크롬(evergreen Chromium)으로 CSR 페이지도 렌더링해 색인한다. 다만 렌더링 대기열을 거치므로 시간이 걸릴 수 있고, 모든 봇이 JS를 실행하는 것은 아니다. 구글 문서도 서버·사전 렌더링이 여전히 좋은 선택이라고 설명한다. CSR이 "색인 불가"가 아니라 "불리하다"인 이유다.

<br>

### 3-2. 신선도·부하·적합한 예

| **전략**    | **신선도 · 서버 부하 · 개인화**                                          | **적합한 예**                |
| ----------- | ------------------------------------------------------------------------ | ---------------------------- |
| **SSG**     | 빌드 시점에 고정 · 부하 거의 없음 · 개인화 불가                          | 문서·랜딩·약관               |
| **ISR**     | 주기가 지난 뒤 첫 요청까지는 옛 값 · 부하 낮음 · 개인화 불가(공용 캐시)                | 블로그·상품 목록·뉴스        |
| **SSR**     | 항상 최신 · 요청마다 서버 연산 · 쿠키·헤더로 개인화 가능                 | 대시보드·검색 결과·장바구니  |
| **CSR**     | 항상 최신 · API 서버만 부담 · 개인화 가능                                | 실시간 채팅·에디터·관리자 툴 |

<br>

### 4. 판단 기준 — 질문 세 가지로 좁힌다

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/fe-nextjs/unit01/decision-flow.png" width="100%">

- **개인화 여부**가 첫 분기다. 공용 캐시에 개인 데이터가 섞이면 사고로 이어지므로(7절), 개인화가 필요하면 SSG·ISR은 선택지에서 빠진다.
- **변경 빈도**가 SSG와 ISR·SSR을 가른다. "1분 정도 늦어도 괜찮은가"를 물으면 대부분의 콘텐츠 페이지가 ISR로 수렴한다.
- **SEO와 첫 화면 속도**가 필요 없다면 서버에서 HTML을 만들 이유가 줄어 CSR도 충분하다.

<br>

### 5. 동적 경로 — 얼마나 미리 만들 것인가

`/blog/[slug]` 같은 동적 세그먼트는 `generateStaticParams`가 돌려준 목록만큼 빌드에서 미리 렌더링한다. 글이 10만 개면 빌드가 10만 페이지를 렌더링하고 그만큼 데이터를 조회하므로 **빌드 시간이 글 수에 비례해 늘어난다**. 목록에 무엇을 담느냐가 곧 빌드 시점과 요청 시점의 분담이다.

### 5-1. 반환 목록과 `dynamicParams`

| **설정**                              | **빌드 시**                      | **목록에 없는 경로 요청**                           |
| ------------------------------------- | -------------------------------- | --------------------------------------------------- |
| **전체 목록 반환**                    | 모든 경로를 렌더링 (빌드 느림)   | 요청 시 생성 (`dynamicParams` 기본값 `true`)        |
| **인기 글 일부만 반환**               | 일부만 렌더링                    | 첫 방문 때 생성 후 캐시                             |
| **빈 배열 `[]` 반환**                 | 아무것도 렌더링하지 않음         | 전부 첫 방문 때 생성 후 캐시                        |
| **`export const dynamicParams = false`** | 반환한 경로만 서빙            | **404** (렌더링하지 않음)                           |

```tsx
// app/blog/[slug]/page.tsx
export const revalidate = 60;

export async function generateStaticParams() {
  const top = await getTopPosts(100); // 인기 글 100개만 빌드에서 생성
  return top.map((post) => ({ slug: post.slug }));
}
```

> ⚠️ `generateStaticParams`가 없거나 배열을 돌려주지 않으면 동적 세그먼트 라우트는 요청 시 렌더링된다. 런타임에 경로를 ISR로 재검증하려면 빈 배열이라도 반드시 반환하거나 `export const dynamic = 'force-static'`을 써야 한다. `dynamicParams`는 Next.js 16의 Cache Components에서는 쓸 수 없고, 목록에 없는 경로는 요청 시 처리되므로 페이지 안에서 `notFound()`로 404를 직접 낸다.

<br>

### 5-2. 첫 요청자와 이후 요청자

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/fe-nextjs/unit01/path-lifecycle.png" width="100%">

- 첫 요청자는 SSR과 같은 길을 탄다. 렌더링과 데이터 조회를 기다리므로 느리고, 결과가 캐시에 저장된다. 이후 요청자는 SSG처럼 즉시 받는다.
- 60초가 지난 뒤 첫 요청은 **오래된 v1을 그대로 받는다**(stale-while-revalidate). 이 요청이 재생성을 시작시키고, v2가 만들어진 다음 요청부터 v2를 받는다. 재생성에 실패하면 마지막으로 성공한 값을 계속 서빙하고 다음 요청에서 다시 시도한다.
- 응답 헤더 `x-nextjs-cache`로 `HIT`·`STALE`·`MISS`·`REVALIDATED`(on-demand 재검증 직후)를 구분해 볼 수 있다. 시간·태그·경로 기반 재검증은 unit05에서 다룬다.

<br>

### 5-3. 존재하지 않는 경로

```tsx
import { notFound } from "next/navigation";

type Props = { params: Promise<{ slug: string }> };

export default async function Page({ params }: Props) {
  const { slug } = await params;
  const post = await getPost(slug);
  if (!post) notFound(); // 글이 없으면 404
  return <article>{post.title}</article>;
}
```

`dynamicParams`가 `true`이면 `/blog/아무거나`도 일단 렌더링과 데이터 조회를 시도한다. 존재하지 않는 URL을 매번 바꿔 가며 대량으로 보내면 **캐시에 걸리지 않고 매번 새 렌더링 + DB 조회**가 일어나므로, 요청 시 생성 비용을 공격자가 유발하는 셈이다. ID 집합이 닫혀 있으면 `dynamicParams = false`로 렌더링 없이 404를 내고, 열려 있으면 `slug` 형식을 먼저 검증하고 앞단에서 속도 제한을 둔다.

<br>

### 6. SSR이 느릴 때 — 스트리밍과 Suspense

SSR은 가장 느린 데이터 하나가 끝나야 HTML을 보내므로 그 API 하나가 TTFB를 결정한다. 느린 영역을 `<Suspense>`로 감싸면 서버가 나머지를 먼저 보내고 느린 영역은 준비되는 대로 같은 응답에 이어 보낸다. 다만 느린 영역 자체가 빨라지는 것은 아니므로 LCP 요소가 그 안에 있으면 LCP는 그대로다. 스트리밍 SSR의 동작은 unit07, 경계 배치와 병렬 페칭은 unit03을 참고한다.

<br>

### 7. 개인화 응답과 캐시

정적 페이지(SSG·ISR)는 URL 하나에 내용이 하나라서 CDN이 URL을 키로 저장해도 안전하다. SSR 응답은 같은 URL이라도 쿠키·헤더에 따라 내용이 달라지므로 공유 캐시에 맡기면 A의 화면이 B에게 나갈 수 있다. 개인화 응답은 공유 캐시에 맡기지 않고, 공용 셸과 개인화 영역을 나누는 것이 안전하다. 캐시 헤더는 common-web unit09를 참고한다.

<br>

### 8. 하나의 페이지 안에서 전략 섞기

정적 라우트 안에 브라우저에서 조회하는 클라이언트 컴포넌트를 두면 **컴포넌트 단위**로 전략을 섞을 수 있다. 뼈대는 정적으로 만들고 개인화·실시간 영역만 브라우저에서 가져온다. 서버 컴포넌트끼리 정적·동적을 섞으려면 아래의 PPR이 필요하다. 어느 컴포넌트를 클라이언트로 둘지는 unit02, 독립적인 요청을 병렬로 보내는 방법은 unit03을 참고한다.

```tsx
// app/products/[id]/page.tsx
import { ProductDetail } from "./product-detail";      // 서버 컴포넌트, ISR
import { LiveStock } from "./live-stock";              // 클라이언트 컴포넌트, CSR

export const revalidate = 60; // 상품 정보는 60초 주기로 재생성(ISR)

// 빈 배열이라도 반환해야 런타임 ISR 대상이 된다
export async function generateStaticParams() {
  return [];
}

type Props = { params: Promise<{ id: string }> };

export default async function ProductPage({ params }: Props) {
  const { id } = await params;
  return (
    <>
      <ProductDetail id={id} />
      <LiveStock id={id} /> {/* 브라우저에서 주기적으로 폴링. 로딩 표시는 컴포넌트 안의 상태로 처리 */}
    </>
  );
}
```

> 💡 "정적 껍데기 + 동적 구멍"을 한 라우트에서 자동으로 처리하는 것이 **부분 사전 렌더링(PPR)**이다. 15까지는 `experimental.ppr`로 켰고, 16에서 안정화된 `cacheComponents: true` 설정이 PPR을 기본 동작으로 만들면서 `experimental.ppr` 플래그는 제거됐다. 이때는 데이터 페칭이 기본적으로 동적이고, 캐시할 대상을 `use cache`로 고른다.

<br>

### 9. 흔한 실수와 빌드 로그

- **정적 라우트에 시간 의존 코드 넣기**: `new Date()`로 "현재 시각"을 찍으면 빌드 시각이 영원히 표시된다. 클라이언트 컴포넌트에서 처리하거나 동적 렌더링을 선택한다.
- **루트 레이아웃에서 `cookies()` 호출**: 레이아웃은 하위 모든 라우트가 공유하므로 **사이트 전체가 SSR로 전환**된다. 개인화 부분만 하위 컴포넌트로 분리한다.
- **SSR을 "항상 최신"으로 과신하기**: SSR 안의 `fetch`에 `force-cache`나 `revalidate`가 붙어 있으면 데이터 캐시의 오래된 값을 읽을 수 있다(unit04 참고).
- **CSR로 도망가기**: 하이드레이션 오류나 캐시가 어렵다고 모든 페이지를 클라이언트 컴포넌트로 만들면 번들이 커지고 LCP가 늦어진다. 원인은 unit02·unit07에서 다룬다.

> 💡 **빌드 로그 확인 습관**: `next build`가 출력하는 라우트 표(`Route (app)` 아래에 경로마다 `○ /about`, `● /blog/[slug]`, `ƒ /dashboard`처럼 기호가 붙는다)의 기호로 의도한 전략대로 빌드됐는지 확인한다.

| **기호** | **이름**               | **의미**                                                            |
| -------- | ---------------------- | ------------------------------------------------------------------- |
| **○**    | Static                 | 라우트 전체를 HTML로 미리 렌더링                                    |
| **●**    | SSG                    | `generateStaticParams`가 돌려준 경로를 HTML로 미리 렌더링           |
| **ƒ**    | Dynamic                | 요청 시 렌더링                                                      |
| **◐**    | Partial Prerender      | 정적 셸만 미리 렌더링하고 나머지는 요청 시 렌더링 (Cache Components 사용 시) |

<br>

### 10. 정리 — 면접·실무 체크포인트

| **질문**                              | **핵심 답변**                                                                  |
| ------------------------------------- | ------------------------------------------------------------------------------ |
| **ISR은 왜 필요한가?**                | SSG의 속도를 유지하면서 **재배포 없이** 갱신. 만료 후 첫 요청은 stale을 받고 뒤에서 재생성 |
| **글이 10만 개면?**                   | 전부 빌드하면 빌드 시간이 글 수에 비례. 인기 글만 `generateStaticParams`로 만들고 나머지는 첫 방문 때 생성 |
| **Next.js 14와 15의 차이 중 렌더링과 관련된 것은?** | 15에서 `fetch`가 기본 미캐시이고, 요청 API(`cookies`·`headers`·`params`·`searchParams`)가 비동기화됨 |
| **CSR의 TTFB는 빠른데 왜 느린가?**    | 빈 HTML 뒤에 JS 실행 → API 호출 → 렌더링이 이어져 LCP가 가장 늦음              |
| **SSR이 느릴 때는?**                  | 느린 영역을 `Suspense`로 분리해 셸을 먼저 전송. 느린 영역 자체는 그대로         |
| **개인화 응답을 CDN에 캐시하면?**     | 같은 URL로 다른 사용자에게 노출됨 → `private`·`no-store`, 공용·개인 영역 분리   |
