## 리스트 성능

피드·채팅·검색 결과처럼 수천 개 항목을 스크롤하는 리스트는 모바일 앱 성능 문제의 대부분이 발생하는 곳이다. View 시스템의 **RecyclerView(ViewHolder 패턴·DiffUtil)**와 Compose의 **LazyColumn**은 구현은 다르지만 "보이는 만큼만 만들고, **재사용**하며, **바뀐 항목만** 갱신한다"는 같은 원칙 위에 서 있다.

<br>

### 1. 왜 리스트가 성능의 병목인가

- 화면은 초당 60프레임(120Hz 기기는 120프레임)을 그려야 하므로 **프레임당 예산은 약 16ms(120Hz는 약 8ms)**임
- 항목 하나의 비용 = 레이아웃 인플레이트(또는 컴포지션) + 측정·배치 + 데이터 바인딩. 스크롤 중 새 항목이 나타날 때마다 이 비용을 전부 치르면 예산을 넘겨 **프레임 드랍(Jank)**이 발생함
- 항목이 1,000개인데 화면에 10개만 보인다면, 1,000개를 모두 만드는 것은 메모리와 시간 모두 낭비임

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/mobile-android/unit09/recycle-slots.png" width="100%">

그림에서 볼 것: 스크롤해도 **View 개수는 3개로 그대로**이고, 밀려난 View A가 다른 항목의 자리에 다시 쓰인다.

> 💡 "ScrollView 안에 항목 1,000개를 넣으면 왜 느린가요?"에 대한 답은 **모든 항목을 즉시 생성해 메모리에 올리고 측정까지 하기 때문**이다. RecyclerView·LazyColumn은 보이는 것만 만들고 나머지는 지연(Lazy) 생성한다.

<br>

### 2. RecyclerView의 구조

### 2-1. 네 역할의 분담

| **구성 요소**        | **맡은 일**                                                          |
| -------------------- | -------------------------------------------------------------------- |
| **Adapter**          | 데이터를 항목 View에 연결(`onCreateViewHolder`·`onBindViewHolder`)   |
| **ViewHolder**       | 항목 View와 자식 View 참조를 보관                                    |
| **LayoutManager**    | 항목을 **어떻게 배치할지**와 화면 밖으로 나간 View를 **언제 재활용할지** 결정 |
| **RecycledViewPool** | 재활용할 ViewHolder를 viewType별로 보관                              |

- RecyclerView 자체는 배치하지 않고 LayoutManager에 맡김. 그래서 세로 목록·격자·가로 목록을 LayoutManager 교체만으로 바꿀 수 있음
- 과거 `ListView`에서는 `getView()`마다 `findViewById()`를 반복해 느렸고, ViewHolder 패턴은 이를 한 번만 수행하도록 고안됨. RecyclerView는 이 패턴을 **강제**함

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/mobile-android/unit09/recycle-flow.png" width="100%">

그림에서 볼 것: 비싼 `onCreateViewHolder`(인플레이트)는 **풀에 같은 viewType이 없을 때만** 호출된다. 풀을 채우고 미스를 줄이는 것이 성능의 핵심이다.

<br>

### 2-2. 기본 어댑터 구현

```kotlin
class UserAdapter : RecyclerView.Adapter<UserAdapter.UserViewHolder>() {
    private var items: List<User> = emptyList()

    // 자식 View 참조를 생성 시 한 번만 찾아 둠
    class UserViewHolder(private val binding: ItemUserBinding) : RecyclerView.ViewHolder(binding.root) {
        fun bind(user: User) {
            binding.name.text = user.name
            binding.email.text = user.email
            binding.newIcon.isVisible = user.isNew   // 모든 분기에서 상태를 명시
        }
    }

    override fun onCreateViewHolder(parent: ViewGroup, viewType: Int): UserViewHolder =
        UserViewHolder(ItemUserBinding.inflate(LayoutInflater.from(parent.context), parent, false))

    override fun onBindViewHolder(holder: UserViewHolder, position: Int) = holder.bind(items[position])

    override fun getItemCount() = items.size
}
```

