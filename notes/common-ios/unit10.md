## 권한과 프라이버시

카메라·위치·사진·연락처 같은 샌드박스 밖의 자원(unit07 참고)을 앱이 마음대로 읽을 수 있다면, 사용자는 어떤 앱이 언제 자기 위치와 사진을 가져갔는지 알 수 없다. 그래서 iOS는 **시스템이 사용자에게 대신 물어보고 그 답을 기억**한다. 대가로 앱은 대화상자를 마음대로 다시 띄울 수 없으므로, 이 유닛은 권한 요청의 동작 방식, **언제·얼마나 물을지 정하는 기준**, 거부와 설정 변경에 대응하는 법, 민감 정보 저장 원칙, 그리고 ATT·프라이버시 매니페스트 같은 정책 대응을 정리한다.

<br>

### 1. 권한 요청의 동작 방식

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-ios/unit10/permission-flow.png" width="100%">

- 그림의 둘째 줄만 대화상자를 띄운다. 사용자의 선택은 시스템이 저장하고, 이후 호출은 저장된 상태를 그대로 돌려준다
- 사용 목적 설명 키(`NS...UsageDescription`)가 없으면 카메라·마이크·사진 등은 요청하는 순간 앱이 종료되고, 위치는 대화상자 없이 요청이 실패한다. 심사에서도 리젝된다
- 거부된 권한을 되돌리는 길은 사용자가 설정 앱에서 직접 바꾸는 것뿐이다

| **권한**            | **Info.plist 키**                                                       | **비고**                                           |
| ------------------- | ----------------------------------------------------------------------- | -------------------------------------------------- |
| **카메라·마이크**   | `NSCameraUsageDescription`, `NSMicrophoneUsageDescription`              |                                                    |
| **사진 라이브러리** | `NSPhotoLibraryUsageDescription`, `NSPhotoLibraryAddUsageDescription`   | iOS 14부터 선택한 사진만 허용하는 제한 접근 있음 (§4) |
| **위치**            | `NSLocationWhenInUseUsageDescription`, `NSLocationAlwaysAndWhenInUseUsageDescription` | 정확한 위치 / 대략적 위치 (iOS 14+)  |
| **연락처·캘린더**   | `NSContactsUsageDescription`, `NSCalendarsFullAccessUsageDescription` 등 | 캘린더는 iOS 17부터 쓰기 전용·전체 접근으로 세분화   |
| **알림**            | (키 없음, `UNUserNotificationCenter`로 요청)                            | unit09 참고                                        |
| **추적(ATT)**       | `NSUserTrackingUsageDescription`                                        | iOS 14.5부터 IDFA 접근에 필수                      |

> 💡 사용 목적 설명은 심사 항목이자 승인율을 좌우하는 카피다. "카메라 접근이 필요합니다" 대신 "영수증을 촬영해 지출을 자동 기록하기 위해 카메라를 사용합니다"처럼 **사용자가 얻는 이익**을 적는다.

> ⚠️ `restricted`는 사용자가 거부한 것이 아니라 **보호자 제한·MDM 정책** 등으로 막힌 상태다. 설정 앱으로 보내도 사용자가 바꿀 수 없으므로 "이 기기에서는 사용할 수 없습니다"처럼 다른 안내가 필요하다.

<br>

### 2. 거부 이후와 권한 상태의 변화

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-ios/unit10/deny-retry-trace.png" width="100%">

③에서 앱이 다시 요청해도 ④처럼 대화상자 없이 `denied`가 돌아온다. 이 때문에 첫 요청의 승인율이 기능의 성패를 좌우하고, §3의 요청 시점 원칙이 나온다. 아래는 이 흐름에서 자주 나오는 오해다.

| **흔한 오해**                                | **실제**                                                                      |
| -------------------------------------------- | ----------------------------------------------------------------------------- |
| 거부해도 다시 요청하면 대화상자가 뜬다         | `notDetermined`가 아니면 대화상자 없이 실패한다. 설정 앱 안내뿐이다               |
| `restricted`는 거부와 같으니 설정으로 보내면 된다 | 사용자가 바꿀 수 없는 제한이다. 다른 안내가 필요하다                           |
| 사진을 받으려면 사진 권한이 필요하다           | `PHPickerViewController`는 앱 밖 프로세스에서 뜨고 사용자가 고른 항목만 전달한다 (§4)  |
| `UserDefaults`에 두어도 앱 샌드박스 안이라 안전하다 | 평문 plist이므로 토큰은 Keychain에 둔다 (§5, unit05 참고)                        |

