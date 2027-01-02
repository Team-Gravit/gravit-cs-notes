## 리소스 로딩과 파서 차단

서버가 HTML을 바로 보냈는데도 화면이 한참 하얄 수 있다. 브라우저가 `<head>`의 CSS와 스크립트를 기다리느라 **HTML 파싱이나 첫 화면 그리기를 멈추기** 때문이다. 이 유닛은 무엇이 왜 멈추게 하고, 어떻게 덜 기다리게 하는지를 다룬다.

<br>

### 1. 파서 차단과 렌더링 차단

브라우저는 HTML을 위에서 아래로 파싱해 DOM을 만들고 화면을 그린다(unit01 참고). 리소스마다 막는 대상이 다르다.

| **리소스** | **막는 것** | **이유** |
| --- | --- | --- |
| **동기 `<script>`** | **파싱**과 그 뒤의 렌더링 | 스크립트가 `document.write`로 문서를 바꿀 수 있음 |
| **`<link rel="stylesheet">`** | **렌더링** (파싱은 계속) | CSSOM이 있어야 렌더 트리를 만들 수 있음 |
| **CSS 뒤의 동기 `<script>`** | CSS가 올 때까지 **실행과 파싱** | 스크립트가 `getComputedStyle`로 스타일을 읽을 수 있음 |
| **이미지** | 파싱도 첫 페인트도 막지 않음 | 자리만 나중에 채움. 크기를 모르면 레이아웃이 밀림 (6절) |
| **웹 폰트** | 파싱도 첫 페인트도 막지 않음 | 화면은 먼저 그림. 해당 글자만 잠시 안 보이거나 바뀜 (5절) |

세 번째 경우를 시간으로 따라가 보자. CSS는 600ms, JS는 300ms 만에 내려받고, JS 실행에 200ms가 걸린다고 가정한다.

```html
<head>
  <link rel="stylesheet" href="app.css">
  <script src="app.js"></script>
</head>
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-web/unit04/css-blocks-script.png" width="100%">

> ⚠️ "CSS는 렌더링만 막고 파싱은 막지 않는다"는 절반만 맞다. 뒤에 **동기 스크립트**가 있으면 스크립트가 CSS를 기다리고, 파서는 스크립트를 기다린다. CSS가 파서까지 **간접적으로 차단**한다.

<br>

### 2. 스크립트 로딩 방식 — 동기 · async · defer

### 2-1. 세 방식의 차이

| **속성** | **실행 시점과 순서** | **적합한 용도** |
| --- | --- | --- |
| **(없음)** | 받는 즉시, **문서 순서** | 폴리필처럼 반드시 먼저 실행할 코드 |
| **async** | 받는 즉시, **도착 순서**(보장 없음) | 애널리틱스·광고처럼 독립적인 스크립트 |
| **defer** | 파싱 완료 후 `DOMContentLoaded` 직전, **문서 순서** | DOM이나 다른 스크립트에 의존하는 앱 코드 |

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-web/unit04/script-loading.png" width="100%">

실행 시점이 다르면 **그때까지 만들어진 DOM**이 다르다. 동기와 async는 실행 순간까지 파싱된 부분만, defer는 전체 DOM에 접근할 수 있다.

```html
<head>
  <script src="app.js"></script>
</head>
<body>
  <button id="buy">구매</button>
</body>
```

```javascript
// app.js
console.log(document.querySelector('#buy'));
// 동기: null  → 버튼을 파싱하기 전에 실행됨
// defer: <button id="buy">  → 파싱이 끝난 뒤 실행됨
```

순서가 보장되지 않으면 의존 관계가 깨진다. 아래에서 작은 `app.js`가 큰 `vendor.js`보다 먼저 도착하면, `vendor.js`가 정의할 함수를 아직 찾지 못한다.

```html
<!-- 안티패턴: app.js가 먼저 도착하면 ReferenceError -->
<script src="vendor.js" async></script>
<script src="app.js" async></script>

