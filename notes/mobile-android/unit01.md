## ViewModel과 상태 보존

**ViewModel**은 화면(Activity·Fragment)보다 오래 살아남아 UI 상태를 보관하는 **생명주기 인식(Lifecycle-aware)** 컴포넌트다. 화면 회전 같은 구성 변경(Configuration Change)에서 상태를 지키고, 프로세스 종료까지 견뎌야 하는 값은 **SavedStateHandle**로 보완하는 것이 Jetpack 아키텍처의 출발점이다.

<br>

### 1. ViewModel이 필요한 이유

- Activity는 화면 회전·언어 변경·다크 모드 전환 같은 **구성 변경** 때 **파괴 후 재생성**된다 (Activity 생명주기 자체는 common-aos 챕터 참고)
- 멤버 변수에 둔 목록·입력값·네트워크 결과는 재생성과 함께 **모두 사라진다**
- 다시 요청하면 네트워크 낭비와 깜빡임이 생기고, 진행 중이던 작업은 죽은 Activity를 참조해 **메모리 누수**나 크래시로 이어진다
- ViewModel은 UI 컨트롤러와 **데이터 보관·비즈니스 로직을 분리**해 이 문제를 구조적으로 해결한다

```kotlin
// 안티패턴: Activity 필드에 상태 보관 → 회전마다 다시 로드
class UserActivity : AppCompatActivity() {
    private var users: List<User> = emptyList()

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        lifecycleScope.launch {
            users = repository.fetchUsers()
        }
    }
}
```

> 💡 "회전하면 왜 데이터가 사라지나요?"는 안드로이드 면접의 단골 질문이다. 답은 **Activity 인스턴스가 새로 만들어지기 때문**이며, 그래서 인스턴스와 무관한 보관소(ViewModel)가 필요하다는 흐름으로 설명하면 된다.

<br>

### 2. ViewModel의 수명

### 2-1. ViewModelStore와 소유자

ViewModel은 `ViewModelStore`라는 맵에 보관되고, 이 저장소를 가진 객체가 **ViewModelStoreOwner**다. `ComponentActivity`·`Fragment`·`NavBackStackEntry`가 직접 구현하고, ViewModel의 수명은 이 owner에 묶인다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/mobile-android/unit01/viewmodel-lifetime.png" width="100%">

그림에서 왼쪽 Activity는 회전 때 둘로 갈리지만 오른쪽 ViewModel은 하나로 이어진다. 이어지는 과정은 세 단계다.

1. 회전하면 Activity #1은 `onPause` → `onStop` → `onDestroy`를 거치고, 이때 `isChangingConfigurations`가 **true**다. 파괴되는 Activity가 `onRetainNonConfigurationInstance()`에서 ViewModelStore를 `NonConfigurationInstances`에 담아 둔다
2. 새 Activity는 `getLastNonConfigurationInstance()`로 그 Store를 받아 그대로 쓴다. 같은 키로 요청하면 기존 ViewModel이 나온다
3. `ON_DESTROY` 때 `isChangingConfigurations`가 **false**일 때만 `viewModelStore.clear()`가 호출되어 `onCleared()`가 실행된다 (사용자가 뒤로 가기, `finish()`)

Compose에서는 `viewModel()`·`hiltViewModel()`이 가장 가까운 `ViewModelStoreOwner`(보통 현재 Navigation 목적지, 없으면 Activity)를 찾아 같은 규칙으로 인스턴스를 재사용한다.

<br>

### 2-2. 생성과 정리

```kotlin
class UserViewModel(
    private val repository: UserRepository,
) : ViewModel() {

    private val _users = MutableStateFlow(emptyList<User>())
    val users: StateFlow<List<User>> = _users.asStateFlow()

    init {
        viewModelScope.launch {
            _users.value = repository.fetchUsers()
        }
    }

    override fun onCleared() {
        // 리스너 해제 등. viewModelScope는 자동 취소됨
    }
}
```

> ⚠️ ViewModel은 Activity보다 오래 살기 때문에 **Activity·View·Context를 필드로 잡으면 안 된다**. 회전 뒤에도 옛 Activity를 붙들어 메모리 누수가 생긴다. 앱 전역 Context가 꼭 필요하면 `AndroidViewModel`이나 Hilt의 `@ApplicationContext`를 사용한다.

