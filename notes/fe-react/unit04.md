## 상태 관리 전략

unit03이 "상태를 어디에 둘 것인가"였다면, 이 유닛은 **트리 전체에 걸친 상태를 어떤 도구로 관리할 것인가**를 다룬다. 상태 종류별 도구, Context의 리렌더 특성과 한계, 서버·URL·폼 상태의 분리, 외부 스토어와 reducer, 불변 업데이트를 정리한다.

<br>

### 1. 왜 전역 상태 관리가 필요한가

상태 끌어올리기(unit03)를 반복하면 중간 컴포넌트가 쓰지도 않는 props를 전달만 하는 **props drilling**이 생긴다. 테마·로그인 사용자·언어처럼 트리 곳곳에서 읽는 값은 최상단에서 props로 흘리기가 비현실적이다. 그래서 도구를 고르기 전에 상태가 **어떤 종류인지** 먼저 분류한다.

| **종류 (예시)**                      | **특징**                                      | **적합한 도구**                        |
| ------------------------------------ | --------------------------------------------- | -------------------------------------- |
| **지역 UI 상태** (입력값, 모달, 탭)  | 한두 컴포넌트만 사용                          | `useState`, `useReducer`               |
| **전역 UI 상태** (테마, 언어)        | 자주 안 바뀌고 트리 곳곳에서 읽음             | Context                                |
| **클라이언트 도메인 상태** (장바구니, 다단계 폼) | 자주 바뀌고 갱신 로직이 복잡함    | 외부 스토어(Zustand·Redux·Jotai 등)    |
| **서버 상태** (사용자 목록, 상품 상세) | 원본이 서버, 비동기, 캐시·재검증 필요       | TanStack Query·SWR 등                  |
| **URL 상태** (검색어, 페이지 번호)   | 새로고침·공유·뒤로가기에 살아남아야 함        | 라우터의 쿼리스트링                    |

위 분류를 위에서 아래로 따라가면 도구가 정해진다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/fe-react/unit04/tool-choice.png" width="100%">

> 💡 "상태 관리 라이브러리 뭐 써봤어요?"라는 질문의 의도는 도구 이름이 아니라 **상태를 종류별로 분류하고 각기 다른 도구를 배정할 수 있는가**다.

<br>

### 2. Context의 동작 원리

**Context**는 상위에서 값을 제공(Provider)하면 깊이와 상관없이 하위에서 `useContext`로 읽게 하는 **의존성 주입 통로**다.

```tsx
const ThemeContext = createContext<"light" | "dark">("light");

// App: <ThemeContext value={theme}><Layout /></ThemeContext>

function ThemedButton() {
  const theme = useContext(ThemeContext); // 중간 컴포넌트를 거치지 않음
  return <button className={theme}>버튼</button>;
}
```

- Provider의 `value`가 `Object.is`로 이전과 다르면 그 Context를 **구독하는 모든 하위 컴포넌트**가 리렌더된다
- 소비자가 `React.memo`로 감싸져 있어도 새 context 값을 받는 것은 막히지 않는다
- React 19부터 `<Context.Provider>` 대신 `<Context value>`를 직접 쓰고, `use(Ctx)`로도 읽을 수 있다(조건부 호출 허용)

<br>

### 3. Context의 리렌더 전파 한계

### 3-1. 값의 일부만 써도 전체가 리렌더된다

`useContext`는 **선택적 구독(selector)**이 없다. `{ user, theme, cart }`를 한 Context에 넣으면 `cart`만 바뀌어도 `theme`만 쓰는 컴포넌트까지 리렌더된다. 아래 그림에서 ①의 빨간 상자가 낭비되는 리렌더이고, ②는 4절의 스토어가 이를 어떻게 피하는지 보여 준다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/fe-react/unit04/context-vs-selector.png" width="100%">

### 3-2. value 객체가 렌더마다 새로 만들어진다

Provider를 가진 컴포넌트가 리렌더되면 `value={{ ... }}`는 매번 새 객체이므로 모든 소비자가 리렌더된다. 객체와 함수의 **참조를 고정**하거나 변경 빈도별로 Context를 나눈다.

