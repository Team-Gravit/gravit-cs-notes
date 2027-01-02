## Reflow와 Repaint

옆에서 밀려 나오는 메뉴를 `left`로 움직이면 JavaScript가 바쁠 때 뚝뚝 끊기지만, `transform`으로 움직이면 부드럽게 이어질 수 있다. DOM이나 스타일이 바뀔 때 **렌더링 파이프라인(unit01)의 어느 단계가 다시 실행되는지**가 다르기 때문이다.

<br>

### 1. 변경이 파이프라인에 미치는 영향

브라우저는 변경이 생기면 필요한 단계만 다시 실행한다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-web/unit02/pipeline-rerun.png" width="100%">

| **용어** | **다시 하는 일** | **대표 속성** |
| --- | --- | --- |
| **Reflow** (Layout, Relayout) | 요소의 **위치·크기 계산**부터 | `width`, `margin`, `left` |
| **Repaint** (Redraw) | 위치는 그대로, **픽셀 그리기**부터 | `color`, `background-color` |
| **합성만** (Composite only) | 그려 둔 레이어를 **다시 겹치기** | `transform`, `opacity` |

60Hz 화면에서 한 프레임은 약 16.7ms다. 다시 실행하는 단계가 많아 이 시간을 넘기면 프레임이 누락되어 화면이 끊겨 보인다(프레임 처리 순서는 unit01 참고).

> 💡 Reflow로 모양이나 위치가 바뀐 영역은 다시 그려야 하므로 Repaint가 뒤따른다. 반대로 색만 바꾸는 Repaint는 Reflow를 일으키지 않는다.

<br>

### 2. Reflow를 유발하는 변경

| **분류** | **예** |
| --- | --- |
| **크기·여백** | `width`, `height`, `padding`, `margin`, `border-width` |
| **위치·배치** | `top`, `left`, `position`, `display`, `float`, flex·grid 속성 |
| **글자** | `font-size`, `font-family`, `line-height`, 텍스트 내용 |
| **DOM 구조** | 노드 추가·삭제·이동, `innerHTML` 교체 |
| **환경** | 창 크기 변경, 스크롤바 등장, 웹 폰트 로딩 완료 |

Reflow가 비싼 이유는 한 요소의 변화가 그 요소에서 끝나지 않기 때문이다. 자식·형제·조상의 크기와 위치까지 다시 계산해야 할 수 있다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-web/unit02/reflow-propagation.png" width="100%">

<br>

### 2-1. 강제 동기 레이아웃 — 읽기가 Reflow를 부를 때

브라우저는 스타일을 바꿔도 레이아웃을 바로 계산하지 않고, 변경을 모았다가 다음 렌더링 때 한 번에 처리한다. 그런데 그 전에 JavaScript가 위치·크기를 읽으면, 정확한 값을 돌려주려고 **그 자리에서 레이아웃을 실행**한다. 이것이 강제 동기 레이아웃이다.

- `offsetWidth`, `offsetHeight`, `clientHeight`, `scrollTop`
- `getBoundingClientRect()`
- `getComputedStyle()`로 `width`, `height`, `top`처럼 레이아웃에 좌우되는 값 읽기

```javascript
box.style.width = '200px';        // 변경 예약 (아직 계산 안 함)
const a = box.offsetHeight;       // 지금 레이아웃 강제 실행
const b = box.offsetHeight;       // 바뀐 게 없어 계산된 값 사용
```

> ⚠️ 비용은 읽기 자체가 아니라 **"바꾼 뒤에 읽기"**에서 생긴다. 마지막 계산 이후 바뀐 것이 없다면 반복해서 읽어도 레이아웃을 다시 하지 않는다.

<br>

### 3. Repaint만 유발하는 변경

위치와 크기는 그대로이고 **보이는 모습만** 바뀌면 레이아웃을 건너뛴다.

- 색·배경: `color`, `background-color`, `background-image`
- 테두리 장식: `border-color`, `border-radius`, `outline`
- 기타: `box-shadow`, `visibility`

