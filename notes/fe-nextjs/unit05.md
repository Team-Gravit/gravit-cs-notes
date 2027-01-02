## 재검증 전략

**재검증(Revalidation)**은 캐시된 데이터나 페이지를 "이제 오래됐다"고 표시하고 다시 만들게 하는 과정이다. unit04의 캐시 계층은 "무엇을 저장하는가"였다면, 이 유닛은 **언제 그것을 버리는가**를 다룬다. 시간 기반과 태그·경로 기반의 온디맨드(On-demand) 재검증이 각각 어떤 시점에 캐시를 무효화하는지 알아야 신선도와 비용 사이에서 올바른 지점을 고를 수 있다. 시그니처와 동작은 Next.js 공식 문서(2026-12 확인) 기준이다.

<br>

### 1. 재검증 전략 한눈에 보기

캐시는 성능을 위해 **오래된 데이터를 의도적으로 보여 주는** 장치이고, 얼마나 오래 보여 줘도 되는지는 서비스마다 다르다. 재배포로 캐시를 비우는 것은 느리고 비용이 크므로, 재검증은 **재배포 없이** 특정 데이터·페이지만 골라 갱신하는 수단이다. 전략은 두 축이다.

| **구분**          | **시간 기반**                                   | **온디맨드 (태그·경로)**                         |
| ----------------- | ----------------------------------------------- | ------------------------------------------------ |
| **트리거**        | 지정한 초가 지난 뒤 **다음 요청**               | `revalidateTag`·`revalidatePath`·`updateTag` 호출 |
| **신선도**        | `revalidate`초가 지난 뒤 첫 요청까지는 옛 값    | 호출 즉시 무효화, 새 값은 다음 방문(`"max"`는 재생성이 끝난 뒤 방문)부터|
| **적합한 데이터** | 변경 시점을 알 수 없는 외부 데이터·통계         | 내 시스템에서 바뀌는 데이터 (CMS·관리자·유저 액션) |
| **대표 API**      | `next: { revalidate: N }`, `export const revalidate = N` | `revalidateTag`, `revalidatePath`, `updateTag` |

<br>

### 2. 시간 기반 재검증 — stale-while-revalidate

### 2-1. 동작 흐름

시간 기반 재검증은 만료 시각이 지나도 캐시를 즉시 버리지 않는다. **만료 후 첫 요청에는 오래된 값을 그대로 주고, 백그라운드에서 새 값을 만들어 다음 요청부터 반영**한다. 이것이 stale-while-revalidate 방식이며 ISR(unit01 참고)의 기반이다. 아래는 `revalidate = 60`인 페이지다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/fe-nextjs/unit05/swr-timeline.png" width="100%">

그림에서 볼 점은 61초 요청이 **기다리지 않고 옛 캐시를 받는다**는 것이다. 정확히 "60초 후"가 아니라 "60초 후 첫 방문 이후"에 갱신되므로, 방문이 없는 페이지는 시간이 아무리 지나도 재생성되지 않는다.

<br>

### 2-2. 재생성이 실패하면

재생성 중 오류가 던져지면 **마지막으로 성공한 데이터가 계속 캐시에서 제공**되고, 다음 요청에서 다시 재생성을 시도한다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/fe-nextjs/unit05/revalidate-failure.png" width="100%">

사용자 응답 경로가 원본 API와 분리되어 있어, 원본이 느려지거나 죽어도 **에러 화면 대신 옛 페이지**가 나가고 장애가 사용자에게 번지지 않는다. Next.js 문서도 이 재검증 시스템이 엄격한 일관성보다 **가용성을 우선**한다고 설명한다. 대가는 오래된 내용이 **아무도 모르게** 계속 노출될 수 있다는 점이므로 감지 수단이 필요하다(§9).

<br>

### 2-3. 재생성이 몰릴 때

- 재검증은 **요청이 시작**한다. 만료·무효화 시점에 모든 페이지가 한꺼번에 재생성되지 않고, 방문되는 페이지만 하나씩 재생성된다. `revalidatePath`로 동적 경로 패턴을 지정해도 마찬가지다.
- `revalidate = 60`이면 무효화는 요청이 들어올 때 **최대 60초에 한 번**만 일어난다. stale을 서빙하므로 재생성을 기다리는 요청이 쌓이지도 않는다.
- 한계 ① `revalidatePath('/', 'layout')`처럼 범위를 넓히면 방문되는 모든 페이지가 재생성되어 원본 부하가 급증한다.
- 한계 ② 즉시 만료(`updateTag`, `{ expire: 0 }`)는 stale을 주지 않으므로 다음 요청이 재생성을 **기다린다**.
- 한계 ③ 캐시는 기본적으로 인스턴스마다 따로 있어, 인스턴스가 N대면 같은 페이지가 인스턴스마다 재생성된다(§8).

