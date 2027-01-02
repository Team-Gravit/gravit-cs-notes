## Compose 부수효과 API

컴포저블 함수는 재구성(Recomposition)마다 다시 실행되고 실행 횟수·순서를 보장하지 않으므로, 네트워크 호출·리스너 등록·외부 객체 변경 같은 **부수효과(Side Effect)**를 본문에 직접 쓸 수 없다. Compose는 부수효과를 **컴포지션의 생명주기에 맞춰 안전하게 실행**하는 API(`LaunchedEffect`·`DisposableEffect`·`SideEffect` 등)를 제공하며, 상황에 맞는 것을 고르는 기준을 아는 것이 핵심이다.

<br>

### 1. 부수효과란 무엇이고 왜 문제인가

- **부수효과**: 컴포저블 함수 범위 밖에서 관찰되는 상태 변화 (API 호출, 로그 전송, 스낵바 표시, 콜백 등록, 전역 변수 변경)
- 컴포저블은 **멱등**해야 하고 언제든 다시 실행될 수 있으므로(unit02 참고), 본문에 쓴 부수효과는 재구성 횟수만큼 반복된다
- 컴포지션은 **취소·폐기**될 수도 있어(화면 이탈, 조건부 UI 제거), 정리 없이 시작한 작업은 누수나 죽은 화면 갱신으로 이어진다
- 해결책은 부수효과를 **컴포지션 진입·이탈 시점**과 **key 변경 시점**에 묶어 실행하는 것이다

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/mobile-android/unit05/effect-lifecycle.png" width="100%">

<br>

### 2. API 선택 기준

| **API**                    | **시작 · 정리 시점**                                   | **대표 용도**                       |
| -------------------------- | ------------------------------------------------------ | ----------------------------------- |
| **LaunchedEffect(key)**    | 진입·key 변경 시 시작 / 이탈·key 변경 시 코루틴 취소   | suspend 호출, 스낵바, 값 변경에 반응 |
| **DisposableEffect(key)**  | 진입·key 변경 시 실행 / 이탈·key 변경 시 `onDispose`   | 리스너·옵저버 등록과 해제           |
| **SideEffect**             | 성공한 재구성마다 실행 / 정리 없음                     | 외부 객체에 현재 상태 반영          |
| **rememberCoroutineScope** | 콜백에서 직접 `launch` / 이탈 시 스코프 취소           | 클릭 같은 이벤트 핸들러             |
| **produceState**           | `LaunchedEffect`와 같음                                | 외부 데이터 소스를 `State`로 변환   |

**suspend 호출 가능 여부**: `LaunchedEffect`(와 `produceState`)의 블록은 코루틴이라 가능하다. `rememberCoroutineScope`는 `scope.launch { }` 안에서 가능하다. `DisposableEffect`와 `SideEffect`의 블록은 코루틴이 아니므로 불가능하다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/mobile-android/unit05/effect-chooser.png" width="100%">

<br>

### 3. LaunchedEffect — 컴포지션에 묶인 코루틴

- 컴포지션에 **진입할 때** 코루틴을 시작하고, 컴포저블이 **이탈하면 자동 취소**된다
- `key`가 바뀐 채 재구성되면 실행 중인 코루틴을 취소하고 새 코루틴으로 다시 시작한다. 같은 key면 아무 일도 없다
- `suspend` 함수 호출, 스낵바 표시, 특정 값 변경에 반응하는 작업에 쓴다

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/mobile-android/unit05/key-restart.png" width="100%">

```kotlin
// 안티패턴: 본문에서 호출하면 컴파일되지 않는다 (showSnackbar는 suspend 함수)
@Composable
fun ProfileScreen(state: ProfileUiState, snackbarHostState: SnackbarHostState) {
    if (state.errorMessage != null) {
        snackbarHostState.showSnackbar(state.errorMessage)
    }
}

// 개선: 메시지가 바뀔 때 한 번 실행되고, 화면 이탈 시 취소된다
@Composable
fun ProfileScreen(state: ProfileUiState, snackbarHostState: SnackbarHostState, onErrorShown: () -> Unit) {
    LaunchedEffect(state.errorMessage) {
        val message = state.errorMessage ?: return@LaunchedEffect
        snackbarHostState.showSnackbar(message)
        onErrorShown()                       // 소비 후 상태를 비워 재표시 방지
    }
}
```

