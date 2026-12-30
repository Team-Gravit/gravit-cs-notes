## 의존성 주입

**의존성 주입(DI, Dependency Injection)**은 객체가 필요한 협력 객체를 직접 만들지 않고 외부에서 받는 설계 원칙이며, **Hilt**는 안드로이드 컴포넌트의 생명주기에 맞춘 **표준 컨테이너·스코프**를 제공하는 Jetpack의 공식 DI 라이브러리다. 컴포넌트 계층과 스코프, `@Provides`와 `@Binds`, 한정자, ViewModel 주입, 오류 추적을 이해하면 "어디에 어떤 수명으로 객체를 둘 것인가"를 설계할 수 있다.

<br>

### 1. DI가 필요한 이유

- 클래스 안에서 `Retrofit.Builder()...build()`처럼 의존 객체를 직접 생성하면 **생성 방법·수명·교체**가 그 클래스에 묶임
- 테스트에서 네트워크를 가짜로 바꿀 수 없고, 같은 객체를 여러 곳에서 각각 만들어 메모리·설정이 중복됨
- DI는 **생성의 책임을 컨테이너로 옮기고** 클래스는 인터페이스에만 의존하게 만들어 결합도를 낮춤 (테스트 활용은 unit10 참고)

```kotlin
// 안티패턴: 의존성을 직접 생성 → 교체·테스트 불가
class UserRepository {
    private val api = Retrofit.Builder().baseUrl(BASE_URL)
        .build().create(UserApi::class.java)
}

// 개선: 생성자 주입 → 어떤 구현이든 밖에서 넣어 줄 수 있음
class UserRepository @Inject constructor(private val api: UserApi)
```

> 💡 Hilt는 컴파일 타임에 코드를 생성하는 **Dagger** 위에 안드로이드 전용 규칙(컴포넌트·스코프·진입점)을 얹은 것이다. 빌드 때 Dagger가 의존성 그래프를 검증하고 객체 생성 클래스를 만들기 때문에, 의존성 누락과 순환은 **빌드 시점**에 드러난다. 최근 Hilt 버전은 KSP로도 처리할 수 있다.

<br>

### 2. Hilt 컴포넌트와 스코프

### 2-1. 컴포넌트 계층 구조

Hilt는 안드로이드 클래스별로 **컴포넌트(컨테이너)**를 미리 정의해 두고, 자식 컴포넌트는 부모의 바인딩을 물려받는다. 모듈은 `@InstallIn(컴포넌트::class)`로 **어느 컴포넌트에 설치할지** 지정한다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/mobile-android/unit07/component-tree.png" width="100%">

그림에서 볼 것은 방향이다. 아래로 갈수록 수명이 짧고, 의존은 **자식 → 부모**로만 가능하다. 이 외에 `ViewComponent`(View 수명)와 `ViewWithFragmentComponent`가 더 있다.

<br>

### 2-2. 스코프와 컴포넌트 수명

| **스코프**                | **컴포넌트 수명**                                  | **추가 기본 바인딩**           |
| ------------------------- | -------------------------------------------------- | ------------------------------ |
| **`@Singleton`**          | `Application#onCreate` ~ 프로세스 종료             | `Application`                  |
| **`@ActivityRetainedScoped`** | 첫 `Activity#onCreate` ~ 마지막 `Activity#onDestroy` | `ActivityRetainedLifecycle` |
| **`@ViewModelScoped`**    | ViewModel 생성 ~ 소멸                              | `SavedStateHandle`, `ViewModelLifecycle` |
| **`@ActivityScoped`**     | `Activity#onCreate` ~ `onDestroy`                  | `Activity`, `FragmentActivity` |
| **`@FragmentScoped`**     | `Fragment#onAttach` ~ `onDestroy`                  | `Fragment`                     |
| **`@ServiceScoped`**      | `Service#onCreate` ~ `onDestroy`                   | `Service`                      |

- 각 컴포넌트는 **조상 컴포넌트의 기본 바인딩도 함께** 쓴다 (예: `ActivityComponent`에서 `Application` 주입)
- 표의 시점은 **컴포넌트**의 수명이다. 스코프를 붙이면 그 컴포넌트 인스턴스당 객체가 **한 번만** 만들어져 공유된다. `@FragmentScoped` 객체는 Fragment마다 따로다
- **스코프가 없는 바인딩**은 주입할 때마다 **새 인스턴스**를 만든다 (기본 동작)

