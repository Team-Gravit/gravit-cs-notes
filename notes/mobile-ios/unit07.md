## 리스트 성능

수천 개의 항목을 스크롤하는 목록은 iOS 앱에서 가장 흔한 화면이자 성능 문제가 가장 자주 드러나는 곳이다. UIKit의 `UITableView`·`UICollectionView`는 **셀 재사용(Cell Reuse)**으로, SwiftUI의 `List`·`LazyVStack`은 **지연 생성(Lazy Creation)**으로 화면 밖 항목의 비용을 줄인다. 두 방식은 원리와 함정이 다르다. 한 프레임의 시간은 60Hz에서 약 16.7ms, 120Hz에서 약 8.3ms이고, 셀 구성·레이아웃을 포함한 메인 스레드 작업이 이 안에 끝나지 않으면 프레임이 밀린다.

<br>

### 1. 왜 목록이 느려지는가

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/mobile-ios/unit07/list-window.png" width="100%">

그림 ①이 목록이 느려지는 기본 형태이고, ②가 두 프레임워크가 공통으로 쓰는 해법이다. 느려지는 지점은 세 가지다.

| **비용**             | **원인**                                              | **결과**                              |
| -------------------- | ----------------------------------------------------- | ------------------------------------- |
| **뷰 수**            | 항목마다 뷰를 만든다                                  | 메모리·생성 시간이 항목 수에 비례     |
| **셀 구성 시간**     | 셀 구성 등 메인 스레드 작업이 프레임 시간(60Hz 약 16.7ms, 120Hz 약 8.3ms)을 넘김 | 프레임이 떨어져 **끊김(hitch)**         |
| **메인 스레드 작업** | 스크롤 중 높이 계산, 이미지 동기 디코딩               | 스크롤 입력 처리까지 같이 막힘        |

<br>

### 2. UITableView·UICollectionView

### 2-1. 셀 재사용

1. `register(_:forCellReuseIdentifier:)`로 셀 타입을 등록한다
2. 화면 밖으로 나간 셀은 **재사용 풀**에 들어간다
3. 새 행이 필요하면 `dequeueReusableCell(withIdentifier:for:)`가 풀에서 셀을 꺼내 준다. 풀이 비어 있을 때만 새로 만든다
4. 셀은 `prepareForReuse()`를 호출받고, 이 안에서 이전 행의 흔적(이미지, 선택 상태, 진행 중 작업)을 지운다. 그 뒤 `cellForRowAt`이 **데이터만 갈아끼운다**

```swift
final class PostCell: UITableViewCell {
    private var imageTask: Task<Void, Never>?

    override func prepareForReuse() {
        super.prepareForReuse()
        imageTask?.cancel()                    // 이전 행의 다운로드 취소
        thumbnail.image = nil                  // 이전 이미지 제거 (잔상 방지)
    }

    func configure(with post: Post) {
        titleLabel.text = post.title
        imageTask = Task { [weak self] in
            let image = await ImageLoader.shared.load(post.imageURL)
            guard !Task.isCancelled else { return }
            self?.thumbnail.image = image
        }
    }
}
```

재사용의 대표 버그인 **"스크롤하면 엉뚱한 이미지가 보인다"**를 시간 순서로 따라가 본 것이 아래 그림이다. 셀 객체는 하나인데 행이 바뀌었다는 점, 그리고 요청 A는 셀이 아니라 로더가 쥐고 있다는 점을 ③→④에서 보자.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/mobile-ios/unit07/reuse-stale-image.png" width="100%">

> ⚠️ 재사용되는 것은 셀 객체이지 요청이 아니다. 해결은 두 가지다. `prepareForReuse`에서 작업을 취소하거나, 응답이 도착했을 때 **셀이 지금 보여 주는 행의 식별자**와 요청 시점의 식별자를 비교해 다르면 버린다.

<br>

### 2-2. 셀 높이 — 언제 계산하는가

높이를 정하는 방식에 따라 계산 비용이 **로드 시점**에 나가는지 **스크롤 시점**에 나가는지가 갈린다. Auto Layout 쪽 원리는 unit06을 참고한다.

