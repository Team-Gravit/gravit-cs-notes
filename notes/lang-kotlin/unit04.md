## Flow

suspend 함수는 값을 **하나** 돌려주고 끝난다. DB 변경 관찰, 위치·센서 업데이트, 검색어 입력처럼 **값이 시간에 걸쳐 여러 번** 오는 일에는 콜백이나 채널을 직접 다뤄야 했다. **Flow**는 이런 값의 흐름을 코루틴 위에서 방출(emit)하고 수집(collect)하는 추상화다. 이 문서는 cold와 hot 스트림, `StateFlow`·`SharedFlow`, 버퍼링, 예외 처리, 여러 Flow의 결합, 콜백 API 변환을 다룬다.

<br>

### 1. Flow의 기본 구조

- `flow { emit(x) }` 빌더로 생산자를 정의하고, `map`·`filter` 같은 **중간 연산자**를 연결한 뒤, `collect`·`toList`·`first` 같은 **종단 연산자**가 호출될 때 비로소 실행됨
- 기본적으로 **순차 실행**: 값 하나가 생산 → 모든 연산자 통과 → 소비된 뒤에야 다음 값이 생산됨

```kotlin
fun prices(): Flow<Int> = flow {
    for (i in 1..3) {
        delay(100)          // suspend 가능
        emit(i * 100)       // 값 방출
    }
}

suspend fun main() {
    prices()
        .filter { it > 100 }
        .map { "₩$it" }
        .collect { println(it) }   // 종단 연산자: 이때 flow 블록이 실행됨
}
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-kotlin/unit04/flow-pipeline.png" width="100%">

> 💡 `emit`은 suspend 함수이므로 소비자가 느리면 생산자가 **자동으로 대기**한다. 별도의 백프레셔(backpressure) 프로토콜 없이 suspend 자체가 역압 역할을 한다는 점이 RxJava와의 큰 차이다.

<br>

### 2. Cold 스트림과 Hot 스트림

| **구분**           | **Cold (일반 Flow)**                       | **Hot (StateFlow · SharedFlow)**       |
| ------------------ | ------------------------------------------ | -------------------------------------- |
| **실행 시점**      | **collect할 때마다** 처음부터 새로 실행    | 수집자와 무관하게 **이미 활성** 상태   |
| **수집자 간 공유** | 수집자마다 **독립 실행** (N번 collect = N번 실행) | 여러 수집자가 **같은 방출**을 공유 |
| **완료**           | 블록이 끝나면 완료됨                       | 완료되지 않음 (`collect`가 영원히 중단됨) |
| **용도**           | DB 조회, 네트워크 응답, 파일 읽기          | UI 상태, 이벤트 버스, 센서 값          |

```kotlin
val cold = flow { println("실행"); emit(1) }
cold.collect { }   // "실행" 출력
cold.collect { }   // "실행" 또 출력 — 수집자마다 새로 실행됨

val hot = MutableSharedFlow<Int>()
scope.launch { hot.collect { println("A: $it") } }
scope.launch { hot.collect { println("B: $it") } }
hot.emit(1)        // A와 B 모두 같은 값을 받음 (수집자가 없었다면 사라졌을 값)
```

> ⚠️ cold Flow를 여러 곳에서 collect하면 **네트워크 요청이 수집자 수만큼 반복**된다. 하나의 결과를 여러 구독자가 공유해야 한다면 `shareIn`·`stateIn`으로 hot으로 변환해야 한다.

<br>

### 3. StateFlow — 상태 보관용 hot 스트림

- `MutableStateFlow(initial)`로 만들며 **항상 현재 값을 하나 보유**함 (`value`로 동기 접근 가능)
- 새 수집자는 즉시 **현재 값**을 받고(최근 값 1개를 replay), 이후 변경을 계속 받음
- **conflated**: 소비자가 느리면 중간 값을 건너뛰고 **최신 값만** 전달함
- `equals` 기준으로 같은 값을 다시 설정하면 **방출하지 않음** (`distinctUntilChanged`와 같은 방식)

```kotlin
class CounterViewModel(private val scope: CoroutineScope) {
    private val _state = MutableStateFlow(CounterState(count = 0))
    val state: StateFlow<CounterState> = _state.asStateFlow()   // 외부에는 읽기 전용으로 노출

