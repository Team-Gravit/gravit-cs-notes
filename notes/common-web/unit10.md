## 웹 성능 지표와 측정

"빠르다"를 숫자로 정의하지 않으면 최적화의 효과를 증명할 수 없다. 사용자 체감을 대표하는 **Core Web Vitals(LCP·INP·CLS)**가 무엇을 재는지, 나쁠 때 어디를 고치는지, 그 값을 어떻게 **측정하고 지키는지**를 다룬다.

<br>

### 1. 왜 사용자 중심 지표인가

`load`나 `DOMContentLoaded` 시각은 **사용자가 실제로 보고 느낀 것**을 반영하지 못한다. 서버 응답이 빨라도 흰 화면이 오래 보일 수 있고, 로드가 끝나도 클릭에 반응이 없을 수 있다. 그래서 사용자의 질문마다 지표를 둔다.

| **지표** | **사용자의 질문** | **측정 대상** |
| --- | --- | --- |
| **TTFB** (Time to First Byte) | 서버가 답했나? | 첫 응답 바이트가 도착한 시각 |
| **FCP** (First Contentful Paint) | 뭔가 뜨고 있나? | 첫 텍스트·이미지가 그려진 시각 |
| **LCP** (Largest Contentful Paint) | 핵심 내용이 보이나? | 뷰포트에서 가장 큰 콘텐츠가 그려진 시각 |
| **INP** (Interaction to Next Paint) | 눌렀는데 반응하나? | 상호작용부터 다음 화면 갱신까지의 지연 |
| **CLS** (Cumulative Layout Shift) | 화면이 갑자기 튀지 않나? | 예상치 못한 레이아웃 이동의 누적 점수 |

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-web/unit10/load-timeline.png" width="100%">

이 중 **LCP(로딩)·INP(반응성)·CLS(시각적 안정성)**가 Google이 검색 순위 신호로 쓰는 Core Web Vitals다.

| **지표** | **좋음** | **나쁨** |
| --- | --- | --- |
| **LCP** | **2.5초 이하** | 4.0초 초과 |
| **INP** | **200ms 이하** | 500ms 초과 |
| **CLS** | **0.1 이하** | 0.25 초과 |

두 기준 사이는 "개선 필요"다. 판정에는 실제 방문 값의 **75번째 백분위수(p75)**를 쓴다(6절).

> 💡 INP는 2024년 3월에 FID(First Input Delay)를 대체했다. FID는 **첫 입력의 지연**만 봤지만, INP는 페이지에 머무는 동안의 상호작용이 **화면에 반영될 때까지**를 본다.

<br>

### 2. LCP — 핵심 콘텐츠 표시 시점

뷰포트 안에서 **가장 큰 이미지 또는 텍스트 블록**이 그려진 시각이다.

- 후보: `<img>`, SVG 안의 `<image>`, `<video>`(포스터 또는 첫 프레임), `url()` 배경 이미지를 가진 요소, 텍스트를 담은 블록 요소
- 로드 중 더 큰 요소가 그려지면 후보가 바뀐다
- 사용자가 **탭·스크롤·키 입력**을 하면 갱신을 멈춘다. 상호작용이 화면에 보이는 내용을 바꾸기 때문이다

LCP가 나쁘면 네 구간 중 어디가 긴지부터 나눠 본다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-web/unit10/lcp-parts.png" width="100%">

| **긴 구간** | **흔한 원인** | **해결** |
| --- | --- | --- |
| **TTFB** | 느린 서버 처리, 먼 서버 | CDN·캐시 (unit09) |
| **로드 지연** | 이미지가 CSS 배경이거나 `loading="lazy"`라 늦게 요청됨 | `preload`, `fetchpriority="high"`, lazy 제거 (unit04) |
| **로드 시간** | 큰 이미지 파일, 느린 네트워크 | 압축, 화면 크기에 맞는 이미지 |
| **렌더 지연** | 렌더링 차단 CSS, 긴 JS 태스크 | CSS 분리 (unit04), 하이드레이션 부담 줄이기 (unit05) |

<br>

### 3. INP — 상호작용 반응성

페이지에서 발생한 **클릭·탭·키 입력**의 지연을 관찰해 **가장 느린 값**을 보고한다. 상호작용이 많으면 우연한 튐을 거르려고 50번마다 가장 느린 것 하나를 제외한다. 스크롤·호버·확대는 세지 않는다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-web/unit10/inp-parts.png" width="100%">

