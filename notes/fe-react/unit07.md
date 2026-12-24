## ref와 DOM 접근

React는 선언적으로 UI를 기술하지만, **포커스·스크롤·측정·서드파티 라이브러리 연동**처럼 DOM을 직접 만져야 하는 순간이 있다. 이 유닛은 `useRef`의 두 용도, 콜백 ref, 리스트 노드 관리, 갱신된 DOM을 읽는 타이밍, `forwardRef`(React 19에서는 불필요), 명령형 처리가 정당한 경우를 다룬다.

<br>

### 1. useRef의 두 가지 용도

`useRef(initial)`은 `{ current: initial }` 객체를 돌려주며, **컴포넌트가 살아 있는 동안 같은 참조를 유지**한다. `current`를 바꿔도 React는 알지 못하므로 **리렌더가 일어나지 않는다**.

| **항목**              | **useState**              | **useRef**                    |
| --------------------- | ------------------------- | ----------------------------- |
| **변경 시 리렌더**    | **있음**                  | **없음**                      |
| **값을 읽는 시점**    | 렌더의 스냅샷(unit02)     | 항상 최신 `current`           |
| **변경 방법**         | setter (다음 렌더에 반영) | `ref.current = x` (즉시 반영) |
| **렌더 중 읽기·쓰기** | 읽기 가능                 | **금지** (초기화 예외)        |
| **용도**              | 화면에 보이는 값          | 화면과 무관한 값, DOM 노드    |

렌더 중 접근을 금지하는 이유는 렌더가 순수해야 하기 때문이다. 값 ref를 렌더 중에 바꾸면 StrictMode(개발 중 컴포넌트 함수를 두 번 호출해 불순함을 찾는다)와 동시성 렌더링(렌더가 중단·재시도될 수 있다)에서 결과가 달라진다. 예외는 **결과가 항상 같고 최초 한 번만 실행되는 지연 초기화**(`if (ref.current === null) ref.current = new Player()`)다.

### 1-1. 용도 ① — 렌더와 무관한 값 보관

타이머 id, 이전 값, 스크롤 위치, 웹소켓 인스턴스처럼 **바뀌어도 화면을 다시 그릴 필요가 없는 값**은 ref에 둔다.

| **타이머 id를 …** | **결과**                                                              |
| ----------------- | --------------------------------------------------------------------- |
| **state로 두면**  | 불필요한 리렌더가 생기고, 스냅샷 때문에 `clearInterval` 대상이 낡을 수 있다 |
| **ref에 두면**    | 값이 바뀌어도 리렌더가 없고 `current`는 항상 최신이다                  |

아래는 **latest ref 패턴**으로, 이펙트를 재구성하지 않고 최신 콜백을 부른다(stale closure는 unit02 참고).

```tsx
const timerRef = useRef<number | null>(null); // state로 두면 불필요한 리렌더
function start() { timerRef.current = window.setInterval(tick, 1000); }

const onMessageRef = useRef(onMessage);
useEffect(() => { onMessageRef.current = onMessage; }); // 매 렌더 후 갱신

useEffect(() => {
  const socket = connect(roomId);
  socket.on("message", (m) => onMessageRef.current(m));
  return () => socket.close();
}, [roomId]); // onMessage가 바뀌어도 재연결하지 않음
```

### 1-2. 용도 ② — DOM 노드 참조

JSX의 `ref`에 ref 객체를 넘기면 커밋 때 `current`에 **실제 DOM 노드**가 들어온다.

```tsx
const inputRef = useRef<HTMLInputElement>(null);
useEffect(() => { inputRef.current?.focus(); }, []); // 마운트 후 포커스
return <input ref={inputRef} />;
```

> ⚠️ 렌더 도중(`return` 위의 본문)에는 `ref.current`를 읽거나 쓰지 않는다. 첫 렌더에서는 DOM이 아직 만들어지지 않아 DOM ref가 `null`이고, 업데이트 렌더에서는 DOM이 아직 갱신 전이라 이전 값을 읽게 된다. 값 ref를 렌더 중 바꾸면 StrictMode·동시성 렌더링에서 결과가 달라진다. ref는 **이벤트 핸들러나 이펙트 안**에서만 다룬다.

<br>

### 2. ref가 채워지는 시점

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/fe-react/unit07/ref-lifecycle.png" width="100%">

