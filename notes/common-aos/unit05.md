## 메모리 누수 패턴

**메모리 누수(Memory Leak)**는 더 이상 필요 없는 객체가 어딘가에서 계속 참조되어 **가비지 컬렉터(GC)가 회수하지 못하는 상태**다. 안드로이드에서는 액티비티·프래그먼트가 생명주기에 따라 수시로 파괴되는데, 파괴된 화면이 뷰 트리·비트맵과 함께 메모리에 남으면 OOM(OutOfMemoryError)과 잦은 GC로 인한 버벅임으로 이어진다. 누수는 **몇 가지 반복되는 패턴**에서 나오므로, 패턴과 진단 흐름을 익히면 대부분 예방할 수 있다.

<br>

### 1. 누수가 생기는 원리

ART의 GC는 **GC 루트(GC Root)**에서 도달 가능한 객체를 살아 있다고 판단한다. 정적 변수, 실행 중인 스레드의 스택, JNI 참조 등이 루트다. 파괴된 액티비티가 루트에서 이어진 **참조 체인** 위에 있으면 회수되지 않는다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-aos/unit05/gc-root-chain.png" width="100%">

그림에서 볼 곳은 체인의 **맨 위가 static 필드**라는 점이다. 액티비티가 붙잡히면 액티비티가 쥔 뷰 계층·어댑터·비트맵·리스너가 전부 함께 남는다. 화면 회전마다 액티비티가 재생성되므로 (unit03 참고) 해제하지 않은 리스너처럼 참조가 누적되는 누수가 있으면 회전할 때마다 인스턴스가 하나씩 쌓인다. static 필드 하나를 덮어쓰는 누수라면 마지막 인스턴스만 남는다.

> 💡 코틀린·자바에는 C처럼 해제를 잊는 누수는 없다. 안드로이드의 누수는 항상 "**수명이 긴 객체가 수명이 짧은 객체를 참조**"할 때 생긴다. 아래 모든 패턴이 이 한 문장으로 설명된다.

대표적인 원인은 앱 코드의 **static 필드, 등록 해제 누락, 내부 클래스**다. 아래 2절이 이 셋을 하나씩 다룬다.

**흔한 오해**

| **오해**                                       | **실제**                                                                                          |
| ---------------------------------------------- | ------------------------------------------------------------------------------------------------- |
| **GC가 있으니 누수는 없다**                    | GC는 도달 가능한 객체를 치우지 못한다. 참조를 끊지 않으면 누수다                                  |
| **onDestroy()가 불렸으니 메모리에서 사라졌다** | onDestroy()는 콜백일 뿐이다. 회수는 모든 참조가 끊긴 뒤 GC가 돌 때 일어난다 (unit02 참고)         |
| **lifecycleScope·viewModelScope 안이면 안전**  | 스코프는 자기 수명이 끝날 때만 취소된다. 아래 2-4에서 viewModelScope의 함정을 본다                |
| **WeakReference로 감싸면 해결**                | 참조가 언제 사라질지 예측하기 어렵다. 아래 2-6 끝의 경고 참고                                     |
| **Application Context면 항상 안전**            | 누수는 막지만 UI 작업에는 못 쓴다 (테마·다이얼로그 제약, 2-1 표 참고)                             |

<br>

### 2. 대표 누수 패턴

| **패턴**                          | **붙잡는 쪽 (긴 수명)**             | **해법**                                   |
| --------------------------------- | ----------------------------------- | ------------------------------------------ |
| **Context를 오래 사는 객체에 저장** | 싱글턴·static 필드                  | Application Context만 보관                 |
| **리스너·콜백 미해제**            | 시스템 서비스·이벤트 버스           | 대칭 콜백에서 해제, Lifecycle 관찰자       |
| **Handler·스레드·코루틴**         | 메인 루퍼의 큐·실행 중인 스레드     | 큐 비우기·작업 취소                        |
| **ViewModel의 View·Context 참조** | ViewModel (구성 변경을 넘어 생존)   | 참조 대신 상태를 노출                      |
| **Fragment의 뷰 바인딩**          | 백스택에 남은 Fragment 인스턴스     | onDestroyView()에서 null 처리              |

<br>

### 2-1. Context를 오래 사는 객체에 저장

`Activity`는 `Context`의 구현체이므로, 액티비티 Context를 싱글턴이나 정적 필드에 넣으면 액티비티 전체가 붙잡힌다.

