## 상태 설계

React 애플리케이션의 버그와 복잡도는 대부분 **상태를 어디에, 어떤 형태로 둘지** 잘못 결정한 데서 시작된다. 이 유닛은 상태의 위치를 정하는 원칙, 파생 상태를 별도 상태로 두지 않는 이유, 상태 끌어올리기의 기준, 객체 상태의 갱신 규칙, state가 유지되고 초기화되는 조건을 다룬다.

<br>

### 1. 상태란 무엇이고 무엇이 아닌가

**상태(State)**는 "시간에 따라 바뀌며, 바뀌면 화면이 달라져야 하는 값"이다. 상태를 추가하기 전에 다음 질문으로 걸러낸다.

| **질문**                                              | **예**                        | **결론**                                    |
| ----------------------------------------------------- | ----------------------------- | ------------------------------------------- |
| **시간이 지나도 변하지 않는가?**                      | 설정 상수, 고정된 메뉴 목록   | 상태가 아님 — props·상수로 둠               |
| **부모에게서 props로 받는가?**                        | `user`, `items`               | 상태가 아님 — 복사하지 말고 그대로 사용     |
| **다른 상태·props로 계산할 수 있는가?**               | `total`, `filteredList`       | 상태가 아님 — 렌더 중 계산(파생 값)         |
| **바뀌어도 화면이 그대로인가?**                       | 타이머 id, 이전 스크롤 위치   | 상태가 아님 — `useRef`(unit07)              |
| **위 모두 아니다**                                    | 입력값, 열림 여부, 선택된 탭  | **상태**                                    |

> 💡 "최소한의 상태(minimal state)"가 원칙이다. 상태가 하나 늘 때마다 그 상태를 **동기화해야 할 다른 값**이 함께 늘어나고, 동기화가 어긋나는 순간이 곧 버그다.

<br>

### 2. 파생 상태를 지양하는 이유

**파생 상태(Derived State)**란 다른 상태나 props에서 계산할 수 있는 값을 별도 `useState`에 저장한 것이다. 원본과 사본이 생기면서 **단일 진실 공급원(Single Source of Truth)**이 깨진다.

```tsx
// 안티패턴: items에서 계산 가능한 total을 상태로 중복 보관
function Cart({ items }: { items: Item[] }) {
  const [total, setTotal] = useState(0);
  useEffect(() => {
    setTotal(items.reduce((sum, i) => sum + i.price, 0));
  }, [items]);  // items → 렌더 → 이펙트 → setTotal → 또 렌더 (2회 렌더, 낡은 total이 잠깐 보일 수 있음)
  return <p>{total}</p>;
}
```

