## 데이터 페칭과 폭포수

App Router에서는 서버 컴포넌트가 직접 `async/await`로 데이터를 가져오므로 페칭 코드가 단순해지지만, 그만큼 **요청 폭포수(Waterfall)**가 생기기 쉽다. 폭포수가 왜 생기는지, 병렬 페칭·프리로드·경계(`Suspense`·`error.js`) 배치로 응답 시간과 장애 범위를 어떻게 줄이는지 이해하면 "페이지가 왜 느린가"에 구조적으로 답할 수 있다. 이 노트는 Next.js 15 이후(`params`가 Promise) 기준이고, 16에서 달라진 부분은 본문에 따로 적었다.

<br>

### 1. App Router의 데이터 페칭 방식

| **방식**                          | **실행 위치**    | **특징**                                                         |
| --------------------------------- | ---------------- | ---------------------------------------------------------------- |
| **서버 컴포넌트 + `fetch`**       | 서버             | 가장 기본. 캐시·재검증 옵션을 `fetch`에 직접 지정(unit04·05 참고) |
| **서버 컴포넌트 + ORM·DB 클라이언트** | 서버         | `fetch`가 아니라서 `fetch`의 캐시 옵션이 적용되지 않는다          |
| **라우트 핸들러(`route.ts`)**     | 서버             | 외부 클라이언트나 클라이언트 컴포넌트가 호출하는 API 엔드포인트  |
| **클라이언트 컴포넌트 + SWR·TanStack Query** | 브라우저 | 실시간성·낙관적 업데이트·폴링이 필요한 경우                      |
| **서버 액션**                     | 서버             | 변경(mutation) 전용. 조회에 쓰면 병렬화가 막힌다(unit06 참고)    |

```tsx
// app/posts/page.tsx — 서버 컴포넌트에서 직접 await
export default async function PostsPage() {
  const res = await fetch("https://api.example.com/posts");
  const posts: { id: string; title: string }[] = await res.json();
  return <ul>{posts.map((p) => <li key={p.id}>{p.title}</li>)}</ul>;
}
```

- 현재 문서 기준 `fetch`는 기본적으로 캐시되지 않고, 요청이 끝날 때까지 **페이지 렌더링을 막는다**. 그래서 느린 요청 하나가 화면 전체를 붙잡는다. 캐시 옵션은 unit04, 변경 뒤 무효화는 unit05·06에서 다룬다.
- 서버 컴포넌트에서 같은 앱의 `/api/...` 라우트 핸들러를 `fetch`로 부르지 말고 데이터 함수를 직접 import한다. 같은 서버 안이라 불필요한 네트워크 왕복이다.

> 💡 ORM 결과를 요청 사이에 캐시하는 `unstable_cache`(14에서 도입)는 Next.js 16에서 대부분 `use cache` 지시자로 대체됐다. 다만 배포를 넘어 유지돼야 하는 `fetch` 아닌 데이터는 여전히 `unstable_cache`를 쓴다(공식 문서). 자세한 비교는 unit04를 참고한다.

<br>

### 2. 폭포수(Waterfall)는 왜 생기는가

폭포수는 **앞 요청이 끝나야 다음 요청이 시작되는 직렬 구조**다. 원인은 두 가지다.

| **원인**              | **왜 직렬이 되나**                                              |
| --------------------- | --------------------------------------------------------------- |
| **순차 `await`**      | 같은 컴포넌트 안에서 앞 `await`가 끝나야 다음 줄이 실행된다      |
| **컴포넌트 중첩**     | 부모가 `await`를 마쳐야 자식이 렌더링을 시작한다 (단계 수 = `await`하는 컴포넌트가 중첩된 수) |

```tsx
// ❌ 서로 독립적인 두 요청을 순서대로 기다림
export default async function Page() {
  const user = await getUser();        // 200ms
  const posts = await getPosts();      // user와 무관한데 끝난 뒤에야 시작
  const banners = await getBanners();  // 200ms
  return <Layout user={user} posts={posts} banners={banners} />;
}

// ❌ 부모가 profile을 다 받아야 <Feed/>가 렌더링을 시작
export default async function Page2() {
  const profile = await getProfile();
  return (<><ProfileCard profile={profile} /><Feed /> {/* 내부 getFeed()는 profile과 무관 */}</>);
}
```

중첩 폭포수는 부모가 `await`하지 않고 **Promise만 만들어 자식에게 넘기면** 풀린다. 자식이 각자 `await`하므로 두 요청이 같이 출발한다.

```tsx
export default function Page2() {            // async가 아니다
  const profile = getProfile();              // 요청만 출발
  const feed = getFeed();
  return (<><ProfileCard profile={profile} /><Feed feed={feed} /></>);
}
```

<br>

### 3. 병렬 페칭 패턴

### 3-1. `Promise.all`로 독립 요청 묶기

서로 의존하지 않는 요청은 **먼저 모두 시작한 뒤** 한 번에 기다린다.