    fun increment() {
        _state.update { it.copy(count = it.count + 1) }   // update는 CAS 기반 원자적 갱신
    }
}
```

- `_state.value = _state.value.copy(...)`는 두 스레드가 동시에 갱신하면 한쪽이 유실될 수 있음. **`update { }`**는 CAS(compare-and-set)로 재시도하므로 안전함
- 상태 클래스는 `data class`로 만들어 `equals`가 값 기준으로 동작하게 해야 중복 방출 억제가 의도대로 작동함 (unit06 참고)

<br>

### 4. SharedFlow — 이벤트 브로드캐스트용 hot 스트림

`MutableSharedFlow`는 세 가지 생성 파라미터로 동작이 결정된다.

| **파라미터**            | **기본값** | **의미**                                                                     |
| ----------------------- | ---------- | ---------------------------------------------------------------------------- |
| **replay**              | 0          | 새 수집자에게 **다시 보내 줄 최근 값의 개수**                                |
| **extraBufferCapacity** | 0          | replay 외에 추가로 보관할 버퍼 크기 (수집자가 느릴 때 emit이 대기하지 않게 함) |
| **onBufferOverflow**    | `SUSPEND`  | 버퍼가 찼을 때: `SUSPEND`(emit 대기) / `DROP_OLDEST` / `DROP_LATEST`         |

```kotlin
// 일회성 UI 이벤트(토스트, 화면 이동) 용도: 느린 수집자 때문에 emit이 막히지 않게 (수집자가 없거나 버퍼가 넘치면 유실)
private val _events = MutableSharedFlow<UiEvent>(
    replay = 0,
    extraBufferCapacity = 64,
    onBufferOverflow = BufferOverflow.DROP_OLDEST
)
val events: SharedFlow<UiEvent> = _events.asSharedFlow()

fun notify(e: UiEvent) {
    _events.tryEmit(e)   // suspend 없이 호출. 이 설정(DROP_OLDEST)에서는 항상 true
}
```

`tryEmit`은 suspend하지 않는 `emit`이다. 반환값은 "plain `emit`이었다면 대기해야 했는가"로 정해진다.

| **상황**                                  | **`tryEmit` 결과**                                                            |
| ----------------------------------------- | ----------------------------------------------------------------------------- |
| **수집자 없음**                           | 항상 `true`. 값은 replay 캐시에만 남고, `replay = 0`이면 **그냥 버려짐**      |
| **수집자 있음 + 버퍼에 여유**             | `true`                                                                        |
| **수집자 있음 + 버퍼 가득 + `SUSPEND`**   | `false` (`emit`이 대기해야 하는 상황. 버퍼가 0이면 수집자가 받기 전까지 해당) |
| **`DROP_OLDEST` · `DROP_LATEST`**         | 대기할 일이 없으므로 `false`가 나오지 않음                                    |

- `true`가 "수집자가 받았다"는 뜻은 아님. 수집자가 없을 때도 `true`이므로, 화면이 백그라운드에 있을 때 이벤트를 잃는 것이 흔한 원인임

> 💡 `StateFlow`는 `replay = 1`, `onBufferOverflow = DROP_OLDEST`인 `MutableSharedFlow`에 초기값을 넣고 `distinctUntilChanged`를 적용한 것과 동작이 같다(공식 문서). "상태"는 StateFlow, "이벤트"는 SharedFlow라는 구분이 기본 선택 기준이다.

<br>

### 5. cold를 hot으로 — shareIn과 stateIn

- `shareIn(scope, started, replay)` → `SharedFlow`, `stateIn(scope, started, initialValue)` → `StateFlow`
- 업스트림 cold Flow를 **주어진 scope에서 수집자 수와 관계없이 하나만 실행**하고 여러 수집자에게 공유함
- `started` 파라미터가 업스트림을 **언제 시작하고 언제 멈출지** 결정함

| **SharingStarted**           | **시작 → 중지**                                          | **적합한 상황**                            |
| ---------------------------- | -------------------------------------------------------- | ------------------------------------------ |
| **Eagerly**                  | 즉시 → scope 취소 시                                     | 항상 최신이어야 하는 전역 상태             |
| **Lazily**                   | 첫 수집자 등장 → scope 취소 시                           | 한 번 시작하면 계속 유지해도 되는 경우     |
| **WhileSubscribed(timeout)** | 첫 수집자 등장 → 마지막 수집자가 떠난 뒤 **timeout 경과** | UI 화면 상태 (화면 회전 등 짧은 이탈 허용) |

```kotlin
val user: StateFlow<User?> = repository.observeUser()        // cold Flow
    .stateIn(
        scope = viewModelScope,
        started = SharingStarted.WhileSubscribed(5_000),      // 5초 내 재구독이면 업스트림 유지
        initialValue = null
    )
