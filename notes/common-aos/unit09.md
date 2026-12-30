## 앱 아키텍처

안드로이드 앱은 화면이 수시로 파괴·재생성되고 (unit02·unit03 참고), 데이터는 네트워크·DB·메모리에 흩어져 있다. 구글은 이를 **UI·Domain·Data 세 레이어로 책임을 나누고**, 상태가 **단방향(Unidirectional Data Flow, UDF)**으로만 흐르게 하는 구조로 다루라고 권장한다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-aos/unit09/layer-dependency.png" width="100%">

<br>

### 1. 왜 레이어를 나누는가

| **문제**                                              | **레이어로 나누면**                                  |
| ----------------------------------------------------- | ---------------------------------------------------- |
| 액티비티·Fragment는 시스템이 언제든 파괴하는 "접착 코드"라, 로직과 데이터 접근을 두면 재생성 때마다 유실되고 테스트도 어렵다 | 로직을 수명이 긴 ViewModel·Repository로 옮긴다 |
| 프레임워크에 묶인 코드는 JVM 단위 테스트가 어렵다     | 안드로이드에 의존하지 않는 계층은 빠르게 테스트한다  |
| 네트워크 라이브러리·DB를 바꾸면 UI까지 고쳐야 한다    | 변경이 Data 레이어 안에서 끝난다                     |
| 화면 작업과 데이터 작업이 같은 파일에서 충돌한다      | 경계를 기준으로 동시에 작업한다                      |

> 💡 "MVVM·MVI·클린 아키텍처 중 뭘 쓰나요?"에 이름만 답하면 부족하다. 이름은 달라도 핵심은 같다 — **UI는 상태를 그리기만 하고, 상태는 한 곳(State Holder)에서 만들어지며, 데이터 접근은 Repository 뒤에 숨긴다**. 이 원칙을 말한 뒤 팀 규모에 맞게 Domain 레이어를 넣고 뺀다고 답하면 된다.

<br>

### 2. 레이어별 책임

| **레이어**   | **구성 요소와 책임**                                                                 | **몰라야 하는 것**           |
| ------------ | ------------------------------------------------------------------------------------ | ---------------------------- |
| **UI**       | Activity·Fragment·View가 상태를 그리고, **ViewModel**(상태 홀더)이 UiState를 만든다 | HTTP 코드, SQL, DTO          |
| **Domain**   | **UseCase**와 도메인 모델. 여러 Repository 조합·재사용 로직을 맡고, Data 레이어의 Repository를 호출한다 | 안드로이드 프레임워크        |
| **Data**     | **Repository**·DataSource(Remote: Retrofit / Local: Room·DataStore)·DTO·Entity: 단일 진실 공급원, 캐시, 오류 변환, 스레드 전환 | UI 상태, 화면 구조           |

레이어 경계의 본질은 "누가 무엇을 알아도 되는가"다. 위 표의 마지막 열이 그 답이어서, UI는 HTTP·SQL을 모르고 Data는 화면을 모른다. 의존 방향은 UI → Domain → Data 하나뿐이고 역방향 참조는 없다. Domain은 선택이라 없으면 UI가 Data를 직접 쓴다. Domain이 있어도 UI의 Data 직접 접근을 막을지는 팀이 정한다. 막으면 UI가 분석 로깅 같은 Domain 로직을 우회할 수 없지만, 단순 위임 UseCase가 늘어난다.

<br>

### 2-1. UI 레이어 — 상태 홀더로서의 ViewModel

ViewModel은 화면이 필요로 하는 **모든 상태를 하나의 `UiState`로 노출**하고, UI는 이를 관찰해 그리기만 한다. ViewModel은 **안드로이드 UI 클래스(View·Activity Context)를 참조하지 않는다.** ViewModel이 UI 클래스를 참조하면 누수(unit05 참고)가 생기고 테스트가 어려워진다. 공식 문서도 ViewModel이 `Context`·`Resources` 같은 생명주기 관련 참조를 들고 있으면 `ViewModelStoreOwner`보다 오래 살아 메모리가 샌다고 경고한다.