- **렌더 중 `null`인 것은 그 요소가 처음 마운트되는 렌더**다. 이미 붙어 있는 요소는 업데이트 렌더에 이전 노드가 남아 있지만 DOM이 아직 갱신 전이라, 읽으면 이전 화면의 값이다
- React는 커밋에서 바뀌는 ref를 먼저 `null`로 되돌리고, DOM을 반영한 직후 새 노드를 채운다
- 언마운트되면 DOM ref의 `current`는 `null`로 돌아간다
- 조건부 렌더링으로 요소가 사라졌다 나타나면 `current`도 `null` ↔ 노드로 바뀌므로 `ref.current?.focus()`처럼 옵셔널 체이닝이 안전하다

<br>

### 3. 콜백 ref — 노드가 붙고 떨어질 때 호출되는 함수

`ref`에는 객체 대신 **함수**를 넘길 수 있다. React가 노드를 연결할 때 그 노드를 인자로 호출한다.

| **항목**         | **객체 ref (`useRef`)**    | **콜백 ref**                                             |
| ---------------- | -------------------------- | -------------------------------------------------------- |
| **형태**         | `{ current }` — React가 대입 | 함수 — React가 노드를 넘겨 호출                        |
| **해제**         | `current = null`           | cleanup을 반환했으면 cleanup 호출, 아니면 `null`로 호출  |
| **더 맞는 경우** | 노드 하나를 이벤트·이펙트에서 읽음 | 노드가 **나타나는 순간**에 동작, 여러 노드 수집, 옵저버 연결·해제 |

객체 ref + `useEffect(..., [])`는 마운트 시점에 한 번만 읽는다. 요소가 조건부 렌더링으로 **나중에 나타나면** 이펙트가 다시 돌지 않아 놓친다. 콜백 ref는 노드가 붙는 순간마다 호출되므로 이 경우에 맞다.

### 3-1. React 19의 cleanup 반환

React 19부터 콜백 ref가 **cleanup 함수를 반환**할 수 있고, 반환하면 해제 때 `null` 호출 대신 cleanup이 호출된다. `null`로는 무엇을 해제할지 알 수 없어 옵저버를 따로 보관해야 했지만, cleanup은 연결 때 만든 것을 클로저로 그대로 해제한다.

```tsx
const measure = useCallback((node: HTMLDivElement) => {
  const ro = new ResizeObserver(([e]) => setWidth(e.contentRect.width));
  ro.observe(node);
  return () => ro.disconnect(); // 노드가 해제될 때 호출 (React 19)
}, []);

return <div ref={measure} />;
```

`IntersectionObserver`도 같은 모양이다(`observe(node)` / `return () => io.disconnect()`). React 19 블로그는 언마운트 때 ref를 `null`로 호출하는 방식을 이후 버전에서 deprecate하겠다고 예고했다.

### 3-2. 인라인 함수는 매 렌더 재호출된다

`ref={(node) => ...}`는 렌더마다 **새 함수**다. ref 함수가 이전과 다르면 React는 이전 함수를 해제하고 새 함수를 노드로 다시 호출한다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/fe-react/unit07/callback-ref-inline.png" width="100%">

②에서 cleanup을 반환했다면 `null` 호출 대신 cleanup이 불린다. 어느 쪽이든 리렌더마다 옵저버를 끊고 다시 만드는 낭비가 생긴다. 해결은 **함수 참조를 고정**하는 것이다: 위 예시처럼 `useCallback(..., [])`로 감싸거나 컴포넌트 밖에 정의한다.

<br>

### 4. 리스트의 DOM 노드 관리

"특정 아이템으로 스크롤"하려면 아이템마다 노드가 필요하다. 하지만 `items.map(() => useRef(null))`은 불가능하다. 훅은 최상위에서 호출해야 하고 호출 순서가 렌더마다 같아야 하기 때문이다(unit02 참고). 대신 **콜백 ref로 노드를 직접 모은다**.

```tsx
const nodes = useRef(new Map<string, HTMLLIElement>());

function scrollTo(id: string) {
  nodes.current.get(id)?.scrollIntoView({ behavior: "smooth" });
}

<li key={cat.id} ref={(node) => {
  if (node) nodes.current.set(cat.id, node);
  else nodes.current.delete(cat.id); // 해제 때 정리
}}>{cat.name}</li>
```

| **저장 방식**      | **키**    | **순서 변경·삭제 시**                                           |
| ------------------ | --------- | --------------------------------------------------------------- |
| **배열 `refs[i]`** | 화면 위치 | 같은 인덱스가 다른 아이템을 가리키고, 길이가 줄지 않아 빈칸이 남음 |
| **Map(id → 노드)** | 아이템 id | 노드가 id에 묶여 있어 순서가 바뀌어도 대응이 유지됨             |

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/fe-react/unit07/ref-map-cleanup.png" width="100%">

