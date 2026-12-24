## 푸시 알림

앱이 꺼져 있으면 서버는 앱에 직접 연결할 수 없고, 앱도 서버를 폴링할 수 없다. 푸시 알림은 앱이 실행되고 있지 않아도 사용자에게 정보를 전달하는 **거의 유일한 수단**이며, 재방문율과 직결되는 만큼 대부분의 앱이 구현한다. 이 유닛은 로컬 알림과 원격 푸시의 차이, APNs를 거치는 전달 경로, 페이로드·헤더·확장(Service Extension), **알림 탭 시 화면 이동**, 그리고 **알림이 오지 않을 때 추적하는 순서**를 정리한다.

<br>

### 1. 로컬 알림 vs 원격 푸시

| **항목**          | **로컬 알림 (Local Notification)**              | **원격 푸시 (Remote Push Notification)**                 |
| ----------------- | ----------------------------------------------- | -------------------------------------------------------- |
| **발신 주체**     | **앱 자신** (기기 안에서 예약)                    | **서버** → APNs → 기기                                     |
| **네트워크**      | 불필요                                          | 필요 (APNs와의 지속 연결은 OS가 관리)                       |
| **트리거**        | 시간 간격, 특정 날짜·시각, 위치 진입·이탈           | 서버가 원하는 시점                                          |
| **데이터 출처**   | 앱이 이미 알고 있는 정보                          | 서버의 최신 정보                                            |
| **사전 준비**     | 권한 요청                                       | 권한 요청 + 디바이스 토큰 등록 + 서버·APNs 인증 구성          |
| **대표 사례**     | 알람, 리마인더, 미완료 작업 재알림                  | 채팅 메시지, 주문 상태 변경, 마케팅                          |

두 방식 모두 **`UNUserNotificationCenter`(UserNotifications 프레임워크)**로 권한·표시·탭 처리를 통일해서 다룬다. 시스템이 배너·사운드·배지를 표시하는 방식은 같고, 차이는 "누가 언제 만들었는가"뿐이다.

```swift
import UserNotifications

// 권한 요청: 알림 종류(배너·사운드·배지)를 지정
func requestNotificationPermission() async -> Bool {
    let center = UNUserNotificationCenter.current()
    let options: UNAuthorizationOptions = [.alert, .sound, .badge]
    return (try? await center.requestAuthorization(options: options)) ?? false
}

// 로컬 알림 예약: 30분 뒤 1회
func scheduleReminder(taskID: String, title: String) async throws {
    let content = UNMutableNotificationContent()
    content.title = title
    content.body = "아직 완료하지 않은 작업이 있어요."
    content.sound = .default
    content.userInfo = ["route": "task", "id": taskID]   // 탭 시 이동에 사용

    let trigger = UNTimeIntervalNotificationTrigger(timeInterval: 30 * 60, repeats: false)
    let request = UNNotificationRequest(identifier: "reminder-\(taskID)",
                                        content: content, trigger: trigger)
    try await UNUserNotificationCenter.current().add(request)
}
```

> 💡 같은 `identifier`로 다시 `add`하면 기존 예약이 **교체**된다. 작업마다 안정적인 식별자를 쓰면 중복 알림을 막고, `removePendingNotificationRequests(withIdentifiers:)`로 취소도 쉽다. 권한 요청 시점에 관한 UX 원칙은 unit10을 참고할 것.

<br>

### 2. 원격 푸시의 전달 경로

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-ios/unit09/apns-delivery-path.png" width="100%">

그림에서 볼 것은 **등록(①~③)과 발송(④~⑥)이 서로 다른 경로**라는 점이다. 앱은 APNs에서 토큰을 받아 서버에 맡기고, 서버는 그 토큰으로 APNs에 요청한다. 서버가 앱에 직접 보내는 길은 없다.

