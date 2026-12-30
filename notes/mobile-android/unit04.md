## Compose 안정성과 최적화

재구성(Recomposition)이 불필요하게 넓게 일어나면 스크롤 버벅임과 프레임 드랍으로 이어진다. 컴포저블을 **건너뛸 수 있는지(Skippable)** 판단하는 근거인 **안정성(Stability)**과 람다 memoization, 파생 상태를 효율적으로 만드는 **derivedStateOf**, 리스트 항목의 정체성을 알려주는 **LazyList key**가 Compose 성능 최적화의 축이다. 마지막에는 이를 **측정하고 진단하는 순서**를 다룬다.

<br>

### 1. 건너뛰기와 안정성

- unit02에서 본 것처럼, 재구성 대상 스코프 안에 있어도 **모든 인자가 이전과 같으면 컴포저블은 실행을 건너뜀**
- "같다"의 기준은 **인자 타입의 안정성**과 컴파일러 모드(Strong Skipping)가 정함
- Strong Skipping은 **Kotlin 2.0.20부터 기본 활성화**. 그 이전 버전은 `composeCompiler { enableStrongSkippingMode = true }`로 직접 켜야 함

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/mobile-android/unit04/skip-compare.png" width="100%">

그림에서 볼 것은 ②와 ③의 차이다. 같은 `List<User>` 인자라도 모드에 따라 "같은 참조면 건너뜀"과 "항상 재실행"으로 갈린다.

<br>

### 2. 안정성 추론

### 2-1. 안정적 타입의 조건

컴파일러는 다음 조건을 만족하는 타입을 **안정적(Stable)**으로 추론한다.

- 두 인스턴스의 `equals` 결과가 **영원히 변하지 않음**
- 공개 프로퍼티가 바뀌면 **컴포지션에 통지됨** (`MutableState`처럼)
- 모든 공개 프로퍼티의 타입 역시 안정적임

| **타입**                                        | **판정**     | **이유**                                              |
| ----------------------------------------------- | ------------ | ----------------------------------------------------- |
| **기본형·String·함수 타입**                     | **안정적**   | 불변이거나 값 비교가 안전함                           |
| **`val`만 가진 data class (안정적 필드만)**     | **안정적**   | 불변 + 구조적 `equals`                                |
| **`MutableState<T>`**                           | **안정적**   | 변경 시 Compose에 통지됨                              |
| **`var`를 가진 클래스**                         | 불안정       | 통지 없이 값이 바뀔 수 있음                           |
| **`List`·`Map`·`Set` (코틀린 표준 인터페이스)** | 불안정       | 구현체가 `MutableList`일 수 있어 불변을 보장 못함     |
| **Compose 컴파일러를 안 쓴 모듈의 클래스**      | 불안정(기본) | 컴파일러가 안정성을 추론할 근거가 없음 (2-4 참고)     |

> ⚠️ 가장 자주 걸리는 함정은 **`List<T>`**다. `listOf()`로 만든 읽기 전용 목록이어도 타입이 `List` 인터페이스이므로 불안정으로 취급한다. 다만 Strong Skipping에서는 불안정이 곧 "항상 재실행"은 아니고, **같은 참조가 오면 건너뛴다**. 문제는 재구성마다 `filter`·`map`으로 새 `List`를 만들어 넘기는 코드다.

<br>

### 2-2. Strong Skipping

| **항목**                          | **꺼짐 (2.0.20 미만 기본)**  | **켜짐 (2.0.20부터 기본)**                |
| --------------------------------- | ---------------------------- | ----------------------------------------- |
| **불안정 인자를 가진 컴포저블**   | 건너뛸 수 없음               | 건너뛸 수 있음 (restartable이면 모두)     |
| **불안정 인자의 비교**            | 비교하지 않음                | **참조 동일성(`===`)**                    |
| **안정 인자의 비교**              | `equals()`                   | `equals()`                                |
| **컴포저블 안의 람다**            | 안정 값만 캡처하면 memoize   | 캡처 값을 키로 **자동 `remember`**        |

- 개별 예외 처리: 건너뛰기를 막으려면 `@NonSkippableComposable`, 람다 memoize를 막으려면 `@DontMemoize`
- 값이 같은 새 인스턴스가 계속 만들어지는 구조(`items.filter { }` 결과를 매번 전달 등)는 `===`가 달라서 여전히 재실행됨