| **방식**                                       | **높이를 구하는 시점**                              | **스크롤 성능**                                  |
| ---------------------------------------------- | --------------------------------------------------- | ------------------------------------------------ |
| **고정 `rowHeight`**                           | 계산 없음                                           | 가장 빠르다. 내용 높이가 가변이면 못 쓴다        |
| **자기 크기 조정 + `estimatedRowHeight`**      | 로드 때는 추정값으로 전체 길이만 잡고, 행이 화면에 들어올 때 실제 높이 계산 | 로드가 빠르다. 계산 비용 일부가 스크롤 중으로 이동 |
| **추정 비활성(`estimatedRowHeight = 0`)**      | 로드 때 모든 행의 실제 높이를 요청한다              | 행이 많고 높이가 가변이면 초기 로딩 비용이 커질 수 있다 |

Apple 문서는 추정 높이를 "높이 계산 비용의 일부를 로드 시점에서 스크롤 시점으로 미루는 것"이라 설명한다. 기본값은 `automaticDimension`이고 `0`은 추정을 끄는 값이며, 자기 크기 조정 셀에는 `0`을 쓸 수 없다. 추정을 쓰면 테이블뷰가 `contentSize`와 `contentOffset`을 직접 관리한다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/mobile-ios/unit07/estimated-height.png" width="100%">

이 동작을 풀어 보면, 전체 길이는 처음에 **추정 × 행 수**로 잡히고 행이 화면에 들어와 실제 높이가 확정될 때마다 다시 계산된다고 볼 수 있다. 추정이 실제와 가까우면 이 보정이 거의 보이지 않고, 크게 어긋나면 스크롤 인디케이터가 튀거나 화면이 밀린다. 그래서 추정값은 실제 높이의 **평균에 가깝게** 잡는다.

계산 비용 자체가 큰 셀은 두 가지 대안이 있다.

| **방법**                             | **얻는 것**                                         | **치르는 대가**                                                    |
| ------------------------------------ | --------------------------------------------------- | ------------------------------------------------------------------ |
| **높이 사전 계산 + 캐시**            | 스크롤 중 계산이 없고, 추정 오차로 인한 튐도 없다   | 폭·Dynamic Type 같은 입력이 바뀌면 캐시 무효화, 셀 레이아웃과 계산 코드가 어긋나면 잘림, 캐시 메모리 |
| **Compositional Layout(`.estimated`)** | 그룹·아이템 크기를 선언적으로 표현, 격자·가로 섹션 가능 | `.estimated`도 추정에서 시작하므로 추정 오차 문제는 그대로        |

<br>

### 2-3. 셀 구성 체크리스트

| **항목**                          | **문제**                                                         | **대응**                                                  |
| --------------------------------- | ---------------------------------------------------------------- | --------------------------------------------------------- |
| **`cellForRowAt` 무거움**         | 포매팅·정렬·이미지 디코딩을 매번 수행                            | 뷰모델에서 **미리 계산**, 셀은 대입만                     |
| **오프스크린 렌더링**             | `cornerRadius`+`masksToBounds`, 그림자는 레이어를 별도 버퍼에 먼저 그린 뒤 합성해야 해서 추가 패스가 든다 | `shadowPath` 지정, 이미지 자체를 둥글게 처리              |
| **동기 이미지 로딩**              | 메인 스레드 블로킹                                               | 백그라운드 디코딩 + 캐시, `prepareForReuse`에서 취소      |
| **프리페치 미사용**               | 스크롤 직전 항목의 데이터 준비 지연                              | `UITableViewDataSourcePrefetching`으로 미리 요청          |

<br>

### 2-4. Diffable Data Source로 갱신하기

`reloadData()`는 데이터가 바뀔 때마다 화면의 셀을 전부 다시 구성한다. `UITableViewDiffableDataSource`·`UICollectionViewDiffableDataSource`(iOS 13+)는 **snapshot**(현재 상태의 사본)을 `apply`하면 이전 상태와의 차이만 반영한다.