- 요청은 HTTP/2이고 `apns-topic`에 번들 ID를 넣는다. 서버 인증은 `.p8` 키로 만든 JWT 또는 인증서로 한다(7-3 참고)
- **토큰은 캐시하지 않는다.** 앱 실행마다 `registerForRemoteNotifications()`를 호출해 최신 값을 받고, 서버에 저장된 값과 다르면 다시 보낸다. 기기 백업 복원, 새 기기 설치, OS 재설치 때 새 토큰이 발급된다
- 사용자는 기기를 여러 개 가질 수 있으므로 서버는 **사용자 1명 : 토큰 N개**로 저장한다. 같은 토큰을 다른 앱에는 쓸 수 없다
- APNs는 **최선 노력(best-effort)** 전달이다. 중요한 상태 변경은 앱 실행 시 서버 조회로 보완해야 한다

```swift
final class AppDelegate: UIResponder, UIApplicationDelegate {
    func application(_ application: UIApplication,
                     didFinishLaunchingWithOptions launchOptions:
                        [UIApplication.LaunchOptionsKey: Any]?) -> Bool {
        UNUserNotificationCenter.current().delegate = self   // 반드시 실행 초기에 설정
        application.registerForRemoteNotifications()
        return true
    }

    func application(_ application: UIApplication,
                     didRegisterForRemoteNotificationsWithDeviceToken deviceToken: Data) {
        let token = deviceToken.map { String(format: "%02x", $0) }.joined()
        PushTokenSyncer.sendIfChanged(token)   // 서버에 사용자 ID와 함께 저장
    }

    func application(_ application: UIApplication,
                     didFailToRegisterForRemoteNotificationsWithError error: Error) {
        // 시뮬레이터, 네트워크 문제, 프로비저닝 프로파일에 Push 권한 없음 등 → 나중에 재시도
    }
}
```

> ⚠️ `registerForRemoteNotifications()`는 **권한 요청과 별개**다. 흔히 "권한을 거부하면 토큰도 없다"고 오해하지만, 알림 권한이 거부돼도 토큰은 발급되고 사일런트 푸시(4절)를 받을 수 있다. 반대로 토큰 등록 없이 권한만 받으면 원격 푸시는 오지 않는다. 두 단계를 모두 수행해야 한다.

<br>

### 3. 페이로드와 APNs 헤더

### 3-1. 페이로드

APNs 페이로드는 JSON이며, 시스템이 해석하는 `aps` 딕셔너리와 앱이 자유롭게 쓰는 **커스텀 키**로 구성된다. 크기 한계는 일반 알림 **4KB(4096바이트)**, VoIP 알림은 5KB(5120바이트)이다. 넘으면 APNs가 `413 PayloadTooLarge`로 거절한다.

```json
{
  "aps": {
    "alert": { "title": "주문 완료", "body": "주문 #123이 결제되었습니다." },
    "badge": 3,
    "sound": "default",
    "thread-id": "orders",
    "category": "ORDER_STATUS",
    "mutable-content": 1
  },
  "route": "order",
  "id": "123"
}
```

| **aps 키**            | **의미**                                                                 |
| --------------------- | ------------------------------------------------------------------------ |
| **alert**             | 배너에 표시할 제목·본문 (문자열 또는 딕셔너리)                               |
| **badge**             | 앱 아이콘 배지 숫자 (0이면 제거). 서버가 정확한 수를 계산해야 함               |
| **sound**             | 재생할 사운드 이름 (`default` 또는 번들 내 파일)                              |
| **content-available** | `1`이면 **사일런트 푸시**(4절)                                              |
| **mutable-content**   | `1`이면 **Notification Service Extension**(4절)이 표시 전에 내용을 수정      |
| **category**          | 알림에 붙일 액션 버튼 세트 식별자 (앱에서 미리 등록)                           |
| **thread-id**         | 같은 값끼리 알림 센터에서 그룹화                                             |

**4KB를 넘는 데이터는 이렇게 설계한다.**