<br>

### 3. 생성자 인자가 있는 ViewModel과 Factory

위 `UserViewModel`처럼 생성자에 Repository가 필요하면 `ViewModelProvider.Factory`로 만들어야 한다. Store에 넣고 꺼내는 일은 프레임워크가 하므로, 공식 문서도 **Factory 구현체만이 ViewModel을 올바른 스코프로 만들 수 있다**고 설명한다.

| **방식** | **결과** |
| --- | --- |
| `UserViewModel(repo)` 직접 호출 | 평범한 객체일 뿐 Store에 없다. 재생성마다 새로 만들어지고, `onCleared()`도 불리지 않는다 |
| Factory 없이 `viewModels()` | 기본 팩토리는 인자 없는 생성자, `SavedStateHandle`만 받는 생성자, `AndroidViewModel`의 `(Application)`·`(Application, SavedStateHandle)` 생성자만 안다. 다른 의존성이 있으면 Factory나 Hilt가 필요하다 |
| Factory를 넘긴 `viewModels { }` | 처음 요청할 때만 Factory가 호출되고, 이후엔 Store의 인스턴스가 반환된다 |

Factory 없이 인자 있는 ViewModel을 요청하면 화면을 열 때 `RuntimeException: Cannot create an instance of class ...`가 난다. 컴파일 오류가 아니라 **런타임 오류**이고, 원인(cause)은 맞는 생성자를 찾지 못한 `NoSuchMethodException`이다. 같은 owner에서 같은 클래스를 요청하면 같은 인스턴스가 나오므로(구분하려면 key를 직접 준다), 구성 변경 후 재생성 때는 Factory가 다시 불리지 않는다.

```kotlin
class UserViewModel(
    private val repository: UserRepository,
) : ViewModel() {
    companion object {
        val Factory = viewModelFactory {
            initializer {
                val app = this[APPLICATION_KEY] as MyApplication
                UserViewModel(app.userRepository)
            }
        }
    }
}

// Activity
private val viewModel: UserViewModel by viewModels {
    UserViewModel.Factory
}
```

`SavedStateHandle`도 함께 필요하면 `initializer` 안에서 `createSavedStateHandle()`로 만들어 넘긴다. 의존성이 늘 때마다 Factory를 직접 고치는 부담은 Hilt의 `@HiltViewModel`이 Factory 생성을 대신해 덜어 준다 (unit07 참고).

<br>

### 4. 같은 ViewModel 나눠 쓰기 — 스코프

같은 인스턴스를 받는 조건은 **같은 owner**, 같은 key다. `viewModels()`의 owner는 호출한 쪽(Fragment)이라 Fragment마다 다른 Store를 쓰고, `activityViewModels()`의 owner는 Activity라 모든 Fragment가 한 Store를 쓴다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/mobile-android/unit01/scope-sharing.png" width="100%">

| **얻는 방법** | **owner** | **폐기 시점** |
| --- | --- | --- |
| `viewModels()` | 호출한 Activity·Fragment | 그 owner가 완전히 제거될 때 |
| `activityViewModels()` | 호스트 Activity | `finish()` |
| `navGraphViewModels()`, Compose의 `viewModel(parentEntry)` | 그래프의 `NavBackStackEntry` | 그래프가 백스택에서 제거될 때 |

Activity 스코프로 공유하면 편하지만 **수명이 Activity와 같다**는 대가가 따른다.

| **부작용** | **원인** |
| --- | --- |
| **이전 상태가 남음** | Fragment가 사라져도 Activity가 살아 있는 동안 ViewModel이 유지되어, 다시 들어오면 이전 입력·선택값이 보인다 |
| **메모리 점유** | 쓰지 않는 화면의 데이터도 Activity 종료까지 남는다. 단일 Activity 앱이면 앱을 나갈 때까지다 |
| **상태 오염** | 여러 화면이 한 ViewModel을 건드리며 필드가 섞이고, 최악에는 이전 흐름의 값으로 새 요청을 보낸다 |

여러 단계 흐름(가입 1~3단계 등)만 공유하려면 그 흐름의 **네비게이션 그래프 스코프**가 맞다. 흐름을 벗어나 그래프가 백스택에서 빠지면 함께 폐기된다 (unit08 참고).

<br>

### 5. 코루틴 작업은 어떻게 되나 — viewModelScope

