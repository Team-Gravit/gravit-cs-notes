## 선언형 UI와 Recomposition

**Jetpack Compose**는 "UI는 상태의 함수다"라는 선언형(Declarative) 모델을 따르며, 상태가 바뀌면 영향받는 컴포저블 함수만 다시 실행하는 **재구성(Recomposition)**으로 화면을 갱신한다. 상태 변경이 어떤 경로로 UI에 도달하고 재구성 범위가 어떻게 결정되는지 이해해야 성능 문제와 이상 동작을 설명할 수 있다.

<br>

### 1. 명령형 UI와 선언형 UI

기존 View 시스템은 객체를 찾아 속성을 **직접 바꾸는 명령형(Imperative)** 방식이고, Compose는 현재 상태에 대한 UI를 **묘사만 하는 선언형** 방식이다.

```kotlin
// 명령형(View 시스템): 상태가 바뀔 때마다 개발자가 직접 화면을 동기화해야 함
fun onCountChanged(count: Int) {
    countText.text = count.toString()
    resetButton.isEnabled = count > 0      // 하나라도 빠뜨리면 화면과 상태가 어긋남
}

// 선언형(Compose): 상태를 읽어 "지금 화면이 어떠해야 하는지"만 서술함
@Composable
fun Counter(count: Int, onReset: () -> Unit) {
    Text(text = count.toString())
    Button(onClick = onReset, enabled = count > 0) { Text("초기화") }
}
```

| **항목**            | **명령형 (View)**                        | **선언형 (Compose)**                          |
| ------------------- | ---------------------------------------- | --------------------------------------------- |
| **UI 갱신 방식**    | 위젯 참조를 얻어 속성을 직접 변경        | 상태 변경 → 함수 재실행으로 **자동 갱신**     |
| **진실의 원천**     | View 객체 내부 상태 + 앱 상태 (이중 관리) | 앱 상태 **하나**                              |
| **흔한 버그**       | 갱신 누락으로 화면과 상태 불일치         | 불필요한 재구성으로 인한 성능 저하            |
| **UI 정의 언어**    | 주로 XML + Kotlin·Java                   | Kotlin만 사용                                 |

> 💡 선언형은 개념적으로 화면 전체를 다시 만들되 **바뀐 부분만 반영**하는 방식이다. 전체를 다시 만들면 비용이 크므로 Compose는 아래 2~3절의 읽기 추적과 건너뛰기로 실제 실행 범위를 줄인다.

<br>

### 2. 상태 변경이 UI로 이어지는 경로

### 2-1. Snapshot 상태와 읽기 추적

- Compose는 `mutableStateOf()`로 만든 **Snapshot 상태**의 변경만 감지함. 일반 변수의 변경은 알 수 없음
- 컴포지션·레이아웃·그리기 중 상태의 `.value`를 **읽으면** 런타임이 "누가 읽었는지"를 기록함 → **읽기 추적(Read Tracking)**
- 이후 그 상태에 쓰기가 발생하면 런타임은 그 상태를 읽은 컴포저블(컴포지션에서 읽은 경우)을 **무효화(Invalidate)**하고 재실행 대상으로 예약하며, 레이아웃·그리기에서 읽은 경우에는 해당 단계만 다시 예약함

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/mobile-android/unit02/state-read-phases.png" width="100%">

컴포지션에서 읽은 상태에 쓰기가 일어나면 Recomposer가 그 상태를 읽은 컴포저블의 재실행을 예약하고, 레이아웃·그리기 단계에서 읽은 상태는 Compose UI가 해당 단계만 다시 예약한다. 그림에서 볼 것은 오른쪽이다. **어느 단계에서 읽었는지**에 따라 다시 실행되는 구간이 달라진다. 컴포지션에서 읽어 재구성이 일어난 뒤에도 UI 트리 결과가 같고 크기·위치가 그대로면 레이아웃·그리기는 생략될 수 있다.

| **단계**     | **하는 일**                                         | **다시 실행되는 작업량**                    |
| ------------ | --------------------------------------------------- | ------------------------------------------- |
| **컴포지션** | 컴포저블을 실행해 UI 트리를 만듦                    | 세 단계 전부를 거칠 수 있어 가장 큼         |
| **레이아웃** | 측정(Measure)과 배치(Place)로 크기·위치를 정함      | 레이아웃과 (위치·크기가 바뀌면) 그리기      |
| **그리기**   | 각 노드가 Canvas에 자신을 그림                      | 그리기만 다시 실행하므로 가장 작음          |

작업량 비교는 "뒤 단계만 다시 실행하는 쪽이 일이 적다"는 구조에서 나온 것이며, 단계별 시간을 측정한 수치는 아니다.

<br>