| **긴 구간** | **흔한 원인** | **해결** |
| --- | --- | --- |
| **입력 지연** | 하이드레이션 같은 긴 태스크가 메인 스레드를 점유 (unit03) | **긴 태스크 분할** |
| **처리 시간** | 핸들러 안의 큰 계산·동기 상태 갱신 | **핸들러 경량화** |
| **표시 지연** | 큰 DOM 변경으로 스타일 계산·레이아웃·페인트가 무거움 (unit02) | **DOM 갱신 최소화** |

처리 시간과 표시 지연이 긴 예를 보자. 필터링과 렌더링에 400ms가 걸린다고 가정한다.

```javascript
// 안티패턴: 계산과 DOM 갱신이 끝나야 화면이 바뀜
button.addEventListener('click', () => {
  renderAll(expensiveFilter(bigList));
});

// 개선: 피드백을 먼저 그리고, 무거운 작업은 그 뒤의 태스크로
button.addEventListener('click', () => {
  button.disabled = true;           // 가벼운 변경만 즉시
  requestAnimationFrame(() => {     // 다음 렌더링 직전
    setTimeout(() => {              // 렌더링 뒤의 새 태스크 (unit03)
      renderAll(expensiveFilter(bigList));
      button.disabled = false;
    }, 0);
  });
});
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-web/unit10/inp-yield.png" width="100%">

이 클릭의 지연은 줄었지만 400ms 작업 자체는 그대로다. 그동안 들어온 다음 입력은 입력 지연이 길어진다. 작업을 더 잘게 쪼개거나 메인 스레드 밖으로 보내야 한다(unit03 참고).

> ⚠️ INP는 초기 로드 이후에도 계속 측정된다. 로드가 빨라도, 무한 스크롤로 DOM이 크게 불어난 뒤의 클릭이나 거대한 목록을 다시 그리는 탭 전환이 INP를 망칠 수 있다.

<br>

### 4. Long Task와 TBT

**Long Task**는 메인 스레드를 **50ms 넘게** 점유하는 태스크다. 브라우저는 실행 중인 태스크가 끝나야 입력을 처리하므로, 태스크가 길수록 입력이 오래 기다린다.

기준이 50ms인 이유는 입력에 **100ms 안에** 눈에 보이는 반응을 주기 위해서다. 앞선 태스크를 기다리는 데 최대 50ms를 써도, 입력을 처리할 50ms가 남는다.

**TBT(Total Blocking Time)**는 FCP 이후의 Long Task에서 **50ms를 초과한 부분**을 모두 더한 값이다(Lighthouse는 기본적으로 TTI까지 측정한다). TTI(Time to Interactive)는 페이지가 입력에 안정적으로 반응할 수 있게 된 시점이다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-web/unit10/tbt-blocking.png" width="100%">

같은 230ms라도 한 덩어리면 차단 시간이 180ms이고, 50ms 이하로 잘게 나누면 0이다. TBT는 사용자 입력 없이도 잴 수 있어 Lab에서 **INP의 대리 지표**로 쓴다. 다만 실제 상호작용을 잰 값은 아니어서 INP를 대신하지는 못한다. 모바일 기준 200ms 미만이 목표다.

무거운 JavaScript는 당장 필요 없으면 코드 스플리팅으로 나중에 로드한다(fe-nextjs unit09 참고). 지금 해야 하는 작업이라면 DOM을 다룰 때는 잘게 쪼개고, 순수 계산이면 Web Worker로 옮긴다(unit03 참고).

<br>

### 5. CLS — 시각적 안정성

사용자가 예상하지 못한 채 **이미 보이던 요소가 움직인 정도**를 단위 없는 점수로 매긴다.

`이동 점수 = 영향 비율 × 이동 거리 비율`

- **영향 비율**: 움직인 요소가 이동 전후에 차지한 영역(합친 것) ÷ 뷰포트
- **이동 거리 비율**: 움직인 거리 ÷ 뷰포트의 가로·세로 중 큰 쪽 (아래 세로 화면에서는 높이)

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-web/unit10/cls-shift.png" width="100%">

광고 하나로 0.24가 되어 "좋음" 기준 0.1을 크게 넘는다. 이동이 여러 번이면 **세션 윈도우**(이동 간격 1초 이내, 최대 5초)로 묶고, 합이 가장 큰 윈도우의 값이 CLS다. 클릭·키 입력 후 500ms 이내의 이동은 사용자가 예상한 변화로 보고 제외한다.

| **원인** | **해결** | **이동이 사라지는 이유** |
| --- | --- | --- |
| **크기 없는 이미지·광고·임베드** | `width`/`height` 또는 `aspect-ratio` | 내용이 오기 전에 자리를 잡아 둠 |
| **웹 폰트로 교체되며 글자 크기 변화** | `font-display: optional` | 첫 레이아웃 때까지 준비된 경우에만 웹 폰트를 써서 다시 배치하지 않음 |
| **위와 같음 (웹 폰트를 꼭 써야 할 때)** | `size-adjust`, 폰트 `preload` (unit04) | 대체 폰트와의 크기 차이를 줄이고, 폰트를 일찍 받음 |
| **뒤늦게 위에 끼어드는 배너** | 공간 예약 또는 오버레이 | 아래 요소의 위치가 그대로임 |
| **`content-visibility: auto`의 높이 미지정** | `contain-intrinsic-size` (unit02) | 그리기 전에도 예상 높이를 차지함 |
| **`top`·`height` 애니메이션** | `transform` 애니메이션 | 레이아웃 위치는 그대로 두고 보이는 모습만 옮김 (unit02) |

```html
<!-- 안티패턴: 높이를 몰라 0이었다가, 이미지가 오면 아래 글이 밀림 -->
<img src="/banner.jpg" alt="행사 안내" style="width: 100%">

