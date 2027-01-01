## 자산과 번들 최적화

렌더링 전략과 캐시를 아무리 잘 짜도 **큰 이미지, 폰트 교체로 인한 글자 깜빡임, 첫 화면에 필요 없는 JavaScript**가 있으면 사용자는 느리다고 느낀다. Next.js는 `next/image`·`next/font`·`next/dynamic`·`next/script`로 이 문제를 프레임워크 차원에서 해결하며, 각 도구가 **어떤 Core Web Vitals 지표를 왜 개선하는지** 알아야 올바른 자리에 쓸 수 있다.

<br>

### 1. 최적화 대상과 지표의 대응 관계

| **자산 (도구)**                            | **방치했을 때의 문제**                        | **영향 지표**     |
| ------------------------------------------ | --------------------------------------------- | ----------------- |
| **이미지** (`next/image`)                  | 원본 크기 전송, 크기 미지정으로 레이아웃 밀림 | **LCP**, **CLS**  |
| **폰트** (`next/font`)                     | 외부 요청 왕복, 폰트 교체 시 글자 폭 변화     | **CLS**, FCP      |
| **JS 번들** (라우트 분할, `next/dynamic`)  | 첫 화면에 불필요한 코드 다운로드·실행         | **INP**, TTI, LCP |
| **서드파티 스크립트** (`next/script`)      | 분석·광고 스크립트가 메인 스레드 점유         | INP, TTI          |

> 💡 **LCP(Largest Contentful Paint)**는 대개 히어로 이미지나 큰 제목이, **CLS(Cumulative Layout Shift)**는 주로 크기 미지정 이미지·광고·임베드, 나중에 삽입되는 콘텐츠, 폰트 교체가, **INP(Interaction to Next Paint)**는 메인 스레드에서 실행되는 JS 양이 결정한다. 지표 정의와 측정은 common-web unit10을 참고한다.

**손대는 순서** — 먼저 측정으로 병목을 확인한 뒤, 보통 아래 순서가 효과가 크다. 공식 권장 순서가 아니라 경험적 기준이다.

| **순서** | **대상**        | **먼저 하는 이유**                                                            |
| -------- | --------------- | ----------------------------------------------------------------------------- |
| 1        | **LCP 이미지**  | 가장 큰 단일 요소라 요청 시작 시점(preload)과 전송 크기를 고치면 LCP가 바로 움직인다 |
| 2        | **폰트**        | 글자 폭 차이로 생기는 CLS를 폴백 보정과 self-host로 줄이고, 외부 요청 연쇄를 없앤다 |
| 3        | **첫 화면 JS**  | 서버 컴포넌트 이동·코드 분할은 구조 변경이 필요해 비용이 크지만, 하이드레이션 비용을 줄인다 |
| 4        | **서드파티 스크립트** | `strategy`만 바꿔 뒤로 미룰 수 있어 마지막에 정리해도 된다                |

<br>

### 2. 이미지 최적화 — `next/image`

| **기능**                | **하는 일**                                                                 | **개선 지표** |
| ----------------------- | --------------------------------------------------------------------------- | ------------- |
| **리사이즈·포맷 변환**  | 요청 시 서버(또는 `loader`가 가리키는 이미지 CDN)가 폭에 맞게 줄이고 WebP 등으로 변환 | LCP           |
| **지연 로딩**           | 기본값이 `loading="lazy"`라 뷰포트 밖 이미지는 나중에 요청                  | 초기 로드량   |
| **자리 확보**           | `width`·`height`(또는 `fill`)로 로드 전에 영역을 미리 잡음                  | CLS           |
| **`srcset` 생성**       | `sizes`가 있으면 폭별 후보를 모두 만들어 브라우저가 고르게 함               | LCP           |

**`sizes`가 파일 선택을 바꾸는 과정** — 기본 `deviceSizes`는 `[640, 750, 828, 1080, 1200, 1920, 2048, 3840]`이다.

