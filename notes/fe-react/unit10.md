## 컴포넌트 설계

좋은 컴포넌트는 **재사용하기 쉽고, 변경에 강하며, 무엇을 하는지 이름만 봐도 드러난다**. 이 유닛은 React가 상속 대신 합성을 권하는 이유, 컴포넌트를 나누고 값의 소유자를 정하는 기준, 로직과 UI 구조를 재사용하는 패턴과 공용 컴포넌트의 props 설계를 다룬다.

<br>

### 1. 합성(Composition) vs 상속(Inheritance)

React 공식 문서(레거시 문서의 "합성 vs 상속")는 수천 개의 컴포넌트에서 쓰면서도 "컴포넌트 상속 계층을 만들 것을 권장할 만한 사례를 찾지 못했다"고 한다. 재사용의 단위는 **props와 children을 통한 합성**이다. props는 원시값뿐 아니라 React 엘리먼트나 함수도 받을 수 있어서, 상속 없이도 모양과 동작을 바꿀 수 있다.

| **항목**       | **상속** (`class Modal extends Dialog`)     | **합성** (`<Dialog><ModalBody/></Dialog>`) |
| -------------- | ------------------------------------------- | ------------------------------------------ |
| **재사용 방식** | 부모 클래스의 동작을 물려받고 오버라이드    | 작은 컴포넌트를 조립                       |
| **결합도**     | 부모 클래스의 내부 구현에 의존              | props라는 인터페이스에만 의존              |
| **변형 추가**  | 변형 축이 늘 때마다 서브클래스가 곱으로 늘어남 | 새 조합을 조립하면 됨                      |
| **훅 사용**    | 훅은 클래스 컴포넌트 안에서 호출할 수 없음  | 함수 컴포넌트와 커스텀 훅이 그대로 맞음    |

결합도가 낮다는 것은 컴포넌트 하나를 삭제하거나 바꿔도 props 계약을 지키는 한 다른 컴포넌트가 깨지지 않는다는 뜻이다. 컴포넌트를 설계할 때 이 기준으로 경계를 점검한다.

> 💡 변형을 추가할 때마다 서브클래스가 늘고 계층이 깊어지는 것이 상속의 비용이다. 흔히 "다이아몬드 문제"를 이유로 들지만, JavaScript의 `extends`는 상위 클래스를 하나만 받는 단일 상속이라 이 맥락의 근거가 아니다(MDN). 상속을 피하는 이유는 결합도, 변형 폭발, 그리고 훅이 함수 컴포넌트에서만 호출된다는 점(Rules of Hooks, unit02)이다.

### 1-1. children으로 구멍 뚫기

변형마다 props를 늘리면 조합이 폭발한다. 내용은 `children`(또는 슬롯 props)으로 받고 컴포넌트는 틀만 책임진다.

```tsx
// 안티패턴: 변형마다 props가 늘어남
<Card title="공지" showIcon iconType="warning"
      footerText="확인" footerAlign="right" />

// 개선: 내용은 호출자가 채움
<Card>
  <Card.Header><WarningIcon /> 공지</Card.Header>
  <Card.Body>내용</Card.Body>
  <Card.Footer align="right"><Button>확인</Button></Card.Footer>
</Card>
```

"WelcomeDialog는 Dialog의 특수한 경우"도 상속하지 않고, `Dialog`를 렌더하며 `title`과 `children`을 채우는 컴포넌트로 만든다.

`children`을 받는 컴포넌트는 리렌더 최적화에도 유리하다. 부모가 만든 children 엘리먼트는 그 부모가 리렌더되지 않는 한 같은 참조라서, 감싸는 컴포넌트의 state가 바뀌어도 React가 children 하위를 건너뛴다. 단, children을 만든 컴포넌트 자체가 리렌더되면 새 엘리먼트가 만들어져 이 이점은 사라진다(unit06 2-2절 참고).

<br>

### 2. 컴포넌트 분리 기준

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/fe-react/unit10/split-decision.png" width="100%">

분리 기준은 줄 수가 아니라 **책임**이다. 100줄이어도 한 가지 일만 하면 괜찮고, 20줄이어도 상태·이펙트·표시가 뒤섞이면 나눈다. 표현과 로직의 분리는 컴포넌트 두 개가 아니라 **컴포넌트 + 커스텀 훅**(4절)으로 하는 것이 일반적이다.

<br>

