## 샌드박스와 앱 간 공유

iOS의 모든 앱은 **자기만의 격리된 저장 공간(샌드박스)** 안에서 실행되며, 다른 앱의 파일이나 메모리에 직접 접근할 수 없다. 이 유닛은 샌드박스가 무엇을 막는지 살펴본 뒤, 그 벽을 **허가된 방식으로 넘는 수단** — App Group, URL Scheme, Universal Link, 문서 선택기 — 의 동작 원리와 선택 기준을 정리한다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-ios/unit07/sandbox-containers.png" width="100%">

<br>

### 1. 샌드박스의 구조

### 1-1. 격리는 어떻게 이뤄지는가

- 서드파티 앱은 권한이 낮은 사용자 `mobile`로 실행되고, OS 파티션은 읽기 전용으로 마운트된다
- 앱마다 홈 디렉터리(컨테이너)가 **설치될 때 무작위로 배정**된다. 그림에서 컨테이너마다 UUID가 다른 이유다
- 다른 앱의 컨테이너 경로를 열려 하면 접근이 거부되어 오류가 돌아온다. 앱이 남의 데이터를 읽거나 고치지 못하게 막는 것이 샌드박스의 목적이다 (출처: Apple Platform Security)

이 검사는 앱 코드가 스스로 하는 것이 아니라 **OS가 프로세스에 적용하는 규칙**이다. 두 방식의 차이는 악성 코드를 가정하면 분명해진다.

| **방식** | **검사하는 주체** | **뚫리는 경우** |
| --- | --- | --- |
| **앱 내부 검사** | 앱 코드 | 앱이 변조·악성이면 검사를 건너뜀 |
| **OS 수준 강제** | 앱 밖의 OS | 앱 코드가 규칙을 끌 수 없음 |

### 1-2. 기능은 entitlement로 열린다

App Group, Keychain 공유, Associated Domains 같은 기능은 샌드박스 **밖으로 나가는 문**이다. 이 문은 앱에 **서명되어 들어간 entitlement**(키-값 선언)로만 열리며, 서명된 entitlement는 변경할 수 없다 (출처: Apple Platform Security). Xcode에서 Capability를 추가하면 App ID에 기능이 붙고 entitlement가 앱에 들어간다.

| **기능** | **entitlement가 가리키는 것** | **공유 범위** |
| --- | --- | --- |
| **App Group** | `group.` 식별자 | 같은 Team ID의 앱·익스텐션 |
| **Keychain 공유** | Keychain Access Group | 같은 팀의 앱 |
| **Associated Domains** | `applinks:도메인` | 도메인 소유자가 AASA로 허락한 앱 |

### 1-3. 컨테이너 안의 디렉터리

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-ios/unit07/container-layout.png" width="100%">

앱 번들과 데이터 컨테이너는 따로 있고, App Group 공유 컨테이너도 별도 위치다. 예를 들어 번들은 `Bundle/Application/<UUID>/`, 데이터 컨테이너는 `Data/Application/<UUID>/`, App Group 컨테이너는 `/private/var/mobile/Containers/Shared/AppGroup/<UUID>/` 아래에 놓이지만, 구체적인 경로는 OS 버전에 따라 다를 수 있다. 번들 디렉터리는 설치할 때 서명된 읽기 전용 영역이라, 실행 중에 쓰려고 하면 오류가 나며 실패한다. 앱이 만드는 파일은 데이터 컨테이너에 쓴다. 디렉터리별 백업·정리 정책은 unit05를 참고한다.

```swift
let fm = FileManager.default
let docs = fm.urls(for: .documentDirectory,
                   in: .userDomainMask)[0]
let fileURL = docs.appendingPathComponent("notes.json")

// 잠금 해제 상태에서만 읽고 쓸 수 있는 보호 등급
try Data("...".utf8).write(
    to: fileURL, options: [.atomic, .completeFileProtection])
```

> 💡 샌드박스 밖의 자원(사진·연락처)은 시스템 API와 사용자 권한을 거쳐야 한다 (unit10 참고).

<br>

### 2. 재설치하면 컨테이너 경로가 바뀐다