<!-- 개선: width·height로 종횡비를 알려 주면 받기 전에 자리를 확보 -->
<img src="/banner.jpg" alt="행사 안내" width="1600" height="900"
     style="width: 100%; height: auto">
```

<br>

### 6. 실사용자 측정(RUM)과 합성 측정(Lab)

| **항목** | **RUM (Field)** | **Lab (Synthetic)** |
| --- | --- | --- |
| **데이터** | 실제 사용자의 브라우저 | 정해 둔 환경에서 실행 |
| **도구** | CrUX(Chrome 사용자 경험 리포트), `web-vitals`, 자체 RUM | Lighthouse, WebPageTest, DevTools |
| **측정 지표** | LCP·CLS, 실제 상호작용의 INP | LCP·CLS·TBT·FCP |
| **강점** | 기기·네트워크·행동의 실제 분포 | 재현 가능, 배포 전 검증, 상세한 진단 |
| **약점** | 노이즈가 많고, 원인 파악이 어렵고, 트래픽이 필요 | 가정한 환경과 조작한 동작만 반영 |

- **RUM의 원인 파악이 어려운 이유**: 방문마다 기기·네트워크·행동이 달라 값이 들쭉날쭉하고, 느렸던 그 순간을 재현할 수 없다. 그래서 원인을 좁힐 정보를 함께 기록한다(7절)
- **Lab의 INP**: 일부 도구는 직접 조작하면 INP를 잴 수 있지만, 내가 해 본 상호작용만 반영한다. 페이지 로드만 관찰하는 실행에서는 나오지 않는다

**왜 p75인가**: 대다수 방문이 목표를 달성했는지 보면서도 극단값에 흔들리지 않아야 한다. 평균은 느린 방문이 가려지고, p95는 100건 중 이상값 5건만으로 값이 틀어진다. p75는 방문 4건 중 3건이 기준 안에 든다는 뜻이고, 이상값이 25건은 되어야 크게 흔들린다.

> 💡 "Lighthouse 점수는 좋은데 검색 콘솔에는 나쁨"인 이유가 이 차이다. Lighthouse는 **정해 둔 실행 환경에서 측정한 Lab 결과**이고, 검색 콘솔은 저사양 모바일까지 섞인 **실사용자 p75**(CrUX)다. 판정은 실사용자 값으로 하고, Lab은 원인을 찾는 데 쓴다.

**Lighthouse 점수가 매번 다른 이유**

| **흔들리는 원인** | **고정하는 방법** |
| --- | --- |
| **광고·A/B 테스트·서드파티로 페이지 내용이 바뀜** | 서드파티 영향을 줄이고 고정된 데이터로 테스트 |
| **네트워크·서버 응답 시간 변동** | localhost나 같은 네트워크의 서버를 대상으로 측정 |
| **확장 프로그램·다른 앱이 CPU를 나눠 씀** | 확장 없는 전용 환경, 동시에 여러 개 실행하지 않기 |
| **장비 성능과 브라우저 실행 시간의 편차** | 같은 사양의 장비에서 여러 번 실행해 **중앙값** 비교 |

Lighthouse 문서에 따르면 5회 실행의 중앙값은 1회 실행보다 두 배 안정적이다.

<br>

### 7. 실사용자 데이터 수집

**언제 보내나**: 로드 직후에 보내면 아직 값이 확정되지 않았다. CLS는 이후의 이동이 계속 쌓이고, INP는 더 느린 상호작용이 나중에 나올 수 있다. 그래서 **페이지가 숨겨질 때**(`visibilitychange`의 `hidden`) 보낸다.

- `unload`·`beforeunload`는 쓰지 않는다. 모바일에서는 앱을 전환한 뒤 이 이벤트 없이 페이지가 종료될 수 있다
- 전송은 `navigator.sendBeacon`으로 한다. 페이지가 닫히는 중에도 응답을 기다리지 않고 요청을 넘긴다

라이브러리 없이 CLS를 잰다면 다음과 같다.

```javascript
let cls = 0, sum = 0, first = 0, last = 0;