```
sizes="(max-width: 768px) 100vw, 33vw", 데스크톱 뷰포트 1440px, DPR 1
슬롯 폭 = 33vw ≈ 475px  → 후보 중 475px를 채우는 가장 작은 640w를 요청
sizes 없음              → 100vw로 가정 = 1440px → 1920w를 요청 (화소 수 1920² ÷ 640² = 9배)
```

`sizes`가 없으면 브라우저가 `100vw`로 가정한다. 위 비교는 폭 단위(`w`) `srcset`이 만들어지는 경우(`fill` 등)이고, `width`를 준 이미지는 `sizes`가 없을 때 1x·2x 후보만 만든다(공식 문서).

**`width`·`height`가 CLS를 막는 과정** — 폭 390px 화면에서 1200×600 이미지가 늦게 도착한다고 하자. 크기 정보가 없으면 영역 높이가 0이었다가 도착하는 순간 비율대로 **195px**(390 × 600 ÷ 1200)가 생기며 아래 콘텐츠가 밀린다. 크기를 주면 브라우저가 비율로 195px를 처음부터 확보한다.

**LCP 이미지에는 `priority`(16부터 `preload`)** — 브라우저는 보통 `<body>` 안의 `<img>`를 파싱해야 요청을 시작하고, 지연 로딩 이미지는 뷰포트 근처에 와야 요청한다. `preload`는 `<head>`에 `<link>` 힌트를 넣어 이 발견 시점을 앞당긴다.

CSS `background-image`로 원본을 쓰면 `srcset`·지연 로딩·크기 확보가 모두 빠진다. `next/image`로 바꾸고 LCP 후보에는 preload를 건다.

```tsx
// LCP 후보에 preload, 크기·sizes 지정
import Image from "next/image";

export function Hero() {
  return (
    <Image
      src="/hero.jpg"
      alt="메인 배너"
      width={1200}
      height={600}
      preload   // Next.js 16부터. 15 이하는 priority (16에서 deprecated)
      sizes="(max-width: 768px) 100vw, 1200px"
    />
  );
}
```

**흔한 실수**

| **실수**                                  | **결과**                            | **해결**                                       |
| ----------------------------------------- | ----------------------------------- | ---------------------------------------------- |
| **첫 화면 이미지에 `preload` 누락**       | LCP 이미지가 지연 로딩되어 LCP 악화 | 뷰포트 안 가장 큰 이미지 1~2개에만 지정        |
| **모든 이미지에 `preload`**               | preload 남발로 다른 리소스와 경합   | LCP 후보에만 사용                              |
| **`sizes` 미지정 + 반응형**               | `width` 이미지는 모바일에서도 데스크톱 크기, `fill` 이미지는 슬롯이 작아도 화면 폭 크기를 다운로드 | 실제 렌더링 폭에 맞는 `sizes` 작성             |
| **외부 도메인 이미지 에러**               | `hostname is not configured` 에러   | `images.remotePatterns`에 등록                 |
| **`fill` 사용 시 부모에 `position` 없음** | 이미지가 화면 전체로 퍼짐           | 부모에 `position: relative`와 크기 지정        |

> ⚠️ 이미지 최적화는 **요청 시점에** 서버 CPU로 수행된다. 처음 요청되거나 캐시가 만료된 변형(폭·품질)마다 변환이 일어나므로, 셀프 호스팅에서 트래픽이 많으면 병목이 될 수 있다. 변환 병목은 두 방법으로 피한다. `loader`를 설정해 이미지 CDN에 위임하거나, `unoptimized`로 최적화 API를 건너뛰고(원본을 그대로 서빙한다) 빌드 전에 미리 변환해 둔 파일을 쓴다. 최적화 대상은 허용 목록으로 제한하며, 외부는 `images.remotePatterns`, 로컬 경로는 `images.localPatterns`(v14.2.15에서 추가)다.

<br>

