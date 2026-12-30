## 뷰 모디파이어와 재사용 설계

SwiftUI의 **뷰 모디파이어(View Modifier)**는 뷰를 "수정"하는 것이 아니라 **기존 뷰를 감싼 새로운 뷰를 반환**한다. 그래서 적용 순서에 따라 결과가 달라지고, 어떤 값이 자식에게 내려가는지도 모디파이어 종류에 따라 갈린다. 이 유닛은 모디파이어의 동작 원리, 순서 함정, 커스텀 모디파이어, 값의 전파 방향, 그리고 **뷰를 언제·어떻게 분리할지**의 기준을 다룬다.

<br>

### 1. 모디파이어는 뷰를 감싼다

`.padding()`, `.background()` 같은 모디파이어는 `View`의 메서드이며, 호출하면 `ModifiedContent<원본, 모디파이어>` 타입의 **새로운 뷰**를 반환한다. 원본 뷰는 바뀌지 않는다.

```swift
let v = Text("안녕")
    .padding()          // ModifiedContent<Text, 패딩 모디파이어>
    .background(.yellow) // ModifiedContent<ModifiedContent<Text, …>, 배경 모디파이어>
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/mobile-ios/unit04/modifier-wrapping.png" width="100%">

그림에서 번호는 호출 순서다. 나중에 호출한 모디파이어일수록 **바깥 상자**가 되고, 레이아웃은 바깥에서 안쪽으로 크기를 제안하고 안쪽에서 바깥으로 보고하므로(unit06 참고) **순서가 곧 레이아웃 결과**다.

> ⚠️ **흔한 오해**: "`.background(.yellow)`는 Text의 배경색 속성을 바꾼다." 실제로는 Text를 그대로 둔 채 그 뒤에 색을 깐 새 뷰로 **감싼다**. 그래서 `.padding()`을 어디에 두느냐에 따라 색이 칠해지는 범위가 달라진다.

<br>

### 2. 적용 순서에 따른 결과 차이

```swift
Text("A").padding(16).background(.yellow)   // A: 배경이 여백까지
Text("B").background(.yellow).padding(16)   // B: 배경은 글자 크기만
Text("C").frame(width: 200, height: 80).background(.yellow)  // 배경이 200×80 전체
Text("D").background(.yellow).frame(width: 200, height: 80)  // 배경은 글자 크기, 200×80 안에 가운데 배치
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/mobile-ios/unit04/padding-background-order.png" width="100%">

Text가 40×20을 쓴다고 가정하고 A·B를 따라가 보면 차이가 생기는 지점이 보인다.

| **단계**                | **A `.padding(16).background()`** | **B `.background().padding(16)`** |
| ----------------------- | --------------------------------- | --------------------------------- |
| **① Text가 보고**       | 40×20                             | 40×20                             |
| **② 안쪽 모디파이어**   | padding: 16씩 더해 **72×52**      | background: 자식 크기 그대로 **40×20** |
| **③ 바깥 모디파이어**   | background: padding 크기 **72×52**에 맞춤 | padding: 16씩 더해 **72×52**  |
| **④ 색이 칠해지는 곳**  | 72×52 전체                        | 40×20 (여백은 투명)               |

다른 조합도 같은 원리로 읽는다. 앞의 세 행은 순서가 바꾸는 결과와 그 조합을 쓰는 곳이고, 뒤의 두 행은 "안쪽 뷰에 적용한 효과는 바깥 모디파이어가 건드리지 못한다"는 규칙의 결과다.

| **조합**                         | **결과**                                  | **용도·대응**                               |
| -------------------------------- | ----------------------------------------- | ------------------------------------------- |
| `.padding().background()`        | 배경이 **여백 포함** 영역을 채움          | 버튼·태그 형태의 칩 UI                      |
| `.background().padding()`        | 배경은 콘텐츠만, 바깥 여백은 투명         | 다른 뷰와의 간격 확보                       |
| `.frame().background()`          | 배경이 **프레임 전체**                    | 고정 크기 카드                              |
| `.cornerRadius()` 후 `.border()` | 테두리는 각진 채로 남음                   | `.overlay(RoundedRectangle().stroke())`     |
| `.shadow()` 후 `.clipped()`      | 그림자가 잘릴 수 있음 (clip이 경계 밖 내용을 숨기므로) | `.clipped()`(또는 `clipShape`) **뒤에** `.shadow()` |

