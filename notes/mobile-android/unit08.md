## Navigation과 화면 전환

**Navigation 컴포넌트**는 앱 내 화면 이동을 **그래프(Graph)와 백스택(Back Stack)**으로 모델링한다. Navigation 없이 Fragment 트랜잭션이나 Intent를 직접 관리하면 뒤로 가기 규칙·인자 전달·딥링크(Deep Link) 진입 경로를 화면마다 손으로 맞춰야 한다. Navigation은 이 셋을 일관된 규칙으로 다루게 해 준다. 백스택을 어떻게 다루느냐가 "로그인 후 뒤로 가면 로그인 화면이 다시 나오는" 류의 버그를 좌우하므로, `popUpTo`·`launchSingleTop`·`saveState`의 동작을 정확히 알아야 한다.

<br>

### 1. 구성 요소

| **구성 요소**         | **역할**                                                      | **Compose에서의 형태**                     |
| --------------------- | ------------------------------------------------------------- | ------------------------------------------ |
| **NavGraph**          | 모든 목적지(Destination)와 이동 경로의 집합                   | `NavHost { composable<Route> { } }`        |
| **NavHost**           | 현재 목적지를 화면에 표시하는 컨테이너                        | `NavHost(navController, startDestination)` |
| **NavController**     | 이동 명령을 받고 **백스택을 관리**하는 중심 객체              | `rememberNavController()`                  |
| **NavBackStackEntry** | 백스택의 한 항목. 인자·`SavedStateHandle`·ViewModel 저장소 보유 | `composable` 람다의 매개변수                |

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/mobile-android/unit08/backstack-structure.png" width="100%">

- 백스택 항목(`NavBackStackEntry`)이나 네비게이션 그래프를 ViewModel의 소유자로 삼을 수 있어, 그래프 단위로 ViewModel을 스코프해 목적지들이 공유할 수 있다 (unit01·unit07 참고)

<br>

### 2. 타입 안전 경로와 인자 전달

### 2-1. 경로 정의

Navigation **2.8.0**부터 문자열 경로(`"product/{id}"`) 대신 **`@Serializable` 클래스**로 목적지를 정의하는 타입 안전 API를 쓸 수 있다. 인자가 없으면 `object`, 있으면 `data class`로 선언한다.

```kotlin
@Serializable object Home
@Serializable object ProductList
@Serializable data class ProductDetail(val id: Long)

NavHost(navController, startDestination = Home) {
    composable<Home> { HomeRoute(
        onOpenList = { navController.navigate(ProductList) }) }
    composable<ProductList> { ProductListRoute(
        onClick = { navController.navigate(ProductDetail(it)) }) }
    composable<ProductDetail> { entry ->
        val route = entry.toRoute<ProductDetail>()  // 인자 복원
        ProductDetailRoute(productId = route.id)
    }
}
```

<br>

### 2-2. ViewModel에서 인자 읽기

인자는 `SavedStateHandle`에도 들어오므로 ViewModel이 `toRoute<T>()`로 직접 읽으면 UI가 인자를 다시 넘길 필요가 없다.

```kotlin
@HiltViewModel
class ProductDetailViewModel @Inject constructor(
    savedStateHandle: SavedStateHandle,
    repository: ProductRepository,
) : ViewModel() {
    private val productId =
        savedStateHandle.toRoute<ProductDetail>().id
    val product = repository.observeProduct(productId)
        .stateIn(viewModelScope,
            SharingStarted.WhileSubscribed(5_000), null)
}
```

> ⚠️ 인자로는 **ID 같은 작은 값만** 전달한다. 객체 전체를 넘기면 클 때 저장 상태(Bundle) 크기 제한에 걸리고, 원본이 갱신돼도 목적지는 옛 복사본을 본다. 목적지는 ID로 저장소에서 **다시 조회**한다.

<br>

### 3. 백스택 관리

### 3-1. 옵션 요약