`viewModelScope`는 ViewModel이 clear될 때 취소되는 스코프다. 그래서 회전은 넘기고 종료에서 멈춘다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/mobile-android/unit01/rotation-work.png" width="100%">

그림에서 ③ 회전 뒤에도 ④ 작업이 이어지고, 결과는 `StateFlow`에 쌓였다가 새 Activity가 구독하는 순간 전달되는 것을 보면 된다. `init`에서 로딩하면 ViewModel이 만들어질 때 한 번만 시작되므로 회전해도 요청이 중복되지 않는다.

| **상황** | **viewModelScope 작업** | **이유** |
| --- | --- | --- |
| **화면 회전** | 계속 실행 | Store가 새 Activity로 넘어가 ViewModel이 clear되지 않음 |
| **뒤로 가기·`finish()`** | 취소 | `onCleared()`와 함께 스코프도 취소됨 |
| **프로세스 종료** | 함께 사라짐 | 코루틴은 프로세스 안에서만 돎 |

작업이 어디서 끝나야 하는지로 둘 곳을 고른다.

| **작업 성격** | **둘 곳** | **예** |
| --- | --- | --- |
| **화면을 위한 작업** | `viewModelScope` | 목록 로드, 검색 |
| **화면이 사라져도, 프로세스가 사는 동안 끝나야 함** | ViewModel보다 오래 사는 앱 범위 `CoroutineScope` (Application이나 DI 싱글톤이 보유) | 로컬 캐시 갱신 |
| **프로세스가 죽어도 끝나야 함** | **WorkManager** | 결제 결과 저장, 로그 업로드 |

ViewModel이 폐기된 뒤에도 끝나야 하는 작업을 `viewModelScope`에 맡기면 뒤로 가기 한 번에 취소된다. WorkManager는 작업을 내부 SQLite DB에 저장해 앱 재시작과 기기 재부팅 뒤에도 다시 예약하므로, 화면 수명과 무관하게 끝까지 실행해야 하는 작업에 맞다.

<br>

### 6. SavedStateHandle — 프로세스 종료를 견디는 상태

### 6-1. ViewModel만으로 부족한 경우

시스템이 메모리 확보를 위해 백그라운드 **프로세스를 종료**하면 ViewModel도 메모리와 함께 사라진다. 사용자가 돌아오면 Activity는 복원되지만 ViewModel은 초기 상태로 새로 만들어진다. 이때 쓰는 것이 `onSaveInstanceState()` 메커니즘이고, ViewModel에서 쓸 수 있게 감싼 것이 **SavedStateHandle**이다. 검색어 `"abc"`를 입력한 뒤의 변화를 따라가 보자.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/mobile-android/unit01/process-death-restore.png" width="100%">

②에서 ViewModel은 사라지지만 Bundle의 값은 남고, ③에서 새 ViewModel이 그 값을 읽어 `"abc"`를 되찾는다.

<br>

### 6-2. 사용 방법

```kotlin
class SearchViewModel(
    private val savedStateHandle: SavedStateHandle,
    private val repository: SearchRepository,
) : ViewModel() {

    val query: StateFlow<String> =
        savedStateHandle.getStateFlow(KEY_QUERY, "")

    fun onQueryChange(newQuery: String) {
        savedStateHandle[KEY_QUERY] = newQuery
    }

    companion object { private const val KEY_QUERY = "query" }
}
```

- 값은 `Bundle`에 담을 수 있는 타입(기본형·String·Parcelable·Serializable 등)만 저장된다
- Navigation 인자도 같은 핸들에 들어오므로 `savedStateHandle.get<Long>("userId")`처럼 **화면 인자를 읽는 용도**로도 쓴다 (unit08 참고)
- `savedStateHandle[KEY] = value`는 핸들의 맵에 기록하는 것이고, Bundle로 내보내는 시점은 시스템이 상태를 저장할 때다

> ⚠️ Compose에서는 Activity가 stop될 때 핸들의 값이 저장된다. stop 상태에서 쓴 값은 다시 `onStart` → `onStop`을 거쳐야 저장되므로, 백그라운드에서 갱신한 값은 프로세스가 먼저 죽으면 사라질 수 있다.

