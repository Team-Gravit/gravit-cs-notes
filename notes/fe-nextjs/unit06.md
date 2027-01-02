## 서버 액션

**서버 액션(Server Action)**은 `"use server"` 지시자를 붙인 비동기 함수로, 클라이언트에서 호출하면 Next.js가 자동으로 POST 요청을 만들어 **서버에서 실행**해 주는 데이터 변경(mutation) 수단이다. 서버 액션이 없으면 변경 하나마다 아래 작업을 직접 이어 붙여야 한다.

| **단계**           | **API 라우트 방식**                    | **서버 액션**                          |
| ------------------ | -------------------------------------- | -------------------------------------- |
| **엔드포인트**     | `route.ts`를 만들고 메서드·경로 설계   | 함수 하나를 export                     |
| **호출**           | `fetch`로 JSON 직렬화·로딩·에러 처리   | `<form action={함수}>`로 연결          |
| **화면 갱신**      | 응답 후 `router.refresh()` 등 수동     | 즉시 재검증하면 같은 응답에 새 화면이 실림 |

편한 만큼 "함수처럼 보이는 공개 HTTP 엔드포인트"라는 본질을 잊으면 보안 문제로 이어진다(4장).

<br>

### 1. 서버 액션의 동작 원리

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/fe-nextjs/unit06/action-roundtrip.png" width="100%">

- 그림의 ②·③이 한 요청 안에서 일어난다는 점을 보자. 액션이 즉시 재검증을 호출하면 Next.js는 같은 요청에서 현재 경로를 다시 렌더링해 **반환값과 새 RSC 페이로드를 한 스트림으로** 돌려준다. 후속 `fetch`가 필요 없다.
- 빌드 시 클라이언트 번들에는 함수 본체 대신 **액션 ID와 디스패처**가 들어가고, 구현은 서버에 남는다(unit02 직렬화 제약 참고).
- 서버 컴포넌트 안에서 인라인으로 정의하거나, `"use server"`를 파일 최상단에 쓴 별도 파일(`actions.ts`)에서 export해 클라이언트 컴포넌트가 import할 수 있다.

> 💡 `"use client"`는 "경계"를 선언하지만, `"use server"`는 "이 함수를 **서버에서 실행되는 원격 호출 대상**으로 노출하라"는 뜻이다. 두 지시자는 대칭이 아니며, 컴포넌트 파일에 `"use server"`를 붙인다고 서버 컴포넌트가 되는 것도 아니다.

> ⚠️ **액션은 직렬로 실행되며, 연속 호출은 순서대로 대기한다**: 같은 클라이언트가 액션을 연달아 호출하면 Next.js가 하나씩 보낸다. 두 번째는 첫 번째가 끝나야, 세 번째는 두 번째가 끝나야 출발한다. 대기열은 **클라이언트 디스패처**에 있고 서버는 큐를 두지 않는다. 서버에는 요청이 도착하는 대로 독립 실행되므로 다른 사용자의 액션은 동시에 돈다. 그래서 `Promise.all`로 액션을 병렬화할 수 없고, 조회 용도로 쓰면 병렬 페칭(unit03 참고)의 이점을 잃는다.

<br>

### 2. 폼 처리 기본 패턴

### 2-1. `<form action>`과 액션 시그니처

```tsx
// app/posts/actions.ts
"use server";
import { revalidatePath } from "next/cache";
import { redirect } from "next/navigation";

export type PostState = { ok: boolean; message?: string };

export async function createPost(prev: PostState, formData: FormData) {
  const title = String(formData.get("title") ?? "").trim();
  if (!title) return { ok: false, message: "제목은 필수입니다" }; // 예상 에러는 반환

  const post = await db.post.create({ data: { title } });
  revalidatePath("/posts");        // 목록 갱신
  redirect(`/posts/${post.id}`);   // throw로 동작하므로 마지막에, try/catch 밖에서
}
```

- `<form action={서버액션}>`은 서버 컴포넌트 페이지에서 JavaScript가 로드되기 전에 제출해도 일반 HTML 폼 제출로 동작한다(점진적 향상). `useActionState`로 감싼 서버 함수를 쓰면 `permalink` 인자로 JS 전 제출 시 이동할 URL을 지정할 수 있다. 하이드레이션(unit07 참고) 후에는 페이지 전환 없는 fetch로 바뀐다.
- `useActionState`에 넘기는 액션은 시그니처가 **`(prevState, formData)`**로 바뀐다. 폼에 직접 연결하는 단순한 경우는 `(formData)`만 받는다.