### 2-2. 읽는 위치에 따른 재실행 범위

| **읽는 곳**                     | **예**                                      | **다시 실행되는 범위**               |
| ------------------------------- | ------------------------------------------- | ------------------------------------ |
| 컴포저블 본문·람다              | `Modifier.offset(x.dp)`, `Text("$count")`   | 컴포지션부터                         |
| 레이아웃 배치 블록              | `Modifier.offset { }`, `layout { }`         | 레이아웃 (위치·크기가 바뀌면 그리기) |
| 그리기 블록                     | `Canvas { }`, `drawBehind { }`              | 그리기만                             |

> 💡 같은 값을 **값으로 넘기느냐, 람다로 넘기느냐**가 읽는 단계를 결정한다. `offset(x.dp)`는 모디파이어를 만드는 컴포지션에서 읽고, `offset { ... }`는 배치 단계에서 읽는다. 람다 모디파이어는 람다 비용이 조금 들지만, 매 프레임 바뀌는 값에서는 재구성을 피하는 이득이 더 크다.

<br>

### 3. 재구성 범위 — 무엇이 다시 실행되는가

### 3-1. 리컴포지션 스코프

- 상태를 읽은 코드가 속한 **가장 가까운 스코프**가 무효화됨. 스코프는 **재시작 가능(restartable)**한 컴포저블 함수와 람다로, 재구성이 시작될 수 있는 진입점임
- `Column`, `Row`, `Box`는 **인라인 함수**라 자체 스코프가 없음. 이 안에서 상태를 읽으면 **이 코드를 담은 바깥 컴포저블 전체**가 무효화됨

```kotlin
@Composable
fun Screen(viewModel: CounterViewModel) {
    val count by viewModel.count.collectAsStateWithLifecycle()
    Column {                              // 인라인 → 스코프가 아님
        Header()                          // count와 무관하지만 Screen 스코프 안에 있음
        Text("현재 값: $count")            // count 읽기 → Screen 전체가 무효화됨
        ExpensiveChart(data = viewModel.chartData)
    }
}
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/mobile-android/unit02/scope-skip.png" width="100%">

`count`가 0에서 1로 바뀌면 `Screen`이 다시 실행되고, 그 안에서 `Header()`와 `ExpensiveChart()`는 호출될 때 인자를 비교해 건너뛴다. `chartData`가 매번 같은 인스턴스라는 가정이다.

<br>

### 3-2. 건너뛰기 조건

건너뛰기는 **부모가 다시 실행되어 자식을 다시 호출할 때** 판정한다.

1. 자식 함수가 **skippable**이어야 함. Kotlin 2.0.20부터 Strong Skipping이 기본이라 restartable 함수는 모두 skippable임
2. 모든 인자가 이전 호출과 같아야 함. 안정적(Stable) 타입은 `equals()`, 불안정 타입은 인스턴스 동일성(`===`)으로 비교함
3. 위 두 조건을 만족하면 건너뜀. 자식이 **직접 읽은 상태**가 바뀌었다면 자식 자신의 스코프가 무효화되므로 인자와 무관하게 실행됨

> ⚠️ Kotlin 2.0.20 **이전**이거나 Strong Skipping을 끈 경우에는 불안정한 인자가 하나라도 있으면 부모가 재구성될 때마다 자식이 재실행된다. 불안정 타입의 판단과 해결은 unit04를 참고한다.

<br>

### 3-3. 읽기 위치를 낮춰 재구성 범위 줄이기

```kotlin
// 안티패턴: 스크롤 오프셋을 컴포지션에서 읽어 부모 전체가 매 프레임 재구성됨
@Composable
fun Parallax(scrollState: ScrollState) {
    val offset = scrollState.value / 2          // 컴포지션 단계에서 읽음
    Column {
        HeavyHeader()
        Image(modifier = Modifier.offset(y = with(LocalDensity.current) { offset.toDp() }), painter = bg, contentDescription = null)
    }
}

// 개선: 배치 람다 안에서 읽어 재구성 없이 레이아웃 단계부터 다시 실행됨
@Composable
fun Parallax(scrollState: ScrollState) {
    Column {
        HeavyHeader()
        Image(
            modifier = Modifier.offset { IntOffset(x = 0, y = scrollState.value / 2) },
            painter = bg, contentDescription = null,
        )
    }
}
```

애니메이션 값도 같은 원리다. `animateColorAsState` 같은 API가 돌려주는 값은 프레임마다 바뀌는 상태이므로, 모디파이어에 값으로 넘기지 않고 **그리기 람다 안에서 읽는다**.

```kotlin
val color by animateColorAsState(if (selected) Color.Cyan else Color.Magenta)

// 컴포지션에서 읽음 → 색이 바뀌는 매 프레임 재구성
Box(Modifier.background(color))