```tsx
// 안티패턴: <AuthContext value={{ user, login, logout }}>
// → 리렌더마다 새 객체라 모든 소비자 리렌더

// 개선 ①: 함수는 useCallback, 객체는 useMemo로 참조 고정
const login = useCallback((u: User) => setUser(u), []);
const logout = useCallback(() => setUser(null), []);
const value = useMemo(
  () => ({ user, login, logout }),
  [user, login, logout],
);
<AuthContext value={value}>

// 개선 ②: 자주 바뀌는 값과 안 바뀌는 값을 분리
const actions = useMemo(() => ({ login, logout }), [login, logout]);
<UserContext value={user}>
  <AuthActionsContext value={actions}>
    {/* actions 참조가 고정 → user가 바뀌어도 이 Context 때문에는 리렌더 안 됨 */}
```

`useMemo`가 `login`·`logout`의 참조까지 같아야 효과가 있으므로 둘 다 `useCallback`으로 고정한다. 소비자가 Context 때문에 리렌더되지 않을 뿐, 부모 리렌더로 인한 일반 리렌더(unit01 참고)는 별개다.

### 3-3. Context가 적합한 경우와 아닌 경우

| **기준**                  | **Context 적합**                    | **Context 부적합**                         |
| ------------------------- | ----------------------------------- | ------------------------------------------ |
| **변경 빈도**             | 드묾(테마, 로케일, 로그인 사용자)   | 잦음(입력값, 마우스 위치, 실시간 데이터)   |
| **소비자 수 × 변경 빈도** | 작음                                | 큼 → 리렌더 폭풍                           |
| **부분 구독 필요**        | 불필요                              | 필요(대형 객체 중 일부 필드만 사용)        |
| **본질**                  | **의존성 주입** (값을 아래로 전달)  | **상태 저장소** (자주 갱신되는 데이터)     |

> ⚠️ Context는 "전역 상태 관리 도구"가 아니라 **값 전달 통로**다. 자주 바뀌는 상태를 Context에 넣고 `memo`로 막으려 하면 코드는 복잡해지고 효과는 제한적이다. 이때가 외부 스토어를 고려할 신호다.

<br>

### 4. 외부 스토어와 선택적 구독

Zustand·Redux·Jotai 같은 **외부 스토어**는 상태를 React 트리 밖에 두고, 각 컴포넌트가 **필요한 조각만 선택(selector)**해 구독한다. 선택한 값이 바뀔 때만 그 컴포넌트가 리렌더된다.

```tsx
// cart.count만 구독 → user가 바뀌어도 CartBadge는 리렌더되지 않음
const useStore = create<Store>((set) => ({
  user: null,
  cart: { items: [], count: 0 },
  addItem: (item) =>
    set((s) => ({
      cart: {
        items: [...s.cart.items, item],
        count: s.cart.count + 1,
      },
    })),
}));

function CartBadge() {
  const count = useStore((s) => s.cart.count);
  return <span>{count}</span>;
}
```

React가 외부 스토어 구독용으로 제공하는 **`useSyncExternalStore(subscribe, getSnapshot)`**가 이 연결의 기본 도구다. Zustand 같은 라이브러리는 내부적으로 이 훅을 사용해, 동시성 렌더링 중에도 찢어짐(tearing, unit08) 없이 외부 값을 읽는다. 직접 스토어를 만들 때도 이 훅으로 연결한다.

- `getSnapshot`은 스토어가 안 바뀌는 동안 캐시한 **같은 불변 값**을 돌려줘야 하고, `Object.is`로 달라졌을 때만 리렌더된다. 전환(transition) 도중 스토어가 바뀔 때의 동작은 unit08 참고

| **항목**         | **Context**                  | **외부 스토어**                      |
| ---------------- | ---------------------------- | ------------------------------------ |
| **구독 단위**    | Context 전체                 | selector로 고른 조각                 |
| **리렌더 범위**  | 모든 소비자                  | 선택값이 바뀐 소비자만               |
| **트리 밖 접근** | 불가(컴포넌트 안에서만)      | 가능(이벤트 핸들러·유틸 함수에서도)  |
| **추가 의존성**  | 없음                         | 있음                                 |
| **DevTools·미들웨어** | 없음                    | 대부분 지원(로깅, 영속화, 타임트래블) |

<br>

### 5. 서버 상태와 클라이언트 상태의 분리

**서버 상태**는 원본이 서버에 있는 데이터의 **로컬 캐시**다. 클라이언트 상태와는 성격이 근본적으로 다르다.

| **항목**     | **클라이언트 상태**        | **서버 상태**                                   |
| ------------ | -------------------------- | ----------------------------------------------- |
| **소유자**   | 클라이언트                 | 서버 (클라이언트는 사본을 가짐)                 |
| **동기·비동기** | 동기                    | 비동기 (로딩·에러·재시도 필요)                  |
| **최신성**   | 항상 최신                  | 시간이 지나면 낡음(stale)                       |
| **공유**     | 이 브라우저 탭만           | 다른 사용자·탭이 바꿀 수 있음                   |