<br>

### 2-2. 로딩·결과 표시 훅 역할 분담

| **훅**               | **역할**                                                | **쓰는 곳**                                   |
| -------------------- | ------------------------------------------------------- | --------------------------------------------- |
| **`useActionState`** | 액션 반환값을 `state`로, 실행 중 여부를 `isPending`으로 | 폼 결과(검증 메시지·성공)를 화면에 표시. React 19 / Next.js 15 기준 이름이며 14에서는 `useFormState` |
| **`useFormStatus`**  | 부모 `<form>`의 제출 중 여부(`pending`)                 | 제출 버튼 등 **자식** 컴포넌트                |
| **`useTransition`**  | `startTransition`으로 감싼 액션의 `isPending`           | `<form>` 없이 버튼 클릭 등으로 액션을 호출    |
| **`useOptimistic`**  | 액션이 진행되는 동안 보여 줄 임시 값                    | 좋아요·댓글 등 (2-4)                          |

```tsx
"use client";
import { useActionState, useTransition } from "react";
import { useFormStatus } from "react-dom";
import { createPost, deletePost, type PostState } from "./actions";

function SubmitButton() {                       // form의 자식이어야 한다
  const { pending } = useFormStatus();
  return <button disabled={pending}>{pending ? "저장 중..." : "작성"}</button>;
}

export function PostForm() {
  const [state, formAction] = useActionState<PostState, FormData>(
    createPost, { ok: false }
  );
  return (
    <form action={formAction}>
      <input name="title" />
      {state.message && <p role="alert">{state.message}</p>}
      <SubmitButton />
    </form>
  );
}

export function DeleteButton({ id }: { id: string }) {
  const [isPending, startTransition] = useTransition();   // form 없이 호출
  return (
    <button disabled={isPending}
      onClick={() => startTransition(() => deletePost({ id }))}>삭제</button>
  );
}
```

- **`prevState`를 받는 이유**: `useActionState`는 리듀서처럼 동작한다. 액션이 반환한 값이 다음 호출의 `prevState`가 되고, 연속 호출은 순서대로 큐에 쌓여 앞 결과를 받는다. 첫 호출의 `prevState`는 `initialState`다.
- **상태 객체 설계**: 화면이 분기할 수 있게 `{ ok, message, fieldErrors }`처럼 성공 여부와 표시할 값만 담는다. 반환값은 클라이언트로 직렬화되므로 DB 레코드를 통째로 넣지 않는다.
- **`useFormStatus`가 자식에서만 동작하는 이유**: 이 훅은 **부모 `<form>`의 제출 상태를 읽는 구조**라서, 같은 컴포넌트가 렌더링하는 `<form>`은 추적하지 못하고 `pending`이 항상 `false`다. 버튼을 `<form>`과 같은 컴포넌트에 두면 로딩 표시가 안 되므로, 위 `SubmitButton`처럼 별도 컴포넌트로 분리한다. 같은 컴포넌트에서 `useActionState`의 `isPending`을 쓰면 분리 없이도 된다.

<br>

### 2-3. 에러 처리 — 예상 에러와 예상 밖 에러

| **구분**          | **예시**                           | **처리**                                                  |
| ----------------- | ---------------------------------- | --------------------------------------------------------- |
| **예상 에러**     | 입력 검증 실패, 중복 제목, 권한 없음 | `throw`하지 않고 **반환값**으로 돌려 `useActionState`로 표시 |
| **예상 밖 에러**  | DB 장애, 코드 버그                 | `throw`하여 가장 가까운 **`error.tsx` 에러 바운더리**가 처리 |

- `useActionState`의 액션이 throw하면 React가 대기 중인 액션을 모두 취소하고 가장 가까운 에러 바운더리를 보여 준다. `startTransition` 안에서 잡히지 않은 에러도 같은 경로로 바운더리까지 올라간다. 에러 바운더리는 이벤트 핸들러의 에러는 잡지 않으므로, 핸들러에서 직접 호출할 때는 try/catch 후 상태로 표시한다.
- 프로덕션에서 서버가 throw한 에러의 상세 메시지는 클라이언트에 그대로 전달되지 않고 일반 메시지로 대체된다. 사용자에게 보여 줄 문구는 반드시 반환값으로 돌려준다.
- `redirect()`와 `notFound()`는 예외를 던져 동작하므로 `try/catch`로 감싸면 catch에 잡혀 이동이 실패한다. 해결은 try 안에서는 DB 작업만 하고 `redirect`는 try/catch 밖에서 호출하는 것이다.

