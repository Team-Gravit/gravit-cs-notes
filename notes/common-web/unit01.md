## 브라우저 렌더링 파이프라인

브라우저가 HTML·CSS·JavaScript를 받아 **화면의 픽셀로 바꾸기까지의 단계별 흐름**이다. 첫 화면이 늦게 뜨거나, 애니메이션이 끊기거나, 읽던 글이 갑자기 밀리는 문제는 모두 이 흐름의 어느 단계에서 생겼는지 알아야 고칠 수 있다.

| **겪는 문제** | **원인이 있는 곳** | **관련 절** |
| --- | --- | --- |
| **흰 화면이 오래 보임** | CSS·스크립트를 기다리느라 시작을 못 함 | 2 |
| **읽던 글이 갑자기 밀림** | 레이아웃이 다시 계산됨 | 4 |
| **애니메이션·스크롤이 끊김** | 한 프레임의 작업이 제시간에 안 끝남 | 6, 7 |

<br>

### 1. 렌더링 파이프라인 한눈에 보기

브라우저 렌더링 엔진(Chrome의 Blink, Safari의 WebKit, Firefox의 Gecko)은 문서를 아래 단계로 처리한다. 이 전체 경로를 **크리티컬 렌더링 패스(Critical Rendering Path, CRP)**라 부른다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-web/unit01/render-pipeline.png" width="100%">

| **단계** | **입력 → 출력** | **하는 일** |
| --- | --- | --- |
| **파싱** | HTML·CSS 바이트 → DOM·CSSOM | 바이트 → 문자 → 토큰 → 노드 → 트리 |
| **스타일 계산** | DOM + CSSOM → 렌더 트리 | 노드마다 최종 스타일 결정 |
| **레이아웃** | 렌더 트리 → 박스 좌표 | 각 요소의 **위치와 크기** 계산 |
| **페인트** | 박스 좌표 → 그리기 명령 | 색·글자·테두리·그림자를 그림 |
| **합성** | 레이어들 → 최종 프레임 | 레이어를 **겹쳐 합쳐** 화면에 표시 |

JavaScript가 DOM이나 CSSOM을 수정하면 필요한 단계부터 다시 실행된다(unit02 참고).

> 💡 면접에서는 "주소창에 URL을 입력하면 화면이 뜨기까지"의 후반부로 자주 묻는다. 네트워크 단계(DNS·TCP·HTTP)는 network 챕터에서 다루고, 이 유닛은 **응답 HTML을 받은 이후**에 집중한다.

<br>

### 2. DOM과 CSSOM 구성

**HTML 파싱과 DOM**

HTML 파서는 바이트 스트림을 **토큰화(Tokenizing)**한 뒤 노드로 만들어 **DOM(Document Object Model)** 트리를 구성한다.

- 오류에 관대해서 닫히지 않은 태그도 파서가 보정함
- **점진적(incremental)**으로 진행되어 문서 전체가 도착하기 전에도 앞부분부터 트리를 만듦
- `<script>`를 만나면 멈추고 스크립트를 실행함(**파서 차단**). 스크립트가 `document.write()`나 DOM 조작으로 문서를 바꿀 수 있기 때문임. `async`·`defer`로 완화하는 방법은 unit04 참고

**CSS 파싱과 CSSOM**

CSS는 **CSSOM(CSS Object Model)** 트리로 변환된다. 뒤에 오는 규칙이 앞의 규칙을 덮어쓸 수 있으므로(캐스케이딩), 스타일시트를 다 읽기 전에는 어떤 노드의 최종 스타일도 확정할 수 없다. 그래서 CSS는 **부분 적용을 하지 않는 렌더링 차단(render blocking)** 리소스다.

> ⚠️ CSS는 HTML 파싱을 멈추지는 않지만, CSSOM이 완성될 때까지 **렌더 트리 이후 단계가 전부 대기**한다. `<head>`에 거대한 CSS 파일 하나를 두면 첫 화면이 늦어지는 이유다. 첫 화면에 필요한 최소 CSS(Critical CSS)만 인라인하고 나머지는 지연 로딩한다.

