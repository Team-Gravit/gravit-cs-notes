## 렌더링 전략

화면 내용을 JavaScript로만 만들면, 사용자는 JS를 받아 실행할 때까지 흰 화면을 보고 검색 엔진은 빈 HTML을 먼저 받는다. 렌더링 전략은 **내용이 담긴 HTML을 어디서(브라우저·서버·빌드 도구), 언제 만들지** 정하는 방법이며 CSR·SSR·SSG·ISR로 나뉜다.

<br>

### 1. 렌더링 전략이란

브라우저는 결국 HTML을 받아 화면을 그린다(unit01 참고). 네 전략은 그 HTML을 만드는 때와 곳이 다르다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-web/unit05/html-timing.png" width="100%">

각 전략은 다른 방식의 약점을 줄이는 대신 새 비용을 낸다.

| **전략** | **얻는 것** | **남는 문제** |
| --- | --- | --- |
| **CSR** | 서버가 가볍고 화면 전환이 빠름 | 첫 화면이 늦고 SEO에 불리 |
| **SSR** | 첫 화면이 빠르고 SEO에 유리 | 요청마다 서버가 렌더링 |
| **SSG** | 미리 만들어 두어 응답이 빠름 | 내용이 바뀌면 다시 빌드 |
| **ISR** | 전체 빌드 없이 페이지별 갱신 | 잠시 옛 내용이 보임 |

> 💡 면접에서는 "CSR과 SSR의 차이"에서 시작해 "SSR은 항상 좋은가", "하이드레이션이 뭔가"로 이어진다. **HTML을 만드는 위치·시점**, **보이는 시점과 눌리는 시점의 차이**, **서버 비용** 세 축으로 답하면 된다.

<br>

### 2. CSR (Client-Side Rendering)

서버는 거의 빈 HTML과 JavaScript 번들만 보내고, 브라우저가 JS를 실행해 데이터를 받아 화면을 만든다.

```html
<!-- 서버가 보내는 HTML: 내용이 없음 -->
<body>
  <div id="root"></div>
  <script src="/static/bundle.js" defer></script>
</body>
```

- **장점**: 서버는 정적 파일만 서빙하므로 부하가 적고 CDN만으로 배포 가능. 한 번 로드된 뒤에는 페이지 전환이 빠름
- **단점**: 번들을 실행하기 전까지 **흰 화면**이고, 번들이 클수록 길어짐. 크롤러가 JS를 실행하지 않거나 늦게 실행하면 **SEO에 불리**
- **적합**: 관리자 도구·대시보드처럼 로그인 뒤에 쓰고 상호작용이 많은 앱

<br>

### 3. SSR (Server-Side Rendering)

CSR의 흰 화면과 SEO 문제를 풀기 위해, 요청이 올 때마다 서버가 데이터를 조회해 **완성된 HTML**을 보낸다.

```typescript
// 서버 의사 코드: 요청마다 데이터를 조회해 HTML 생성
async function handleRequest(req: Request): Promise<Response> {
  const product = await db.findProduct(req.params.id);
  const html = renderToString(<ProductPage product={product} />);
  return new Response(`<!doctype html>${html}`, {
    headers: { 'content-type': 'text/html; charset=utf-8' },
  });
}
```

아래 그림에서 CSR의 빨간 구간(안 보임)이 SSR에서는 어디로 옮겨 가는지 보자.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-web/unit05/csr-ssr-timeline.png" width="100%">

- **장점**: 첫 화면이 빠르고, 크롤러가 완성된 HTML을 바로 읽음. 요청 시점의 최신 데이터를 보여 줌
- **단점**: **서버 비용**이 늘고, 데이터 조회가 느리면 HTML 자체가 늦게 도착함
- **적합**: 상품 상세·뉴스처럼 SEO가 중요하고 데이터가 자주 바뀌는 페이지