```kotlin
// 안티패턴: 액티비티 Context를 싱글턴에 저장
object AnalyticsTracker {
    private var context: Context? = null
    fun init(context: Context) { this.context = context }
}

// 개선: Application Context만 보관 — 프로세스와 수명이 같다
object AnalyticsTracker {
    private lateinit var appContext: Context
    // Application.onCreate()에서 호출해야 한다.
    // 그 전에 appContext를 읽으면 예외가 난다
    fun init(context: Context) { appContext = context.applicationContext }
}
```

| **Context 종류**        | **수명**                                   | **쓸 곳과 주의**                                                              |
| ----------------------- | ------------------------------------------ | ----------------------------------------------------------------------------- |
| **Application Context** | 프로세스 전체 (싱글턴으로 보관해도 안전)   | 라이브러리 초기화, 리소스 접근, DB·저장소. 액티비티 테마가 적용되지 않아 레이아웃을 인플레이트하면 스타일이 어긋나고, 다이얼로그는 윈도우 토큰이 없어 띄울 수 없다 |
| **Activity Context**    | 액티비티 생명주기                          | 다이얼로그·뷰 생성·테마가 필요한 UI 작업. **오래 사는 객체에 저장 금지**      |
| **Service Context**     | 서비스 생명주기                            | 서비스 내부 작업. 서비스가 끝나면 무효가 되므로 서비스 밖에 보관하지 않는다   |

정적 필드에 `View`나 `Drawable`을 저장해도 같은 누수가 된다. 뷰는 자신이 만들어진 Context(액티비티)를 참조하므로, 뷰 하나가 액티비티 전체를 붙잡는다. 액티비티를 직접 참조하는 `RecyclerView.Adapter`를 ViewModel이나 싱글턴이 보관하는 경우도 같은 구조다.

<br>

### 2-2. 리스너·콜백·옵저버 미해제

등록을 받은 쪽(시스템 서비스, 이벤트 버스, 싱글턴)이 콜백을 통해 액티비티를 붙잡는다. 액티비티의 멤버를 쓰는 익명 클래스나 람다 콜백에는 **외부 클래스(액티비티)에 대한 암묵적 참조**가 들어 있다.

```kotlin
class MapActivity : AppCompatActivity() {
    private val locationManager by lazy {
        getSystemService(LocationManager::class.java)
    }
    private val listener = LocationListener { updateMarker(it) }  // this 캡처

    // 안티패턴: 등록만 하고 해제 없음 → 시스템 서비스가 액티비티를 참조
    override fun onStart() {
        super.onStart()
        locationManager.requestLocationUpdates(
            LocationManager.GPS_PROVIDER, 1000L, 1f, listener)
    }

    // 개선: 대칭 콜백에서 반드시 해제
    override fun onStop() {
        super.onStop()
        locationManager.removeUpdates(listener)
    }
}
```

| **등록**                                         | **해제**                    |
| ------------------------------------------------ | --------------------------- |
| `registerOnSharedPreferenceChangeListener()`     | `unregister…Listener()` (약한 참조로 보관되어 누수 원인은 아니지만, 불필요한 콜백을 막으려고 해제) |
| `registerReceiver()`                             | `unregisterReceiver()`      |
| RxJava `subscribe()`                             | `Disposable.dispose()`      |
| `LiveData.observeForever()`                      | `removeObserver()`          |

<br>

### 2-3. 등록·해제 쌍 고르기

해제는 등록과 **같은 쌍의 콜백**에 둔다. 어떤 쌍을 쓸지는 콜백이 필요한 구간으로 정한다.

| **쌍**                    | **켜져 있는 구간**                   | **알맞은 작업과 약점**                                              |
| ------------------------- | ------------------------------------ | ------------------------------------------------------------------- |
| **onCreate ↔ onDestroy**  | 만들어져 있는 내내 (백그라운드 포함) | 화면과 수명이 같은 객체 생성·정리. 콜백 등록에는 부적합             |
| **onStart ↔ onStop**      | 화면이 보이는 동안                   | 위치 갱신, 브로드캐스트 수신, 데이터 관찰 (기본 선택)               |
| **onResume ↔ onPause**    | 포커스를 쥐고 상호작용하는 동안      | 카메라 미리보기, 애니메이션. 화면 일부만 가려져도 onPause가 불려 해제·재등록이 잦다 |

콜백 등록을 onCreate/onDestroy 쌍에 두면 화면이 보이지 않는 동안에도 콜백이 계속 도착한다. 해제가 걸린 onDestroy는 호출 시점을 시스템이 정하고, 프로세스가 종료되면 호출되지 않을 수도 있다 (unit02 참고). 그동안 이전 화면이 붙잡힌다. Fragment 공식 문서는 Lifecycle 구성요소를 **프래그먼트의 STARTED 상태에 묶기를 강하게 권장**하고, 카메라·애니메이션처럼 사용자가 상호작용하는 동안만 필요한 자원은 RESUMED에 묶는 예를 든다.

