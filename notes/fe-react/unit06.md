## 렌더링 최적화 판단

`React.memo`·`useMemo`·`useCallback`은 리렌더 비용을 줄이는 도구지만, **잘못 쓰면 비용만 늘고 효과는 없다**. 이 유닛은 세 도구의 정확한 동작, 오남용 기준, 그리고 "추측이 아니라 프로파일러로 검증"하는 절차를 다룬다. 마지막에는 메모를 자동으로 넣어 주는 React Compiler를 어떻게 도입하고 검증하는지 정리한다.

<br>

### 1. 최적화 전에 확인할 것

React는 기본적으로 **충분히 빠르다**. 리렌더를 줄이는 최적화는 다음 두 조건이 **모두** 성립할 때 의미가 있다(필요한데도 느린 렌더는 6절).

| **조건**             | **확인 방법**                                              |
| -------------------- | ---------------------------------------------------------- |
| **실제로 느리다**    | 프로파일러에서 특정 커밋의 렌더 시간이 길다 (느낌이 아니라 측정) |
| **불필요한 렌더다**  | props·state가 사실상 같은데 다시 그려진다                  |

느리다고 판단하는 기준 시간은 앱과 기기마다 달라 숫자 하나로 정하지 않는다. 개발자 기기는 사용자 기기보다 빠르므로 Chrome의 CPU Throttling으로 느린 기기를 흉내 내고, 개발 모드는 Strict Mode 때문에 컴포넌트가 두 번 렌더되어 시간이 부정확하므로 **프로덕션 빌드로 측정**한다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/fe-react/unit06/optimization-flow.png" width="100%">

②단계에서는 느린 커밋의 컴포넌트가 **부모·props·state·context 중 무엇 때문에** 렌더됐는지 확인한다. 이 원인에 따라 ③의 해법이 갈린다(5절의 "Why did this render?" 표).

> 💡 "성능 최적화 어떻게 하셨어요?"에 "useMemo·useCallback을 썼다"고만 답하면 약하다. **무엇을 측정했고, 원인이 무엇이었고, 어떤 대안을 비교한 뒤 왜 그 방법을 택했는지**를 말해야 한다.

<br>

### 2. 메모이제이션 전에 구조를 먼저 본다

리렌더의 원인은 대부분 "상태가 너무 위에 있어서" 넓은 서브트리가 함께 다시 그려지는 것이다. 이 경우 메모 훅보다 **컴포넌트 구조 변경**이 근본적이고 비용도 없다.

### 2-1. 상태를 아래로 내리기

```tsx
// 안티패턴: 입력값 하나 때문에 무거운 목록까지 매 키 입력마다 리렌더
function Page() {
  const [query, setQuery] = useState("");
  return (
    <>
      <input value={query} onChange={(e) => setQuery(e.target.value)} />
      <HeavyList />   {/* query와 무관하지만 Page가 리렌더되어 함께 렌더됨 */}
    </>
  );
}
```

```tsx
// 개선: 입력 상태를 쓰는 부분만 별도 컴포넌트로 → HeavyList는 리렌더되지 않음
function Page() {
  return (
    <>
      <SearchInput />
      <HeavyList />
    </>
  );
}
function SearchInput() {
  const [query, setQuery] = useState("");
  return <input value={query} onChange={(e) => setQuery(e.target.value)} />;
}
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/fe-react/unit06/rerender-scope.png" width="100%">

두 구조에서 키를 5번 입력한 뒤의 렌더 횟수를 세면 차이가 숫자로 드러난다(마운트 1회 포함, Strict Mode 제외).

| **state 위치**       | **입력 쪽 컴포넌트 렌더** | **HeavyList 렌더** |
| -------------------- | ------------------------- | ------------------ |
| **Page**             | Page 6회                  | **6회**            |
| **SearchInput**      | SearchInput 6회           | **1회**            |

### 2-2. children으로 분리하기

상태를 가진 컴포넌트가 무거운 자식을 **감싸야만** 하는 경우, 자식을 `children`으로 받으면 된다. `children` 엘리먼트는 부모(`App`)가 만든 것이 그대로 전달되어 **같은 참조**이므로, 감싸는 쪽이 리렌더돼도 React는 그 자식을 다시 렌더하지 않는다.

```tsx
function ScrollTracker({ children }: { children: React.ReactNode }) {
  const [y, setY] = useState(0);
  useEffect(() => { /* 스크롤 구독 → setY */ }, []);
  return <div style={{ opacity: y > 100 ? 0.5 : 1 }}>{children}</div>;
}