### 3. 폰트 최적화 — `next/font`

`next/font`는 **빌드 시점에** 폰트 CSS와 파일을 내려받아 다른 정적 자산과 함께 배포한다. 브라우저는 Google에 요청을 보내지 않는다. 기존 `<link>` 방식과의 차이는 요청 구조에 있다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/fe-nextjs/unit09/font-request-chain.png" width="100%">

위 그림에서 볼 것은 두 가지다. `<link>` 방식은 CSS를 받아 `@font-face`를 읽어야 폰트 파일 주소를 알 수 있어 **직렬 요청 2번**이 외부 도메인에서 일어난다. 빌드 시 self-host하면 폰트가 같은 출처의 해시 정적 자산(§7)이 되고, `<head>`의 preload가 HTML 단계에서 바로 요청을 시작한다. 브라우저가 Google Fonts CDN으로 DNS·연결을 여는 비용이 없어지고, 공식 문서도 외부 요청이 사라져 프라이버시 측면에서도 유리하다고 설명한다.

**CLS가 줄어드는 순서** — `display: 'swap'`(기본값)은 폰트가 오기 전에 폴백 폰트로 글자를 먼저 그린다. 두 폰트의 글자 폭이 다르면 교체 순간 줄바꿈 위치가 바뀌어 레이아웃이 움직인다. `adjustFontFallback`(Google 폰트 기본 `true`)은 폴백 폰트 메트릭을 자동으로 계산해 CSS에 넣어, 실제 폰트와의 크기 차이를 줄인다(Chrome 팀 문서의 설명). `size-adjust`·`ascent-override`는 이런 메트릭 보정에 쓰이는 대표적인 CSS 속성이다. 차이를 줄이는 방식이므로 CLS가 항상 0이 된다고 단정하지는 않는 편이 안전하다(이 노트의 주의 사항). `next/font/local`의 기본 폴백은 `'Arial'`이다.

```tsx
// app/layout.tsx
import { Noto_Sans_KR } from "next/font/google";
import localFont from "next/font/local";

const notoSans = Noto_Sans_KR({
  subsets: ["latin"],            // preload할 서브셋 지정(생략하면 경고). 한글은 preload되지 않음
  display: "swap",
  variable: "--font-sans",       // CSS 변수로 노출 → Tailwind 등과 연동
});

const pretendard = localFont({
  src: "./fonts/PretendardVariable.woff2",
  variable: "--font-pretendard",
});

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="ko" className={`${notoSans.variable} ${pretendard.variable}`}>
      <body>{children}</body>
    </html>
  );
}
```

- 폰트 함수를 호출할 때마다 폰트가 인스턴스로 하나씩 호스팅된다. 여러 파일에서 같은 폰트를 각각 선언하면 중복되므로 한 곳(루트 레이아웃이나 `fonts.ts`)에서 선언해 내려보낸다(루트 레이아웃은 unit08 참고).
- preload 범위는 선언 위치를 따른다. 루트 레이아웃은 모든 라우트, 개별 페이지는 그 라우트에만 적용된다.

> 💡 **가변 폰트 우선**: 굵기별로 파일을 따로 받으면 굵기 수만큼 요청이 늘고, 가변(Variable) 폰트는 한 파일에 굵기 축이 들어 있다. 여러 굵기를 쓰는 화면에서는 보통 가변 폰트 하나가 굵기별 파일 여러 개보다 전체 전송량이 작은 편이다(굵기를 하나만 쓰면 정적 파일이 더 작을 수도 있다. 이 비교는 문서 인용이 아니라 일반적인 경향이다). 공식 문서도 최선의 성능과 유연성을 위해 가변 폰트를 권장하며, 가변 폰트는 `weight` 지정이 필요 없다.

