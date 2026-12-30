## 액티비티와 프래그먼트 생명주기

액티비티와 프래그먼트는 시스템이 생성·정지·파괴를 결정하는 컴포넌트이므로, 개발자는 **생명주기 콜백(Lifecycle Callback)**에 맞춰 자원을 할당하고 해제해야 한다. 콜백 호출 순서, 특히 **화면 전환 시 두 화면의 콜백이 교차하는 순서**를 알아야 리소스 누수·중복 초기화·상태 유실 같은 버그를 막을 수 있다.

<br>

### 1. 생명주기가 필요한 이유

- 모바일에서는 전화 수신, 홈 버튼, 화면 회전, 메모리 부족 등으로 앱이 **언제든 중단**될 수 있다
- 시스템이 액티비티를 직접 파괴·재생성하고 그 사실을 콜백으로 알려 주므로, 개발자는 각 시점에 **자원 확보와 해제, 상태 저장**을 맡는다
- 콜백 시점을 잘못 고르면 화면이 안 보이는데 GPS가 계속 돌거나(배터리 낭비), 복귀했는데 데이터가 갱신되지 않는 문제가 생긴다

<br>

### 2. 액티비티 생명주기

### 2-1. 기본 콜백 7개

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-aos/unit02/activity-lifecycle.png" width="100%">

그림에서 **가시 수명**(onStart~onStop)과 **포그라운드**(onResume~onPause) 두 구간이 겹쳐 있는 것을 먼저 본다. 자원을 어느 구간에 묶을지가 곧 콜백 선택이다.

| **콜백**        | **호출 시점**                          | **적합한 작업**                                      |
| --------------- | -------------------------------------- | ---------------------------------------------------- |
| **onCreate()**  | 액티비티 최초 생성 (1회)               | 뷰 바인딩, ViewModel 연결, 저장 상태 복원            |
| **onStart()**   | 화면이 사용자에게 **보이기 시작**      | 보이는 동안만 필요한 것 시작 (UI 갱신, 위치 업데이트) |
| **onResume()**  | **포커스를 얻어 상호작용 가능**        | 포커스가 있을 때만 필요한 것 시작 (카메라 프리뷰)    |
| **onPause()**   | 포커스를 잃음 (다른 액티비티가 앞에 옴, 멀티 윈도우에서 다른 창 선택). 같은 액티비티가 띄운 `AlertDialog`로는 불리지 않음 | 카메라·센서 해제, 진행 동작 일시 정지 — **매우 짧게** |
| **onStop()**    | 화면이 **완전히 안 보임**              | 무거운 정리(DB 저장 등), 보이는 동안만 쓰던 것 해제  |
| **onRestart()** | onStop 이후 다시 보이기 직전           | onStart 직전에 필요한 재초기화                       |
| **onDestroy()** | 액티비티 파괴 직전                     | 남은 자원 정리 (`isFinishing`으로 원인 구분)         |

> ⚠️ `onPause()`에서는 카메라·센서 해제 같은 가벼운 일만 하고 **매우 짧게** 끝낸다. 공식 문서는 여기서 앱·사용자 데이터 저장, 네트워크 호출, DB 트랜잭션을 하지 말라고 한다. 끝나기 전에 작업이 완료되지 않을 수 있고, `onPause()`가 끝나야 다음 화면의 `onResume()`이 오므로 전환도 느려진다. 저장 같은 무거운 정리는 `onStop()`으로 미룬다.

<br>

### 2-2. 할당·해제 짝은 무엇으로 고르나

할당과 해제는 **같은 쌍의 콜백**에서 한다. 어느 쌍을 쓸지는 세 가지로 정한다.