`onBindViewHolder`는 스크롤 중 매우 자주 호출되므로 **가볍게** 유지해야 함. 날짜 포매팅·이미지 디코딩 같은 무거운 작업은 데이터 준비 단계(ViewModel)나 이미지 라이브러리(Coil·Glide)에 맡김.

> ⚠️ ViewHolder는 재사용되므로 **바인딩 시 모든 상태를 명시적으로 설정**해야 한다. 아래처럼 아이콘을 `if (user.isNew) icon.visibility = VISIBLE`로만 바꾸고 `GONE`으로 되돌리지 않으면 이전 항목의 상태가 남는다.

```
항목 3 바인딩: isNew = true  → 아이콘 VISIBLE
스크롤 → 같은 ViewHolder를 항목 7에 재사용
항목 7 바인딩: isNew = false → 아이콘을 건드리지 않음 → VISIBLE 그대로 (버그)
```

<br>

### 2-3. LayoutManager와 프리페치

| **LayoutManager**       | **배치**          | **성능에서 볼 점**                                                         |
| ----------------------- | ----------------- | -------------------------------------------------------------------------- |
| **LinearLayoutManager** | 한 방향 한 줄     | 한 칸 스크롤에 새 항목 1개가 필요함                                        |
| **GridLayoutManager**   | `spanCount`개 열  | 한 줄 스크롤에 항목 `spanCount`개가 동시에 필요해 프레임당 바인딩 비용이 커짐 |

- Grid에서 헤더처럼 폭이 다른 항목은 `SpanSizeLookup`으로 칸 수를 지정함. 이때도 헤더와 일반 항목은 viewType을 나눠야 함 (§3)
- **프리페치**: 스크롤 방향에서 곧 나타날 항목의 생성·바인딩을 UI 스레드의 빈 틈에 미리 처리함. 작업이 개별 생성·바인딩 단위로 쪼개져 있어 틈에 끼워 넣기 쉬움
- **중첩 목록**: 세로 목록 안의 가로 목록은 바인딩되는 시점에 자식 항목이 아직 없음. 안쪽 `LinearLayoutManager`의 `setInitialPrefetchItemCount(n)`은 안쪽 목록이 나타나기 전에 미리 준비할 항목 수를 정함. 화면에 보이는 개수 정도로 설정함
- 안쪽 RecyclerView들이 `setRecycledViewPool()`로 **풀 하나를 공유**하면 서로의 ViewHolder를 재활용해 인플레이트가 줄어듦

**setHasFixedSize(true)**는 항목 높이를 고정하는 설정이 아니라, "어댑터 내용이 바뀌어도 **RecyclerView 자체의 크기는 변하지 않는다**"는 힌트임. 공식 문서는 RecyclerView의 크기가 자식 크기나 어댑터 내용(항목 수는 예외)에 좌우되지 않음을 미리 알면 여러 최적화를 할 수 있다고 설명하며, 이 설정을 켜면 어댑터 내용이 바뀔 때 전체 레이아웃을 무효화하는 일을 피할 수 있음. 따라서 항목별 측정을 줄여 주는 설정은 아님.

| **RecyclerView 크기**                                   | **`setHasFixedSize(true)`**                          |
| ------------------------------------------------------- | ---------------------------------------------------- |
| 자식 크기·어댑터 내용과 무관 (예: `match_parent`·고정 크기) | 사용 가능                                            |
| 자식 크기나 어댑터 내용에 좌우됨 (예: `wrap_content`)   | 사용하지 않음. 문서가 전제하는 조건을 만족하지 않음  |

<br>

### 3. 여러 종류의 항목 — viewType

헤더·본문·광고처럼 레이아웃이 다른 항목은 `getItemViewType()`으로 유형을 반환하고, `onCreateViewHolder`에서 viewType으로 분기해 서로 다른 ViewHolder를 만듦. 풀은 **viewType별**로 따로 관리됨.