```

<br>

### 6. 버퍼링과 속도 차이 처리

기본 Flow는 생산과 소비가 **같은 코루틴에서 순차** 실행되므로, 생산 100ms + 소비 300ms면 값 하나에 400ms가 걸린다. 버퍼링 연산자는 생산자와 소비자를 **별도 코루틴으로 분리**해 이 병목을 해소한다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-kotlin/unit04/buffer-timeline.png" width="100%">

| **연산자**            | **동작**                                                  | **적합한 상황**                              |
| --------------------- | --------------------------------------------------------- | -------------------------------------------- |
| **buffer(n)**         | 생산자를 분리하고 n개까지 버퍼에 쌓음 (기본 64). 유실 없음 | 모든 값을 처리해야 하지만 속도 차이가 있을 때 |
| **conflate()**        | 소비자가 바쁘면 **중간 값을 버리고 최신 값만** 전달       | 진행률·좌표처럼 최신 값만 의미 있을 때       |
| **collectLatest { }** | 새 값이 오면 **진행 중인 소비 블록을 취소**하고 새로 시작 | 최신 값 기준으로 매번 다시 그려야 할 때      |
| **flowOn(ctx)**       | **업스트림**의 실행 컨텍스트를 바꿈 (내부적으로 버퍼 생성) | 생산은 IO, 소비는 Main에서 할 때             |

- conflate는 소비 1 → 소비 3처럼 중간(2)을 건너뛰고, collectLatest는 소비 1이 진행 중일 때 2가 오면 1을 취소하고 2를 시작함(2 진행 중 3이 오면 다시 취소)

> ⚠️ `flowOn`은 **자기보다 위쪽(업스트림)** 연산자에만 영향을 준다. `collect` 블록의 컨텍스트를 바꾸려면 `flowOn`이 아니라 수집 자체를 `withContext`나 다른 스코프에서 해야 한다. 또한 `flow { }` 안에서 `withContext`·`launch(ctx)`로 컨텍스트를 바꿔 `emit`하는 것은 **컨텍스트 보존 규칙 위반**이므로 이런 경우에는 `channelFlow`를 사용한다.

<br>

### 7. 예외와 완료 처리

**7-1. catch 연산자와 try-catch의 차이**

`catch { }`는 자기보다 **위쪽(upstream)** 의 예외만 잡는다. `try { flow.collect { } } catch`로 감싸면 `collect`는 일반 suspend 호출이므로 업스트림과 `collect` 블록의 예외를 **모두** 잡는다.

| **예외가 난 곳**                     | **`catch` 연산자** | **collect를 try-catch로 감쌈** |
| ------------------------------------ | ------------------ | ------------------------------ |
| **flow 블록, catch 위쪽 연산자**     | 잡음               | 잡음                           |
| **catch 아래쪽 연산자, collect 블록** | **못 잡음** (통과) | 잡음                           |
| **catch 블록 자신**                  | 더 아래 catch가 잡음 | 잡음                         |

```kotlin
flow { emitData() }
    .map { computeOne(it) }
    .catch { e -> emit(fallback) }   // emitData, computeOne의 예외만 잡고 대체 값을 방출
    .map { computeTwo(it) }
    .collect { process(it) }         // computeTwo, process의 예외는 catch를 그냥 지나감
