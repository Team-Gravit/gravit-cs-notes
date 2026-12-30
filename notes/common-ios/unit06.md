## 네트워크 계층

대부분의 iOS 앱은 서버와 통신하는 코드가 가장 많고 가장 자주 깨진다. 이 유닛은 네트워크 코드를 **어디에 두고 어떻게 나누는지**, `URLSession`의 구조와 요청 재시도 규칙, `Codable` 기반 응답 디코딩, 평문 통신을 막는 **ATS(App Transport Security)**, 그리고 `URLCache`와 HTTP 캐시 헤더가 만드는 **응답 캐싱**을 동작 원리 중심으로 정리한다.

<br>

### 1. 네트워크 계층을 따로 두는 이유

화면 코드(View·ViewModel)가 `URLSession`을 직접 부르면 세 가지가 반복된다. 상태 코드 검사와 디코딩이 화면마다 복사되고, 토큰 헤더·타임아웃 같은 공통 정책을 바꿀 때 모든 호출부를 고쳐야 하며, 테스트가 실제 서버에 묶인다. 요청 보내기·검증·디코딩을 **한 계층**으로 모으면 이 셋이 한 곳에서 해결된다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-ios/unit06/network-layers.png" width="100%">

호출부는 `HTTPClient` 같은 프로토콜만 알고, 운영에서는 `URLSession` 구현을, 테스트에서는 가짜 구현을 주입한다. 가짜 구현은 서버 없이 원하는 응답(성공·404·깨진 JSON)을 즉시 돌려준다(가짜 구현 작성과 주입은 unit08 참고).

`URLProtocol` 서브클래스로 세션 수준에서 응답을 가로채는 방법도 있다. 프로토콜 주입은 호출부를 바꾸지 않고 구현만 교체하므로 단위 테스트에 가볍고, `URLProtocol`은 실제 `URLSession` 설정(캐시·리다이렉트)까지 통과시켜 보고 싶을 때 쓴다(의존성 주입 구조는 unit08 참고).

<br>

### 2. URLSession의 구조

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-ios/unit06/urlsession-structure.png" width="100%">

`URLSessionConfiguration`으로 타임아웃, 헤더, 캐시 정책, 쿠키 저장소 등을 설정하고, 세션은 이 구성으로 만든 **태스크**에 요청을 맡긴다. 태스크는 응답을 어디에 두느냐로 나뉜다.

| **태스크**       | **처리 방식**                  | **용도**                |
| ---------------- | ------------------------------ | ----------------------- |
| **dataTask**     | 응답을 메모리로 수신            | JSON API                |
| **downloadTask** | 응답을 파일로 저장              | 대용량, 백그라운드 전송 |
| **uploadTask**   | 본문(파일·멀티파트)을 업로드    | 파일 업로드             |

구성은 세 종류가 있다.

| **구성(Configuration)** | **특징**                                                     | **적합한 상황**          |
| ----------------------- | ------------------------------------------------------------ | ------------------------ |
| **default**             | 디스크 캐시·쿠키·자격 증명을 영구 저장                         | 일반 API 호출            |
| **ephemeral**           | 캐시·쿠키·자격 증명을 **메모리에만** 보관, 세션 종료 시 폐기     | 시크릿 모드, 민감한 요청 |
| **background**          | 별도 시스템 프로세스가 전송을 대행 → 앱이 정지되거나 시스템이 종료해도 계속. 사용자가 앱 전환기에서 강제 종료하면 취소 | 대용량 다운로드·업로드   |

- `URLSession.shared`는 편의용 싱글턴이라 델리게이트를 지정할 수 없다. 인증 챌린지·리다이렉트·진행률·백그라운드 완료 콜백은 델리게이트로 받으므로 필요하면 직접 세션을 만든다.
- 세션은 구성값(캐시·쿠키 저장소·연결 풀)을 쥐고 같은 호스트로 가는 연결을 재사용한다. 요청마다 새로 만들면 이 재사용이 사라지고 연결·TLS 핸드셰이크를 다시 치르므로, 앱 전역 또는 계층 단위로 하나를 재사용한다.
- 백그라운드 세션은 시스템이 앱을 종료한 뒤 전송이 끝나면 앱을 다시 깨워 `application(_:handleEventsForBackgroundURLSession:completionHandler:)`를 호출한다(앱 생명주기는 unit01 참고).