new PerformanceObserver((list) => {
  for (const e of list.getEntries()) {
    if (e.hadRecentInput) continue;     // 입력 직후의 이동은 제외
    if (!sum || e.startTime - last >= 1000 || e.startTime - first >= 5000) {
      sum = 0;                          // 새 세션 윈도우
      first = e.startTime;
    }
    sum += e.value;
    last = e.startTime;
    cls = Math.max(cls, sum);           // 가장 큰 윈도우가 CLS
  }
}).observe({ type: 'layout-shift', buffered: true });

document.addEventListener('visibilitychange', () => {
  if (document.visibilityState === 'hidden') {
    navigator.sendBeacon('/rum', JSON.stringify({ name: 'CLS', value: cls }));
  }
});
```

실무에서는 이런 규칙을 구현해 둔 `web-vitals` 라이브러리를 쓴다. `web-vitals/attribution` 빌드는 값뿐 아니라 **원인 정보**(LCP 요소, INP 상호작용 대상, CLS에서 움직인 요소)까지 준다. 전부 수집하기 부담스러우면 샘플링하되, 한 사용자의 흐름이 끊기지 않도록 페이지 뷰가 아니라 세션이나 사용자 단위로 정한다.

**함께 남길 정보**: 숫자만 있으면 "나쁘다"는 것밖에 모른다.

| **남길 것** | **좁힐 수 있는 원인** |
| --- | --- |
| **페이지 경로, 배포 버전** | 어느 페이지가, 어느 배포부터 나빠졌나 |
| **기기·네트워크 종류** | 특정 환경에서만 나쁜가 |
| **LCP 요소와 4구간 시간** | 무엇이 어느 구간에서 늦었나 |
| **INP의 상호작용 대상과 3구간 시간** | 어떤 버튼의 어느 구간이 느린가 |
| **CLS에서 가장 크게 움직인 요소** | 무엇이 화면을 밀었나 |

<br>

### 8. 측정 → 진단 → 개선, 그리고 유지

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-web/unit10/measure-loop.png" width="100%">

②에서는 LCP는 4구간, INP는 Long Task와 핸들러, CLS는 움직인 요소를 확인한다. ④는 실사용자 데이터가 쌓여야 하므로 결과를 확인하기까지 수일~수주가 걸린다.

**성능 예산(Performance Budget)**은 고친 성능이 다음 배포에서 다시 나빠지지 않도록 **넘으면 안 되는 상한**을 정해 CI에서 검사하는 것이다. CI는 Lab 환경이므로 INP 대신 TBT를 쓴다. Lighthouse CI 설정(`lighthouserc.json`) 예시는 다음과 같다.

```json
{
  "ci": {
    "collect": { "url": ["http://localhost:3000/"], "numberOfRuns": 5 },
    "assert": {
      "assertions": {
        "largest-contentful-paint":
          ["error", { "maxNumericValue": 2500, "aggregationMethod": "median" }],
        "cumulative-layout-shift":
          ["error", { "maxNumericValue": 0.1, "aggregationMethod": "median" }],
        "total-blocking-time":
          ["error", { "maxNumericValue": 200, "aggregationMethod": "median" }],
        "resource-summary:script:size":
          ["warn", { "maxNumericValue": 300000 }]
      }
    }
  }
}
```

`error`는 기준을 넘으면 CI를 실패시키고, `warn`은 경고만 남긴다. JS 크기(바이트)의 상한은 서비스의 현재 값을 보고 정한다. 크기는 시간 지표보다 실행 환경에 덜 흔들려, 번들이 커진 배포를 바로 잡아낸다.

<br>

### 9. 정리

| **질문** | **핵심 답변** |
| --- | --- |
| **Core Web Vitals란** | LCP(로딩)·INP(반응성)·CLS(안정성). 실사용자 p75로 판정 |
| **LCP가 느릴 때** | TTFB → 로드 지연 → 로드 시간 → 렌더 지연 중 긴 구간을 찾음 |
| **INP가 나쁠 때** | 구간을 나눠 보고 긴 태스크 분할, 핸들러 경량화, DOM 갱신 최소화 |
| **CLS를 줄이려면** | 늦게 오는 콘텐츠의 자리를 미리 확보하고, 움직임은 `transform`으로 |
| **RUM과 Lab** | RUM으로 문제를 찾고 검증, Lab으로 원인을 진단하고 회귀를 막음 |
