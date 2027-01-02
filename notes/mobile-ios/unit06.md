## 레이아웃 시스템

iOS 레이아웃은 UIKit의 **Auto Layout(제약 기반)**과 SwiftUI의 **크기 협상(제안-응답 기반)**이라는 서로 다른 모델 위에 서 있다. 두 모델 모두 "누가 크기를 결정하는가"를 알면 잘리는 텍스트, 늘어나는 뷰, 충돌 경고 같은 버그 대부분을 설명할 수 있다. 상호운용(unit05 참고) 시에는 두 모델의 경계에서 크기가 어떻게 넘어가는지도 알아야 한다.

<br>

### 1. Auto Layout — 제약으로 방정식을 푼다

### 1-1. 제약(Constraint)의 구조

`frame`에 숫자를 직접 쓰면 화면 폭, 글자 길이, 기기가 바뀔 때마다 값을 다시 계산해야 한다. autoresizing mask는 superview 크기 변화에만 반응해서 형제 뷰와의 관계나 콘텐츠 크기를 표현하지 못한다. 제약은 값 대신 **뷰 사이의 관계**를 선언한다. Auto Layout의 제약은 **선형 방정식(또는 부등식)**이고, 엔진(Cassowary 알고리즘 기반)이 모든 제약을 동시에 만족하는 프레임을 계산한다.

```text
item1.attribute = multiplier × item2.attribute + constant
label.leading   = 1.0 × superview.leading + 16
imageView.width = 1.5 × imageView.height + 0
```

```swift
label.translatesAutoresizingMaskIntoConstraints = false
view.addSubview(label)
NSLayoutConstraint.activate([
    label.leadingAnchor.constraint(
        equalTo: view.leadingAnchor, constant: 16),
    label.trailingAnchor.constraint(
        lessThanOrEqualTo: view.trailingAnchor, constant: -16),
    label.centerYAnchor.constraint(equalTo: view.centerYAnchor),
])
```

- 한 축을 결정하려면 **위치 + 크기**(또는 양 끝) 정보가 충분해야 한다. 부족하면 **모호(ambiguous)**, 넘치면 **충돌(unsatisfiable)**이다
- 크기가 명시되지 않은 뷰는 자신의 **`intrinsicContentSize`**(레이블·버튼·이미지뷰가 콘텐츠로부터 계산)로 크기를 제안한다

> ⚠️ `translatesAutoresizingMaskIntoConstraints`를 `false`로 두지 않으면 기존 프레임이 자동 제약으로 변환되어 개발자 제약과 충돌한다. "Unable to simultaneously satisfy constraints" 경고 대부분이 이 설정 누락 또는 필수 제약 중복에서 나온다.

<br>

### 1-2. 우선순위와 콘텐츠 크기 우선순위

모든 제약은 **1~1000의 우선순위**를 가진다. 1000(`.required`)은 반드시 만족해야 하는 제약이고, 그 이하는 "가능하면" 만족하며 충돌하면 낮은 쪽이 양보한다. `intrinsicContentSize`를 가진 뷰는 두 가지 우선순위로 "늘어남·줄어듦"에 대한 태도를 표현한다.

| **항목**                               | **질문**                       | **기본값**                 |
| -------------------------------------- | ------------------------------ | -------------------------- |
| **Content Hugging** (허깅)             | 콘텐츠보다 **커지기 싫은가**   | 250 (`.defaultLow`)        |
| **Compression Resistance** (압축 저항) | 콘텐츠보다 **작아지기 싫은가** | 750 (`.defaultHigh`)       |