> 💡 개발자 옵션의 **"액티비티 유지 안 함"**을 켜면 화면을 떠날 때 Activity와 ViewModel이 파괴되어, 저장된 상태로 복원되는 흐름을 손쉽게 확인할 수 있다. 프로세스는 살아 있어 싱글톤은 남으므로, 실제 프로세스 종료는 `adb shell am kill`로 재현한다(common-aos unit03 참고). 회전 테스트만으로는 SavedStateHandle 누락을 잡지 못한다.

<br>

### 6-3. 상황별 생존 여부

| **상황** | **ViewModel** | **SavedStateHandle** |
| --- | --- | --- |
| **화면 회전** | **유지** | 유지 |
| **뒤로 가기·`finish()`** | `onCleared()` 후 폐기 | 폐기 |
| **백그라운드에서 프로세스 종료 후 복귀** | 새로 생성(초기화) | **Bundle에서 복원** |
| **강제 종료·최근 앱에서 제거·재부팅** | 폐기 | 폐기 (task 스택이 사라지므로 복원 불가) |

마지막 행은 사용자가 스스로 화면을 닫은 경우와 같이 복원하지 않는 것이 정상이다. 이때도 남겨야 하는 값은 영속 저장소(DB·DataStore)에 둔다.

<br>

### 7. 흔한 함정

- **큰 데이터를 SavedStateHandle에 저장**: Bundle 데이터는 Parcel로 직렬화되어 Binder 트랜잭션으로 프로세스 밖에 전달될 수 있고, Binder 트랜잭션 버퍼는 현재 **1MB이며 프로세스의 진행 중인 모든 트랜잭션이 공유**한다. 한 Bundle이 작아도 다른 트랜잭션과 합쳐 넘치면 `TransactionTooLargeException`이 난다. 목록 전체가 아니라 **ID·검색어·스크롤 위치** 같은 복원 키만 저장하고 데이터는 다시 불러온다
- **`init`에서 무조건 로딩**: 복원된 값이 있는데도 재요청하면 SavedStateHandle의 의미가 없다. 저장된 값으로 먼저 UI를 그리고 필요할 때만 갱신한다
- **Fragment·Activity 스코프 혼동**: 두 Fragment가 데이터를 공유해야 하는데 각자 `viewModels()`를 쓰면 서로 다른 인스턴스를 받는다 (4절)

> ⚠️ **ViewModel은 UI 상태의 보관소이지 영속 저장소가 아니다**: 앱을 껐다 켜도 남아야 하는 데이터는 Room·DataStore 같은 영속 계층에 두고, ViewModel은 그 데이터를 UI에 맞게 가공해 노출하는 역할에 집중한다.

<br>

### 8. 상태를 어디에 둘 것인가

| **저장 위치** | **생존 범위** | **적합한 데이터** |
| --- | --- | --- |
| **Composable·View 로컬** | 컴포지션에서 제거되거나 뷰가 재생성되기 전까지(`remember` 기준) | 드롭다운 펼침 여부 같은 순수 UI 일시 상태 |
| **ViewModel** | 구성 변경 이후까지 | 사용자 목록, 로딩 플래그, 비동기 결과 |
| **SavedStateHandle** | 프로세스 종료 이후까지 | 검색어, 선택한 탭, 화면 인자 등 소량의 복원 키 |
| **영속 저장소(Room 등)** | 직접 지우거나 앱을 삭제하기 전까지 | 작성 중인 글 초안, 오프라인 캐시 |

<br>

### 9. 정리

- 구성 변경 때 Activity는 재생성되지만 **ViewModelStore는 새 Activity로 넘겨져** ViewModel과 `viewModelScope` 작업이 이어진다. 소유자가 완전히 종료되면 `onCleared()`로 정리된다
- 인자 있는 ViewModel은 **Factory**(또는 Hilt)로 만들어야 Store에 등록된다. 같은 인스턴스를 나눠 쓰려면 **같은 owner**를 써야 하고, Activity 스코프는 수명이 길다는 대가가 있다
- 프로세스 종료는 ViewModel로 막을 수 없으므로 소량의 키 값은 **SavedStateHandle**에, 화면이 사라진 뒤에도 끝나야 하는 작업은 **WorkManager**에 맡긴다
- ViewModel에 상태를 두고 UI가 안전하게 구독하는 방법은 **unit06**, ViewModel 주입은 **unit07**을 참고한다
