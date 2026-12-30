## useEffect의 정의와 오용

`useEffect`는 "무언가 바뀌면 실행되는 콜백"이 아니라 **React 컴포넌트를 외부 시스템과 동기화하는 도구**다. 이 정의를 잘못 이해하면 이펙트로 상태를 연쇄 갱신하거나 이벤트 처리를 이펙트에 넣는 오용이 생긴다. 이 유닛은 이펙트의 역할, 클린업의 의미, `useLayoutEffect`와의 타이밍 차이를 다룬다.

<br>

### 1. 이펙트란 무엇인가 — 동기화 도구

렌더는 순수 계산이어야 한다(unit01). 그런데 네트워크 연결, 브라우저 API 구독, 타이머, 서드파티 위젯처럼 **React 바깥의 시스템**은 렌더 결과만으로 제어할 수 없다. 이펙트는 "이 컴포넌트가 이런 props·state로 화면에 있는 동안, 외부 시스템은 이런 상태여야 한다"는 **동기화 선언**이다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/fe-react/unit05/effect-lifecycle.png" width="100%">

- 이펙트는 커밋 후, 브라우저가 화면을 그린 뒤 실행된다(클릭 같은 상호작용이 원인이면 페인트 전에 실행될 수 있다. 4절)
- "마운트 시 한 번" 같은 **생명주기 관점이 아니라, "이 의존성 값이면 이 외부 상태"라는 동기화 관점**으로 읽는다
- 의존성 배열은 "실행 시점을 제어하는 스위치"가 아니라 "이 동기화가 읽는 값의 목록"이다(unit02)

> 💡 이펙트가 필요한지 판단하는 질문은 하나다. **"이 코드가 React 바깥의 무언가와 동기화하는가?"** 아니라면 이펙트가 아니라 렌더 중 계산 또는 이벤트 핸들러에 있어야 한다.

<br>

### 2. 클린업(Cleanup)의 의미

이펙트가 반환하는 함수가 **클린업**이다. React는 두 시점에 클린업을 호출한다. 클린업은 "언마운트 처리"가 아니라 **"이 이펙트가 만든 동기화를 되돌리는 것"**이다. 이펙트와 클린업이 짝을 이루면 어떤 순서로 몇 번 실행되든 외부 시스템은 항상 현재 props·state와 일치한다.

| **호출 시점** | **상황** | **클린업이 없으면** |
| --- | --- | --- |
| **의존성이 바뀌어 재실행되기 직전** | 이전 값으로 클린업 → 새 값으로 이펙트 | 이전 연결·구독이 남은 채 새것이 추가되어 **쌓일 수 있음**(메시지 중복 수신 등) |
| **언마운트될 때** | 마지막으로 한 번 | 화면에서 사라진 컴포넌트의 구독·타이머가 **계속 동작**하며 콜백을 호출할 수 있음 |

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/fe-react/unit05/cleanup-states.png" width="100%">

```tsx
// 안티패턴: 클린업이 없어 roomId가 바뀔 때마다 연결이 쌓일 수 있고, 언마운트 후에도 남을 수 있음
useEffect(() => {
  const conn = createConnection(roomId);
  conn.connect();
}, [roomId]);

// 개선: 만든 것을 되돌리는 클린업을 반드시 짝으로
useEffect(() => {
  const conn = createConnection(roomId);
  conn.connect();
  return () => conn.disconnect();
}, [roomId]);
```

**비동기 요청의 경쟁 조건(race condition)** — 응답이 요청 순서대로 도착한다는 보장이 없으므로, 클린업에서 "이 응답은 이미 낡았다"는 `ignore` 플래그를 세워 낡은 응답을 무시해 경쟁 조건을 막는다(React 공식 문서의 패턴).

```tsx
useEffect(() => {
  let ignore = false;
  fetchUser(userId).then((user) => {
    if (!ignore) setUser(user);  // userId가 바뀐 뒤 도착한 옛 응답은 버림
  });
  return () => { ignore = true; };
}, [userId]);
```