- `cornerRadius`는 뷰를 둥근 프레임으로 **잘라 내는** 모디파이어다. 잘린 뷰를 다시 감싼 `border`는 그 잘림의 영향을 받지 않아 각진 채로 남는다(감싸기 규칙에서 나온 추론이다). (`cornerRadius`는 deprecated이며 `clipShape(_:style:)` 또는 `fill(style:)`을 쓰라고 안내한다)
- `clip`은 레이아웃 경계 밖 내용을 숨기므로, 안쪽에 이미 붙은 그림자도 잘린다고 볼 수 있다(감싸기 규칙에서 이끌어 낸 결론이다). 그래서 그림자는 clip보다 **바깥**에 둔다.

> ⚠️ 탭 영역도 순서에 좌우된다. 제스처는 자기가 붙은 뷰의 영역에서만 반응하므로 `.onTapGesture{}.padding()`은 패딩이 제스처 **바깥**이라 여백이 반응하지 않고, `.padding().onTapGesture{}`는 여백까지 탭된다. `VStack`·`HStack` 같은 스택의 빈 공간(콘텐츠가 없는 영역)은 기본적으로 탭을 받지 않으므로, 빈 영역까지 탭을 받으려면 `.contentShape(Rectangle())`로 히트 테스트용 모양을 정한다. 보통 제스처보다 앞(체인에서 먼저)에 두는 것이 관례다.

<br>

### 3. 커스텀 모디파이어

### 3-1. ViewModifier 프로토콜

같은 모디파이어 조합이 세 곳 이상 반복되면 `ViewModifier`로 추출한다. (공식 기준이 아니라 실무에서 널리 쓰는 경험칙이다. 두 곳이라도 조합이 자주 바뀌면 일찍 뽑을 수 있다.) `body(content:)`에서 `content`가 원본 뷰다.

```swift
struct CardStyle: ViewModifier {
    @Environment(\.colorScheme) private var scheme   // 환경값을 읽는다
    var cornerRadius: CGFloat = 12

    func body(content: Content) -> some View {
        content
            .padding(16)
            .background(Color(.secondarySystemBackground))
            .clipShape(RoundedRectangle(cornerRadius: cornerRadius))
            .shadow(color: .black.opacity(scheme == .dark ? 0 : 0.08),
                    radius: 8, y: 2)
    }
}

extension View {
    func cardStyle(cornerRadius: CGFloat = 12) -> some View {
        modifier(CardStyle(cornerRadius: cornerRadius))
    }
}
```

사용은 `VStack { /* ... */ }.cardStyle()`처럼 한다. `extension`은 호출을 보기 좋게 감싸는 용도다.

<br>

### 3-2. 상태와 환경값은 ViewModifier에서만 쓴다

| **구분**                  | **`extension View`의 메서드**       | **`ViewModifier` 구조체**           |
| ------------------------- | ----------------------------------- | ----------------------------------- |
| **`@State` 소유**         | 불가 (익스텐션에는 저장 프로퍼티를 둘 수 없다) | 가능                      |
| **`@Environment` 읽기**   | 불가 (같은 이유)                    | 가능                                |
| **적합한 경우**           | 모디파이어를 이어 붙이기만 할 때    | 상태·환경값에 반응하는 스타일       |

`@State`·`@Environment` 같은 프로퍼티 래퍼는 구조체의 **저장 프로퍼티**로 선언해야 한다. `DynamicProperty` 문서는 뷰가 `body`를 다시 계산하기 전에 이런 프로퍼티에 값을 채워 준다고 설명한다. 문서는 뷰 기준으로 설명하며, `ViewModifier`에서 같은 방식으로 쓰는 것은 널리 쓰이는 실무 관행이다. 확장 메서드에는 저장 프로퍼티를 둘 수 없으니 이런 래퍼를 선언할 수 없다.

```swift
struct Expandable: ViewModifier {
    @State private var expanded = false           // 모디파이어가 소유하는 상태
    func body(content: Content) -> some View {
        content
            .frame(maxHeight: expanded ? nil : 80, alignment: .top)
            .clipped()
            .onTapGesture { expanded.toggle() }
    }
}
```