| **항목**                | **`reloadData()` + 수동 업데이트**                          | **Diffable**                                     |
| ----------------------- | ----------------------------------------------------------- | ------------------------------------------------ |
| **데이터와 UI의 일치**  | 내 배열과 UI 개수를 직접 맞춘다. 어긋나면 업데이트 도중 크래시 | snapshot이 UI 상태의 유일한 근거라 어긋날 수 없다 |
| **변경 반영**           | 전체 재구성, 애니메이션 없음                                | 추가·삭제·이동만 반영, 애니메이션 자동           |
| **비용**                | 보이는 셀 전부                                              | diff 계산 + 바뀐 셀만 갱신                       |

**식별자 설계.** snapshot의 아이템 식별자는 `Hashable`이어야 하고 유일해야 한다. diff는 식별자의 `==`와 해시로 "같은 항목인가"를 판단한다. 모든 필드를 포함한 `Hashable`(자동 합성)을 식별자로 쓰면, 좋아요 수 하나만 바뀌어도 다른 항목으로 취급되어 **삭제 + 삽입**이 일어나고 셀이 교체되며 애니메이션과 선택 상태가 흐트러진다. 그래서 식별자는 `id`만 쓰고, 내용은 별도 저장소에서 조회한다.

```swift
dataSource = UICollectionViewDiffableDataSource<Section, Post.ID>(collectionView: cv) {
    cv, indexPath, id in
    let cell = cv.dequeueReusableCell(withReuseIdentifier: "post", for: indexPath) as! PostCell
    cell.configure(with: store[id]!)          // 최신 내용은 id로 조회
    return cell
}

var snap = dataSource.snapshot()
snap.reconfigureItems(changedIDs)             // 같은 id, 내용만 바뀐 항목
dataSource.apply(snap, animatingDifferences: false)
```

| **변화**                  | **snapshot 조작**     | **효과**                                                        |
| ------------------------- | --------------------- | --------------------------------------------------------------- |
| **추가·삭제·이동**        | `appendItems` 등      | diff가 계산해 애니메이션                                        |
| **같은 id, 내용 변경**    | `reconfigureItems`    | 기존 셀을 유지한 채 다시 구성. `prepareForReuse`는 호출되지 않는다 |
| **셀 종류 자체가 바뀜**   | `reloadItems`         | 새 셀로 교체                                                    |

`reconfigureItems`는 iOS 15+이고, Apple 문서는 새 셀로 교체할 이유가 없으면 이쪽을 쓰라고 권한다.

**수만 개 항목.** `apply`마다 이전·새 snapshot을 비교하므로 diff 계산은 항목 수에 비례(O(n))하므로 항목이 많고 변경이 잦을수록 비용이 쌓이고, `apply`를 메인 큐에서 호출하면 그 비용이 메인 스레드에 얹힌다. 백그라운드 큐에서 호출할 수도 있지만 앱 전체에서 한쪽으로만 일관되게 호출해야 한다. 대응은 다음과 같다.

- 변경이 연달아 오면 모아서 한 번에 `apply`하고, 새로 만들지 말고 `snapshot()`을 가져와 고친다
- 식별자를 `Int`·`UUID` 같은 가벼운 값으로 두면 해시·비교 비용이 줄어든다
- 섹션이 독립적이면 `NSDiffableDataSourceSectionSnapshot`으로 섹션 단위로 `apply`한다

> 💡 `UICollectionView`는 iOS 13+ **컴포지셔널 레이아웃**과 Diffable Data Source를 조합하는 것이 현재 표준이다. 테이블뷰 스타일 목록도 `UICollectionLayoutListConfiguration`으로 만들 수 있고, 셀 내용을 SwiftUI로 쓸 때는 `UIHostingConfiguration`(iOS 16+)을 쓴다 (unit05 참고).

<br>

### 3. SwiftUI — List와 LazyVStack

### 3-1. List

- 스와이프 액션, 구분선, 섹션 헤더, 편집 모드, 선택 같은 **목록 기능이 내장**되어 있고, 행을 필요할 때 만든다
- 행의 SwiftUI 뷰는 정체성(unit01 참고)을 기준으로 관리되므로 `ForEach`의 `id`가 불안정하면 상태가 뒤섞인다

```swift
struct FeedList: View {
    let posts: [Post]                      // Identifiable

    var body: some View {
        List(posts) { post in              // id: post.id
            PostRow(post: post)            // 가벼운 별도 struct (unit04 참고)
        }
        .listStyle(.plain)
    }
}
```

<br>