설치마다 컨테이너 경로가 새로 배정되므로, **절대 경로를 DB나 UserDefaults에 저장하면** 재설치·복원 뒤에 그 경로의 파일을 찾지 못한다. 파일명(또는 Documents 기준 상대 경로)만 저장하고, 쓸 때마다 `FileManager`로 기준 디렉터리를 조회해 이어 붙인다. 재설치·복원 때 컨테이너 파일과 Keychain이 각각 어떻게 남는지는 unit05를 참고한다.

<br>

### 3. 앱 간 공유 수단 한눈에 비교

| **수단** | **전달하는 것** | **위조 가능성** |
| --- | --- | --- |
| **App Group** | 파일·UserDefaults·DB **데이터** | 없음 (서명된 entitlement) |
| **Keychain 공유** | 토큰 같은 **민감 데이터** | 없음 (서명된 entitlement) |
| **URL Scheme** | 앱 **실행 + 짧은 파라미터** | **있음** (같은 스킴을 누구나 선언) |
| **Universal Link** | 웹 URL로 앱 실행 | 없음 (도메인 소유자만 AASA 게시) |

<br>

### 4. App Group — 같은 개발자의 앱·익스텐션 간 데이터 공유

위젯·공유 익스텐션은 **별도 프로세스이자 별도 샌드박스**라 메인 앱의 Documents나 UserDefaults를 볼 수 없다. App Group은 이들이 함께 쓰는 **공유 컨테이너**를 같은 기기 안에 만든다. 워치 앱은 다른 기기에서 실행되므로 App Group이 아니라 WatchConnectivity 등으로 데이터를 주고받는다. Signing & Capabilities에서 `group.com.example.myapp` 식별자를 **모든 타깃에 동일하게** 추가한다.

| **흔한 오해** | **실제** |
| --- | --- |
| 위젯도 `UserDefaults.standard`로 같은 값을 읽는다 | `.standard`는 각 앱 컨테이너 안에 있어 서로 안 보인다. `UserDefaults(suiteName:)`를 써야 한다 |

```swift
enum SharedStore {
    static let groupID = "group.com.example.myapp"
    static let defaults = UserDefaults(suiteName: groupID)!

    static var containerURL: URL {
        FileManager.default.containerURL(
            forSecurityApplicationGroupIdentifier: groupID)!
    }
}

// 메인 앱
SharedStore.defaults.set(todayCount, forKey: "todayCount")
WidgetCenter.shared.reloadAllTimelines()   // 위젯 갱신 요청

// 위젯 익스텐션
let count = SharedStore.defaults.integer(forKey: "todayCount")
```

> ⚠️ 공유 컨테이너의 파일을 **두 프로세스가 동시에 쓰면 손상**될 수 있다. `.atomic`으로 쓰거나 `NSFileCoordinator`로 접근을 조정하고, Core Data 저장소를 공유할 때는 각 프로세스가 별도의 `NSPersistentContainer`를 열고 **한쪽만 쓰기**를 맡도록 나눈다. 익스텐션의 메모리 한계는 앱보다 매우 낮다(unit03 참고).

<br>

### 5. URL Scheme — 커스텀 스킴으로 앱 호출

`myapp://order/123` 같은 스킴을 `Info.plist`의 `CFBundleURLTypes`에 등록하면, 시스템이 그 URL을 열 때 앱을 실행하고 URL을 넘긴다. 대상은 같은 팀의 앱에 한정되지 않고 **임의의 앱**이다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-ios/unit07/url-scheme-dispatch.png" width="100%">

그림처럼 앱 상태에 따라 URL이 들어오는 경로가 둘이므로 **둘 다 처리**해야 한다. 앱이 실행 중이 아닐 때 URL로 열리면 `scene(_:willConnectTo:)`의 `connectionOptions.urlContexts`로, 실행 중이면 `scene(_:openURLContexts:)`로 들어온다 (앱 생명주기는 unit01 참고).

```swift
func scene(_ scene: UIScene,
           openURLContexts ctxs: Set<UIOpenURLContext>) {
    guard let url = ctxs.first?.url else { return }
    handle(url)
}

func handle(_ url: URL) {   // myapp://order/123?ref=push
    guard url.scheme == "myapp", let host = url.host else { return }
    let id = url.pathComponents.dropFirst().first   // "123"
    router.route(to: host, id: id)
}
```