```tsx
export default async function Page() {
  const [user, posts, banners] = await Promise.all([getUser(), getPosts(), getBanners()]);
  return <Layout user={user} posts={posts} banners={banners} />;
}
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/fe-nextjs/unit03/waterfall-vs-parallel.png" width="100%">

- 각 요청이 200ms면 순차는 합산(600ms), 병렬은 가장 느린 요청(200ms)이 총 시간이다.
- 하나라도 거부되면 `Promise.all` 전체가 실패한다. 일부 실패를 허용하려면 `Promise.allSettled`를 쓴다.
- 의존 관계가 진짜 있는 요청(유저 ID → 그 유저의 주문)은 병렬화할 수 없다. API를 합치거나(BFF), 뒤 요청을 자식 컴포넌트로 내리고 `Suspense`로 감싸 먼저 보여 줄 부분을 늦추지 않는다.

<br>

### 3-2. 프리로드(Preload) 패턴

앞선 블로킹 작업 때문에 데이터 요청이 늦게 출발할 때, 입력값을 이미 아는 부모가 **요청만 먼저 걸어 두는** 패턴이다. 같은 호출이 두 번 일어나도 네트워크 요청이 한 번만 나가려면 중복 제거가 필요하다.

| **데이터 소스**     | **중복 제거 방법**                                     |
| ------------------- | ------------------------------------------------------ |
| **`fetch` (GET)**   | Next.js가 같은 URL·옵션의 요청을 렌더링 한 번 동안 자동 메모이제이션 |
| **ORM·DB 호출**     | `React.cache`로 감싼다                                 |

```tsx
// lib/data.ts
import { cache } from "react";

export const getItem = cache(async (id: string) => db.item.findUnique({ where: { id } }));
export const preloadItem = (id: string) => { void getItem(id); }; // 결과를 기다리지 않고 요청만 시작