```kotlin
override fun getItemViewType(position: Int) = when (items[position]) {
    is FeedItem.Header -> TYPE_HEADER
    is FeedItem.Post -> TYPE_POST
    is FeedItem.Ad -> TYPE_AD
}

override fun onCreateViewHolder(parent: ViewGroup, viewType: Int): RecyclerView.ViewHolder =
    when (viewType) {
        TYPE_HEADER -> HeaderViewHolder.create(parent)
        TYPE_POST -> PostViewHolder.create(parent)
        else -> AdViewHolder.create(parent)
    }
```

| **나누는 정도**                           | **결과**                                                              |
| ----------------------------------------- | --------------------------------------------------------------------- |
| 레이아웃이 다른데 같은 viewType            | 잘못된 레이아웃에 바인딩되어 크래시                                   |
| 레이아웃이 같은데 viewType을 데이터마다 다르게 | 풀이 viewType별로 쪼개져 **재사용 확률이 떨어지고 인플레이트가 늘어남** |
| 레이아웃 구조가 다를 때만 분리            | 적정. 유형이 늘수록 코드 분기와 ViewHolder 클래스도 함께 늘어남        |

- 유형을 `sealed` 클래스로 모델링하면 `when`이 모든 경우를 강제해, 새 유형을 추가할 때 분기 누락을 컴파일러가 잡아 줌
- Compose의 `contentType`이 viewType과 같은 역할임 (§6, unit04 참고)

<br>

### 4. DiffUtil — 바뀐 항목만 갱신하기

- 목록이 바뀔 때 `notifyDataSetChanged()`를 부르면 **화면에 보이는 항목을 모두 다시 바인딩**하고 기본적으로 애니메이션도 없음
- **DiffUtil**은 이전·새 목록을 비교(Eugene Myers 차이 알고리즘)해 삽입·삭제·이동·변경을 계산하고, 필요한 `notifyItemXxx()`만 호출함
- `ListAdapter`는 DiffUtil 계산을 **백그라운드 스레드**에서 수행한 뒤 결과를 메인 스레드에 반영하는 어댑터로, 실무 표준임

```kotlin
object UserDiffCallback : DiffUtil.ItemCallback<User>() {
    // 같은 항목인가? (정체성) → id 비교
    override fun areItemsTheSame(oldItem: User, newItem: User) = oldItem.id == newItem.id
    // 내용이 같은가? (변경 여부) → data class equals
    override fun areContentsTheSame(oldItem: User, newItem: User) = oldItem == newItem
}

class UserAdapter : ListAdapter<User, UserViewHolder>(UserDiffCallback) {
    override fun onCreateViewHolder(parent: ViewGroup, viewType: Int): UserViewHolder = /* 동일 */
    override fun onBindViewHolder(holder: UserViewHolder, position: Int) = holder.bind(getItem(position))
}

// 새 목록을 넘기면 차이를 계산해 필요한 부분만 갱신·애니메이션
adapter.submitList(newUsers)
```

`[A, B, C]`가 `[A, C]`로 바뀔 때의 계산 과정:

```
areItemsTheSame:    A = A ✓,  C = C ✓,  B는 새 목록에 없음
areContentsTheSame: A ✓,  C ✓ (내용 변화 없음)
결과: 삭제(position = 1, count = 1) 한 번 → A·C는 다시 바인딩되지 않고 B만 사라지는 애니메이션
```

- `areItemsTheSame`은 **정체성(ID)**, `areContentsTheSame`은 **내용**을 비교함. 둘을 뒤섞으면 이동 감지가 깨지거나 변경이 무시됨
- 정체성은 같고 내용만 다르면 해당 위치만 "변경"으로 통지됨. `getChangePayload`를 구현하면 바뀐 필드만 알려 부분 바인딩도 가능함