<br>

### 2-4. 설정 위치 두 가지

```tsx
// ① fetch 단위: 데이터마다 다른 주기
const products = await fetch("https://api.example.com/products", {
  next: { revalidate: 300 },     // 5분
}).then((r) => r.json());

// ② 라우트 세그먼트 단위: 파일 전체의 기본 주기
export const revalidate = 60;     // page.tsx / layout.tsx / route.ts
```

> ⚠️ 한 라우트 안의 layout·page·`fetch`에 서로 다른 `revalidate` 값이 섞이면 **가장 짧은 값이 라우트 전체의 주기**가 된다. `revalidate = 3600`인 페이지에 `revalidate: 10`인 `fetch`가 하나 있으면 페이지는 10초마다 재생성된다. `0`은 항상 동적 렌더링, `false`(기본)는 무기한 캐시이며, 값은 `600`처럼 정적으로 분석 가능해야 한다(`60 * 10`은 불가).

<br>

### 3. 태그 기반 재검증 — `revalidateTag`와 `updateTag`

데이터에 **태그(라벨)**를 붙여 두고, 변경이 발생했을 때 그 태그가 달린 모든 캐시 항목을 한꺼번에 무효화한다. 어떤 페이지가 그 데이터를 쓰는지 몰라도 되므로 **데이터 중심**으로 관리할 수 있다.

```tsx
// lib/posts.ts — 태그 부여
export async function getPosts() {
  const res = await fetch("https://api.example.com/posts", {
    next: { tags: ["posts"] },          // fetch에 태그
  });
  return res.json();
}

export const getPostById = unstable_cache(
  async (id: string) => db.post.findUnique({ where: { id } }),
  ["post-by-id"],
  { tags: ["posts"] }                   // ORM 호출에도 같은 태그 (unit04 참고)
);
```

무효화 방식은 두 번째 인자(프로필)로 정한다. 한 인자 `revalidateTag(tag)`는 deprecated이며 `{ expire: 0 }`과 같게 동작한다.

| **호출**                              | **만료 방식**                                      | **호출 가능 위치**       |
| ------------------------------------- | -------------------------------------------------- | ------------------------ |
| **`revalidateTag(tag, "max")`**       | **stale 표시** → 요청은 옛 값을 받고 뒤에서 재생성 (권장) | 서버 액션·라우트 핸들러 |
| **`revalidateTag(tag, { expire: 0 })`** | 즉시 만료 → 다음 요청이 새 데이터를 기다림       | 서버 액션·라우트 핸들러 |
| **`updateTag(tag)`**                  | 즉시 만료 (내가 쓴 내용을 바로 보여 줄 때)         | **서버 액션만**          |

```tsx
// app/actions.ts (서버 액션, unit06 참고)
"use server";
import { updateTag } from "next/cache";

export async function createPost(formData: FormData) {
  const title = String(formData.get("title"));
  await db.post.create({ data: { title } });
  updateTag("posts");   // 즉시 만료 → 새 데이터로 다시 렌더링
}
```

- 무효화된 항목은 호출 순간이 아니라 **다음 요청 때** 재생성되고, 그 데이터를 쓰는 정적 라우트의 전체 라우트 캐시도 함께 무효화된다. 단, 서버 액션의 `updateTag`·`{ expire: 0 }`·`revalidatePath`는 응답 안에서 현재 경로를 바로 다시 렌더링한다(`"max"`는 하지 않는다).
- 태그는 `["posts", "post-42"]`처럼 여러 개 붙일 수 있다. 다만 상세에도 `posts`를 붙이면 `posts`를 무효화할 때 모든 상세가 함께 무효화된다. 목록에는 `posts`, 상세에는 `post-42`만 붙이고 두 태그를 무효화하면 "글 하나 수정 → 그 글 상세 + 목록"만 갱신된다. 태그는 대소문자를 구분하고 256자를 넘으면 무시된다.
- Cache Components(`cacheComponents`, 16에서 도입)를 켠 프로젝트는 `unstable_cache` 대신 `'use cache'`와 `cacheTag`로 태그를 붙인다(unit04 참고).

<br>

### 4. 경로 기반 재검증 — `revalidatePath`

특정 **URL 경로 단위**로 전체 라우트 캐시와 그 경로가 사용한 데이터 캐시를 무효화한다. 태그를 붙이지 않은 데이터나 "이 페이지를 통째로 새로 만들어라"가 목적일 때 쓴다. 다음 방문 때 재생성된다.