<br>

### 3. 요청 보내기 — 콜백에서 async/await로

```swift
// 안티패턴: 상태 코드 무시, 강제 언래핑, 메인 스레드 보장 없음
URLSession.shared.dataTask(with: url) { data, response, error in
    let users = try! JSONDecoder().decode([User].self, from: data!)
    self.tableView.reloadData()      // 백그라운드 스레드에서 UI 갱신
}.resume()
```

```swift
enum APIError: Error {
    case invalidResponse
    case httpStatus(Int)
    case decoding(Error)
}

final class APIClient {
    private let session: URLSession
    private let decoder = JSONDecoder()

    init(session: URLSession = .shared) {
        self.session = session
        decoder.keyDecodingStrategy = .convertFromSnakeCase
        decoder.dateDecodingStrategy = .iso8601
    }

    func fetch<T: Decodable>(_ type: T.Type,
                             from request: URLRequest) async throws -> T {
        let (data, response) = try await session.data(for: request)
        guard let http = response as? HTTPURLResponse else {
            throw APIError.invalidResponse
        }
        guard (200..<300).contains(http.statusCode) else {
            throw APIError.httpStatus(http.statusCode)
        }
        do { return try decoder.decode(T.self, from: data) }
        catch { throw APIError.decoding(error) }
    }
}

// 호출부 (뷰 컨트롤러·뷰모델)
Task { @MainActor in
    do {
        users = try await client.fetch([User].self, from: request)
        tableView.reloadData()
    } catch {
        showError(error)
    }
}
```

- completion handler는 **백그라운드 큐에서 호출**되므로 UI 갱신 전에 메인으로 돌아와야 한다. async 버전에서는 `Task { @MainActor in }`의 클로저가 메인 액터에 격리되어 있어, `await`가 끝나면 메인 액터에서 재개된다. 대기 중에는 메인 스레드가 막히지 않는다.
- `error`가 `nil`이어도 HTTP 4xx·5xx는 성공 콜백으로 들어온다. 서버가 응답을 돌려줬다면 전송은 성공이므로, **전송 오류와 HTTP 오류는 별개**이고 상태 코드를 직접 검사해야 한다.
- 요청 취소: Swift concurrency의 취소는 `URLSession`의 async 메서드에도 전달되어, `Task`를 취소하면 `await session.data(for:)`도 취소된다. `Task { }`로 만든 Task는 반환된 핸들의 `cancel()`로 취소할 수 있다(WWDC21 "Use async/await with URLSession"). 화면이 사라질 때 요청을 정리하는 데 쓴다(unit02·unit04 참고).

> 💡 콜백 방식의 `dataTask`는 `resume()`을 호출해야 시작된다. "요청이 아예 나가지 않는" 버그의 1순위 원인이다. async 버전(`data(for:)`)은 호출 즉시 시작되어 이 실수가 사라진다.

<br>

### 4. 재시도와 멱등 키

요청 실패 후 **다시 보내도 되는가**는 메서드의 **멱등성**이 결정한다. 같은 요청을 여러 번 보내도 서버 상태가 한 번 보낸 것과 같으면 멱등이다. RFC 9110은 GET·PUT·DELETE를 멱등으로, POST를 멱등이 아닌 것으로 정의한다(메서드별 용도, 안전·멱등 구분, PUT·PATCH 선택은 common-server unit08 참고).