### 2-1. StrictMode의 이중 실행

React 18의 `StrictMode`는 **개발 모드에서만** 컴포넌트를 마운트한 직후 한 번 언마운트했다 다시 마운트하는 검사를 넣는다. 이펙트가 **이펙트 → 클린업 → 이펙트**로 도는 이유다. 앞으로 React가 UI 일부를 지웠다가 같은 state로 복원하는 기능을 넣으려면 이펙트가 여러 번 만들어지고 파괴돼도 안전해야 하므로, 미리 그 가정을 검증하는 것이다(운영 빌드에는 영향이 없다).

| **StrictMode에서 드러나는 버그** | **원인** |
| --- | --- |
| 연결·구독이 2개로 늘어 메시지 중복 수신 | 클린업 누락 |
| 타이머·이벤트 리스너가 중복 등록 | 클린업 누락 |
| 주문·로그 요청이 2번 전송 | 이벤트 처리를 이펙트에 넣음(3-2) |

> ⚠️ 개발 모드에서 이펙트가 두 번 실행되는 것 자체는 정상이다. 그 때문에 중복 연결·중복 요청이 보이면 **클린업이 빠졌거나 이벤트 처리가 이펙트에 들어갔다는 신호**다. `useRef` 플래그로 실행 횟수를 막아 우회하지 말고 원인을 고친다.

<br>

### 3. 흔한 오용과 개선

이펙트를 쓰기 전에 먼저 이 일이 **동기화인가, 이벤트인가, 계산인가**를 분류한다. 동기화만 이펙트의 몫이고, 이벤트는 이벤트 핸들러, 계산은 렌더 중 계산으로 보낸다.

| **하려는 일** | **이펙트인가?** | **대안** |
| --- | --- | --- |
| **props·state에서 값 계산** | 아니오 | 렌더 중 계산, `useMemo` |
| **props 변경 시 상태 리셋** | 아니오 | `key` 변경, id만 저장하고 파생 |
| **사용자 액션에 반응(요청·알림)** | 아니오 | 이벤트 핸들러 |
| **부모에게 변화 통지** | 아니오 | 이벤트 핸들러에서 콜백 호출, 상태 끌어올리기 |
| **외부 스토어 구독** | 전용 훅이 있음 | `useSyncExternalStore` |
| **브라우저 API·소켓·타이머·위젯 동기화** | **예** | `useEffect` + 클린업 |
| **페이지 진입 분석 로그** | **예** | `useEffect` (화면에 존재했다는 사실이 트리거) |

### 3-1. 파생 값을 이펙트로 계산

```tsx
// 안티패턴: 낡은 값으로 렌더·커밋 → 이펙트 → setState → 또 렌더
const [fullName, setFullName] = useState("");
useEffect(() => { setFullName(first + " " + last); }, [first, last]);

// 개선: 렌더 중 계산 (unit03)
const fullName = first + " " + last;
```

이펙트는 커밋 **뒤**에 실행된다. 그래서 렌더가 2번 일어나고, 첫 렌더의 낡은 값이 이미 DOM에 반영된 상태다.

### 3-2. 이벤트 처리를 이펙트로

```tsx
// 안티패턴: "구매 완료 상태가 되면" 요청을 보냄 → submitted가 true로 복원된 채 마운트되면(새로고침·재마운트·StrictMode) 중복 전송
useEffect(() => {
  if (submitted) postOrder(cart);
}, [submitted]);

// 개선: "사용자가 버튼을 눌렀을 때"는 이벤트 핸들러의 몫
function handleSubmit() {
  postOrder(cart);
  setSubmitted(true);
}
```

판단 기준: **"사용자가 무엇을 했기 때문에" 실행되는 코드는 이벤트 핸들러**, **"화면에 이런 상태로 존재하기 때문에" 실행되는 코드는 이펙트**다.

### 3-3. props가 바뀔 때 state 리셋