```

못 잡는 이유는 **예외 투명성(exception transparency)** 규칙이다. `emit`이 예외를 던지면(= 아래쪽 소비 코드가 실패하면) Flow 구현은 **즉시 값 방출을 멈추고 예외와 함께 완료**해야 한다. 업스트림이 그 예외를 `try/catch`로 삼키고 다시 `emit`하면 런타임이 `IllegalStateException`을 던진다. 그래서 collect 쪽 예외가 업스트림에서 "잡힌" 것처럼 보이면 안 되고, `catch` 연산자는 **아래에서 올라온 예외를 건드리지 않고 통과**시키도록 설계됐다. 업스트림 실패 후 대체 값은 `catch` 블록에서 `emit`한다.

> 💡 `catch`는 취소(CancellationException)도 잡지 않는다. try-catch로 감쌀 때 `catch (e: Exception)`이 취소 예외까지 삼키는 문제는 unit03을 참고한다.

**7-2. catch · retry · onCompletion — 언제 쓰나**

| **연산자**                | **하는 일**                                              | **쓰는 상황**                                   |
| ------------------------- | -------------------------------------------------------- | ----------------------------------------------- |
| **catch**                 | 업스트림 예외를 받아 대체 값을 방출하거나 다시 던짐      | 에러 상태를 UI에 보여 주기, 기본값으로 대체     |
| **retry(n) · retryWhen**  | 예외 시 **업스트림을 처음부터 다시 실행**                | 일시적인 네트워크 오류                          |
| **onCompletion**          | 정상 완료·예외·취소 모두에서 호출, `cause`로 구분 (`finally` 대응) | 로딩 표시 해제, 정리 작업               |

- 재시도는 **원래 Flow를 다시 실행**하는 것이므로, 요청에 부작용이 있으면 중복 실행된다. 같은 요청을 여러 번 보내도 결과가 같은(**멱등한**) 요청에만 적용해야 함
- **대상 예외를 제한**: 일시적 실패(`IOException` 등)만 재시도하고, 잘못된 요청처럼 다시 해도 실패하는 예외는 바로 `catch`로 넘김
- **횟수를 제한하고 간격을 늘림(backoff)**: 즉시·무한 재시도는 장애 난 서버에 요청을 몰아 준다. `retryWhen { cause, attempt -> }`는 predicate 안에서 `delay`를 쓸 수 있어 대기 시간을 attempt에 비례해 늘릴 수 있음. 공식 문서도 원본 Flow를 여러 번 재시도할 때는 `catch`의 폴백 대신 `retryWhen`을 쓰라고 안내함

```kotlin
repository.observeOrders()
    .retryWhen { cause, attempt ->
        if (cause is IOException && attempt < 3) {
            delay(1_000 * (attempt + 1))   // 1초, 2초, 3초로 늘려 가며 대기
            true                            // true면 업스트림 재실행
        } else false
    }
    .onEach { render(it) }                  // 렌더링 예외는 retry 아래라 재시도되지 않음
    .catch { e -> showError(e) }            // 재시도 후에도 남은 예외 + onEach 예외를 처리
    .launchIn(viewModelScope)               // collect를 launch로 감싼 단축 표현
```

Flow 수집은 코루틴 취소를 그대로 따르므로 별도의 구독 해제 코드가 필요 없다 (unit02 참고).

<br>

### 8. 여러 Flow 결합과 평탄화

**8-1. combine과 zip**

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-kotlin/unit04/combine-vs-zip.png" width="100%">

| **구분**           | **combine**                                           | **zip**                                              |
| ------------------ | ----------------------------------------------------- | ---------------------------------------------------- |
| **결합 방식**      | 각 Flow의 **가장 최근 값**끼리 결합                   | **순서(인덱스)대로** 한 쌍씩 결합                    |
| **방출 시점**      | 양쪽이 한 번씩 값을 낸 뒤, **어느 쪽이든 새 값이 올 때마다** | **양쪽 짝이 다 모였을 때만**                  |
| **속도 차이일 때** | 빠른 쪽은 느린 쪽의 최신 값과 계속 결합됨 (중간 값은 결과에 안 쓰임) | 느린 쪽에 맞춰 대기, 한쪽이 끝나면 다른 쪽도 취소됨 |
| **적합한 상황**    | 검색어 + 필터 + 정렬 → 화면 상태 합성                 | 서로 대응되는 두 소스를 짝지을 때 (요청-응답 등)     |

- 두 Flow의 속도가 크게 다르면 combine은 **느린 쪽의 마지막 값이 오래 재사용**되고, zip은 **빠른 쪽이 느린 쪽을 기다리느라 처리량이 느린 쪽에 묶임**. zip에서 한쪽이 끝나면 남은 값은 짝이 없어 버려짐(그림의 `3`)
- UI 상태처럼 "항상 최신 조합"이 필요하면 combine, 짝이 의미 있는 경우에만 zip

**8-2. flatMapConcat · flatMapMerge · flatMapLatest**

값 하나를 **새 Flow로 바꾸고 펼치는** 연산자다. 안쪽 Flow를 어떻게 다루느냐가 다르다.

| **연산자**         | **안쪽 Flow 처리**                                         | **특징**                              |
| ------------------ | ---------------------------------------------------------- | ------------------------------------- |
| **flatMapConcat**  | 하나씩 **순서대로** collect (앞이 끝나야 다음 시작)         | 순서 보장, 느림                       |
| **flatMapMerge**   | **동시에** collect (동시 개수 상한 `concurrency`, 기본값은 `DEFAULT_CONCURRENCY`) | 빠르지만 결과 순서 섞임 |
| **flatMapLatest**  | 새 값이 오면 **이전 안쪽 Flow를 취소**하고 새로 시작        | 최신 값만 의미 있을 때                |

```kotlin
searchQuery                       // StateFlow<String>
    .debounce(300)                // 입력이 300ms 멈췄을 때만 통과
    .distinctUntilChanged()
    .flatMapLatest { q -> repository.search(q) }   // 이전 검색 Flow는 취소
    .flowOn(Dispatchers.IO)       // 위쪽(검색·네트워크)만 IO에서 실행
    .collect { render(it) }       // 호출한 컨텍스트(Main)에서 실행