**한글 폰트**: 한글은 글리프 수가 많아 파일이 큰 편이라, 이 노트에서는 서브셋과 가변 폰트를 함께 쓰는 방식을 권한다(공식 문서가 말하는 것은 Google Fonts가 자동으로 서브셋되어 파일 크기가 줄어든다는 점까지다). `subsets`는 어떤 서브셋을 preload할지 정할 뿐이다(공식 문서). 그래서 위 예제의 `["latin"]`만으로는 한글이 preload되지 않는다. 한글 본문이 첫 화면에 있다면 별도 가변 폰트(예: `localFont`의 Pretendard Variable)를 쓰는 방법을 고려할 수 있는데, 이는 공식 문서의 권고가 아니라 이 노트의 제안이다.

<br>

### 4. 코드 스플리팅 — 라우트 단위와 컴포넌트 단위

### 4-1. 자동 라우트 분할과 서버 컴포넌트

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/fe-nextjs/unit09/bundle-chunks.png" width="100%">

- App Router는 라우트 세그먼트마다 청크를 나눠, `/dashboard`를 열 때 `/settings` 코드는 받지 않는다. 공유 레이아웃과 프레임워크 코드는 공용 청크로 재사용된다.
- `<Link>`가 뷰포트에 들어오면(프로덕션 빌드에서만) 대상 라우트를 백그라운드로 프리페치한다. 정적 라우트는 전체를, 동적 라우트는 가장 가까운 `loading.js` 경계까지만 가져온다. 그래서 첫 진입 번들은 작게 두고 이동은 빠르게 만들 수 있다.
- 서버 컴포넌트는 번들에 포함되지 않으므로, 마크다운 파서·날짜 라이브러리처럼 서버에서만 쓰는 무거운 코드는 서버 컴포넌트에 두는 것만으로 클라이언트 번들이 준다.
- `'use client'`를 선언한 파일은 **그 파일이 import하는 모듈과 직접 렌더하는 컴포넌트까지** 클라이언트 번들에 들어간다. 그래서 선언 위치가 높을수록 번들이 커진다. 경계를 아래로 내리는 방법과 `children` 합성은 unit02를 참고한다.

**서버 전용 라이브러리가 클라이언트로 새는지 확인하는 순서**

1. 서버 전용 코드를 한 모듈에 모으고 맨 위에 `import "server-only"`를 둔다. Client Component가 이 모듈을 가져오면 **빌드 에러**가 난다.
2. `server-only`는 우리 모듈을 막을 뿐, 라이브러리를 Client Component에서 직접 import하는 것은 막지 못한다. 그래서 `@next/bundle-analyzer`로 클라이언트 청크에 그 라이브러리가 있는지 확인한다.
3. 있다면 import 경로를 거슬러 올라가 `'use client'` 파일을 찾고, 경계를 내리거나 서버에서 처리한 결과만 props로 넘긴다.

<br>

### 4-2. `next/dynamic`으로 컴포넌트 단위 분할

라우트 안에서도 **처음에 보이지 않거나 무거운 컴포넌트**는 필요한 시점에 로드한다.

```tsx
"use client";
import dynamic from "next/dynamic";
import { useState } from "react";

// 차트 라이브러리(수백 KB)는 버튼을 누른 뒤 처음 렌더링될 때 내려받는다
const HeavyChart = dynamic(() => import("./heavy-chart"), {
  loading: () => <p>차트 로딩 중...</p>,
});

export function Report() {
  const [show, setShow] = useState(false);
  return (
    <>
      <button onClick={() => setShow(true)}>차트 보기</button>
      {show && <HeavyChart />}
    </>
  );
}
```

| **상황**                                              | **방법**                                   |
| ----------------------------------------------------- | ------------------------------------------ |
| **상호작용 뒤에 나타나는 무거운 UI** (모달, 차트)     | `dynamic()` 또는 이벤트 핸들러 안 `import()` |
| **첫 화면에 보이는데 import 시점에 `window`를 읽는 모듈** | `dynamic(..., { ssr: false })`           |
| **작은 컴포넌트**                                     | 그냥 import (lazy마다 요청이 하나 추가됨)  |