1. 페이로드에는 `route`·`id` 같은 **식별자와 짧은 요약만** 넣고, 상세는 앱이 서버에서 조회한다
2. 이미지 같은 큰 첨부는 URL만 보내고, Service Extension에서 내려받아 붙인다(4절)
3. 조회·다운로드는 인증이 필요하므로 앱과 확장이 토큰을 함께 읽을 수 있어야 한다(App Group·Keychain 공유, unit07 참고). 확장의 시간 제한 안에 끝나지 않을 때 보여 줄 기본 문구도 페이로드에 넣어 둔다

### 3-2. APNs 요청 헤더

페이로드 바깥의 HTTP 헤더가 전달 방식을 정한다. 잘못 설정하면 오류가 나거나, 오류 없이 조용히 늦거나 사라진다.

| **헤더**             | **역할**                                                                | **잘못 설정하면**                                              |
| -------------------- | ----------------------------------------------------------------------- | -------------------------------------------------------------- |
| **apns-push-type**   | 페이로드의 종류 선언 (`alert`, `background`, `voip` 등)                   | 내용과 어긋나면 오류·지연·폐기. 누락 시 최신 기능이 동작하지 않을 수 있음 |
| **apns-priority**    | `10` 즉시(생략 시 기본값), `5` 기기 전력 고려, `1` 기기를 깨우지 않음       | `background`에 10을 쓰면 오류. 5·1은 묶여서 늦게 도착할 수 있음   |
| **apns-expiration**  | 만료 시각(UNIX 초). `0`이면 한 번만 시도하고 보관 안 함, 0이 아니면 그 시각까지 재시도·보관 | `0`이면 오프라인 기기가 유실. 너무 길면 지난 내용이 뒤늦게 도착   |
| **apns-collapse-id** | 같은 값의 알림을 하나로 병합 (64바이트 이하)                                | 다른 알림에 같은 값을 쓰면 서로 덮어씀. 64바이트 초과는 `BadCollapseId` |
| **apns-topic**       | 번들 ID (푸시 종류에 따라 접미사)                                         | 틀리면 `BadTopic`, 토큰과 안 맞으면 `DeviceTokenNotForTopic`     |

오프라인 기기에 대해 APNs는 알림을 **최대 30일**까지, `apns-expiration`이 허용하는 만큼 보관하고, **번들 ID당 한 건만** 저장한다(대개 최신 건). 그래서 "오프라인이었다가 켜면 쌓인 알림이 전부 온다"고 기대하면 안 된다. 같은 알림을 갱신하는 용도라면 `apns-collapse-id`로 병합하는 쪽이 의도에 맞다.

<br>

### 4. 사일런트 푸시와 Notification Service Extension

두 기능은 모두 "표시 전후에 앱 코드를 돌린다"는 점이 비슷해 보이지만 조건과 쓰임이 다르다.

| **항목**              | **사일런트 푸시**                                  | **Notification Service Extension**               |
| --------------------- | -------------------------------------------------- | ------------------------------------------------ |
| **목적**              | 사용자 모르게 앱 데이터 갱신                          | **표시되기 직전**에 알림 내용 수정                    |
| **aps 조건**          | `content-available: 1`만 (사용자에게 보이는 키 금지) | `mutable-content: 1` + **`alert` 필수**            |
| **헤더**              | `apns-push-type: background`, `apns-priority: 5`   | 일반 알림 (`alert`)                                 |
| **실행 위치**         | 메인 앱이 백그라운드에서 깨어남                       | 별도 프로세스(확장)                                  |
| **시간 제한**         | 30초 안에 완료 핸들러 호출                            | `didReceive`에 약 30초                            |
| **전달 보장**         | 없음. 시스템이 제한할 수 있음                          | 알림 자체는 표시됨(실패해도 원본)                     |

**사일런트 푸시**는 Background Modes의 Remote notifications를 켜야 하고 `application(_:didReceiveRemoteNotification:fetchCompletionHandler:)`로 전달된다. Apple은 **시간당 2~3건을 넘기지 말 것**을 권하며, 전달은 보장되지 않는다. 시스템이 전달을 미뤄 둔 사일런트 푸시는 새 푸시가 오면 이전 것을 버리고 **최신 1건만** 남으며, **사용자가 앱을 강제 종료하면 보류분이 버려진다.**