- 멱등 메서드는 응답이 유실돼도 **그대로 재시도**할 수 있다. 4xx는 요청 자체가 잘못됐다는 응답이라 같은 요청을 다시 보내도 같은 결과이므로 재시도하지 않고, 타임아웃·연결 끊김·5xx를 지수 백오프로 재시도한다. 4xx 중 408(요청 시간 초과)과 429(요청 과다)는 예외로 재시도할 수 있으며, `Retry-After`가 오면 그만큼 기다린다.
- POST는 멱등이 아니라서 응답이 유실된 채 재시도하면 주문이 두 번 생길 수 있다. 서버는 이미 처리했는데 앱은 모르기 때문이다. 해법은 앱이 요청마다 고유한 **멱등 키**를 만들어 `Idempotency-Key` 헤더로 보내고, 서버가 키와 결과를 저장해 같은 키의 재시도에는 저장된 결과를 돌려주는 것이다(IETF 초안 `draft-ietf-httpapi-idempotency-key-header`, 아직 RFC가 아님).

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-ios/unit06/idempotency-retry.png" width="100%">

키는 **재시도 간에 같아야** 하므로 요청 객체를 만들 때 한 번 생성해 두고, 새로운 주문일 때만 새 키를 만든다. 서버 쪽 키 저장·만료 설계는 common-server unit08을 참고한다.

<br>

### 5. Codable 디코딩

### 5-1. 키 매핑과 전략

```swift
struct User: Decodable {
    let id: Int
    let displayName: String   // "display_name" → convertFromSnakeCase
    let joinedAt: Date        // "2024-03-01T09:00:00Z" → iso8601
    let avatarURL: URL?       // 없을 수 있는 필드는 옵셔널

    enum CodingKeys: String, CodingKey {
        case id, displayName, joinedAt
        case avatarURL = "img"    // 이름이 전혀 다른 키만 직접 지정
    }
}
```

> ⚠️ `keyDecodingStrategy`와 `CodingKeys`를 함께 쓸 때는 **전략이 먼저 JSON 키를 변환한 뒤** `CodingKeys`의 원시값과 비교한다. `.convertFromSnakeCase` 상태에서 `case avatarURL = "avatar_url"`로 지정하면 JSON 키가 이미 `avatarUrl`로 바뀌어 매칭에 실패한다. 프로퍼티 이름을 `avatarUrl`로 맞추거나, 전략 없이 `CodingKeys`만 쓴다.

| **상황**                      | **대응**                                       |
| ----------------------------- | ---------------------------------------------- |
| 필드가 가끔 누락됨             | 옵셔널 프로퍼티 (`let x: Int?`)                 |
| 필드 이름이 다름               | `CodingKeys` 또는 `keyDecodingStrategy`         |
| 날짜 형식이 다양함             | `dateDecodingStrategy = .custom`으로 여러 포맷 시도 |
| 서버가 숫자를 문자열로 보냄    | `init(from:)`을 직접 구현해 두 타입 모두 수용   |
| 응답이 `{ "data": ... }`로 감싸짐 | 제네릭 래퍼 `Envelope<T: Decodable>`        |

<br>

### 5-2. 디코딩 실패와 서버 변경에 대한 내성

`DecodingError`는 **어느 키에서, 어떤 타입 불일치로** 실패했는지 담고 있다. 로그로 남기지 않으면 "서버가 이상해요"로 끝난다.

`catch let DecodingError.keyNotFound(key, context)`처럼 케이스별로 받아 `context.codingPath`와 함께 기록한다(`typeMismatch`, `valueNotFound`, `dataCorrupted`도 같은 방식).

구버전 앱은 스토어 업데이트 전까지 계속 서버를 호출하므로, 서버가 필드를 바꿔도 구버전이 죽지 않는 모델이 필요하다. `JSONDecoder`는 모델에 없는 키를 무시하므로 **필드 추가**는 안전하다. 반대로 서버가 필드를 삭제하거나 타입을 바꾸면 디코딩 전체가 실패해 화면이 비므로, 없어도 되는 필드는 옵셔널로, 열거형은 `unknown` 케이스를 두고 `init(from:)`에서 모르는 원시값을 `unknown`으로 바꾼다. 서버가 호환되지 않는 변경을 해야 할 때는 버전을 나눠 구버전 앱을 계속 지원한다(API 버저닝은 common-server unit08 참고).

<br>

### 6. ATS(App Transport Security)