<!-- 개선: 병렬로 받되 vendor.js → app.js 순서로 실행 -->
<script src="vendor.js" defer></script>
<script src="app.js" defer></script>
```

<br>

### 2-2. 함정과 예외

| **경우** | **동작** |
| --- | --- |
| **인라인 일반 스크립트** | `defer`·`async`를 붙여도 무시됨 |
| **`type="module"`** | 기본이 defer처럼 동작 |
| **모듈 + `async`** | 의존 모듈과 함께 파싱과 병렬로 받고, 준비되는 즉시 실행 |
| **`async`와 `DOMContentLoaded`** | 어느 쪽이 먼저일지는 다운로드 속도에 달림 |

> 💡 동기 스크립트를 `<body>` 맨 끝에 두면 위쪽 DOM은 이미 만들어져 있어, 실행 시점은 `defer`와 비슷하다. 하지만 `<head>`의 `defer`보다 **다운로드를 늦게 시작**한다. `defer`는 바로 발견되지만, body 끝 스크립트는 문서를 거기까지 읽어야 발견되기 때문이다. 프리로드 스캐너(3절)는 메인 파서보다 먼저 찾아 이 차이를 줄여 준다.

<br>

### 2-3. JavaScript로 삽입한 스크립트

`createElement`로 만들어 DOM에 넣은 스크립트는 HTML에 적은 태그와 달리 **`async`가 기본값**이다. 파서를 막지 않고 도착하는 대로 실행되므로, 먼저 넣었다고 먼저 실행되지 않는다.

```javascript
for (const src of ['vendor.js', 'app.js']) {
  const script = document.createElement('script');
  script.src = src;
  script.async = false; // 삽입한 순서대로 실행
  document.head.append(script);
}
```

| **순서를 지키는 방법** | **다운로드** | **쓰는 상황** |
| --- | --- | --- |
| **`async = false`** | 병렬 | 실행 순서만 맞추면 될 때 |
| **`onload`에서 다음 것 삽입** | 하나씩 차례로 | 앞의 결과를 보고 다음 로딩을 정할 때 |

<br>

### 3. 프리로드 스캐너(Preload Scanner)

파서가 동기 스크립트에서 멈추면 그 뒤의 리소스는 발견도 못 할 것 같지만, **프리로드 스캐너**라는 보조 파서가 HTML을 앞서 훑어 `src`·`href`에 적힌 리소스를 먼저 받기 시작한다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-web/unit04/preload-scanner.png" width="100%">

스캐너는 **HTML 마크업만** 읽는다. 다른 것을 실행하거나 해석해야 드러나는 리소스는 늦게 발견된다.

| **늦게 발견되는 리소스** | **언제 알게 되나** |
| --- | --- |
| **JS로 삽입하는 스크립트·이미지** | 그 JS가 실행된 뒤 |
| **`import()`로 불러오는 모듈** | 번들 안의 해당 코드가 실행된 뒤 |
| **CSS의 `@import`, `background-image`** | CSS를 받아 파싱한 뒤 |
| **`@font-face` 웹 폰트** | 그 폰트를 쓰는 텍스트가 렌더 트리에 잡힌 뒤 |

이런 리소스는 "HTML → CSS → 폰트"처럼 **요청이 줄줄이 이어져** 늦어진다.

<br>

### 4. 리소스 힌트 — preload · preconnect · prefetch

늦게 발견될 리소스나 곧 필요한 연결을 **HTML에서 미리 알려 주는** 방법이다.

| **힌트** | **하는 일** | **사용 예** |
| --- | --- | --- |
| **preload** | **지금 페이지**에 곧 필요한 파일을 높은 우선순위로 받음 | 웹 폰트, LCP 이미지, CSS 배경 이미지 |
| **modulepreload** | ES 모듈을 높은 우선순위로 받아 컴파일까지 해 둠 (의존 모듈을 함께 받을지는 브라우저마다 다름) | 앱 진입 모듈 |
| **preconnect** | DNS 조회 + TCP + TLS 연결까지 미리 함 | 곧 요청할 API 서버, CDN, 폰트 호스트 |
| **dns-prefetch** | DNS 조회만 미리 함 | 연결할지 불확실한 서드파티 |
| **prefetch** | **다음 페이지**용 파일을 유휴 시간에 낮은 우선순위로 받음 | 다음 단계 화면의 번들 |

```html
<link rel="preload" href="/fonts/main.woff2"
      as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/img/hero-bg.webp"
      as="image" fetchpriority="high">
