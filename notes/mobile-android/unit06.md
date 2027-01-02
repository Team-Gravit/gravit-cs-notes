## 생명주기 인식 데이터 수집

ViewModel이 **StateFlow·SharedFlow**로 노출한 데이터를 UI가 수집할 때, 화면이 보이지 않는 동안에도 수집이 계속되면 배터리 낭비와 크래시가 생긴다. `repeatOnLifecycle`과 `collectAsStateWithLifecycle`은 **생명주기 상태에 맞춰 수집을 시작·중단**해 이 문제를 구조적으로 해결하는 Jetpack의 표준 도구다.

<br>

### 1. 왜 "생명주기 인식" 수집이 필요한가

`lifecycleScope.launch { flow.collect { } }`의 코루틴은 **Lifecycle이 DESTROYED가 될 때까지** 산다. 홈 버튼으로 `onStop`에 들어가도 수집이 계속되어, 보이지 않는 UI를 갱신하고 상위 데이터 소스(DB·위치 관찰 등)도 계속 동작한다. 수집 범위는 "컴포넌트가 살아 있는 동안"이 아니라 "**화면이 실제로 보이는 동안**"으로 좁혀야 한다.

LiveData는 생명주기를 **스스로 인식**해 STARTED 미만에서는 값을 전달하지 않지만, Flow에는 그런 개념이 없으므로 **수집하는 쪽이 범위를 맞춰야** 한다. LiveData 코드를 StateFlow로 옮길 때 달라지는 점은 다음과 같다.

| **옮길 때 달라지는 점** | **대응** |
| --- | --- |
| 자동 중단이 사라짐 | 수집을 `repeatOnLifecycle`·`collectAsStateWithLifecycle`로 감쌈 |
| StateFlow는 `equals`가 같은 값을 방출하지 않음 | 같은 값을 다시 넣어 이벤트처럼 쓰던 코드는 5번의 방식으로 바꿈 |
| StateFlow는 초기값이 필수 | 로딩 같은 초기 상태를 정의함 |
| 상위 스트림을 멈추는 시점을 직접 정해야 함 | `stateIn`의 `WhileSubscribed`로 지정 |

기존 LiveData 화면이 안정적으로 돌아간다면 일괄 변환할 이유는 없고, Compose·코루틴 중심으로 새로 쓰는 화면은 StateFlow가 맞다.

<br>

### 2. StateFlow와 SharedFlow

### 2-1. 두 Flow의 성격

StateFlow와 SharedFlow는 둘 다 **뜨거운(Hot) 스트림**이다. 구독자가 없어도 스트림이 활성 상태로 존재하고, 여러 구독자가 **같은 방출을 공유**한다. 수집할 때마다 처음부터 새로 실행되는 차가운(Cold) Flow와 달리, 수집자가 늘고 줄어도 스트림은 하나로 유지된다. 그래서 수집을 멈춘 동안에도 새 값은 계속 나올 수 있다.

| **항목** | **StateFlow** | **SharedFlow** |
| --- | --- | --- |
| **성격** | **상태** 보관 — 항상 현재 값이 있음 | **이벤트** 방송 — 값을 보관하지 않을 수 있음 |
| **초기값** | 필수 | 없음 |
| **새 구독자가 받는 값** | **최신 값 1개 즉시** | `replay` 개수만큼 (기본 0 → 없음) |
| **중복 값** | `equals`가 같으면 **방출 생략** | 모두 방출 |
| **버퍼·손실** | 최신 값만 유지 (중간 값은 건너뜀) | `extraBufferCapacity`·`onBufferOverflow`로 조절 |

공식 문서는 StateFlow를 `MutableSharedFlow(replay = 1, onBufferOverflow = DROP_OLDEST)`에 `distinctUntilChanged`를 적용한 것과 같게 동작한다고 설명한다. 느린 수집자는 빠른 갱신을 건너뛰고 **항상 가장 최근 값**만 받는다. 그래서 StateFlow는 화면 UI 상태, 로딩·에러 플래그, 목록처럼 "지금 값"이 중요한 데이터에 맞고, SharedFlow는 같은 이벤트를 여러 구독자에게 방송할 때 쓴다.

수집이 멈춘 동안 값이 여러 번 바뀌면 이 성질이 그대로 드러난다.