```tsx
// 안티패턴: userId가 바뀌어도 이전 사용자의 comment로 한 번 렌더된 뒤에야 비워짐
useEffect(() => { setComment(""); }, [userId]);

// 개선: 부모에서 key를 줘서 사용자마다 별개의 컴포넌트로 취급
<Profile userId={userId} key={userId} />
```

같은 위치에 같은 타입이 있으면 React는 state를 보존한다. `key`가 다르면 **다른 컴포넌트로 보고 이전 것을 언마운트(클린업 실행)한 뒤 새로 마운트**하므로, 그 아래 서브트리의 state가 모두 초기값으로 돌아간다(재조정 규칙은 unit01).

| **방식** | **렌더·화면** | **리셋 범위·비용** |
| --- | --- | --- |
| **이펙트에서 `setState`** | 이전 state로 렌더·커밋 후 재렌더(2회). 사용자는 이전 값을 한 프레임 볼 수 있고 자식도 낡은 값으로 한 번 렌더됨 | 원하는 state만 |
| **`key` 변경** | 낡은 값 렌더 없이 새로 마운트 | 서브트리 전체의 state·DOM이 재생성됨. 무거운 초기화·이펙트가 다시 돎 |
| **id만 state에 저장하고 파생** | 렌더 1회 | 리셋 자체가 필요 없음. 일부 state만 지우고 싶을 때 적합 |

### 3-4. 부모에게 상태 변화를 이펙트로 알림

```tsx
// 안티패턴: 자식이 상태를 바꾼 뒤 이펙트로 부모에게 알림 → 렌더 2회, 타이밍이 어긋남
useEffect(() => { onChange(isOn); }, [isOn, onChange]);

// 개선: 같은 이벤트 안에서 두 갱신을 함께 처리 (배치되어 렌더 1회)
function handleClick() {
  const next = !isOn;
  setIsOn(next);
  onChange(next);
}
```

더 근본적인 대안은 state를 부모로 끌어올려 자식은 값과 변경 요청만 받게 하는 것이다. 그러면 "두 곳의 state를 맞춰야 한다"는 문제 자체가 사라진다(unit03 참고).

**그래도 이펙트 안에서 부모 콜백을 불러야 할 때** — 외부 시스템이 일으킨 이벤트(소켓 메시지 도착 등)를 부모에게 전달하는 경우다. `onMessage`를 의존성에 넣으면 부모가 렌더마다 새 함수를 만들 때 **이펙트가 재실행되어 연결이 끊겼다 다시 맺어진다**. 선택지는 아래와 같다.

| **방법** | **특징** |
| --- | --- |
| **`useEffectEvent`** | 이펙트 안에서 최신 콜백을 읽되 의존성에서 제외. React 19.2 릴리스에 포함됨 |
| **`useCallback`으로 참조 고정** | 부모가 참조를 고정해 줘야 해서 자식 혼자서는 보장할 수 없음 |
| **ref에 최신 콜백 저장** | 직접 구현하는 우회. 의도가 코드에 드러나지 않음(unit07) |

```tsx
const handleMessage = useEffectEvent((msg) => onMessage(msg));  // 항상 최신 onMessage
useEffect(() => {
  const conn = createConnection(roomId);
  conn.on("message", handleMessage);
  conn.connect();
  return () => conn.disconnect();
}, [roomId]);  // handleMessage는 의존성이 아님
```

`useEffectEvent`는 이펙트(과 다른 Effect Event) 안에서만 호출하고, 다른 컴포넌트나 훅에 넘기거나 의존성 배열에 넣지 않는다. 의존성 검사를 피하려는 용도가 아니라 **"이펙트에서 발생하는 이벤트"를 분리**하는 용도다.

서버 데이터 요청은 `useEffect` + `fetch`로 동작은 하지만 캐시·중복 제거·경쟁 조건·재검증을 직접 처리해야 하므로, 규모가 커지면 서버 상태 라이브러리로 위임한다(unit04).