### 3-2. LazyVStack과 VStack

Apple 문서는 `LazyVStack`을 "화면에 그려야 할 때까지 항목을 만들지 않는 스택"이라고 정의한다. 문서가 보장하는 것은 이 **생성 시점**뿐이다. UIKit의 재사용 풀처럼 뷰를 되돌려 쓰는지, 화면 밖으로 나간 뷰를 언제 해제하는지는 규정되어 있지 않다.

> ⚠️ 그래서 `LazyVStack`·`List` 행 안의 `@State`는 행이 재사용·재생성될 때 초기화될 수 있고, 화면 밖에서 유지되는지도 보장되지 않는다. 행별 UI 상태(확장/접힘 등)는 모델이나 `Set<ID>` 형태로 **부모가 보관**하고, 행은 바인딩으로 받는다.

일반 `VStack`은 모든 항목을 **즉시 생성**하므로 수백 개 이상에는 쓰지 않는다. 첫 렌더 비용이 항목 수에 비례하기 때문이다.

```swift
// 안티패턴: 수천 개 항목을 VStack으로 → 모든 행이 즉시 생성된다
ScrollView {
    VStack {
        ForEach(posts) { PostRow(post: $0) }
    }
}

// 개선: LazyVStack으로 지연 생성
ScrollView {
    LazyVStack(spacing: 12) {
        ForEach(posts) { PostRow(post: $0) }
    }
}
```

| **컨테이너**   | **생성 시점**       | **특징·적합 규모 (대략적인 경험 기준)**                  |
| -------------- | ------------------- | -------------------------------------------------------- |
| **VStack**     | 전부 즉시           | 레이아웃 자유도 높음. 수십 개 이하                       |
| **LazyVStack** | 그려야 할 때        | 목록 기능 없음, 레이아웃 자유도 높음. 수백~수천 개(메모리 주의) |
| **List**       | 필요할 때           | 스와이프·구분선·섹션·편집·선택 내장. 레이아웃은 제한적(`listRowInsets` 등으로 조정). 수천 개 이상의 표준 목록 UI |

<br>

### 4. SwiftUI 목록의 오해와 함정

| **오해**                       | **실제**                                                                       |
| ------------------------------ | ------------------------------------------------------------------------------ |
| **"LazyVStack도 셀을 재사용한다"** | 지연 생성만 보장된다. 뷰의 재사용·해제는 규정이 없으니 상태를 행에 두지 않는다 |
| **"List면 항상 빠르다"**       | 아래 표의 함정이 있으면 `List`도 느리다                                        |
| **"ScrollView 안이면 지연된다"** | 컨테이너가 `VStack`이면 전부 즉시 생성된다                                     |

| **함정**                       | **원인**                                                                    | **대응**                                          |
| ------------------------------ | --------------------------------------------------------------------------- | ------------------------------------------------- |
| **행 뷰가 무겁다**             | 날짜 포매팅·정렬·`AnyView`가 body를 평가할 때마다 반복된다                  | 표시용 문자열은 모델에서 미리 만든다              |
| **불안정한 id**                | `ForEach(items.indices, id: \.self)`는 id가 자리 번호라 삽입·삭제 뒤에도 같은 id가 남아, 행의 `@State`가 자리에 붙은 채 다른 항목에 섞인다. body 안 `UUID()`는 평가할 때마다 id가 바뀌어 새 뷰로 취급되고, 기존 행과 상태가 버려진다 | 모델의 안정적인 `id` 사용                         |
| **상위 상태로 전체 재평가**    | 검색어 `@State`가 목록과 같은 뷰에 있으면 타이핑마다 `List` 전체가 재평가된다 | 행을 별도 `struct`로 분리 (unit01·unit04 참고)    |
| **`ObservableObject` 하나를 모든 행이 구독** | 한 행의 변경이 전체 행을 갱신한다                              | iOS 17+ `@Observable`은 body가 읽은 프로퍼티만 추적한다 (unit03 참고) |
| **이미지**                     | 행마다 다운로드·디코딩이 겹친다                                             | 취소·캐시·디코딩 크기를 직접 정하는 로더를 쓴다   |