| **시점** | **StateFlow 값** | **UI가 받는 값** |
| --- | --- | --- |
| **STARTED** | A | A |
| **STOPPED 중 3번 변경** | B → C → D | 없음 (수집 취소) |
| **다시 STARTED** | D | **D만** (B·C는 보지 못함) |

화면 상태라면 최신 값 D만 그리면 충분해서 이 유실은 문제가 아니다. 하지만 **값 하나하나가 사건**이면 문제가 된다. 결제 완료 알림, 화면 이동 지시, 누적 집계, 분석 로그가 그렇다. 이런 값은 StateFlow의 중간 값으로 흘려 보내지 않고 5번의 방식으로 따로 다룬다.

<br>

### 2-2. ViewModel에서 노출하기

```kotlin
class ProductViewModel(repo: ProductRepository) : ViewModel() {

    val uiState: StateFlow<ProductUiState> = repo.observeProducts()
        .map<List<Product>, ProductUiState> { ProductUiState.Success(it) }
        .catch { emit(ProductUiState.Error(it.message ?: "오류")) }
        .stateIn(
            scope = viewModelScope,
            started = SharingStarted.WhileSubscribed(5_000),
            initialValue = ProductUiState.Loading,
        )
}
```

`map`에 타입을 명시한 이유는 `catch`가 `Error`를 내보내려면 흐름의 타입이 `Success`가 아니라 `ProductUiState`여야 하기 때문이다. 상위 스트림을 언제 켜고 끌지는 `started`가 정한다.

| **전략** | **시작** | **중단** |
| --- | --- | --- |
| **Eagerly** | 즉시 | 중단하지 않음 |
| **Lazily** | 첫 구독자가 생길 때 | 중단하지 않음 |
| **WhileSubscribed(5_000)** | 첫 구독자가 생길 때 | 구독자가 0명이 된 뒤 5초 후 |

"중단하지 않음"은 `viewModelScope`가 취소될 때까지 계속 돈다는 뜻이다. `WhileSubscribed(5_000)`은 화면 회전처럼 구독이 끊겼다가 곧바로 다시 붙는 경우에는 상위 스트림을 유지하고, 정말 백그라운드로 가면 멈춘다. 5초는 공식 문서가 구성 변경 대비로 쓰는 값이다. 대부분의 UI 상태에는 `WhileSubscribed`가 맞다.

<br>

### 3. repeatOnLifecycle — View 시스템의 표준 수집

`lifecycle.repeatOnLifecycle(STARTED) { }`는 생명주기가 **STARTED 이상이 될 때마다 블록을 새 코루틴으로 시작**하고, **STOPPED가 되면 취소**한다. 블록이 취소되면 상위 Flow 수집도 멈추므로 `WhileSubscribed`와 결합하면 데이터 소스까지 정리된다. 이 함수 자체는 `suspend` 함수라 호출한 코루틴을 바로 반환하지 않는다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/mobile-android/unit06/repeat-on-lifecycle.png" width="100%">

그림에서 볼 것은 두 가지다. 블록이 **onStart마다 새로 시작**하므로 재수집 때 StateFlow의 최신 값을 다시 받고, **onStop에서 취소**되므로 그 사이에는 수집이 없다.

```kotlin
override fun onViewCreated(view: View, savedInstanceState: Bundle?) {
    viewLifecycleOwner.lifecycleScope.launch {
        viewLifecycleOwner.repeatOnLifecycle(Lifecycle.State.STARTED) {
            launch { viewModel.uiState.collect { render(it) } }
            launch { viewModel.events.collect { handle(it) } }
        }
    }
}
```

`collect`는 끝나지 않는 suspend 함수라 Flow가 여러 개면 각각 `launch`로 감싸야 한다. 순차로 쓰면 두 번째는 시작되지 않는다. Flow가 하나면 `flow.flowWithLifecycle(lifecycle, STARTED)`로 줄여 쓸 수 있고, 내부는 `repeatOnLifecycle`이다.

> ⚠️ **`launchWhenStarted`는 쓰지 않는다**: STARTED 미만에서 코루틴을 **취소가 아니라 일시 중단**만 한다. 공식 문서도 `launchWhenX` 안에서 Flow를 수집하지 말고 `repeatOnLifecycle`을 쓰라고 경고한다. 일시 중단은 상위 Flow를 계속 살려 두어 백그라운드에서 새 값을 만들고 자원을 낭비할 수 있다.