### 3. 제어 컴포넌트 vs 비제어 컴포넌트

**제어(Controlled)** 컴포넌트는 값을 **부모의 state**가 소유하고 props로 내려받는다. **비제어(Uncontrolled)** 컴포넌트는 값을 **DOM(또는 내부 state)**이 소유한다.

```tsx
// 제어: 값의 기준이 React state. 입력마다 setName → 리렌더
function Controlled() {
  const [name, setName] = useState("");
  return <input value={name}
                onChange={(e) => setName(e.target.value)} />;
}

// 비제어: 값의 기준이 DOM. 제출 시점에 읽음
<form onSubmit={(e) => {
  e.preventDefault();
  submit(new FormData(e.currentTarget));
}}>
  <input name="name" defaultValue="" />
</form>
```

| **항목**         | **제어**                                  | **비제어**                              |
| ---------------- | ----------------------------------------- | --------------------------------------- |
| **값의 소유자**  | 부모 state (`value` + `onChange`)         | DOM (`defaultValue`, ref, FormData)     |
| **검증·마스킹**  | 입력마다 `onChange`를 거치므로 값을 바꿔 되돌릴 수 있음 | 보통 제출·blur 때 DOM에서 읽어 검증. `onChange`로 읽을 수는 있어도 state로 값을 되돌리지는 못함 |
| **여러 입력 연동** | state 값으로 렌더 중에 계산하므로 쉬움 (예: 비밀번호 확인 일치 표시) | 값이 DOM에 흩어져 있어 이벤트·ref로 읽어야 해서 어려움 |
| **렌더 비용**    | 입력마다 state를 가진 컴포넌트가 리렌더   | 입력 중 리렌더 없음                     |
| **리셋**         | `setState`                                | `key` 변경 또는 ref로 DOM 직접 조작(`form.reset()` 등) |

정리하면 검증·마스킹·입력 연동이 필요한 폼이나 부모가 값을 알아야 할 때는 제어가 맞고, 단순 폼·파일 입력·성능이 민감한 큰 폼은 비제어가 맞다.

> ⚠️ `value`와 `defaultValue`를 한 입력에 함께 쓰면 둘 중 하나만 지정하라는 경고가 난다. `value={undefined}`로 시작했다가 나중에 문자열을 주면 "uncontrolled에서 controlled로 전환" 경고가 난다. 제어로 쓸 입력은 초기값을 `""`처럼 **항상 정의된 값**으로 준다.

### 3-1. 큰 폼이 입력마다 느려질 때

입력 필드가 많은 폼을 모두 제어 컴포넌트로 만들고 state를 최상위 `Form` 하나에 두면, 한 글자를 칠 때마다 `Form`과 그 아래 모든 필드가 리렌더된다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/fe-react/unit10/form-rerender-scope.png" width="100%">

**원인 파악**은 추측 대신 측정으로 한다. React DevTools Profiler로 입력 한 번을 녹화해 어떤 컴포넌트가 몇 번 렌더되는지, 왜 렌더됐는지 본다(unit01 6절, unit06 5절). 개선은 "리렌더가 일어나는 state를 필드 가까이 내리는" 방향이다.

| **방법**                          | **리렌더 범위**              | **대가**                              |
| --------------------------------- | ---------------------------- | ------------------------------------- |
| **필드가 자기 state를 소유**      | 입력 중인 필드 하나          | 제출 때 값을 모으는 코드가 필요       |
| **비제어 + `FormData`**           | 입력 중에는 없음             | 실시간 검증·마스킹이 어려움           |
| **폼 라이브러리(React Hook Form)** | 구독한 필드·컴포넌트만       | 라이브러리 API를 따라야 함            |

React Hook Form은 공식 사이트에서 폼 전체를 다시 렌더하지 않고 개별 입력의 변화를 구독할 수 있다고 설명한다. 다른 필드와 연동되는 필드만 제어로 두고 나머지는 비제어로 두는 혼합도 가능하다.

### 3-2. 재사용 컴포넌트는 제어·비제어를 모두 지원한다

`Select`, `Tabs` 같은 라이브러리성 컴포넌트는 `value`가 있으면 제어, 없으면 내부 state로 동작하게 만든다.