- `LaunchedEffect(Unit)`·`LaunchedEffect(true)`는 "호출 지점의 생명주기를 따른다"는 뜻이다. 앱 전체에서 한 번이 아니라 **컴포지션에 들어올 때마다** 실행되므로, 화면 복귀 시 다시 실행돼도 괜찮은 작업인지 확인한다

> ⚠️ key에 매 재구성마다 이전 값과 달라지는 값(매번 새로 만든 람다 등)을 넣으면 재구성마다 취소·재시작이 반복된다. key는 "이 값이 바뀌면 작업을 다시 해야 하는가"로 정한다.

<br>

### 4. DisposableEffect와 SideEffect

**DisposableEffect**는 등록과 해제가 짝을 이루는 작업(`LifecycleObserver`, 브로드캐스트 수신, 센서 리스너, 뒤로 가기 콜백)에 쓴다. 블록 마지막에 `onDispose { }`를 반드시 반환해야 하며, 이탈 시와 key 변경 시 호출된다.

```kotlin
@Composable
fun LifecycleLogger(lifecycleOwner: LifecycleOwner = LocalLifecycleOwner.current, onResume: () -> Unit) {
    val currentOnResume by rememberUpdatedState(onResume)   // 최신 람다를 항상 참조

    DisposableEffect(lifecycleOwner) {                      // lifecycleOwner가 바뀌면 해제 후 재등록
        val observer = LifecycleEventObserver { _, event ->
            if (event == Lifecycle.Event.ON_RESUME) currentOnResume()
        }
        lifecycleOwner.lifecycle.addObserver(observer)
        onDispose { lifecycleOwner.lifecycle.removeObserver(observer) }
    }
}
```

- `onDispose`를 빠뜨리면 빌드 오류가 나므로 정리 누락을 구조적으로 막아 준다
- 코루틴 스코프가 아니므로 내부에서 `suspend` 함수를 호출할 수 없다
- `lifecycleOwner`처럼 블록에서 쓰는 값을 key로 넣지 않으면, 값이 바뀌어도 효과가 재시작되지 않아 옛 객체에 등록된 채 남는다

**SideEffect**는 컴포지션이 **성공적으로 적용된 직후** 매번 실행되며 정리 개념이 없다. Compose가 관리하지 않는 외부 객체(분석 SDK 등)에 현재 상태를 반영할 때 쓴다. 본문에 직접 쓰면 성공이 보장되기 전에 실행될 수 있지만, `SideEffect`는 적용이 확정된 뒤에만 실행된다.

```kotlin
@Composable
fun AnalyticsUser(user: User, analytics: FirebaseAnalytics) {
    SideEffect { analytics.setUserProperty("userType", user.type.name) }
    ProfileContent(user)
}
```

> 💡 `SideEffect`는 "매번 실행"이 목적이므로 가볍고 멱등한 작업만 넣는다. 네트워크 요청처럼 무거운 작업이나 한 번만 해야 하는 작업은 `LaunchedEffect`로 옮긴다.

<br>

### 5. rememberCoroutineScope와 rememberUpdatedState

**rememberCoroutineScope**: `LaunchedEffect`는 컴포저블 본문에서만 호출할 수 있다. 클릭 같은 **콜백 안에서** 코루틴을 시작하려면 이 스코프를 쓴다. 컴포지션을 벗어나면 스코프가 취소되므로 죽은 화면을 갱신하지 않는다.

```kotlin
@Composable
fun ScrollToTopFab(listState: LazyListState) {
    val scope = rememberCoroutineScope()
    FloatingActionButton(onClick = {
        scope.launch { listState.animateScrollToItem(0) }   // 콜백에서 suspend 호출
    }) { Icon(Icons.Default.KeyboardArrowUp, contentDescription = "맨 위로") }
}
```

> ⚠️ 이 스코프의 작업은 컴포저블이 이탈하면 **함께 취소**된다. 화면이 사라져도 끝나야 하는 작업(저장·업로드·결제 요청)은 `viewModelScope`나 WorkManager에서 실행한다.