// <ScrollTracker><HeavyList /></ScrollTracker>
// setY가 100번 호출돼도 ScrollTracker만 100번 렌더, HeavyList는 추가 렌더 0회
```

<br>

### 3. 세 도구의 정확한 동작

| **도구**          | **무엇을 기억하는가**       | **막는 것**                                   |
| ----------------- | --------------------------- | --------------------------------------------- |
| **`React.memo`**  | 컴포넌트의 마지막 렌더 결과 | **부모 리렌더로 인한** 자식 리렌더            |
| **`useMemo`**     | 계산 결과 값                | 비싼 계산 반복, 객체·배열 참조 변경           |
| **`useCallback`** | 함수 참조                   | 함수 참조 변경 (= `useMemo(() => fn, deps)`)  |

- `memo`는 각 prop을 `Object.is`로 비교한다(얕은 비교). `Object.is({}, {})`는 `false`이므로 **매 렌더 새로 만든 객체·함수·JSX는 "바뀐 props"**다
- `memo`는 **자신의 state나 구독한 context가 바뀐 리렌더는 막지 못한다**. 부모가 리렌더됐지만 props가 같을 때만 건너뛴다
- `useMemo`·`useCallback`은 의존성 배열의 각 값을 이전 렌더의 값과 `Object.is`로 비교한다(얕은 비교). 하나라도 다르면 다시 계산하거나 새 함수를 만든다
- `useMemo`·`useCallback`은 **그 자체로는 리렌더를 막지 않는다**. 참조를 고정해 `memo`된 자식이나 다른 훅의 의존성 비교가 "같다"고 판단하게 만드는 보조 도구다
- 셋 다 **성능 힌트이지 의미상 보장이 아니다**. React는 특별한 이유 없이 캐시를 버리지 않지만, 개발 중 파일을 수정하거나 마운트 중 컴포넌트가 suspend하면 버리고 앞으로 이유가 늘어날 수 있다. 메모가 없어도 코드가 정확히 동작해야 한다

```tsx
// memo + useCallback이 함께 있어야 효과가 나는 예
const Row = memo(function Row({ item, selected, onSelect }: RowProps) {
  return (
    <li className={selected ? "on" : ""} onClick={() => onSelect(item.id)}>
      {item.name}
    </li>
  );
});

