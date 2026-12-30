## 동시성 렌더링

React 18의 **동시성 렌더링(Concurrent Rendering)**은 렌더 작업을 **중단·재개·폐기할 수 있게** 만들어, 급한 갱신(입력)이 느린 갱신(대량 목록)에 가로막히지 않도록 한다. 이 유닛은 그 기반이 되는 렌더·커밋 구조와, 그 위에 세워진 `transition`, `Suspense`, 스트리밍 SSR, `useSyncExternalStore`, React 19의 `use`를 다룬다.

<br>

### 1. 왜 동시성이 필요한가

React 17까지의 렌더는 **동기적이고 중단 불가**였다. 큰 트리를 렌더하는 동안 메인 스레드가 점유되어 입력·애니메이션이 멈췄다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/fe-react/unit08/sync-vs-concurrent.png" width="100%">

- 위쪽은 렌더가 끝날 때까지 입력이 막히는 모습, 아래쪽은 입력을 먼저 처리하고 느린 렌더는 양보하다가 새 입력이 오면 버리고 다시 시작하는 모습이다
- 동시성은 **기능이 아니라 내부 메커니즘**이다. 렌더를 작은 단위로 나눠 실행하고, 사이사이에 브라우저에게 제어권을 돌려준다
- `ReactDOM.render` 대신 **`createRoot`**를 써야 새 렌더러를 쓸 수 있고, 동시성은 `startTransition`·`Suspense` 같은 기능을 쓴 갱신에만 적용된다. 기능을 쓰지 않으면 17과 같은 동기 렌더로 동작한다(공식 18 블로그: opt-in)

> 💡 "동시성 = 멀티스레드"가 아니다. JS는 여전히 단일 스레드이며, React가 렌더 작업을 **협력적으로 양보(yield)**하는 스케줄링을 할 뿐이다. OS의 선점형 멀티태스킹이 아니라 **협력형 멀티태스킹**에 가깝다. 양보 지점에서 React가 스스로 제어권을 돌려주고, 외부에서 강제로 끊지 않는다.

<br>

### 2. 렌더 단계와 커밋 단계

React의 갱신은 두 단계로 나뉘고, 동시성 렌더링은 **첫 단계에서만** 일어난다.

| **단계** | **하는 일** | **중단 가능성** |
| --- | --- | --- |
| **렌더** | 컴포넌트 함수를 호출해 새 트리를 계산. DOM은 건드리지 않음 | 중단·재개·폐기될 수 있음 |
| **커밋** | 완성된 결과를 DOM에 반영 | 렌더가 **끝난 뒤에야** 시작. DOM 변경은 마지막에 몰아서 일어남 |

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/fe-react/unit08/render-commit-tree.png" width="100%">

- 컴포넌트 인스턴스마다 fiber가 최대 두 개 있다. 화면에 반영된 **current**와 작업 중인 **work-in-progress**이며 서로의 `alternate`다
- 렌더는 work-in-progress 쪽만 만들고 current와 DOM은 그대로 둔다. 그래서 중간에 버려도 화면에는 아무 흔적이 없다. React가 "렌더가 끝날 때까지 DOM 변경을 미룬다"는 점이 중단된 렌더 중에도 UI 일관성을 지켜 준다
- 렌더가 폐기되거나 반복될 수 있으므로 **렌더 단계는 순수**해야 한다(unit01). 렌더 중 외부 변수 변경·구독 등록이 있으면 버려진 렌더의 효과가 남는다
- 커밋 이후 `useLayoutEffect`와 `useEffect`가 언제 실행되는지는 unit05를 참고한다

<br>

### 3. transition — 긴급하지 않은 갱신 표시

**transition**은 "이 갱신은 급하지 않으니 더 급한 갱신이 오면 양보하고, 결과가 준비될 때까지 이전 화면을 유지해도 된다"고 React에 알리는 API다.

### 3-1. useTransition

```tsx
function Search() {
  const [query, setQuery] = useState("");
  const [filter, setFilter] = useState("");       // 목록용 검색어
  const [isPending, startTransition] = useTransition();
  const results = useMemo(() => filterHeavy(filter), [filter]);  // 무거운 계산은 렌더 중에

  function handleChange(e: React.ChangeEvent<HTMLInputElement>) {
    setQuery(e.target.value);                     // 긴급: 입력창은 즉시 반영
    startTransition(() => {
      setFilter(e.target.value);                  // 전환: 이 값의 렌더는 느려도 되고, 새 입력이 오면 다시 시작
    });
  }

  return (
    <>
      <input value={query} onChange={handleChange} />
      <ul style={{ opacity: isPending ? 0.5 : 1 }}>{results.map((r) => <li key={r.id}>{r.name}</li>)}</ul>
    </>
  );
}
```