| **옵션**                     | **하는 일**                                          | **대표 상황**           |
| ---------------------------- | ---------------------------------------------------- | ----------------------- |
| **popUpTo**                  | 지정 목적지 위의 항목을 제거한 뒤 이동               | 로그인·온보딩 완료      |
| **inclusive**                | popUpTo 대상 자신도 제거                             | 로그인 화면 자체를 없앨 때 |
| **launchSingleTop**          | 맨 위가 이미 같은 목적지면 새로 쌓지 않음            | 버튼 연타, 탭 반복 터치 |
| **saveState / restoreState** | 걷어낸 항목의 상태 저장 / 재진입 시 복원             | 하단 탭 전환            |
| **popBackStack()**           | 맨 위 제거. 이전 목적지로 이동했으면 `true`, 아니면 `false`(마지막 항목이면 Activity를 닫아 주지 않음, 3-5 참고) | 완료 후 이전 화면 복귀  |

<br>

### 3-2. popUpTo와 inclusive

`popUpTo<대상>`은 **대상 위에 쌓인 항목을 걷어낸 뒤** 새 목적지를 쌓는다. `inclusive = true`를 주어야 대상 자신까지 제거된다(생략하면 대상은 남는다). 대상 아래에 있는 항목(아래 예에서는 Splash)은 어느 쪽이든 스택에 그대로 남는다.

```kotlin
// 로그인 성공: 로그인 화면을 스택에서 제거
navController.navigate(Home) {
    popUpTo<Login> { inclusive = true }
}
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/mobile-android/unit08/popupto-inclusive.png" width="100%">

> 💡 "결제 완료 후 뒤로 가기를 눌렀을 때 결제 화면이 나오지 않게 하려면?"은 `popUpTo` + `inclusive`를 묻는 질문이다. 어느 목적지까지 걷어낼지를 그림으로 설명할 수 있어야 한다.

<br>

### 3-3. launchSingleTop

맨 위 항목이 이미 같은 목적지일 때만 새 항목을 쌓지 않는다. 버튼 연타로 같은 화면이 여러 장 쌓이는 것을 막는다. 스택 **중간**에 같은 목적지가 있는 경우까지 막아 주지는 않는다.

<br>

### 3-4. saveState와 restoreState — 하단 탭 전환

`popUpTo(시작 목적지) { saveState = true }`로 걷어내는 항목들의 백스택과 상태를 저장하고, `restoreState = true`로 그 탭에 돌아올 때 복원한다. 탭마다 독립된 백스택을 유지하는 방식이다.

```kotlin
fun NavHostController.navigateToTab(route: Any) =
    navigate(route) {
        popUpTo(graph.findStartDestination().id) {
            saveState = true     // 떠나는 탭의 스택 저장
        }
        launchSingleTop = true   // 같은 탭 반복 터치 시 중복 방지
        restoreState = true      // 돌아온 탭의 스택 복원
    }
```

<br>

### 3-5. 뒤로 가기가 비었을 때

`popBackStack()`은 공식 문서상 "하나 이상 제거했고 다른 목적지로 이동했을 때만" `true`를 반환한다. 딥링크로 직접 진입해 스택이 비어 있으면 `false`가 돌아오고, 이후 현재 목적지가 `null`이 되어 빈 화면만 보일 수 있다. 반환값이 `false`이면 시작 목적지로 이동하거나 Activity의 `finish()`를 호출한다.

<br>

### 4. 딥링크(Deep Link)

외부(브라우저·알림·다른 앱)에서 **URI로 앱의 특정 화면을 직접 여는** 기능이다. 목적지에 `navDeepLink`를 선언하면 URI의 경로·쿼리가 인자로 매핑된다.

```kotlin
composable<ProductDetail>(
    deepLinks = listOf(navDeepLink<ProductDetail>(
        basePath = "https://example.com/product")),
) { entry ->
    ProductDetailRoute(entry.toRoute<ProductDetail>().id)
}
```

```xml
<!-- 코드로 만든 그래프는 인텐트 필터를 직접 추가해야 함 -->
<activity android:name=".MainActivity" android:exported="true">
    <intent-filter android:autoVerify="true">
        <action android:name="android.intent.action.VIEW" />
        <category android:name="android.intent.category.DEFAULT" />
        <category android:name="android.intent.category.BROWSABLE" />
        <data android:scheme="https" android:host="example.com"
              android:pathPrefix="/product" />
    </intent-filter>