```css
/* 배경만 바꿈 → Repaint */
.button:hover {
  background-color: #2563eb;
}

/* 크기가 바뀜 → 주변이 밀리므로 Reflow */
.button-bad:hover {
  padding: 12px 24px;
}
```

`border-style`은 주의한다. `solid`를 `dashed`로 바꾸면 모습만 달라지지만, `none`에서 `solid`로 바꾸면 테두리 두께가 0에서 새로 생겨 Reflow가 일어난다.

Repaint는 Reflow보다 싸지만, `box-shadow`·`filter`처럼 픽셀 연산이 무거운 속성을 넓은 영역에 쓰면 역시 프레임이 떨어질 수 있다.

<br>

### 4. transform·opacity가 합성만 일으키는 이유

요소가 **자체 합성 레이어**로 분리되어 있으면, 그 레이어는 이미 래스터화된 **비트맵(텍스처)**으로 GPU에 올라가 있다.

- `transform: translateX(100px)`: 비트맵을 **어디에 놓을지**만 바꾼다
- `opacity: 0.5`: 비트맵을 **얼마나 투명하게 겹칠지**만 바꾼다

비트맵 내용이 그대로이므로 레이아웃도 페인트도 필요 없다. **합성 스레드**가 GPU에 "이 텍스처를 저 좌표에, 이 투명도로" 그리라는 명령만 다시 내리면 끝난다.

그래서 CSS 전환으로 `transform`을 바꾸면 메인 스레드가 JavaScript를 실행 중이어도 화면이 움직인다. 반면 `left`는 매 프레임 메인 스레드에서 위치를 다시 계산해야 한다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-web/unit02/animation-threads.png" width="100%">

```css
/* 안티패턴: 프레임마다 Reflow + Repaint */
.slide-bad {
  position: relative;
  transition: left 300ms ease;
}
.slide-bad.open { left: 240px; }

/* 개선: 합성만 발생 */
.slide-good {
  transition: transform 300ms ease;
  will-change: transform;   /* 레이어를 미리 분리하라는 힌트 */
}
.slide-good.open { transform: translateX(240px); }
```

> 💡 `left` 대신 `transform`을 쓰는 이유는 "GPU를 써서"로 끝나지 않는다. **레이아웃과 페인트를 건너뛰고**, 합성이 **메인 스레드와 분리**되어 있기 때문이다.

> ⚠️ **레이어를 만드는 순간은 공짜가 아니다**: 요소를 새 합성 레이어로 올릴 때는 다시 그리기(Repaint)가 일어나 애니메이션 시작이 늦어질 수 있다. `will-change`는 이 준비를 미리 하라는 힌트이므로, 애니메이션이 시작되기 조금 전에 붙인다.

> ⚠️ JavaScript로 매 프레임 `transform`을 바꾸면 그 코드는 메인 스레드에서 실행되어, 긴 작업이 있으면 움직임도 멈춘다(`requestAnimationFrame`과 실행 순서는 unit03 참고).

<br>

### 5. 레이아웃 스래싱(Layout Thrashing)

반복문에서 **읽기와 쓰기를 번갈아** 하면 강제 동기 레이아웃이 반복된다. 이를 레이아웃 스래싱이라 한다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-web/unit02/layout-thrashing.png" width="100%">

```javascript
const items = [...document.querySelectorAll('.item')];

// 안티패턴: 요소가 100개면 레이아웃도 약 100번
items.forEach((el) => {
  const w = el.offsetWidth;          // 읽기 (직전 쓰기 반영)
  el.style.width = `${w + 10}px`;    // 쓰기
});

// 개선: 먼저 모두 읽고, 그다음 모두 쓰기
const widths = items.map((el) => el.offsetWidth);
items.forEach((el, i) => {
  el.style.width = `${widths[i] + 10}px`;
});
```

