## 구성 변경과 상태 보존

화면 회전, 다크 모드 전환, 언어 변경 같은 **구성 변경(Configuration Change)**이 일어나면 시스템은 액티비티를 **파괴하고 다시 생성**한다. 이때 사용자가 입력한 값·스크롤 위치·네트워크 응답이 사라지지 않도록 상태를 어디에, 어떤 범위로 보존할지 결정하는 것이 이 유닛의 핵심이며, `savedInstanceState`·`ViewModel`·영속 저장소의 역할 분담을 정확히 이해해야 한다.

<br>

### 1. 구성 변경이란

**구성(Configuration)**은 화면 방향·크기·밀도, 로케일, 글꼴 크기, 다크 모드(uiMode), 키보드 상태 등 **리소스 선택에 영향을 주는 기기 환경**의 집합이다. 구성이 바뀌면 `res/values-land/`, `res/values-ko/`, `res/values-night/`처럼 **다른 리소스 세트가 적용**되어야 하므로, 시스템은 가장 확실한 방법인 **액티비티 재생성**을 택한다.

| **구성 변경 원인**       | **`configChanges` 값**                       | **기본 동작**                                  |
| ------------------------ | -------------------------------------------- | ---------------------------------------------- |
| **화면 회전**            | `orientation`, `screenSize`, `screenLayout`  | 재생성                                         |
| **다크 모드 전환**       | `uiMode`                                     | 재생성                                         |
| **언어 변경**            | `locale`, `layoutDirection`                  | 재생성                                         |
| **글꼴 크기 변경**       | `fontScale`                                  | 재생성                                         |
| **창 크기 변경**(멀티윈도우·폴더블) | `screenSize`, `smallestScreenSize`, `screenLayout` | 재생성                           |
| **키보드 연결·분리**     | `keyboard`, `keyboardHidden`                 | Android 16 이하는 재생성, **17(API 37)부터는 재생성 안 함** |

Android 17부터는 키보드·터치스크린·네비게이션 같은 변경이 재생성 없이 `onConfigurationChanged()`로 전달된다. 예전 동작이 필요하면 `android:recreateOnConfigChanges`로 직접 지정한다. 그래도 **회전·다크 모드·언어 변경은 여전히 재생성**이므로 상태 보존 설계는 그대로 필요하다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-aos/unit03/recreate-stages.png" width="100%">

그림에서 볼 것은 **액티비티만 A → B로 바뀌고 ViewModel은 같은 객체**라는 점이다. 호출 순서는 `onPause → onStop → onSaveInstanceState → onDestroy` 뒤에 `onCreate(savedInstanceState) → onStart → onRestoreInstanceState → onResume`이다.

> 💡 재생성은 "버그"가 아니라 **설계**다. `android:screenOrientation="portrait"`로 회전만 막아도 다크 모드·언어·창 크기 변경에서는 똑같이 재생성된다. 공식 가이드도 재생성을 피하려고 방향·크기를 제한하지 말라고 권한다. 근본 해결은 **상태를 액티비티 밖에 두는 것**이다.

<br>

### 2. 무엇이 사라지고 무엇이 남는가

재생성되면 액티비티 인스턴스와 그 멤버 변수는 사라진다. 같은 프로세스 안에서 일어나므로 프로세스에 속한 것은 남는다.

| **대상**                       | **회전 후**   | **이유**                                          |
| ------------------------------ | ------------- | ------------------------------------------------- |
| **액티비티 멤버 변수**         | 사라짐        | 새 인스턴스가 만들어지며 초기값으로 시작          |
| **`Application`·정적 변수**    | 유지          | 프로세스가 그대로                                 |
| **`ViewModel`**                | 유지          | `ViewModelStore`가 새 액티비티에 다시 연결        |
| **`android:id`가 있는 뷰 상태**| 자동 복원     | 시스템이 id를 키로 저장·복원 (2-1 참고)           |

멤버 변수에 상태를 두면 어떻게 되는지 값을 따라가 보자.

```kotlin
class CounterActivity : AppCompatActivity() {
    private var count = 0        // 안티패턴: 멤버 변수에 상태 저장
    // + 버튼 클릭 리스너: count++ 후 TextView에 표시
}
```

```
+ 버튼 3번   count: 0 → 1 → 2 → 3      화면 "3"
회전         액티비티 A 파괴, 액티비티 B 생성
B의 count = 0 (필드 초기값)             화면 "0"   ← 값 유실
```

<br>