</activity>
```

### 4-1. 백스택 구성과 Back·Up

| **종류**       | **만드는 방법**                          | **백스택**                                      |
| -------------- | ---------------------------------------- | ----------------------------------------------- |
| **명시적**     | 앱 내부에서 `PendingIntent` (알림 등)    | 기존 스택을 비우고 시작 목적지부터 합성         |
| **암시적**     | 외부 URI + 매니페스트 `<intent-filter>`  | `FLAG_ACTIVITY_NEW_TASK` 여부에 따라 갈림       |

암시적 딥링크에서 **플래그가 있으면** 작업(task) 스택을 비우고 시작 목적지(중첩 그래프면 각 그래프의 시작 목적지)를 합성하므로 Back과 Up 모두 앱 안의 상위 화면으로 간다. **플래그가 없으면** 호출한 앱의 task에 머물러 **Back은 이전 앱으로**, **Up은 내 앱의 task를 새로 시작해 계층상 부모 목적지로** 보낸다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/mobile-android/unit08/deeplink-back-up.png" width="100%">

따라서 딥링크 화면에서 앱 밖으로 튕기거나 빈 화면이 나오지 않게 하려면 (1) 중첩 그래프로 부모·시작 목적지를 정의해 합성 스택이 의미 있게 만들어지게 하고, (2) 화면 안의 닫기 버튼은 `popBackStack()`의 반환값을 확인해 `false`면 시작 목적지로 이동하거나 `finish()`한다.

<br>

### 4-2. App Links와 외부 입력 검증

- **App Links**(Android 6 이상, Google 서비스가 있는 기기)는 `autoVerify="true"`와 웹사이트의 `assetlinks.json`으로 도메인 소유를 검증한다. 검증되면 시스템이 **선택 대화상자 없이** 바로 앱으로 보낸다. 검증이 없는 일반 딥링크는 사용자가 앱을 고르는 대화상자가 뜰 수 있다
- URI의 `{id}` 자리는 선언된 인자 이름·타입에 따라 매핑된다. 이 값은 외부 입력이므로 아래처럼 직접 검증한다

> ⚠️ **딥링크로 들어온 값은 외부 입력이다.** 아래 세 가지는 Navigation이 보장하지 않으므로 직접 처리한다.

| **위험**                    | **최악의 결과**                       | **방어**                                  |
| --------------------------- | ------------------------------------- | ----------------------------------------- |
| 존재하지 않는 ID            | 빈 화면·크래시                        | 조회 실패를 "없음" 상태로 표시            |
| 타인의 리소스 ID            | 권한 없는 데이터 노출                 | 서버·데이터 계층에서 인가 확인            |
| 범위를 벗어난 값            | 예외·비정상 쿼리                      | ViewModel에서 값 검증 후 사용             |

인증·인가 확인은 화면이 아니라 서버와 데이터 계층에서 수행한다. 로그인이 필요한 화면은 진입 시 로그인으로 보냈다가 복귀시키는 조건부 이동으로 처리한다.

<br>

### 5. 중첩 그래프와 ViewModel 스코프

관련 화면(회원가입 1·2·3단계)을 **중첩 그래프(`navigation<SignUpGraph>`)**로 묶으면 그래프 단위로 `popUpTo`할 수 있고, 외부에서는 그래프 하나로 진입하게 된다(그래프의 시작 목적지가 첫 화면). 그래프의 `NavBackStackEntry`를 소유자로 `hiltViewModel(parentEntry)`를 얻어 **여러 단계가 하나의 ViewModel을 공유**한다.

```kotlin
navigation<SignUpGraph>(startDestination = SignUpStep1) {
    composable<SignUpStep1> { entry ->
        val parent = remember(entry) {
            navController.getBackStackEntry<SignUpGraph>() }
        val vm: SignUpViewModel = hiltViewModel(parent)
        SignUpStep1Route(vm)
    }
}
```

| **스코프**           | **수명(일반적인 동작)**                | **잘못 잡으면**                                    |
| -------------------- | -------------------------------------- | -------------------------------------------------- |
| **화면(항목)**       | 해당 항목이 스택에 있는 동안           | 단계 간 입력 공유 불가, 단계마다 새 상태           |
| **그래프(NavGraph)** | 그래프가 스택에 남아 있는 동안         | 그래프가 스택에 남아 있으면 이전 입력이 잔존       |

- 스코프가 너무 좁으면 공유해야 할 상태가 사라지고, 너무 넓으면 끝난 플로우의 값이 재진입 때 남는다. 플로우를 완전히 벗어날 때 그래프 전체를 `popUpTo`로 제거해 상태를 비운다
- 이전 화면으로 **결과를 돌려줄 때**는 `previousBackStackEntry?.savedStateHandle["key"] = 결과`를 쓰되, 복잡하면 공유 ViewModel이나 저장소를 통한다

> ⚠️ `getBackStackEntry<SignUpGraph>()`는 그래프가 **현재 백스택에 없으면 `IllegalArgumentException`**을 던진다. 그래프 밖 화면에서 호출하지 않고, `remember(entry)`로 감싸 재구성마다 재조회하지 않게 한다.

<br>

### 6. 화면 전환 시 생명주기

Navigation에서 A→B로 이동하면 A는 **백스택에 남지만 화면에서는 내려간다**. Fragment 구조에서는 A의 View만 파괴되고 Fragment 객체와 ViewModel은 유지되며, 돌아오면 View가 새로 만들어진다. 그래서 옵저버는 `viewLifecycleOwner`로 구독하고 바인딩은 해제해야 한다 (common-aos unit02 참고). 돌아왔을 때 입력·스크롤이 초기화되지 않게 하려면 상태를 ViewModel·`SavedStateHandle`에 보관한다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/mobile-android/unit08/view-vs-viewmodel.png" width="100%">

<br>

### 7. 전환 애니메이션

화면 전환 효과는 `NavHost`의 전환 파라미터로 지정한다. 이 노트의 핵심은 효과 자체보다 전환 중 입력 처리다.

**전환 중 입력 문제**: 전환 도중 버튼을 연타하면 `navigate()`가 연속 호출되고, 뒤로 가기를 연타하면 `popBackStack()`이 두 번 실행돼 의도보다 많은 화면이 제거된다(반환값 처리는 3-5).

| **문제**               | **방지**                                                       |
| ---------------------- | -------------------------------------------------------------- |
| 같은 화면 중복 이동    | `launchSingleTop = true`                                       |
| 다른 목적지로 이중 이동 | 클릭 시 `entry.lifecycle.currentState == RESUMED`일 때만 이동  |
| 뒤로 가기 연타         | 같은 RESUMED 검사, `popBackStack()` 반환값 확인                |

<br>

### 8. 흔한 함정

| **함정**                                  | **결과 · 해결**                                                 |
| ----------------------------------------- | --------------------------------------------------------------- |
| NavController를 컴포저블에 전달           | 미리보기·테스트 곤란. 화면은 콜백만 받음 (unit10 참고)          |
| 컴포저블 본문에서 `navigate` 호출         | 재구성마다 반복 이동. 콜백·`LaunchedEffect`에서 호출 (unit05)   |
| 탭 이동에 `saveState`·`restoreState` 누락 | 걷어낸 탭의 스택·상태가 저장·복원되지 않음. `launchSingleTop`이 없으면 같은 탭 재선택 시 맨 위에 중복될 수 있음 |

<br>

### 9. 정리

- Navigation은 **그래프 + 백스택** 모델이고, `popUpTo`+`inclusive`·`launchSingleTop`·`saveState`로 스택을 다룬다
- 딥링크는 합성 스택에 따라 Back·Up이 달라지고, 인자는 외부 입력으로 검증한다
- ViewModel은 항목·그래프 단위로 스코프할 수 있고, Fragment의 View는 돌아올 때 재생성된다