```tsx
// 개선: 렌더 중 계산. 항상 items와 일치하며 렌더도 1회
function Cart({ items }: { items: Item[] }) {
  const total = items.reduce((sum, i) => sum + i.price, 0);
  return <p>{total}</p>;
}
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/fe-react/unit03/derived-state-flow.png" width="100%">

- 위쪽 빨간 상자가 핵심이다. 이펙트로 동기화하면 **낡은 total로 한 번 렌더한 뒤** 다시 렌더한다
- 계산이 실제로 느릴 때만 `useMemo`로 감싼다(unit06). React 문서는 측정 기준으로 한 번에 약 1ms 이상을 예로 든다. 느리다고 상태로 승격시키는 것이 아니다
- "props를 `useState` 초기값으로 복사"하는 것도 파생 상태다. React는 초기값을 **처음 마운트 때 한 번만** 쓰고 이후 렌더에서는 무시하므로 props 변경이 반영되지 않는다

> ⚠️ `useState(props.value)`는 props의 **초기 스냅샷**만 사용한다. 정말 "초기값만 받고 이후는 독립적으로 관리"하려는 의도라면 이름을 `initialValue`·`defaultValue`로 지어 의도를 드러내고, 리셋이 필요하면 `key`를 바꾼다(§8).

<br>

### 3. 상태의 위치 결정

### 3-1. 원칙 — 필요한 컴포넌트들의 가장 가까운 공통 조상

상태는 **그 상태를 읽거나 쓰는 모든 컴포넌트의 가장 가까운 공통 조상**에 둔다. 더 아래에 두면 형제가 공유할 수 없고, 더 위로 올리면 상태가 바뀔 때 그 아래 전체가 리렌더 대상이 되어 관계없는 컴포넌트까지 끌려온다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/fe-react/unit03/state-lift-tree.png" width="100%">

- 검색어(`query`)를 `SearchBar`와 `ResultList`가 함께 쓴다면 둘의 가장 가까운 공통 조상 `Main`이 소유한다
- `App`까지 올릴 필요는 없다. `Header`는 `query`와 무관하기 때문이다

### 3-2. 지역 상태를 기본값으로

- 한 컴포넌트만 쓰는 상태(입력 중인 값, 툴팁 열림 여부)는 **그 컴포넌트 안**에 둔다
- "나중에 공유할지도 몰라서" 미리 올리지 않는다. 필요해지면 그때 올리는 비용은 낮고, 미리 올린 상태는 불필요한 리렌더와 결합도를 만든다

<br>

### 4. 상태 끌어올리기(Lifting State Up)

### 4-1. 언제 올리는가

| **신호**                                                    | **판단**                                    |
| ----------------------------------------------------------- | ------------------------------------------- |
| **두 형제 컴포넌트가 같은 값을 보여주거나 바꿔야 함**       | 공통 부모로 올림                            |
| **한 컴포넌트의 변화가 다른 컴포넌트의 표시에 영향을 줌**   | 공통 부모로 올림                            |
| **컴포넌트 밖(부모)에서 값을 읽거나 리셋해야 함**           | 부모로 올려 제어 컴포넌트로 만듦(unit10)    |
| **한 컴포넌트만 쓰는데 "혹시 몰라서"**                      | 올리지 않음                                 |

### 4-2. 끌어올리기 예시 — 아코디언

```tsx
// 안티패턴: 각 패널이 자기 열림 상태를 가짐 → "하나만 열리기"를 구현할 수 없음
function Panel({ title, children }: PanelProps) {
  const [open, setOpen] = useState(false);
  return (
    <section>
      <button onClick={() => setOpen(!open)}>{title}</button>
      {open && children}
    </section>
  );
}
```

```tsx
// 개선: 열린 패널의 index를 부모가 소유하고, 패널은 props로 받음
function Accordion() {
  const [activeIndex, setActiveIndex] = useState(0);
  return (
    <>
      <Panel title="A" isOpen={activeIndex === 0} onOpen={() => setActiveIndex(0)} />
      <Panel title="B" isOpen={activeIndex === 1} onOpen={() => setActiveIndex(1)} />
    </>
  );
}

function Panel({ title, isOpen, onOpen }: { title: string; isOpen: boolean; onOpen: () => void }) {
  return (
    <section>
      <button onClick={onOpen}>{title}</button>
      {isOpen && <p>내용</p>}
    </section>
  );
}
```

- 올린 뒤 자식은 상태를 **소유하지 않고**, `isOpen`(값)과 `onOpen`(변경 요청)만 받는 **제어 컴포넌트**가 된다. 각 상태는 소유자가 하나뿐이다
- 패널마다 boolean을 두는 대신 `activeIndex` 하나로 표현하면 **"동시에 두 개가 열림"이라는 값을 만들 수 없다**. 모순을 막는 것은 코드가 아니라 데이터의 모양이다

<br>

### 5. 상태의 형태(Shape) 설계 원칙

| **원칙**                   | **나쁜 예 → 좋은 예**                                                              |
| -------------------------- | ---------------------------------------------------------------------------------- |
| **모순 가능한 상태 제거**  | `isLoading`·`isError`·`isSuccess` boolean 세 개 → `status` 하나                    |
| **중복 제거**              | `selectedItem` 객체 통째로 저장 → `selectedId`만 저장하고 렌더 중 `items.find`     |
| **깊은 중첩 회피**         | 트리를 중첩 객체로 → `{ [id]: node }`로 **정규화(normalize)**                      |
| **함께 바뀌는 값은 묶기**  | `x`, `y`를 따로 → `position: { x, y }` 또는 `useReducer`                           |

- `selectedId`만 저장하면 항목이 수정돼도 선택 정보가 낡지 않는다. 사본이 없기 때문이다
- `x`, `y`를 따로 두면 **한쪽만 갱신하는 실수**가 생긴다. 항상 함께 바뀌는 값이면 하나의 객체나 리듀서로 묶어 한 번에 바꾼다

```tsx
// 안티패턴: 불가능한 조합(isLoading && isError)이 표현 가능
const [isLoading, setIsLoading] = useState(false);
const [isError, setIsError] = useState(false);
const [data, setData] = useState<User | null>(null);