- `startTransition` 안의 setter는 **전환 갱신**이다. 렌더가 백그라운드에서 진행되고, 다른 갱신이 끼어들면 React가 전환 렌더를 **처음부터 다시** 한다. 완료될 때까지 화면은 이전 결과를 유지한다
- React 19부터 `startTransition`에 **async 함수**를 넘길 수 있다(`useActionState`·`useOptimistic`과 함께 "Actions"). 단 `await` 뒤의 setter는 전환으로 표시되지 않으므로 한 번 더 `startTransition`으로 감싸야 한다

> ⚠️ transition으로 **텍스트 입력의 state**를 제어할 수 없다. 입력 갱신은 동기여야 하므로 위 예시처럼 입력용 state(긴급)와 목록용 state(전환)를 나눈다. `startTransition` 콜백은 즉시 실행되므로 무거운 계산을 그 안에 넣으면 입력이 막힌다. 렌더도 컴포넌트 사이에서만 끊기므로, 한 컴포넌트의 계산이 길면 여러 컴포넌트로 나눈다.

### 3-2. useDeferredValue

값 자체를 "지연된 버전"으로 받는다. 갱신 코드를 통제할 수 없을 때(부모에서 받은 props 등) 쓴다.

```tsx
function List({ query }: { query: string }) {
  const deferredQuery = useDeferredValue(query);  // query가 급히 바뀌어도 deferredQuery는 여유 있을 때 따라옴
  const items = useMemo(() => filterHeavy(deferredQuery), [deferredQuery]);
  return <ul>{items.map((i) => <li key={i.id}>{i.name}</li>)}</ul>;
}
```

| **항목** | **useTransition** | **useDeferredValue** |
| --- | --- | --- |
| **감싸는 대상** | 상태 **갱신 함수** 호출 | **값** (props 가능) |
| **필요 조건** | setter를 직접 호출할 수 있어야 함 | 값만 있으면 됨. 객체는 렌더 밖에서 만든 것이거나 원시값 |
| **진행 중 표시** | `isPending` | `value !== deferredValue` 비교 |
| **적합한 경우** | 탭 전환·필터처럼 갱신을 통제할 때 | 자식이 받은 props 지연, 검색 결과 표시 |

- 탭 전환 시 스피너 대신 이전 화면을 유지하려면 `startTransition` 안에서 탭 상태를 갱신한다. 새 탭이 Suspense로 대기해도 이전 탭이 계속 보인다
- 두 훅 모두 **고정 지연 시간이 없다**. 현재 렌더가 끝나면 React가 곧바로 백그라운드 렌더를 시작하고, 그 사이에 새 갱신이 오면 그 렌더를 버리고 다시 시작한다(react.dev `useDeferredValue`: "no fixed delay")

| **항목** | **transition·deferred** | **디바운스·스로틀** |
| --- | --- | --- |
| **지연 방식** | 고정 지연 없음. 렌더가 중단 가능 | 정해 둔 시간(예: 300ms)만큼 대기. 기기가 빨라도 그 시간은 기다리고, 대기 후의 렌더는 입력을 막음 |
| **진행 중 표시** | `isPending` 등을 제공 | 직접 구현해야 함 |
| **줄이는 것** | 렌더가 입력을 막는 시간 | 호출(요청) 횟수 |

> ⚠️ 두 훅은 **렌더 비용**을 다루는 도구이지 **요청 횟수**를 줄이지 않는다. 키 입력마다 API를 부르는 문제는 디바운스로 해결한다. 서버 상태 라이브러리(unit04)는 같은 검색어의 중복 요청만 줄인다.

<br>

### 4. Suspense — 준비되지 않은 UI의 선언적 대기

`<Suspense fallback={…}>`는 하위 트리가 **아직 렌더할 준비가 안 됐을 때**(코드 분할 로딩, 데이터 로딩) fallback을 대신 보여준다.