**Service Extension**은 `UNNotificationServiceExtension`을 상속한 별도 타깃이다. 이미지 첨부 다운로드, 본문 복호화, 다국어 처리처럼 **페이로드 4KB에 담기 어렵거나 서버가 평문으로 보내면 안 되는 것**을 표시 직전에 처리한다. 별도 프로세스라 메모리 한계가 낮고(unit03), 메인 앱과 데이터를 나누려면 App Group이 필요하다(unit07).

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-ios/unit09/service-extension-flow.png" width="100%">

그림에서 볼 것은 두 지점이다. 첫째, **`mutable-content`가 빠지거나 `alert`가 없으면 확장은 호출되지 않고** 원본이 그대로 표시된다(사일런트 푸시나 소리·배지만 있는 알림은 확장 대상이 아니다). 둘째, 약 30초 안에 끝내지 못하면 시스템이 `serviceExtensionTimeWillExpire()`를 호출하는데, 여기서 **지금까지 만든 내용으로 `contentHandler`를 불러야** 한다. 핸들러를 끝내 부르지 않으면 원본이 표시된다.

```swift
final class NotificationService: UNNotificationServiceExtension {
    private var contentHandler: ((UNNotificationContent) -> Void)?
    private var bestAttempt: UNMutableNotificationContent?

    override func didReceive(_ request: UNNotificationRequest,
        withContentHandler handler: @escaping (UNNotificationContent) -> Void) {
        contentHandler = handler
        let content = request.content.mutableCopy() as! UNMutableNotificationContent
        bestAttempt = content

        guard let s = content.userInfo["image"] as? String, let url = URL(string: s) else {
            return handler(content)
        }
        URLSession.shared.downloadTask(with: url) { tmp, _, _ in
            defer { handler(content) }            // 성공·실패 모두 반드시 호출
            guard let tmp else { return }
            let file = tmp.deletingLastPathComponent()
                .appendingPathComponent(url.lastPathComponent)  // 확장자가 있는 파일로 이동
            try? FileManager.default.moveItem(at: tmp, to: file)
            if let att = try? UNNotificationAttachment(identifier: "image", url: file) {
                content.attachments = [att]
            }
        }.resume()
    }

    override func serviceExtensionTimeWillExpire() {
        if let handler = contentHandler, let content = bestAttempt { handler(content) }
    }
}
```

> ⚠️ 흔한 오해는 "사일런트 푸시로 알림 문구를 바꿀 수 있다"는 것이다. 사일런트 푸시는 알림을 표시하지 않고, 표시되는 알림을 고치는 일은 `mutable-content`가 켜진 알림의 Service Extension만 한다. 사일런트 푸시는 "전달이 안 올 수도 있는 갱신 신호"로만 쓰고, 꼭 필요한 정보는 앱 실행 시 서버 조회로 보완한다.

<br>

### 5. 알림 수신 처리 — 포그라운드와 백그라운드

앱 상태에 따라 알림이 전달되는 경로가 다르다(앱 상태는 unit01 참고).

| **앱 상태**            | **시스템 동작**                                     | **앱에 전달되는 콜백**                                          |
| ---------------------- | --------------------------------------------------- | --------------------------------------------------------------- |
| **포그라운드(Active)** | 기본적으로 **배너를 표시하지 않음**                  | `willPresent` → 앱이 표시 여부를 결정                             |
| **백그라운드·Suspended** | 시스템이 배너·사운드·배지 표시                       | 사용자가 탭하면 `didReceive`                                      |
| **종료(Not Running)**  | 시스템이 배너 표시                                   | 탭하면 앱 실행 후 `didReceive` (delegate가 미리 설정돼 있어야 함)   |