**권한 상태는 앱 밖에서 바뀐다.** 사용자는 앱을 쓰다가 설정 앱에서 권한을 껐다 켤 수 있다. 시작 시 한 번 읽어 저장해 두면 실제 상태와 어긋나, 이미 꺼진 권한으로 기능을 열거나 켜진 권한을 막게 된다. 그래서 상태는 **기능에 진입할 때마다** `authorizationStatus`로 읽고, 설정 앱을 다녀오는 흐름이면 포그라운드로 돌아오는 시점(unit01 참고)에도 다시 확인한다.

설정에서 사진·카메라 같은 권한을 바꾸면 시스템이 실행 중인 앱을 종료하는 경우가 있다. Apple 개발자 포럼 답변은 이를 예상된 동작이라 하며, 앱이 상태를 저장해 두었다가 재실행 때 화면을 복원해야 한다고 안내한다. 백그라운드 종료에 대비하는 방법은 unit03을 참고한다.

<br>

### 3. 요청 시점과 최소 권한

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-ios/unit10/permission-decision.png" width="100%">

기능을 기획할 때 위에서부터 차례로 따진다. 첫 번째 칸에서 끝나는 경우가 가장 많다. 시스템 선택 UI(`PHPicker` 등)는 권한 자체가 필요 없다.

| **원칙**                           | **이유**                                                                          |
| ---------------------------------- | --------------------------------------------------------------------------------- |
| **맥락 안에서 요청(Just-in-Time)** | 사용자가 기능을 실행하려는 순간이어야 "왜 필요한지" 이해하고 허용한다. 첫 실행 일괄 요청은 맥락이 없다 |
| **사전 설명 화면(Pre-permission)** | 시스템 대화상자는 한 번뿐이므로, 거부가 치명적인 권한(알림·위치 항상)은 앱 화면에서 먼저 설명하고 "나중에"를 고를 수 있게 한다. 동의한 사용자에게만 시스템 대화상자를 띄운다 |
| **요청 전 상태 확인**              | `notDetermined`일 때만 대화상자가 뜨므로 상태별 분기를 준비한다                     |
| **거부 후 복구 경로**              | 거부 상태에서 기능을 시도하면 설정 앱 이동 버튼을 제공한다                         |

```swift
// 안티패턴: 앱 시작 시 상태 확인 없이 일괄 요청
func application(_ app: UIApplication, didFinishLaunchingWithOptions
                 opts: [UIApplication.LaunchOptionsKey: Any]?) -> Bool {
    AVCaptureDevice.requestAccess(for: .video) { _ in }
    CLLocationManager().requestAlwaysAuthorization()
    UNUserNotificationCenter.current()
        .requestAuthorization(options: [.alert, .sound]) { _, _ in }
    return true
}
```

```swift
// 개선: 기능 진입 시점에 상태별로 분기
@MainActor
final class CameraPermission {
    enum Outcome { case granted, deniedNeedsSettings, restricted }

    func ensureAccess() async -> Outcome {
        switch AVCaptureDevice.authorizationStatus(for: .video) {
        case .authorized:
            return .granted
        case .notDetermined:
            let ok = await AVCaptureDevice.requestAccess(for: .video)  // 이때만 대화상자
            return ok ? .granted : .deniedNeedsSettings
        case .denied:
            return .deniedNeedsSettings
        case .restricted:
            return .restricted          // 설정에서도 바꿀 수 없음 → 다른 안내
        @unknown default:
            return .deniedNeedsSettings
        }
    }

    func openSettings() {
        if let url = URL(string: UIApplication.openSettingsURLString) {
            UIApplication.shared.open(url)
        }
    }
}
// 호출부: "영수증 촬영" 버튼을 눌렀을 때 ensureAccess() 결과로 분기
```