<br>

### 4. useEffect vs useLayoutEffect — 실행 타이밍

두 훅의 API는 같지만 **실행 시점**이 다르다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/fe-react/unit05/effect-timing.png" width="100%">

| **항목** | **useEffect** | **useLayoutEffect** |
| --- | --- | --- |
| **실행 시점** | 페인트 후(브라우저가 먼저 그리도록 예약). 클릭 같은 상호작용이 원인이면 페인트 전에 실행될 수 있음 | DOM 변경 직후, 페인트 전 (동기) |
| **화면 차단** | 없음 | 있음 — 무거우면 프레임 드롭 |
| **깜빡임(flicker)** | DOM을 측정해 다시 그리면 한 프레임 보일 수 있음 | 페인트 전에 보정하므로 깜빡임 없음 |
| **서버 렌더링(SSR)** | 서버에서 실행되지 않아 문제없음 | 서버에는 레이아웃 정보가 없어 효과가 없음. 공식 문서는 `useEffect`로 바꾸거나 클라이언트 전용으로 처리하라고 안내 |
| **적합한 용도** | 대부분의 동기화(구독, 요청, 로그) | DOM 측정 후 위치·크기 보정(툴팁, 스크롤 위치 복원) |

```tsx
// 툴팁이 화면 아래로 넘치면 위로 뒤집기: 측정 → 보정이 페인트 전에 끝나야 깜빡임이 없음
useLayoutEffect(() => {
  const height = ref.current!.getBoundingClientRect().height;
  setFlip(anchorRect.bottom + height > window.innerHeight);  // 페인트 전 재렌더 → 최종 위치만 보임
}, [anchorRect]);
```

> ⚠️ `useLayoutEffect`를 "useEffect보다 빨라서 좋다"고 생각해 남용하면 모든 이펙트가 페인트를 막아 성능이 나빠진다. **DOM을 읽고 그 결과로 즉시 레이아웃을 바꿔야 하는 경우**로 한정한다.

<br>

### 5. 이펙트 작성 체크리스트

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/fe-react/unit05/effect-decision.png" width="100%">

- 하나의 이펙트는 **하나의 동기화**만 담당한다. 서로 다른 외부 시스템을 묶으면 한쪽 의존성 변경이 다른 쪽을 불필요하게 재실행시킨다
- 반복되는 이펙트 패턴은 커스텀 훅(`useChatRoom`)으로 추출한다(unit10)

<br>

### 6. 면접·실무 체크포인트

| **질문** | **핵심 답변** |
| --- | --- |
| **useEffect는 언제 쓰는가?** | React 바깥 시스템과 동기화할 때만. 파생 값 계산·이벤트 처리·부모 통지는 이펙트가 아님 |
| **클린업은 언제 실행되는가?** | 의존성 변경으로 재실행되기 직전(이전 값으로)과 언마운트 시. 없으면 전자는 연결이 쌓일 수 있고 후자는 구독·타이머가 남을 수 있음 |
| **StrictMode에서 이펙트가 두 번 도는 이유는?** | 개발 모드에서 마운트→언마운트→마운트를 흉내 내 클린업이 올바른지 검증. 우회 말고 클린업을 고쳐야 함 |
| **props 변경 시 state 초기화는?** | 이펙트 대신 `key`. 새로 마운트되므로 낡은 값 렌더가 없지만 서브트리 전체가 재생성됨 |
| **부모 통지를 이펙트로 하면 왜 나쁜가?** | 렌더 2회와 타이밍 어긋남. 이벤트 핸들러에서 호출하거나 상태를 부모로 끌어올림 |
| **fetch의 경쟁 조건은 어떻게 막는가?** | 클린업에서 `ignore` 플래그를 세워 낡은 응답을 무시. 규모가 커지면 서버 상태 라이브러리로 위임 |

의존성 배열과 stale closure는 **unit02**, ref를 통한 DOM 측정은 **unit07**을 참고할 것.