// app/items/[id]/page.tsx
export default async function Page({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  preloadItem(id);                                 // ① 요청 출발
  const ok = await checkIsAvailable(id);           // ② 이 작업을 하는 동안 ①이 진행 중
  return ok ? <Item id={id} /> : null;             // ③ Item 안의 getItem(id)은 ①의 결과를 재사용
}
```

> ⚠️ `React.cache`와 `fetch` 메모이제이션은 **한 번의 서버 렌더링 안에서만** 결과를 공유하고, 요청이 끝나면 사라진다. 요청 사이에 유지되는 데이터 캐시(unit04)와 혼동하면 안 된다. 라우트 핸들러는 컴포넌트 트리 밖이라 `fetch` 메모이제이션이 적용되지 않는다.

<br>

### 4. Suspense 경계 배치 — "기다리는 단위"를 쪼갠다

`Promise.all`은 요청을 병렬화하지만 **가장 느린 요청이 끝날 때까지 화면 전체가 대기**한다. `Suspense`로 경계를 나누면 빠른 부분을 먼저 보내고 느린 부분은 스트리밍(unit07 참고)으로 나중에 채운다.

```tsx
export default function Page() {
  return (
    <>
      <Header />                                   {/* 데이터 의존 없음 → 즉시 */}
      <Suspense fallback={<PostsSkeleton />}><Posts /></Suspense>
      <Suspense fallback={<RecommendSkeleton />}><Recommendations /></Suspense> {/* 느린 API */}
    </>
  );
}
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/fe-nextjs/unit03/suspense-streaming.png" width="100%">

| **경계 배치 기준**                     | **이유**                                              |
| -------------------------------------- | ----------------------------------------------------- |
| **느린 데이터를 쓰는 컴포넌트 바로 위** | 경계가 너무 위에 있으면 빠른 콘텐츠까지 같이 기다린다 |
| **속도가 다른 데이터는 다른 경계**     | 같은 경계 안에서는 가장 느린 것에 맞춰진다            |
| **한 덩어리로 보이는 영역은 한 경계**  | 너무 잘게 쪼개면 스켈레톤이 따로 튀어 레이아웃 시프트가 커진다 |

> 💡 `Promise.all`은 "요청을 동시에 출발시키는 기법", `Suspense`는 "결과를 따로따로 보여 주는 기법"이다. 대체 관계가 아니라 함께 쓴다. 한 컴포넌트가 필요로 하는 여러 데이터는 `Promise.all`로, 서로 다른 영역은 `Suspense`로 분리한다.

<br>

### 5. 로딩·에러 경계 — `loading.js`, `Suspense`, `error.js`

`loading.js`는 같은 세그먼트의 `page.js`와 그 하위를 자동으로 `Suspense`로 감싸는 파일 규칙이고, `error.js`는 같은 범위를 에러 경계로 감싼다. 컴포넌트 계층에서 `error.js`가 `loading.js`·`page.js`·하위 `layout.js`를 감싼다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/fe-nextjs/unit03/segment-boundaries.png" width="100%">

| **항목**             | **`loading.js`**                              | **직접 쓴 `Suspense`**                    |
| -------------------- | --------------------------------------------- | ----------------------------------------- |
| **범위**             | 세그먼트의 `page.js`와 하위 전체              | 감싼 컴포넌트만                           |
| **내비게이션 시**    | 레이아웃을 즉시 보이고 로딩 UI를 보여 줌      | 경계 밖 콘텐츠는 즉시, 안쪽만 폴백        |
| **같은 세그먼트 `layout`의 느린 데이터** | 덮지 못해 내비게이션이 막힌다 | 그 데이터 접근을 직접 감싸면 해결된다     |

그래서 공식 문서는 `loading.js`보다 **런타임·캐시되지 않는 데이터에 가까운 `Suspense`**를 권한다. `loading.js`는 페이지 전체를 한 번에 대체하는 안전망으로 두면 된다.

**에러가 번지는 범위**는 `error.js` 위치로 정한다.

- 에러는 **가장 가까운 상위 `error.js`**로 올라간다. 에러가 난 세그먼트 안쪽만 폴백으로 바뀌고 상위 `layout`은 유지된다.
- `error.js`는 **같은 세그먼트의 `layout.js`·`template.js`는 감싸지 못한다.** 그 에러는 한 단계 위 세그먼트의 `error.js`가 받는다. 루트 레이아웃 에러는 `global-error.js`가 받으며 자체 `<html>`·`<body>`를 그려야 한다.
- 에러 경계는 클라이언트 컴포넌트여야 한다. 서버 컴포넌트가 던진 에러의 `message`는 프로덕션에서 일반 문구로 바뀌고, 서버 로그와 맞출 `error.digest`가 붙는다.
- `retry()`는 경계의 자식을 다시 가져와 렌더링한다(16.3에서 안정화). `reset()`은 다시 가져오지 않고 에러 상태만 지워 다시 렌더링한다.

**일부가 실패해도 나머지를 살리는 설계**: 독립적인 영역을 각자의 경계로 나눈다. 세그먼트로 나눌 수 없는 한 페이지 안의 영역은 `next/error`의 `catchError`로 컴포넌트 단위 경계를 만든다. 한 컴포넌트가 여러 데이터를 받고 일부 실패를 허용한다면 `Promise.allSettled`로 성공분만 쓴다.

> ⚠️ 로그인 실패, 폼 검증 실패처럼 **예상되는 에러는 던지지 않고 값으로 돌려준다**(`notFound()` 같은 전용 함수도 있다). `error.js`는 버그 같은 예외를 위한 경계다.

<br>

### 6. 클라이언트로 데이터 넘기기 — Promise 전달과 `use()`

느린 데이터를 서버에서 `await`하지 않고 **Promise를 props로 클라이언트 컴포넌트에 넘기면**, 서버는 즉시 HTML을 보내고 클라이언트가 `use()`로 풀어 렌더링한다. 직렬화 제약(unit02 참고)에서 Promise는 허용되는 값이다.

```tsx
// app/page.tsx (서버)
export default function Page() {
  const commentsPromise = getComments(); // await 하지 않음
  return (
    <Suspense fallback={<p>댓글 불러오는 중...</p>}>
      <Comments promise={commentsPromise} />
    </Suspense>
  );
}

// app/comments.tsx (클라이언트)
"use client";
import { use } from "react";

export function Comments({ promise }: { promise: Promise<{ id: string; body: string }[]> }) {
  const comments = use(promise); // 해결될 때까지 가장 가까운 Suspense fallback 표시
  return <ul>{comments.map((c) => <li key={c.id}>{c.body}</li>)}</ul>;
}
```

> ⚠️ 서버 액션은 조회에 쓰지 않는다. Next.js 클라이언트는 서버 액션을 **한 번에 하나씩** 순서대로 보내므로 `Promise.all`로 병렬화할 수 없다. 조회는 서버 컴포넌트나 라우트 핸들러, 변경만 서버 액션으로 나눈다(unit06 참고).

<br>

### 7. 정리 — 면접·실무 체크포인트

| **상황**                                  | **선택**                                            |
| ----------------------------------------- | --------------------------------------------------- |
| **독립적인 요청이 한 컴포넌트에 여러 개** | `Promise.all`로 병렬화                              |
| **자식이 쓸 데이터를 부모가 알고 있음**   | 프리로드 (`cache()` + 요청만 먼저 시작)             |
| **속도가 다른 영역이 한 페이지에 공존**   | 영역별 `Suspense` 경계 + 스트리밍                   |
| **한 영역이 실패해도 나머지는 보여야 함** | 영역별 에러 경계(`error.js`·`catchError`)           |
| **느린 데이터를 클라이언트에서 처리**     | Promise를 props로 전달 + `use()`                    |
| **의존 관계가 있어 병렬화 불가**          | API 병합(BFF) 또는 하위 컴포넌트로 내려 스트리밍    |

- 요청 메모이제이션과 데이터 캐시는 unit04, 스트리밍 SSR은 unit07을 참고한다.