> ⚠️ SSR로 HTML이 먼저 보여도 바로 클릭이 되는 것은 아니다. 이벤트 핸들러는 JS가 로드되고 **하이드레이션**(§5)이 끝나야 붙는다.

<br>

### 3-1. 성능 지표는 어떻게 달라지나

렌더링 방식을 바꾼 효과는 **TTFB**(첫 바이트 도착), **FCP**(첫 콘텐츠 표시), **LCP**(화면에서 가장 큰 콘텐츠 표시)를 함께 봐야 한다.

| **지표** | **CSR** | **SSR** |
| --- | --- | --- |
| **TTFB** | 짧음: 빈 정적 파일을 바로 응답 | 길어질 수 있음: 조회·렌더링 시간만큼 |
| **FCP** | 늦음: JS 실행 뒤에 그림 | 빠름: HTML만으로 그림 |
| **LCP** | 늦음: JS·API를 거쳐야 요소가 생김 | 대체로 빠름: 요소가 첫 HTML에 있음 |

SSR은 TTFB가 늘 수 있는 대신 FCP·LCP를 버는 거래다. FCP만 빨라지고 LCP가 그대로라면, 가장 큰 요소가 늦게 로드되는 이미지이거나 브라우저에서 데이터를 조회한 뒤에야 생기는 것이다(원인 진단과 실사용자 측정은 unit10 참고).

<br>

### 4. SSG와 ISR

### 4-1. SSG (Static Site Generation)

SSR은 같은 내용도 요청마다 다시 만든다. SSG는 **빌드 시점**에 HTML을 미리 만들어 CDN에 배포한다. 요청 때 렌더링할 일이 없어 CDN이 저장된 파일을 바로 응답한다.

- **장점**: TTFB가 짧고 요청마다 서버 연산을 하지 않음. CDN 캐시 적중률이 가장 높아 트래픽 폭증에 강함
- **단점**: 내용이 바뀌면 **재빌드·재배포**가 필요함. 페이지가 수만 개면 빌드 시간이 길어짐
- **적합**: 블로그, 문서 사이트, 랜딩 페이지처럼 변경이 드문 콘텐츠

<br>

### 4-2. ISR (Incremental Static Regeneration)

SSG의 재빌드 문제를 줄인 방식이다(Next.js에서 쓰는 이름). 정적 HTML을 응답하다가, 유효 시간이 지나면 **해당 페이지만 백그라운드에서 다시 생성**한다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-web/unit05/isr-revalidate.png" width="100%">

| **재검증 방식** | **언제 갱신하나** | **예** |
| --- | --- | --- |
| **시간 기반** | N초가 지난 뒤 요청이 오면 | 상품 목록을 60초마다 |
| **온디맨드** | 코드로 캐시를 무효화하면 | CMS 글 수정 시 웹훅 호출 |

커머스 카테고리, 블로그 목록처럼 가끔 갱신되는 페이지에 맞다. 시간 기반 방식은 HTTP 캐시의 **stale-while-revalidate**와 같은 원리다(unit09 참고).

> ⚠️ **만료 후 첫 요청자는 오래된 데이터를 본다**: 시간 기반 재검증은 옛 HTML을 먼저 응답하고 뒤에서 새로 만든다. 재고·가격처럼 오차를 허용할 수 없는 값은 브라우저에서 별도 API로 덧씌우거나 SSR을 쓴다.

<br>

### 5. 하이드레이션(Hydration)과 그 비용

서버가 만든 HTML에서는 링크 이동·폼 제출 같은 브라우저 기본 동작만 된다. 브라우저에서 JS가 실행되어 기존 DOM에 **이벤트 핸들러와 상태를 연결**하는 과정이 하이드레이션이다. 화면이 보인(FCP) 뒤 상호작용이 가능해지는 시점(TTI)까지가 §3 그림의 "보이지만 안 눌리는" 구간(Uncanny Valley)이다.