진단은 **Instruments로 hitch가 난 구간 찾기 → 그 구간 메인 스레드의 호출 트리에서 body 평가·레이아웃·이미지 디코딩 중 무엇이 큰지 보기 → 행 body에 로그를 심어 스크롤 한 번에 몇 번 평가되는지 세기** 순서로 좁힌다. 호출 횟수가 행 수보다 많으면 불필요한 재평가이고, 한 번의 비용이 크면 행 뷰가 무거운 것이다.

<br>

### 5. 페이지네이션 (무한 스크롤)

`LazyVStack` 행의 `onAppear`(또는 `.task`)에서 마지막 항목이면 `loadMore()`를 호출해 페이지네이션을 트리거할 수 있다. 다만 마지막 행이 보일 때 요청하는 방식에는 세 가지 주의점이 있다.

| **문제**             | **원인**                                                             | **대응**                                               |
| -------------------- | -------------------------------------------------------------------- | ------------------------------------------------------ |
| **끝에서 멈칫**      | 정확히 마지막 행에서 요청하면 응답이 올 때까지 사용자가 기다린다     | 끝에서 N개 전 행이 보일 때 미리 요청                   |
| **중복 요청**        | 행이 화면에 들어오는 이벤트는 스크롤 왕복마다 다시 발생한다          | `isLoading` 플래그, 더 없으면 `hasMore = false`        |
| **중복 데이터**      | 로딩 사이에 새 글이 생기면 오프셋 방식은 같은 항목이 다음 페이지에 또 온다 | 커서(마지막 id 이후) 방식 + id로 걸러 병합 (database unit10 참고) |

```swift
@MainActor
final class FeedModel: ObservableObject {
    @Published private(set) var posts: [Post] = []
    private var cursor: String?
    private var isLoading = false
    private var hasMore = true

    func loadMoreIfNeeded(current post: Post) async {
        guard posts.suffix(5).contains(where: { $0.id == post.id }),   // 끝에서 5개 안
              !isLoading, hasMore else { return }
        isLoading = true
        defer { isLoading = false }                                    // 실패해도 반드시 해제
        guard let page = try? await api.fetchPosts(after: cursor) else { return }
        let known = Set(posts.map(\.id))
        posts += page.items.filter { !known.contains($0.id) }          // 중복 제거
        cursor = page.nextCursor
        hasMore = page.nextCursor != nil
    }
}
// 행: PostRow(post: post).task { await model.loadMoreIfNeeded(current: post) }
```

`@MainActor`이므로 `isLoading`을 확인하고 설정하는 사이(첫 `await` 전)에 다른 호출이 끼어들 수 없다. UIKit에서는 같은 로직을 `UITableViewDataSourcePrefetching`의 `prefetchRowsAt`에서 호출한다.

<br>

### 6. 선택 기준

| **상황**                                                | **권장**                                                    |
| ------------------------------------------------------- | ----------------------------------------------------------- |
| 표준적인 목록(설정·피드·채팅)이며 SwiftUI 앱            | **`List`**                                                  |
| 카드형·수평 캐러셀·격자 등 자유로운 레이아웃            | `ScrollView` + **`LazyVStack`/`LazyVGrid`**, 수평은 **`LazyHStack`** |
| 수만 개 항목, 정밀한 스크롤 제어, 복잡한 셀 애니메이션  | **`UICollectionView`** + Diffable + (선택) `UIHostingConfiguration` |
| 기존 UIKit 화면 유지, 셀 UI만 현대화                    | `UITableView`/`UICollectionView` + `UIHostingConfiguration` |

<br>

### 7. 정리

- UIKit: **재사용 풀 + `prepareForReuse` + 작업 취소**, 높이는 "언제 계산하는가", 갱신은 Diffable(식별자는 `id`만)
- SwiftUI: `List`는 목록 기능을 내장하고 행을 필요할 때 계산하며, `LazyVStack`은 지연 생성만 제공하고, `VStack`은 소규모 전용이다. 재사용·해제 시점은 믿지 말고 행 상태는 부모가 보관한다
- 양쪽 모두 **안정적인 id·가벼운 행·상태 범위 최소화·이미지 캐시**가 성능의 대부분을 결정한다
- 셀 안에 SwiftUI를 넣는 방법은 unit05를 참고한다