그래서 캐시, 중복 요청 제거, 재검증, 낙관적 업데이트까지 필요하다. `useState` + `useEffect`로 직접 만들면 이것들이 빠진다.

```tsx
// 안티패턴: 캐시·재검증·에러 처리가 모두 빠져 있음
const [users, setUsers] = useState<User[]>([]);
useEffect(() => {
  let cancelled = false;
  fetch("/api/users").then((r) => r.json())
    .then((d) => { if (!cancelled) setUsers(d); });
  return () => { cancelled = true; };
}, []);
```

```tsx
// 개선: 서버 상태 라이브러리에 위임 (TanStack Query)
function UserList() {
  const { data: users, isPending, error } = useQuery({
    queryKey: ["users"],
    queryFn: () =>
      fetch("/api/users").then((r) => r.json() as Promise<User[]>),
    staleTime: 60_000, // 1분 동안은 캐시를 신선한 것으로 간주
  });
  if (isPending) return <Spinner />;
  if (error) return <ErrorView error={error} />;
  return <ul>{users.map((u) => <li key={u.id}>{u.name}</li>)}</ul>;
}
```

서버 상태를 전역 스토어에 복사하면 캐시 무효화·재검증 로직을 직접 구현해야 하고, 그 코드가 스토어의 대부분을 차지한다. 서버 상태를 분리하고 나면 남는 클라이언트 전역 상태는 생각보다 적어 Context나 작은 스토어로 충분한 경우가 많다.

> 💡 "Redux 없이도 되나요?"에는 "서버 상태를 라이브러리로 빼고 남는 클라이언트 전역 상태가 얼마인지"로 답한다. 테마·인증 정도면 Context로 충분하고, 복잡한 도메인 상태가 남으면 스토어를 도입한다.

<br>

### 6. URL 상태와 폼 상태

**URL 상태**(검색어, 필터, 정렬, 페이지 번호)는 새로고침하거나 링크를 공유해도, 뒤로가기를 눌러도 같아야 한다. 이 값은 `useState`가 아니라 **URL을 유일한 출처(single source of truth)**로 둔다. `useState`로 복제하면 URL이 state를 모르는 경로로 바뀔 때 둘이 어긋난다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/fe-react/unit04/url-single-source.png" width="100%">

뒤로가기는 URL만 바꾸고 우리가 만든 `setState`를 호출하지 않는다. ①에서는 그 틈에 state가 낡은 3으로 남고, ②는 state가 없으니 어긋날 곳이 없다.

```tsx
// 읽기: state에 복사하지 않고 렌더 중에 URL에서 파생
const { search } = useLocation(); // 라우터가 제공하는 현재 주소
const page = Number(new URLSearchParams(search).get("page") ?? 1);

// 쓰기: setState가 아니라 주소를 바꾸는 이동으로 한다
navigate(`?page=${page + 1}`);
```

**폼 상태**는 입력 중인 값이라 성격이 다르다. 입력 중 값은 폼 컴포넌트의 지역 상태로 두고, 키 입력마다 전역 스토어나 Context에 올리지 않는다(소비자 전체가 리렌더된다). 제출된 검색 조건처럼 **공유·복원이 필요한 확정값**만 URL에 반영한다. 여러 화면에 걸친 다단계 폼의 중간 결과만 도메인 상태로 스토어에 둔다. 제어·비제어 컴포넌트의 선택은 unit10 참고.

<br>

### 7. reducer와 불변 업데이트

### 7-1. useState와 useReducer, 그리고 Redux

연관된 값이 **함께** 바뀌거나 다음 상태가 "어떤 일이 일어났는가"에 따라 정해지면 `useReducer`가 맞다.

| **기준**            | **useState**                    | **useReducer**                                  |
| ------------------- | ------------------------------- | ----------------------------------------------- |
| **상태 모양**       | 독립된 값 하나씩                | 서로 연관된 값(`status`, `data`, `error` 등)    |
| **갱신 로직 위치**  | 이벤트 핸들러마다 흩어짐        | reducer 한 곳에 모임                            |
| **테스트**          | 컴포넌트를 렌더해야 함          | `reducer(state, action)`만 호출해 검증          |

reducer는 `(state, action) => 새 state` 형태의 함수이고 기존 state를 직접 바꾸지 않는다. 입력과 출력만 있어 렌더 없이 단위 테스트할 수 있고, 액션을 순서대로 기록하면 상태가 어떻게 변했는지 재현하기 쉽다. **Redux도 같은 reducer·action 모델**이다. 차이는 상태가 어디에 있느냐다.

