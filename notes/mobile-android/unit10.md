## 테스트 가능한 구조

안드로이드 앱이 테스트하기 어려운 이유는 로직이 Activity·Context·네트워크·시간에 **직접 묶여 있기** 때문이다. ViewModel을 순수 Kotlin 단위 테스트로 검증하고, **의존성을 가짜(Fake)로 대체**하며, 느리고 불안정한 UI 테스트는 **꼭 필요한 범위로 제한**하는 것이 Jetpack 아키텍처가 지향하는 테스트 전략이다.

<br>

### 1. 안드로이드 테스트의 종류와 비용

| **종류**                      | **실행 환경**                         | **검증 대상**                                |
| ----------------------------- | ------------------------------------- | -------------------------------------------- |
| **로컬 단위 테스트**          | JVM (`src/test`)                      | ViewModel, UseCase, Repository, 순수 로직    |
| **로컬 UI 테스트**            | JVM + Robolectric (`src/test`)        | Compose 컴포저블 표시·상호작용               |
| **계측(Instrumented) 테스트** | 에뮬레이터·실기기 (`src/androidTest`) | 실제 기기 동작, Room 등 통합, 화면 흐름      |

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/mobile-android/unit10/test-pyramid.png" width="100%">

위로 갈수록 환경 준비가 무겁고 실패 원인이 많아진다. 공식 가이드도 같은 이유로 작은 테스트를 많이, 큰 테스트를 적게 두라고 한다.

> 💡 테스트 피라미드의 핵심은 **"논리는 아래에서, 화면은 위에서 최소한으로"**다. ViewModel에 로직이 모여 있으면 대부분의 시나리오를 JVM 단위 테스트로 수 초 안에 검증할 수 있다.

> 💡 Robolectric은 에뮬레이터 없이 JVM 안에서 안드로이드 환경을 흉내 내는 프레임워크다. 화면이 없고 일부 API는 부분 지원이다. edge-to-edge·picture-in-picture 같은 시스템 UI와 `WebView`가 걸린 테스트는 에뮬레이터·실기기에서 돌려야 한다.

<br>

### 2. 테스트 가능한 구조의 조건

| **조건**               | **막고 있는 것**                         | **해결**                                      |
| ---------------------- | ---------------------------------------- | --------------------------------------------- |
| **인터페이스 의존**    | 구현체(네트워크·DB)를 바꿀 수 없음       | DI로 주입, 테스트는 Fake 주입 (unit07 참고)   |
| **프레임워크 분리**    | `Context`·`Activity` 때문에 순수 JVM 테스트가 어려움 | 리소스는 ID로 넘기고 UI에서 해석              |
| **디스패처 주입**      | `Dispatchers.IO` 하드코딩은 제어 불가    | 생성자로 `CoroutineDispatcher`를 받음         |
| **시간·난수 주입**     | `System.currentTimeMillis()`는 결과가 매번 다름 | `Clock`을 주입해 결정적(Deterministic) 테스트 |
| **단방향 데이터 흐름** | 입출력이 흩어져 검증 지점이 불명확       | 이벤트 호출 → `StateFlow` 값 확인 (unit03·unit06 참고) |

```kotlin
// 안티패턴: 프레임워크·구현체·디스패처에 직접 결합 → JVM 테스트가 어렵고 대체 불가
class OrderViewModel(private val context: Context) : ViewModel() {
    private val api = RetrofitClient.orderApi                       // 싱글턴 구현체 직접 참조
    fun load() = viewModelScope.launch(Dispatchers.IO) { /* ... */ }
}

// 개선: 인터페이스·디스패처 주입, Context 제거
@HiltViewModel
class OrderViewModel @Inject constructor(
    private val repository: OrderRepository,                        // 인터페이스
    @IoDispatcher private val ioDispatcher: CoroutineDispatcher,    // Qualifier로 구분된 디스패처
) : ViewModel() {
    private val _uiState = MutableStateFlow<OrderUiState>(OrderUiState.Loading)
    val uiState: StateFlow<OrderUiState> = _uiState.asStateFlow()

    fun load(orderId: Long) = viewModelScope.launch(ioDispatcher) {
        _uiState.value = runCatching { repository.getOrder(orderId) }
            .fold({ OrderUiState.Success(it) }, { OrderUiState.Error(it.message ?: "오류") })
    }
}
```