| **쌍**                    | **맞는 자원**                                   | **고르는 근거**                                          |
| ------------------------- | ----------------------------------------------- | -------------------------------------------------------- |
| **onCreate ↔ onDestroy**  | 인스턴스 수명 내내 한 번이면 되는 것 (바인딩 등) | 보이든 안 보이든 필요하다                                |
| **onStart ↔ onStop**      | 보이는 동안 필요한 것 (재생기, 위치 업데이트)   | 멀티 윈도우에서는 Paused인데 화면이 보일 수 있다         |
| **onResume ↔ onPause**    | 포커스가 있을 때만 필요한 것, **독점 자원**     | 다른 화면이 곧바로 같은 자원을 잡으려 한다 (3절)         |

- 위치·재생기처럼 **안 보이면 필요 없는 것**은 `onStart/onStop`이다. `onPause`에서 풀면 멀티 윈도우에서 화면이 멀쩡히 보이는데 끊긴다
- 카메라처럼 **한 번에 하나만 쓸 수 있는 자원**은 `onResume/onPause`가 기본이다. 공식 문서도 `ON_START`에서 시작하면 다른 Resumed 앱이 카메라를 못 쓸 수 있다고 경고한다
- 어느 쪽이든 **시작한 이벤트의 짝으로 해제**한다. `onStart`에서 잡고 `onPause`에서 풀면 짝이 어긋나 중복 등록이나 누수가 된다 (unit05 참고)

```kotlin
class PlayerActivity : AppCompatActivity() {
    private var player: ExoPlayer? = null

    // 안티패턴: onCreate에서 만들고 onDestroy에서만 해제
    // → 홈 버튼으로 나가도 재생기가 살아 있어 배터리·메모리 낭비

    // 개선: 가시 수명(onStart~onStop)에 맞춰 대칭적으로 할당·해제
    override fun onStart() {
        super.onStart()
        player = ExoPlayer.Builder(this).build()
    }

    override fun onStop() {
        super.onStop()
        player?.release()
        player = null
    }
}
```

<br>

### 2-3. onDestroy와 상태 저장 시점

- `onDestroy()`는 **종료(finish·뒤로 가기)**와 **구성 변경에 의한 재생성** 두 경우에 불린다. `isFinishing`으로 구분한다
- 메모리 부족으로 **프로세스가 통째로 종료**되면 `onDestroy()`가 호출되지 않을 수 있다 (unit04 참고). 반드시 남길 데이터는 늦어도 `onStop()`에서 저장한다
- `onSaveInstanceState()`는 targetSdk 28(P) 이상에서 `onStop()` **이후**에 호출된다. 그 이전에는 `onStop()` 앞에서 불렸다. 사용자가 뒤로 가기나 `finish()`로 닫을 때는 호출되지 않는다 (상태 복원은 unit03 참고)
- 영속 데이터는 포그라운드에서 저장할 기회가 있을 때 저장하고, 없으면 `onStop()`에서 저장한다

<br>

### 3. 화면 전환 시 두 액티비티의 생명주기 교차

A에서 B를 시작하면 두 액티비티의 콜백은 **번갈아** 호출된다. 면접에서 가장 자주 묻는 순서다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-aos/unit02/activity-transition.png" width="100%">

그림에서 ④와 ⑤의 순서를 본다. B의 `onResume()`이 **먼저**이고 A의 `onStop()`은 그 뒤다. 공식 문서도 A가 완전히 멈추기 전에 B의 시작이 겹친다고 설명한다.

- **독점 자원**은 A의 `onStop()`에서 풀면 늦다. B가 `onResume()`에서 같은 자원을 잡으려 할 때 A가 아직 쥐고 있다 → `onPause()`에서 푼다
- B가 **투명하거나 다이얼로그 테마**라서 A가 여전히 보이면 A는 `onPause()`까지만 가고 `onStop()`은 호출되지 않는다
- 뒤로 가기(B 종료)는 B.onPause → A.onRestart → A.onStart → A.onResume → B.onStop → B.onDestroy 순이다

<br>

### 3-1. 액티비티 사이 데이터 전달

