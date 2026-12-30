## 에러 경계와 예외 처리

컴포넌트 하나에서 던져진 예외가 처리되지 않으면 React는 **트리 전체를 언마운트**해 빈 화면을 남긴다. **에러 경계(Error Boundary)**는 이 피해를 자기 아래 서브트리로 가두는 장치지만 **잡을 수 있는 범위가 제한적**이다. 이 유닛은 경계가 무엇을 잡고 무엇을 못 잡는지, 못 잡는 에러를 어떻게 다루는지, 경계 자신이 실패하면 어떻게 되는지를 정리한다.

<br>

### 1. 처리되지 않은 렌더 에러의 결과

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/fe-react/unit09/unmount-vs-boundary.png" width="100%">

- **React 16부터** 경계가 없는 렌더 에러는 컴포넌트 트리 전체를 언마운트함. 사용자에게 남는 복구 수단은 새로고침뿐이므로 프로덕션 앱은 **최소한 루트 근처에 경계 하나**가 있어야 함
- 에러 난 컴포넌트만 지우고 나머지를 두는 방식은 택하지 않았음. React 팀은 16 릴리스 글에서 "깨진 UI를 남겨 두는 것이 통째로 지우는 것보다 나쁘다"고 설명하고, 엉뚱한 사람에게 메시지를 보내는 예를 듦
- 예를 들어 결제·송금 화면에서 금액 요약 컴포넌트만 죽고 "결제하기" 버튼은 남으면, 사용자는 금액도 확인하지 못한 채 버튼을 누를 수 있음. 남은 컴포넌트는 죽은 컴포넌트가 만들어야 할 데이터가 있다고 **가정**하는 경우가 많아, 일부만 남은 화면은 일관성이 깨질 수 있음

> 💡 React 19는 에러를 **다시 던지지(rethrow) 않는다**. 경계가 잡지 못한 에러는 `window.reportError`로, 경계가 잡은 에러는 `console.error`로 한 번만 보고한다. 로깅 훅으로 `createRoot`의 `onUncaughtError`·`onCaughtError`·`onRecoverableError` 옵션을 제공하며, 에러 리포팅 도구(Sentry 등)는 여기에 연결한다.

<br>

### 2. 에러 경계란

**에러 경계**는 하위 트리에서 발생한 렌더 에러를 잡아 **fallback UI를 대신 보여주는 컴포넌트**다. `try/catch`의 컴포넌트 버전이다.

```tsx
import { Component, type ErrorInfo, type ReactNode } from "react";

type Props = { fallback: ReactNode; children: ReactNode };
type State = { hasError: boolean };

class ErrorBoundary extends Component<Props, State> {
  state: State = { hasError: false };

  static getDerivedStateFromError(): State {
    return { hasError: true };  // 렌더 단계: 다음 렌더에서 fallback
  }

  componentDidCatch(error: Error, info: ErrorInfo) {
    reportError(error, info.componentStack);  // 커밋 단계: 로깅
  }

  render() {
    return this.state.hasError ? this.props.fallback : this.props.children;
  }
}
```

- `getDerivedStateFromError`와 `componentDidCatch`는 **클래스 컴포넌트에만** 있음. 함수 컴포넌트로 경계를 쓰는 방법은 없어서 직접 클래스를 쓰거나 `react-error-boundary` 같은 라이브러리를 씀
- 에러가 나면 경계 **아래 트리 전체**가 언마운트되고 fallback으로 교체됨(그 안의 state는 사라짐). 경계 위의 트리는 영향받지 않음

<br>

### 3. 에러 경계가 잡는 범위

경계는 **React가 컴포넌트를 실행하는 동안** 던져진 에러만 잡는다. 가장 자주 오해되는 부분이다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/fe-react/unit09/catch-scope.png" width="100%">