**상태는 감싸진 뷰의 정체성에 매인다** (정체성은 unit01 참고). 모디파이어 안의 `@State`도 그 뷰가 화면에 머무는 동안 유지되고, 정체성이 바뀌면 새로 시작될 것으로 예상된다. 아래 표는 정체성 규칙에서 이끌어 낸 예상 동작이다.

| **적용 방식**                                          | **flag가 바뀔 때 `expanded`**   |
| ------------------------------------------------------ | ------------------------------- |
| `v.modifier(Expandable())` 항상 적용                   | 유지                            |
| `v.modifier(Expandable(isOn: flag))` 값만 조건으로     | 유지                            |
| `if flag { v.modifier(Expandable()) } else { v }`      | **초기화될 수 있음** (두 분기가 다른 뷰) |

<br>

### 3-3. 조건부 모디파이어의 함정

```swift
// 안티패턴: 조건에 따라 뷰 타입이 갈라져 정체성이 바뀜
extension View {
    @ViewBuilder
    func `if`<T: View>(_ cond: Bool, transform: (Self) -> T) -> some View {
        if cond { transform(self) } else { self }
    }
}
Text("hi").if(isHighlighted) { $0.foregroundStyle(.red) }

// 개선: 항상 같은 모디파이어를 적용하고 "값"만 조건으로 바꿈
Text("hi").foregroundStyle(isHighlighted ? .red : .primary)
Text("hi").opacity(isVisible ? 1 : 0)            // if로 뷰를 빼는 대신
```

`if/else`는 두 분기를 서로 다른 뷰로 취급하므로 위 표처럼 상태가 초기화될 수 있고 애니메이션이 끊긴다. `.if` 확장도 결국 `if/else`를 감싼 것이라, 뷰 타입이 갈라지면 `if/else`와 똑같이 구조적 정체성이 바뀐다. 그래서 "조건부로 감쌀지 말지"보다 항상 감싸고 **값만 조건부로** 바꾸는 것이 기본 원칙이다.

**AnyView로 감추면 해결될까?** 아니다. `AnyView`는 타입을 지워 컴파일은 통과시킬 뿐이고, 공식 문서대로 감싼 뷰의 타입이 바뀌면 **이전 계층이 파괴되고 새 계층이 만들어진다**. 상태·애니메이션이 끊기는 문제가 그대로 남는다.

- 분기 결과가 다른 타입이면 `@ViewBuilder`, `Group`, 제네릭을 먼저 쓴다
- 타입 지우기가 불가피한 때는 **런타임에 정해지는 서로 다른 뷰 타입을 하나의 변수·컬렉션에 담아야 할 때**(라우팅 테이블, 플러그인 화면)로 좁다. 이때도 분기가 자주 바뀌지 않는 곳에 한정한다

<br>

### 4. 전파되는 모디파이어와 그렇지 않은 모디파이어

| **종류**                | **예**                                        | **동작**                                          |
| ----------------------- | --------------------------------------------- | ------------------------------------------------- |
| **환경값을 설정**       | `.font`, `.foregroundStyle`, `.environment`   | 값이 환경에 실려 **하위 뷰 전체**로 내려감        |
| **배치·그리기를 변경**  | `.padding`, `.background`, `.frame`, `.overlay` | **감싼 뷰 하나**에만 적용, 자식에게 내려가지 않음 |

둘 다 새 뷰를 반환하며, 차이는 **그 뷰가 무엇을 바꾸느냐**에서 나온다. `.font`는 공식 문서대로 기본 폰트가 "환경의 일부로 뷰 계층을 따라 내려가는" 값을 설정하고, `.padding`은 감싼 뷰의 바깥에 여백만 더한다. 그래서 `VStack { Text("a"); Text("b") }.font(.caption)`은 두 Text에 모두 적용되지만, 같은 곳에 `.padding()`을 쓰면 스택 전체에 한 번만 붙는다.

환경 값은 **가장 가까운 지정이 이긴다**. 자식이 직접 지정하면 부모의 기본값을 덮어쓴다 (`.font` 문서도 "개별 뷰나 컨테이너에서 덮어쓰지 않는 한" 유지된다고 설명한다).

**재사용 컴포넌트에 주는 의미**: 컴포넌트 안쪽 Text에 `.font(.headline)`을 박아 두면, 호출부가 컴포넌트 바깥에서 `.font(.title)`을 줘도 안쪽 지정이 더 가까워서 **이긴다**. 덮어쓰게 하려면 지정을 고정하지 말고 기본값만 제공한다.