> 💡 "Strong Skipping이 있으면 `@Immutable`이 필요 없나요?"에는 **대부분 필요 없다**고 답한다. 필요한 때는 컴파일러가 추론하지 못하는 클래스의 값이 같은 새 인스턴스가 반복해서 만들어지고, 그 클래스의 `equals()`가 싸서 `equals()` 비교가 이득일 때다.

<br>

### 2-3. 안정성을 확보하는 방법

우선순위는 **① 새 인스턴스를 만들지 않기 → ② 추론이 가능하게 불변으로 만들기 → ③ 어노테이션·설정으로 보증**이다.

```kotlin
// 문제: 재구성마다 새 List가 만들어져 UserList가 매번 재실행됨
@Composable
fun UserScreen(users: List<User>, query: String) {
    UserList(users.filter { it.name.contains(query) })
}

// 개선 ①: 입력이 같으면 같은 참조를 유지 (ViewModel에서 가공해도 됨)
@Composable
fun UserScreen(users: List<User>, query: String) {
    val shown = remember(users, query) {
        users.filter { it.name.contains(query) }
    }
    UserList(shown)
}
```

```kotlin
// 개선 ②: val + 안정 타입이면 Compose 모듈에서는 어노테이션 없이 안정
data class User(val name: String, val age: Int)

// 개선 ③: 추론이 불가능한 작은 모델에 계약을 보증
@Immutable                    // "생성 후 절대 바뀌지 않는다"
data class UiSummary(val id: Long, val title: String)

@Stable                       // "바뀌면 반드시 Compose에 통지한다"
class ScrollController { var offset by mutableIntStateOf(0) }
```

| **수단**                                        | **약속·효과**                                         | **어기거나 남용하면**                              |
| ----------------------------------------------- | ----------------------------------------------------- | -------------------------------------------------- |
| **`@Immutable`**                                | 모든 공개 값이 생성 후 불변                           | 컴파일러는 검증 안 함 → 화면 갱신 누락 버그        |
| **`@Stable`**                                   | 값이 바뀌어도 Snapshot에 통지됨                       | 통지 없이 바꾸면 갱신 누락                         |
| **`ImmutableList`** (kotlinx.collections.immutable) | 인자가 stable로 분류됨                            | 다른 인스턴스가 넘어올 때마다 **원소를 하나씩 `equals()` 비교** |

- 컬렉션을 든 모델에 `@Stable`·`@Immutable`을 붙이거나 `ImmutableList`로 바꾸면 새 인스턴스가 올 때의 비교 비용이 `===`(싸다)에서 **원소 전체 `equals()`**로 올라감. 큰 목록, 특히 `LazyColumn` 항목에서는 재구성하는 쪽이 더 쌀 수 있음
- 따라서 컬렉션은 **참조를 유지**(ViewModel 캐싱, `remember`)하는 쪽을 먼저 택하고, 참조를 못 지키고 벤치마크로 이득이 확인될 때만 불변 컬렉션을 씀
- **안정성 설정 파일**(Compose Compiler 1.5.5부터): 직접 고칠 수 없는 클래스를 안정으로 취급하게 함. 텍스트 파일에 한 줄당 클래스 하나(`java.time.LocalDateTime`, 패키지 전체는 `com.datalayer.**`)를 적고, 패턴의 `*`·`**`는 이름 전체 단위로만 쓸 수 있음(`*Model*` 같은 부분 일치는 불가)

```kotlin
composeCompiler {
    stabilityConfigurationFile =
        rootProject.layout.projectDirectory.file("stability_config.conf")
}
```

<br>

### 2-4. 멀티 모듈에서 추론이 달라지는 이유

- 컴파일러는 클래스가 참조하는 **모든 비기본 타입이 명시적으로 stable이거나, 같이 Compose 컴파일러로 빌드된 모듈에 있을 때만** 안정성을 추론함
- 데이터 계층이 별도 모듈(권장 구조)이면 그 모듈은 Compose 컴파일러를 안 거쳐서, 같은 `val` data class인데도 **UI 모듈의 모델은 stable, 데이터 모듈의 모델은 unstable**로 나옴. 외부 라이브러리도 마찬가지
- Strong Skipping에서는 이런 클래스도 같은 인스턴스면 `===`로 건너뜀. 값이 같은 새 인스턴스가 자주 생기는 작고 평평한 모델만 아래 중 하나로 대응