A의 `onPause()`에서 비동기로 저장하고 B의 `onCreate()`에서 읽는 구조는 B가 저장 완료 전에 읽을 수 있어 깨진다. 동기로 저장하면 B의 시작이 늦어진다. 작은 값은 Intent extras로 넘기고, 큰 데이터는 저장소에 두고 ID만 넘긴다 (unit07 참고).

<br>

### 4. 프래그먼트 생명주기

프래그먼트는 액티비티 안의 **재사용 가능한 UI 조각**이고 호스트 액티비티의 생명주기에 **종속**된다. 액티비티보다 콜백이 많은 이유는 **프래그먼트 인스턴스의 수명과 뷰의 수명이 분리**되어 있기 때문이다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-aos/unit02/fragment-lifecycle.png" width="100%">

그림에서 보라색 **뷰 수명**이 `onCreateView`에서 `onDestroyView`까지임을 본다. 점선은 백 스택에서 돌아올 때의 경로로, 인스턴스는 그대로 두고 뷰만 새로 만든다.

| **콜백**              | **호출 시점**                     | **할 수 있는 일**                                   |
| --------------------- | --------------------------------- | --------------------------------------------------- |
| **onAttach()**        | 액티비티에 연결될 때              | `context`를 사용할 수 있다                          |
| **onCreate()**        | 프래그먼트 인스턴스 초기화        | 뷰가 아직 없으므로 뷰를 만지지 않는다               |
| **onCreateView()**    | 뷰를 만들 때                      | 레이아웃을 인플레이트해 `View`를 반환한다           |
| **onViewCreated()**   | 뷰 생성 직후                      | 바인딩·리스너·옵저버 등록 (`viewLifecycleOwner`)    |
| **onDestroyView()**   | 뷰 파괴                           | 뷰 참조 해제. 인스턴스는 살아 있다                  |
| **onDestroy() → onDetach()** | 인스턴스 파괴 → 액티비티와 분리 | 남은 자원 정리                                      |

<br>

### 4-1. 뷰 수명과 프래그먼트 수명의 분리

백 스택에 들어간 프래그먼트는 `onDestroyView()`까지만 호출되고 `onDestroy()`는 호출되지 않는다. 이 때문에 두 가지 함정이 생긴다.

```kotlin
class ListFragment : Fragment(R.layout.fragment_list) {
    private var _binding: FragmentListBinding? = null
    private val binding get() = _binding!!

    override fun onViewCreated(view: View, savedInstanceState: Bundle?) {
        _binding = FragmentListBinding.bind(view)

        // 안티패턴: this(프래그먼트)를 LifecycleOwner로 사용
        // → 뷰가 파괴돼도 옵저버가 남아 있어 복귀 시 옵저버가 두 개가 됨
        // viewModel.items.observe(this) { ... }

        // 개선: 뷰 수명에 맞는 viewLifecycleOwner 사용
        viewModel.items.observe(viewLifecycleOwner) { items ->
            binding.recyclerView.adapter = ItemAdapter(items)
        }
    }

    override fun onDestroyView() {
        super.onDestroyView()
        _binding = null   // 뷰 참조를 끊어 메모리 누수 방지
    }
}
```

- **옵저버 중복**: `this`로 관찰하면 프래그먼트가 살아 있는 동안 옵저버가 누적된다. `viewLifecycleOwner`는 `onDestroyView` 전에 DESTROYED가 되므로 옵저버가 자동 해제된다
- **바인딩 누수**: 바인딩 객체를 `onDestroyView()`에서 null로 만들지 않으면 파괴된 뷰 트리 전체를 프래그먼트가 붙잡는다

<br>

### 4-2. 액티비티와 프래그먼트 콜백의 대응