```swift
extension AppDelegate: UNUserNotificationCenterDelegate {
    // 포그라운드에서 알림이 도착했을 때: 어떻게 표시할지 결정
    func userNotificationCenter(_ center: UNUserNotificationCenter,
                                willPresent notification: UNNotification) async
                                -> UNNotificationPresentationOptions {
        let info = notification.request.content.userInfo
        if info["route"] as? String == "chat",
           ChatScreenTracker.isViewing(roomID: info["id"] as? String) {
            return []                          // 보고 있는 채팅방의 알림은 표시하지 않음
        }
        return [.banner, .list, .sound]        // 그 외에는 배너 + 알림 센터 목록 + 소리
    }
}
```

> 💡 포그라운드에서 배너를 무조건 띄우면 사용자가 이미 보고 있는 화면의 알림까지 뜬다. `willPresent`에서 **현재 화면과 알림의 대상이 같은지** 판단해 표시를 생략하는 것이 채팅·알림 목록 화면의 기본 처리다.

<br>

### 6. 탭 시 화면 이동

### 6-1. 처리 흐름

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-ios/unit09/tap-routing.png" width="100%">

그림에서 볼 것은 **라우터의 분기 하나**다. 탭 시점에 화면이 준비됐다면 바로 이동하고, 아니라면 목적지를 `pending`에 보관했다가 준비된 뒤에 꺼낸다. 종료 상태에서 탭하면 이 순서로 흐른다.

```
t0  앱 종료 상태에서 주문 123 알림 탭 → 앱 실행
t1  didFinishLaunching: delegate 설정          pending = nil
t2  didReceive → router.handle(.order(123))
    coordinator가 아직 없음                     pending = .order(123)
t3  루트 화면·로그인 완료 → flushIfNeeded()     pending = nil, 주문 123으로 이동
```

```swift
// 안티패턴: 탭 즉시 뷰 컨트롤러를 만들어 push
func userNotificationCenter(_ center: UNUserNotificationCenter,
                            didReceive response: UNNotificationResponse) async {
    let id = response.notification.request.content.userInfo["id"] as? String ?? ""
    let vc = OrderDetailViewController(orderID: id)
    rootNav?.pushViewController(vc, animated: true)   // 종료 상태였다면 rootNav가 nil이거나 로그인 화면
}
```

```swift
// 개선: 딥링크 모델로 변환해 라우터에 위임, 준비 전이면 보관
enum DeepLink {
    case order(id: String)
    case chat(roomID: String)

    init?(userInfo: [AnyHashable: Any]) {
        guard let route = userInfo["route"] as? String,
              let id = userInfo["id"] as? String else { return nil }
        switch route {
        case "order": self = .order(id: id)
        case "chat":  self = .chat(roomID: id)
        default:      return nil
        }
    }
}

final class DeepLinkRouter {
    static let shared = DeepLinkRouter()
    private var pending: DeepLink?
    weak var coordinator: AppCoordinator?

    func handle(_ link: DeepLink) {
        guard let coordinator, coordinator.isReady else { pending = link; return }
        coordinator.navigate(to: link)
    }

    func flushIfNeeded() {                     // 루트 화면·로그인 완료 후 호출
        if let link = pending { pending = nil; handle(link) }
    }
}

extension AppDelegate {
    func userNotificationCenter(_ center: UNUserNotificationCenter,
                                didReceive response: UNNotificationResponse) async {
        let info = response.notification.request.content.userInfo
        if let link = DeepLink(userInfo: info) { DeepLinkRouter.shared.handle(link) }
    }
}
```

### 6-2. 놓치기 쉬운 경우

| **상황**              | **처리**                                                                                   |
| --------------------- | ------------------------------------------------------------------------------------------ |
| **종료 상태에서 탭**   | `didFinishLaunching`에서 delegate를 설정해야 시스템이 이어서 `didReceive`를 호출한다. 첫 화면 `viewDidLoad`에서 설정하면 놓침 |
| **로그인 전 진입**     | 인증이 필요한 화면이면 `pending`에 두고 로그인 완료 후 `flushIfNeeded()`                      |
| **탭 후 배지 정리**    | 해당 항목을 읽음 처리하고 서버 기준 수로 재계산해 `setBadgeCount`(iOS 16+)로 갱신              |
| **액션 버튼**          | `category`에 등록한 액션은 `response.actionIdentifier`로 구분해 화면 이동 없이 처리(예: "읽음") |

