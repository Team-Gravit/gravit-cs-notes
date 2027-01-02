## HTTP 캐싱

HTTP 캐싱은 **브라우저·CDN이 응답을 저장해 두었다가 재사용하는 규칙**이다(표준: RFC 9111). `Cache-Control`로 얼마나 오래 쓸지 정하고, `ETag`·`Last-Modified`로 아직 써도 되는지 확인한다.

<br>

### 1. 캐시가 위치하는 곳과 판정 흐름

| **캐시 위치** | **공유 범위** | **제어 방법** |
| --- | --- | --- |
| **브라우저 캐시** (메모리·디스크) | 사용자 한 명 (**private**) | `Cache-Control: max-age`, `private` |
| **CDN·프록시 캐시** | 여러 사용자 (**shared**) | `Cache-Control: s-maxage`, `public` |
| **서비스 워커 Cache API** | 사용자 한 명 | JS 코드로 직접 제어 (HTTP 헤더와 별개) |

저장한 응답은 **신선(fresh)** 하거나 **오래된(stale)** 상태다. 요청이 생기면 다음 순서로 판정한다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-web/unit09/cache-decision.png" width="100%">

④에서 보낼 `ETag`나 `Last-Modified`가 저장본에 없으면 조건 없이 다시 요청해 전체를 받는다.

> 💡 캐시의 두 축은 **신선도(freshness)** 와 **검증(validation)** 이다. `Cache-Control`이 전자를, `ETag`·`Last-Modified`가 후자를 담당한다.

<br>

### 1-1. 어떤 요청이 캐시되는가 — GET과 POST

캐시는 "서버에 가지 않고 예전 응답을 돌려줘도 되는가"가 성립해야 쓸 수 있다.

| **메서드** | **성격** | **응답 재사용** |
| --- | --- | --- |
| **GET** | 안전(읽기 전용)·멱등 | 재사용해도 서버 상태에 영향이 없어 **기본 캐시 대상** |
| **POST** | 안전하지 않고 멱등도 아님 | 요청이 서버에 도달해야 처리되므로 **보통 캐시하지 않음** |

주문 생성 POST에 캐시가 대신 답하면 주문은 만들어지지 않는다. 명세상 POST 응답도 명시적 신선 기간과 요청 URL과 같은 `Content-Location`이 있으면 저장할 수 있지만, 이후의 **GET·HEAD에만** 쓸 수 있고 다음 POST는 반드시 서버로 간다. (안전·멱등의 정의는 common-server unit08 참고)

그래서 검색 조건이 복잡하다고 조회 API를 POST로 만들면 **브라우저·CDN 캐시를 활용하지 못한다**. 해결 방법은 다음과 같다.

| **방법** | **내용** | **한계** |
| --- | --- | --- |
| **GET + 쿼리 스트링** | 조건을 URL에 담아 HTTP 캐시를 그대로 사용 | URL 길이 제한, 민감한 값이 URL·로그에 남음 |
| **본문 해시를 캐시 키로** | CDN·프록시가 URL + 본문 해시로 저장하도록 설정 | 이를 지원하는 캐시가 필요, 브라우저 캐시는 그대로 못 씀 |
| **서버 애플리케이션 캐시** | 서버가 조건을 키로 조회 결과를 저장 | 요청은 여전히 서버까지 옴 |

<br>

### 2. Cache-Control 지시어

| **지시어** | **의미** | **용도·주의** |
| --- | --- | --- |
| **max-age=N** | 응답 생성 후 N초 동안 신선함 | `Expires`보다 우선 |
| **s-maxage=N** | **공유 캐시(CDN)** 용 max-age. 브라우저는 무시 | CDN은 길게, 브라우저는 짧게 |
| **no-cache** | 저장은 하되 **쓰기 전에 반드시 재검증** | "캐시하지 않음"이 **아님** |
| **no-store** | **아예 저장하지 않음** | 개인정보·결제 응답 |
| **private** | 브라우저만 저장, CDN·프록시는 저장 금지 | 사용자별 응답(마이페이지) |
| **public** | 공유 캐시 저장 허용. `Authorization` 요청의 응답도 포함 | 정적 자산. 사용자별 응답에 쓰면 남에게 노출 |
| **must-revalidate** | 오래되면 재검증에 성공해야만 사용 (서버에 연결 못 해도 옛 응답 금지) | 금융 데이터 |
| **immutable** | 신선한 동안 내용이 안 바뀜. 일반 새로고침 때는 재검증을 생략(강력 새로고침은 예외) | 해시 파일명과 함께 사용 |
| **stale-while-revalidate=N** | 만료 후 N초 동안 옛 응답을 먼저 주고 뒤에서 갱신 | 2-1 참고 |

> ⚠️ `Cache-Control`이나 `Expires`가 없어도 캐시될 수 있다(**휴리스틱 캐싱**). 캐시가 `Last-Modified` 이후 지난 시간의 일부(명세가 예로 든 값은 10%)를 신선 기간으로 추정한다. 저장하면 안 되는 응답에는 **명시적으로** `no-store`를 준다.