onStart/onStop 쌍에도 틈이 있다. onStart에서 비동기로 확인을 마친 뒤 `start()`를 부르는 구조라면, 결과가 onStop **뒤에** 도착할 수 있다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-aos/unit05/start-stop-race.png" width="100%">

`stop()`이 이미 지나갔으므로 ③에서 켜진 콜백은 아무도 끄지 않는다. 이 틈을 매번 직접 막는 대신 **Lifecycle 관찰자**로 짝을 클래스 안에 가둔다.

```kotlin
class LocationTracker(
    private val manager: LocationManager,
    private val listener: LocationListener,
) : DefaultLifecycleObserver {
    override fun onStart(owner: LifecycleOwner) {
        manager.requestLocationUpdates(
            LocationManager.GPS_PROVIDER, 1000L, 1f, listener)
    }
    override fun onStop(owner: LifecycleOwner) {
        manager.removeUpdates(listener)
    }
}
// 액티비티: lifecycle.addObserver(LocationTracker(manager, listener))
```

| **항목**              | **직접 짝 맞추기**                  | **Lifecycle 관찰자**                            |
| --------------------- | ----------------------------------- | ----------------------------------------------- |
| **해제 코드 위치**    | 화면마다 onStop에 흩어짐            | 클래스 안에 한 번                               |
| **실수 가능성**       | 새 화면에 복사하며 해제를 빠뜨림    | `addObserver()`만 하면 짝이 맞는다              |
| **늦게 온 비동기 결과** | 상태 확인을 직접 구현해야 함      | `lifecycle.currentState`로 STARTED 이상인지 확인 |

<br>

### 2-4. 내부 클래스·핸들러·스레드·코루틴

코틀린의 `inner class`, 자바의 비정적 내부 클래스와 익명 클래스는 **외부 인스턴스 참조를 자동으로 가진다**. 이 객체가 액티비티보다 오래 살면 누수가 된다.

```kotlin
class SplashActivity : AppCompatActivity() {
    // 안티패턴: 지연 메시지 → 메시지 큐가 Runnable(→ this)을 붙잡음
    private val handler = Handler(Looper.getMainLooper())
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        handler.postDelayed({
            startActivity(Intent(this, MainActivity::class.java))
        }, 60_000L)
    }

    // 개선: 파괴 시 큐에 남은 콜백 제거 (또는 lifecycleScope + delay)
    override fun onDestroy() {
        super.onDestroy()
        handler.removeCallbacksAndMessages(null)
    }
}
```

| **원인**                | **붙잡는 루트**                         | **끊는 법**                                    |
| ----------------------- | --------------------------------------- | ---------------------------------------------- |
| **Handler 지연 메시지** | 메인 루퍼(GC 루트)에 매달린 MessageQueue | `removeCallbacksAndMessages(null)`             |
| **스레드·Executor 작업** | 실행 중인 스레드(GC 루트)              | 작업 취소, 액티비티 대신 필요한 값만 캡처      |

내부 클래스가 액티비티보다 오래 살아야 한다면 **정적(중첩) 클래스**로 바꾸고 필요한 값만 생성자로 넘긴다. 코틀린에서는 `inner`를 붙이지 않은 중첩 클래스가 이에 해당한다.

코루틴은 스코프의 수명이 열쇠다. `lifecycleScope`는 해당 Lifecycle이 끝날 때, `viewModelScope`는 ViewModel이 clear될 때 취소된다. 화면 회전은 ViewModel을 지우지 않으므로 (unit03 참고) `viewModelScope` 안에서 잡은 Activity·View 참조는 회전 뒤에도 남는다.

> ⚠️ **AsyncTask**: API 30에서 deprecated 되었다. 공식 문서가 이유로 Context 누수, 콜백 누락, 구성 변경 시 크래시를 든다. 코루틴이나 `java.util.concurrent`의 Executor를 쓴다.

<br>

### 2-5. ViewModel이 View·Context를 쥘 때

ViewModel은 구성 변경 후에도 살아남으므로 (unit03 참고) 이전 액티비티를 붙잡을 수 있다. 공식 문서는 ViewModel이 `Context`·`Resources` 같은 생명주기 관련 참조를 갖지 말라고 한다. 그래도 Context가 필요한 작업이 있을 때는 두 가지로 푼다.