| **에러 발생 위치**                              | **잡히는가?** | **이유**                                         |
| ----------------------------------------------- | ------------- | ------------------------------------------------ |
| **렌더 중** (함수 본문, JSX), 자식의 생성자·렌더 | **예**        | React가 호출 스택 안에서 실행 중                 |
| **생명주기·이펙트 본문** (`useEffect` 동기 부분) | **예**        | 커밋 단계에서 React가 실행                       |
| **`startTransition` 콜백 안**                   | **예**        | 공식 문서가 예외로 명시                          |
| **`use(promise)`의 거부**                       | **예**        | 가장 가까운 경계로 전파(unit08 참고)             |
| **이벤트 핸들러** (`onClick` 등)                | **아니오**    | 브라우저가 호출. 렌더에 영향 없으므로 `try/catch` |
| **비동기 콜백** (`setTimeout`, `Promise.then`)  | **아니오**    | 렌더가 끝난 뒤 React의 호출 스택 밖에서 실행     |
| **서버 사이드 렌더링**                          | **아니오**    | 클라이언트 경계는 서버 렌더에 개입 못 함. 서버 API가 처리 |
| **경계 자신의 렌더**                            | **아니오**    | 자기 자신은 못 잡음 → 상위 경계로 전파           |

> ⚠️ "경계를 뒀으니 다 처리된다"는 착각이 가장 위험하다. **이벤트 핸들러와 비동기 요청**에서 나는 에러는 경계가 보지 못하므로 직접 처리해야 한다.

<br>

### 4. 에러 경계 배치 전략

| **배치 위치**            | **효과**                                      | **적합한 경우**              |
| ------------------------ | --------------------------------------------- | ---------------------------- |
| **루트 (App 바로 아래)** | 빈 화면 방지, 전역 fallback + 새로고침        | 모든 앱의 최후 방어선        |
| **라우트·페이지 단위**   | 한 페이지 오류가 헤더·내비게이션을 살려 둠    | 대부분의 앱                  |
| **위젯·카드 단위**       | 차트 하나가 죽어도 나머지 대시보드는 정상     | 독립적인 위젯이 많은 화면    |
| **너무 세밀하게**        | fallback이 곳곳에 흩어져 오히려 혼란          | 피할 것                      |

- **여러 층으로 중첩**하는 것이 일반적임. 안쪽 경계가 잡으면 바깥은 관여하지 않고, 안쪽이 없으면 바깥으로 전파됨
- 경계는 **Suspense 경계와 같은 단위**로 두면 자연스러움. "로딩 중"과 "실패"를 같은 영역에서 표현하기 때문

<br>

### 5. fallback 설계와 복구

### 5-1. fallback이 에러를 내면

경계는 **자기 자식**의 에러만 잡는다. fallback도 그 경계가 렌더하는 것이므로, fallback이 던진 에러는 **한 단계 위 경계**로 넘어간다. React 16 릴리스 글도 경계가 메시지 렌더에 실패하면 에러가 위쪽 가장 가까운 경계로 전파된다고 설명한다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/fe-react/unit09/fallback-fails.png" width="100%">

- 그래서 **루트 경계는 최후 방어선**이고, 루트 경계의 fallback이 터지면 막을 수단이 없음
- fallback은 **에러를 낼 수 없을 만큼 단순하게** 만듦. 정적 문구와 버튼 정도로 두고, 에러 난 데이터를 다시 읽거나 API를 호출하거나 전역 상태에 의존하지 않음. fallback이 원인 컴포넌트와 같은 데이터를 쓰면 같은 에러가 되풀이됨
- 위젯 단위 경계의 fallback은 조금 복잡해도 되지만, 그 바깥에 페이지·루트 경계가 한 겹 더 있어야 fallback 실패가 위에서 흡수됨

### 5-2. 복구(reset)

fallback만 보여주면 사용자는 새로고침밖에 할 수 없다. **복구 경로**를 함께 설계한다.

```tsx
// 방법 ①: key로 경계를 리마운트 → 내부 상태 초기화 (unit01의 key 원리)
function Page() {
  const [attempt, setAttempt] = useState(0);
  return (
    <ErrorBoundary
      key={attempt}
      fallback={<button onClick={() => setAttempt((a) => a + 1)}>다시 시도</button>}
    >
      <Feed />
    </ErrorBoundary>
  );
}
```