ViewModel은 구성 변경에는 살아남지만 프로세스가 죽으면 함께 사라진다. 그래서 UiState는 ViewModel에 두고, 검색어·선택한 item id처럼 상태를 다시 만들 작은 단서는 `SavedStateHandle`에, 잃으면 안 되는 데이터는 영속 저장소에 둔다 (unit03 참고).

<br>

### 2-2. Data 레이어 — Repository와 단일 진실 공급원

- **Repository**는 "어디서 왔든 이 데이터의 정답은 하나"라는 **단일 진실 공급원(SSOT)**을 제공한다. 보통 로컬 DB(Room)를 SSOT로 두고 네트워크는 DB를 갱신하는 수단으로 쓴다
- **DTO·Entity는 Data 레이어 안에서만** 쓰고, 밖으로는 **도메인 모델**로 변환해 내보낸다. 서버 필드명이 바뀌어도 UI 코드는 그대로다
- Repository는 `Dispatchers.IO` 전환과 예외 → 도메인 오류 변환 (unit08 참고)까지 책임져 호출자가 메인 스레드에서 안전하게 부르게 한다(**main-safe**)

<br>

### 2-3. Domain 레이어 — 언제 넣는가

Domain 레이어는 UseCase와 도메인 모델로 구성된다. 공식 가이드의 "domain layer"는 클린 아키텍처의 같은 이름과 뜻이 다르다. 여기서는 여러 곳이 쓰는 비즈니스 로직을 모으는 선택 계층이다.

- 여러 Repository를 조합하거나(사용자 + 주문 + 배송), 여러 ViewModel이 **같은 로직을 재사용**할 때 UseCase로 뽑는다
- Repository 메서드를 한 줄 호출만 하는 UseCase는 오버엔지니어링이다. **작은 앱은 Domain 레이어를 생략**해도 권장 아키텍처에 부합한다
- UseCase는 하나의 동작만 하고 변경 가능한 데이터를 들지 않는다. `operator fun invoke()` 형태로 두고 안드로이드 의존성 없이 유지하면 JVM에서 바로 테스트한다

<br>

### 3. 단방향 데이터 흐름(UDF)

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-aos/unit09/udf-loop.png" width="100%">

상태는 **위(상태 홀더)에서 아래(UI)로만**, 이벤트는 **아래에서 위로만** 흐른다. UI는 상태를 직접 바꾸지 않고 이벤트만 올리며, 상태를 바꾸는 곳은 ViewModel 하나다.

| **UDF가 막는 문제** | **이유**                                                                    |
| ------------------- | --------------------------------------------------------------------------- |
| **상태 불일치**     | 여러 곳이 뷰를 바꾸면 "스피너도 보이고 데이터도 보이는" 조합이 생긴다. 상태를 한 객체로 모아 한 번에 바꾸면 어긋날 일이 줄고, 로딩·성공·실패를 `sealed` 타입으로 나누면 그런 조합을 아예 만들 수 없다 |
| **디버깅 난이도**   | 상태 변화의 원인이 항상 "어떤 이벤트가 어떤 상태를 만들었나"로 추적된다     |
| **구성 변경 대응**  | UI가 재생성돼도 최신 UiState를 다시 그리면 되므로 복원 코드가 줄어든다      |

<br>

### 3-1. 안티패턴 → 개선

```kotlin
// 안티패턴: UI가 HTTP를 직접 부르고 뷰를 조각조각 갱신
binding.progress.isVisible = true
lifecycleScope.launch {
    try {
        val user = userApi.getUser(userId)
        binding.name.text = user.name
        binding.progress.isVisible = false
    } catch (e: IOException) {
        toast("네트워크 오류")   // progress를 끄는 것을 잊었다
    }
}
```