- `next/dynamic`은 `React.lazy()`와 `Suspense`를 합친 것이며 `app`과 `pages`에서 같게 동작한다.
- 라이브러리만 지연하려면 이벤트 핸들러에서 동적 `import()`를 호출한다(예: `const { default: confetti } = await import("canvas-confetti")`).
- `ssr: false`는 Client Component 안에서만 쓸 수 있다. Server Component에서 쓰면 "`ssr: false` is not allowed with `next/dynamic` in Server Components" 에러가 난다. 위 예제처럼 클릭 뒤에 렌더링되는 컴포넌트는 서버 렌더에 포함되지 않으므로 `ssr: false`가 필요 없다.

> 💡 "번들이 큰데 어디서 줄이는가"의 순서는 **① 서버 컴포넌트로 옮긴다**(코드가 아예 전송되지 않으므로 감소 폭이 가장 크다) → **② 라우트 분할이 제대로 되는지 본다** → **③ `next/dynamic`으로 지연한다** → **④ 가벼운 라이브러리로 바꾼다**다. 먼저 `@next/bundle-analyzer`로 청크 구성을 보고 큰 것부터 판단한다.

<br>

### 5. 서드파티 스크립트 — `next/script`

| **`strategy`**                | **로드 시점**                                                          | **쓰는 상황**                      |
| ----------------------------- | ---------------------------------------------------------------------- | ---------------------------------- |
| **`beforeInteractive`**       | 서버가 초기 HTML에 넣고 어떤 Next.js 코드보다 먼저 내려받음. 루트 레이아웃에서만 가능 | 봇 탐지, 쿠키 동의 관리자          |
| **`afterInteractive`** (기본) | 하이드레이션이 어느 정도 진행된 뒤 클라이언트에서 주입                 | 태그 매니저, 분석                  |
| **`lazyOnload`**              | 페이지의 다른 리소스를 받은 뒤 브라우저 유휴 시간                      | 채팅 플러그인, 소셜 위젯           |
| **`worker`**                  | 웹 워커에서 실행. 실험적 기능이며 `pages/`에서만 동작                  | 프로덕션 App Router에서는 쓰지 않음 |

전략을 잘못 고르면 이런 일이 생긴다.

- **채팅 위젯을 `beforeInteractive`로**: 첫 화면에 필요한 Next.js 코드보다 먼저 내려받아 대역폭을 차지한다. 하이드레이션 실행을 막지는 않지만 본 코드의 다운로드가 늦어지고, 위젯 코드도 메인 스레드에서 돌아 입력 처리(INP)를 밀어낸다.
- **쿠키 동의 관리자를 `lazyOnload`로**: 유휴 시간까지 로드되지 않아 동의 UI가 늦게 뜬다. 그 사이 로드되는 분석 스크립트는 동의 확인 없이 실행될 수 있다.

```tsx
// app/layout.tsx — 분석은 하이드레이션 이후에, 채팅 위젯은 유휴 시간에
import Script from "next/script";

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="ko">
      <body>
        {children}
        <Script src="https://analytics.example.com/a.js" strategy="afterInteractive" />
        <Script src="https://chat.example.com/widget.js" strategy="lazyOnload" />
      </body>
    </html>
  );
}
```

<br>

### 6. 번들 크기를 줄이는 보조 기법

| **기법**                          | **효과**                                                                              |
| --------------------------------- | ------------------------------------------------------------------------------------- |
| **`optimizePackageImports`**      | 배럴 파일(`index.ts` 재export)이 큰 라이브러리에서 사용한 모듈만 포함. 아이콘·UI 킷에 효과적 |
| **트리 셰이킹 친화적 import**     | `import { debounce } from "lodash-es"`처럼 ES 모듈 경로 사용                          |
| **폴리필 최소화**                 | `browserslist`를 현실적인 범위로 설정해 불필요한 변환·폴리필 제거                     |
| **메타데이터 API**                | `export const metadata`·`generateMetadata`로 `<head>`를 서버에서 생성해 클라이언트 JS 제거 |