ATS는 iOS 9 SDK 이상으로 링크한 앱에 기본 적용되는 정책으로, 앱의 네트워크 연결이 **HTTPS와 현대적인 TLS 설정**을 쓰도록 강제한다. 평문 HTTP 요청은 기본적으로 차단되어 오류로 실패한다. 평문은 같은 네트워크의 누구나 읽고 바꿀 수 있으므로, 앱 단위로 이를 막아 개발자가 실수로 평문을 쓰는 일을 없애려는 정책이다.

- 요구 사항(Apple 문서 *Preventing Insecure Network Connections*): 서버 인증서는 **RSA 2048비트 이상 또는 ECC 256비트 이상** 키를 쓰고 **SHA-256 이상**의 SHA-2로 서명되어야 하며, 연결은 **TLS 1.2 이상**, 대칭 암호는 **AES-128 또는 AES-256**, 키 교환은 ECDHE로 **순방향 비밀성**을 지원해야 한다.
- `URLSession` 같은 URL 로딩 시스템에 적용되며(`WKWebView` 포함) Network 프레임워크나 CFNetwork 같은 저수준 API로 직접 연결하면 ATS가 관여하지 않으므로 보안을 직접 책임져야 한다.
- 예외는 `Info.plist`의 `NSAppTransportSecurity` 아래에 선언한다. 도메인 단위 예외는 `NSExceptionDomains` 아래 도메인 키에 `NSExceptionAllowsInsecureHTTPLoads`(평문 허용), `NSIncludesSubdomains`(하위 도메인 포함)를 `true`로 두는 형태이고, 이것이 원칙이다.

| **키**                                 | **효과**                                       |
| -------------------------------------- | ---------------------------------------------- |
| **NSAllowsArbitraryLoads**             | 모든 연결에서 ATS를 끔                          |
| **NSExceptionDomains**                 | 선언한 도메인만 예외                            |
| **NSAllowsArbitraryLoadsInWebContent** | `WKWebView` 안의 콘텐츠만 예외                  |
| **NSAllowsLocalNetworking**            | 로컬 네트워크(IoT 기기 등) 평문 허용            |

> 💡 개발 서버가 HTTP라서 `NSAllowsArbitraryLoads`를 켜 두고 그대로 배포하는 사례가 많다. 이 키는 앱의 **모든** 연결을 보호 없이 만들고, App Store 제출 시 사유를 설명해야 하며 추가 심사를 받을 수 있다(Apple 문서). 그래서 `NSAllowsArbitraryLoads`를 배포에 남기지 않도록 Debug 구성에서만 예외를 적용하게 `Info.plist`를 빌드 구성별로 분리하거나, 로컬 서버에 HTTPS를 쓴다(자체 서명 인증서는 코드로 신뢰를 넓힐 수 없고 기기에 신뢰 루트로 설치해야 한다). 꼭 필요한 예외는 도메인 단위로 둔다. TLS 자체의 원리는 네트워크 챕터 unit19, 인증서 검증과 피닝은 웹 보안 챕터 unit10을 참고한다.

<br>

### 7. 응답 캐싱

### 7-1. URLCache와 HTTP 캐시 헤더

같은 응답을 매번 내려받으면 느리고 데이터가 낭비된다. `URLSession`은 별도 코드 없이도 **HTTP 표준 캐시 규칙**을 따르는 `URLCache`를 쓰며, 서버가 보내는 헤더가 동작을 결정한다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-ios/unit06/cache-decision.png" width="100%">

실제 헤더로 따라가 보면 다음과 같다.

```text
1) 최초 요청 → 200, Cache-Control: max-age=60, ETag: "v1"  (저장)
2) 30초 뒤    → 만료 전이므로 네트워크 없이 캐시 응답
3) 90초 뒤    → 만료됨. If-None-Match: "v1"로 조건부 요청
4) 서버 응답  → 304 Not Modified, 본문 없이 캐시 본문을 재사용
```

- 저장 여부와 기간은 `Cache-Control`(`max-age`, `no-cache`, `no-store`), `Expires`, `ETag`, `Last-Modified`가 결정한다(HTTP 캐시 상세는 네트워크 챕터 unit18 참고).
- 캐시 용량은 `URLCache(memoryCapacity:diskCapacity:)`로 직접 정해 세션 구성에 넣는다.
- 응답 캐시는 사실상 GET 대상이다. RFC 9110은 POST 응답이 **명시적 신선도 정보와, POST 대상 URI와 같은 `Content-Location`을 모두 가질 때만** 캐시 가능하다고 정한다. 그런 응답은 흔치 않다.

