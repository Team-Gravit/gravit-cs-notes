## 셀 재사용과 리스트 성능

`UITableView`·`UICollectionView`는 수천 개의 항목이 있어도 **화면에 보이는 개수만큼의 셀만 만들어 돌려쓰는** 재사용 메커니즘으로 성능을 확보한다. 이 유닛은 재사용의 동작 원리, `prepareForReuse`의 역할, 비동기 이미지가 **엉뚱한 셀에 표시되는 버그**, 스크롤을 느리게 만드는 렌더링 비용, 데이터 갱신 방식과 무한 스크롤 설계를 다룬다.

<br>

### 1. 셀 재사용이 필요한 이유

| **제약** | **재사용이 푸는 방식** |
| --- | --- |
| **메모리**: 항목 1만 개에 셀 1만 개는 감당되지 않음 (unit03 참고) | 화면에 동시에 보이는 10~20개만 만들어 돌려써서 셀 개수가 상수가 됨 |
| **프레임 예산**: 60Hz 화면은 프레임당 약 16.6ms | 새 셀 생성 대신 큐에서 꺼내므로 비용이 줄지만, `cellForRowAt`는 메인 스레드에서 행마다 실행되므로 **그 안의 작업이 곧 프레임 예산을 쓴다** |

<br>

### 2. 재사용 큐의 동작 원리

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-ios/unit04/reuse-flow.png" width="100%">

빨간 상자를 보자. 큐에서 꺼낸 셀은 **이전 행의 텍스트·이미지·선택 상태를 그대로 쥐고 있고**, `configure`가 덮어쓰기 전까지 그 값이 남는다. 다음 순서로 일어난다.

1. `register(_:forCellReuseIdentifier:)`로 셀 클래스(또는 nib)와 식별자를 등록한다 (스토리보드 프로토타입 셀도 가능)
2. `cellForRowAt`에서 `dequeueReusableCell(withIdentifier:for:)`를 호출하면, 큐에 셀이 있으면 그것을 돌려주고 없으면 등록된 클래스로 새로 만든다
3. 재사용되는 셀이면 dequeue가 셀을 돌려주기 직전에 `prepareForReuse()`가 호출된다. 새로 만든 셀에는 호출되지 않는다

> 💡 `dequeueReusableCell(withIdentifier:)`(indexPath 없는 버전)는 큐에 셀이 없으면 `nil`을 돌려준다. `for: indexPath` 버전은 **항상 유효한 셀을 돌려주며** indexPath로 위치에 맞는 추가 설정도 한다. 다만 호출 전에 등록해 두어야 하고, 등록 없이 호출하면 "must register a nib or a class" 예외로 앱이 종료된다. 개발 중에 바로 드러나므로 새 코드에서는 후자를 쓴다.

<br>

### 3. prepareForReuse의 역할과 한계

`prepareForReuse`는 **이전 항목의 흔적 중 내용과 무관한 상태를 지우는** 곳이다. Apple 문서는 성능 문제를 피하려고 alpha·편집·선택 상태처럼 내용과 무관한 속성만 여기서 초기화하고, **내용(텍스트·이미지)은 `cellForRowAt`에서 항상 덮어쓰라**고 안내한다.

| **prepareForReuse에서 할 일** | **하지 말아야 할 일** |
| --- | --- |
| 진행 중인 이미지 다운로드·비동기 작업 **취소** | 새 항목의 데이터 세팅 (`configure`의 역할) |
| 토글·선택·확장 등 **상태 플래그 초기화** | 무거운 뷰 재생성, 제약 재설정 (init에서 1회면 충분) |
| 클로저 콜백(`onTap` 등) `nil` 처리 | 데이터 소스·네트워크 호출 |

이미지 뷰를 `nil`이나 플레이스홀더로 되돌리는 일은 **내용 초기화**이므로 `prepareForReuse`가 아니라 `cellForRowAt`가 부르는 `configure`에서 한다. 아래 코드가 이미지 다운로드만 취소하고 이미지 뷰는 건드리지 않는 이유이며, 4-2의 개선 코드는 `configure` 안에서 캐시 이미지 또는 플레이스홀더를 항상 덮어쓴다.