| **방식**                 | **구조**                                                      | **비교**                                                   |
| ------------------------ | ------------------------------------------------------------- | ---------------------------------------------------------- |
| **AndroidViewModel**     | `AndroidViewModel(application)`으로 Application을 받음        | 누수는 없지만 ViewModel이 프레임워크 클래스에 묶여 테스트에 Application이 필요 |
| **Repository에 주입**    | Repository가 생성 때 `applicationContext`를 받고 ViewModel은 Repository만 안다 | ViewModel이 순수 Kotlin이라 fake로 바꿔 테스트하기 쉽다 (mobile-android unit07 참고) |

문자열 리소스 같은 값은 ViewModel이 문자열 ID나 상태만 내보내고 UI가 해석하게 하면 Context 자체가 필요 없다.

화면 이동·토스트 같은 **일회성 이벤트**도 같은 원칙이다. ViewModel이 Activity·View를 호출하는 콜백을 쥐는 대신, 이벤트를 UI 상태로 노출하고 UI가 처리한 뒤 상태를 비우게 하면 View 참조 없이 이벤트도 유실되지 않는다 (unit09 참고).

<br>

### 2-6. Fragment의 뷰 바인딩

Fragment 인스턴스와 View는 수명이 다르다. 프래그먼트가 백스택으로 들어가면 `onDestroyView()`가 불려 **뷰 트리는 파괴되지만 Fragment 인스턴스는 남는다** (unit02 참고). 바인딩을 프로퍼티로 들고 있으면 그 사이 Fragment가 파괴된 뷰 트리를 계속 쥔다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-aos/unit05/fragment-view-leak.png" width="100%">

붙잡히는 것은 뷰 트리가 쥔 자식 뷰·Drawable·Bitmap, RecyclerView 어댑터, 클릭 리스너 람다, 뷰를 만든 Context(액티비티)다.

| **항목**           | **Activity 누수**                  | **Fragment 뷰 바인딩 누수**                        |
| ------------------ | ---------------------------------- | -------------------------------------------------- |
| **새는 대상**      | 파괴된 Activity 인스턴스 통째      | 파괴된 뷰 트리 (Fragment는 정상)                   |
| **붙잡는 쪽**      | 싱글턴 같은 수명 긴 객체           | 살아 있어야 하는 Fragment 자신                     |
| **남아 있는 기간** | 참조가 끊길 때까지                 | 백스택에 있는 동안 (새 뷰가 만들어져 바인딩이 바뀌면 풀림) |

```kotlin
class ProfileFragment : Fragment(R.layout.fragment_profile) {
    private var _binding: FragmentProfileBinding? = null
    private val binding get() = _binding!!

    override fun onViewCreated(view: View, savedInstanceState: Bundle?) {
        _binding = FragmentProfileBinding.bind(view)
        // this가 아니라 viewLifecycleOwner
        vm.name.observe(viewLifecycleOwner) { binding.title.text = it }
    }

    override fun onDestroyView() {
        super.onDestroyView()
        _binding = null    // 공식 문서: 뷰 참조는 모두 제거해야 한다
    }
}
```

옵저버의 소유자는 **뷰가 존재하는 구간**에 맞춘다.

| **소유자**               | **수명**                         | **observe에 쓰면**                                         |
| ------------------------ | -------------------------------- | ---------------------------------------------------------- |
| **this (Fragment)**      | 인스턴스가 사라질 때까지         | 뷰가 다시 만들어지면 옵저버가 중복 등록될 수 있고, 그러면 같은 값에 UI 갱신·토스트·화면 이동 콜백이 여러 번 실행될 수 있다 |
| **viewLifecycleOwner**   | onCreateView ~ onDestroyView     | 뷰가 파괴될 때 옵저버가 함께 해제된다                      |

누수 말고도 문제가 있다. `this` 수명의 코루틴(`lifecycleScope.launch { flow.collect { binding.title.text = it } }`)은 뷰가 파괴된 뒤에도 수집을 이어 가며, 이때 `_binding`이 이미 null이라 `binding` 접근이 NPE로 크래시한다. Flow 수집도 뷰 수명(`viewLifecycleOwner`)에 맞추는 것이 같은 원칙이다 (mobile-android unit06 참고).

> ⚠️ `WeakReference`로 감싸면 누수는 막아도 참조가 언제 사라질지 예측하기 어렵고 코드가 복잡해진다. 근본 해법은 **수명이 맞는 스코프에 객체를 두는 것**이며, `WeakReference`는 콜백을 받는 쪽을 고칠 수 없을 때의 차선책이다.

<br>

### 3. 누수 진단 흐름