### 2-1. 뷰 상태는 언제 자동으로 복원되는가

기본 `onSaveInstanceState()`는 뷰 계층을 돌며 각 뷰의 상태를 **뷰 id를 키로** 저장한다. 그래서 복원 여부는 뷰에 달려 있다.

| **경우**                                | **복원**   | **이유**                                         |
| --------------------------------------- | ---------- | ------------------------------------------------ |
| `android:id`가 있는 `EditText`·체크박스 | 된다       | 뷰가 스스로 상태를 내놓고, id가 저장 키가 된다   |
| `android:id`가 없는 뷰                  | 안 된다    | 저장할 키가 없어 건너뛴다                        |
| 직접 만든 커스텀 뷰의 필드              | 안 된다    | `onSaveInstanceState`·`onRestoreInstanceState`를 직접 구현해야 한다 |
| 액티비티·ViewModel의 필드               | 안 된다    | 뷰가 아니므로 3절의 전략이 필요하다              |

Compose에서는 `remember`로 만든 상태가 재생성 때 사라지고, `rememberSaveable`은 Bundle에 저장해 구성 변경과 프로세스 종료를 모두 넘긴다 (mobile-android unit03 참고).

<br>

### 3. 상태 보존 전략 3가지

| **전략**               | **살아남는 범위**                          | **담을 것**                          |
| ---------------------- | ------------------------------------------ | ------------------------------------ |
| **savedInstanceState** | 구성 변경 ✔ · 프로세스 종료 ✔ · 사용자 종료 ✘ | 스크롤 위치, 입력 중 텍스트, 선택 ID |
| **ViewModel**          | 구성 변경 ✔ · 프로세스 종료 ✘ · 사용자 종료 ✘ | 네트워크 응답, 목록, 화면 로직 상태  |
| **SavedStateHandle**   | 구성 변경 ✔ · 프로세스 종료 ✔ · 사용자 종료 ✘ | ViewModel 상태 중 복원이 꼭 필요한 값 |
| **영속 저장소**        | 모두 ✔                                     | 설정, 인증 토큰, 임시 저장 초안      |

<br>

### 3-1. savedInstanceState — 소량의 UI 상태

`onSaveInstanceState(outState: Bundle)`에 값을 넣으면 시스템이 보관했다가 `onCreate(savedInstanceState)`와 `onRestoreInstanceState()`로 돌려준다.

```kotlin
class CounterActivity : AppCompatActivity() {
    private var count = 0

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_counter)
        count = savedInstanceState?.getInt(KEY_COUNT) ?: 0   // 복원
        render()
    }

    override fun onSaveInstanceState(outState: Bundle) {
        super.onSaveInstanceState(outState)
        outState.putInt(KEY_COUNT, count)                    // 저장
    }

    companion object { private const val KEY_COUNT = "count" }
}
```

**범위와 한계**

- **복원되는 경우**: 구성 변경, 시스템이 프로세스를 종료한 경우. 시스템이 프로세스 밖에서 Bundle을 대신 들고 있기 때문이다
- **복원되지 않는 경우**: `finish()`로 끝나는 동작, 최근 앱 화면에서 스와이프, 설정에서 강제 종료, 기기 재부팅. 공식 문서는 이 경우 저장 기록도 함께 지워지며 사용자가 새 시작을 기대한다고 설명하되, 이 규칙에는 예외도 있다고 밝힌다
- **저장 시점**: 액티비티가 stop될 때 저장된다. 그 뒤에 바꾼 값은 다음 stop 때까지 저장되지 않는다
- **크기**: Bundle은 Binder로 시스템에 전달된다. Binder 트랜잭션 버퍼는 **약 1MB이고 프로세스의 진행 중인 모든 트랜잭션이 함께 쓴다**. 그래서 Bundle 하나가 1MB보다 작아도 `TransactionTooLargeException`이 날 수 있다

> ⚠️ 비트맵이나 수천 개의 리스트 아이템을 Bundle에 넣는 것은 대표적인 실수다. 공식 문서는 기본형과 `String` 같은 작은 객체만 넣고, ID처럼 **데이터를 다시 만들 열쇠**만 저장하라고 한다. 큰 데이터는 저장소에서 다시 읽는다. 직렬화는 구성 변경 중 메인 스레드에서 일어나므로 무거우면 프레임이 끊긴다.

<br>

### 3-2. ViewModel — 구성 변경을 넘어 살아남는 객체