<br>

### 2-1. 추상화의 범위 — 어디까지 쪼갤까

Hilt 공식 가이드에 따르면 생성자 주입 클래스는 Hilt 없이 생성자에 Fake를 넘겨 그대로 테스트한다. 그래서 인터페이스는 **테스트에서 바꿔 끼워야 하는 경계**에만 둔다.

| **구분**                                  | **예**                                      | **인터페이스**          |
| ----------------------------------------- | ------------------------------------------- | ----------------------- |
| **환경에 따라 결과가 달라지는 것**        | 네트워크, DB, 시간, 스레드, 연결 상태·클립보드 같은 플랫폼 서비스 | 둔다 |
| **입력이 같으면 결과가 같은 것**          | 매퍼, 포매터, 계산 함수, data class         | 두지 않고 직접 테스트   |

`Context`는 통째로 감싸지 않고 **필요한 기능 하나를 의도 이름으로** 좁게 뺀다. 예를 들어 `ConnectivityMonitor.isOnline`은 되지만 `ContextProvider.get()`은 `Context`를 이름만 바꿔 넘기는 것이다.

너무 잘게 쪼개면 구현이 하나뿐인 인터페이스와 Fake가 늘어 유지 비용이 커진다. 호출만 넘기는 계층이 쌓여 코드를 따라가기 어려워지고, 테스트도 결과 대신 "이 메서드를 불렀다"를 검증하게 된다.

<br>

### 2-2. 프레임워크 의존 처리 — 인터페이스 분리 vs Robolectric

| **기준**             | **인터페이스 분리**                    | **Robolectric**                              |
| -------------------- | -------------------------------------- | -------------------------------------------- |
| **실행**             | 순수 JVM, 가장 빠름                    | JVM + 안드로이드 환경 흉내                   |
| **적합한 상황**      | 새로 짜는 코드, 설계를 바꿀 수 있을 때 | 레거시, `Bundle` 등 안드로이드 클래스에 묶인 코드 |
| **비용**             | 인터페이스·Fake 작성                   | 설정·실행 시간, 화면 없음·일부 API만 지원    |

공식 가이드는 단위 테스트에서 Robolectric을 **최후 수단**으로 두고, 가능하면 리팩터링해 Robolectric 없이 테스트하라고 한다. 반대로 Compose 동작 테스트처럼 프레임워크와 함께 돌려야 하는 UI 테스트는 Robolectric이 잘 맞는다 (7번 참고).

<br>

### 3. ViewModel 단위 테스트

### 3-1. Dispatchers.Main 교체

- `viewModelScope`는 `Dispatchers.Main`을 사용하는데, JVM 테스트에는 안드로이드 메인 루퍼가 없어 교체를 빠뜨리면 **"Module with the Main dispatcher had failed to initialize" 예외**가 발생함
- `kotlinx-coroutines-test`의 `Dispatchers.setMain(테스트 디스패처)`로 교체하고 테스트 후 `resetMain()`함. 이를 JUnit Rule로 만들어 재사용하는 것이 관례임

```kotlin
class MainDispatcherRule(
    val dispatcher: TestDispatcher = UnconfinedTestDispatcher(),
) : TestWatcher() {
    override fun starting(description: Description) = Dispatchers.setMain(dispatcher)
    override fun finished(description: Description) = Dispatchers.resetMain()
}
```

<br>

### 3-2. 테스트 작성

```kotlin
class OrderViewModelTest {
    @get:Rule val mainDispatcherRule = MainDispatcherRule()

    private val fakeRepository = FakeOrderRepository()          // 가짜 구현 (5번 참고)
    private lateinit var viewModel: OrderViewModel

    @Before
    fun setUp() {
        viewModel = OrderViewModel(fakeRepository, mainDispatcherRule.dispatcher)
    }

    @Test
    fun `주문 조회 성공 시 Success 상태가 된다`() = runTest {
        fakeRepository.orders[1L] = Order(id = 1L, amount = 12_000)

        viewModel.load(orderId = 1L)

        assertEquals(OrderUiState.Success(Order(1L, 12_000)), viewModel.uiState.value)
    }
}
```