<br>

### 3-1. Fragment에서는 viewLifecycleOwner

Fragment는 **뷰보다 오래 산다.** 백스택으로 가면 `onDestroyView`로 뷰만 파괴되고 인스턴스는 남으며, 돌아오면 `onViewCreated`가 다시 불려 새 뷰가 만들어진다. 수집의 수명이 Fragment(`lifecycleScope`, `this`)에 묶이면 뷰의 수명과 어긋난다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/mobile-android/unit06/fragment-view-lifecycle.png" width="100%">

| **상황** | **Fragment 기준 수집에서 생기는 일** |
| --- | --- |
| **뷰 파괴 후** | 수집 ①이 죽은 뷰를 참조한 채 계속 실행될 수 있음 → 뷰 트리 누수, 값이 오면 **죽은 뷰 접근 크래시**가 날 수 있음 |
| **복귀 후** | `onViewCreated`가 또 불려 수집 ② 추가 → **①·②가 동시에 수집**해 렌더링이 2번 일어날 수 있고, 이벤트면 스낵바·이동이 2번 처리될 수 있음 |
| **`repeatOnLifecycle`로 감싸도** | Fragment 기준 lifecycle이면 ①의 블록이 다시 STARTED에서 되살아나 같은 중복이 생길 수 있음 |

공식 예제는 `onViewCreated`에서 `viewLifecycleOwner`를 쓴다. `viewLifecycleOwner`는 뷰가 파괴될 때 함께 끝나므로 ①의 코루틴도 정리되고, 복귀하면 새 `viewLifecycleOwner`에서 ②만 시작된다.

`onDestroyView`에서 binding을 해제하는 것과도 짝을 이룬다. 수집을 Fragment 수명에 두면 해제된 binding을 읽다가 NPE가 날 수 있으므로 수집도 뷰 수명에 맞춘다 (common-aos unit05 참고).

<br>

### 4. Compose에서의 수집 — collectAsStateWithLifecycle

`collectAsState()`는 컴포지션에 있는 동안 계속 수집한다. **`collectAsStateWithLifecycle()`**(lifecycle-runtime-compose)은 내부적으로 `repeatOnLifecycle`을 사용해 기본값으로 STARTED가 되면 수집을 시작하고 STOPPED가 되면 멈춘다. 상태를 바꾸려면 `minActiveState`를 넘긴다.

| **API** | **수집 범위** | **적합한 환경** |
| --- | --- | --- |
| **collectAsState()** | 컴포지션에 있는 동안 항상 | 안드로이드 생명주기가 없는 멀티플랫폼 공통 코드 |
| **collectAsStateWithLifecycle()** | STARTED 이상 (변경 가능) | 안드로이드 앱의 기본 선택 |
| **repeatOnLifecycle + collect** | 지정한 상태 이상 | View 시스템(Activity·Fragment) |

상태는 `val state by viewModel.uiState.collectAsStateWithLifecycle()` 한 줄이면 된다. Flow로 이벤트를 받아야 하면 `LaunchedEffect`의 키에 `lifecycle`을 넣는다. `LocalLifecycleOwner`는 lifecycle-runtime-compose 2.8.0부터 `androidx.lifecycle.compose` 패키지에 있다. 키 없이 `Unit`을 쓰면 LifecycleOwner가 바뀌어도 수집이 재시작되지 않는다.

```kotlin
val lifecycle = LocalLifecycleOwner.current.lifecycle
LaunchedEffect(viewModel, lifecycle) {
    viewModel.events.flowWithLifecycle(lifecycle).collect { /* 처리 */ }
}
```

<br>

### 5. 일회성 이벤트 처리

스낵바·화면 이동처럼 **한 번만 처리할 이벤트**를 Flow로 보내면, 화면이 STOPPED인 동안 발행된 이벤트가 문제가 된다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/mobile-android/unit06/event-while-stopped.png" width="100%">