```tsx
const Chart = lazy(() => import("./Chart"));  // 코드 분할

function Dashboard() {
  return (
    <Suspense fallback={<Spinner />}>
      <Chart />            {/* 청크가 로딩되는 동안 Spinner 표시 */}
      <UserPanel />        {/* 같은 경계 안의 형제도 함께 대기 → 한꺼번에 나타남 */}
    </Suspense>
  );
}
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/fe-react/unit08/suspense-flow.png" width="100%">

- 경계를 **어디에 두느냐**가 UX를 결정한다. 큰 경계 하나는 "전부 준비될 때까지 대기", 작은 경계 여럿은 "준비된 부분부터 표시"다
- transition 중에 Suspense가 걸리면 이미 보이는 콘텐츠를 fallback으로 바꾸지 않고 **이전 화면을 유지**한다. 이미 보이는 영역을 가리는 불쾌한 스피너를 막는다(새로 나타나는 중첩 경계는 기다리지 않는다)

### 4-1. React 19의 use

`use`는 React 19에서 추가된 **API**다. 이름과 달리 훅이 아니어서 `use(promise)`와 `use(context)` 모두 `if`·`for` 안에서 호출할 수 있다(react.dev `use`: "Despite its name, `use` is not a Hook"). Promise가 pending이면 가장 가까운 Suspense까지 중단된다.

```tsx
function Comments({ commentsPromise }: { commentsPromise: Promise<Comment[]> }) {
  const comments = use(commentsPromise);  // pending이면 Suspense로 중단, 거부되면 가장 가까운 에러 경계로
  return <ul>{comments.map((c) => <li key={c.id}>{c.text}</li>)}</ul>;
}
```

- `use`는 내부에서 throw로 Suspense와 연동하므로 `try/catch`로 감쌀 수 없다. 거부 처리는 에러 경계(unit09)에서 한다

> ⚠️ 클라이언트 컴포넌트에서 `use(fetch(...))`처럼 **렌더마다 새 Promise를 만들면** 재렌더마다 fallback이 다시 뜬다. Promise는 서버 컴포넌트·부모·캐시에서 만든 **같은 인스턴스**를 넘겨야 한다. 클라이언트 데이터 페칭은 unit04의 서버 상태 라이브러리가 안전하다.

<br>

### 5. 스트리밍 SSR

전통적 SSR은 서버가 **모든 데이터를 준비한 뒤** HTML을 한 번에 보냈다. React 18의 **스트리밍 SSR**(`renderToPipeableStream`)은 Suspense 경계 단위로 HTML을 **나눠서 순차 전송**한다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/fe-react/unit08/streaming-ssr.png" width="100%">

- Next.js App Router 같은 프레임워크는 `loading.js`와 `<Suspense>`로 이 스트리밍을 기본 제공한다(Next.js 공식 문서: 스트리밍은 TTFB·FCP·TTI 개선에 기여)
- **선택적 하이드레이션(Selective Hydration)**: 스트리밍된 조각을 순서와 무관하게, 사용자가 **먼저 상호작용한 부분부터** 하이드레이션한다. 전체 JS 로딩을 기다리지 않는다
- Suspense 경계는 서버에서는 "스트리밍 청크의 단위", 클라이언트에서는 "하이드레이션의 단위"다
- React 19.2는 **부분 사전 렌더링(Partial Pre-rendering)**을 추가했다. 앱의 정적 부분을 미리 렌더해 CDN에서 제공하고, 동적 부분은 나중에 이어서(resume) 렌더한다. 또 서버가 공개하는 Suspense 경계를 잠시 모아 함께 보여 클라이언트 렌더와 동작을 맞춘다(react.dev 19.2 블로그)

> 💡 "SSR인데 왜 Suspense가 필요한가?"에는 "**느린 데이터를 기다리지 않고 셸을 먼저 보내고, 준비된 조각부터 스트리밍·하이드레이션하기 위한 경계**"라고 답한다. 목적은 TTFB와 TTI를 함께 줄이는 것이다.

<br>

### 6. 찢어짐(tearing)과 useSyncExternalStore

렌더가 중단·재개되는 사이에 **외부 스토어 값이 바뀌면**, 한 화면에 이전 값과 새 값이 섞이는 **찢어짐(tearing)**이 생긴다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/fe-react/unit08/tearing.png" width="100%">

- `useState`·Context 값은 React가 관리하므로 한 렌더 안에서 모든 컴포넌트가 같은 값을 읽는다(unit02 스냅샷). 외부 스토어(Redux·Zustand, 브라우저 API)는 React 밖의 **가변 값**이라, 컴포넌트마다 읽는 시점이 다르면 서로 다른 값을 읽게 된다
- `useSyncExternalStore(subscribe, getSnapshot)`는 스토어 갱신을 **동기**로 처리해 동시성 렌더에서도 일관된 읽기를 보장한다. transition 렌더라면 커밋 직전에 `getSnapshot`을 한 번 더 호출하고, 값이 달라졌으면 그 갱신을 **blocking으로 처음부터** 다시 렌더한다

**대가**: 스토어 값 변경은 transition으로 표시할 수 없다. 그래서 스토어 값에 따라 `use(promise)`나 `lazy` 컴포넌트를 렌더해 Suspense가 걸리면, 이미 보이던 콘텐츠가 fallback으로 바뀐다. 공식 문서도 이런 패턴을 권하지 않는다.

이때 `getSnapshot`은 스토어가 바뀌지 않았다면 같은 값(참조)을 반환해야 하며, 서버 렌더링에서는 초기값을 주는 세 번째 인자 `getServerSnapshot`도 필요하다.

> 💡 `useSyncExternalStore`는 앱 코드가 아니라 **라이브러리용**이다. React는 외부 상태와 연동하는 라이브러리에 이 훅을 권장한다(React 18 업그레이드 가이드). 앱에서는 이 훅으로 구독하는 라이브러리를 고르면 된다(unit04).

<br>

### 7. createRoot 마이그레이션

React 18에서 `ReactDOM.render`를 쓰면 경고와 함께 17 모드로 동작하고, React 19에서는 제거되어 쓸 수 없다. `createRoot`로 바꾸면 동시성 기능을 쓰지 않아도 아래가 달라진다.

```tsx
import { createRoot } from "react-dom/client";
createRoot(document.getElementById("root")!).render(<App />);   // SSR 앱은 hydrate 대신 hydrateRoot
```

- **자동 배칭**: `setTimeout`·Promise·네이티브 핸들러의 setState도 한 번의 리렌더로 묶인다. setState 직후 갱신된 DOM을 읽어야 하면 `flushSync`를 쓴다(unit01 참고)
- **Strict Mode 이펙트 재실행**: 개발 모드에서 첫 마운트 때 이펙트 setup·cleanup이 한 번 더 실행되어 cleanup 누락이 드러난다(unit05 참고)
- **하이드레이션 불일치**: 경고로 넘어가던 텍스트 불일치가 에러가 되고, 가장 가까운 Suspense까지 클라이언트 렌더로 되돌린다(fe-nextjs unit07 참고)

<br>

### 8. 면접·실무 체크포인트

| **질문** | **핵심 답변** |
| --- | --- |
| **동시성 렌더링이란?** | 렌더 단계를 중단·재개·폐기할 수 있는 스케줄링. 단일 스레드에서 협력적으로 양보해 긴급 갱신을 우선 처리 |
| **렌더 단계와 커밋 단계의 차이는?** | 렌더는 work-in-progress 트리를 계산하며 버려질 수 있고, 커밋은 렌더가 끝난 뒤 DOM에 반영. 그래서 렌더는 순수해야 함 |
| **transition과 디바운스의 차이는?** | transition은 렌더 우선순위를 낮추고 중단 가능, 고정 지연 없음. 디바운스는 고정 대기이며 요청 횟수 제한에 적합 |
| **Suspense의 동작 원리는?** | 하위가 "준비 안 됨"을 알리면 가장 가까운 경계까지 중단하고 fallback 표시, 준비되면 재렌더 |
| **스트리밍 SSR의 이점은?** | 셸을 먼저 보내고 Suspense 단위로 순차 전송, 선택적 하이드레이션으로 상호작용 부분부터 활성화 |
| **tearing은 왜 외부 스토어에서만?** | `useState`는 React가 한 렌더 안에서 값을 고정하지만 외부 스토어는 가변. `useSyncExternalStore`로 읽고, 그 대가로 해당 갱신은 transition이 될 수 없음 |
| **createRoot로 바꾸면 달라지는 것은?** | 자동 배칭, Strict Mode 이펙트 재실행, 하이드레이션 에러 승격. DOM을 바로 읽어야 하면 `flushSync` |

- 동시성 기능은 `createRoot` + **순수한 렌더**가 전제다. 렌더 중 부수효과가 있으면 어떤 최적화도 안전하지 않다
- Suspense 경계는 **UX 단위**로 배치한다 — "무엇이 함께 나타나야 하는가"를 기준으로