function List({ items }: { items: Item[] }) {
  const [selected, setSelected] = useState<number | null>(null);
  const handleSelect = useCallback((id: number) => setSelected(id), []);
  return (
    <ul>
      {items.map((i) => (
        <Row key={i.id} item={i} selected={i.id === selected} onSelect={handleSelect} />
      ))}
    </ul>
  );
}
```

항목이 100개일 때 행을 한 번 클릭하면 렌더되는 `Row`의 수는 다음과 같다.

| **구성**                     | **클릭 한 번의 Row 렌더**                                    |
| ---------------------------- | ------------------------------------------------------------ |
| **memo 없음**                | 100개 (부모가 렌더되면 모두 렌더)                            |
| **memo만, useCallback 없음** | 100개 (`onSelect`가 매번 새 함수라 얕은 비교가 항상 실패)    |
| **memo + useCallback**       | 2개 (선택이 풀린 행과 새로 선택된 행, `selected`만 바뀜)     |

<br>

### 4. 오남용 기준

| **상황**                                                           | **판단**                      | **이유**                                                         |
| ------------------------------------------------------------------ | ----------------------------- | ---------------------------------------------------------------- |
| **렌더가 싼 컴포넌트(`<li>{name}</li>`)에 memo**                   | 이득 없음                     | props 비교 비용과 렌더 비용이 비슷해 코드만 복잡해짐             |
| **props 중 하나가 매번 새 참조(인라인 객체·함수·children JSX)**    | memo 무효                     | 얕은 비교가 항상 실패해 비교 비용만 추가됨                       |
| **싼 계산(`a + b`, 짧은 배열 `filter`)에 useMemo**                 | 이득 없음                     | 의존성 비교·캐시 저장이 계산보다 큼                              |
| **memo가 아닌 자식에 넘기고 훅 의존성에도 안 쓰이는 함수에 useCallback**  | 이득 없음                     | 참조가 안정적이어도 활용하는 쪽이 없음                           |
| **부모가 자주 리렌더되고 자식 렌더가 비싸며 props가 대체로 같음**  | `memo`                        | 건너뛰는 렌더의 비용이 비교 비용보다 큼                          |
| **수만 개 항목 정렬·필터 등 눈에 띄게 비싼 계산**                  | `useMemo`                     | 의존성이 안 바뀌는 렌더에서 계산을 생략                          |
| **객체·함수를 memo된 자식 props나 이펙트 의존성으로 전달**         | `useMemo` / `useCallback`     | 참조가 안정되어야 "같다"고 판단됨                                |
| **Context value 객체 안정화 (unit04 참고)**                        | `useMemo`                     | 렌더마다 새 객체면 구독자 전체가 리렌더됨                        |

계산이 비싼지는 `console.time`으로 재서 판단한다. React 문서는 합이 대략 1ms 이상이면 메모를 검토하라고 안내하고, 메모 후에 그 시간이 실제로 줄었는지 확인하라고 한다. `useMemo`는 첫 렌더를 빠르게 하지 않고 업데이트 때 일을 건너뛰게 할 뿐이다.

아래는 메모가 의미 없는 예다.

```tsx
const label = useMemo(() => `${first} ${last}`, [first, last]);   // 문자열 결합은 메모보다 싸다
const style = useMemo(() => ({ color }), [color]);                // 받는 자식이 memo가 아니면 의미 없다
const onClick = useCallback(() => setOpen(true), []);             // <button>에 넘기는 함수는 안정성이 필요 없다
```

props를 줄이는 것도 메모보다 앞선 선택지다. 객체 하나를 통째로 넘기는 대신 필요한 값만 넘기면 참조 문제가 사라진다.

```tsx
<Profile person={{ name, age }} />   // 매 렌더 새 객체 → memo 무효
<Profile name={name} age={age} />    // 원시값 → memo가 제대로 동작
```

> ⚠️ "일단 다 감싸면 손해는 없겠지"는 틀렸다. 모든 메모는 **의존성 비교 + 캐시 저장 메모리 + 코드 가독성**이라는 비용을 지불하며, "항상 새로운" 값 하나만 섞여 있어도 컴포넌트 전체의 메모가 무력해진다. 의존성 배열을 잘못 적으면 낡은 값을 보여 주는 **정확성 버그**까지 만든다. 측정 없이 적용된 메모는 부채다.

<br>

### 5. 프로파일러로 검증하기

React DevTools의 **Profiler** 탭은 "어떤 컴포넌트가, 얼마나 오래, 왜 렌더됐는지"를 커밋 단위로 보여 준다.

1. 설정(⚙) → "Record why each component rendered while profiling"을 켠다
2. 녹화(●)를 시작하고, 느리다고 의심되는 상호작용을 재현한 뒤 녹화를 멈춘다
3. **Flamegraph**: 커밋별로 렌더된 컴포넌트와 소요 시간(ms)을 본다. 회색은 그 커밋에서 렌더되지 않은 컴포넌트다
4. **Ranked**: 이번 커밋에서 오래 걸린 순서로 본다
5. 컴포넌트를 클릭하면 "Why did this render?"로 props·state·부모·hooks·context 중 무엇이 바뀌었는지 본다

| **"Why did this render?" 결과**      | **의미**                          | **대응**                                           |
| ------------------------------------ | --------------------------------- | -------------------------------------------------- |
| **The parent component rendered**    | props는 같은데 부모 때문에 렌더됨 | 상태 내리기·children 분리 → 남으면 `memo`          |
| **Props changed: (onClick, style)**  | 참조형 props가 매번 새로 생김     | 부모에서 `useCallback`/`useMemo`, 또는 인라인 제거 |
| **Hooks changed**                    | 자신의 state·reducer 변경         | 정당한 렌더. 렌더 자체가 느리면 6절로               |
| **Context changed**                  | 구독한 Context value 변경         | Context 분리·value 안정화, 외부 스토어 (unit04)    |

코드로 측정하려면 `<Profiler id="List" onRender={...}>`로 감싼다. `onRender`가 받는 `actualDuration`은 이번 업데이트에서 실제로 쓴 렌더 시간이고, `baseDuration`은 최적화 없이 서브트리 전체를 다시 렌더할 때의 추정 시간이다. 메모가 잘 동작하면 마운트 이후 `actualDuration`이 `baseDuration`보다 크게 줄어든다.

`<Profiler>`는 프로덕션 빌드에서 기본적으로 꺼져 있다. 프로덕션에서 측정하려면 프로파일링 빌드를 쓰는데, `react-dom/client` 대신 `react-dom/profiling`을 import해야 하고 번들러 alias로 바꾸는 것이 권장된다.

> 💡 개발 모드에서 "Highlight updates" 깜빡임이 많다고 곧바로 문제로 단정하면 안 된다. **깜빡임 = 렌더 발생**일 뿐이며, 그 렌더가 느린지(ms)와 불필요한지(why)는 Profiler로 확인해야 한다.

<br>

### 6. 구조와 메모로 해결되지 않는 느린 렌더

구조 개선과 메모는 "불필요한 렌더"를 줄이는 도구다. 렌더가 **필요한데도 느린** 경우에는 입력 반응 같은 긴급한 갱신과 미뤄도 되는 갱신을 나누는 방법이 있다(unit08 참고). 다만 이 방법은 렌더에 드는 일의 양을 줄여 주지 않으므로, 한 번의 렌더가 그만큼 무겁다면 가상화·분할처럼 **렌더하는 양 자체를 줄이는** 쪽으로 접근한다.

<br>

### 7. React Compiler와 자동 메모이제이션

**React Compiler**는 빌드 시점에 컴포넌트와 훅을 분석해 `useMemo`·`useCallback`·`memo`에 해당하는 최적화를 자동으로 넣는다. 1.0 안정 버전은 2025년 10월 7일에 나왔고 React 19 전용이 아니라 **React 17 이상**에서 동작한다. React 19 미만이면 최소 타깃 설정과 `react-compiler-runtime` 의존성이 필요하다.

- 하는 일: 상태 변경 때 바뀌지 않은 JSX를 재사용해 연쇄 리렌더를 줄이고, 컴포넌트·훅 안의 비싼 계산을 메모한다
- 하지 않는 일: 임의의 함수를 메모하지 않고, 컴포넌트 사이에서 계산 결과를 공유하지 않는다

### 7-1. 컴파일러가 최적화하지 못하는 코드와 찾는 법

React 규칙(Rules of React)을 어긴 코드는 컴파일러가 동작을 바꿀 위험이 있어 **빌드를 실패시키지 않고 건너뛴다**. 렌더 중 ref 읽기·쓰기, 조건 없는 렌더 중 `setState`, props·state 직접 변경이 대표적이다.

이런 위반은 `eslint-plugin-react-hooks`의 recommended 프리셋으로 컴파일러 설치 없이도 미리 찾을 수 있다. 컴파일 후 이상 동작이 생기면 해당 컴포넌트에 `"use no memo"`를 넣어 컴파일러 탓인지 가리고, 사라지면 규칙 위반일 가능성이 크므로 원인을 찾아 고친 뒤 지시어는 지운다. 특히 **이펙트가 참조 동등성에 의존**하거나 의존성 배열이 안정된 참조를 요구하는 코드에서 메모 변화가 동작 변화로 이어질 수 있다.

### 7-2. 도입해도 남는 판단과 검증 순서

| **여전히 개발자가 판단**           | **이유**                                                         |
| ---------------------------------- | ---------------------------------------------------------------- |
| **상태를 어디에 둘지** (unit03)    | 컴파일러는 구조를 바꾸지 않음                                    |
| **느린 계산 자체, 가상화·분할**    | 계산이 공유되지 않고 렌더량이 줄지 않음 (6절)                    |
| **이펙트 의존성 참조 고정**        | 정확한 제어가 필요하면 `useMemo`/`useCallback`이 탈출구로 남음   |

공식 가이드는 **기존 `useMemo`·`useCallback`은 그대로 두거나, 지우려면 충분히 테스트한 뒤 지우라**고 권한다. 지우면 컴파일 결과가 달라질 수 있기 때문이다. 새 코드에서는 컴파일러에 맡기고 정밀 제어가 필요한 곳에만 수동 메모를 쓴다.

> 💡 컴파일러를 도입했다는 말만으로는 부족하다. **프로파일러 기준값과 도입 후 값을 비교**했는지, 규칙 위반을 ESLint로 먼저 정리했는지를 말해야 한다.

<br>

### 8. 면접·실무 체크포인트

| **질문**                                | **핵심 답변**                                                                                             |
| --------------------------------------- | --------------------------------------------------------------------------------------------------------- |
| **memo·useMemo·useCallback의 차이는?**  | memo는 컴포넌트 렌더 결과, useMemo는 값, useCallback은 함수 참조를 기억. 뒤의 둘은 memo를 돕는 보조 도구   |
| **useCallback을 쓰면 항상 빨라지는가?** | 아니오. 받는 쪽이 memo이거나 다른 훅(이펙트·`useMemo` 등)의 의존성일 때만 의미가 있고, 그 외엔 비교·메모리 비용만 발생            |
| **memo가 효과 없는 대표 상황은?**       | 인라인 객체·함수·children JSX가 props로 들어와 얕은 비교가 항상 실패할 때                                 |
| **최적화 순서는?**                      | 측정 → 원인 식별 → 상태 내리기·children 분리 → 남으면 메모 → 재측정                                       |
| **입력이 버벅일 때 무엇을 쓰나?**       | 긴급·비긴급 갱신을 나누는 방법은 unit08 참고. 렌더 한 번이 무거우면 가상화·분할로 양을 줄임          |
| **컴파일러가 못 하는 것은?**            | 규칙 위반 코드는 건너뜀. 상태 위치·느린 계산 자체·가상화는 그대로 개발자 몫. 도입은 ESLint → 일부 → 측정 → 확대 |

- 메모이제이션은 **측정된 병목**에만, **구조 개선 이후**에 적용하고, 정확성이 메모에 의존하지 않게 작성한다
- 리렌더 트리거의 원리는 **unit01**, Context 리렌더 문제는 **unit04**, transition·중단 가능한 렌더는 **unit08**을 참고한다