```tsx
// 방법 ②: react-error-boundary — resetKeys·onReset 제공
<ErrorBoundary
  FallbackComponent={({ error, resetErrorBoundary }) => (
    <div role="alert">
      <p>{error.message}</p>
      <button onClick={resetErrorBoundary}>다시 시도</button>
    </div>
  )}
  onReset={() => queryClient.invalidateQueries()}  // 서버 캐시도 갱신
  resetKeys={[userId]}                             // 바뀌면 자동 복구
>
  <Profile userId={userId} />
</ErrorBoundary>
```

- 복구 시 **원인이 된 데이터도 함께 무효화**해야 같은 에러가 반복되지 않음
- 라우트 이동 시 자동 복구되도록 `resetKeys`에 경로를 넣는 패턴이 흔함

<br>

### 6. 경계 밖의 에러 처리

### 6-1. throw할 것과 직접 처리할 것

경계는 **화면 단위 교체**라는 거친 도구다. 에러가 나면 그 아래 서브트리가 언마운트되므로 입력 중이던 폼 값 같은 하위 state가 사라지고, 스크롤·모달 같은 화면 상태도 잃을 수 있다. 모든 에러를 throw해서 경계에 맡기면 사소한 실패(입력 검증 실패, 저장 요청의 네트워크 오류)에도 사용자의 작업이 통째로 날아간다.

| **방식**                        | **에러 시 화면**              | **어울리는 에러**                          |
| ------------------------------- | ----------------------------- | ------------------------------------------ |
| **`try/catch` + 토스트·인라인** | 그대로 유지, 입력값 보존      | 예상 가능한 실패 (검증, 4xx, 네트워크)     |
| **상태·반환값** (`error` 상태)  | 해당 영역만 에러 표시         | 데이터 요청 실패 (재시도 버튼 제공)        |
| **throw → 에러 경계**           | 서브트리를 fallback으로 교체  | 화면 자체가 의미를 잃은 에러 (데이터 파손) |

> 💡 판단 기준은 **"이 에러가 났을 때 현재 화면을 계속 보여줘도 되는가"**다. 계속 보여줘도 되면 `try/catch`·상태로 UI를 유지하고, 보여주면 안 되면(데이터가 깨져 렌더 불가) 경계로 넘긴다.

예상 가능한 에러를 전부 경계에 맡긴 코드는 리뷰에서 이렇게 짚는다.

- 이 에러가 나도 화면을 유지할 수 있는가? 그렇다면 `catch`에서 사용자에게 알리고 입력값을 보존하게 바꾼다
- 경계에 도달하는 에러는 **예상하지 못한 것**이어야 한다. 예상 가능한 실패까지 경계로 보내면 진짜 버그가 같은 fallback에 묻혀 구분되지 않는다
- 에러 종류별 처리(재시도 가능 여부, 사용자 안내 문구)가 필요하면 경계가 아니라 호출 지점에서 처리한다

### 6-2. 이벤트 핸들러

```tsx
async function handleSubmit() {
  try {
    await saveOrder(cart);
    toast.success("저장되었습니다");
  } catch (e) {
    toast.error(e instanceof ApiError ? e.message : "알 수 없는 오류");
    reportError(e);  // UI 유지 + 로깅
  }
}
```

### 6-3. 비동기 에러를 렌더 에러로 승격시키기

비동기 에러가 "이 화면을 더 이상 보여줄 수 없는" 수준이라면, **상태에 담아 렌더 중 throw**해 경계로 넘길 수 있다.

```tsx
function Feed() {
  const [error, setError] = useState<Error | null>(null);
  useEffect(() => {
    load().catch(setError);  // 비동기 에러를 상태로 포착
  }, []);
  if (error) throw error;    // 렌더 중 throw → 가장 가까운 경계가 잡음
  // ...
}
```