| **대응**                                              | **비고**                                                      |
| ----------------------------------------------------- | ------------------------------------------------------------- |
| **안정성 설정 파일에 클래스 등록**                    | 컴파일러가 모듈마다 따로 돌므로 모듈별로 다른 파일을 주거나, 루트 파일 하나를 각 모듈에 넘길 수 있음 |
| **데이터 모듈에도 Compose 컴파일러 적용·어노테이션**  | Compose UI가 아닌 Compose runtime 의존성만 추가됨             |
| **UI 모듈에서 UI용 래퍼 클래스로 감싸기**             | 데이터 모듈은 건드리지 않음                                   |

<br>

### 3. 람다와 재구성 전파

- 컴파일러는 **람다를 항상 stable로 취급**함. 문제는 "불안정한 람다"가 아니라 **재구성마다 새 인스턴스가 할당되면 자식의 인자가 달라 보인다**는 점
- Strong Skipping이 켜져 있으면 컴포저블 안의 모든 람다가 `remember(캡처 값들) { ... }`로 감싸짐. 키 비교 규칙은 인자와 같음 (불안정 키는 `===`, 안정 키는 `equals()`)
- 꺼져 있으면 컴파일러가 안정적인 값만 캡처한 람다만 memoize하므로, 불안정한 값을 캡처한 람다는 직접 `remember`해야 함

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/mobile-android/unit04/lambda-memo.png" width="100%">

그림의 ③처럼 **캡처한 값이 바뀌면 새 람다**가 만들어지고, 그 람다를 받은 자식이 재구성된다. 이것이 캡처 값 변경이 재구성으로 전파되는 경로다.

```kotlin
// 문제: 매 프레임 바뀌는 offset을 캡처 → 람다가 매번 새로 만들어짐
Header(onClick = { log(offset) })

// 개선: 상태를 읽는 시점을 람다 안으로 미룸 (캡처는 State 쪽 한 번)
Header(onClick = { log(offsetState.value) })
```

| **캡처하는 것**                          | **람다가 새로 만들어지는 때**                  |
| ---------------------------------------- | ---------------------------------------------- |
| **`viewModel` (같은 인스턴스 유지)**     | 안 바뀜 → 항상 재사용                          |
| **항목 하나(`item`)**                    | 그 항목의 참조(또는 equals)가 바뀔 때          |
| **자주 바뀌는 값(`offset`, 입력 텍스트)** | 값이 바뀔 때마다 → 자식이 따라 재구성          |

- **메서드 참조 vs 인라인 람다**: 차이는 문법이 아니라 **캡처 목록**이다. `viewModel::onClick`은 `viewModel`만, `{ viewModel.onClick(item) }`은 `viewModel`과 `item`을 캡처함. 둘 다 같은 규칙으로 memoize되고, 캡처 중 하나라도 바뀌면 새 인스턴스가 됨
- 리스트에서는 `onClick: (Item) -> Unit` 하나를 내려주고 항목이 자기 `item`을 넘겨 호출하게 하면 항목별 람다를 만들지 않아도 됨
- 직접 최적화가 필요한 경우: 캡처 값이 **자주 바뀔 때**(위 코드처럼 읽기를 미룸), 캡처가 **값이 같은 새 인스턴스**일 때(2-3 참고), memoize를 일부러 막아야 할 때(`@DontMemoize`)

<br>

### 4. derivedStateOf — 파생 상태의 갱신 빈도 줄이기

- **자주 바뀌는 상태**에서 **드물게 바뀌는 값**을 계산할 때 사용함
- 계산 결과가 이전과 같으면 이 값을 읽은 컴포저블을 **무효화하지 않음** → 재구성 횟수가 결과 변경 횟수로 줄어듦

```kotlin
// 안티패턴: 첫 항목 인덱스(스크롤 중 자주 변경)를 직접 읽음 → 인덱스가 바뀔 때마다 재구성됨
val visible = listState.firstVisibleItemIndex > 0

// 개선: 결과(Boolean)가 바뀔 때만 재구성됨
val visible by remember {
    derivedStateOf { listState.firstVisibleItemIndex > 0 }
}
```