- 다른 앱의 스킴이 열리는지 `canOpenURL(_:)`로 확인하려면 스킴을 `LSApplicationQueriesSchemes`에 선언해야 한다 (설치 앱 목록 추적을 막는 제한)
- **스킴 충돌**: 스킴은 누구나 같은 이름으로 선언할 수 있어 어떤 앱이 열릴지 보장되지 않는다
- **앱이 없으면 열기가 실패한다**: Universal Link처럼 웹으로 넘어가지 않는다. 호출하는 쪽이 앱이면 `canOpenURL(_:)`이나 `open`의 실패 결과로 대체 흐름을 만들 수 있지만, 웹 페이지에서는 설치 여부를 확인하기 어렵다
- 그래서 URL Scheme으로 **토큰·인증 코드를 전달하면 안 되고**, OAuth 콜백은 Universal Link나 `ASWebAuthenticationSession`을 쓴다 (인증 흐름은 웹 보안 unit06 참고)

<br>

### 6. Universal Link — 웹 URL로 앱 열기

`https://example.com/order/123` 같은 **일반 웹 URL**을 탭하면, 앱이 있으면 앱으로, 없으면 웹으로 열린다. 핵심은 도메인 소유자만 올릴 수 있는 **AASA(apple-app-site-association) 파일**로 앱과 도메인의 관계를 증명하는 것이다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-ios/unit07/universal-link-flow.png" width="100%">

- 설치할 때 시스템이 AASA를 받아 검증한다. iOS 14부터는 기기가 서버가 아니라 **Apple CDN**에 요청하며, CDN은 24시간 안에 파일을 가져오고 기기는 설치 뒤 약 1주마다 갱신을 확인한다 (출처: Apple, Supporting associated domains)
- AASA는 `https://도메인/.well-known/apple-app-site-association`에 **HTTPS(유효한 인증서)로, 리다이렉트 없이** 둔다. 파일 확장자는 없다. 파일에는 앱을 가리키는 Team ID + Bundle ID(`appIDs`)와 허용 경로 목록(`components`)이 담긴다
- 서브도메인마다 entitlement 항목과 AASA 파일이 각각 필요하다

```json
{
  "applinks": {
    "details": [{
      "appIDs": ["ABCDE12345.com.example.myapp"],
      "components": [
        { "/": "/order/*", "comment": "주문 상세" },
        { "/": "/help", "exclude": true }
      ]
    }]
  }
}
```

사용자가 링크를 탭했을 때 경로가 등록된 경로와 일치하고 앱이 설치되어 있으면 앱이 실행되고 `NSUserActivity`(`webpageURL`)가 전달된다. 경로가 일치하지 않거나 앱이 없으면 Safari에서 웹 페이지가 표시된다. 앱에서는 Associated Domains에 `applinks:example.com`을 추가하고, `scene(_:continue:)`(실행 중) 또는 `connectionOptions.userActivities`(종료 상태)로 `NSUserActivity`를 받는다.

```swift
func scene(_ scene: UIScene, continue activity: NSUserActivity) {
    guard activity.activityType == NSUserActivityTypeBrowsingWeb,
          let url = activity.webpageURL else { return }
    handle(url)    // URL Scheme과 같은 라우터로 합류
}
```

| **흔한 오해** | **실제** |
| --- | --- |
| 앱이 설치돼 있으면 링크는 항상 앱으로 열린다 | Safari에서 **같은 도메인** 안의 링크를 탭하면 Safari에 머문다. 다른 도메인에서 탭해야 앱으로 열린다 |
| 내 앱에서 내 도메인 링크를 `open`하면 내 앱이 열린다 | `UIApplication.open` 등으로 자기 웹사이트의 Universal Link를 열면 앱으로 가지 않는다 |
| 설치돼 있고 AASA도 맞으면 언제나 앱으로 열린다 | 사용자가 앱 전환 때 상단 배너에서 "Safari에서 열기"를 선택하면 기기 설정이 바뀌어, 이후 그 도메인 링크가 웹으로 열릴 수 있다. 사용자가 Smart App Banner의 **열기**를 다시 눌러야 앱으로 돌아온다 (출처: Apple, Support Universal Links) |
| 배포하면 바로 반영된다 | 기기는 Apple CDN을 거쳐 AASA를 받으므로 서버 수정이 즉시 반영되지 않는다 |
| URL Scheme을 Universal Link가 대체한다 | 보완 관계다. 웹 진입은 Universal Link, 설치가 전제된 QR·파트너 앱 간 이동은 URL Scheme을 쓰고 **하나의 라우터**로 합친다 |