회전 때 무엇이 바뀌는지는 `ActivityRetained`와 `Activity` 컴포넌트가 갈라지는 지점이다. ViewModel이 회전을 넘는 원리와 같다 (unit01 참고).

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/mobile-android/unit07/scope-rotation.png" width="100%">

```
@Singleton 캐시          : 앱 전체에서 C#1 하나 (어디서 주입받아도 같은 객체)
@ActivityScoped 프레젠터 : 회전 전 A#1 → 회전 후 A#2 (Activity 인스턴스마다 하나)
스코프 없는 포매터        : 주입하는 곳마다 F#1, F#2, F#3 ...
```

> ⚠️ **스코프는 필요할 때만 붙인다.** 무조건 `@Singleton`을 붙이면 상태가 있는 객체가 앱 전역에서 공유되어 상태 공유 버그가 생기고, 객체는 컴포넌트가 사라질 때까지 메모리에 남는다. 공식 문서는 스코프 사용을 최소화하라고 하며, 내부 상태가 있어 같은 인스턴스가 필요하거나, 동기화가 필요하거나, 생성 비용이 크다고 측정된 경우에 쓰는 것이 적절하다고 한다.

<br>

### 3. @Provides와 @Binds

| **항목**        | **@Provides**                                    | **@Binds**                           |
| --------------- | ------------------------------------------------ | ------------------------------------ |
| **용도**        | **생성 로직이 필요한** 객체 (빌더, 외부 라이브러리) | **인터페이스 ↔ 구현체 연결**         |
| **메서드 형태** | 본문이 있는 일반 함수                            | `abstract` 함수, 본문 없음           |
| **모듈 형태**   | `object` 모듈(권장) 또는 클래스                  | `abstract class` 또는 `interface`    |
| **매개변수**    | 필요한 의존성 여러 개                            | **정확히 1개**(구현체), 반환은 인터페이스 |

선택 순서는 ① 생성자에 `@Inject`를 붙일 수 있으면 **모듈 없이 생성자 주입**, ② 인터페이스 연결은 `@Binds`, ③ 빌더·서드파티·설정값은 `@Provides`다.

```kotlin
@Module
@InstallIn(SingletonComponent::class)
object NetworkModule {
    @Provides @Singleton
    fun provideOkHttpClient(): OkHttpClient =
        OkHttpClient.Builder()
            .addInterceptor(HttpLoggingInterceptor()).build()

    @Provides @Singleton
    fun provideUserApi(client: OkHttpClient): UserApi =  // 그래프에서 주입
        Retrofit.Builder().baseUrl(BASE_URL).client(client)
            .build().create(UserApi::class.java)
}

@Module
@InstallIn(SingletonComponent::class)
abstract class RepositoryModule {
    @Binds @Singleton
    abstract fun bindUserRepository(
        impl: DefaultUserRepository,
    ): UserRepository
}
```

<br>

### 4. 같은 타입이 여러 개일 때 — 한정자

같은 타입(`OkHttpClient`, `CoroutineDispatcher`)에 구현이 둘 이상이면 Hilt가 고를 수 없다. **한정자(`@Qualifier`)**를 만들어 **제공하는 쪽과 주입받는 쪽 양쪽에** 붙인다.

```kotlin
@Qualifier
@Retention(AnnotationRetention.BINARY)
annotation class IoDispatcher

@Module
@InstallIn(SingletonComponent::class)
object DispatcherModule {
    @Provides @IoDispatcher                  // 제공하는 쪽
    fun provideIoDispatcher(): CoroutineDispatcher = Dispatchers.IO
}

class DefaultUserRepository @Inject constructor(
    private val api: UserApi,
    @IoDispatcher private val io: CoroutineDispatcher, // 주입받는 쪽
) : UserRepository
```

한정자를 하나라도 쓰면 **그 타입의 모든 제공 경로에 한정자를 붙인다.** 한정자 없는 기본 구현을 남겨 두면 엉뚱한 구현이 주입되기 쉽다(공식 문서 권고).