**rememberUpdatedState**: 오래 실행되는 효과 안에서 값이 바뀌어도 **효과를 재시작하고 싶지 않을 때** 쓴다. effect 블록은 시작 시점의 값을 캡처하므로, key에 넣으면 재시작되고 넣지 않으면 옛 값을 쓰는 딜레마가 생긴다. `State`로 감싸 두면 코루틴은 그대로 두고 호출 시점에 최신 값을 읽는다.

```kotlin
@Composable
fun SplashScreen(onTimeout: () -> Unit) {
    val currentOnTimeout by rememberUpdatedState(onTimeout)
    LaunchedEffect(Unit) {          // onTimeout이 바뀌어도 타이머는 재시작되지 않음
        delay(3_000)
        currentOnTimeout()          // 호출 시점의 최신 람다 실행
    }
}
```

<br>

### 6. State와 Flow 사이의 변환

| **방향**                      | **API**         | **쓰는 때**                                       |
| ----------------------------- | --------------- | ------------------------------------------------- |
| 외부 데이터 소스 → `State`    | `produceState`  | 콜백·suspend 결과를 컴포지션에서 읽고 싶을 때     |
| Compose `State` → `Flow`      | `snapshotFlow`  | `State` 변화에 Flow 연산자를 쓰고 싶을 때         |

<br>

### 6-1. produceState

외부 소스의 값을 `State<T>`로 바꿔 주는 효과다. 내부는 `remember { mutableStateOf(initialValue) }`로 State를 만들고, 그 값을 `LaunchedEffect(key)` 안에서 채우는 구조다. 따라서 key 규칙은 `LaunchedEffect`와 같다.

```kotlin
@Composable
fun loadUser(userId: String, repo: UserRepository): State<UiState<User>> =
    produceState<UiState<User>>(initialValue = UiState.Loading, userId, repo) {
        value = UiState.Loading                       // key가 바뀔 때 이전 값을 지우는 코드
        value = try { UiState.Success(repo.load(userId)) } catch (e: IOException) { UiState.Error(e) }
    }
```

- **key가 바뀌면** 진행 중인 producer 코루틴이 취소되고 새 key로 다시 시작된다. 이전 요청이 아직 진행 중이면 취소되어 결과가 반영되지 않는다
- 반환된 State는 `remember`로 보관되어 **key가 바뀌어도 초기화되지 않는다**. 새 결과가 오기 전까지 이전 key의 값이 남으므로, 위 코드처럼 producer 첫 줄에서 `Loading`으로 되돌린다
- 같은 값을 다시 대입해도 재구성은 일어나지 않는다 (State가 변경을 합쳐 전달한다)

`LaunchedEffect` 안에서 `remember { mutableStateOf(...) }`를 직접 갱신해도 같은 동작이다. `produceState`는 이 둘을 한 번에 묶어 State 생성 코드를 줄이고, 값을 쓰는 곳을 producer 안으로 한정한다. 다만 구성 변경 처리는 같은 한계를 가진다.

결과가 컴포지션에 묶여 화면 회전 때 다시 요청되므로, 이미지 로딩처럼 **그 컴포저블에만 속한 가벼운 단건 로딩**에 쓴다. 로딩·에러를 포함한 화면의 핵심 데이터는 ViewModel에서 불러 상태로 내려보낸다 (unit01 참고).

<br>

### 6-2. snapshotFlow

`snapshotFlow { }`는 블록 안에서 읽은 `State`를 기록하는 **콜드 Flow**다. 수집이 시작되면 블록을 실행해 값을 방출하고, 이후 읽은 State가 바뀌어 새 스냅샷이 적용될 때마다 블록을 다시 실행한다. 결과가 **이전 방출값과 같으면 방출하지 않는다** (`distinctUntilChanged`와 같은 동작).

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/mobile-android/unit05/snapshotflow-emit.png" width="100%">

- 블록은 읽기 전용 스냅샷에서 실행되어 State를 수정하면 예외가 난다. 변경이 빠르게 이어지면 중간 값을 건너뛸 수 있고 같은 입력에 여러 번 실행될 수도 있으므로, 블록은 부수효과 없이 멱등하게 쓴다

