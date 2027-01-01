## Compose 상태 관리

Compose에서 **상태(State)**는 시간에 따라 변하고 UI에 영향을 주는 모든 값이다. 상태를 **어디에 두고**(`remember`·`rememberSaveable`·ViewModel), **누가 소유하며**(상태 호이스팅), 어떤 경로로 흐르게 할지(단방향 데이터 흐름)를 정하는 것이 Compose 설계의 핵심이다.

<br />

### 1. 상태와 MutableState

- Compose가 변경을 감지하려면 값이 **Snapshot 상태 객체**(`State<T>` / `MutableState<T>`)여야 함 (읽기 추적 원리는 unit02 참고)
- `mutableStateOf(초기값)`으로 만들고, `.value`를 읽으면 추적되고 쓰면 읽은 컴포저블이 무효화됨
- 목록은 `mutableStateListOf()`, 맵은 `mutableStateMapOf()`를 쓰면 원소 단위 변경도 추적됨. `mutableStateOf`에 넣은 일반 `MutableList`에 `add()`만 하면 **참조가 그대로라 변경이 감지되지 않아** 화면이 낡은 채로 남음. 불변 `List`를 새로 만들어 대입하면 감지됨

```kotlin
// 안티패턴: 일반 변수 → 값이 바뀌어도 재구성이 일어나지 않음
@Composable
fun Counter() {
    var count = 0
    Button(onClick = { count++ }) { Text("$count") }   // 항상 0
}

// 개선: 상태 객체 + remember → 변경 감지, 재구성 사이에 값 유지
@Composable
fun Counter() {
    var count by remember { mutableStateOf(0) }        // by 위임으로 .value 생략
    Button(onClick = { count++ }) { Text("$count") }
}
```

> 💡 `mutableStateOf`만 쓰고 `remember`를 빼면 **`Counter`가 재구성될 때마다 초기값으로 새 객체가 만들어져** 값이 0으로 돌아간다. 위 예제는 `count`를 `Button` 람다 안에서만 읽어 그 람다만 재구성되므로 당장은 증가해 보이지만, 부모가 `Counter`를 다시 실행하면 초기화된다. "변경을 감지하는 것"과 "재구성 사이에 유지하는 것"은 별개의 문제다.

<br />

### 2. remember와 rememberSaveable

### 2-1. remember — 컴포지션 안에서 기억하기

- 계산 결과를 **컴포지션 트리의 해당 위치**에 저장하고, 재구성 때는 다시 계산하지 않고 꺼내 씀
- 컴포저블이 컴포지션에서 **제거되면 값도 버려짐**. 조건문으로 사라진 UI나 `LazyColumn`에서 스크롤로 벗어난 항목이 해당함
- `remember(key1) { }`처럼 키를 넘기면 키가 바뀔 때 다시 계산함. 상태뿐 아니라 만드는 비용이 큰 객체(포매터, 브러시)를 캐시할 때도 씀

<br />

### 2-2. rememberSaveable — 구성 변경과 프로세스 종료까지 견디기

`remember`는 **Activity 재생성**(화면 회전) 때 컴포지션이 통째로 사라져 초기화된다. `rememberSaveable`은 값을 `Bundle`에 함께 저장(saved instance state)해 구성 변경과 시스템이 일으킨 프로세스 종료 뒤에도 복원한다.

- Bundle에 담을 수 있는 타입은 자동 저장됨. 그 밖의 타입은 `@Parcelize`, `listSaver`, `mapSaver`, 직접 만든 `Saver` 중 하나로 변환 방법을 알려 줘야 함
- 사용자가 직접 화면을 닫은(dismiss) 경우의 일시적 상태는 복원하지 않는 것이 정상 동작임

```kotlin
data class Filter(val keyword: String, val onlyActive: Boolean)

val FilterSaver = mapSaver(
    save = { mapOf("keyword" to it.keyword, "onlyActive" to it.onlyActive) },
    restore = { Filter(it["keyword"] as String, it["onlyActive"] as Boolean) },
)

@Composable
fun FilterBar() {
    var filter by rememberSaveable(stateSaver = FilterSaver) {
        mutableStateOf(Filter(keyword = "", onlyActive = false))
    }
    TextField(
        value = filter.keyword,
        onValueChange = { filter = filter.copy(keyword = it) },
    )
}
```

> ⚠️ Bundle은 크기가 제한되고 `onSaveInstanceState()`가 쓰는 같은 Bundle을 공유한다. 큰 객체나 목록을 넣으면 `TransactionTooLargeException`으로 앱이 죽을 수 있다. 화면 복원에 필요한 **최소한의 값(ID·키)**만 저장하고, 무거운 데이터는 저장소에서 다시 불러온다 (unit01 참고).

<br />

### 2-3. 비교