// 개선: 판별 유니온으로 가능한 상태만 남김
type Fetch =
  | { status: "idle" }
  | { status: "loading" }
  | { status: "error"; error: Error }
  | { status: "success"; data: User };
const [state, setState] = useState<Fetch>({ status: "idle" });
```

> 💡 여러 상태가 **같은 이벤트에 의해 함께 전이**된다면 `useReducer`가 적합하다. "어떤 액션이 들어왔을 때 상태가 어떻게 바뀌는가"를 한 함수에 모아 두면 불가능한 조합이 생기는 경로 자체를 막을 수 있다.

<br>

### 6. 객체·배열 상태는 교체한다

React는 setter가 받은 값을 이전 값과 `Object.is`로 비교해 같으면 업데이트를 무시한다. 그래서 **state 객체는 읽기 전용으로 다루고, 바꿀 때는 새 객체로 교체**해야 한다.

| **코드**                                     | **결과**                                                    |
| -------------------------------------------- | ----------------------------------------------------------- |
| **`position.x = 5`** (직접 변경)             | setter를 거치지 않아 React가 변경을 모름 → 리렌더 없음      |
| **`obj.x = 10; setObj(obj)`**                | 같은 참조라 이전 값과 같다고 판단 → 업데이트 무시           |
| **`setPerson({ name })`**                    | 새 객체에 나머지 필드가 없음 → 다른 필드 소실               |
| **`setPerson({ ...person, name })`**         | 정상. 1단계 필드만 교체                                     |
| **`{ ...person }` 후 `.artwork.city = "A"`** | spread는 얕은 복사 → 중첩 객체를 원본과 공유한 채 변경됨    |

```tsx
// spread는 한 단계만 복사한다. 중첩 객체는 바꾸려는 층마다 새로 만든다
setPerson({
  ...person,                 // 나머지 필드 복사
  artwork: {
    ...person.artwork,       // artwork의 나머지 필드 복사
    city: "New Delhi",       // 바꿀 값만 교체
  },
});
```

- **방지 ①**: 중첩이 깊어질수록 spread가 길어지므로 상태를 평탄하게 설계한다(§5)
- **방지 ②**: 갱신 규칙을 리듀서 한 곳에 모아 항상 새 객체를 반환하게 한다(`useReducer`)
- **방지 ③**: 중첩이 불가피하면 Immer(`use-immer`)가 "변경하는 듯한 문법"으로 쓴 코드를 불변 갱신으로 바꿔 준다. React 공식 문서도 중첩 갱신을 줄이는 수단으로 소개한다
- 배열도 같은 원리다. `push`·`splice` 같은 변경 메서드 대신 `[...arr, x]`, `filter`, `map`처럼 새 배열을 만든다

<br>

### 7. 연속 갱신과 updater 함수

핸들러는 **그 렌더의 state 값을 고정해 들고 있어** `setCount(count + 1)`을 세 번 불러도 1만 늘고, updater `setCount(c => c + 1)`은 앞 결과를 이어받아 3이 늘어난다. React는 핸들러 코드가 모두 끝난 뒤에야 쌓인 갱신을 처리하며, `setTimeout`·`await` 뒤처럼 최신 값이 필요한 갱신도 순수한 updater로 쓴다(unit02 참고).

- 배치하는 이유는 두 가지다. 핸들러 하나에서 여러 state를 바꿔도 **렌더가 한 번**이고, 일부만 바뀐 "반쯤 끝난" 화면이 그려지지 않는다. 클릭처럼 별개의 이벤트끼리는 묶지 않고 각각 처리한다(unit01 참고)

<br>

### 8. state의 유지와 초기화

state는 JSX가 아니라 **렌더 트리 안의 위치**에 매달린다. 같은 위치에 같은 타입이 계속 렌더되면 유지되고, 타입이나 `key`가 바뀌면 초기화된다(unit01 참고).

함정은 props만 바뀌는 경우다. 프로필 폼처럼 `userId` props만 바뀌면 입력 중이던 값이 **그대로 남는다**. 이때 리셋하는 방법이 두 가지다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/fe-react/unit03/key-reset-vs-effect.png" width="100%">

```tsx
// ① 이펙트로 리셋 — 비권장
useEffect(() => { setComment(""); }, [userId]);