```swift
// 제목은 잘리면 안 되고, 부제목은 남는 공간을 채워도 됨
titleLabel.setContentCompressionResistancePriority(
    .required, for: .horizontal)
titleLabel.setContentHuggingPriority(.defaultHigh, for: .horizontal)
subtitleLabel.setContentHuggingPriority(.defaultLow, for: .horizontal)
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/mobile-ios/unit06/hugging-resistance.png" width="100%">

`UIStackView`는 자식들의 제약을 자동 생성해 주는 컨테이너라서, 축·`distribution`·`alignment`만 지정하면 나머지 크기는 이 허깅/압축 저항으로 결정된다.

그림에서 볼 것: 폭이 남으면 **허깅 값이 낮은 쪽**이 늘어나고, 모자라면 **압축 저항이 낮은 쪽**이 잘린다. 두 값이 같으면 엔진이 고를 수 없어 "어느 쪽이 잘릴지 모호하다"는 경고가 나오고, 한쪽을 1만큼이라도 높이면 해결된다.

<br>

### 1-3. 레이아웃 갱신 — 세 메서드와 시점

제약을 바꿔도 프레임은 즉시 바뀌지 않는다. 갱신은 제약 갱신(업데이트 패스)과 프레임 재배치(레이아웃 패스)로 나뉘어 **지연 처리**된다.

| **메서드**             | **하는 일**                                         | **누가 호출**       |
| ---------------------- | --------------------------------------------------- | ------------------- |
| **`setNeedsLayout()`** | 레이아웃을 무효로 **표시만** 하고 다음 사이클에 갱신 | 개발자              |
| **`layoutIfNeeded()`** | 대기 중인 갱신이 있으면 **지금 즉시** 실행          | 개발자              |
| **`layoutSubviews()`** | 서브뷰 크기·위치를 실제로 계산하는 패스 본체        | 시스템 (직접 호출 금지) |

갱신 시점은 이렇게 정해진다. 제약을 바꾸거나 `setNeedsLayout()`을 부르면 무효 표시만 남고, 다음 사이클의 레이아웃 패스에서 `layoutSubviews()`가 돈다. 즉시 결과가 필요할 때만 `layoutIfNeeded()`로 패스를 앞당긴다. 대기 중인 갱신이 없으면 아무 일도 하지 않는다.

`constant` 자체는 애니메이션 대상이 아니다. 레이아웃 패스가 뷰의 `frame`을 바꾸는 **그 순간**이 애니메이션에 잡히므로, 패스를 블록 안에서 돌려야 한다.

```swift
heightConstraint.constant = 200      // 아직 프레임은 그대로
UIView.animate(withDuration: 0.3) {
    self.view.layoutIfNeeded()       // 패스를 블록 안에서 실행
}
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/mobile-ios/unit06/layout-animate.png" width="100%">

그림에서 볼 것: ①은 패스가 블록 밖(다음 사이클)에서 돌아 애니메이션 없이 점프한다. ②는 패스를 블록 안으로 끌어와 프레임 변화가 기록된다.

> ⚠️ **흔한 오해**: `layoutIfNeeded()`가 레이아웃을 "예약"한다고 생각하기 쉽다. 예약은 `setNeedsLayout()`이고, `layoutIfNeeded()`는 대기 중인 갱신을 **즉시 실행**한다.

**`layoutSubviews()` 안에서 조심할 것**

Apple 문서는 이 안의 레이아웃이 "일관되지 않은 상태"(일부 뷰만 배치됨)라고 설명하고 다음을 금지한다.

1. `setNeedsLayout()`·`setNeedsUpdateConstraints()` 호출 — 새 패스가 예약되어 **피드백 루프**가 생긴다
2. 자기 서브트리 밖 뷰의 레이아웃을 무효화 (제약 변경이 밖에 영향을 줄 때도 같다)
3. `super.layoutSubviews()` 생략. 서브트리 무효화는 super 호출 **전에** 한다

오버라이드는 제약으로 표현되지 않을 때만 한다. 흔한 경우는 확정된 크기에 의존하는 값, 제약 대상이 아닌 레이어, 프레임 직접 배치다.

```swift
override func layoutSubviews() {
    super.layoutSubviews()                  // 제약이 프레임을 확정
    gradientLayer.frame = bounds            // layer는 제약 대상 아님
    layer.cornerRadius = bounds.height / 2  // 확정된 크기에 의존
}
```

<br>

### 2. Safe Area와 Layout Margins

뷰 가장자리를 기준으로 삼을 수 있는 선은 세 가지다.