```tsx
function useControllableState<T>(
  value: T | undefined,
  defaultValue: T,
  onChange?: (v: T) => void,
) {
  const [internal, setInternal] = useState(defaultValue);
  const isControlled = value !== undefined;
  const current = isControlled ? value : internal;
  const set = (next: T) => {
    if (!isControlled) setInternal(next); // 비제어면 내부 갱신
    onChange?.(next);                     // 제어면 부모에게 요청만
  };
  return [current, set] as const;
}
```

<br>

### 4. 커스텀 훅 추출 기준

**커스텀 훅**은 `use`로 시작하는 함수로, 내부에서 다른 훅을 호출해 **상태 로직**을 재사용한다. UI가 아니라 **동작**을 재사용하며, 호출한 컴포넌트마다 **독립적인 상태**를 가진다.

### 4-1. 추출해야 하는 신호

같은 `useState`+`useEffect` 조합이 여러 컴포넌트에 반복되거나(`useWindowSize`), 이펙트의 의도가 코드에서 안 보이거나(`useChatRoom(roomId)`), 컴포넌트가 "무엇을 보여줄지"보다 "어떻게 얻을지"로 길어지거나, 소켓·스토리지·타이머 같은 외부 시스템 연동이 컴포넌트에 노출되면(`useLocalStorage`) 훅으로 뺀다.

온라인 상태 감지 같은 로직을 컴포넌트마다 복붙하는 것은 안티패턴이다.

```tsx
// 안티패턴: StatusBar, Header, ... 마다 같은 코드가 복붙됨
function StatusBar() {
  const [isOnline, setIsOnline] = useState(navigator.onLine);
  useEffect(() => {
    const on = () => setIsOnline(true);
    const off = () => setIsOnline(false);
    window.addEventListener("online", on);
    window.addEventListener("offline", off);
    return () => {
      window.removeEventListener("online", on);
      window.removeEventListener("offline", off);
    };
  }, []);
  return <span>{isOnline ? "온라인" : "오프라인"}</span>;
}
```

`useOnlineStatus`는 `useSyncExternalStore`로 online/offline 이벤트를 구독하고 `navigator.onLine`을 스냅샷으로 읽는다(unit08 5절 참고).

```tsx
// 개선: 동작은 훅으로, 컴포넌트는 표시만
function subscribe(cb: () => void) {
  window.addEventListener("online", cb);
  window.addEventListener("offline", cb);
  return () => {
    window.removeEventListener("online", cb);
    window.removeEventListener("offline", cb);
  };
}
function useOnlineStatus() {
  return useSyncExternalStore(
    subscribe,
    () => navigator.onLine, // 클라이언트 스냅샷
    () => true,             // 세 번째 인자: 서버 스냅샷
  );
}
function StatusBar() {
  const isOnline = useOnlineStatus();
  return <span>{isOnline ? "온라인" : "오프라인"}</span>;
}
```

서버에는 `navigator`가 없으므로 서버 렌더와 하이드레이션에는 세 번째 인자의 값이 쓰인다.

> ⚠️ **흔한 오해: "같은 훅을 쓰면 상태도 공유된다."** 훅이 공유하는 것은 **로직**이다. `useState`는 훅을 호출한 컴포넌트 인스턴스마다 따로 저장되므로(unit02 1절) 두 컴포넌트가 `useCounter()`를 써도 A에서 올린 카운트는 B에 영향이 없다. 상태를 공유하려면 상태를 끌어올리거나 Context·스토어를 쓴다(unit03, unit04).

### 4-2. 추출하지 말아야 하는 경우

| **경우**                              | **이유**                                                          |
| ------------------------------------- | ----------------------------------------------------------------- |
| **훅을 호출하지 않는 순수 계산**      | 일반 함수(`formatDate`)로 충분하고, `use` 접두사는 훅 규칙(unit02)만 끌어들임 |
| **`useMount` 같은 생명주기 래퍼**     | 이펙트의 "동기화" 의미(unit05)를 가리고 의존성 린트를 우회하게 만듦 |
| **한 곳에서만 쓰는데 미리 일반화**    | 추상적 이름(`useData`)보다 도메인 이름(`useCheckoutForm`)이 낫다  |

> 💡 커스텀 훅의 이름은 **"무엇을 하는가"**를 담아야 한다. `useData`보다 `useProductSearch(query)`가 낫다.
>
> 훅의 반환값이 하나나 둘이면 배열(`[value, setValue]`)로, 여러 개면 객체(`{ data, isPending, refetch }`)로 돌려주면 호출부가 필요한 것만 **이름으로** 꺼낼 수 있다. 배열은 순서로 구분하므로 개수가 늘수록 읽기 어렵다.