| **방식** | **STOPPED 중 이벤트** | **남는 위험** |
| --- | --- | --- |
| **SharedFlow(replay=0)** | 구독자가 없어 **버려짐** | 복귀해도 못 받음. `replay`를 늘리면 재구독 때 **중복 처리** |
| **Channel** | 버퍼가 있으면 보관했다가 복귀 시 전달 (버퍼 없는 RENDEZVOUS면 `send`가 수신자를 기다림) | 수신이 취소되는 순간 꺼낸 값이 사라질 수 있음. 여러 구독자에게 방송 불가 |
| **UI 상태** | 상태에 남아 있음 | 소비했다고 알리는 코드가 필요 |

최악의 경우 사용자가 보는 결과는 **결제 완료 안내가 안 뜨거나, 로그인 후 화면 이동이 일어나지 않는** 것이다. 앱은 정상인데 사용자만 결과를 모르는 상태가 된다. 공식 문서도 생산자(ViewModel)가 소비자(UI)보다 오래 살 때 Channel 같은 방식은 전달과 처리를 보장하지 않는다고 지적한다.

그래서 구글은 **ViewModel 이벤트를 항상 UI 상태 갱신으로 만들라**고 권장한다. 공식 문서가 내세우는 이점은 구성 변경 뒤에도 이벤트를 재현할 수 있고 UI 동작이 유실되지 않으며 단방향 데이터 흐름과 맞는다는 것이다. 이 보장은 **유실 방지**이고 **중복 방지가 아니다.** 아래 표처럼 소비 알림 전에 취소되면 같은 이벤트가 다시 처리될 수 있다. UI가 처리를 끝내면 ViewModel에 알려 상태를 비운다.

```kotlin
data class ProductUiState(
    val products: List<Product> = emptyList(),
    val userMessage: String? = null,
)

fun onMessageShown() { _uiState.update { it.copy(userMessage = null) } }
```

```kotlin
state.userMessage?.let { message ->
    LaunchedEffect(message) {
        snackbarHostState.showSnackbar(message)
        viewModel.onMessageShown()      // 표시 후 소비 알림
    }
}
```

상태 기반 방식에도 대가가 있다.

| **단점** | **내용** |
| --- | --- |
| **소비 누락** | 표시 도중 회전하면 `LaunchedEffect`가 소비 알림 전에 취소되어 **같은 메시지가 다시 표시될 수 있음** |
| **보일러플레이트** | 이벤트마다 상태 필드와 소비 함수가 필요함 |

프로세스 종료 뒤의 재현은 공식 문서에서도 선택 사항이다. saved state 모듈(`SavedStateHandle`, unit01 참고)에 상태를 저장할 때만 가능하며, 상태로 모델링한다고 자동으로 되지는 않는다.

<br>

### 6. 흔한 함정

코드 리뷰에서는 아래 패턴이 보이면 의심한다.

| **보이면 의심** | **고칠 방향** |
| --- | --- |
| `lifecycleScope.launch { x.collect {} }` 단독 | `repeatOnLifecycle`로 감쌈 |
| Fragment에서 `lifecycleScope` 사용 | `viewLifecycleOwner.lifecycleScope` |
| `onStart`·`onResume`에서 `repeatOnLifecycle` 호출 | `onCreate`·`onViewCreated`처럼 한 번만 불리는 곳으로 이동 |
| Compose의 `collectAsState()` | `collectAsStateWithLifecycle()` |
| `stateIn(Eagerly)` 남용 | `WhileSubscribed(5_000)` |

세 번째 항목은 공식 예제가 `onViewCreated`처럼 한 번만 불리는 곳에서 호출하는 방식을 따른 것이다. `repeatOnLifecycle`은 `suspend` 함수라 바로 반환되지 않으므로, 반복 콜백에서 호출하면 호출이 겹쳐 중복 수집이 될 수 있다.

<br>

### 7. 정리

- Flow는 생명주기를 모르므로 **수집하는 쪽이 STARTED 이상으로 범위를 좁힌다**. View는 `repeatOnLifecycle`(Fragment는 `viewLifecycleOwner`), Compose는 `collectAsStateWithLifecycle()`
- 상태는 StateFlow(`stateIn` + `WhileSubscribed(5_000)`), 이벤트는 SharedFlow·Channel의 유실·중복을 이해하되 가능하면 UI 상태로 모델링해 소비 후 비움
- ViewModel 자체의 수명은 **unit01**, Compose 부수효과 API는 **unit05**를 참고