```kotlin
// 개선: 상태는 UiState 하나, 만드는 곳은 ViewModel
data class ProfileUiState(
    val isLoading: Boolean = false,
    val user: User? = null,
    val errorMessage: String? = null,
)

class ProfileViewModel(
    private val getUser: GetUserUseCase,
) : ViewModel() {
    private val _uiState = MutableStateFlow(ProfileUiState())
    val uiState = _uiState.asStateFlow()

    fun onLoad(userId: Long) {          // 이벤트: 위로
        _uiState.update {
            it.copy(isLoading = true, errorMessage = null)
        }
        viewModelScope.launch {
            val result = getUser(userId)    // Domain → Data
            _uiState.update {
                result.fold(
                    onSuccess = { u -> it.copy(isLoading = false, user = u) },
                    onFailure = { e ->
                        it.copy(isLoading = false, errorMessage = e.msg())
                    },
                )
            }
        }
    }

    fun onErrorShown() {                // 메시지를 보여 준 뒤 (4절)
        _uiState.update { it.copy(errorMessage = null) }
    }
}

// Fragment: 상태를 한 곳(render)에서만 그린다
viewLifecycleOwner.lifecycleScope.launch {
    viewLifecycleOwner.repeatOnLifecycle(STARTED) {
        viewModel.uiState.collect(::render)   // 상태: 아래로
    }
}
private fun render(state: ProfileUiState) {
    binding.progress.isVisible = state.isLoading
    binding.name.text = state.user?.name.orEmpty()
    binding.error.text = state.errorMessage
    binding.error.isVisible = state.errorMessage != null
}
```

값은 이렇게 바뀐다. 실패 분기의 `copy`가 오류 메시지와 함께 `isLoading`도 끄므로 스피너가 남지 않는다.

```
onLoad(7)      → isLoading=true,  user=null,  error=null
getUser 성공   → isLoading=false, user=User7, error=null
getUser 실패   → isLoading=false, user=null,  error="네트워크 오류"
```

<br>

### 4. 일회성 이벤트는 상태로 모델링한다

`StateFlow`는 **최신 상태 하나**만 유지한다. "토스트 띄우기"·"화면 이동" 같은 일회성 이벤트를 필드에 두고 지우지 않으면 회전 후 다시 그릴 때 또 발생한다. 그렇다고 `SharedFlow`·`Channel`로 따로 보내면 반대편 문제가 생긴다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-aos/unit09/event-lost.png" width="100%">

그림의 ③을 보자. `replay = 0`인 `SharedFlow`는 구독자가 없을 때 보낸 값을 저장하지 않고 잃는다. `Channel`도 공식 가이드는 "생산자(ViewModel)가 소비자(UI)보다 오래 살면 전달·처리가 보장되지 않는다"고 경고한다. 최악의 경우는 결제 성공 이벤트가 사라져 완료 화면으로 이동하지 못하는 것이다. 사용자는 결제 화면에 남아 결제 버튼을 다시 눌러 중복 결제를 할 수 있다.

공식 가이드는 **ViewModel에서 나온 이벤트는 항상 UI 상태 업데이트로 만들라**고 한다. 이렇게 하면 구성 변경 뒤에도 이벤트가 재현되고 UI 동작이 유실되지 않는다. 위 `ProfileUiState`라면 실패 메시지를 `errorMessage`에 담고, UI가 보여 준 뒤 `onErrorShown()`으로 상태를 비운다(소비). 공식 예제의 이름은 `userMessage`·`userMessageShown()`이다.

```kotlin
// Fragment: 메시지를 보여 준 뒤 ViewModel에 알린다
state.errorMessage?.let { message ->
    Snackbar.make(binding.root, message, LENGTH_SHORT).show()
    viewModel.onErrorShown()   // errorMessage = null 로 소비
}
```