<br>

### 5. 컴파운드 컴포넌트

`Tabs`, `Tabs.Tab`, `Tabs.Panel`처럼 **관련 컴포넌트를 묶어 사용자가 구조를 조립**하게 하는 패턴이다. 부모가 상태를 소유하고, 자식은 Context로 읽는다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/fe-react/unit10/compound-context.png" width="100%">

```tsx
type TabsCtx = { active: string; setActive: (id: string) => void };
const TabsContext = createContext<TabsCtx | null>(null);

function useTabs() {
  const ctx = useContext(TabsContext);
  if (!ctx) throw new Error("Tabs.*는 <Tabs> 안에서만 쓸 수 있습니다");
  return ctx;
}

function Tabs({ value, defaultValue = "a", onChange, children }: TabsProps) {
  const [active, setActive] =
    useControllableState(value, defaultValue, onChange);
  return <TabsContext value={{ active, setActive }}>{children}</TabsContext>;
}

function Tab({ id, children }: TabProps) {
  const { active, setActive } = useTabs();
  const select = () => setActive(id);
  return <button aria-selected={active === id} onClick={select}>{children}</button>;
}
Tabs.Tab = Tab; // Tabs.Panel도 같은 방식
```

React 19에서는 `<TabsContext value={...}>`로 Provider를 쓴다(18 이하는 `<TabsContext.Provider>`). `value` 객체가 렌더마다 새로 만들어지는 비용은 unit04 3-2절을 참고한다.

**방어**: Context 기본값을 `null`로 두고 `useTabs`에서 `null`이면 에러를 던진다. 부모 없이 자식만 쓰는 실수를 개발 중 즉시 알 수 있다. 다만 `Tab`은 있는데 짝이 되는 `Panel`이 없는 식의 **조합 오류**는 이 검사로 잡히지 않으므로 개발 모드 경고나 문서로 보완한다.

| **항목**           | **props 하나로 받는 단일 컴포넌트**         | **컴파운드**                             |
| ------------------ | ------------------------------------------- | ---------------------------------------- |
| **구조 자유도**    | 낮음. 새 요구마다 props 추가                | 높음. 호출자가 구조를 조립               |
| **API 학습·구현**  | 단순. `<Tabs items={[...]} />` 하나         | 하위 컴포넌트와 Context 구현이 필요      |
| **잘못된 사용**    | 타입으로 막기 쉬움                          | 부모 밖 사용·조합 오류를 런타임에 방어   |
| **적합한 경우**    | 구조가 고정된 단순 위젯                     | 구조 변형이 잦은 디자인 시스템·공용 UI   |

<br>

### 6. 로직·UI 재사용 패턴 비교

| **패턴**             | **호출자에게 맡기는 것**                      | **고르는 상황**                                  |
| -------------------- | --------------------------------------------- | ------------------------------------------------ |
| **커스텀 훅**        | UI 전부 (로직만 받음)                         | 로직만 공유할 때. **기본 선택**                  |
| **렌더 props**       | 렌더링의 일부 (값은 컴포넌트가 줌)            | 컴포넌트가 데이터·위치를 정하고 항목 UI는 호출자가 정할 때 (가상 스크롤의 `renderItem`) |
| **HOC**              | 없음. `withAuth(Component)`처럼 감싸 로직+props·래퍼를 주입 | 감싸는 래퍼 구조가 컴포넌트 단위로 필요할 때 |
| **컴파운드**         | 구조 조립 (상태는 내부 Context)               | 관련 UI 묶음의 구조를 열어 줄 때 (5절)           |
| **헤드리스**         | 마크업·스타일 (동작·접근성만 받음)            | 디자인 시스템 (Radix, Headless UI 등)            |