<br>

### 7. 정적 자산 캐싱과 배포 후 버전 불일치

빌드 결과물의 파일명에는 내용 해시가 들어간다. 내용이 바뀌면 파일명이 바뀌므로 Next.js는 이런 정적 자산에 `public, max-age=31536000, immutable`을 붙이고(덮어쓸 수 없다), 사용자별 데이터가 있는 동적 HTML에는 `private, no-cache, no-store, max-age=0, must-revalidate`를 붙인다. 그래서 CDN에는 해시 파일을 길게, HTML은 짧게 두는 구성이 자연스럽다. HTML은 어떤 해시 파일을 쓸지 가리키는 진입점이라, 길게 캐시하면 옛 파일을 가리킨다. 최적화 이미지(`/_next/image`)는 만료가 `minimumCacheTTL`과 원본 응답의 `Cache-Control` 중 큰 값이고 무효화 수단이 없으므로, 원본을 바꿀 때는 `src`를 바꾼다. 캐시 헤더 자체는 common-web unit09를 참고한다.

**배포 직후 문제** — 사용자가 옛 HTML을 연 채 새 버전이 배포되면, 이후 이동하면서 옛 해시 파일을 요청한다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/fe-nextjs/unit09/deploy-skew.png" width="100%">

③에서 요청한 파일이 ②에서 지워졌다는 점이 핵심이다. 이를 **버전 불일치(version skew)**라 하며, 사라진 JS·CSS 요청과 이전 빌드의 Server Function ID 불일치로 나타난다. 완화 방법은 두 가지다.

1. **`deploymentId` 설정**: 정적 자산에 `?dpl=<deploymentId>`가 붙고 클라이언트 내비게이션 요청에 `x-deployment-id` 헤더가 실린다. 서버가 불일치를 감지하면 클라이언트 이동 대신 **전체 새로고침**을 한다. 이때 `useState` 같은 컴포넌트 상태는 사라진다.
2. **옛 자산을 지우지 않기**: 해시 자산을 같은 폴더나 CDN 버킷에 계속 쌓으면 옛 HTML이 요청한 파일이 남아 있어 JS·CSS 누락이 생기지 않는다. Server Function ID 불일치는 이 방법으로 막지 못한다.

<br>

### 8. 흔한 오해 정리

| **오해**                                       | **실제**                                                                          |
| ---------------------------------------------- | --------------------------------------------------------------------------------- |
| **`next/image`는 빌드 때 이미지를 변환한다**   | 요청 시 변환하고 결과를 캐시한다. 그래서 서버 CPU와 캐시 TTL이 관건이다           |
| **브라우저가 구글에서 폰트를 받아 온다**       | 빌드 때 내려받아 self-host한다. 브라우저는 Google에 요청하지 않는다               |
| **`dynamic()`을 쓰면 SSR이 꺼진다**            | 기본은 서버 프리렌더에 포함된다. `ssr: false`를 줄 때만 서버 렌더에서 빠진다      |
| **`'use client'`는 그 파일만 클라이언트로 만든다** | import하는 모듈과 직접 렌더하는 컴포넌트까지 번들에 들어간다. `children`으로 넘긴 서버 컴포넌트는 제외 |
| **정적 파일은 짧게 캐시해야 배포가 빨리 반영된다** | 해시 파일명이 바뀌므로 장기 `immutable`이 맞다. 반영은 HTML이 새 해시를 가리키며 일어난다 |

- 하이드레이션 비용은 클라이언트 번들 크기에 비례하므로(unit07 참고), 번들 최적화는 곧 상호작용 시점(TTI·INP) 최적화다.
- 서버·클라이언트 경계 설계는 unit02, 루트 레이아웃 구성은 unit08을 참고한다.