<br>

### 3. 렌더 트리와 스타일 계산

DOM과 CSSOM을 결합해 **화면에 그릴 노드만** 모은 것이 **렌더 트리(Render Tree)**다. 각 노드에는 캐스케이딩·상속·기본값을 모두 반영한 **계산된 스타일(Computed Style)**이 붙는다. 아래 HTML이 이 단계를 거치면 어떻게 되는지 따라가 보자.

```html
<body>
  <div class="card">
    <h2>제목</h2>
    <p style="display: none">숨김 문단</p>
  </div>
</body>
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-web/unit01/dom-vs-render-tree.png" width="100%">

- `display: none`인 요소와 **그 자손**은 렌더 트리에 포함되지 않음
- `<head>`, `<script>`, `<meta>`처럼 시각적 표현이 없는 노드도 제외됨
- `::before`·`::after` 같은 의사 요소는 DOM에는 없지만 렌더 트리에는 **포함됨**

**안 보이게 만드는 세 가지 방법** (셋 다 DOM에는 남는다)

| **속성** | **렌더 트리와 공간** | **클릭 이벤트** |
| --- | --- | --- |
| **display: none** | 렌더 트리에서 **제외**, 공간 없음 | 못 받음 (박스가 없음) |
| **visibility: hidden** | 포함, **공간 차지** | 못 받음 (숨긴 박스는 클릭 대상에서 빠짐) |
| **opacity: 0** | 포함, 공간 차지 | **받음** (투명하게 그릴 뿐 박스는 그대로) |

**스타일 계산 비용**은 어떤 규칙이 어떤 요소에 적용되는지 찾는 **선택자 매칭**에서 나오며, 최악의 경우 **요소 수 × 선택자 수**에 비례한다. 브라우저는 선택자를 **오른쪽에서 왼쪽으로** 매칭하므로, `.list li a`처럼 오른쪽 끝이 광범위하면 모든 `a`가 후보가 되어 조상을 확인해야 한다.

<br>

### 4. 레이아웃(Layout)

렌더 트리의 각 노드가 **어디에, 얼마나 큰 크기로** 놓이는지 계산하는 단계다. Firefox에서는 **리플로우(Reflow)**라고 부른다. 루트부터 트리를 순회하며 `x, y, width, height`를 정하고, `50%` 같은 상대 값을 픽셀로 확정한다.

앞의 HTML에 아래 CSS를 적용하고 뷰포트 폭이 400px이라고 하자.

```css
body  { margin: 0; }
.card { width: 50%; padding: 10px; background: #eee; }
h2, p { margin: 0; height: 30px; }
```

```
.card : x=0,  y=0,  width=220, height=50   # 400의 50% + 좌우 padding 20
h2    : x=10, y=10, width=200, height=30
p     : 좌표 없음 (렌더 트리에 없음)

p의 display: none을 지우면
p     : x=10, y=40, width=200, height=30
.card : height 50 → 80                     # 아래에 있는 요소도 30px 밀림
```

이처럼 한 요소의 크기 변화는 **형제·부모·자손**의 위치에 연쇄적으로 영향을 준다. 그래서 레이아웃은 범위가 넓고 비용이 크다.

크기를 지정하지 않은 이미지·광고가 늦게 도착해도 같은 일이 생겨, 읽던 글이 갑자기 아래로 밀린다. 이를 막는 방법과 측정 지표(CLS)는 unit10을 참고한다.

**강제 동기 레이아웃**

브라우저는 스타일을 바꿀 때마다 레이아웃을 하지 않고 **모아서(batch)** 처리한다. 그런데 `offsetWidth`, `getBoundingClientRect()`처럼 기하 정보를 **읽으면** 정확한 값을 돌려주기 위해 미뤄 둔 레이아웃을 그 자리에서 실행해야 한다.

```javascript
const card = document.querySelector('.card');
card.style.width = '300px';     // 쓰기: 레이아웃을 예약만 함
console.log(card.offsetWidth);  // 읽기: 즉시 레이아웃 실행 → 320
```

> ⚠️ 반복문에서 이런 쓰기와 읽기를 번갈아 하면 반복마다 레이아웃이 실행된다(**레이아웃 스래싱**, unit02 참고).

<br>

### 5. 페인트(Paint)와 래스터화

레이아웃으로 확정된 박스에 **색·배경·테두리·그림자·텍스트**를 그리는 단계다. 두 작업으로 나뉜다.

1. **페인트 레코드 생성**: 무엇을 어떤 순서로 그릴지 명령 목록을 만듦. 앞의 예시라면 "(0, 0)에 220×50 회색 사각형 → (10, 10) 위치에 글자 '제목'"
2. **래스터화(Rasterization)**: 명령 목록을 실제 픽셀로 바꿈. 최신 브라우저는 별도 래스터 스레드나 GPU에서 수행함

그리는 순서는 소스 순서만이 아니라 **쌓임 맥락(Stacking Context)**과 `z-index`를 기준으로 정해진다. 한 쌓임 맥락 안에서는 뒤에 그린 것이 위를 덮는다.

`box-shadow`, `filter: blur()`, 큰 영역의 `border-radius`처럼 픽셀 계산이 많은 속성은 페인트 비용이 크다. Chrome DevTools의 Rendering 탭에서 **Paint flashing**을 켜면 다시 그려지는 영역이 초록색으로 표시된다.

<br>

### 6. 합성(Composite)과 레이어

브라우저는 페이지를 여러 **레이어(Layer)**로 나눠 따로 래스터화한 뒤, **합성 스레드(Compositor Thread)**가 GPU를 통해 하나의 프레임으로 합친다. 합성 스레드는 JavaScript·레이아웃·페인트를 처리하는 **메인 스레드와 별개**다.

별도 레이어로 분리된 요소는 `transform`(이동·확대·회전)과 `opacity`만 변경하면 레이아웃·페인트를 건너뛰고 합성만 다시 한다. 따로 그려 둔 레이어의 **위치나 투명도만 바꾸면** 되기 때문이다(unit02 참고).

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-web/unit01/compositor-thread.png" width="100%">

| **작업** | **메인 스레드가 바쁠 때** | **이유** |
| --- | --- | --- |
| **CSS 애니메이션·트랜지션의 transform** (레이어로 승격된 요소) | 계속 움직일 수 있음 | 메인 스레드 밖(합성 스레드·GPU)에서 처리할 수 있음 |
| **rAF로 transform 갱신** | **멈출 수 있음** | 값을 바꾸는 JS가 메인 스레드에서 실행됨 |
| **스크롤** (터치·휠 리스너 없음) | **계속 움직임** | 합성 스레드가 레이어를 옮기면 됨 |
| **스크롤** (non-passive 터치·휠 리스너 영역) | **기다림** | JS가 `preventDefault()`로 막을지 확인해야 함 |

스크롤을 막지 않는 리스너라면 `{ passive: true }`로 등록해, 합성 스레드가 JS를 기다리지 않게 한다.

**레이어가 분리되는 대표 조건**

| **조건** | **분리하는 이유** |
| --- | --- |
| 3D `transform`(`translateZ` 등), `will-change: transform`·`opacity` | 위치·투명도가 바뀔 것을 대비 |
| `transform`·`opacity`에 걸린 애니메이션·트랜지션 | 프레임마다 다시 그리지 않으려고 |
| `<video>`, `<canvas>`, `<iframe>` 요소 | 내용이 나머지 페이지와 따로 갱신됨 |
| 스크롤되는 화면의 `position: fixed` | 본문이 스크롤돼도 제자리에 있어야 함 |
| 다른 합성 레이어 위에 겹치는 요소 | 겹치는 순서를 유지해야 함 |

> ⚠️ 레이어는 공짜가 아니다. 레이어마다 **메모리와 GPU 텍스처 업로드 비용**이 든다. `will-change`를 남발하지 말고 **실제로 애니메이션되는 요소에만, 필요한 시점에만** 적용한다.

<br>

### 7. 프레임과 렌더링 타이밍

60Hz 화면은 약 **16.7ms마다** 갱신된다. 화면은 이 정해진 시점(**VSync**)에만 새 프레임을 보여 줄 수 있다. 한 프레임의 작업은 다음 순서로 진행된다.

1. JavaScript 실행
2. `requestAnimationFrame`(rAF) 콜백
3. 스타일 계산 → 레이아웃 → 페인트 → 합성

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-web/unit01/frame-deadline.png" width="100%">

B처럼 마감을 놓치면 이전 화면이 한 번 더 보인다. 사용자는 이를 **끊김(jank, 프레임 드롭)**으로 느낀다.

**requestAnimationFrame**

rAF 콜백은 다음 프레임의 스타일 계산 직전에 실행된다. 반면 `setInterval(fn, 16)`은 화면 갱신 주기와 맞지 않아 한 프레임에 두 번 실행되거나 한 프레임을 건너뛸 수 있다.

```javascript
// 화면 갱신 주기에 맞춰 프레임당 한 번 이동
function step(timestamp) {
  const x = (timestamp / 10) % 300;
  el.style.transform = `translateX(${x}px)`;
  requestAnimationFrame(step);  // 다음 프레임 예약
}
requestAnimationFrame(step);
```

**스크롤처럼 자주 발생하는 이벤트**

이벤트마다 화면을 갱신하면, 그려지지도 않을 중간 결과를 계산하게 된다. 플래그로 rAF 예약을 **프레임당 한 번**으로 묶는다.

```javascript
let scheduled = false;
window.addEventListener('scroll', () => {
  if (scheduled) return;       // 이미 예약했으면 무시
  scheduled = true;
  requestAnimationFrame(() => {
    scheduled = false;
    // 실행 시점의 최신 스크롤 위치를 읽음
    bar.style.transform = `translateX(${window.scrollY}px)`;
  });
});
```

| **방식** | **실행 간격** | **어울리는 작업** |
| --- | --- | --- |
| **rAF로 묶기** | 화면 갱신마다 최대 1번 | 스크롤에 따라 화면을 바꾸는 작업 |
| **스로틀링** | 정한 시간(예: 200ms)마다 최대 1번 | 로그 전송처럼 매 프레임이 필요 없는 작업 |

스로틀링은 호출 횟수를 마음대로 줄일 수 있지만 화면 갱신 시점과 어긋난다. 간격을 길게 잡으면 화면이 뚝뚝 끊겨 보인다. 이벤트 루프에서 렌더링 기회가 언제 오는지는 unit03에서 다룬다.

<br>

### 8. 정리

| **단계** | **느려지는 원인** | **대표 최적화** |
| --- | --- | --- |
| **파싱** | 동기 스크립트, 대용량 CSS | `defer`·`async`, Critical CSS (unit04) |
| **스타일 계산** | 복잡한 선택자, 많은 노드 | 선택자 단순화, DOM 크기 축소 |
| **레이아웃** | 기하 속성 변경, 강제 동기 레이아웃 | 읽기·쓰기 분리, `contain` (unit02) |
| **페인트** | 그림자·블러, 넓은 페인트 영역 | 페인트 영역 최소화, 레이어 분리 |
| **합성** | 레이어 과다로 메모리 낭비 | `transform`·`opacity`만 애니메이션, `will-change` 절제 |

> 💡 끊김의 원인 단계는 DevTools Performance 패널에서 녹화해, 긴 프레임 안에서 스크립트·Layout·Paint 중 어느 블록이 시간을 가장 많이 쓰는지로 판단한다. 자세한 진단 도구는 unit02를 참고한다.