| **도구 — 적합한 데이터**                                      | **화면 회전** | **프로세스 종료 후**                     |
| ------------------------------------------------------------- | ------------- | ---------------------------------------- |
| **remember** — 애니메이션 값, 캐시된 객체                     | 초기화        | 초기화                                   |
| **rememberSaveable** — 텍스트 입력, 펼침 여부, 선택된 탭      | **유지**      | **복원**(Bundle)                         |
| **ViewModel + SavedStateHandle** — 화면 데이터, 비즈니스 상태 | 유지          | 복원(`SavedStateHandle`에 저장한 값만)   |

재구성 사이에는 셋 모두 값이 유지된다. 컴포지션에서 제거되면 `remember` 값은 버려지는 반면(조건문으로 사라진 UI 등), ViewModel은 컴포지션이 아니라 소유자(Activity·Fragment·네비게이션 그래프·목적지) 수명을 따르므로 유지된다 (§4 참고). `LazyColumn` 항목의 `rememberSaveable`은 되돌아올 때 복원될 수 있다 (unit09 참고).

<br />

### 3. 상태 호이스팅(State Hoisting)

### 3-1. 개념

상태를 컴포저블 내부에 두지 않고 **호출자(부모)로 끌어올려**, 자식은 현재 값(`value`)과 변경 요청 콜백(`onValueChange`)만 받게 하는 패턴이다. 상태를 가진 컴포저블은 **Stateful**, 외부에서 받기만 하는 컴포저블은 **Stateless**라 부른다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/mobile-android/unit03/state-hoisting-flow.png" width="100%">

그림에서 볼 것은 두 가지다. 상태는 소유자 한 곳에만 있고 두 자식은 그 값을 받아 그리기만 한다. 값을 바꾸고 싶은 자식(`SearchField`)은 직접 쓰지 않고 이벤트로 소유자에게 요청한다. 이 **상태는 아래로, 이벤트는 위로** 흐르는 구조가 **단방향 데이터 흐름(UDF)**이다.

<br />

### 3-2. 안티패턴과 개선

```kotlin
// 안티패턴: 검색어를 TextField가 소유 → 형제(목록)가 검색어를 알 수 없음
@Composable
fun SearchField() {
    var query by remember { mutableStateOf("") }
    TextField(value = query, onValueChange = { query = it })
}

// 개선: 상태를 부모로 올리고 자식은 Stateless로 만듦
@Composable
fun SearchField(query: String, onQueryChange: (String) -> Unit) {
    TextField(value = query, onValueChange = onQueryChange)
}

@Composable
fun SearchScreen(viewModel: SearchViewModel = hiltViewModel()) {
    val query by viewModel.query.collectAsStateWithLifecycle()
    val results by viewModel.results.collectAsStateWithLifecycle()
    Column {
        SearchField(query, onQueryChange = viewModel::onQueryChange)
        ResultList(results)                  // 같은 상태를 형제가 함께 사용
    }
}
```

<br />

### 3-3. 어디까지 끌어올릴 것인가

공식 문서의 원칙은 상태를 **읽고 쓰는 모든 컴포저블의 최저 공통 조상**(lowest common ancestor)까지만 올리고, 상태를 쓰는 곳과 가까이 두라는 것이다. 이 조상은 컴포지션 밖에 있어도 되며, 비즈니스 로직 때문에 ViewModel에 올리는 경우가 그렇다.

무조건 ViewModel까지 올리면 UI 전용 상태(펼침 여부 등)가 ViewModel을 채운다. **비즈니스 로직이 그 상태를 읽거나 써야 할 때만** ViewModel로 올리고, 그렇지 않으면 UI에 가까운 곳에 둔다.

> 💡 호이스팅의 이점은 **재사용성·테스트 용이성·단일 진실 원천**이다. Stateless 컴포저블은 Preview와 UI 테스트에서 상태를 직접 주입해 검증할 수 있다 (unit10 참고).

<br />

### 4. 상태 홀더 — 상태를 둘 세 가지 위치

| **위치**                      | **수명**                       | **선택 기준**                                       |
| ----------------------------- | ------------------------------ | --------------------------------------------------- |
| **컴포저블 내부**(`remember`) | 컴포지션 위치                  | 로직이 거의 없고 한 곳에서만 쓰는 단순 UI 상태      |
| **일반 상태 홀더 클래스**     | 컴포지션 위치(`remember`)      | UI 로직이 복잡해져 컴포저블이 비대해질 때           |
| **ViewModel**                 | 화면(소유자) 수명. 컴포지션 밖에 저장 | 구성 변경 생존·비동기 작업·DI가 필요할 때 |

### 4-1. 일반 상태 홀더 클래스