| **비용** | **이유** |
| --- | --- |
| **렌더링을 두 번 함** | 서버에서 그린 컴포넌트를 브라우저에서 다시 실행해 DOM과 맞춰 봄 |
| **JS가 줄지 않음** | 연결하려면 컴포넌트 코드가 브라우저에도 있어야 함 |
| **입력이 밀림** | 트리 전체를 한 번에 처리하면 긴 태스크가 됨 (unit03 참고) |

**하이드레이션 불일치(mismatch)** 는 서버 HTML과 브라우저의 첫 렌더 결과가 다른 것이다. React는 일부를 스스로 복구하지만 그만큼 느려지고, 최악의 경우 핸들러가 엉뚱한 요소에 붙으므로 버그로 보고 고쳐야 한다.

```typescript
// 불일치: 렌더링하는 곳의 시각에 따라 문구가 달라짐
function Greeting() {
  const hour = new Date().getHours();
  return <p>{hour < 12 ? '좋은 아침' : '좋은 오후'}</p>;
}

// 개선: 첫 렌더는 서버와 똑같이, 브라우저 값은 마운트 이후에
function Greeting() {
  const [hour, setHour] = useState<number | null>(null);
  useEffect(() => setHour(new Date().getHours()), []);
  if (hour === null) return <p>안녕하세요</p>;
  return <p>{hour < 12 ? '좋은 아침' : '좋은 오후'}</p>;
}
```

비용을 줄이는 방향은 **보내는 JS를 줄이거나, 작업을 나눠 처리하는 것**이다.

| **기법** | **아이디어** |
| --- | --- |
| **스트리밍 SSR** | HTML을 조각으로 보내, 느린 데이터를 기다리지 않고 먼저 표시 |
| **선택적·점진적 하이드레이션** | 뷰포트 안이나 상호작용이 필요한 부분부터 우선 하이드레이션 (React 18+는 `<Suspense>`로 나누고, 사용자가 누른 부분을 먼저 처리) |
| **아일랜드 아키텍처** | 상호작용이 필요한 "섬"에만 JS를 보내고 나머지는 정적 HTML |
| **서버 컴포넌트** | 서버에서만 실행되는 컴포넌트는 JS 번들에서 제외 |

<br>

### 6. SSR과 CSR 섞어 쓰기

### 6-1. 첫 화면은 SSR, 이후 이동은 CSR

Next.js 같은 SSR 프레임워크는 첫 접속에서만 HTML을 통째로 받도록 구성할 수 있다. 하이드레이션 후에는 **클라이언트 라우터**가 페이지 이동을 처리한다(예: Next.js `<Link>`).

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-web/unit05/client-navigation.png" width="100%">

- 첫 접속은 SSR의 장점(빠른 첫 화면, SEO)을 얻음
- 이후 이동은 문서를 새로 로드하지 않고, 이전 페이지와 공유하는 레이아웃(헤더·사이드바 등)과 그 안의 상태는 유지한 채 바뀌는 페이지 영역만 교체함

<br>

### 6-2. 서버에서 조회한 데이터 재사용

서버가 데이터로 HTML을 만들어도, 브라우저의 JS는 그 데이터를 모른다. 같은 API를 다시 부르지 않으려면 **데이터를 JSON으로 직렬화해 HTML에 함께 심고**, 브라우저는 이를 초기 상태로 쓴다.

```typescript
// 서버: 렌더링에 쓴 데이터를 HTML에 함께 넣음
const data = { name: product.name, price: product.price };
const html = renderToString(<ProductPage product={data} />);
const json = JSON.stringify(data).replace(/</g, '\\u003c');
const body = `<div id="root">${html}</div>
<script>window.__DATA__ = ${json}</script>`;

// 브라우저: API 호출 없이 같은 데이터로 하이드레이션
hydrateRoot(
  document.getElementById('root')!,
  <ProductPage product={window.__DATA__} />,
);
```