URL Scheme·Universal Link 진입(unit07)과 **같은 `DeepLink` 모델·라우터를 공유**하면 진입 경로가 늘어도 처리 코드는 하나로 유지된다. 라우터를 Coordinator에 연결하는 구조는 unit08을 참고한다.

<br>

### 7. 푸시가 오지 않을 때 추적하기

### 7-1. 점검 순서

앞 단계일수록 확인 비용이 싸고, 뒤 단계는 앞이 정상이어야 의미가 있다. 이 순서로 내려간다.

| **순서**      | **확인할 것**                                                         | **실패 징후**                                         |
| ------------- | --------------------------------------------------------------------- | ----------------------------------------------------- |
| **1. 권한**   | `getNotificationSettings()`의 허용 상태                                | 도착은 하지만 표시되지 않음 (사일런트 푸시는 도착)         |
| **2. 토큰**   | 앱이 토큰을 받았는가, 서버에 최신 값이 저장됐는가                       | `didFail...` 호출, 서버에 오래된 토큰                  |
| **3. 환경·인증** | 빌드의 `aps-environment`와 서버가 호출한 엔드포인트가 같은가, 키·인증서가 유효한가 | `BadDeviceToken`, 403 계열                       |
| **4. APNs 응답** | 서버 로그의 상태 코드와 `reason`                                     | 7-2 표                                                |
| **5. 요청 내용** | `apns-topic`, `push-type`, `priority`, `expiration`, 페이로드 크기·JSON | `BadTopic`, `PayloadTooLarge`, 지연·유실            |
| **6. 기기·앱 상태** | 포그라운드(`willPresent` 미구현), 확장 실패, 전력 상태, 강제 종료    | APNs는 200인데 사용자는 못 봄                          |

APNs가 200을 돌려줘도 **기기에 표시됐다는 뜻은 아니다.** 200은 APNs가 요청을 받았다는 뜻이므로, 4번까지 정상인데도 안 보이면 6번(기기 쪽)을 본다.

### 7-2. 응답 코드와 대응

| **코드·reason**                                  | **의미**                                              | **대응**                                          |
| ------------------------------------------------ | ----------------------------------------------------- | ------------------------------------------------- |
| **400 BadDeviceToken**                           | 토큰이 유효하지 않거나 **환경이 맞지 않음**              | 재시도 금지. 토큰과 환경(sandbox·production) 확인   |
| **400 DeviceTokenNotForTopic**                   | 토큰이 `apns-topic`의 앱 것이 아님                      | 재시도 금지. 번들 ID·토큰 매핑 확인                |
| **403 InvalidProviderToken · ExpiredProviderToken** | JWT가 잘못됐거나 오래됨                              | JWT 재생성(20~60분 주기)                           |
| **410 Unregistered**                             | 해당 토픽에서 토큰이 더 이상 활성 상태가 아님            | **서버에서 토큰 삭제**, 재시도 금지                 |
| **413 PayloadTooLarge**                          | 4KB(VoIP는 5KB) 초과                                   | ID만 보내고 조회하도록 변경 (3-1)                  |
| **429 TooManyRequests**                          | 같은 토큰에 연속 요청이 너무 많음                       | 지연 후 재시도                                     |
| **5xx**                                          | APNs 쪽 일시 장애                                      | 15분 뒤 백오프하며 재시도                           |

`410`은 오류 조건으로 치지 않는 **토큰 정리 신호**다. 반면 `BadDeviceToken` 같은 4xx는 발송 처리량을 낮추고, 오류가 많은 연결은 APNs가 끊는다. 그래서 410이 온 토큰은 즉시 지우고, 4xx를 재시도하지 않는 것이 서버의 필수 로직이다.