<link rel="preconnect" href="https://api.example.com">
<link rel="prefetch" href="/js/checkout.js">
```

`preload`는 미리 받은 것을 **실제 요청이 재사용해야** 이득이다.

| **실수** | **왜 문제인가** |
| --- | --- |
| **`as` 누락·오타** | 파일 종류를 몰라 우선순위를 못 정하고, 같은 파일을 두 번 받을 수 있음 |
| **폰트에 `crossorigin` 누락** | 폰트는 같은 출처여도 익명 CORS 모드로 요청함. 모드가 다른 preload 결과는 재사용되지 않아 두 번 받음 |
| **너무 많이 preload** | 정말 급한 리소스와 대역폭을 나눠 써서 오히려 느려짐 |

> 💡 Chrome은 preload한 리소스가 `load` 이벤트 후 몇 초 안에 쓰이지 않으면 콘솔에 경고를 띄운다. 불필요한 preload를 찾는 단서가 된다.

<br>

### 5. 웹 폰트 — FOIT와 FOUT

웹 폰트가 아직 없을 때 브라우저가 할 수 있는 선택은 두 가지다.

- **FOIT**(Flash of Invisible Text): 글자를 숨기고 기다림. 모양이 바뀌지 않지만 **내용을 읽을 수 없음**
- **FOUT**(Flash of Unstyled Text): 대체 폰트로 먼저 보여 줌. 바로 읽지만 **교체 순간 글자 폭이 달라져** 화면이 밀릴 수 있음

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-web/unit04/font-display.png" width="100%">

CSS의 `font-display`로 얼마나 숨기고, 언제까지 교체를 허용할지 정한다.

| **값** | **숨김 → 교체 허용 기간** | **어울리는 곳** |
| --- | --- | --- |
| **block** | 짧게 숨김 → 언제든 교체 | 대체 폰트로는 깨지는 아이콘 폰트 |
| **swap** | 거의 안 숨김 → 언제든 교체 | 브랜드 폰트를 꼭 적용할 제목 |
| **fallback** | 거의 안 숨김 → 잠깐만 교체 | 읽는 중에 바뀌면 거슬리는 본문 |
| **optional** | 거의 안 숨김 → 교체 안 함 | 화면 밀림 방지가 더 중요할 때 |

```css
@font-face {
  font-family: "Main";
  src: url("/fonts/main.woff2") format("woff2");
  font-display: swap;
}
```

<br>

### 6. 이미지·CSS 로딩 최적화

**이미지**는 파싱을 막지 않지만, 크기를 지정하지 않으면 도착하면서 아래 내용을 밀어낸다. `width`·`height`로 자리를 미리 잡아 막는다(unit10의 CLS 참고). 로딩 시점과 우선순위는 속성으로 조절한다.

| **속성** | **효과** | **대상** |
| --- | --- | --- |
| **`loading="lazy"`** | 뷰포트 근처에 올 때까지 요청을 미룸 | 첫 화면 **아래**의 이미지 |
| **`fetchpriority="high"`** | 다운로드 우선순위를 올림 | 첫 화면의 핵심 이미지 |
| **`srcset`·`sizes`** | 화면 크기에 맞는 파일만 받아 전송량을 줄임 | 기기별 크기 차이가 큰 이미지 |
| **`decoding="async"`** | 디코딩을 기다리지 않고 다른 내용을 먼저 표시해도 된다는 힌트 | 디코딩이 오래 걸리는 이미지 |

> ⚠️ **모든 이미지에 lazy를 붙이지 않는다**: 첫 화면의 가장 큰 이미지(LCP 이미지)까지 미뤄진다. 바로 받을 수 있었던 파일을 브라우저가 위치를 확인한 뒤에야 요청하므로 화면이 늦게 완성된다.

**CSS**는 첫 페인트 전에 기다려야 하는 양을 줄인다.

- **Critical CSS 인라인**: 첫 화면에 필요한 CSS만 `<style>`에 넣는다. HTML과 함께 도착하므로 CSS 파일 요청의 왕복을 기다리지 않고 그릴 수 있다. 나머지 CSS는 나중에 불러온다
- **`media` 분리**: 현재 조건에 맞지 않는 스타일시트는 받기는 하지만 렌더링을 차단하지 않는다

```html
<link rel="stylesheet" href="print.css" media="print">
<link rel="stylesheet" href="wide.css" media="(min-width: 1024px)">
```

<br>

### 7. 로딩 이벤트 — DOMContentLoaded vs load

| **이벤트** | **발생 시점** | **적합한 작업** |
| --- | --- | --- |
| **DOMContentLoaded** | HTML 파싱 + defer 스크립트 실행 완료 (이미지는 아직일 수 있음) | DOM 조작, 이벤트 연결 |
| **load** | 이미지·CSS·iframe 등 서브리소스까지 완료 (defer·async도 실행된 뒤) | 이미지 크기 측정, 급하지 않은 초기화 |

defer 스크립트는 `DOMContentLoaded` **전에** 실행되므로, 그 안에서 등록한 리스너는 정상 호출된다. 반면 `async`나 동적 삽입 스크립트는 이벤트가 **이미 지나간 뒤** 실행될 수 있어, 그때 등록한 리스너는 불리지 않는다.

```javascript
function init() { /* DOM 초기화 */ }

if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', init);
} else {
  init(); // 파싱이 이미 끝났으므로 바로 실행
}
```

<br>

### 8. 정리

| **증상** | **원인** | **해결** |
| --- | --- | --- |
| **첫 화면이 늦게 뜸** | head의 동기 스크립트, 큰 CSS | `defer`, Critical CSS, `media` 분리 |
| **스크립트 오류가 가끔 남** | `async`·동적 삽입의 실행 순서 | `defer`, `async = false` |
| **폰트·배경 이미지가 늦음** | CSS를 파싱한 뒤에야 발견 | `preload` |
| **외부 API 첫 호출이 느림** | DNS·TCP·TLS 연결 시간 | `preconnect` |
| **글자가 한동안 안 보임** | 웹 폰트 대기 (FOIT) | `font-display: swap` 등 |
| **핵심 이미지가 늦음 (unit10의 LCP)** | `loading="lazy"` 오용, 낮은 우선순위 | lazy 제거, `fetchpriority="high"`, `preload` |