링크가 Safari로만 열리면 AASA의 HTTPS·리다이렉트·JSON 형식과 Team ID·Bundle ID 일치를 먼저 확인한다. 푸시 탭 딥링크는 unit09를 참고한다.

<br>

### 7. 파일 가져오기·내보내기 — 시스템이 대신 열어 준다

앱은 다른 앱이나 Files 앱의 파일 시스템 전체를 볼 수 없다. 대신 **시스템이 보여 주는 선택기**에서 사용자가 파일을 고르면, 앱은 그 파일의 URL만 받는다. 사용자가 직접 고른 것만 넘어오므로 샌드박스를 지키면서 파일을 주고받을 수 있다. 내보내기는 `UIActivityViewController`(공유 시트)로 한다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-ios/unit07/document-picker-flow.png" width="100%">

`UIDocumentPickerViewController(forOpeningContentTypes:asCopy:)`의 `asCopy`가 받는 방식을 정한다.

| **구분** | **복사 (`asCopy: true`)** | **제자리 (`false`)** |
| --- | --- | --- |
| **받는 것** | 선택 시점의 사본 | 원본 파일의 URL |
| **원본 변경** | 반영 안 됨, 용량 중복 | 반영됨, 원본에 저장 가능 |
| **선택 기준** | 한 번 읽고 끝나는 가져오기 | 원본을 편집·저장하거나 큰 파일 |

제자리로 받은 URL은 **security-scoped URL**이다. 샌드박스 밖의 파일이므로 iOS는 접근을 자동으로 열어 주지 않아(macOS와 다르다, Apple 엔지니어 답변) `startAccessingSecurityScopedResource()`로 권한을 얻어야 읽을 수 있다. 호출을 빼먹으면 읽기가 실패하고, `stop`을 빼먹으면 접근 권한을 계속 쥐게 되므로 `defer`로 짝을 맞춘다.

```swift
let picker = UIDocumentPickerViewController(
    forOpeningContentTypes: [.pdf], asCopy: false)

func documentPicker(_ c: UIDocumentPickerViewController,
                    didPickDocumentsAt urls: [URL]) {
    guard let url = urls.first,
          url.startAccessingSecurityScopedResource() else { return }
    defer { url.stopAccessingSecurityScopedResource() }
    let data = try? Data(contentsOf: url)
}
```

<br>

### 8. 선택 기준 정리

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-ios/unit07/choose-mechanism.png" width="100%">

- 같은 기기에서 내 앱과 익스텐션이 데이터를 함께 읽고 써야 하면 **App Group**을 쓰고, 민감 정보면 Keychain Access Group을 쓴다
- 외부에서 링크로 앱의 특정 화면을 열어야 하면 **Universal Link**를 쓴다
- 앱 설치가 전제된 환경에서 가볍게 앱을 호출할 때는 **URL Scheme**을 쓴다

<br>

### 9. 면접·실무 체크포인트

- **샌드박스란?**: 앱마다 격리된 컨테이너. OS가 프로세스에 규칙을 적용하므로 앱 코드가 끌 수 없고, 다른 앱 경로는 거부된다
- **entitlement의 역할**: 샌드박스 밖으로 나가는 기능(App Group·Keychain 공유·Associated Domains)을 서명된 선언으로만 연다
- **컨테이너 절대 경로를 저장하면 안 되는 이유**: 설치마다 홈 디렉터리가 새로 배정되므로 파일명만 저장하고 매번 조회
- **Keychain 잔존 문제**: 삭제 후에도 남는 경우가 있어 첫 실행 플래그로 정리
- **URL Scheme의 보안 문제**: 누구나 같은 스킴 선언 가능 → 민감 값 전달 금지
- **Universal Link가 안전한 이유**: 도메인 소유자만 올릴 수 있는 AASA와 앱의 Team ID·Bundle ID를 교차 검증
- **외부 파일을 여는 방법**: 선택기가 시스템 대행으로 URL을 주고, 제자리 방식은 security-scoped 접근을 시작·종료
- 저장소 선택은 **unit05**, 권한은 **unit10**, 푸시 딥링크는 **unit09**를 참고