| **주의점** | **이유와 대응** |
| --- | --- |
| **XSS** | 데이터 속 `</script>`가 태그를 닫아 스크립트가 주입됨 → 코드처럼 `<`를 유니코드 이스케이프로 치환 |
| **민감 정보 노출** | 심은 데이터는 페이지 소스에서 누구나 읽음 → 화면에 필요한 필드만 넣음 |
| **크기 증가** | 같은 내용이 HTML과 JSON으로 두 번 전송됨 → 큰 데이터는 줄여서 넣음 |

<br>

### 7. SSR HTML을 CDN에 캐싱하기

SSR 결과를 CDN에 저장하면 서버 렌더링 횟수와 TTFB가 줄어든다. 단, 두 조건을 **모두** 만족해야 한다.

1. 같은 URL이면 **누구에게나 같은 응답**인가
2. 캐시 시간만큼 **옛 내용이 보여도 괜찮은가**

| **페이지** | **CDN 캐싱** | **이유** |
| --- | --- | --- |
| **상품 소개·뉴스** | 가능 | 모두에게 같고 잠깐의 지연을 허용 |
| **마이페이지·장바구니** | 불가 | 사용자마다 내용이 다름 |
| **실시간 재고·결제** | 불가 | 옛 값을 보이면 안 됨 |

저장 여부와 유효 시간은 응답의 `Cache-Control` 헤더로 지정한다(unit09 참고).

로그인한 사용자의 이름이 든 HTML을 공유 캐시에 저장하면, CDN은 URL이 같은 다음 사람에게 그대로 내준다. **개인정보 유출 사고**다. 대부분이 공통이고 일부만 개인화된 페이지는 둘을 나눈다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-web/unit05/cdn-personalized.png" width="100%">

공통 HTML에는 개인화 영역의 자리만 비워 두고, 브라우저가 캐싱하지 않는 API를 호출해 채운다.

<br>

### 8. 선택 기준

| **전략** | **TTFB** | **FCP** |
| --- | --- | --- |
| **CSR** | 짧음 | 늦음 |
| **SSR** | **길어질 수 있음** (요청마다 렌더링) | 빠름 |
| **SSG** | 짧음 | **가장 빠름** |
| **ISR** | 짧음 | **가장 빠름** |

| **전략** | **데이터 최신성** | **서버 비용** |
| --- | --- | --- |
| **CSR** | API 호출 시점 | 렌더링 비용 없음 |
| **SSR** | **요청 시점** | **높음** |
| **SSG** | 빌드 시점 | 요청마다 서버 연산 없음 |
| **ISR** | 갱신 주기만큼 지연 | 낮음 |

SEO는 CSR만 불리하다. 하이드레이션 비용은 서버나 빌드에서 HTML을 만드는 SSR·SSG·ISR에서, JS로 상호작용을 붙일 때 생긴다.

**판단 순서**

1. SEO나 링크 미리보기가 필요 없고 로그인 뒤 화면인가 → **CSR**
2. 사용자마다 다르거나 항상 최신이어야 하는가 → **SSR**
3. 가끔 바뀌고 약간의 지연을 허용하는가 → **ISR**
4. 거의 바뀌지 않고 페이지 수가 빌드할 만한가 → **SSG**

> 💡 실제 서비스는 페이지별로 **섞어 쓴다**. 예를 들어 랜딩은 SSG, 상품 상세는 ISR, 마이페이지는 CSR로 만든다.

<br>

### 9. 정리

- 렌더링 전략은 **HTML을 언제·어디서 만드는가**이며 첫 화면·SEO·서버 비용·최신성이 여기서 갈림
- SSR은 TTFB가 늘 수 있고 서버 비용이 드는 대신 FCP를 앞당김. LCP는 가장 큰 요소가 빨리 발견되고 로드되어야 함께 빨라짐
- HTML이 보여도 **하이드레이션** 전에는 눌리지 않으며, 이때의 긴 태스크는 INP에 영향을 줌 (unit10 참고)
- 공유 캐시에는 **누구에게나 같은 HTML**만 저장함