> ⚠️ `submitList`에 **같은 리스트 인스턴스를 변경해서 다시 넘기면** 이전과 참조가 같아 갱신이 무시된다. 항상 새 리스트를 만들어 넘겨야 한다.

<br>

### 5. 항목 레이아웃 설계 — 측정과 인플레이트 비용

인플레이트는 풀 미스 때만 일어나지만, 첫 화면과 빠른 스크롤에서는 미스가 반복되므로 **레이아웃 한 개의 비용**도 줄여야 함. 측정·배치는 메인 스레드에서만 가능해서 워커 스레드로 옮길 수 없음.

| **방법**                        | **효과**                                                               | **주의**                              |
| ------------------------------- | ---------------------------------------------------------------------- | ------------------------------------- |
| **계층 평탄화 (ConstraintLayout)** | 중첩 단계가 줄어 측정·배치 대상 View 수가 감소. 공식 문서도 `LinearLayout`·`RelativeLayout`보다 효율적이라고 권장 | 단순한 구조는 `FrameLayout`이 더 가벼움 |
| **중첩 weight 피하기**          | weight를 쓰는 `LinearLayout`은 자식을 두 번 측정함                     | 중첩되면 단계마다 하위 트리를 다시 측정해 비용이 크게 늘어남 |
| **`<merge>` 사용**              | `<include>`로 붙인 레이아웃의 불필요한 래퍼 ViewGroup을 제거           | 중복 중첩은 Lint가 알려 줌             |
| **풀 공유·viewType 통합**       | 인플레이트 횟수 자체를 줄임 (§2-3, §3)                                 | 같은 레이아웃끼리만 공유 가능          |

- weight가 두 번 측정되는 이유: `LinearLayout`은 먼저 자식의 요청 크기를 측정해 남은 공간을 계산하고, 그 공간을 weight 비율로 나눠 자식을 **다시** 측정함. 공식 문서는 이를 "double taxation"(측정·배치를 한 번 이상 반복)이라 부르며, 목록 항목처럼 화면에 많이 반복되는 컨테이너에서 특히 부담이 된다고 설명함

<br>

### 6. Compose LazyColumn

### 6-1. 재사용 원리

- `LazyColumn`은 화면에 보이는 항목(과 약간의 사전 로딩 항목)만 **컴포지션**하고, 스크롤로 벗어난 항목은 컴포지션에서 빠짐. 일부는 재사용용으로 남겨 두지만 `remember` 상태는 유지되지 않음
- `contentType`을 주면 Compose가 **같은 유형의 항목끼리만 컴포지션을 재사용**함 (Compose 1.2부터). 구조가 비슷한 항목끼리 재사용해야 효율이 높기 때문임
- 항목마다 컴포저블 함수를 실행하므로 인플레이트 비용은 없지만, **항목 컴포저블이 무겁거나 불안정하면** 스크롤 시 재구성 비용이 그대로 드러남

| **흔한 오해**                    | **실제**                                                              |
| -------------------------------- | --------------------------------------------------------------------- |
| LazyColumn도 View를 재활용한다   | View가 없음. 재사용되는 것은 컴포지션이고, 단위는 `contentType`        |
| 재사용되니 `remember` 상태가 남는다 | 화면 밖으로 나가 폐기되면 `remember` 값은 사라짐 (`rememberSaveable`·ViewModel 사용) |
| `key`를 주면 재사용이 늘어난다   | `key`는 항목의 **정체성**을 알려 상태·애니메이션을 따라가게 할 뿐, 재사용 단위는 `contentType` |

### 6-2. key와 contentType 설정

```kotlin
// 안티패턴: key 없음 → 위치로 항목을 구분하므로 위치가 바뀐 항목은 기억한 상태를 잃음
LazyColumn {
    items(feed) { post -> PostCard(post) }
}

// 개선
LazyColumn(
    modifier = Modifier.fillMaxSize(),
    contentPadding = PaddingValues(vertical = 8.dp),
) {
    stickyHeader { FeedHeader() }
    items(
        items = feed,
        key = { it.id },          // 정체성 → 상태 보존·애니메이션
        contentType = { it.type },  // 유형별 컴포지션 재사용 (viewType에 해당)
    ) { post ->
        PostCard(post, modifier = Modifier.animateItem())
    }
}
```