```swift
final class ProductCell: UITableViewCell {
    private var imageTask: Task<Void, Never>?
    var onFavoriteTap: (() -> Void)?

    override func prepareForReuse() {
        super.prepareForReuse()
        imageTask?.cancel()        // 이전 항목의 다운로드 취소
        imageTask = nil
        onFavoriteTap = nil        // 이전 항목의 콜백 제거
        accessoryType = .none      // 상태 초기화
    }
}
```

> ⚠️ `prepareForReuse`는 **재사용될 때만** 호출된다. 처음 생성된 셀, 재사용 식별자가 없는 셀, `reconfigureRows(at:)`로 갱신하는 셀에서는 호출되지 않는다. 그래서 초기값은 `init`·`awakeFromNib`, 재사용 정리는 `prepareForReuse`, 항목별 값은 `configure`에 나눠 둔다.

<br>

### 4. 비동기 이미지가 잘못된 셀에 표시되는 문제

### 4-1. 문제가 발생하는 과정

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-ios/unit04/image-race.png" width="100%">

초록 상자(B)가 맞는 결과이고, 빨간 상자(A)가 버그다. 셀 X는 요청 시점과 응답 시점에 **같은 인스턴스지만 다른 항목**이고, 응답 순서는 요청 순서와 무관하다. 그래서 느린 응답이 나중에 도착해 최신 이미지를 덮어쓰는 **경쟁 상태(race condition)**가 생긴다. 빠르게 스크롤하면 이미지가 깜빡이거나 전혀 다른 상품의 사진이 보인다.

### 4-2. 안티패턴과 개선

```swift
// 안티패턴: 응답이 도착했을 때 셀이 같은 항목인지 확인하지 않음
func configure(with product: Product) {
    titleLabel.text = product.name
    URLSession.shared.dataTask(with: product.imageURL) { data, _, _ in
        guard let data, let image = UIImage(data: data) else { return }
        DispatchQueue.main.async {
            self.thumbnail.image = image   // self 는 이미 다른 행일 수 있음
        }
    }.resume()
}
```

```swift
// 개선: 요청 URL을 기억하고, 응답 시점에 일치할 때만 반영
private var currentImageURL: URL?

func configure(with product: Product) {
    titleLabel.text = product.name
    let url = product.imageURL
    currentImageURL = url

    if let cached = ImageStore.shared.image(for: url) {
        thumbnail.image = cached           // 캐시 히트: 즉시 표시
        return
    }
    thumbnail.image = UIImage(named: "placeholder")

    imageTask = Task { [weak self] in
        guard let image = try? await ImageLoader.shared.load(url),
              !Task.isCancelled,
              self?.currentImageURL == url else { return }
        self?.thumbnail.image = image
        ImageStore.shared.store(image, for: url)
    }
}
```

**해결 원칙 세 가지**

1. **식별자 비교**: 요청 시 URL(또는 항목 ID)을 저장하고, 응답 시 여전히 같은지 확인한 뒤에만 반영한다
2. **취소**: `prepareForReuse`에서 진행 중인 작업을 취소해 불필요한 네트워크·디코딩을 줄인다
3. **캐시**: 메모리 캐시(`NSCache`)를 앞단에 두어 재방문 시 즉시 표시하고 요청 자체를 줄인다

> 💡 indexPath로 비교하는 방식은 항목 삽입·삭제로 indexPath가 바뀌면 틀릴 수 있다. **항목의 고유 ID나 이미지 URL**을 기준으로 비교한다.

<br>

### 5. 렌더링 비용: 오프스크린 렌더링과 블렌딩

셀 안의 둥근 모서리·그림자·반투명 뷰는 값 대입 코드가 가벼워도 **GPU 단계에서** 프레임 시간을 쓴다. 두 비용을 구분해서 보자.

| **비용** | **정의** | **디버그 색** |
| --- | --- | --- |
| **오프스크린 렌더링** | GPU가 레이어를 별도 버퍼에 먼저 그린 뒤 화면으로 복사하는 추가 패스 | Color Offscreen-Rendered: 노랑 |
| **블렌딩** | 반투명 픽셀을 아래 픽셀과 알파 합성하는 계산 (`위 색×α + 아래 색×(1−α)`) | Color Blended Layers: 빨강=블렌딩, 초록=불투명 |

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-ios/unit04/offscreen-pass.png" width="100%">