| **항목**       | **`@Named("io")`**                      | **커스텀 `@IoDispatcher`**       |
| -------------- | --------------------------------------- | -------------------------------- |
| **정체**       | 문자열 값을 가진 표준(JSR-330) 한정자   | 직접 만든 `@Qualifier`           |
| **오타**       | 문자열이 다르면 바인딩 없음 오류로 나타남 | 컴파일 오류로 바로 잡힘          |
| **탐색·수정**  | 문자열 검색뿐                           | IDE 사용처 찾기·이름 변경 가능   |

**Dispatcher를 주입받는 이유**: `Dispatchers.IO`를 코드에 박아 두면 테스트에서 바꿀 수 없다. 주입받으면 테스트에서 `TestDispatcher`를 넣어 코루틴 실행 순서·시간을 제어하고(unit10 참고), 스레드 정책이 한 모듈에 모인다. 다만 테스트 대상인 Repository·UseCase 같은 클래스에만 필요하다. 모든 곳에 주입하면 한정자와 모듈만 늘어난다.

<br>

### 5. ViewModel 주입

### 5-1. @HiltViewModel의 동작

ViewModel은 시스템(`ViewModelProvider`)이 만들기 때문에 일반 생성자 주입이 안 된다. `@HiltViewModel`을 붙이면 Hilt가 **ViewModel용 팩토리를 생성**해, 생성 과정이 그래프에 연결된다.

1. `@AndroidEntryPoint` Activity·Fragment의 `by viewModels()`, 또는 Compose의 `hiltViewModel()`이 ViewModel을 요청
2. Hilt 팩토리가 **`ViewModelComponent`**를 만들고, 생성자 의존성을 그래프에서 채움 (`SavedStateHandle`은 이 컴포넌트의 기본 바인딩)
3. 만들어진 ViewModel은 `ViewModelStore`에 보관되어 회전을 넘음 (unit01 참고)

```kotlin
@HiltViewModel
class UserViewModel @Inject constructor(
    private val repository: UserRepository,
    savedStateHandle: SavedStateHandle,
) : ViewModel()

@AndroidEntryPoint
class UserActivity : AppCompatActivity() {
    private val viewModel: UserViewModel by viewModels() // 팩토리 불필요
}
```

- Compose의 `hiltViewModel()`은 기본적으로 `LocalViewModelStoreOwner`를 소유자로 삼는다. 내비게이션 목적지 안에서는 가장 가까운 `NavBackStackEntry`이므로, 화면마다 ViewModel이 따로 만들어진다. 부모 `NavBackStackEntry`를 인자로 넘기면 그 그래프 범위로 여러 화면이 공유한다 (unit08 참고)
- `@ViewModelScoped` 바인딩은 **ViewModel 인스턴스마다 하나**다. 다른 ViewModel은 다른 인스턴스를 받으므로, 여러 ViewModel이 공유하려면 `@ActivityRetainedScoped`나 `@Singleton`을 쓴다
- ViewModel은 Dagger에 직접 요청할 수 없고 `ViewModelProvider`로만 얻는다 (빌드 시 검사)

<br>

### 5-2. 런타임 값 넘기기 — SavedStateHandle vs @AssistedInject

화면 인자·아이템 ID처럼 **런타임에 정해지는 값**은 그래프에 없으므로 두 방식 중 하나로 받는다.

| **항목**              | **`SavedStateHandle`**                          | **`@AssistedInject`**                            |
| --------------------- | ----------------------------------------------- | ------------------------------------------------ |
| **값의 출처**         | 이미 핸들에 들어 있는 값 (내비게이션 인자 등)   | 호출 코드가 직접 넘기는 값                       |
| **동작**              | 기본 바인딩을 받아 키로 읽음                    | `@Assisted` 매개변수 + `@AssistedFactory`로 생성 |
| **프로세스 종료 후**  | 저장된 값이 복원됨 (unit01 참고)                | 저장되지 않아 사라짐                             |
| **고르는 기준**       | 화면 인자·ID는 **기본값**                       | 핸들에 안 담기는 값을 호출부가 넘겨야 할 때      |