`ViewModel`은 액티비티·프래그먼트의 `ViewModelStore`에 보관되어 **구성 변경 시 같은 인스턴스가 재사용**된다. 네트워크 응답, 목록 데이터, 화면 로직 상태를 담기에 적합하다.

```kotlin
class CounterViewModel(private val handle: SavedStateHandle) : ViewModel() {
    // 구성 변경 + 프로세스 종료 모두 복원: SavedStateHandle
    val count: StateFlow<Int> = handle.getStateFlow(KEY_COUNT, 0)

    fun increment() { handle[KEY_COUNT] = count.value + 1 }

    companion object { private const val KEY_COUNT = "count" }
}

// 액티비티: private val viewModel: CounterViewModel by viewModels()
// 버튼 → viewModel.increment(), 화면 ← viewModel.count 수집 (5절 참고)
```

- `ViewModel`은 **메모리에만** 있어 프로세스가 종료되면 사라진다. `SavedStateHandle`이 `savedInstanceState` 메커니즘을 ViewModel 안으로 끌어와 **두 경우를 모두** 커버한다
- `onCleared()`는 액티비티가 **구성 변경이 아닌 이유로 파괴될 때**(`finish()` 등) 호출되고, 회전 재생성 때는 호출되지 않는다

> ⚠️ **ViewModel에 Context·View를 넣지 말 것**: ViewModel은 액티비티보다 오래 살기 때문에 액티비티 Context나 뷰를 참조하면 파괴된 액티비티가 GC되지 못하는 **메모리 누수**가 된다 (unit05 참고). Context가 꼭 필요하면 `AndroidViewModel`의 Application Context를 쓴다.

<br>

### 3-3. 영속 저장소 — 앱을 껐다 켜도 남아야 하는 데이터

사용자 설정, 로그인 토큰, 작성 중인 글의 임시 저장본처럼 **앱 재시작 후에도 필요한 데이터**는 `DataStore`·`Room`·파일에 저장한다 (unit07 참고). 이 계층은 구성 변경과 무관하게 유지된다.

<br>

### 4. 구성 변경을 직접 처리하는 경우

매니페스트에 `android:configChanges="orientation|screenSize|..."`를 선언하면 해당 변경 시 재생성 대신 `onConfigurationChanged()`만 호출된다.

- **장점**: 비디오 플레이어·카메라 프리뷰·WebView처럼 재생성 비용이 큰 화면에서 끊김을 막는다
- **단점**: 리소스 한정자(가로 레이아웃, 야간 색상 등)가 자동 적용되지 않아 직접 뷰를 갱신해야 한다
- **한계**: 선언하지 않은 구성 변경(언어 등)과 프로세스 종료에서는 여전히 재생성된다. 공식 가이드도 재생성을 완전히 끌 수는 없다고 밝히므로 상태 보존을 회피하는 수단으로 쓰면 안 된다

<br>

### 5. 진행 중인 비동기 작업과 결과 전달

회전 시점에 네트워크 요청이 진행 중이라면 어디서 실행했는지가 갈린다.

| **실행 위치**                  | **회전하면**                                    |
| ------------------------------ | ----------------------------------------------- |
| **`lifecycleScope`(액티비티)** | 액티비티와 함께 취소되어 처음부터 다시 요청한다 |
| **`viewModelScope`**           | 계속 진행된다. ViewModel이 cleared될 때만 취소된다 |
| **앱이 죽어도 끝내야 하는 작업** | WorkManager (unit06 참고)                     |

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-aos/unit03/async-rotation.png" width="100%">

그림의 ③에서 UI는 통째로 바뀌지만 ②의 요청은 ViewModel 안에서 계속되고, ④의 결과는 state에 쌓인다. 새 액티비티는 ⑤에서 그 값을 받는다. **결과를 화면에 직접 꽂지 않고 state에 저장해 두기 때문에** 그 순간 화면이 재생성 중이거나 백그라운드여도 결과가 사라지지 않는다. `StateFlow`는 최신 값 하나를 들고 있다가 새로 수집을 시작하는 쪽에 바로 준다.

```kotlin
class ArticleViewModel(private val repo: ArticleRepository) : ViewModel() {
    val uiState: StateFlow<UiState> = flow { emit(UiState.Success(repo.fetch())) }
        .stateIn(
            scope = viewModelScope,
            started = SharingStarted.WhileSubscribed(5_000),
            initialValue = UiState.Loading
        )
}
```