- key가 없으면 항목의 상태가 **위치**에 묶임. 공식 문서도 "위치가 바뀌는 항목은 기억된 상태를 잃는다"고 설명함. 반대로 key가 있으면 위치가 바뀌어도 기억된 상태가 항목을 따라 이동함
- `key`의 역할과 규칙(유일성, Bundle 저장 가능 타입, 위치 기반 식별)은 unit04 참고. DiffUtil의 `areItemsTheSame`과 같은 정체성 개념임
- **`areContentsTheSame`에 해당하는 것은 Compose의 건너뛰기**임. 입력이 바뀌지 않은 항목은 재실행을 건너뛰며, 조건과 Strong Skipping은 unit04 참고. 항목 데이터 클래스를 불변으로 설계해야 유리함
- `Modifier.animateItem()`은 이전 `animateItemPlacement()`의 후속 API임. 이동뿐 아니라 추가·삭제 애니메이션도 다루며, 동작하려면 `key`가 있어야 함

### 6-3. LazyColumn 특유의 함정

| **함정**                                     | **결과**                                           | **대안**                                      |
| -------------------------------------------- | -------------------------------------------------- | --------------------------------------------- |
| `LazyColumn` 안에 같은 방향 `LazyColumn`      | 안쪽 높이를 제한하지 않으면 무한대로 측정되어 크래시 | 하나의 `LazyColumn`에 항목 유형을 섞어 넣음   |
| `Column` + `verticalScroll` + 많은 항목      | 지연 생성이 아니므로 ScrollView와 같은 문제        | 항목이 많으면 반드시 `LazyColumn`             |
| 항목 안에서 목록 변환(`posts.filter { }`)    | 스크롤·재구성마다 새 리스트 생성                   | ViewModel에서 미리 가공                       |
| `remember`로 항목별 상태 보관                | 화면 밖으로 나가면 사라짐                          | `rememberSaveable`(key 필요)이나 ViewModel    |

> 💡 "LazyColumn에 DiffUtil이 없는데 어떻게 바뀐 항목만 갱신하나요?"라는 질문에는 **`key`로 정체성을 보존하고, 입력이 같은 항목은 건너뛰는 것이 내용 비교 역할을 한다**고 답하면 된다. 별도 비교 알고리즘 없이 Compose 런타임의 일반 규칙으로 해결한다.

<br>

### 7. RecyclerView vs LazyColumn 비교

| **항목**                 | **RecyclerView (View)**                         | **LazyColumn (Compose)**                  |
| ------------------------ | ----------------------------------------------- | ----------------------------------------- |
| **항목 생성**            | XML 인플레이트 + ViewHolder                     | 컴포저블 함수 실행(컴포지션)              |
| **재사용 단위**          | `viewType`별 ViewHolder 풀                      | `contentType`이 같은 항목끼리 컴포지션 재사용 |
| **정체성**               | `DiffUtil.areItemsTheSame`(ID)                  | `key` 람다                                |
| **변경 감지**            | `areContentsTheSame` + 백그라운드 비교          | 입력이 같으면 **건너뛰기**                |
| **부분 갱신·애니메이션** | `notifyItemXxx` + `ItemAnimator`                | `key` + `Modifier.animateItem()`          |
| **초기 표시 속도**       | 인플레이트 비용 있음                            | 인플레이트 없음, 대신 첫 컴포지션 비용    |
| **코드량**               | Adapter·ViewHolder·XML·DiffCallback이 필요     | `items()` 블록 하나로 가능                |

성능 차이보다 **항목 컴포저블/바인딩의 무게**가 실제 체감 성능을 좌우함.

<br>