```kotlin
// SavedStateHandle: 키로 읽는다 (타입 안전 경로는 unit08 참고)
private val userId: Long = checkNotNull(savedStateHandle["userId"])

// AssistedInject: 생성자에 @Assisted, 팩토리를 @HiltViewModel에 연결
@HiltViewModel(assistedFactory = UserViewModel.Factory::class)
class UserViewModel @AssistedInject constructor(
    @Assisted val userId: Long,
    private val repository: UserRepository,
) : ViewModel() {
    @AssistedFactory
    interface Factory { fun create(userId: Long): UserViewModel }
}

// Compose: creationCallback으로 팩토리를 받아 값을 넘긴다
val vm = hiltViewModel<UserViewModel, UserViewModel.Factory>(
    creationCallback = { factory -> factory.create(userId) },
)
```

- 콜백은 **처음 생성될 때만** 쓰인다. ViewModel이 살아 있는 동안 값이 바뀌어도 반영되지 않는다
- 팩토리에 Activity·Fragment·View처럼 ViewModel보다 수명이 짧은 객체를 넘기지 않는다

> 💡 `@HiltViewModel(assistedFactory = ...)`와 Compose의 `hiltViewModel()`에 `creationCallback`을 받는 오버로드는 최근 버전에서 지원된다. 이를 지원하지 않는 오래된 버전에서는 `SavedStateHandle`을 쓴다.

<br>

### 5-3. 직접 Factory를 쓰던 방식과 비교

| **항목**          | **직접 `ViewModelProvider.Factory`**             | **Hilt**                                             |
| ----------------- | ------------------------------------------------ | ---------------------------------------------------- |
| **팩토리 작성**   | ViewModel마다 `create()` 안에서 의존성을 직접 조립 | 생성자에 `@Inject`만 붙이면 팩토리가 생성됨          |
| **의존성 추가**   | 팩토리와 호출부를 함께 수정                      | 생성자 매개변수만 추가                               |
| **새로 생기는 제약** | 없음                                           | `@AndroidEntryPoint` 필요, `ViewModelComponent`와 부모의 바인딩만 주입 가능 (Activity·Fragment 불가) |

<br>

### 6. @EntryPoint — Hilt가 관리하지 않는 곳에서 꺼내 쓰기

`@AndroidEntryPoint`를 붙일 수 없는 클래스(Hilt가 직접 지원하지 않는 `ContentProvider`, 서드파티가 만드는 객체 등)는 필드 주입을 받을 수 없다. **`@EntryPoint`** 인터페이스를 정의하면 컴포넌트의 바인딩을 **직접 꺼내는 창구**가 된다.

```kotlin
@EntryPoint
@InstallIn(SingletonComponent::class)
interface AnalyticsEntryPoint { fun analytics(): AnalyticsTracker }

class ExampleContentProvider : ContentProvider() {
    override fun query(/* ... */): Cursor? {
        val ep = EntryPointAccessors.fromApplication(
            context!!.applicationContext,
            AnalyticsEntryPoint::class.java,
        )
        ep.analytics().log("query")
        return null
    }
}
```

- `@InstallIn`의 컴포넌트와 `fromApplication`·`fromActivity` 같은 접근자가 **일치**해야 한다
- 서비스 로케이터처럼 의존성이 코드에 숨으므로 주입이 불가능한 경계에서만 쓴다

> 💡 Worker는 `@HiltWorker` + `@AssistedInject` + `HiltWorkerFactory`로 주입한다 (백그라운드 작업은 common-aos unit06 참고).

<br>

### 7. 오류 추적 — Missing binding, 순환, 멀티 모듈

### 7-1. Missing binding

빌드 로그의 `[Dagger/MissingBinding]`은 "이 타입을 만드는 방법을 모른다"는 뜻이다. 에러에 나온 **타입**과 그 타입을 요구하는 **경로**를 읽고 아래 원인을 순서대로 확인한다.