| **기준**           | **의미**                                                    | **쓰는 때**                  |
| ------------------ | ----------------------------------------------------------- | ---------------------------- |
| **superview edge** | 뷰 자체의 경계                                              | 배경·이미지를 끝까지 채울 때 |
| **Safe Area**      | 바·Dynamic Island 등에 **가려지지 않는 영역** (`safeAreaLayoutGuide`) | 읽거나 눌러야 하는 콘텐츠 |
| **Layout Margins** | 콘텐츠 가장자리의 **기본 여백** (`layoutMarginsGuide`)      | 콘텐츠 간 일관된 좌우 여백   |

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/mobile-ios/unit06/safe-area-layers.png" width="100%">

Safe Area는 **가려짐을 피하려고** 시스템이 정하는 선이고(`safeAreaInsets`는 내비게이션 바·탭 바 등이 가리는 영역을 반영), Layout Margins는 **보기 좋은 여백**으로 `directionalLayoutMargins`로 조절한다. 루트 뷰의 margins 기본값은 시스템 최소 여백과 safe area inset을 반영한다. 그래서 가려짐 방지는 Safe Area, 좌우 정렬 여백은 Layout Margins를 고른다.

```swift
NSLayoutConstraint.activate([
    bg.topAnchor.constraint(equalTo: view.topAnchor),       // 배경: 끝까지
    stack.topAnchor.constraint(
        equalTo: view.safeAreaLayoutGuide.topAnchor),       // 콘텐츠: 안쪽
    stack.leadingAnchor.constraint(
        equalTo: view.layoutMarginsGuide.leadingAnchor),
])
```

SwiftUI는 콘텐츠가 기본적으로 safe area 안에 놓이고, 배경만 `.background(Color.blue.ignoresSafeArea())`처럼 확장한다.

> ⚠️ 콘텐츠를 superview edge에 직접 걸면 Dynamic Island·홈 인디케이터 아래로 겹치거나 바 뒤에 가려진다. safe area 값은 기기와 바 유무에 따라 달라서, 한 기기에서만 맞게 보인다. 배경은 끝까지, 콘텐츠는 safe area 안으로 나눠 건다.

<br>

### 3. 환경 변화 대응 — Size Class, Trait, Dynamic Type

회전, iPad 분할 화면, 글자 크기 설정은 **trait collection**(`UITraitCollection`, 환경 값의 묶음)으로 뷰에 전달된다. **size class**는 가로·세로 축을 compact(좁음·짧음)와 regular(넓음·큼) 두 값으로 추상화한 trait이고, 시스템이 기기·창 구성·멀티태스킹 상태로 정한다. HIG는 기기 종류나 방향이 아니라 **size class 기준**으로 레이아웃을 정하라고 한다. 방향은 실제로 쓸 수 있는 공간을 알려주지 않기 때문이다.

| **상황**                   | **바뀌는 것**                            | **대응**                            |
| -------------------------- | ---------------------------------------- | ----------------------------------- |
| **iPad 분할 화면·창 크기** | size class (폭이 좁으면 compact)         | size class로 레이아웃 구조 전환     |
| **회전**                   | 가용 폭·높이 (size class는 기기마다 다름) | 제약은 자동 재계산, 구조는 size class |
| **Dynamic Type**           | 글자 크기 카테고리                       | 가로 배치를 세로로 전환             |

**trait 변경 시점에 제약 바꾸기 (UIKit)**

```swift
registerForTraitChanges([UITraitHorizontalSizeClass.self]) {
    (self: Self, _: UITraitCollection) in
    let compact = self.traitCollection.horizontalSizeClass == .compact
    NSLayoutConstraint.deactivate(compact ? self.wide : self.narrow)
    NSLayoutConstraint.activate(compact ? self.narrow : self.wide)
}
```

`registerForTraitChanges`(iOS 17+)는 등록한 trait이 바뀔 때만 핸들러를 부른다. 기존 `traitCollectionDidChange`는 deprecated이고 모든 trait 변경마다 호출된다. iOS 18+에서는 `layoutSubviews()` 안에서 읽은 trait을 UIKit이 자동 추적한다.