<br>

### 2-4. 낙관적 업데이트 — `useOptimistic`

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/fe-nextjs/unit06/optimistic-success-fail.png" width="100%">

```tsx
"use client";
import { useOptimistic } from "react";
import { likePost } from "./actions";

export function LikeButton({ id, likes }: { id: string; likes: number }) {
  const [optimisticLikes, addLike] = useOptimistic(likes, (cur, n: number) => cur + n);
  return (
    <form action={async () => {
      addLike(1);                                   // 즉시 +1 표시
      const res = await likePost(id);               // 서버 액션
      if (!res.ok) alert(res.message);              // 실패 시 값은 자동 복귀
    }}>
      <button>♥ {optimisticLikes}</button>
    </form>
  );
}
```

- 낙관적 값은 **액션이 진행되는 동안에만** 보인다. 끝나면 React는 `useOptimistic`의 첫 인자(실제 값 `likes`)를 렌더링한다. 성공하면 서버 재렌더로 `likes`가 갱신되어 값이 수렴하고, 실패하면 `likes`가 그대로이므로 화면이 이전 값으로 돌아간다. 실패를 알리는 일은 개발자 몫이라 반환값이나 catch로 메시지를 보여 준다.
- 설정 함수(`addLike`)는 **액션 또는 트랜지션 안에서** 호출해야 한다. `<form action>`의 액션 안은 해당한다. 밖에서 부르면 값이 잠깐 보였다가 바로 되돌아간다.

> ⚠️ 낙관적 업데이트는 **실패 확률이 낮고 틀려도 되돌리기 쉬운** 변경(좋아요, 댓글)에 맞다. 결제·재고 차감처럼 서버 검증(잔액, 재고, 중복 요청)에 따라 결과가 달라지는 작업은 성공했다고 먼저 보여 주면 사용자가 잘못된 결과를 믿게 된다. 이런 작업은 `isPending`으로 버튼을 막고 서버가 확정한 반환값을 받은 뒤에 화면을 바꾼다.

<br>

### 3. 변경 후 재검증과 화면 갱신

액션이 데이터를 바꾼 뒤에는 관련 캐시(unit04 참고)를 `revalidatePath`·`revalidateTag`로 무효화해야 화면에 반영된다. `revalidatePath`·`updateTag`처럼 즉시 무효화하는 호출을 액션 안에서 하면 위 그림의 ②·③처럼 같은 응답에 새 화면이 실린다(SWR 프로필의 `revalidateTag`는 예외). 어떤 재검증 함수를 고를지, 즉시 반영되는 호출과 백그라운드 갱신 뒤 이후 읽기에 반영되는 호출(직후 읽기는 이전 값)의 차이는 unit05를 참고한다.

- `redirect`는 예외를 던지므로 이후 코드가 실행되지 않는다. 이동한 페이지가 최신 데이터를 보려면 재검증을 `redirect` 앞에 둔다. 재검증 함수들은 throw하지 않아 호출 뒤에도 코드가 이어진다.
- **쿠키 쓰기(`(await cookies()).set(...)`)는 서버 액션(또는 라우트 핸들러) 안에서만 가능하다.** 서버 컴포넌트는 응답 스트리밍이 시작된 뒤 렌더링되어 헤더를 쓸 수 없기 때문이다. 로그인·설정 변경처럼 쿠키를 바꾸는 작업이 액션에 맡겨지는 이유다.

<br>

### 4. 보안 고려사항 — "함수"가 아니라 "공개 엔드포인트"

서버 액션은 **POST를 보낼 수 있는 누구나 호출할 수 있는 엔드포인트**다. 버튼을 숨기거나 페이지 접근을 막아도 액션은 보호되지 않는다. 페이지의 인증 확인은 액션에 이어지지 않는다.

```tsx
// ❌ 안티패턴: 페이지에서 권한을 확인했으니 액션은 믿고 실행
"use server";
export async function deletePost(id: string) {
  await db.post.delete({ where: { id } });   // 누구나 임의 id로 호출 가능
}
```