| **원인**                              | **확인**                                  | **해결**                             |
| ------------------------------------- | ----------------------------------------- | ------------------------------------ |
| **인터페이스에 구현 연결이 없음**     | 에러의 타입이 interface인가               | `@Binds` 추가                        |
| **한정자 불일치**                     | 제공 쪽과 주입 쪽 한정자가 같은가         | 양쪽에 같은 한정자                   |
| **`@InstallIn`이 너무 좁음**          | 요구하는 쪽이 설치된 컴포넌트의 부모인가  | 모듈을 요구하는 쪽을 포함하는 컴포넌트로 이동 |
| **서드파티·빌더 객체에 `@Provides` 없음** | 클래스를 직접 소유하는가              | `@Provides` 추가                     |

`@InstallIn`은 이 바인딩을 쓰는 쪽 중 **가장 긴 수명**을 가진 컴포넌트에 맞춘다. 불일치가 어떻게 오류가 되는지는 아래와 같다.

```kotlin
@Module @InstallIn(ActivityComponent::class)
object UiModule { @Provides fun foo(): Foo = Foo() }

@Singleton
class Repo @Inject constructor(val foo: Foo)
// Singleton 쪽에서 Activity 바인딩 Foo가 안 보임
// → [Dagger/MissingBinding] Foo cannot be provided ...
```

### 7-2. 순환 의존성

A가 B를, B가 A를 생성자로 요구하면 `[Dagger/DependencyCycle]`로 빌드가 실패한다. `Lazy<B>`나 `Provider<B>`로 주입하면 생성이 `get()` 시점으로 미뤄져 **빌드는 통과**한다.

- 하지만 두 클래스가 서로를 알아야 하는 **설계는 그대로**다. 호출 순서에 따라 `get()` 시점의 상태가 달라지는 숨은 결합이 남는다. 스코프 없는 `Provider.get()`은 호출마다 새 인스턴스를 만든다
- 근본 해결은 **책임 분리**다. 둘이 함께 쓰는 로직을 제3의 클래스로 빼서 `A → C ← B`로 만들거나, 한쪽이 인터페이스·콜백만 받게 해 의존 방향을 한쪽으로 만든다

### 7-3. 멀티 모듈

Hilt의 코드 생성은 `Application`을 컴파일하는 Gradle 모듈에서 일어난다. 그래서 **앱 모듈이 모든 Hilt 모듈과 `@Inject` 클래스를 의존성(전이 포함)으로 가져야** 한다. 어떤 라이브러리 모듈이 앱 모듈의 의존성에 없으면 그 모듈의 `@Binds`는 그래프에 없어서 Missing binding이 난다. 모듈 간 바인딩이 안 보이면 먼저 앱 모듈의 의존성 선언을 확인한다.

<br>

### 8. 흔한 오해와 함정

| **흔한 오해**                              | **실제**                                                                    |
| ------------------------------------------ | --------------------------------------------------------------------------- |
| **스코프가 없으면 싱글턴이다**             | 스코프 없는 바인딩은 주입할 때마다 새로 만든다 (`@Provides` 본문도 그때마다 실행) |
| **Hilt는 런타임에 그래프를 해석한다**      | Dagger가 빌드 때 그래프를 검증하고 생성 코드를 만든다                       |
| **`@ViewModelScoped`는 ViewModel끼리 공유** | ViewModel 인스턴스마다 따로다. 공유는 `@ActivityRetainedScoped`·`@Singleton` |
| **Assisted로 넘긴 값도 프로세스 종료를 견딘다** | 저장되지 않는다. 복원이 필요하면 `SavedStateHandle`                     |

- **`@Singleton` 객체가 Activity Context를 보관**: 메서드 인자 등으로 받아 필드에 담으면 Activity가 종료돼도 싱글턴이 붙들어 누수된다(`@ActivityContext`로 주입하려 하면 7-1처럼 빌드 오류). `@ApplicationContext`를 쓴다
- **`@Binds` 메서드에 본문 작성 또는 매개변수 2개**: 컴파일 오류. 생성 로직이 필요하면 `@Provides`로 전환한다
- **스코프 없는 무거운 객체**(OkHttpClient, Room DB)를 매번 생성: 커넥션 풀·캐시가 분리된다. 이런 객체는 `@Singleton`이 적절하다
- **테스트에서 모듈 교체 누락**: `@TestInstallIn(replaces = [...])`으로 가짜 모듈을 설치해야 실제 네트워크를 타지 않는다 (unit10 참고)