### 8. 큰 목록과 Paging 3

수만 건을 한 번에 불러오면 첫 표시가 늦고 메모리·네트워크가 낭비됨. **Paging 3**는 스크롤 위치에 맞춰 **필요한 페이지만** 읽어 옴. 공식 문서 기준으로 메모리 내 캐싱, 중복 요청 제거, 새로고침·재시도 등 오류 처리를 기본 제공함.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/mobile-android/unit09/paging-layers.png" width="100%">

| **계층**       | **컴포넌트**                                                  | **역할**                            |
| -------------- | ------------------------------------------------------------- | ----------------------------------- |
| **Repository** | `PagingSource` (네트워크+DB 캐시는 `RemoteMediator`)          | 키를 받아 한 페이지를 읽어 옴       |
| **ViewModel**  | `Pager` + `PagingConfig`                                      | `Flow<PagingData>`를 만들어 노출    |
| **UI**         | View: 어댑터(`paging-runtime`), Compose: `collectAsLazyPagingItems()` | 항목을 그리고 끝에 가까워지면 다음 페이지를 요청 |

```kotlin
class FeedPagingSource(private val api: FeedApi) : PagingSource<Int, Post>() {
    override suspend fun load(params: LoadParams<Int>): LoadResult<Int, Post> {
        val page = params.key ?: 1
        return try {
            val posts = api.feed(page, params.loadSize)
            LoadResult.Page(posts, prevKey = null, nextKey = if (posts.isEmpty()) null else page + 1)
        } catch (e: IOException) {
            LoadResult.Error(e)
        }
    }
    override fun getRefreshKey(state: PagingState<Int, Post>): Int? = null
}

// ViewModel
val feed: Flow<PagingData<Post>> =
    Pager(PagingConfig(pageSize = 20)) { FeedPagingSource(api) }.flow.cachedIn(viewModelScope)

// Compose
val items = viewModel.feed.collectAsLazyPagingItems()
LazyColumn {
    items(items.itemCount, key = items.itemKey { it.id }) { index ->
        items[index]?.let { PostCard(it) } ?: PostPlaceholder()
    }
}
```

View 시스템에서는 `PagingDataAdapter`에 DiffUtil 콜백을 넘기고 `submitData`로 `PagingData`를 전달함. 로딩 중인 자리는 `null`로 오므로 플레이스홀더를 그림.

<br>

### 9. 공통 최적화 체크리스트

- **데이터는 미리 가공**: 포매팅·정렬·필터링은 ViewModel에서 끝내고 UI 모델(불변 data class)로 내려보냄
- **이미지는 라이브러리에 위임**: Coil·Glide는 크기 조절·캐시·취소를 처리함. 항목 크기에 맞는 해상도를 요청해 메모리를 아낌
- **릴리스 빌드로 측정**: 디버그 빌드(특히 Compose)는 실제보다 훨씬 느림. Macrobenchmark와 Baseline Profile을 적용한 릴리스 빌드에서 판단 (unit04 참고)

> ⚠️ **스크롤 성능은 항목 하나의 비용 × 한 프레임에 새로 나타나는 개수다**: 리스트 프레임워크가 아무리 잘 재사용해도 항목 하나가 5ms 걸리면 한 프레임에 4개만 새로 나타나도 20ms로 예산(약 16ms)을 넘긴다. 첫 표시처럼 10개를 한꺼번에 그리면 50ms다. 최적화의 첫 대상은 항상 **항목 레이아웃·바인딩·컴포저블 자체**다.

<br>

### 10. 정리

- 원칙: **보이는 만큼만 생성, 화면 밖 항목 재사용, 바뀐 항목만 갱신**
- 인플레이트는 풀 미스 때만 일어나므로 viewType은 레이아웃이 다를 때만 나누고, 바인딩에서는 모든 상태를 명시함
- 갱신 비교: DiffUtil의 ID·내용 비교 ↔ LazyColumn의 `key`·건너뛰기