<br>

### 7-2. 요청 단위 캐시 정책

```swift
var request = URLRequest(url: url)
request.cachePolicy = .returnCacheDataElseLoad
request.timeoutInterval = 15

let config = URLSessionConfiguration.default
config.urlCache = URLCache(memoryCapacity: 20 * 1024 * 1024,
                           diskCapacity: 200 * 1024 * 1024)
config.requestCachePolicy = .useProtocolCachePolicy   // 기본값
let session = URLSession(configuration: config)
```

| **정책**                         | **동작**                                         | **사용 예**                    |
| -------------------------------- | ------------------------------------------------ | ------------------------------ |
| **useProtocolCachePolicy**       | HTTP 헤더 규칙대로 (기본값)                        | 대부분의 API                   |
| **reloadIgnoringLocalCacheData** | 캐시를 무시하고 항상 네트워크                      | 당겨서 새로고침, 결제 상태 조회 |
| **returnCacheDataElseLoad**      | 캐시를 먼저 시도하고, 없을 때만 네트워크          | 변경이 드문 정적 리소스 |
| **returnCacheDataDontLoad**      | 캐시만 사용, 없으면 실패                           | 오프라인 모드                  |

> ⚠️ `URLCache`는 **HTTP 응답 캐시**이지 이미지 디코딩 결과 캐시가 아니다. 목록 스크롤 성능에는 디코딩된 `UIImage`를 `NSCache`에 따로 두는 2단 캐시가 일반적이다(unit03·unit04 참고). 인증 토큰이 포함된 개인화 응답이 디스크 캐시에 남지 않도록 서버가 `Cache-Control: no-store`를 보내는지 확인한다. `private`은 프록시·CDN 같은 공유 캐시 저장만 막고, 기기 안의 `URLCache` 저장은 허용한다.

<br>

### 8. 실무에서 함께 고려할 것

- **인증 헤더 주입·토큰 갱신**: 401 응답 시 리프레시 토큰으로 재발급한 뒤 원 요청을 1회 재시도하는 계층을 `APIClient` 안에 둔다. 동시 다발 401은 단일 갱신 작업을 공유해 중복 갱신을 막는다(토큰 저장은 unit05, 인증 방식은 웹 보안 챕터 unit06 참고).
- **네트워크 상태 감지**: `NWPathMonitor`로 연결 여부·셀룰러 여부를 관찰해 대용량 다운로드를 Wi-Fi에서만 수행하도록 제어한다.

<br>

### 9. 면접·실무 체크포인트

| **질문**                                  | **핵심 답변**                                                                  |
| ----------------------------------------- | ------------------------------------------------------------------------------ |
| **ViewModel에서 URLSession을 직접 부르면?** | 검증·디코딩 중복, 공통 정책 변경 비용, 서버 의존 테스트. 계층과 프로토콜로 분리    |
| **URLSession 구성 3종의 차이는?**          | default(디스크 캐시·쿠키 유지) / ephemeral(메모리만) / background(시스템이 앱을 종료해도 전송) |
| **error가 nil인데 실패하는 이유는?**       | HTTP 4xx·5xx는 전송 성공으로 취급됨. `statusCode`를 직접 확인                   |
| **POST 응답 유실 시 재시도는?**            | 멱등 키(`Idempotency-Key`)를 같은 값으로 재전송, 서버가 저장 결과 반환           |
| **구버전 앱을 깨지 않으려면?**             | 필드는 추가만, 앱은 옵셔널·`unknown` 케이스, 호환 불가 변경은 버전 분리          |
| **ATS란?**                                | HTTPS·TLS 1.2 이상을 강제하는 정책. 예외는 도메인 단위로 최소화                 |
| **응답 캐시는 어떻게 동작하는가?**         | `URLCache`가 `Cache-Control`·`ETag` 규칙을 따름. 요청별 `cachePolicy`로 조정    |