| **액티비티**      | **프래그먼트**                                       | **비고**                                  |
| ----------------- | ---------------------------------------------------- | ----------------------------------------- |
| **onCreate()**    | onAttach → onCreate                                  | 액티비티 onCreate 중 프래그먼트가 생성됨  |
| **onStart()**     | (처음이면 onCreateView → onViewCreated) → onStart    | 트랜잭션으로 추가한 프래그먼트의 뷰는 보통 이때 생성됨 |
| **onResume()**    | onResume()                                           | 호스트가 먼저 RESUMED가 됨                |
| **onPause()**     | onPause()                                            | **프래그먼트가 먼저** 호출됨              |
| **onStop()**      | onStop()                                             | 프래그먼트가 먼저 호출됨                  |
| **onDestroy()**   | onDestroyView → onDestroy → onDetach                 | 프래그먼트가 먼저 파괴됨                  |

올라갈 때(생성·시작)는 **액티비티가 먼저**, 내려갈 때(정지·파괴)는 **프래그먼트가 먼저** 상태를 바꾼다.

프래그먼트 전환은 `FragmentTransaction`(`replace`/`add` + `addToBackStack`)으로 한다. `replace`는 컨테이너의 기존 프래그먼트를 내리는데, `addToBackStack`을 호출했다면 그 프래그먼트는 `onDestroyView()`까지만 가고 인스턴스가 유지된다. 호출하지 않았다면 `onDestroy()`·`onDetach()`까지 가서 인스턴스가 사라진다.

<br>

### 5. 프래그먼트 생성과 상태 저장 시점

### 5-1. 데이터는 생성자가 아니라 arguments로

시스템은 구성 변경이나 프로세스 복원 때 **프래그먼트를 다시 만든다.** 기본 `FragmentFactory`는 인자 없는 생성자로 인스턴스를 만들므로, 생성자 파라미터로 받은 값은 재생성 때 사라진다. `arguments`(Bundle)는 프래그먼트와 함께 자동으로 저장·복원된다.

```kotlin
supportFragmentManager.commit {
    setReorderingAllowed(true)
    replace<DetailFragment>(R.id.container, args = bundleOf("itemId" to itemId))
}

class DetailFragment : Fragment(R.layout.fragment_detail) {
    override fun onViewCreated(view: View, savedInstanceState: Bundle?) {
        val itemId = requireArguments().getLong("itemId")   // 재생성 후에도 복원됨
    }
}
```

Bundle에는 작은 값만 담는다. 큰 객체는 ID만 넘기고 ViewModel·저장소에서 다시 읽는다 (unit03 참고).

<br>

### 5-2. 상태 저장 이후의 commit

| **시점**                    | **commit()**                | **commitAllowingStateLoss()**           |
| --------------------------- | --------------------------- | --------------------------------------- |
| **onSaveInstanceState 전**  | 정상 실행                   | 정상 실행                               |
| **onSaveInstanceState 후**  | `IllegalStateException`     | 실행되지만 복원 때 **변경이 사라질 수 있음** |

예외가 나는 이유는 저장된 상태에 이 commit이 담기지 않기 때문이다. 액티비티가 그 상태로 복원되면 commit 결과가 유실된다. 보통 네트워크 응답 같은 **비동기 콜백이 앱이 백그라운드로 간 뒤 도착**해 일어난다.

- `commitAllowingStateLoss()`는 예외를 없앨 뿐 유실을 막지 않는다. UI가 사용자 모르게 바뀌어도 되는 경우에만 쓴다
- 근본 해결은 콜백을 **STARTED 이상일 때만** 실행하는 것이다 (6절)

<br>

### 5-3. 프래그먼트 사이 결과 전달

프래그먼트 사이 결과는 Fragment Result API나 공유 ViewModel로 넘긴다. 생명주기 측면의 핵심은 하나다. 받는 프래그먼트가 STARTED가 아니면 결과는 `FragmentManager`에 보관되었다가, STARTED가 될 때 전달된다. 그래서 백 스택에 있는 프래그먼트는 pop되어 STARTED가 된 뒤에야 결과를 받는다. 공유 ViewModel을 관찰할 때도 `viewLifecycleOwner`를 쓴다.