| **호출 형태**                                  | **무효화 범위**                                 |
| ---------------------------------------------- | ----------------------------------------------- |
| **`revalidatePath('/blog/hello')`**            | 해당 URL 하나                                   |
| **`revalidatePath('/blog/[slug]', 'page')`**   | 패턴에 맞는 모든 페이지 (그 아래 하위 페이지는 제외) |
| **`revalidatePath('/blog', 'layout')`**        | 그 레이아웃과 아래 중첩 레이아웃·모든 페이지    |
| **`revalidatePath('/', 'layout')`**            | 사이트 전체 (클라이언트 캐시까지 비움)          |

동적 세그먼트가 있는 경로는 `type`이 필수다. `revalidatePath`는 **그 경로만** 갱신하고 같은 태그를 쓰는 다른 페이지는 건드리지 않는다. 그래서 `revalidatePath("/blog")`와 `updateTag("posts")`를 함께 호출하는 패턴을 쓴다.

> ⚠️ **범위를 넓게 잡는 습관의 비용**: 넓은 `layout` 무효화는 서버 부하를 키운다(§2-3). 태그로 좁힐 수 있으면 태그를 우선한다.

<br>

### 5. 외부 이벤트로 무효화하기 — 웹훅 + 라우트 핸들러

CMS나 관리자 시스템처럼 **Next.js 밖에서 데이터가 바뀌는 경우**, 라우트 핸들러를 만들어 외부에서 호출하게 한다. `updateTag`는 서버 액션에서만 쓸 수 있으므로 여기서는 `revalidateTag`를 쓴다.

```tsx
// app/api/revalidate/route.ts
import { NextRequest, NextResponse } from "next/server";
import { revalidateTag } from "next/cache";

export async function POST(req: NextRequest) {
  const secret = req.headers.get("x-revalidate-secret");
  if (secret !== process.env.REVALIDATE_SECRET) {
    return NextResponse.json({ ok: false }, { status: 401 });
  }
  const { tag } = (await req.json()) as { tag: string };
  // 발행 즉시 반영이 필요하면 { expire: 0 }
  revalidateTag(tag, "max");
  return NextResponse.json({ ok: true, revalidated: tag });
}
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/fe-nextjs/unit05/webhook-revalidate.png" width="100%">

비밀 키 검증 없이 노출하면 누구나 캐시를 무효화해 **서버를 재생성 폭주로 몰아넣을 수 있다**.

<br>

### 6. 호출 위치에 따른 차이

| **호출 위치·방식**                          | **서버 캐시**                      | **열려 있는 브라우저 화면**                  |
| ------------------------------------------- | ---------------------------------- | -------------------------------------------- |
| **서버 액션 + `revalidatePath`**            | 다음 방문 때 재생성                | 보고 있는 경로면 **즉시 갱신**               |
| **서버 액션 + `updateTag`·`{ expire: 0 }`** | 즉시 만료                          | 현재 경로를 다시 렌더링하고 클라이언트 캐시를 비움 |
| **서버 액션 + `revalidateTag(…, "max")`**   | stale 표시                         | 다시 렌더링하지 않음                         |
| **라우트 핸들러**                           | 태그·경로 무효화 (다음 방문 때 재생성) | 즉시 갱신하지 않음 (웹훅·외부 연동용)     |
| **클라이언트 컴포넌트·프록시**              | 호출 불가                          | -                                            |

> 💡 서버 액션에서 재검증하면 화면이 바로 바뀌는 이유는, 액션 응답에 **갱신된 UI가 함께 실려** 클라이언트가 현재 경로를 갱신하기 때문이다. 라우트 핸들러에는 이 경로가 없다. 브라우저 라우터 캐시는 unit04, 서버 액션 흐름은 unit06을 참고한다.

<br>

### 7. 빌드에 없는 페이지 — `generateStaticParams`와 `dynamicParams`

상품 상세가 수십만 개면 빌드 때 전부 만들 수 없다. `generateStaticParams`로 **일부만 미리 생성**하고, 나머지는 첫 요청 때 생성해 캐시한 뒤 `revalidate`로 갱신한다. 대량 페이지를 `next build` 시간 증가 없이 다루는 것이 ISR의 목적이다.

```tsx
// app/products/[id]/page.tsx
export const revalidate = 3600;       // 1시간마다 재생성
export const dynamicParams = true;    // 기본값

export async function generateStaticParams() {
  // 인기 상품만 빌드 때 생성
  const top = await getTopProducts(1000);
  return top.map((p) => ({ id: String(p.id) }));
}
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/fe-nextjs/unit05/dynamic-params.png" width="100%">