**권한이 없어도 쓸 수 있게 만든다.** 심사 지침 5.1.1(iv)는 앱이 사용자의 권한 설정을 존중해야 하고, 불필요한 데이터 접근에 동의하도록 조작하거나 강요하면 안 되며, 가능하면 동의하지 않은 사용자를 위한 대안을 제공하라고 한다. 권한이 없는 상태를 막다른 길로 두지 말고 기능을 줄여서 남긴다.

| **거부된 권한** | **축소 구성**                                       |
| --------------- | --------------------------------------------------- |
| **카메라**      | 앨범에서 선택(`PHPicker`)으로 대체하고 촬영 버튼만 숨김   |
| **위치**        | 지역·주소 직접 입력 (지침이 드는 예시)                 |
| **알림**        | 앱 안의 알림 목록으로 같은 내용을 확인하게 함 (unit09 참고) |

<br>

### 4. 위치와 사진의 단계별 권한

**위치**는 단계가 가장 세분화되어 있다.

| **단계**                      | **의미**                          | **요청 방법**                              |
| ----------------------------- | --------------------------------- | ------------------------------------------ |
| **사용 중 허용(When In Use)** | 앱을 사용하는 동안 위치 수신. 백그라운드 위치 모드를 켜면 포그라운드에서 시작한 업데이트가 백그라운드에서도 이어짐 | `requestWhenInUseAuthorization()`          |
| **항상 허용(Always)**         | 앱을 쓰지 않을 때도 수신. 일부 위치 이벤트는 종료된 앱을 다시 실행해 전달 | 사용 중 허용 뒤 `requestAlwaysAuthorization()` |
| **정확한 / 대략적 위치**      | iOS 14+. 사용자가 정확도를 낮출 수 있음 | 필요 시 `requestTemporaryFullAccuracyAuthorization`으로 일시 요청 |

- 사용 중 허용을 받은 뒤 "항상 허용"을 요청하면 변경 여부를 묻는 대화상자가 바로 뜬다. 반면 `notDetermined`에서 곧바로 요청하면 한 번에 확정되지 않는다. 첫 대화상자에서 "앱 사용 중 허용"을 고르면 **임시(Provisional) 항상 허용**이 부여되어 델리게이트에는 `authorizedAlways`가 전달된다. 영구 항상 허용은 Core Location이 Always 권한이 필요한 이벤트를 앱에 전달하려 할 때(주로 앱이 실행 중이 아닐 때) 뜨는 두 번째 대화상자에서 사용자가 "Always 허용으로 변경"을 골라야 확정되고, "사용 중에만 허용"을 고르면 When In Use로 내려간다. 앱은 이 시점을 정할 수 없다 (Apple `requestAlwaysAuthorization()` 문서). 그래서 지오펜스 자동화·이동 기록처럼 앱을 쓰지 않을 때도 위치가 필요한 기능이 아니면 요청하지 않는다. 사용자가 직접 시작하는 내비게이션은 사용 중 허용과 백그라운드 위치 모드로 충분하다
- 사용자가 대략적 위치를 골랐다면 앱은 그 정확도로 동작하도록 설계하는 것이 기본이다. 정확한 위치가 꼭 필요한 순간에만 일시 요청을 쓴다

**사진 라이브러리**에는 "선택한 사진만 허용"(Limited Access, iOS 14+)이 있다.

| **상태**       | **앱이 접근하는 범위**                              | **유의점**                                  |
| -------------- | --------------------------------------------------- | ------------------------------------------- |
| **authorized** | 라이브러리 전체                                     |                                             |
| **limited**    | 사용자가 고른 사진·동영상만. 앨범 생성·조회는 안 됨 (Apple 문서) | 목록이 비어 있을 수 있음. 앨범 UI는 가려야 함 |
| **denied**     | 없음                                                | §2의 복구 경로                              |