`runTest`는 가상 시간을 사용해 `delay`를 실제로 기다리지 않고 건너뛴다. 디바운스·타임아웃 로직도 수 ms 안에 검증할 수 있다. Flow의 여러 방출을 순서대로 검증할 때는 **Turbine**(`flow.test { awaitItem() }`)이 편리하다.

<br>

### 3-3. 테스트 디스패처와 구독 — 값이 안 바뀌는 두 가지 경우

두 디스패처는 코루틴을 실행하는 시점이 다르다. 같은 `load()`를 호출해도 단언 전에 무엇을 해야 하는지가 갈린다.

```
UnconfinedTestDispatcher   load() 호출 → 코루틴 즉시 실행 → uiState = Success   (바로 단언 가능)
StandardTestDispatcher     load() 호출 → 코루틴은 큐에 대기 → uiState = Loading  ← 여기서 단언하면 실패
                           advanceUntilIdle() → 큐 실행 → uiState = Success
```

`stateIn(WhileSubscribed)`로 만든 StateFlow는 **구독자가 있어야 상위 수집이 시작**된다. 구독 없이 `value`를 읽으면 초기값 그대로이므로, `backgroundScope.launch(UnconfinedTestDispatcher(testScheduler)) { viewModel.uiState.collect() }`로 구독을 먼저 건다. 디스패처를 넘기지 않으면 `runTest`가 수집 코루틴을 큐에 넣어 두므로 단언 전에 `runCurrent()`가 필요하다.

> ⚠️ `UnconfinedTestDispatcher`는 코루틴을 호출 즉시 현재 스레드에서 실행한다. 테스트는 간단해지지만, 실제 Main은 작업을 큐에 넣고 순서대로 실행하므로 두 실행 순서가 다르다. 동시성 순서 자체를 검증하려면 `StandardTestDispatcher` + `advanceUntilIdle()`로 스케줄링을 명시적으로 제어한다.

<br>

### 4. 계층별 테스트 경계

### 4-1. 어디까지 진짜로 두고 어디부터 가짜로 바꿀까

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/mobile-android/unit10/test-boundaries.png" width="100%">

각 계층 테스트는 **자기 로직만** 검증하고, 바로 아래 계층은 가짜로 바꾼다. ViewModel 테스트에서 Room까지 띄우면 실패했을 때 원인이 어느 계층인지 알 수 없다. 경계가 잘못 그어졌을 때는 테스트가 먼저 신호를 보낸다.

| **신호**                                         | **의미**                                           |
| ------------------------------------------------ | -------------------------------------------------- |
| 준비(모킹) 코드가 검증 코드보다 길다             | 한 클래스가 너무 많은 협력 객체에 의존한다         |
| 리팩터링만 했는데 테스트가 깨진다                | 결과 대신 내부 호출 순서·횟수를 검증하고 있다      |
| 같은 로직을 두 계층 테스트가 중복 검증한다       | 로직이 어느 계층 책임인지 정해지지 않았다          |
| ViewModel 테스트에서 DAO·DB 설정이 필요하다      | 계층을 건너뛰어 의존하고 있다                      |

UseCase(도메인 계층)는 **선택**이다. 전달만 하는 UseCase는 "Repository를 불렀다"를 검증하는 테스트만 남기므로, 여러 Repository를 조합하거나 여러 ViewModel이 재사용하는 로직이 생길 때 추가한다 (common-aos unit09 참고).

<br>

### 5. 의존성 대체 — Fake와 Mock

### 5-1. 선택 기준

| **항목**        | **Fake (가짜 구현)**                                | **Mock (MockK·Mockito)**                          |
| --------------- | --------------------------------------------------- | ------------------------------------------------- |
| **형태**        | 인터페이스를 **실제로 동작하는 단순 구현**으로 작성 | 라이브러리로 호출별 반환값·행동을 지정            |
| **검증 방식**   | 결과 상태 검증 (상태 기반)                          | 호출 여부·인자 검증 (행위 기반)                   |
| **재사용성**    | 여러 테스트에서 공유, 리팩터링에 강함               | 테스트마다 설정, 구현 세부에 결합되기 쉬움        |
| **적합한 대상** | Repository·데이터 소스 등 **핵심 협력 객체**        | 분석 SDK, 알림 등 **호출 자체가 결과**인 경우     |