목록에 없는 경로를 **처음 여는 사용자**는 캐시가 없으므로 렌더링이 끝날 때까지 기다린다(응답 헤더 `x-nextjs-cache: MISS`). 그 뒤 방문자는 캐시를 받는다. 그래서 첫 방문 지연이 눈에 띄는 인기 경로만 미리 생성한다. 선택 기준은 경로 집합이다.

| **경로 집합**                      | **선택**               | **이유**                                         |
| ---------------------------------- | ---------------------- | ------------------------------------------------ |
| **계속 늘어남** (상품·글)          | `true` (기본)          | 새 경로도 요청 시 생성. 존재하지 않는 항목은 404 |
| **고정되고 작음** (약관·카테고리)  | `false`                | 목록 밖은 렌더링 시도 없이 404                   |

Cache Components를 켜면 `dynamicParams` 옵션이 없고, 목록 밖 경로는 요청 시 처리되므로 데이터가 없을 때 `notFound()`를 직접 호출한다.

<br>

### 8. 여러 인스턴스와 배포에서의 재검증

ISR 페이지와 데이터 캐시는 같은 서버 캐시를 쓰고, 기본 저장소는 **인스턴스의 로컬 디스크·메모리**다. 인스턴스가 여러 대면 각자 따로 서빙하고 재생성하며, `revalidateTag`·`revalidatePath`는 **호출을 받은 인스턴스에만** 적용된다. 웹훅이 로드밸런서를 거쳐 한 대에만 도착하면 나머지는 옛 값을 계속 주므로 새로고침마다 내용이 달라진다. 해결은 Redis·S3 같은 공유 저장소를 쓰는 캐시 핸들러로 기본 캐시를 교체해 무효화가 전 인스턴스에 적용되게 하는 것이다. ISR 응답에는 `s-maxage`와 `stale-while-revalidate` Cache-Control이 붙으므로, 이를 따르는 앞단 CDN은 원본에서 무효화한 뒤에도 앞단 사본을 한동안 계속 내보낼 수 있다. 캐시 저장 위치와 재배포 시 동작은 unit04 §7을 참고한다.

<br>

### 9. 재검증이 조용히 실패할 때 — 감지와 추적

재생성이 계속 실패해도 사용자는 옛 페이지만 보므로 오류가 드러나지 않는다. 응답 헤더 **`x-nextjs-cache`**가 첫 단서다.

| **값**            | **뜻**                                   | **점검 포인트**                                    |
| ----------------- | ---------------------------------------- | -------------------------------------------------- |
| **`HIT`**         | 캐시에서 제공                            | 정상                                               |
| **`STALE`**       | 캐시에서 제공하고 뒤에서 재검증 중       | 만료 시간이 한참 지났는데도 계속 `STALE`이면 재생성이 끝나지 못하는 것 |
| **`MISS`**        | 캐시에 없어 새로 렌더링                  | 빌드에 없는 경로의 첫 방문                         |
| **`REVALIDATED`** | 온디맨드 재검증으로 재생성               | 웹훅이 반영됐는지 확인                             |

대표 페이지의 `x-nextjs-cache`와 본문 갱신 시각을 원본과 비교하고, 재생성 중 던져진 오류를 로그로 수집하면 조용한 실패를 잡을 수 있다. 일부 인스턴스에서만 옛 값이 보이면 무효화 호출이 도착한 인스턴스가 하나뿐인 경우가 많다(§8).

<br>

### 10. 정리 — 면접·실무 체크포인트

- 시간 기반은 가장 짧은 `revalidate`가 이기고, 실패하면 마지막 성공본을 유지하므로 **감지 수단**이 필요하다.
- 온디맨드는 태그 우선이다. 권장은 `revalidateTag(tag, "max")`, 즉시 반영은 서버 액션의 `updateTag`·웹훅의 `{ expire: 0 }`이다.
- 외부 변경은 **비밀 키로 보호된 라우트 핸들러 + 웹훅**으로 받으며, 열려 있는 화면은 즉시 갱신되지 않는다.
- 대량 페이지는 `generateStaticParams`로 일부만 미리 만들고 `dynamicParams`로 나머지를 처리한다.
- 인스턴스가 여러 대면 **무효화가 받은 인스턴스에만** 적용되므로 공유 캐시 핸들러가 필요하다.
- 선택 기준: 변경 시점을 **내가 알면 온디맨드**, **모르면 시간 기반**, 개인화 데이터는 동적 렌더링(unit01 참고).