**Size Class만으로 부족한 경우**

- **Dynamic Type**: 글자만 커질 뿐 size class는 그대로다. 접근성 크기(`isAccessibilityCategory`)는 따로 분기해야 한다
- **정확한 폭이 필요한 배치**: 열 개수, 카드 너비처럼 두 단계로 못 나눌 때는 `Layout`·`GeometryReader`를 쓴다

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/mobile-ios/unit06/dynamic-type-axis.png" width="100%">

그림에서 볼 것: 글자가 커지면 가로 배치가 부족해지므로 **축 자체를 바꾼다**. 높이를 고정하지 않고 콘텐츠가 높이를 정하게 두는 것이 전제다. UIKit은 `adjustsFontForContentSizeCategory = true`와 `preferredFont(forTextStyle:)`를 함께 써야 글자가 따라 커진다. SwiftUI는 `ViewThatFits`(iOS 16+)가 "ideal size가 들어맞는 첫 자식"을 골라 전환을 맡고, `dynamicTypeSize.isAccessibilitySize`(iOS 15+)로 직접 분기할 수도 있다.

```swift
ViewThatFits(in: .horizontal) {
    HStack { icon; title }                       // 들어가면 가로
    VStack(alignment: .leading) { icon; title }  // 아니면 세로
}
```

<br>

### 4. SwiftUI — 부모가 제안하고 자식이 결정한다

### 4-1. 3단계 협상

SwiftUI에는 제약이 없다. 부모와 자식이 **크기를 협상**한다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/mobile-ios/unit06/size-negotiation.png" width="100%">

그림에서 볼 것: 제안(①)은 부모가 하지만 크기를 **정하는 쪽(②)은 자식**이다. 부모는 자식을 강제로 줄일 수 없고 보고된 크기로 배치(③)만 한다.

| **뷰**                       | **제안에 대한 응답**                                                       |
| ---------------------------- | -------------------------------------------------------------------------- |
| **`Text`**                   | 필요한 만큼. 제안 크기 안에 들도록 줄바꿈하고, 그래도 넘치면 말줄임        |
| **`Image`**                  | 대체로 `resizable()`이 아니면 **원본 크기**(제안보다 커도 넘칠 수 있음), `resizable()`이면 제안 크기에 맞춤 |
| **`Color`·`Shape`·`Spacer`** | `Shape`는 제안받은 공간을 전부 사용하고, `Color`·`Spacer`도 대체로 남는 공간을 넓게 차지 |

> ⚠️ **흔한 오해**: "`frame`으로 크기를 정한다"고 생각하기 쉽지만, `frame`은 고정 크기의 보이지 않는 프레임 뷰를 만들어 자식에게 그 크기를 *제안*할 뿐이다. 자식이 더 크게 답하면 프레임 밖으로 넘치고, 작으면 `alignment`에 따라 프레임 안에 놓인다.

모디파이어가 중첩된 뷰(unit04 참고)에서는 제안이 **바깥에서 안쪽으로**, 응답이 **안쪽에서 바깥으로** 흐른다. `.frame().background()`와 `.background().frame()`이 다른 이유다.

<br>

### 4-2. 협상을 조정하는 모디파이어

| **모디파이어**                    | **역할**                                                                |
| --------------------------------- | ----------------------------------------------------------------------- |
| **`.frame(width:height:)`**       | 고정 크기 프레임을 만들어 자식에게 그 크기를 제안하고, 자신도 그 크기로 응답 |
| **`.frame(maxWidth: .infinity)`** | 제안된 공간을 **최대한** 차지 (배경·정렬 컨테이너 역할)                 |
| **`.fixedSize()`**                | 부모 제안 대신 **ideal size를 자식에게 역제안(counter proposal)**해 텍스트 줄임을 막음. 부모 영역을 넘칠 수 있음 |
| **`.layoutPriority(n)`**          | 스택에서 우선순위가 높은 뷰가 먼저 필요한 만큼 가져감                   |
| **`GeometryReader`**              | 제안된 공간을 **전부 차지**하고 그 크기를 클로저로 알려줌               |