`WhileSubscribed(5_000)`은 UI 수집이 끊겨도 5초 동안 상류를 유지한다. 회전처럼 짧은 공백에는 요청이 재시작되지 않고, 앱이 오래 백그라운드에 있으면 상류가 멈춘다.

**UI는 보이는 구간에서만 수집한다.** `lifecycleScope.launch { collect }`만 쓰면 `STOPPED`(백그라운드)에서도 수집이 이어져 위의 `WhileSubscribed`가 상류를 멈추지 못한다. `repeatOnLifecycle(STARTED)`나 Compose의 `collectAsStateWithLifecycle()`로 수집 구간을 생명주기에 맞춘다(mobile-android unit06 참고).

<br>

### 6. 일회성 이벤트를 상태로 보낼 때의 함정

토스트 표시나 화면 이동 같은 **일회성 이벤트**를 `message = "저장됨"` 같은 상태로 두고 비우지 않으면, 상태는 **값이 남아 있는 한 구독할 때마다 전달**되므로 회전 후 새 액티비티가 수집을 시작할 때 같은 토스트가 다시 뜬다. 공식 가이드는 이 이벤트를 `Channel`·`SharedFlow`로 따로 보내기보다 "보여 줄 메시지가 있다"는 UI 상태로 표현하고, 화면이 보여 준 뒤 ViewModel에 알려 값을 비우라고 권한다 (unit09 참고, Compose에서의 수집은 mobile-android unit06 참고).

<br>

### 7. 프로세스 종료 상황 테스트하기

회전은 쉽게 재현되지만 프로세스 종료 후 복원은 놓치기 쉽다. 개발 중에는 강제로 재현한다.

```bash
# 앱을 홈으로 보낸 뒤 실행 — 안전하게 죽일 수 있는 프로세스만 종료된다
adb shell am kill com.example.app
```

공식 문서는 `am kill`이 **사용자 경험에 영향이 없는(안전한) 프로세스만** 종료한다고 설명한다. 사용자에게 보이는 앱은 종료되지 않을 수 있으니 홈으로 보낸 뒤 실행한다. 개발자 옵션의 **"활동 유지 안함"**을 켜면 화면을 벗어날 때마다 액티비티가 파괴되어 복원 로직을 검증할 수 있다.

복원 후 `ViewModel`은 비어 있는데 `savedInstanceState`만 남아 있는 상황을 처리하지 않으면 **빈 화면이나 NullPointerException**이 발생한다.

> 💡 면접에서 "회전 시 데이터 유지 방법"을 물으면 ViewModel 하나만 답하기보다, **savedInstanceState(소량·프로세스 종료 대비) + ViewModel(대량·구성 변경 대비) + SavedStateHandle(둘의 결합)**의 역할 분담으로 답하는 것이 좋다.

<br>

### 8. 정리 — 면접·실무 체크포인트

| **질문**                                      | **핵심 답변**                                                                  |
| --------------------------------------------- | ------------------------------------------------------------------------------ |
| **savedInstanceState는 언제 복원되는가?**     | 구성 변경·시스템 프로세스 종료 시. 사용자가 직접 종료하면 복원 안 됨           |
| **savedInstanceState의 크기 제한은?**         | Binder 버퍼 약 1MB를 프로세스 전체가 공유한다. ID 같은 소량만 넣는다           |
| **ViewModel은 왜 회전에 살아남는가?**         | `ViewModelStore`에 보관되어 새 액티비티에 재연결되기 때문. 프로세스 종료는 못 막아 `SavedStateHandle`로 보완 |
| **진행 중인 요청은 어디서 돌려야 하나?**      | `viewModelScope`. 결과는 state에 저장하고 UI는 `repeatOnLifecycle`로 수집      |
| **토스트·이동 이벤트는 어떻게 전달하나?**     | 상태로 모델링하고 소비 후 비운다. 소비 처리 없는 상태는 회전 때 재발행된다     |
| **configChanges를 쓰면 안 되는 이유는?**      | 리소스 자동 적용이 끊기고, 프로세스 종료와 선언하지 않은 변경은 못 막는다      |

상태는 **수명과 크기**에 따라 나눠 둔다. 프로세스 종료까지 견뎌야 하는 작은 UI 상태는 `savedInstanceState`, 구성 변경만 넘기면 되는 큰 데이터는 `ViewModel`, 앱을 껐다 켜도 남아야 하는 데이터는 영속 저장소에 둔다.

프로세스가 언제 종료되는지, 그 우선순위는 **unit04**에서 이어진다.