- `PHPhotoLibrary.authorizationStatus()`는 제한 접근도 `.authorized`로 보고하므로, `.limited`를 구분하려면 `authorizationStatus(for: .readWrite)`처럼 접근 수준을 넘기는 API를 쓴다
- 선택이 비어 있으면 빈 화면 대신 "사진 더 선택" 버튼을 두고 `presentLimitedLibraryPicker(from:)`로 선택 UI를 연다. 사용자가 선택을 바꾸면 `PHPhotoLibraryChangeObserver`로 목록을 갱신한다
- 시스템은 제한 접근 앱에 선택을 넓힐지 묻는 알림을 자동으로 띄운다. 앱이 시점을 직접 정하려면 Info.plist의 `PHPhotoLibraryPreventAutomaticLimitedAccessAlert`로 끌 수 있다
- **전체 접근이 필요한 앱**은 라이브러리 전체를 탐색·정리·백업하는 갤러리·클라우드 백업류다. 사진 한 장을 올리거나 프로필 사진을 고르는 기능은 `PHPicker`로 충분하다. `PHPicker`로 받은 asset identifier로 `PHAsset`을 조회하려면 라이브러리 접근이 필요하다

<br>

### 5. 민감 정보 저장 원칙

권한으로 얻은 데이터와 인증 정보는 **저장 위치·보호 등급·수명**을 정해 두고 다룬다. Keychain과 Data Protection이 민감 정보 보호의 기본선이다. 저장소별 특성과 Keychain 접근 조건 선택은 unit05를 참고한다.

| **데이터**                         | **저장 위치**                               | **원칙**                                              |
| ---------------------------------- | ------------------------------------------- | ----------------------------------------------------- |
| **액세스·리프레시 토큰, 비밀번호** | **Keychain** (`WhenUnlockedThisDeviceOnly`) | `UserDefaults`·plist·로그 금지. 로그아웃 시 즉시 삭제  |
| **주민번호·카드번호 등 식별 정보** | 가능하면 **저장하지 않음**                  | 서버 토큰화로 대체. 저장 시 Keychain + 최소 기간       |
| **위치·건강·사진 등 권한 데이터**  | 처리 후 파기, 보관 시 Data Protection 파일  | 수집 목적 외 사용 금지, 서버 전송 시 최소 필드만       |
| **캐시·임시 파일**                 | Caches / tmp                                | 개인화 응답은 `no-store` 확인(unit06)                  |

- 토큰을 `UserDefaults`가 아닌 Keychain에 두는 이유(평문 plist 대 시스템 암호화)와 `kSecAttrAccessible` 선택지 비교는 unit05를 참고한다
- **Keychain도 한계가 있다**: 탈옥 기기에서는 OS의 접근 통제 자체가 약해지므로 Keychain만으로는 막지 못한다. 탈옥·디버거 감지는 요구 수준에 따라 검토하되, 핵심 보완책은 **기기에 남는 값의 가치를 줄이는 것**이다. 토큰 수명을 짧게 하고 서버에서 폐기할 수 있게 한다. 앱 삭제 후 재설치 때 항목이 남는지는 보장되지 않으므로(unit05 참고) 첫 실행 시 정리 로직을 둔다

```swift
// 안티패턴: 토큰을 UserDefaults에, 응답 전문을 로그에
UserDefaults.standard.set(token, forKey: "accessToken")
print("response: \(String(data: data, encoding: .utf8) ?? "")")
```

```swift
// 개선: Keychain 저장 + 로그 마스킹 + 앱 전환기 스냅샷 가리기
try KeychainStore.save(Data(token.utf8), service: "auth",
                       account: "accessToken")   // unit05의 래퍼

Logger.network.debug("id=\(user.id, privacy: .public) email=\(user.email, privacy: .private)")

func sceneWillResignActive(_ scene: UIScene) {   // unit01 참고
    PrivacyCover.show(in: window)
}
```

- `os.Logger`의 `privacy: .private`는 릴리스 빌드의 통합 로그에서 값을 `<private>`로 치환한다
- `isSecureTextEntry`를 켜면 복사가 막히고 `UITextField`는 입력 문자를 가린다. 화면 녹화·방송 차단은 "경우에 따라"만 적용된다고 Apple 문서에 쓰여 있어 보장되지 않는다. 비밀번호 자동 완성은 이 속성이 아니라 `textContentType`으로 지정한다

> 💡 "민감 정보는 애초에 기기에 두지 않는다"가 가장 강력한 원칙이다. 카드번호는 결제 대행사 토큰으로, 사용자 식별은 서버가 발급한 불투명 토큰으로 대체하면 유출 피해 범위가 줄어든다. 비밀번호 저장 원리는 웹 보안 챕터 unit09를 참고한다.

<br>