| **방법** | **줄어드는 비용** |
| --- | --- |
| 읽기와 쓰기 구간 분리, 쓰기는 `requestAnimationFrame`에서 | 강제 동기 레이아웃 |
| 여러 스타일은 **클래스 토글** 한 번으로 | 흩어진 쓰기 |
| 많은 노드는 `DocumentFragment`에 모아 한 번에 삽입 | 반복되는 DOM 삽입 |
| `display: none`으로 숨기고 대량 수정 후 다시 표시 | 수정 중간의 레이아웃 |

<br>

### 6. 영향 범위 제한 — contain

브라우저가 변경의 영향이 어디까지인지 좁히기 어려우면 넓게 다시 계산한다. CSS `contain`은 개발자가 "이 요소 안팎은 서로 독립적"이라고 **선언**하는 속성이다.

| **값** | **선언하는 내용** | **효과** |
| --- | --- | --- |
| `layout` | 내부 배치와 외부 배치가 서로 무관 | 내부 배치를 따로 계산 |
| `paint` | 자손이 요소 경계 밖에 보이지 않음 | 넘치면 잘림, 화면 밖이면 내부 페인트 생략 |
| `size` | 자식을 보지 않고 크기가 정해짐 | 크기를 직접 지정해야 함 |
| `strict` | `size layout paint style` 모두 | 가장 강한 격리 |

```css
/* 카드 내부 변경의 영향을 카드 안으로 좁힘 */
.feed-card {
  contain: layout paint;
}
```

`size`가 없으면 카드 크기는 여전히 내용에 따라 정해진다. 따라서 내용이 늘어 카드가 커지면 아래 카드들은 밀린다.

<br>

### 6-1. 긴 목록 — 화면 밖 요소의 비용

항목이 많은 목록은 화면 밖 요소의 레이아웃·페인트까지 처리하느라 초기 렌더링이 느려진다. `content-visibility: auto`는 화면 밖 요소의 레이아웃·페인트를 생략하게 해 이 비용을 줄인다.

```css
.feed-card {
  content-visibility: auto;
  contain-intrinsic-size: auto 320px;  /* 예상 높이 */
}
```

> ⚠️ `contain-intrinsic-size`가 없으면 아직 렌더링하지 않은 요소는 내용이 없는 것처럼 계산되어 높이가 0이 될 수 있다. 스크롤하면서 실제 높이가 생기면 스크롤바 크기가 바뀌어 튈 수 있다.

<br>

### 7. 측정과 진단

| **도구** (Chrome DevTools) | **확인할 것** |
| --- | --- |
| **Performance 패널** | 보라색 Layout·초록색 Paint 블록의 길이와 횟수, 강제 리플로우(Forced reflow) 경고 |
| **Rendering → Paint flashing** | 다시 그리는 영역이 초록색으로 깜빡임. 의도하지 않은 곳이면 페인트 범위를 줄임 |
| **Rendering → Layer borders** | 레이어 경계가 주황색·올리브색으로 표시됨 |
| **Layers 패널** | 레이어별 메모리와 분리 이유 |

레이어는 메모리를 쓰므로 `will-change`를 모든 요소에 붙이지 말고, 레이어가 지나치게 많지 않은지 확인한다.

<br>

### 8. 정리

| **바꾸는 것** | **다시 실행** | **줄이는 방법** |
| --- | --- | --- |
| **크기·위치** | 레이아웃 → 페인트 → 합성 | `transform`으로 대체 |
| **DOM 구조·텍스트** | 레이아웃 → 페인트 → 합성 | 모아서 한 번에 변경 |
| **색·그림자** | 페인트 → 합성 | 그리는 영역 최소화, 레이어 분리 |
| **transform·opacity** | 합성 (자체 레이어일 때) | 애니메이션에 우선 사용 |

면접에서는 **어느 단계부터 다시 실행되는가**를 기준으로 답한 뒤, 강제 동기 레이아웃(바꾼 뒤 읽기)과 그 해결(읽기·쓰기 분리)로 이어 가면 된다.