// ② key로 리셋 — 바깥에서 key를 주고, 안쪽 컴포넌트가 state를 가진다
function ProfilePage({ userId }: { userId: string }) {
  return <Profile key={userId} userId={userId} />;
}
```

- 이펙트 방식은 먼저 **낡은 state로 한 번 렌더**하고, 이펙트가 돈 뒤 다시 렌더한다. 자손 컴포넌트의 state까지 하나씩 리셋하는 코드도 필요하다
- key 방식은 하위 트리 전체를 새로 만들어 **한 번의 렌더로 초기 state**가 된다
- 이전 선택 항목이 사라졌는지처럼 "일부 state만" 조정하는 경우에도 이펙트보다 `selectedId`를 저장하고 렌더 중 계산하는 쪽이 낫다(§5, unit05 참고)

> ⚠️ key 리셋은 DOM 노드와 자식 state까지 모두 다시 만드는 비용이 있다.

**`index`를 key로 쓰면** state가 항목이 아니라 **자리**에 붙어, 삽입·삭제·정렬 때 입력값이나 체크 상태가 엉뚱한 항목에 남는다. 순서가 바뀌지 않는 정적 목록이 아니라면 DB id 같은 안정적인 값을 key로 쓴다(unit01 참고).

<br>

### 9. 상태 위치·형태 결정 흐름

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/fe-react/unit03/state-decision-flow.png" width="100%">

<br>

### 10. 면접·실무 체크포인트

- 상태를 추가하기 전에 **"계산할 수 있는가, props인가, 화면과 무관한가"**를 먼저 묻는다. 파생 상태는 동기화 코드와 불일치 구간(2회 렌더)을 만든다
- 상태는 쓰는 컴포넌트들의 **가장 가까운 공통 조상**에 두고, 기본은 지역 상태다. "혹시 몰라서" 올리지 않는다
- 객체 상태는 직접 바꾸지 않고 새 객체로 교체한다. spread는 얕은 복사라 중첩은 층마다 복사하거나 리듀서·Immer를 쓴다
- `setCount(count + 1)`을 연속 호출하면 같은 렌더의 값을 읽어 1만 늘고, 이전 값 기반 갱신과 `setTimeout`·`await` 뒤 갱신은 updater(`prev => …`)로 쓴다
- props가 바뀔 때 state 리셋은 이펙트보다 `key`가 낫고, 목록 key에 `index`를 쓰면 state가 엉뚱한 항목에 남는다
- 전역·서버 상태로의 확장은 **unit04**, 제어·비제어 컴포넌트는 **unit10**을 참고할 것