<br>

### 6. Lifecycle 컴포넌트로 콜백 분리하기

액티비티 콜백에 위치·센서 리스너의 시작과 중지를 직접 쓰면 코드가 늘고 짝이 어긋나기 쉽다. Jetpack은 이를 **관찰자 객체**로 뺀다.

| **개념**                         | **역할**                                                              |
| -------------------------------- | --------------------------------------------------------------------- |
| **Lifecycle**                    | 컴포넌트의 현재 상태를 가지고 다른 객체가 관찰하게 해 주는 클래스     |
| **LifecycleOwner**               | `getLifecycle()` 하나뿐인 인터페이스. 액티비티·프래그먼트가 구현한다  |
| **DefaultLifecycleObserver**     | 상태 변화를 `onStart`, `onStop` 같은 메서드로 받는 관찰자             |

**Event와 State**는 다르다. State는 CREATED·STARTED·RESUMED 같은 **상태(노드)**, Event는 ON_START·ON_STOP 같은 상태 사이의 **전이(간선)**다. `ON_CREATE/START/RESUME`은 owner 콜백이 반환된 **뒤**, `ON_PAUSE/STOP/DESTROY`는 콜백이 불리기 **전**에 전달된다.

```kotlin
class LocationUpdates(private val client: LocationClient) : DefaultLifecycleObserver {
    override fun onStart(owner: LifecycleOwner) = client.start()
    override fun onStop(owner: LifecycleOwner) = client.stop()
}

// 액티비티에서는 등록만 한다
lifecycle.addObserver(LocationUpdates(client))
```

- **관심사 분리·재사용**: 시작/중지 짝이 클래스 안에 있어 다른 화면에서도 등록만 하면 된다
- **늦게 등록해도 안전**: `addObserver`는 관찰자를 owner의 **현재 상태까지 끌어올린다**. 이미 STARTED인 owner에 등록하면 `ON_CREATE`, `ON_START`를 연달아 받는다
- **해제 시점이 어긋나면**: 공식 문서는 `onStart()`에서 비동기 확인 뒤 시작하는 경우 `onStop()`이 먼저 끝나 컴포넌트가 계속 살아남는 경쟁 상태를 예로 든다. 관찰자로 빼고 `lifecycle.currentState.isAtLeast(STARTED)`로 현재 상태를 확인한다

> 💡 코루틴으로 Flow를 수집하면 `repeatOnLifecycle(Lifecycle.State.STARTED)`가 STARTED 이상일 때 블록을 실행하고, STOPPED로 내려가면 취소하며 다시 STARTED가 되면 재시작한다. Compose에서는 `collectAsStateWithLifecycle`이 같은 역할을 한다. Flow 자체는 lang-kotlin unit04를 참고한다.

<br>

### 7. 정리 — 면접·실무 체크포인트

| **질문**                                              | **핵심 답변**                                                          |
| ----------------------------------------------------- | ---------------------------------------------------------------------- |
| **A에서 B로 전환 시 콜백 순서는?**                    | A.onPause → B.onCreate·onStart·onResume → **A.onStop**                |
| **카메라 같은 독점 자원은 어디서 푸나?**              | A.onStop이 B.onResume 뒤라서 **onPause**에서 푼다                      |
| **프래그먼트에 onDestroyView가 따로 있는 이유는?**    | 백 스택에서 **뷰만 파괴되고 인스턴스는 유지**되기 때문                 |
| **프래그먼트 데이터를 arguments로 넘기는 이유는?**    | 재생성될 때 생성자 값은 사라지고 **arguments는 복원**된다              |

- 구성 변경(화면 회전)으로 인한 재생성과 상태 보존은 **unit03**, 프로세스 종료 우선순위는 **unit04**에서 다룬다