```tsx
// ✅ 개선: 액션 안에서 인증 → 입력 검증 → 인가
"use server";
import { z } from "zod";
import { revalidatePath } from "next/cache";

const schema = z.object({ id: z.string().uuid() });

export async function deletePost(input: unknown) {
  const session = await getSession();                 // ① 인증
  if (!session) return { ok: false, message: "로그인이 필요합니다" };

  const parsed = schema.safeParse(input);             // ② 입력 검증
  if (!parsed.success) return { ok: false, message: "잘못된 요청" };

  const post = await db.post.findUnique({ where: { id: parsed.data.id } });
  if (post?.authorId !== session.userId)              // ③ 인가(소유권)
    return { ok: false, message: "권한 없음" };

  await db.post.delete({ where: { id: parsed.data.id } });
  revalidatePath("/posts");
  return { ok: true };
}
```

**프레임워크가 해 주는 것과 개발자 몫**

| **항목**                 | **내용**                                                                                              |
| ------------------------ | ----------------------------------------------------------------------------------------------------- |
| **CSRF 방어**            | POST만 허용하고 `Origin`과 `Host`(또는 `X-Forwarded-Host`)를 비교해 다르면 거부. 프록시 뒤라면 `serverActions.allowedOrigins` 설정 |
| **액션 ID**              | 암호화된 비결정적 ID. 빌드 간에 주기적으로 재계산(새 배포 시 보통 바뀌며 최대 14일 캐시)되고, 쓰이지 않는 액션은 번들에서 제거(데드 코드 제거) |
| **클로저 변수 암호화**   | 인라인 액션이 캡처한 변수는 암호화되어 클라이언트를 왕복. 빌드마다 새 키라 해당 빌드에서만 호출 가능   |
| **인증·인가·검증**       | **개발자 책임.** 인자는 항상 조작 가능하며 숨김·disabled 필드 값도 믿을 수 없음                       |

> ⚠️ **export된 액션은 모두 엔드포인트**: 어디서도 import하지 않아도 `"use server"` 파일에서 export한 함수는 직접 POST로 호출될 수 있다. 데드 코드 제거는 위험을 줄일 뿐이므로 모든 액션이 스스로 인증을 확인해야 하고, 헬퍼 함수는 액션 파일에 export하지 않는다.

> 💡 면접에서 "서버 액션은 API 라우트보다 안전한가"라고 물으면, **CSRF 방어와 ID 난독화는 프레임워크가 해 주지만 인증·인가·검증은 개발자 책임이며 API 라우트와 동일하게 취급해야 한다**고 답하는 것이 정확하다. 클로저 암호화에도 의존하지 말고 민감값은 캡처하지 않는다.

<br>

### 5. 서버 액션 vs 라우트 핸들러 선택 기준

| **기준**                     | **서버 액션**                         | **라우트 핸들러(`route.ts`)**              |
| ---------------------------- | ------------------------------------- | ------------------------------------------ |
| **주 용도**                  | **UI에서 시작되는 변경** (폼·버튼)    | 외부 시스템·모바일 앱·웹훅용 **공개 API**  |
| **HTTP 메서드**              | POST 고정                             | GET·POST·PUT·DELETE 등 자유                |
| **즉시 재검증 후 화면 갱신** | 같은 응답에 포함 (3장)                | 수동 (`router.refresh()` 등)               |
| **점진적 향상**              | 지원 (JS 없이도 폼 동작)              | 별도 구현 필요                             |
| **응답 형식 제어**           | 직렬화 가능한 값만 반환               | 상태 코드·헤더·스트리밍 등 완전 제어       |
| **데이터 조회**              | 비권장 (직렬 디스패치)                | 적합 (GET, 캐시 가능)                      |

역할은 이렇게 나눈다. **조회는 서버 컴포넌트·라우트 핸들러가, 변경은 서버 액션이 담당한다.**

<br>

### 6. 정리 — 면접·실무 체크포인트

- 서버 액션은 `"use server"` 함수를 **액션 ID 기반 POST 엔드포인트**로 노출한 것이다. 액션 안에서 즉시 재검증하면 같은 응답에 새 화면이 실린다(호출별 예외는 unit05 참고).
- 결과 표시는 `useActionState`, 폼 자식의 제출 중 표시는 `useFormStatus`, 폼 밖 호출은 `useTransition`, 임시 값은 `useOptimistic`이다.
- 예상 에러는 **반환값**, 예상 밖 에러는 throw로 `error.tsx`에 맡기고, `redirect`는 try/catch 밖에서 마지막에 호출한다.
- 보안의 핵심은 **액션 내부에서 인증 → 검증 → 인가**를 매번 수행하는 것이다.
- 캐시 계층은 unit04, 재검증 호출 위치별 차이는 unit05, 직렬화 제약은 unit02를 참고할 것.