<br>

### 2-1. stale-while-revalidate

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-web/unit09/swr-compare.png" width="100%">

```http
Cache-Control: max-age=60, stale-while-revalidate=300
```

위 설정은 60초까지는 신선하고, 그 뒤 300초 동안은 옛 응답을 주면서 갱신한다. 이 시간마저 지나면 일반 재검증처럼 기다린다.

- **얻는 것**: 만료 직후의 사용자도 원본 서버의 응답을 기다리지 않음
- **포기하는 것**: 최신성. 방금 바뀐 데이터가 있어도 옛 값이 한 번 이상 나갈 수 있음
- **쓰면 안 되는 데이터**: 재고·잔액·결제 상태·권한처럼 옛 값을 보고 판단하면 사고가 나는 것
- **어울리는 데이터**: 뉴스 목록, 상품 설명처럼 잠깐 늦어도 되는 것. 렌더링 전략의 ISR도 같은 원리(unit05 참고)

트래픽이 많은 리소스의 CDN 캐시가 만료되는 순간에는 동시 요청이 원본 서버로 한꺼번에 몰리는 **캐시 스탬피드**가 생길 수 있다. `stale-while-revalidate`는 이때 옛 응답을 먼저 주는 완화책 중 하나이며, 다른 대응 방법과 한계는 common-server unit05 참고.

<br>

### 3. 조건부 요청 — ETag와 Last-Modified

신선 기간이 지난 리소스는 버리지 않고 **"내가 가진 버전이 아직 유효한가"** 를 묻는다. 유효하면 서버는 본문 없이 `304`만 돌려주므로 전송량이 크게 준다.

| **검증자** | **비교 기준** | **약점** |
| --- | --- | --- |
| **ETag** → `If-None-Match` | 리소스 버전 식별자 (보통 내용의 해시) | 서버가 값을 만들어야 함 |
| **Last-Modified** → `If-Modified-Since` | 마지막 수정 시각 | 정밀도가 **1초**라 1초 안에 두 번 바뀌면 놓침. 내용이 같아도 시각이 바뀌면(재배포) 전체 재전송 |

둘 다 있으면 서버는 `ETag`를 우선 비교한다.

<br>

### 3-1. ETag / If-None-Match

응답에 `ETag`가 오면 브라우저는 다음 재검증 요청에 `If-None-Match`로 그 값을 보낸다.

```http
GET /api/products/1
If-None-Match: "a1b2c3"
```

```http
HTTP/1.1 304 Not Modified
ETag: "a1b2c3"
Cache-Control: max-age=60
```

- **강한 ETag** `"a1b2c3"`: 바이트 단위로 동일함을 보장. Range 요청에도 사용 가능
- **약한 ETag** `W/"a1b2c3"`: 의미상 동일함만 보장(공백·압축 차이 허용). 예를 들어 nginx는 gzip 압축처럼 응답을 변형할 때 강한 ETag를 약한 ETag로 바꾼다

<br>

### 3-2. 서버 구현

```typescript
// 서버: ETag 생성과 조건부 요청 처리
import { createHash } from 'node:crypto';

app.get('/api/products/:id', async (req, res) => {
  const body = JSON.stringify(await db.findProduct(req.params.id));
  const hash = createHash('sha1').update(body).digest('hex');
  const etag = `"${hash.slice(0, 16)}"`;

  res.setHeader('ETag', etag);
  res.setHeader('Cache-Control', 'private, no-cache'); // 매번 검증
  if (req.headers['if-none-match'] === etag) {
    return res.status(304).end();                      // 본문 생략
  }
  res.type('application/json').send(body);
});
```

> 💡 `no-cache` + `ETag`는 매번 최신 여부를 확인하면서 전송량을 줄인다. 반면 `max-age`를 주면 그 시간 동안은 확인조차 하지 않으므로, **"얼마나 오래된 데이터를 허용할 수 있는가"** 가 곧 `max-age` 값이다.

<br>

### 4. 캐시 무효화 전략

캐시의 어려움은 저장이 아니라 **바뀌었을 때 어떻게 새것을 받게 하느냐**다. 브라우저 캐시가 신선한 동안은 요청 자체가 오지 않아 서버가 손쓸 수 없다.

| **방법** | **효과** | **한계** |
| --- | --- | --- |
| **해시 파일명** | 내용이 바뀌면 URL이 바뀌어 확실히 새로 받음 | HTML처럼 URL이 고정이어야 하는 문서에는 못 씀 |
| **쿼리 스트링 버전** `?v=2` | URL이 바뀌어 새로 받음 | CDN이 캐시 키에서 쿼리를 빼도록 설정돼 있으면 소용없음 |
| **CDN 퍼지(Purge)** | CDN 캐시를 삭제 | **브라우저 캐시는 지우지 못함** |
| **짧은 max-age + ETag** | 갱신 지연을 max-age 이내로 제한 | 요청 수 증가 |