| **방법**                                | **호출부가 덮어쓰는 법**                     |
| --------------------------------------- | -------------------------------------------- |
| 매개변수에 기본값 (`var titleFont: Font = .headline`) | `SectionCard(title: "…", titleFont: .title)` |
| 커스텀 환경 키의 `defaultValue` (unit02 참고)         | `.environment(\.titleFont, .title)`          |
| 아무것도 지정하지 않고 시스템 기본을 따름 | 바깥에서 `.font`만 줘도 적용                 |

스타일 옵션이 많아지면 매개변수 대신 환경값(`EnvironmentKey`)으로 전달해 하위 트리에 일관되게 적용할 수 있다. 둘째 행이 그 방식이다.

### 4-1. 값이 위로 올라가야 할 때: PreferenceKey

`Environment`는 아래로만 흐른다. **자식이 측정한 값을 부모가 알아야 할 때**(가장 넓은 자식의 너비, 선택된 탭 위치)는 `PreferenceKey`를 쓴다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/mobile-ios/unit04/env-vs-preference.png" width="100%">

| **구분**          | **Environment**                 | **PreferenceKey**                          |
| ----------------- | ------------------------------- | ------------------------------------------ |
| **방향**          | 부모 → 자손                     | 자식 → 조상                                |
| **여러 값**       | 가장 가까운 값 하나가 이김      | 형제들의 값을 `reduce`로 **합침**          |
| **용도**          | 스타일·설정 주입                | 자식의 측정값·상태를 부모에 보고           |

```swift
struct MaxWidthKey: PreferenceKey {
    static let defaultValue: CGFloat = 0
    static func reduce(value: inout CGFloat, nextValue: () -> CGFloat) {
        value = max(value, nextValue())      // 형제 값을 합치는 규칙
    }
}
// 자식: .preference(key: MaxWidthKey.self, value: w)
// 부모: .onPreferenceChange(MaxWidthKey.self) { maxWidth = $0 }
```

`reduce`가 있는 이유는 자식이 여러 개면 값도 여러 개이기 때문이다. 부모는 합쳐진 값 하나만 받는다.

<br>

### 5. 뷰 분리 기준

`body`가 길어지면 나누고 싶어지지만, **어떤 단위로 나누느냐**가 성능과 정체성에 영향을 준다.

### 5-1. 분리 방법 세 가지 비교

| **방법**                                     | **정체성·상태**                   | **재평가**                    |
| -------------------------------------------- | --------------------------------- | ----------------------------- |
| **별도 `struct` 뷰** (재사용·상태·무거운 뷰) | 독립된 정체성, `@State` 소유 가능 | 입력이 같으면 **body 건너뜀** |
| **계산 프로퍼티** (가독성용 단순 분할)       | 부모의 일부                       | 부모와 **함께 항상 재평가**   |
| **`@ViewBuilder` 메서드** (매개변수 필요)    | 부모의 일부                       | 부모와 함께 재평가            |

계산 프로퍼티·메서드는 **코드 정리**일 뿐 렌더 단위를 나누지 않는다. 재평가 범위를 줄이려면 별도 `struct`가 필요하다. 별도 `struct`는 자신이 읽는 상태에만 의존하므로 부모의 다른 상태가 바뀌어도 `body`가 건너뛰어진다 (재평가 원리는 unit01 참고).

### 5-2. 분리해야 하는 신호

- 뷰가 **자기만의 상태**(`@State`, 포커스, 애니메이션 값)를 가질 때 → 반드시 `struct`로 분리
- 같은 UI가 **두 곳 이상**에서 쓰일 때
- 특정 상태 변경 시 **무거운 하위 뷰가 함께 재평가**되는 것이 프로파일링에서 확인될 때
- `body`가 한 화면을 넘거나 컴파일러가 **타입 추론에 실패**할 때 (5-3)

```swift
// 분리 전: query가 Dashboard의 @State라 타이핑마다 전체 body 재평가
// 분리 후: query를 SearchField가 소유 → 타이핑이 Dashboard를 건드리지 않음
struct DashboardView: View {
    @State private var data: [Point] = []
    var body: some View {
        VStack {
            SearchField()          // @State private var query는 여기 안에
            ChartView(data: data)
        }
    }
}
```

### 5-3. 모디파이어 체인이 길어질 때