UI 로직을 컴포저블 밖으로 빼되 ViewModel까지는 올리지 않는 방법이다. 복원이 필요하면 `Saver`를 클래스 안에 두고 `rememberSaveable`로 감싼 `rememberXxxState()` 팩토리를 제공한다 (`rememberScrollState`, `rememberLazyListState` 등이 이 관례를 따르는 Compose 라이브러리의 예).

```kotlin
@Stable
class SearchBarState(initialQuery: String, initialExpanded: Boolean = false) {
    var query by mutableStateOf(initialQuery)
        private set
    var expanded by mutableStateOf(initialExpanded)
        private set

    fun onQueryChange(value: String) {
        query = value
        expanded = value.isNotBlank()
    }

    companion object {
        val Saver = listSaver<SearchBarState, Any>(
            save = { listOf(it.query, it.expanded) },
            restore = { SearchBarState(it[0] as String, it[1] as Boolean) },
        )
    }
}

@Composable
fun rememberSearchBarState(initialQuery: String = ""): SearchBarState =
    rememberSaveable(saver = SearchBarState.Saver) { SearchBarState(initialQuery) }
```

<br />

### 4-2. ViewModel 안의 상태 — StateFlow와 mutableStateOf

ViewModel에서 상태를 노출하는 방법은 두 가지다. 공식 문서의 예시도 화면 데이터는 `StateFlow`로, 입력창 값은 `mutableStateOf`로 함께 쓴다.

| **기준**           | **StateFlow**                                    | **mutableStateOf**                        |
| ------------------ | ------------------------------------------------ | ----------------------------------------- |
| **의존성**         | 코루틴만 필요. Compose 없는 모듈·테스트에서도 사용 | Compose runtime에 의존                    |
| **값 가공**        | `combine`·`map`·`stateIn` 등 Flow 연산자         | 연산자 없음. 파생이 필요하면 `snapshotFlow` |
| **컴포저블에서 읽기** | `collectAsStateWithLifecycle()`로 State 변환 필요 | `.value`를 읽으면 자동 추적                |

선택 기준은 **상태가 만들어지는 방식**이다. 저장소의 Flow를 합쳐 만든 화면 상태는 `StateFlow`(`stateIn`)로 만들고, `TextField` 값처럼 UI 요소와 한 쌍으로 읽고 쓰는 단순한 값은 `mutableStateOf`가 간결하다. 어느 쪽이든 외부에는 읽기 전용(`asStateFlow()`, `private set`)으로 노출한다.

> 💡 Flow를 State로 바꿔 읽을 때는 `collectAsStateWithLifecycle()`을 쓴다 (생명주기 인식 수집은 unit06 참고).

<br />

### 5. 흔한 함정

| **함정**                           | **증상**                                   | **해결**                              |
| ---------------------------------- | ------------------------------------------ | ------------------------------------- |
| **ViewModel 상태의 `private set` 누락** | 외부가 마음대로 써서 단방향 흐름이 깨짐   | 읽기 전용 타입으로 노출               |
| **`remember`에 키 누락**           | 인자가 바뀌어도 첫 계산 결과가 계속 쓰임   | `remember(arg) { }`                   |
| **ViewModel 자체를 자식에 전달**   | 자식이 ViewModel에 묶여 Preview·테스트 곤란 | 필요한 값과 콜백만 전달               |
| **`derivedStateOf` 없이 파생 값을 매번 계산** | 자주 바뀌는 상태로 드물게 바뀌는 값을 만들 때 불필요한 재구성 | `derivedStateOf`로 감쌈 (unit04 참고) |
| **같은 정보를 두 곳에 보관**       | 어느 쪽이 진실인지 알 수 없어 화면이 어긋남 | 소유자를 하나로 정하고 나머지는 받아서 그리기만 |

> ⚠️ **상태는 한 곳에서만 소유한다**: ViewModel과 `remember` 양쪽에 같은 값을 두면 둘이 어긋나는 순간부터 버그가 된다.

<br />

### 6. 정리

- 변경 감지는 **Snapshot 상태 객체**, 재구성 사이 유지는 **`remember`**, 구성 변경·프로세스 종료 복원은 **`rememberSaveable`**(작은 값만)
- 자식을 Stateless로 만들면 상태는 아래로, 이벤트는 위로 흐르는 **단방향 데이터 흐름**이 된다
- 호이스팅 높이는 **읽고 쓰는 곳의 공통 조상**까지이며, 비즈니스 로직이 필요할 때만 ViewModel까지 올린다
- 위치 선택은 **컴포저블 로컬 → 상태 홀더 클래스 → ViewModel** 순으로 복잡도와 수명 요구에 따른다
- 재구성 원리는 **unit02**, 안정성과 `derivedStateOf`는 **unit04**, 부수효과는 **unit05**, 상태 수집과 일회성 이벤트는 **unit06**을 참고한다