| **항목**       | **useReducer**                        | **Redux**                                  |
| -------------- | ------------------------------------- | ------------------------------------------ |
| **상태 위치**  | 컴포넌트 안(소유자 아래로 전달)       | 트리 밖의 단일 스토어                      |
| **읽는 법**    | props나 Context로 내려줘야 함         | 어느 컴포넌트에서나 selector로 구독        |

### 7-2. 직접 수정하면 안 되는 이유

React는 state가 바뀌었는지 **참조를 `Object.is`로 비교**해 판단한다. 같은 값이면 컴포넌트와 자식의 리렌더를 건너뛴다. Context의 `value`, `useSyncExternalStore`의 `getSnapshot`도 같은 방식으로 비교한다. 객체를 직접 수정하면 참조가 그대로라 "바뀌지 않음"으로 판단한다.

```tsx
// 직접 수정: 참조가 같아 Object.is가 동일하다고 보고 리렌더를 건너뜀
cart.items.push(item);
setCart(cart);

// 바뀐 경로만 새 참조로 교체
setCart({ ...cart, items: [...cart.items, item] });
```

### 7-3. 중첩이 깊을 때: Immer

중첩 객체는 경로의 모든 층을 복사해야 해서 번거롭다. **Immer**는 `produce(state, draft => ...)`에서 **draft**를 직접 수정하는 것처럼 쓰면, 바뀐 부분을 추적해 불변 방식의 새 객체를 만들어 준다. Redux Toolkit의 `createSlice`가 내부에서 Immer를 쓴다.

```ts
// 손으로: 경로의 모든 층을 복사
const next = {
  ...s,
  cart: { ...s.cart, items: [...s.cart.items, item] },
};
// Immer: draft를 "수정"하면 새 객체를 만들어 줌
const next2 = produce(s, (d) => { d.cart.items.push(item); });
```

- 비용: Proxy로 변경을 추적하므로 최악의 경우 직접 쓴 reducer보다 대략 2~3배 느리지만, Immer 문서는 실제로는 무시할 만하다고 본다
- 규칙: 한 reducer 안에서 draft를 **수정하거나, 새 값을 반환하거나 둘 중 하나**만 한다(둘 다 하면 안 됨)

### 7-4. 이전 값에서 계산할 때: 함수형 업데이트

`setAge(age + 1)`은 이번 렌더에서 캡처한 값을 쓰고, `setAge(a => a + 1)`은 직전 결과를 넘겨 받는다(unit02 참고). 다음 값이 이전 값에 의존하면(카운터, 목록 추가, 토글) 함수형으로 쓴다. 위 Zustand의 `set((s) => ...)`도 같은 목적이다.

> ⚠️ state를 직접 수정하면 리렌더가 사라지고, 캡처된 값으로 계산하면 업데이트가 사라진다. 두 버그 모두 **에러 없이 화면만 안 바뀐다**는 점에서 찾기 어렵다.

<br>

### 8. 면접·실무 체크포인트

| **질문**                                | **핵심 답변**                                                                                  |
| --------------------------------------- | ---------------------------------------------------------------------------------------------- |
| **Context의 한계는?**                   | 선택적 구독이 없어 value 일부만 바뀌어도 모든 소비자가 리렌더됨. `memo`로도 못 막음            |
| **Context 리렌더를 줄이는 방법은?**     | `useMemo`·`useCallback`으로 참조 고정, 변경 빈도별 Context 분리, 부족하면 외부 스토어          |
| **외부 스토어가 리렌더를 줄이는 원리는?** | selector로 필요한 조각만 구독, `useSyncExternalStore`로 안전하게 읽음                        |
| **서버 상태를 따로 관리하는 이유는?**   | 원본이 서버라 낡을 수 있고 비동기이므로 캐시·재검증·중복 제거가 필요함                         |
| **URL 상태를 useState로 복제하면?**     | 뒤로가기처럼 setState를 거치지 않는 변경에서 URL과 화면이 어긋남. URL을 유일한 출처로 둠       |
| **불변 업데이트가 필요한 이유는?**      | React가 참조를 `Object.is`로 비교해 변경을 판단하므로 직접 수정은 리렌더를 놓침                |

- 동시성 렌더링과 `useSyncExternalStore`는 **unit08**, 리렌더 최적화 판단은 **unit06**, 파생 상태·상태 위치는 **unit03**을 참고한다