모디파이어를 한 번 붙일 때마다 `ModifiedContent`가 한 겹 중첩되어 타입이 깊어진다. 컴파일러는 `body` 안의 식을 한꺼번에 추론하므로, 체인이 길고 삼항 연산자·리터럴이 섞이면 "reasonable time 안에 타입 검사를 못 한다"는 오류가 날 수 있다. 대응은 `body`를 하위 뷰나 `ViewModifier`로 **쪼개는 것**이다. 한 식의 추론 부담이 줄어 이 오류를 피하는 데 흔히 도움이 된다.

| **쪼개는 단위**                         | **효과**                                         |
| --------------------------------------- | ------------------------------------------------ |
| 반복되는 조합 → `ViewModifier`          | 한 식의 추론 부담이 줄어 타입 검사 오류를 피하는 데 흔히 도움이 됨, 호출부가 짧아짐 |
| 덩어리 → 별도 `struct` 뷰               | 추론 부담 감소 + 재평가 범위 분리                |

런타임 비용은 체인 길이보다 **어떤 상태가 바뀔 때 어디까지 재평가되느냐**(unit01 참고)와 `shadow`·`blur` 같은 비싼 효과를 무엇에 붙이느냐에서 나온다.

<br>

### 6. 재사용 가능한 컨테이너 뷰 만들기

여러 화면에서 쓰는 "껍데기" 뷰는 **제네릭 `Content`와 `@ViewBuilder`**로 내용을 주입받는다. 스타일은 4장의 원칙대로 고정하지 않고 기본값으로 둔다.

```swift
struct SectionCard<Content: View>: View {
    let title: String
    var titleFont: Font = .headline               // 기본값만 제공
    @ViewBuilder let content: () -> Content       // 여러 뷰를 자연스럽게 나열

    var body: some View {
        VStack(alignment: .leading, spacing: 12) {
            Text(title).font(titleFont)
            content()
        }
        .cardStyle()
    }
}

SectionCard(title: "최근 주문") {
    OrderRow(order: a)
    OrderRow(order: b)
}
```

- `ButtonStyle`·`LabelStyle` 같은 **스타일 프로토콜**은 "구조는 두고 외형만 바꾸는" 확장 지점이다. `ButtonStyle`은 `configuration.isPressed`로 눌림 상태를 받을 수 있어, 버튼 외형은 커스텀 모디파이어보다 `ButtonStyle`로 만드는 것이 편하다

> 💡 재사용 뷰의 API는 UIKit의 서브클래싱이 아니라 **조합(composition)**으로 설계한다. "상속으로 변형"이 아니라 "내용을 주입하고 환경으로 스타일링"이 SwiftUI의 관용구다.

<br>

### 7. 면접·실무 체크포인트

| **질문**                                              | **핵심 답변**                                                                          |
| ----------------------------------------------------- | -------------------------------------------------------------------------------------- |
| **모디파이어 순서가 왜 결과를 바꾸는가?**             | **뷰를 감싼 새 뷰**를 반환하므로 순서가 곧 중첩 구조이자 레이아웃                      |
| **ViewModifier가 확장 메서드보다 나은 점은?**         | 구조체라서 `@State`·`@Environment`를 가질 수 있다. 확장에는 저장 프로퍼티가 없다       |
| **조건부 모디파이어(`.if`)가 위험한 이유는?**         | 분기가 다른 뷰 타입이라 **정체성이 바뀌어** 상태가 초기화될 수 있고 애니메이션이 끊긴다 |
| **`AnyView`의 문제는?**                               | 타입이 바뀌면 이전 계층이 파괴된다. 분기 문제를 숨길 뿐 해결하지 못한다                |
| **`.font`는 내려가는데 `.padding`은 왜 안 내려가나?** | `.font`는 하위 뷰가 읽는 환경값을 설정하고, `.padding`은 감싼 뷰 하나의 배치만 바꾼다 |
| **Environment와 PreferenceKey의 차이는?**             | 부모 → 자손 주입 vs 자식 → 조상 보고(`reduce`로 합침)                                  |

- 스타일은 **모디파이어·스타일 프로토콜**로, 구조는 **제네릭 컨테이너 + @ViewBuilder**로 재사용한다
- 크기 협상 관점의 순서 의미는 unit06(레이아웃 시스템)에서 이어진다