정리는 **해제 호출에서** 한다(`null` 분기 또는 cleanup). 빼먹으면 화면에서 사라진 노드를 Map이 계속 쥐고 있어 메모리가 회수되지 않고, 읽는 쪽은 이미 없는 아이템을 있는 것으로 착각한다.

<br>

### 5. 갱신된 DOM 읽기 — setState 직후의 함정

`setState`는 값을 바로 바꾸지 않고 갱신을 **예약**한다(unit01 참고). 그래서 같은 핸들러에서 ref로 DOM을 읽으면 이전 상태다.

```
count = 0, <p> 텍스트: "0"
setCount(1)              → 예약만 됨      (<p> 텍스트: "0")
ref.current.textContent  → "0"            ← 이전 상태의 값
핸들러 종료 → 렌더·커밋                    (<p> 텍스트: "1")
```

갱신된 DOM은 커밋 이후에 읽는다. 요소 크기·위치 측정(`getBoundingClientRect()`)은 ref로 노드를 잡고, 페인트 전에 보정해야 하면 `useLayoutEffect`에서 한다(`useEffect`와의 실행 타이밍 차이는 unit05 참고). 같은 핸들러 안에서 바로 읽어야 하면 `flushSync`로 동기 렌더를 강제할 수 있지만, 성능이 떨어지고 Suspense fallback이 다시 보일 수 있다.

```tsx
flushSync(() => setTodos([...todos, { text }])); // DOM까지 동기 반영
listRef.current?.lastChild?.scrollIntoView();    // 새 항목이 이미 있음
```

> ⚠️ 공식 문서는 `flushSync`를 **마지막 수단**으로 둔다. 렌더 중이나 이펙트·생명주기 안에서 호출하면 동작하지 않고 경고만 남는다. 대부분은 상태가 바뀐 뒤 실행되는 이펙트(`useEffect(..., [todos.length])`)에서 스크롤해 피할 수 있다.

<br>

### 6. 부모가 자식의 DOM에 접근하기 — forwardRef와 React 19

React 18까지 함수 컴포넌트에 넘긴 `ref`는 props에 담기지 않았다. 자식이 내부 DOM에 ref를 **넘겨주도록(forward)** `forwardRef`로 감싸야 했다. React 19부터는 `ref`가 일반 prop이다.

```tsx
// React 18 이하: forwardRef((props, ref) => <input ref={ref} />)
// React 19: ref를 props에서 바로 받는다
function TextField({ ref, ...props }: Props & { ref?: React.Ref<HTMLInputElement> }) {
  return <input ref={ref} {...props} />;
}
```

| **항목**                | **React 18 이하**            | **React 19**               |
| ----------------------- | ---------------------------- | -------------------------- |
| **함수 컴포넌트의 ref** | props에 없음 → `forwardRef`  | **일반 prop**              |
| **콜백 ref 해제**       | `null`로 호출                | cleanup 반환 가능 (3-1)    |

> 💡 React 19에서도 `forwardRef`는 동작한다. 다만 공식 블로그는 코드모드를 제공하고 이후 버전에서 `forwardRef`를 deprecate·제거하겠다고 밝혔다. 새 코드는 `ref` prop으로 쓰고, 18을 함께 지원하는 라이브러리는 `forwardRef`를 유지한다.

<br>

### 7. useImperativeHandle — 노출할 것만 노출하기

부모에게 DOM 노드 전체를 넘기면 부모가 자식의 내부 구조에 의존한다. `useImperativeHandle`은 ref로 **제한된 명령형 API만** 노출한다.

```tsx
type PlayerHandle = { play: () => void; pause: () => void };

function VideoPlayer({ ref, src }: { ref?: React.Ref<PlayerHandle>; src: string }) {
  const videoRef = useRef<HTMLVideoElement>(null);
  useImperativeHandle(ref, () => ({
    play: () => videoRef.current?.play(),
    pause: () => videoRef.current?.pause(),
  }), []);
  return <video ref={videoRef} src={src} />;
}
```

부모는 `playerRef.current.play()`만 호출할 수 있고 내부 `<video>`에는 접근하지 못한다. 캡슐화가 유지되어 부모는 자식 내부 DOM 구조를 신경 쓰지 않는다. 반대로 자주 쓰면 명령이 props 대신 ref를 통해 오가므로 데이터 흐름이 불투명해진다. 그래서 props로 표현할 수 없는 명령(포커스·재생·스크롤)에 한정해 쓴다.

<br>

### 8. 명령형 처리가 정당한 경우

기본은 **선언적**이다. 상태로 표현할 수 있는 것은 state·props로 하고, **일회성 동작이나 React 바깥 API**만 ref로 처리한다.