React 공식 훅 FAQ는 렌더 props와 HOC가 대개 자식 하나만 렌더하므로 훅이 더 단순한 대안이라고 하면서도, "가상 스크롤러의 `renderItem` prop"이나 "자체 DOM 구조를 가진 시각적 컨테이너"처럼 **여전히 자리가 있는 경우**를 든다. 렌더 props는 훅 이전에 로직을 공유하던 방식이고, 로직만 공유하는 용도는 지금 훅이 대체한다. HOC도 같은 이유로 훅으로 대체되어 왔다. HOC는 여러 개를 겹치면 래퍼가 중첩되고(래퍼 지옥), 컴포넌트를 감싸 props를 주입하므로 props가 어디서 오는지 선언에서 보이지 않는다는 점도 흔히 단점으로 꼽힌다. 반면 훅은 컴포넌트 안에서 명시적으로 호출하므로 값의 출처가 코드에 그대로 드러난다. 그래서 대부분의 로직 공유는 훅으로 충분하고, 새 코드의 구조는 합성으로 표현한다. 렌더 props·HOC는 렌더링 위임(`renderItem`)이나 자체 DOM 구조를 가진 컨테이너처럼 여전히 쓰이는 경우가 있다.

<br>

### 7. 공용 컴포넌트의 props 설계

Button, Modal처럼 여러 곳에서 쓰는 컴포넌트는 props 하나가 곧 호환성 약속이라, 사용처가 늘수록 바꾸기 어렵다.

| **원칙**                       | **이유**                                                       |
| ------------------------------ | -------------------------------------------------------------- |
| **필수 props는 최소로, 나머지는 기본값** | 쓰는 쪽이 적게 적어도 동작하고, API 표면이 작을수록 유지 비용이 낮음 |
| **네이티브 props를 이어받아 전달** | `className`, `aria-*`, `disabled`를 props마다 만들지 않아도 됨 |
| **이름은 "무엇인가(앱 의미)"로. 핸들러는 `on` + 대문자** | `onClick`보다 `onSelect`·`onPlayMovie`. DOM 이벤트 이름이 아니라 앱 의미로 지으면 내부 트리거(클릭→단축키)를 바꿔도 호출자가 안 바뀜 (react.dev) |
| **boolean이 쌓이면 variant·children으로** | 불가능한 조합(`primary` + `ghost`)이 생기는 것을 막음   |
| **값의 소유자를 명확히**       | 제어는 `value`+`onChange`, 비제어는 `defaultValue`(3-2절)     |

```tsx
type ButtonProps = ComponentPropsWithoutRef<"button"> & {
  variant?: "primary" | "ghost"; // 기본값 "primary"
};

function Button({ variant = "primary", ...rest }: ButtonProps) {
  return <button data-variant={variant} {...rest} />;
}
```

`value`와 `defaultValue`를 함께 쓰는 실수(3절 경고)처럼 불가능한 props 조합은 판별 유니온 타입으로 컴파일 단계에서 막을 수 있다(lang-typescript unit03 참고). 다만 갈래가 늘어 타입이 코드보다 복잡해지면 컴포넌트를 나누는 편이 낫고, 컴파일 단계 검사라 JS 호출이나 `any`를 거치면 통과한다(lang-typescript unit07 참고).

<br>

### 8. 면접·실무 체크포인트

| **질문**                                  | **핵심 답변**                                                                                  |
| ----------------------------------------- | ---------------------------------------------------------------------------------------------- |
| **React는 왜 상속 대신 합성을 권하는가?** | props·children으로 조립하면 결합도가 낮고 변형 추가가 쉬움. 훅은 함수 컴포넌트에서만 호출됨       |
| **제어·비제어의 선택 기준은?**            | 값의 소유자가 state인지 DOM인지. 실시간 검증·연동이나 부모가 값을 알아야 하면 제어, 단순·성능 민감·파일 입력이면 비제어  |
| **큰 폼이 느릴 때는?**                    | Profiler로 렌더 범위를 측정하고, state를 필드 쪽으로 내리거나 비제어·폼 라이브러리로 구독 범위를 좁힘 |
| **커스텀 훅은 상태를 공유하는가?**        | 아니오. 로직만 공유하고 상태는 호출한 컴포넌트마다 독립. 공유는 Context·스토어                   |
| **컴파운드 컴포넌트를 어떻게 구현·방어하는가?** | 부모가 상태를 소유해 Context로 제공하고, 자식 훅이 `null`이면 에러를 던져 부모 밖 사용을 막음    |
| **훅·렌더 props·HOC는 어떻게 고르는가?**  | 로직 공유는 훅. 항목 UI를 위임하면 렌더 props, 감싸는 구조가 필요하면 HOC                        |

내부 DOM을 부모에게 노출해야 하면 `useImperativeHandle`(unit07), 상태 위치 결정은 unit03을 참고한다.