| **비교**             | **Channel·SharedFlow**                  | **상태 필드(권장)**                          |
| -------------------- | --------------------------------------- | -------------------------------------------- |
| **구독자가 없을 때** | 유실될 수 있다                          | 상태에 남아 있다가 구독하면 그려진다         |
| **재생성·재구독**    | 이미 보낸 이벤트는 되살릴 수 없다       | 최신 상태를 다시 그려 재현된다               |
| **프로세스 종료 후** | 사라진다                                | `SavedStateHandle`에 담으면 재현할 수 있다   |
| **비용**             | 코드가 짧다                             | 상태 필드와 소비 함수가 필요하다             |

> ⚠️ 상태로 모델링하면 **소비 신호를 빼먹는 것**이 새 함정이다. `onErrorShown()`을 부르지 않으면 같은 메시지가 남아 회전할 때마다 다시 뜬다. 화면 이동도 `isUserLoggedIn` 같은 상태로 표현한다. 이동 전 화면이 백스택에 남으면 자동 이동이 반복되므로 "이미 이동했는가"를 UI 쪽 상태로 따로 들어야 한다. 소비자가 여럿이면 "정확히 한 번 전달"을 보장하기 어려워지므로 구조를 다시 보라는 것이 공식 가이드의 입장이다.

<br>

### 5. 흔한 경계 위반과 수정

| **위반**                                               | **문제**                                             | **수정**                                                      |
| ------------------------------------------------------ | ---------------------------------------------------- | ------------------------------------------------------------- |
| **ViewModel이 Retrofit·Room을 직접 호출**              | 캐시·오류 변환이 화면마다 중복, 테스트 시 실제 통신 | Repository를 주입받아 호출                                    |
| **DTO를 UI까지 전달**                                  | 서버 필드 변경이 UI 코드까지 전파                    | Data 레이어에서 도메인 모델로 매핑                            |
| **ViewModel이 Context·Resources·View 보관**            | 메모리 누수, JVM 테스트가 어려움                       | 문자열은 리소스 ID로 전달, 변환은 UI에서                      |
| **Fragment가 다른 Fragment의 ViewModel 상태를 직접 수정** | 상태 변경 지점이 분산                             | 공유 ViewModel(`activityViewModels`)에 이벤트로 전달          |
| **Repository가 UI 상태(로딩 여부)를 반환**             | Data 레이어가 화면을 알게 됨                         | Repository는 데이터·오류만, 로딩 표시는 ViewModel이 결정      |

레이어 간 의존은 **인터페이스**로 두고 구현체는 **의존성 주입(Hilt 등)**으로 조립하면 테스트에서 가짜(Fake) 구현으로 바꿔 끼우기 쉽다.

<br>

### 6. 모듈 분리 — 레이어를 Gradle 모듈로 굳히기

앱이 커지면 레이어·기능 경계를 Gradle 모듈로 올릴 수 있다. 공식 가이드는 **결합도는 낮게(모듈이 서로의 내부를 모른다), 응집도는 높게(한 모듈은 한 도메인)** 나누라고 한다. 전자책 앱이라면 책과 결제 코드를 한 모듈에 섞지 않는다.

| **모듈**          | **담는 것**                                         | **의존 대상**              |
| ----------------- | --------------------------------------------------- | -------------------------- |
| **`:app`**        | 진입점, 루트 내비게이션, 구현체 조립                | feature 모듈               |
| **`:feature:*`**  | 화면과 ViewModel (UI 레이어)                        | data 모듈                  |
| **`:data:*`**     | Repository(공개 API), DataSource(`internal`), 모델   | common 모듈(필요 시)       |
| **common(core)**  | 공통 UI·네트워크 클라이언트·유틸. 특정 레이어가 아님 | 없음                       |

UseCase를 `:domain` 모듈로 분리한다면 UseCase가 Repository를 쓰므로 **`:domain`이 `:data`에 의존**한다. 반대가 아니다. 모듈 의존이 한 방향이면 순환이 생기지 않는다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-aos/unit09/module-graph.png" width="100%">