| **작업**                           | **선언적으로 가능한가?** | **판단**                                  |
| ---------------------------------- | ------------------------ | ----------------------------------------- |
| **포커스 이동, 텍스트 선택**       | 불가 (일회성)            | ref + `focus()` / `select()`              |
| **스크롤 이동·복원**               | 불가                     | ref + `scrollIntoView()` / `scrollTop`    |
| **크기·위치 측정**                 | 불가                     | ref + `getBoundingClientRect()`           |
| **미디어 재생·정지**               | 불가                     | ref + `play()` / `pause()`                |
| **차트·지도 등 서드파티 위젯**     | 불가 (자체 DOM 관리)     | ref로 컨테이너 전달, 이펙트로 초기화·정리 |
| **클래스 토글, 텍스트, 표시·숨김** | **가능**                 | state·props로 처리                        |

```tsx
// 안티패턴: React가 관리하는 DOM을 ref로 직접 수정 → React의 변경과 충돌해 화면이 상태와 어긋나거나 크래시가 날 수 있음
<div ref={ref} onClick={() => ref.current!.classList.toggle("on")} />

// 개선: 화면에 보이는 것은 상태로 표현
<div className={on ? "on" : ""} onClick={() => setOn((v) => !v)} />
```

> ⚠️ React가 렌더하는 노드의 **자식을 ref로 추가·삭제**하면 재조정(unit01)과 충돌해 화면이 어긋나거나 크래시가 날 수 있다. React가 갱신할 이유가 없는 부분(예: JSX에서 항상 비어 있는 컨테이너)에만 직접 DOM을 붙인다.

### 8-1. 서드파티 위젯 연동 패턴

```tsx
function Chart({ data }: { data: number[] }) {
  const containerRef = useRef<HTMLDivElement>(null);
  const chartRef = useRef<ChartInstance | null>(null);

  useEffect(() => {
    chartRef.current = createChart(containerRef.current!); // ① 생성
    return () => { chartRef.current?.destroy(); };         // ③ 해제
  }, []);

  useEffect(() => { chartRef.current?.setData(data); }, [data]); // ② 동기화

  return <div ref={containerRef} />; // 자식을 React가 렌더하지 않음
}
```

**생성·해제**와 **데이터 동기화**를 별도 이펙트로 나누면 data가 바뀌어도 위젯이 재생성되지 않는다(unit05의 동기화 관점). 위젯 인스턴스는 화면에 직접 보이는 값이 아니므로 state가 아닌 ref에 둔다.

<br>

### 9. 면접·실무 체크포인트

| **질문**                                     | **핵심 답변**                                                                                      |
| -------------------------------------------- | -------------------------------------------------------------------------------------------------- |
| **useRef와 useState의 차이는?**              | ref는 바꿔도 리렌더가 없고 항상 최신값. 화면에 보이는 값은 state, 무관한 값·DOM은 ref               |
| **콜백 ref는 객체 ref와 무엇이 다른가?**     | 함수를 넘겨 노드 연결·해제 시점에 호출됨. 늦게 나타나는 요소, 여러 노드 수집, 옵저버 연결·해제에 적합 |
| **인라인 콜백 ref의 문제와 해결은?**         | 렌더마다 새 함수라 해제 → 재연결이 반복됨. `useCallback`이나 바깥 정의로 참조를 고정                |
| **리스트 아이템 ref는 어떻게 관리하나?**     | 반복문 안 `useRef`는 훅 규칙 위반. 콜백 ref로 Map(id → 노드)에 모으고 해제 때 delete                |
| **setState 직후 DOM을 읽으면?**              | 갱신은 예약만 된 상태라 이전 값. 이펙트에서 읽거나, 불가피하면 `flushSync`                          |
| **측정 보정에 useLayoutEffect를 쓰는 이유?** | 페인트 전에 보정해 깜빡임을 막음. 대신 페인트를 막으므로 측정·보정에만 사용                         |
| **forwardRef는 React 19에서?**               | ref가 일반 prop이 되어 불필요. 제거는 예고만 된 상태                                               |
| **ref로 DOM을 직접 바꿔도 되는가?**          | 포커스·스크롤·측정·외부 위젯만. 상태로 표현 가능한 것은 state로                                    |

**흔한 오해**

- "`ref.current`를 바꾸면 리렌더된다" → React는 모르므로 리렌더되지 않는다. 화면에 보일 값은 state
- "React 19에서 `forwardRef`가 제거됐다" → 동작하며, 이후 버전에서 deprecate·제거할 예정이라고 예고됐다
- "렌더 중에 ref는 항상 `null`이다" → 요소가 처음 마운트되는 렌더에서만 `null`이고, 이미 붙어 있는 요소는 업데이트 렌더에 이전 노드가 남아 있다