Apple은 **그림자**(레이어를 먼저 그려야 그림자 모양을 알 수 있음), **마스크**(서브트리를 통째로 따로 그린 뒤 마스크 모양만 복사), **둥근 모서리**(정보가 부족하면 뷰 전체를 따로 그림), **블러·vibrancy**를 오프스크린 패스의 원인으로 든다. 불투명한 픽셀은 자기 색으로 덮어쓰면 끝이지만, 반투명 픽셀은 아래 픽셀을 읽어 합성해야 한다. 그래서 반투명 배경이 겹치면 합성 비용이 생기고, 뷰에 알파 1의 배경색을 주고 불필요한 알파를 없애 불투명하게 만들어 해결한다. 리스트에서는 이 비용이 **화면에 보이는 셀 수만큼 곱해져** 매 프레임 쌓인다.

### 5-1. 줄이는 방법과 한계

| **방법** | **비용을 줄이는 원리** | **한계** |
| --- | --- | --- |
| **`shadowPath` 지정** | 그림자 모양을 레이어 내용 없이 알 수 있어 먼저 그리는 패스가 필요 없음 (Apple: 대부분 bounds를 `cornerRadius`로 둥글린 `UIBezierPath`면 충분) | 경로는 bounds를 자동으로 따라가지 않으므로 크기가 바뀌면 다시 지정해야 함 (크기가 가변인 셀이라면 보통 `layoutSubviews`처럼 크기가 정해지는 시점에서 갱신) |
| **마스크 레이어 대신 `cornerRadius`+`masksToBounds`** | 렌더러가 모양을 미리 알아 서브트리 전체를 따로 그리는 일이 줄어듦. 내용이 경계를 넘지 않으면 `masksToBounds`도 끔 | 서브뷰가 많은 셀 전체를 clip하면 여전히 비쌈 |
| **미리 둥글린 이미지** (일반적인 대안) | 화면에서 clip하지 않고 이미 잘린 픽셀을 그대로 그림 | 가공 비용(백그라운드에서 1회 후 캐시), 크기·반지름이 바뀌면 재가공, 투명 모서리 픽셀 때문에 그 이미지 뷰는 블렌딩 대상 |
| **불투명 배경** | 일반적으로 alpha 1의 `backgroundColor`로 채우면 아래 픽셀과 합성할 필요가 없어짐 | 알파 있는 이미지·`clear` 배경 라벨은 여전히 블렌딩. `isOpaque = true`는 그리기 시스템에 주는 **힌트**(기본값 true)일 뿐 뷰를 불투명하게 만들어 주지 않으므로, opaque 뷰는 bounds 전체를 alpha 1.0으로 직접 채워야 함. 또 `isOpaque`는 `UILabel`·`UITableViewCell` 같은 시스템 제공 클래스에서는 효과가 없고, `draw(_:)`로 직접 그리는 서브클래스에서만 의미가 있음 (Apple) |

### 5-2. 실기기에서 확인하는 순서

1. **실기기에서 실행한다**: 시뮬레이터는 Mac 하드웨어로 돌아 프레임 시간이 실기기와 다르다
2. Xcode의 `Debug > View Debugging > Rendering`에서 **Color Blended Layers**와 **Color Offscreen-Rendered Yellow**를 켜고 스크롤한다 (시뮬레이터는 Debug 메뉴에 같은 옵션). 빨강·노랑이 셀마다 반복되는 곳이 후보다
3. **Instruments의 Animation Hitches 템플릿**의 Render·GPU 트랙에서 hitch가 난 구간의 오프스크린 패스 수를 본다. 고친 뒤 같은 시나리오로 다시 측정한다

> ⚠️ 색 옵션은 **어디가 의심스러운지**만 알려 줄 뿐 비용을 수치로 주지 않는다. 노란색이 보여도 hitch가 없으면 고치지 않아도 되므로, 판단은 Instruments 측정으로 한다.

<br>

### 6. 그 밖의 리스트 성능 요소

| **문제** | **원인** | **해결** |
| --- | --- | --- |
| **스크롤 끊김** | `cellForRowAt`에서 동기 디코딩·복잡한 문자열 처리 (메인 스레드) | 백그라운드에서 미리 계산, 다운샘플링(unit03), 셀 구성은 값 대입만 |
| **높이 계산 지연** | 로딩 시점에 모든 행의 높이를 측정 | `estimatedRowHeight`로 계산 비용의 일부를 로딩 시점에서 스크롤 시점으로 미룸. 기본값은 `automaticDimension`이고, 셀이 스스로 크기를 정하면 `0`으로 두면 안 됨 |
| **네트워크 대기** | 셀이 보일 때 비로소 이미지 요청 | `UITableViewDataSourcePrefetching`으로 곧 보일 행의 이미지를 미리 요청 |