<br>

### 4-1. 정적 자산 — 해시 파일명 + immutable

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-web/unit09/hashed-assets.png" width="100%">

①처럼 JS를 고정 URL(`app.js`)로 배포하면서 긴 `max-age`(예: 86400초)를 주면, 배포 후 최대 그 시간 동안 사용자는 **옛 JS + 새 HTML** 조합으로 오류를 겪을 수 있다. ②처럼 해시 파일명을 쓰고 헤더를 다음과 같이 나눈다.

```http
# /assets/app.3f9a2c.js 의 응답
Cache-Control: public, max-age=31536000, immutable

# /index.html 의 응답
Cache-Control: no-cache
```

- 정적 자산은 **1년 + immutable**: 내용이 바뀌면 파일명이 바뀌므로 길게 저장해도 안전
- HTML은 **no-cache**: 매번 검증해 새 해시 파일명을 가리키는 최신 HTML을 받게 함

> ⚠️ **HTML에 긴 max-age를 주면 안 된다**: HTML이 하루 동안 캐시되면 새 해시 파일명을 알 방법이 없어 배포가 최대 하루 늦게 반영된다.

<br>

### 4-2. 데이터를 변경한 뒤 — PUT·DELETE

PUT·POST·DELETE가 성공하면 **그 요청이 지나간 캐시**는 해당 URL의 저장본을 무효화한다. 그런데도 옛 데이터가 보이는 것은 무효화가 거기까지이기 때문이다.

| **남아 있는 옛 응답** | **이유** | **대응** |
| --- | --- | --- |
| **목록 등 다른 URL** (`/products`) | `/products/1`을 바꿔도 목록 URL은 무효화 대상이 아닐 수 있음 | 목록을 `no-cache`로 두거나 변경 후 다시 조회 |
| **다른 사용자의 브라우저** | 변경 요청이 그 브라우저를 지나가지 않음 | 자주 바뀌는 데이터는 `no-cache` + `ETag` |
| **다른 CDN 지점** | 변경 요청이 지나간 지점만 알 수 있음 | 서버가 변경 후 관련 URL을 퍼지 |
| **앱 메모리의 상태** | HTTP 캐시와 별개로 JS가 들고 있는 데이터 | 응답 값으로 갱신하거나 다시 조회 |

즉 변경 직후 최신 값을 보여주려면 **① 변경한 사용자의 화면은 응답 값으로 바로 갱신**하고, **② CDN은 상세·목록 URL을 퍼지**하고, **③ 브라우저에는 애초에 긴 `max-age`를 주지 않는다**.

<br>

### 5. Vary와 캐시 키

캐시는 기본적으로 **메서드와 URL을 키**로 저장한다. 같은 URL인데 요청 헤더에 따라 응답이 달라진다면, `Vary`로 **그 요청 헤더의 값까지 일치할 때만** 재사용하게 해야 한다.

```http
Vary: Accept-Encoding, Accept-Language, Origin
```

| **빠뜨린 헤더** | **먼저 저장된 응답** | **다음 사용자가 겪는 일** |
| --- | --- | --- |
| **Accept-Encoding** | gzip 압축본 | gzip을 지원하지 않는 클라이언트가 받아 내용이 깨짐 |
| **Accept-Language** | 영어 페이지 | 한국어를 요청해도 영어 페이지를 받음 |
| **Origin** (unit07 참고) | a.com을 허용하는 CORS 응답 | b.com에서 CORS 에러 |

Origin을 빠뜨린 경우를 따라가 보면 다음과 같다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-web/unit09/vary-missing.png" width="100%">

> ⚠️ `Vary: *`는 저장본이 어떤 요청과도 일치하지 않게 만든다. 값의 종류가 많은 헤더를 `Vary`에 넣으면 저장본이 늘어날 수 있다. 사용자별 응답이라면 `Vary`보다 `Cache-Control: private`이 맞다.

<br>

### 6. 정리

| **리소스 유형** | **권장 `Cache-Control`** | **이유** |
| --- | --- | --- |
| **해시 파일명 정적 자산** | `public, max-age=31536000, immutable` | URL이 곧 버전 |
| **HTML 진입점** | `no-cache` (+ `ETag`) | 항상 최신 자산 목록을 가리켜야 함 |
| **공개 API (약간의 지연 허용)** | `public, max-age=60, stale-while-revalidate=300` | 빠른 응답 + 백그라운드 갱신 |
| **사용자별 API** | `private, no-cache` (+ `ETag`) | 공유 캐시 금지, 304로 전송량 절약 |
| **민감 정보 (결제·개인정보)** | `no-store` | 저장 자체를 금지 |

캐시가 적중하면 네트워크 왕복이 없어지거나 짧아져 TTFB·LCP 개선에도 도움이 된다(unit10 참고).