// 그리기 블록에서 읽음 → 재구성·레이아웃 없이 그리기만 다시 실행
Box(Modifier.drawBehind { drawRect(color) })
```

> 💡 상태를 자식에게 값 대신 `() -> T` 람다로 넘기면 읽기가 자식 안으로 내려가 무효화 범위가 자식으로 좁아진다. 다만 재구성을 일으켜 놓고 실제로는 위치나 색만 바꾸고 있다면, 배치·그리기 람다에서 읽는 편이 낫다.

<br>

### 4. 재구성이 만드는 제약 — 컴포저블이 지켜야 할 규칙

재구성은 건너뛰어질 수도, 취소되고 다시 시작될 수도, 프레임마다 일어날 수도 있다. 그래서 컴포저블은 다음을 지켜야 한다.

| **규칙**               | **이유**                                                               |
| ---------------------- | ---------------------------------------------------------------------- |
| **부수효과 금지**      | 재구성이 건너뛰어지거나 취소될 수 있어 실행 횟수를 보장할 수 없음      |
| **멱등성**             | 같은 인자로 몇 번을 실행해도 같은 UI여야 함                            |
| **순서·스레드 가정 금지** | 형제 컴포저블은 어떤 순서로도 실행될 수 있고, 병렬 실행에 대비해야 함 |
| **빠른 실행**          | 애니메이션 중에는 프레임마다 실행될 수 있어 무거운 계산은 `remember`나 ViewModel로 옮김 |

> ⚠️ 현재 Compose는 컴포저블을 병렬로 실행하지 않는다. 다만 앞으로 멀티스레드가 될 수 있다는 전제로 작성하라는 것이 공식 가이드이므로, 본문에서 지역 변수를 바꾸는 코드도 피한다.

```kotlin
// 안티패턴: 본문에서 직접 부수효과 실행 → 재구성마다 이벤트가 중복 전송됨
@Composable
fun ProductScreen(id: Long) {
    analytics.logScreenView(id)        // 재구성될 때마다 호출됨
    Text("상품 $id")
}

// 개선: 부수효과 API로 분리 (unit05 참고)
@Composable
fun ProductScreen(id: Long) {
    LaunchedEffect(id) { analytics.logScreenView(id) }
    Text("상품 $id")
}
```

> 💡 "왜 컴포저블 안에서 네트워크 호출을 하면 안 되나요?"에는 **재구성이 프레임마다도 일어날 수 있고, 취소·건너뛰기 때문에 실행 횟수와 순서를 보장하지 않기 때문**이라고 답한다. 이 성질이 unit05의 부수효과 API가 존재하는 이유다. `LaunchedEffect`·`DisposableEffect`·`SideEffect`의 용도와 key 선택은 unit05에서 다룬다.

<br>

### 5. 흔한 오해와 디버깅

| **오해**                                   | **실제**                                                                  |
| ------------------------------------------ | ------------------------------------------------------------------------- |
| `Column` 안에서 읽으면 `Column`만 재구성된다 | `Column`은 인라인이라 스코프가 아니므로 감싼 컴포저블 전체가 무효화됨      |
| 재구성이 많으면 곧 성능 문제다             | 재구성은 정상 동작임. 프레임 드랍·지연이 실제로 있는지 함께 확인해야 함    |
| 부모가 재구성되면 자식도 모두 다시 실행된다 | 자식은 인자를 비교해 건너뜀. 불안정 인자가 문제가 되는 경우는 3-2의 경고 참고 |

- **Layout Inspector**의 재구성·건너뛰기 횟수 표시로 과도하게 재실행되는 컴포저블을 찾음
- **Compose 컴파일러 리포트**로 각 함수의 skippable·restartable 여부와 불안정한 매개변수를 확인함 (unit04 참고)
- 개발 중 `SideEffect { Log.d(TAG, "재구성") }`를 임시로 넣어 실행 횟수를 셀 수 있음

<br>

### 6. 정리

- **재구성 경로**: 상태 쓰기 → 읽은 스코프 무효화 → 재실행 예약 → 읽은 **단계부터** 레이아웃·그리기
- **재구성 범위**: 상태를 읽은 가장 가까운 스코프이며, 인라인 레이아웃(`Column`·`Row`·`Box`)은 스코프가 아님. 안쪽 자식은 인자 비교로 건너뜀
- **최적화 원칙**: 상태를 쓰는 곳에서 읽고, 프레임마다 바뀌는 값은 배치·그리기 람다에서 읽음
- 상태를 어디에 두고 끌어올릴지는 **unit03**, 안정성과 건너뛰기 최적화는 **unit04**, 부수효과 처리는 **unit05**를 참고한다.