프리페치는 `prefetchRowsAt`에서 요청을 시작하고, 스크롤 방향이 바뀌면 `cancelPrefetchingForRowsAt`에서 취소한다.

<br>

### 7. 데이터 갱신: reloadData, 배치 업데이트, Diffable

| **방식** | **하는 일** | **비용·사용자 경험** |
| --- | --- | --- |
| **`reloadData()`** | 모든 데이터를 다시 조회하고 **보이는 행을 전부 다시 표시** (Apple) | 어느 행이 바뀌었는지 모르므로 보이는 셀을 모두 다시 구성하고, 삽입·삭제 애니메이션이 없음 |
| **`performBatchUpdates` + `insertRows`·`deleteRows`** | 알려 준 행만 바꾸고 애니메이션 | 개수·인덱스를 개발자가 직접 맞춰야 함 |
| **Diffable Data Source** (iOS 13) | 이전·새 스냅샷을 비교해 삽입·삭제·이동을 자동 계산 | 변경분만 구성하고 애니메이션, 인덱스 계산이 없음 |

**배치 업데이트가 크래시하는 조건**: 데이터 소스가 돌려주는 행 수가 `갱신 전 개수 ± 삽입·삭제 수`와 다르면 `NSInternalInconsistencyException`("Invalid update: invalid number of rows in section …")으로 종료된다. 모델은 이미 바뀌었는데 insert/delete 호출이 빠졌거나, 반대의 경우가 대표적이다. 예방 방법은 다음과 같다.

- 모델 변경과 insert/delete 호출을 **한 곳에서 함께**, 메인 스레드에서 직렬로 처리한다 (비동기 응답이 그 사이에 모델을 바꾸지 못하게)
- 배치 업데이트 중에 `reloadData()`를 섞지 않는다 (Apple은 삽입·삭제 처리 중 호출을 금지함)
- 변경 계산이 복잡하면 직접 인덱스를 세지 말고 Diffable로 넘긴다

```swift
enum Section { case main }

lazy var dataSource = UITableViewDiffableDataSource<Section, Product.ID>(
    tableView: tableView
) { tableView, indexPath, id in
    let cell = tableView.dequeueReusableCell(
        withIdentifier: "ProductCell", for: indexPath) as! ProductCell
    if let product = self.store.product(id: id) {
        cell.configure(with: product)
    }
    return cell
}

func apply(_ products: [Product]) {
    var snapshot = NSDiffableDataSourceSnapshot<Section, Product.ID>()
    snapshot.appendSections([.main])
    snapshot.appendItems(products.map(\.id))
    dataSource.apply(snapshot, animatingDifferences: true)
}
```

**식별자 설계**: 스냅샷의 항목 식별자 타입은 `Hashable`이어야 하며, 스냅샷은 식별자의 `hash`와 `==`로 항목이 같은지 판단한다.

| **식별자** | **내용만 바뀌면** | **갱신 방법** |
| --- | --- | --- |
| **ID만** (위 코드) | 같은 항목으로 보여 diff가 없고 셀도 그대로 | `snapshot.reconfigureItems([id])` (iOS 15). 셀 종류 자체를 바꿔야 하면 `reloadItems` |
| **모든 프로퍼티를 hash에 포함** | 다른 항목으로 보여 **삭제 + 삽입**으로 처리 | 별도 갱신은 필요 없지만 의도하지 않은 삭제·삽입 애니메이션과 새 셀 구성이 생김 |

> 💡 `reconfigureItems`는 기존 셀을 유지한 채 다시 구성하므로 `prepareForReuse`가 호출되지 않고, Apple은 셀을 교체할 필요가 없다면 `reloadItems`보다 이쪽을 권한다. 위 셀 프로바이더는 ID로 모델을 다시 조회하므로 reconfigure 시 최신 값을 읽는다.

> ⚠️ Diffable은 삽입·삭제 인덱스를 직접 세지 않아도 되므로 그 계산 실수를 줄여 줄 뿐, 모든 오류를 막지는 않는다. 식별자는 스냅샷 안에서 **유일**해야 한다.