```kotlin
// Fake: 인메모리 맵으로 동작하는 가짜 저장소. 실패 시나리오도 플래그로 제어
class FakeOrderRepository : OrderRepository {
    val orders = mutableMapOf<Long, Order>()
    var shouldFail = false

    override suspend fun getOrder(id: Long): Order {
        if (shouldFail) throw IOException("네트워크 오류")
        return orders[id] ?: throw NoSuchElementException("주문 없음: $id")
    }
}
```

> ⚠️ **"Mock이 더 정석"은 오해다**: 공식 테스트 더블 문서는 Fake를 **선호**한다고 하고, Mock으로 `verify(repository).getOrder(1L)`처럼 내부 호출을 검증하면 동작이 같아도 그 호출을 바꾸는 리팩터링에 테스트가 깨지기 쉽다.

<br>

### 5-2. Hilt 테스트에서 모듈 교체

실제 Hilt 그래프를 쓰는 테스트(`@HiltAndroidTest` + `HiltAndroidRule`)에서 일부 바인딩만 Fake로 바꿀 때는 `@TestInstallIn(components, replaces)` 모듈을 `test`·`androidTest`에 둔다. 해당 소스셋의 **모든 테스트**에 적용되며, 공식 가이드도 가능하면 이쪽을 쓰라고 한다. 클래스 하나만 다르게 바꾸는 `@UninstallModules`는 컴포넌트를 새로 만들어 빌드 시간을 크게 늘리므로 필요할 때만 쓴다 (비교는 unit07 참고).

```kotlin
@Module
@TestInstallIn(components = [SingletonComponent::class], replaces = [RepositoryModule::class])
abstract class FakeRepositoryModule {
    @Binds @Singleton
    abstract fun bindOrderRepository(impl: FakeOrderRepository): OrderRepository
}
```

<br>

### 6. 데이터 계층 테스트 — Room과 Retrofit

Repository 테스트에서는 DAO·API를 Fake로 바꿔 Repository 로직(캐시, 매핑, 오류 처리)만 검증한다. 그러면 **SQL과 JSON은 아무도 검증하지 않는다.** 그래서 DAO와 API 인터페이스 자체를 테스트하는 층이 따로 필요하다.

### 6-1. Room DAO — in-memory DB vs Fake DAO

| **방법**                | **검증하는 것**                                       | **놓치는 것**                               |
| ----------------------- | ----------------------------------------------------- | ------------------------------------------- |
| **in-memory DB 테스트** | `@Query` SQL, 제약 조건, 타입 변환, 관계 매핑, Flow 갱신 | 마이그레이션 (항상 최신 스키마로 새로 생성) |
| **Fake DAO**            | Repository가 DAO 결과를 올바르게 쓰는지               | SQL 오류, 쿼리·정렬 결과                    |

공식 가이드는 기기에서 `Room.inMemoryDatabaseBuilder`로 DB를 만들어 테스트하라고 하며, Activity가 필요 없어 UI 테스트보다 빠르다고 한다. Room 테스트에 Android Robolectric은 권장하지 않는다.

<br>

### 6-2. Retrofit — MockWebServer vs Fake API

| **방법**          | **검증하는 것**                                          | **놓치는 것**                       |
| ----------------- | -------------------------------------------------------- | ----------------------------------- |
| **MockWebServer** | 실제 HTTP 스택: 요청 경로·헤더·본문, JSON 직렬화, 상태 코드 | 실제 서버의 응답 변화               |
| **Fake API**      | Repository의 매핑·오류 처리                              | URL·직렬화·헤더 오류                |

MockWebServer는 `enqueue()`로 응답을 순서대로 준비하고 `takeRequest()`로 앱이 보낸 요청을 확인하는 스크립트 가능한 웹 서버다. 실제 HTTP 스택을 통과하므로 `@GET` 경로 오타나 JSON 필드 이름 불일치 같은 문제까지 잡힌다.