```

검색어에 `flatMapLatest`를 쓰는 이유는 입력이 바뀌면 이전 검색 결과는 쓸모없기 때문이다. `flatMapConcat`은 느린 이전 요청이 끝나길 기다리느라 최신 검색이 밀리고, `flatMapMerge`는 응답이 뒤바뀌어 **오래된 검색 결과가 최신 결과를 덮어쓸 수 있다**. `flatMapLatest`는 이전 요청을 취소해 둘 다 피한다.

<br>

### 9. 콜백 API를 Flow로 — callbackFlow

위치 리스너처럼 **콜백으로 값을 주는 API**를 Flow로 바꾸는 빌더다. `flow { }` 안에서는 콜백 안에서 `emit`을 직접 부를 수 없다. `emit`은 suspend 함수라 일반 콜백(함수)에서 호출할 수 없고, 콜백은 보통 **다른 스레드·컨텍스트**에서 실행되는데 `flow { }`는 방출 컨텍스트를 바꾸는 것을 금지하기 때문이다(§6).

`callbackFlow`는 이 둘을 **채널**로 해결한다. 블록의 수신자 `ProducerScope`는 `SendChannel`이라 **어느 컨텍스트에서든** 값을 넣을 수 있고, `trySend(값)`은 suspend 없이 호출된다. 값은 채널을 거쳐 수집자에게 전달되며, 채널은 기본 버퍼를 쓴다(`buffer()`로 조정 가능).

```kotlin
fun locationUpdates(source: LocationSource): Flow<Location> = callbackFlow {
    val listener = LocationListener { loc -> trySend(loc) }   // 콜백 → 채널
    source.register(listener)
    awaitClose { source.unregister(listener) }                // 취소·종료 시 해제
}
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-kotlin/unit04/callbackflow-lifecycle.png" width="100%">

- **`awaitClose`가 필요한 이유**: 블록이 끝나면 Flow도 바로 끝난다. `awaitClose`는 수집이 취소되거나 콜백 쪽이 채널을 닫을 때까지 블록을 **중단시켜 두고**, 그때 해제 코드를 실행함
- **빼먹으면**: 블록이 채널이 닫히기 전에 반환되면 `callbackFlow`가 `IllegalStateException`을 던짐. `awaitClose`는 있어도 안에 `unregister`가 없으면 수집이 끝난 뒤에도 콜백이 살아 있는 **누수**가 생김
- `callbackFlow`도 **cold**라서 collect할 때마다 블록이 실행되어 리스너를 새로 등록함
- 해제 코드는 취소와 동시에 호출될 수 있으므로 `unregister`는 스레드 안전해야 함

<br>

### 10. 정리 — 면접·실무 체크포인트

| **질문**                                    | **핵심 답변**                                                                         |
| ------------------------------------------- | ------------------------------------------------------------------------------------- |
| StateFlow와 SharedFlow는 언제 구분하는가?   | **상태**(현재 값 보유, 중복 제거, conflated)는 StateFlow, **이벤트**는 SharedFlow     |
| `WhileSubscribed(5000)`의 의미는?           | 마지막 수집자 이탈 후 5초까지 업스트림을 유지 → 화면 회전 시 재요청 방지              |
| `catch`가 collect의 예외를 못 잡는 이유는?  | 예외 투명성 때문에 아래쪽 예외는 통과시킴 → try-catch로 `collect`를 감싸거나 소비 로직을 `onEach`로 올림 |
| 네트워크 Flow 재시도에서 주의할 점은?       | 멱등한 요청만, 일시적 예외만, 횟수 제한과 backoff를 둔 `retryWhen`                    |
| 검색어 Flow에 flatMapLatest를 쓰는 이유는?  | 이전 요청을 취소해 오래된 응답이 최신 결과를 덮어쓰는 것을 막음                       |
| callbackFlow에서 `awaitClose`는 왜 필요한가? | 블록을 중단시켜 Flow를 유지하고, 취소 시 리스너를 해제해 누수를 막음                  |

- 코루틴 취소·예외 전파의 기본 규칙은 **unit02·unit03**을 참고할 것