- iOS 14부터 `UICollectionView.CellRegistration`과 컴포지셔널 레이아웃을 함께 쓰면 문자열 식별자와 강제 캐스팅 없이 셀을 구성할 수 있다
- SwiftUI `List`의 내부 재사용 방식은 공식 문서에 명시되어 있지 않으므로 mobile-ios unit07을 참고한다. 행 안의 비동기 작업은 `.task(id:)`처럼 **항목 ID에 묶어** 같은 문제를 피한다

<br>

### 8. 무한 스크롤 설계

| **문제** | **원인** | **대응** |
| --- | --- | --- |
| **늦은 로딩** | 마지막 셀에 닿은 뒤에 요청하면 빈 구간이 보임 | 끝에서 N개(예: 5개) 남았을 때 프리페치 콜백에서 요청 |
| **중복 요청** | 같은 트리거가 스크롤 중 여러 번 호출됨 | `isLoading`·`hasNext` 플래그로 요청 중이면 무시 |
| **중복 데이터** | 페이지 사이에 서버 데이터가 밀려 같은 항목이 두 페이지에 걸침 | ID 집합으로 중복 제거 (페이징 방식은 database unit10 참고) |
| **경합** | 새로고침 중·후에 이전 목록 기준의 응답이 도착 | 요청마다 **세대 번호**를 붙여 응답 시 비교하고, 새로고침은 진행 중인 요청을 취소 |

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-ios/unit04/page-race.png" width="100%">

초록 상자(③)에서 낡은 응답이 버려지는 지점을 보자. 새로고침은 세대를 올리고 목록을 비우므로, 이전 세대의 응답은 도착해도 반영되지 않는다.

```swift
func loadNextPage(reset: Bool = false) {
    if reset {                       // pull-to-refresh
        pageTask?.cancel(); generation += 1
        isLoading = false; hasNext = true
        loadedIDs = []; products = []
    }
    guard !isLoading, hasNext else { return }
    isLoading = true
    let gen = generation
    pageTask = Task {
        let page = try? await api.fetch(after: products.last?.id)
        guard gen == generation else { return }   // 낡은 응답 폐기
        isLoading = false
        guard let page else { return }
        hasNext = page.hasNext
        products += page.items.filter { loadedIDs.insert($0.id).inserted }
        apply(products)
    }
}
```

**수천 개가 쌓이면**: 셀은 재사용 덕에 상수지만, 항목 수에 비례하는 부분이 남는다.

| **대상** | **항목이 늘면** | **대응** |
| --- | --- | --- |
| **셀 인스턴스** | 화면 개수로 일정 (안전) | 없음 |
| **모델 배열** | 항목 수에 비례해 증가 | 화면에 필요한 필드만 보관 |
| **이미지 캐시** | 본 이미지가 쌓여 가장 큰 부담 | `NSCache` 상한 설정, 다운샘플링 (unit03) |
| **스냅샷 diff** | `apply`마다 항목 수에 비례한 비교 | 스냅샷에는 ID만 담아 작게 유지 |

<br>

### 9. 면접·실무 체크포인트

| **질문** | **핵심 답변** |
| --- | --- |
| **셀 재사용과 prepareForReuse는?** | 화면 밖 셀을 큐에 보관했다가 재활용해 셀 개수를 상수로 유지. dequeue가 재사용 셀을 돌려주기 직전 `prepareForReuse`로 취소·상태·콜백을 정리하고, 내용은 `configure`에서 덮어씀 |
| **비동기 이미지가 다른 셀에 보이는 이유와 해결은?** | 같은 인스턴스에 응답 순서가 보장되지 않는 응답이 도착하기 때문. URL·ID 비교, 취소, `NSCache` |
| **오프스크린 렌더링을 줄이려면?** | `shadowPath`, 마스크 레이어 대신 `cornerRadius`+`masksToBounds`, 필요하면 미리 둥글린 이미지 같은 대안. 실기기에서 Color Offscreen-Rendered와 Instruments로 확인 |
| **reloadData 대신 Diffable을 쓰는 이유는?** | 변경분만 구성·애니메이션하고 인덱스를 직접 계산하다 생기는 실수를 줄임. 내용 갱신은 `reconfigureItems` |
| **무한 스크롤의 경합은?** | 로딩 플래그, ID 중복 제거, 세대 번호로 낡은 응답 폐기 |

- 이미지 메모리와 캐시 정책은 **unit03**, 네트워크 요청과 응답 캐싱은 **unit06**을 참고할 것