- 서버 상태 라이브러리(unit04)는 이 패턴을 `throwOnError`(TanStack Query) 같은 옵션으로 제공함. 기본은 `error` 상태로 돌려주고(인라인 에러 표시), `true`나 함수가 `true`를 반환하면 경계로 보냄
- 데이터 요청 실패의 로깅은 컴포넌트마다 하지 않고 라이브러리의 전역 콜백에서 한다(unit04 참고)

> 서버 렌더 중 에러는 클라이언트 경계가 아니라 서버 렌더링 API(`renderToPipeableStream`의 `onError` 등)로 다룬다. `Suspense` 안쪽에서 난 에러는 서버가 fallback을 내보낸 뒤 클라이언트가 다시 렌더를 시도하고, 거기서도 실패하면 가장 가까운 에러 경계가 받는다. 스트리밍 SSR 자체는 unit08을 참고한다.
- React 19의 `use(promise)`는 거부된 Promise를 **가장 가까운 경계로 전파**하므로 별도 승격이 필요 없음. `use`는 내부적으로 throw로 Suspense와 연동되어 `try/catch`로 감쌀 수 없음

### 6-4. 전역 안전망

```typescript
window.addEventListener("error", (e) => reportError(e.error));               // 동기 예외
window.addEventListener("unhandledrejection", (e) => reportError(e.reason)); // 처리 안 된 거부
```

경계·`try/catch`를 빠져나간 것을 **로깅 목적**으로 잡는 마지막 층이다. UI 복구는 하지 못한다.

<br>

### 7. 개발·프로덕션에서의 관찰과 모니터링

React 공식 문서(`Component` 레퍼런스)에 따르면 `componentDidCatch`가 잡은 에러는 빌드에 따라 다르게 보인다.

| **환경**     | **경계가 잡은 에러**                                              |
| ------------ | ----------------------------------------------------------------- |
| **개발**     | React 18 이하는 `window`까지 버블링되어 `window.onerror`·`error` 리스너도 받음. React 19는 `console.error`로만 보고 |
| **프로덕션** | 버블링되지 않아 상위 핸들러는 경계가 잡지 않은 에러만 받음        |

- 그래서 **전역 리스너(6-4)는 경계가 잡은 에러를 프로덕션에서 보지 못한다**. 경계가 삼킨 에러는 경계 쪽에서 직접 보고해야 함
- 프로덕션 모니터링은 세 곳을 모두 연결함: 경계의 `componentDidCatch`(또는 React 19 `onCaughtError`), 잡히지 않은 렌더 에러용 `onUncaughtError`, 그리고 핸들러·비동기용 `catch`와 전역 리스너
- 리포트에 `info.componentStack`(`errorInfo.componentStack`)을 함께 보내면 어느 컴포넌트에서 났는지 추적할 수 있음

<br>

### 8. 면접·실무 체크포인트

| **질문**                                   | **핵심 답변**                                                                                   |
| ------------------------------------------ | ----------------------------------------------------------------------------------------------- |
| **경계가 없으면 왜 전부 언마운트하는가?**  | 일부만 남은 깨진 UI는 오조작을 부를 수 있음(예: 엉뚱한 사람에게 메시지 전송). 통째로 지우는 쪽이 낫다고 판단 |
| **경계가 못 잡는 것은?**                   | 이벤트 핸들러, `setTimeout`·Promise 등 비동기 콜백, SSR, 자기 자신의 에러                       |
| **모든 에러를 throw하면?**                 | 화면 단위로 교체되어 입력·맥락이 사라짐. 예상 가능한 실패는 `catch`·상태로 UI를 유지            |
| **fallback이 에러를 내면?**                | 한 단계 위 경계로 전파. fallback은 단순하게 두고 위에 경계를 한 겹 더 둠                        |
| **프로덕션 모니터링은?**                   | `onCaughtError`·`onUncaughtError`와 `catch`, 전역 리스너를 함께 연결                            |

- `use` 훅과 Suspense는 **unit08**, 서버 상태 에러 처리는 **unit04**를 참고할 것