```swift
// 긴 제목이 "..."으로 잘리는데 원인을 몰라 frame을 남발
HStack {
    Text(longTitle)            // 제안된 공간에 맞춰 줄바꿈·말줄임
    Text(date).font(.caption)
}

// 우선순위와 fixedSize로 협상 규칙을 명시
HStack {
    Text(longTitle).layoutPriority(1)          // 먼저 공간을 가져감
    Text(date).font(.caption).fixedSize()      // 날짜는 줄이지 않음
}
```

> ⚠️ `GeometryReader`는 제안된 공간을 **모두 차지**하므로 텍스트 하나의 크기를 재려고 감싸면 레이아웃 전체가 망가진다. 측정은 `.background(GeometryReader { ... })`처럼 배경에 숨기거나, `onGeometryChange`(iOS 16+)를 쓴다.

스택이 공간을 나누는 순서는 다음과 같다.

1. 각 자식의 **유연성(최소~최대 크기 범위)**을 조사한다
2. **유연성이 낮은 자식부터** 남은 공간을 균등 분할한 크기를 제안한다 (고정 크기 뷰가 먼저 확정)
3. 응답받은 크기를 빼고 남은 공간을 다음 자식에게 제안한다. `layoutPriority`가 높으면 앞으로 당겨진다

그래서 `HStack { Text; Spacer(); Text }`에서 `Spacer`는 마지막에 남은 공간만 받는다.

<br>

### 4-3. 커스텀 레이아웃 — Layout 프로토콜 (iOS 16+)

`sizeThatFits`가 협상 ②단계(응답), `placeSubviews`가 ③단계(배치)에 대응한다. 스택으로 표현하기 어려운 태그 클라우드 같은 배치를 `GeometryReader` 없이 만든다.

```swift
struct FlowLayout: Layout {
    func sizeThatFits(proposal: ProposedViewSize,
                      subviews: Subviews,
                      cache: inout ()) -> CGSize {
        // 제안 폭 안에서 줄바꿈하며 필요한 크기를 계산해 응답
    }
    func placeSubviews(in bounds: CGRect,
                       proposal: ProposedViewSize,
                       subviews: Subviews, cache: inout ()) {
        // 각 subview를 sub.place(at:proposal:)로 배치
    }
}
```

<br>

### 5. 두 모델 비교

| **항목**        | **Auto Layout (UIKit)**                 | **크기 협상 (SwiftUI)**                      |
| --------------- | --------------------------------------- | -------------------------------------------- |
| **모델**        | 제약 방정식을 엔진이 **동시에** 해결    | 부모 제안 → 자식 결정 → 부모 배치의 **재귀** |
| **크기 결정권** | 제약 집합 전체 (전역)                   | **자식** (지역적, 단방향)                    |
| **충돌 처리**   | 우선순위가 낮은 쪽이 양보                | 충돌 개념 없음 — 자식이 넘치면 그냥 넘침     |
| **콘텐츠 크기** | `intrinsicContentSize` + 허깅/압축 저항 | ideal size + `fixedSize`/`layoutPriority`    |
| **정리**        | **제약 + 우선순위**                     | **제안 + 응답 + 우선순위**                   |
| **디버깅**      | 경고 로그, `hasAmbiguousLayout`, 뷰 디버거 | `.border()`로 각 뷰의 프레임 확인                |
| **경계 통과**   | `UIHostingController.sizingOptions`(iOS 16+), `sizeThatFits(in:)` | `UIViewRepresentable.sizeThatFits`(iOS 16+) |

> 💡 상호운용 시 UIKit의 `intrinsicContentSize`가 SwiftUI의 ideal size로, SwiftUI의 응답 크기가 UIKit의 호스팅 뷰 크기로 번역된다. 호스팅 뷰가 늘어나거나 0 크기로 잡히면 **어느 쪽이 크기를 결정하기로 했는지**부터 확인한다 (unit05 참고).

<br>

### 6. 연결

모디파이어 순서가 레이아웃을 바꾸는 이유(unit04)와 셀 높이 계산(unit07)은 모두 이 협상 규칙의 응용이다.