| **상황**                                      | **적합한 도구**   | **이유**                                         |
| --------------------------------------------- | ----------------- | ------------------------------------------------ |
| **입력은 자주, 결과는 가끔 변함**             | `derivedStateOf`  | 결과가 같으면 무효화를 막아 재구성을 줄임        |
| **입력 변경 = 결과 변경** (포매팅, 단순 매핑) | `remember(key) { }` | 매번 결과가 바뀌므로 파생 상태의 이점이 없음   |
| **입력이 컴포저블 인자(상태 아님)**           | `remember(arg) { }` | 인자는 Snapshot 추적 대상이 아니므로 키로 갱신 |

> ⚠️ `derivedStateOf` 블록 안에서 읽는 **Snapshot 상태**(`listState.firstVisibleItemIndex`)를 `remember`의 키로 넘기면 상태가 바뀔 때마다 `derivedStateOf`가 새로 만들어져 효과가 사라진다. 키로 넘길 것은 **컴포저블 인자**뿐이다.

<br>

### 5. LazyList key와 contentType

- `LazyColumn`은 기본적으로 항목의 **위치(인덱스)**를 식별자로 씀
- 맨 앞에 삽입하면 모든 위치에 다른 데이터가 들어와 **보이는 항목이 모두 재구성**되고, `remember` 상태는 항목이 아니라 위치에 남음
- `key`로 고유 ID를 주면 이동한 항목의 컴포지션과 `remember` 상태를 그대로 재사용함

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/mobile-android/unit04/key-shift.png" width="100%">

그림의 둘째 줄을 보면 A의 "펼침" 상태는 **A가 아니라 0번 자리**에 붙어 있어서 X가 펼쳐진 채 나타난다. 셋째 줄은 상태가 항목을 따라 이동한다.

```kotlin
LazyColumn {
    items(
        items = messages,
        key = { it.id },
        contentType = { if (it.isMine) "mine" else "others" },
    ) { message ->
        MessageRow(message, modifier = Modifier.animateItem())
    }
}
```

- key는 목록 안에서 **유일**해야 하고(중복이면 런타임 예외), **Bundle에 저장 가능한 타입**이어야 함. 항목 안의 `rememberSaveable`을 복원하는 데 쓰이기 때문. `Int`·`Long`·`String` 같은 기본 타입이 무난함
- 공식 문서는 인덱스나 `hashCode()`를 key로 쓰지 말라고 함 (인덱스는 기본값인 위치 기반 식별과 같음)
- `Modifier.animateItem()`은 **key가 있어야** 항목의 추가·삭제·이동 애니메이션이 제대로 동작함
- `contentType`은 레이아웃이 다른 항목(헤더·광고·일반 행)이 섞일 때 같은 유형끼리만 컴포지션을 재사용하게 함 (RecyclerView의 viewType과 같은 역할, unit09 참고)

<br>

### 6. 그 밖의 최적화 습관

- **상태 읽기 지연**: 매 프레임 바뀌는 값은 `Modifier.offset { }`, `graphicsLayer { }`, `drawBehind { }` 람다 안에서 읽어 레이아웃·그리기 단계만 재실행 (unit02 참고)
- **계산은 컴포저블 밖에서**: 정렬·필터는 ViewModel에서 하거나 `remember`로 캐시해 새 참조가 계속 생기지 않게 함
- **역방향 쓰기(Backwards Write) 금지**: 컴포지션 중에 이미 읽은 상태에 쓰면 무한 재구성 루프가 생김. 상태는 이벤트 핸들러에서만 씀

<br>

### 7. 측정과 진단

### 7-1. 진단 순서

| **단계**                        | **도구**                                      | **확인할 것**                                              |
| ------------------------------- | --------------------------------------------- | ---------------------------------------------------------- |
| **① 어디서 재구성되나**         | Layout Inspector (Android Studio)             | 컴포저블별 재구성·건너뜀 횟수                              |
| **② 왜 건너뛰지 못하나**        | 컴파일러 리포트                               | 인자·클래스의 안정성, skippable 여부                       |
| **③ 실제로 느린가**             | Macrobenchmark, 컴포지션 트레이싱             | 프레임 시간·CPU 영향 (횟수가 아니라 시간으로 판단)         |