실무에서는 **병행**한다. API 인터페이스당 MockWebServer 테스트를 소수 두어 요청·응답 형태와 오류 코드 변환을 확인하고, Repository·ViewModel 테스트는 Fake API로 빠르게 많이 돌린다.

<br>

### 7. UI 테스트의 범위

### 7-1. Compose UI 테스트

- `createComposeRule()`로 **컴포저블만 단독 렌더링**해 검증함. Stateless 컴포저블은 상태를 직접 주입할 수 있어 ViewModel·내비게이션 없이 테스트 가능 (unit03의 호이스팅이 여기서 빛남)
- 노드는 텍스트·`contentDescription`·`testTag`로 찾고, `performClick()` 등으로 상호작용한 뒤 `assertIsDisplayed()` 등으로 검증함
- Robolectric은 `src/test`로 옮긴 UI 테스트를 JVM에서 실행한다. 버튼 클릭 뒤 UI가 바뀌는 **동작 테스트**는 충분한 정확도로 돌지만, 스크린샷은 기기마다 렌더링이 달라 정확도가 낮다

```kotlin
class OrderScreenTest {
    @get:Rule val composeRule = createComposeRule()

    @Test
    fun 에러_상태면_재시도_버튼이_보이고_클릭_시_콜백이_호출된다() {
        var retried = false
        composeRule.setContent {
            OrderScreen(state = OrderUiState.Error("오류"), onRetry = { retried = true })
        }

        composeRule.onNodeWithText("다시 시도").assertIsDisplayed().performClick()

        assertTrue(retried)
    }
}
```

<br>

### 7-2. 어디까지 UI 테스트로 검증할 것인가

| **검증 내용**                                  | **적합한 테스트**                     | **이유**                                   |
| ---------------------------------------------- | ------------------------------------- | ------------------------------------------ |
| **상태 → 화면 표시 매핑** (에러면 재시도 버튼) | Compose UI 테스트(Stateless 컴포저블) | 상태 주입만으로 빠르게 검증                |
| **사용자 입력 → 이벤트 콜백**                  | Compose UI 테스트                     | 상호작용 API로 직접 확인                   |
| **로딩·에러·성공 로직, 데이터 가공**           | ViewModel 단위 테스트                 | UI 없이 검증 가능, 훨씬 빠름               |
| **로그인 → 홈 → 결제 전체 흐름**               | 계측 E2E 테스트 (소수)                | 실제 통합 확인이 필요하지만 느리고 불안정  |
| **픽셀 단위 디자인 일치**                      | 스크린샷 테스트                       | 어설션으로 표현하기 어려운 시각적 회귀 감지 |

> ⚠️ **UI 테스트로 비즈니스 로직을 검증하지 않는다**: "할인 계산이 맞는지"를 화면의 텍스트로 확인하면 느리고 깨지기 쉽다. 계산은 ViewModel·UseCase 테스트에서, 화면은 "주어진 상태를 올바르게 보여 주는가"만 검증한다.

<br>

### 8. 흔한 함정

- **`Thread.sleep()`으로 비동기 대기**: 느리고 불안정함(Flaky). `runTest`의 가상 시간이나 Compose의 `waitUntil`을 사용함
- **테스트 간 공유 상태**: 싱글턴 Fake를 여러 테스트가 공유하면 순서에 따라 결과가 달라짐. `@Before`에서 매번 새로 만듦
- **private 함수 테스트 시도**: 리플렉션 대신 공개 입력(이벤트)과 출력(상태)으로 검증하도록 설계를 바꿈

<br>

### 9. 정리

- **환경에 따라 결과가 달라지는 경계에만** 인터페이스를 두고, 각 계층은 **바로 아래만 가짜로** 바꾼다. Fake 우선, Mock은 호출 자체가 결과일 때만 쓴다
- ViewModel 테스트는 `setMain` Rule + `runTest`로 JVM에서 실행하며, `StandardTestDispatcher`와 `WhileSubscribed`에서는 실행·구독을 직접 보장해야 한다
- SQL·JSON은 Fake로 검증되지 않으므로 in-memory DB와 MockWebServer 테스트를 소수 둔다
- 관련 설계 원칙은 **unit03(상태 호이스팅)**, **unit06(StateFlow)**, **unit07(Hilt)**를 참고할 것