<br>

### 6-1. 순환 의존과 feature 간 화면 이동

서로를 참조하는 순환 의존은 Gradle이 허용하지 않아 두 모듈이 직접 통신할 수 없다. 두 모듈이 서로의 내부를 많이 알아야 한다면 실제로는 한 모듈이라는 신호다. feature끼리 화면 이동이 필요하면 **내비게이션 그래프를 가진 `:app`이 중재**한다. 넘기는 값은 객체가 아니라 **id**이고, 받는 쪽은 id로 data 모듈에서 직접 읽어 SSOT를 지킨다.

```kotlin
// :app — 그래프를 가진 중재자가 id만 실어 이동시킨다
navController.navigate("checkout/$bookId")

// :feature:checkout — 인자를 SavedStateHandle로 받는다
class CheckoutViewModel(
    savedStateHandle: SavedStateHandle,
    private val bookRepository: BookRepository,
) : ViewModel()
```

<br>

### 6-2. 단일 모듈과 멀티 모듈

단일 모듈의 경계는 약속일 뿐이지만, 멀티 모듈은 `internal`·`private`로 모듈 밖 접근을 막아 경계를 강제하고 모듈별 소유자가 나눠 작업하기 쉽게 한다. 다만 프로젝트가 일정 규모 이상 커지지 않으면 이득이 없고, 너무 잘게 쪼개면 모듈마다 드는 부담이 커지며 너무 크게 두면 또 하나의 모놀리스가 된다.

> 💡 아키텍처 규칙은 "코드 줄 수를 늘리는 의식"이 아니라 **변경 비용을 줄이는 투자**다. 소수가 만드는 작은 앱은 화면 3개 수준이면 UseCase와 모듈 분리가 오히려 비용이다. 다만 **UiState 단일 객체와 Repository 경계**는 크기와 무관하게 처음부터 지킨다.
>
> 모듈은 그 뒤다. 빌드 시간이 개발을 막거나, 팀이 영역을 나눠 소유해야 하거나, 같은 코드를 다른 앱에서 써야 할 때 `:data`·`:feature` 순으로 분리하는 것을 권한다. 이 순서는 공식 규칙이 아니라 판단이다.

<br>

### 7. 정리 — 면접·실무 체크포인트

| **질문**                                         | **핵심 답변**                                                                         |
| ------------------------------------------------ | ------------------------------------------------------------------------------------- |
| **권장 아키텍처의 레이어와 역할은?**             | UI(상태 그리기·이벤트), Domain(재사용 비즈니스 규칙, 선택), Data(**SSOT**·캐시·오류 변환) |
| **ViewModel이 Context를 가지면 안 되는 이유는?** | 더 오래 살아 **누수**되고, 프레임워크 의존으로 JVM 테스트가 어렵다                    |
| **상태는 어디에 보관하나?**                      | UiState는 ViewModel, 복원 단서는 SavedStateHandle, 잃으면 안 되는 데이터는 영속 저장소 |
| **일회성 이벤트는 어떻게 보내나?**               | 상태 필드로 모델링하고 소비 후 비운다. 구독자가 없으면 Channel·SharedFlow는 유실될 수 있다 |
| **feature 모듈끼리 화면 이동은?**                | `:app`이 그래프로 중재하고 id만 전달한다. feature끼리 직접 의존하지 않는다            |
| **작은 앱에도 멀티 모듈을 쓰나?**                | 규모·빌드 시간·소유 분리 필요가 생길 때. 그 전에는 레이어 경계가 먼저다               |

단방향 흐름과 Domain 도입 기준은 2-3절·3절에서 다뤘다. 상태 보존은 **unit03**, 누수는 **unit05**, Data 레이어의 저장소·네트워크 구현은 **unit07·unit08**을 참고할 것.