**`LaunchedEffect` 안에서 State를 직접 읽는 것과의 차이**: effect 블록의 State 읽기는 그 순간의 값을 한 번 읽을 뿐 변화를 구독하지 않는다. 값 변화에 반응하려면 그 값을 key로 넣어 코루틴 전체를 취소·재시작해야 한다. `snapshotFlow`는 코루틴을 한 번 시작해 두고 값이 바뀔 때마다 이어서 받으며, Flow 연산자(`debounce`, `filter`)를 쓸 수 있다.

예를 들어 스크롤 위치를 분석 이벤트로 보낸다면, 빠르게 스크롤할 때 `firstVisibleItemIndex`가 매 항목마다 바뀌어 이벤트가 쏟아진다. 값이 멈춘 뒤에만 보내도록 `debounce`로 걸러 낸다.

```kotlin
@OptIn(FlowPreview::class)
@Composable
fun TrackedList(listState: LazyListState, analytics: Analytics) {
    LazyColumn(state = listState) { /* ... */ }

    LaunchedEffect(listState) {
        snapshotFlow { listState.firstVisibleItemIndex }
            .distinctUntilChanged()
            .debounce(500)                                // 500ms 동안 새 값이 없을 때만 통과
            .collect { index -> analytics.logScrollPosition(index) }
    }
}
```

<br>

### 7. ViewModel 이벤트와 효과

스낵바·화면 이동 같은 일회성 이벤트는 효과 쪽에서 보면 "상태를 보고 한 번 처리한 뒤 비운다"로 다루는 것이 안전하다. 3절의 스낵바 코드가 이 방식이다. 메시지를 상태에 두고, `LaunchedEffect`가 표시한 뒤 `onErrorShown()`으로 ViewModel에 알려 비운다. 표시 도중 회전하면 `showSnackbar`가 취소되어 `onErrorShown()`이 호출되지 않지만, 메시지가 상태에 남아 있어 새 컴포지션이 다시 표시한다. 유실 대신 재표시로 가는 설계다.

`SharedFlow`·`Channel`로 이벤트를 보낼 때의 유실·중복 원인과 Lifecycle에 맞춘 수집 방식 비교는 **unit06**, 화면 이동 요청 처리는 **unit08**을 참고한다.

<br>

### 8. 흔한 오해

| **오해**                                  | **실제**                                                           | **이유**                                         |
| ----------------------------------------- | ------------------------------------------------------------------ | ------------------------------------------------ |
| `LaunchedEffect(Unit)`은 앱에서 한 번만 실행 | 컴포지션에 **들어올 때마다** 실행된다                              | key가 상수여도 효과는 호출 지점 수명을 따른다    |
| `rememberCoroutineScope` 작업은 끝까지 간다  | 컴포저블 이탈 시 **취소**된다                                      | 스코프가 컴포지션의 한 지점에 묶여 있다          |
| effect 안의 값은 항상 최신이다            | **시작 시점의 값**을 캡처한다                                      | key에 넣거나 `rememberUpdatedState`로 감싸야 한다 |

> ⚠️ **효과는 UI의 부속물이지 로직의 본체가 아니다**: 부수효과 API는 컴포지션 생명주기에 맞춰 무언가를 시작·정리하는 장치다. 무엇을 할지는 ViewModel·저장소 계층이 결정하고, 컴포저블은 그 결과를 그리는 데 집중해야 테스트와 재사용이 쉬워진다.

<br>

### 9. 정리

- 부수효과는 시작·정리 시점으로 API를 고른다: `LaunchedEffect`(코루틴), `DisposableEffect`(등록·해제), `SideEffect`(매 적용 후 동기화), `rememberCoroutineScope`(콜백)
- `produceState`는 외부 소스를 `State`로, `snapshotFlow`는 `State`를 Flow로 바꾼다
- 화면의 핵심 데이터는 ViewModel에서 불러오고, 일회성 이벤트는 UI 상태로 모델링한다 (수집 방식은 **unit06** 참고)