- 건너뛰기도 공짜가 아님: Compose는 건너뛸 수 있는 컴포저블의 인자를 슬롯 테이블에 저장하고 재구성 때마다 비교함. 비싼 `equals()`는 가벼운 컴포저블을 다시 실행하는 것보다 느릴 수 있으므로 **재구성 횟수만 보고 판단하지 않음**
- 측정은 반드시 **릴리스 빌드**에서 함

### 7-2. 컴파일러 리포트 읽기

리포트는 기본 꺼져 있고, 모듈의 `build.gradle`에서 켠다.

```kotlin
composeCompiler {
    reportsDestination = layout.buildDirectory.dir("compose_compiler")
    metricsDestination = layout.buildDirectory.dir("compose_compiler")
}
```

| **파일**                    | **내용**                                         |
| --------------------------- | ------------------------------------------------ |
| **`<모듈>-composables.txt`** | 컴포저블별 restartable·skippable 여부와 인자별 stable/unstable |
| **`<모듈>-classes.txt`**    | 클래스별 안정성과 불안정한 필드                  |
| **`<모듈>-composables.csv`** | composables.txt의 CSV 버전 (스프레드시트용)      |

`metricsDestination`은 모듈 전체 통계(컴포저블 수 등)를 낸다. 읽는 법은 아래와 같다.

```kotlin
restartable skippable fun SnackCollection(
  stable snackCollection: SnackCollection
)
restartable fun HighlightedSnacks(
  unstable snacks: List<Snack>
)
```

- 첫 줄 접두어가 **restartable skippable**이면 건너뛸 수 있음. **restartable**만 있으면 재구성은 되지만 건너뛰지 못함
- 인자 앞의 `stable`/`unstable`이 원인. `unstable`이면 `classes.txt`에서 어느 필드(`unstable val tags: Set<String>` 등)가 원인인지 찾음
- Strong Skipping이 켜져 있으면 restartable 컴포저블은 거의 모두 skippable로 나옴. `restartable`만 남는 것은 `@NonSkippableComposable`을 붙였거나, restartable 자체가 아닌 컴포저블이거나, 위 둘째 예시처럼 Strong Skipping이 꺼진 환경일 때임. 이때는 `unstable`이 **문제의 표시가 아니라 `===` 비교를 받는다는 표시**임

**어떤 항목을 먼저 고치나**: skippable이 아니거나 `unstable` 인자를 받으면서 **자주 재구성되는 곳**(리스트 항목, 애니메이션·스크롤 중 영향받는 영역)이고, **재구성 비용이 큰 곳**이다. 반대로 모든 컴포저블을 skippable로 만드는 것은 목표가 아니다. 다음 경우에는 강제로 skippable로 만들 이유가 없다.

- 재구성이 거의 일어나지 않는 컴포저블
- 안에서 skippable 컴포저블만 호출하는 컴포저블
- 인자가 많거나 컬렉션 모델의 `equals()`가 비싸서 **비교 비용이 재실행 비용을 넘는** 컴포저블

### 7-3. 릴리스 빌드에서 측정

디버그 빌드는 성능 비용이 붙고 R8 최적화도 적용되지 않아 실제 병목을 가리기 쉬우므로, 재구성 최적화의 효과는 반드시 **릴리스 빌드**에서 측정한다. 앱 시작처럼 코드가 처음 실행되는 구간의 속도는 재구성 최적화가 아니라 빌드·컴파일 설정의 영역이다.

<br>

### 8. 정리

- 건너뛰기 여부는 **인자 안정성 + 모드**가 정하고, 최적화는 새 인스턴스·새 람다가 반복 생성되는 지점을 찾는 일임
- 컬렉션은 **참조를 유지**하는 것이 먼저이고, `@Immutable`·`ImmutableList`는 비교 비용을 올리므로 근거가 있을 때만 씀
- 재구성 범위는 읽기 미루기, 파생 상태는 `derivedStateOf`, 리스트는 `key`로 줄임
- 판단은 Layout Inspector → 컴파일러 리포트 → 릴리스 빌드 벤치마크 순으로 함