누수 의심 징후는 잦은 GC 로그, 회전을 반복할 때 우상향하는 메모리, OOM 크래시 리포트다. 징후가 보이면 아래 순서로 확인한다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-aos/unit05/diagnose-flow.png" width="100%">

③은 Android Studio Profiler의 Heap Dump로 힙 덤프(`.hprof`)를 캡처해 클래스별 인스턴스 수와 Retained Size를 확인하는 단계다. **Filter by → Activity/Fragment leaks**를 고르면 누수 의심 인스턴스만 모아 보여 준다. 보는 지표는 다음과 같다.

| **지표**                  | **의미**                                       | **누수 판단 기준**                              |
| ------------------------- | ---------------------------------------------- | ----------------------------------------------- |
| **Total Count**           | 해당 클래스의 인스턴스 개수                    | 액티비티 클래스가 화면 수보다 많으면 의심       |
| **Shallow Size**          | 객체 자체가 차지하는 크기                      | 작아도 Retained가 크면 문제                     |
| **Retained Size**         | 이 객체가 사라지면 함께 회수될 메모리 총량     | 파괴된 액티비티의 Retained가 크면 뷰 트리 누수  |
| **References(참조 경로)** | 객체를 살아 있게 만드는 참조 체인              | 체인의 첫 앱 코드 지점이 수정 대상              |

회전을 반복하며 인스턴스 수를 추적하면 누수 여부가 드러난다.

```
화면 회전 횟수                  : 0   1   2   3
Activity 인스턴스 수 (누수 있음) : 1   2   3   4   ← 강제 GC 뒤에도 늘어남
Activity 인스턴스 수 (수정 후)   : 1   1   1   1
```

```bash
# Activities·Views 개수를 빠르게 확인 (회전 후 Activities가 늘면 의심)
adb shell dumpsys meminfo com.example.app
```

회전 직후 힙 덤프 예: `MainActivity`의 Total Count가 4이고, 그중 파괴된 3개의 References를 따라가면 모두 싱글턴 이벤트 버스의 리스너 목록으로 이어진다. 이 경로가 끊을 곳이다.

파괴됐어야 할 Activity 인스턴스가 **강제 GC 뒤에도 2개 이상 남아 있으면 누수일 가능성이 높으므로** 참조 경로를 확인한다. 구성 변경 직후에는 GC 전이라 이전 인스턴스가 잠시 남아 있을 수 있으므로, 강제 GC를 거치지 않은 개수만으로는 판단하지 않는다. 공식 문서도 회전을 여러 번 반복하고 다른 앱과 오가며 누수를 유발해 보라고 권한다.

> 💡 LeakCanary는 `debugImplementation`으로만 추가해 릴리스 빌드에 포함되지 않게 한다. 파괴된 Activity·Fragment·Fragment View와 clear된 ViewModel을 `WeakReference`로 감시하다가, GC 뒤에도 남은 객체가 있으면 힙 덤프를 떠 GC 루트에서 남은 객체까지의 참조 체인(Leak Trace)을 출력한다. 이 트레이스에서는 `~~~` 밑줄이 달린 **의심 참조**("여기서 끊겨야 한다")를 먼저 본다.

<br>

### 4. 정리 — 면접·실무 체크포인트

| **질문**                                           | **핵심 답변**                                                                           |
| -------------------------------------------------- | --------------------------------------------------------------------------------------- |
| **안드로이드에서 메모리 누수가 생기는 원리는?**    | GC 루트에서 이어진 참조 체인 위에 **파괴된 객체**가 놓임. 긴 수명 → 짧은 수명 참조       |
| **등록·해제는 어느 쌍에 두는가?**                  | 보이는 동안만 필요하면 **onStart/onStop**, 상호작용 중에만 필요하면 onResume/onPause. Lifecycle 관찰자로 감싸면 짝 실수가 준다 |
| **ViewModel에서 Context가 필요하면?**              | Application Context를 쓰는 AndroidViewModel, 또는 Repository에 주입. 이벤트는 View 참조 없이 **상태**로 노출 |
| **Fragment에서 바인딩 누수가 생기는 이유는?**      | 뷰가 파괴돼도 Fragment 인스턴스는 남음 → onDestroyView()에서 null 처리, observe는 viewLifecycleOwner |
| **누수를 어떻게 찾는가?**                          | LeakCanary로 자동 감지 → 힙 덤프의 **Retained Size·참조 경로** 분석 → 회전·강제 GC로 재검증 |

생명주기 콜백 쌍은 **unit02**, ViewModel의 수명은 **unit03**, 백그라운드 작업 관리는 **unit06**, 상태 중심 설계는 **unit09**를 참고할 것.