### 7-3. 환경과 인증 방식이 원인인 경우

- **sandbox ≠ production**: 서버 주소는 개발 `api.sandbox.push.apple.com`, 운영 `api.push.apple.com`이다. 앱 빌드의 `aps-environment`와 서버가 호출하는 환경이 다르면 `BadDeviceToken`이 난다. 예방책은 서버가 토큰을 저장할 때 **빌드 환경도 함께 저장**하고, 그 환경의 엔드포인트로만 보내는 것이다
- **키 범위**: 팀 범위 키는 sandbox 또는 production 중 한쪽으로 제한할 수 있고, Apple은 환경별로 다른 키를 쓰길 권한다

| **항목**       | **토큰 방식(.p8)**                                   | **인증서 방식(.p12)**                           |
| -------------- | ---------------------------------------------------- | ----------------------------------------------- |
| **인증**       | 요청마다 JWT를 실어 보냄(stateless)                    | TLS 클라이언트 인증서로 연결                       |
| **범위**       | 한 키로 팀의 여러 앱, 여러 서버에서 같은 토큰 사용 가능  | APNs가 인증서·제공자 정보를 조회해야 함(토큰 방식보다 느림) |
| **유지 관리**  | JWT를 20분 이상 60분 이하 간격으로 갱신                 | 인증서 만료 전에 교체                              |

서버 → APNs 인증은 토큰 기반(.p8 키)이 연결이 stateless라 더 빠르고, 한 키로 여러 서버·여러 앱에 보낼 수 있어 관리가 간단한 편이다. 인증서는 유효기간이 1년이라 만료 전에 갱신해야 하고, 토큰 방식은 JWT를 20~60분 간격으로 새로 만든다.

JWT는 **1시간이 지나면 거부**되고(`ExpiredProviderToken`), 같은 연결에서 20분 안에 다시 만들면 `TooManyProviderTokenUpdates`가 난다. 그래서 서버는 JWT를 캐시했다가 일정 주기로 갱신한다.

> 💡 개발 중 "내 기기에서는 되는데 배포 빌드에서는 안 된다"는 대부분 환경 불일치다. 환경은 코드가 아니라 **서명 구성과 서버 설정**이 정하므로, 코드를 아무리 봐도 원인이 나오지 않는다.

<br>

### 8. 면접·실무 체크포인트

| **질문**                                              | **핵심 답변**                                                                          |
| ----------------------------------------------------- | -------------------------------------------------------------------------------------- |
| **로컬 알림과 원격 푸시의 차이는?**                     | 발신 주체(앱 vs 서버)와 네트워크·토큰 필요 여부. 표시·탭 처리는 동일하게 `UNUserNotificationCenter` |
| **디바이스 토큰은 언제 서버에 보내는가?**                | 실행마다 등록하고 값이 바뀌면 재전송. 복원·새 기기·OS 재설치 때 새 토큰. 캐시하지 않음      |
| **사일런트 푸시와 Service Extension의 차이는?**         | 사일런트는 `content-available`로 데이터 갱신(보장 없음), 확장은 `mutable-content` + `alert`로 표시 직전 수정 |
| **4KB를 넘는 데이터는?**                                | ID만 보내고 앱이 조회. 큰 첨부는 확장에서 내려받음. 확장은 시간 제한이 있어 기본 문구 필요  |
| **푸시가 안 온다는 문의가 오면?**                       | 권한 → 토큰 → 환경·인증 → APNs 응답 → 요청 내용 → 기기 상태 순서로 점검                    |
| **410 Unregistered가 오면?**                            | 서버에서 토큰 삭제, 재시도 금지                                                         |
| **앱이 종료된 상태에서 탭하면?**                        | 실행 후 `didReceive` 호출. delegate를 `didFinishLaunching`에서 설정해야 놓치지 않고, 화면 준비 전이면 `pending`에 보관 |