### 6. 개인정보 정책 대응 사항

**앱 추적 투명성(ATT)**

- iOS 14.5부터 IDFA 접근이나 타 앱·웹사이트 간 사용자 추적에는 `ATTrackingManager.requestTrackingAuthorization`으로 허락을 받아야 한다. 추적하지 않는 앱은 요청하지 않아도 된다
- 앱이 Active 상태여야 대화상자가 뜨므로(unit01), 첫 화면이 안정된 뒤에 호출한다

```swift
func requestTrackingIfNeeded() async {
    guard ATTrackingManager.trackingAuthorizationStatus == .notDetermined else { return }
    let status = await ATTrackingManager.requestTrackingAuthorization()
    AnalyticsConfig.setTrackingAllowed(status == .authorized)
}
```

**프라이버시 매니페스트와 제출 요건**

| **항목**                               | **내용**                                                                                      |
| -------------------------------------- | --------------------------------------------------------------------------------------------- |
| **프라이버시 매니페스트**              | `PrivacyInfo.xcprivacy`에 수집 데이터·추적 여부·필수 사유 API 사용 근거를 선언. WWDC23에서 도입됨 |
| **필수 사유 API(Required Reason API)** | 핑거프린팅에 악용될 수 있는 5개 범주: 파일 타임스탬프, 시스템 부팅 시간, 디스크 공간, 활성 키보드, `UserDefaults`. Apple은 2024년 봄부터 필수 사유 API를 쓰는 앱은 매니페스트에 승인된 사유를 적어야 업로드할 수 있다고 공지했고, 2024년 5월 1일부터는 목록의 서드파티 SDK를 새로 추가한 앱에 SDK의 사유·매니페스트·(바이너리면) 서명을 요구함 |
| **서드파티 SDK**                       | Apple이 공개한 목록(Alamofire, Firebase 일부 모듈, Kingfisher 등)의 SDK를 새 앱에 넣거나 업데이트에서 추가할 때 SDK의 매니페스트를 포함해야 하고, 바이너리 의존성이면 서명도 필요 |
| **앱 프라이버시 정보(영양 라벨)**      | App Store Connect에서 수집 데이터 유형·목적을 신고. 실제 동작과 다르면 리젝·삭제 사유            |
| **계정 삭제**                          | 계정 생성을 지원하는 앱은 앱 안에서 계정 삭제를 제공해야 함 (지침 5.1.1(v))                     |
| **국내 법규**                          | 개인정보 보호법·정보통신망법에 따른 수집·이용 동의, 처리방침 고지, 만 14세 미만 처리 제한 등     |

<br>

### 7. 면접·실무 체크포인트

| **질문**                                | **핵심 답변**                                                                                  |
| --------------------------------------- | ---------------------------------------------------------------------------------------------- |
| **권한 요청은 언제 하는가?**            | 기능을 실행하려는 맥락에서, `notDetermined`일 때만. 대화상자는 한 번뿐이라 일괄 요청은 피한다      |
| **거부된 권한을 다시 요청할 수 있는가?** | 없다. 설정 앱으로 안내(`openSettingsURLString`)하고, `restricted`는 사용자가 바꿀 수 없다         |
| **권한 상태를 시작 시 한 번만 읽으면?** | 설정 앱에서 바뀐 상태와 어긋난다. 기능 진입과 포그라운드 복귀 때 다시 읽고, 종료에 대비해 상태를 저장한다 |
| **선택한 사진만 허용을 고르면?**        | `.limited`: 고른 항목만 보이며 빈 목록·선택 변경(`PHPhotoLibraryChangeObserver`)을 처리한다        |
| **권한 없이 사진을 받으려면?**          | `PHPickerViewController`는 권한 없이 선택 항목만 전달한다                                       |
| **권한을 강요하는 UX가 왜 문제인가?**   | 심사 지침 5.1.1(iv) 위반. 대안 흐름을 제공해야 한다                                             |
| **토큰은 어디에 저장하는가?**           | Keychain(`WhenUnlockedThisDeviceOnly`). `UserDefaults`는 평문이라 부적합                        |

- 저장소 선택은 **unit05**, 알림 권한과 푸시 등록은 **unit09**, 샌드박스 경계는 **unit07**을 참고한다
