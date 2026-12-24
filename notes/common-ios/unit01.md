## 앱 생명주기와 상태 전이

iOS 앱은 사용자가 홈으로 나가거나 전화를 받는 순간 시스템에 의해 **실행 상태가 강제로 바뀌며**, 개발자는 그 전이 시점에 맞춰 저장·정리·재개 작업을 배치해야 한다. 이 유닛에서는 앱의 5개 상태와 전이 흐름, 실행(launch) 시점에 할 일과 피할 일, 백그라운드에서 작업을 이어 가는 방법, iOS 13 이후 **AppDelegate와 SceneDelegate로 역할이 나뉜 이유**를 정리한다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-ios/unit01/state-transitions.png" width="100%">

<br>

### 1. 왜 앱 생명주기를 알아야 하는가

- iOS는 포그라운드 앱 하나에 자원을 집중하므로, 백그라운드로 내려간 앱은 **언제든 정지(Suspended)되거나 종료**될 수 있음
- 사용자 입력 중인 데이터, 진행 중인 네트워크 요청, 타이머 등을 **어느 시점에 저장하고 정리할지**는 전적으로 생명주기 콜백에 달려 있음

> 💡 iOS 앱은 안드로이드와 달리 "백그라운드에서 계속 동작하는 앱"이 예외적이다. 기본값은 **백그라운드 진입 후 짧은 유예 시간 뒤 정지**이며, 오디오 재생·위치 추적 등 명시적으로 백그라운드 모드를 선언한 앱만 계속 실행된다.

<br>

### 2. 앱의 5개 상태

| **상태**          | **의미**                                                              | **코드 실행**   |
| ----------------- | --------------------------------------------------------------------- | --------------- |
| **Not Running**   | 아직 실행되지 않았거나 시스템·사용자에 의해 종료됨                    | 없음            |
| **Inactive**      | 포그라운드에 있지만 이벤트를 받지 않음 (전화 수신, 앱 전환 중, 제어 센터 노출 등). 화면은 보임 | **실행 중**     |
| **Active**        | 포그라운드에서 이벤트를 정상적으로 받음. 화면이 보임                  | **실행 중**     |
| **Background**    | 화면에서 사라졌지만 잠시 코드가 실행됨                                | **제한적 실행** |
| **Suspended**     | 메모리에는 남아 있지만 코드가 실행되지 않음                           | **없음**        |

- Inactive는 대개 **Active와 Background 사이를 지나가는 짧은 순간**이지만, 전화 수신·알림 센터 노출처럼 사용자가 머무는 경우도 있음
- `UIApplication.State`에는 `active`·`inactive`·`background` 세 값만 있음. Not Running과 Suspended는 **앱 코드가 실행되지 않으므로** 앱이 스스로 관찰할 수 없기 때문임
- Suspended 상태의 앱은 시스템이 메모리가 부족하면 **아무 통보 없이 종료**함 (unit03 참고)

<br>

### 3. 상태 전이 흐름

**앱 실행 → 활성화**

1. 시스템이 프로세스를 만들고 `application(_:didFinishLaunchingWithOptions:)`를 호출함
2. 씬(Scene)이 연결되며 `scene(_:willConnectTo:options:)`에서 윈도우와 루트 뷰 컨트롤러를 구성함
3. `sceneWillEnterForeground` → `sceneDidBecomeActive` 순으로 호출되어 Active가 됨

**홈 이동 → 백그라운드**

1. `sceneWillResignActive`가 호출되어 Inactive가 됨 (타이머 일시 정지, 게임 멈춤 등)
2. `sceneDidEnterBackground`가 호출되어 Background가 됨 (**데이터 저장, 민감 화면 가리기**)
3. 유예 시간이 지나면 Suspended로 넘어가며, 이 시점에는 어떤 콜백도 오지 않음

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-ios/unit01/background-timeline.png" width="100%">

저장 코드를 ④ 쪽(`applicationWillTerminate`)에만 두면 ③ 이후 종료 때 호출된다는 보장이 없어 데이터가 사라질 수 있다. 이 메서드는 약 5초 안에 반환해야 하고, 백그라운드 실행을 지원하는 앱에서는 사용자가 앱을 끝내도 보통 호출되지 않는다. 백그라운드에서 아직 정지되지 않은 앱을 시스템이 종료해야 할 때 호출될 수 있다.

> ⚠️ 저장은 **정지되기 전에 코드를 실행할 수 있는** `sceneDidEnterBackground`(또는 `applicationDidEnterBackground`)에서 끝낸다. `applicationDidEnterBackground` 문서는 이 메서드가 약 5초 안에 반환해야 한다고 밝히므로, 더 걸리는 작업은 6절의 방법으로 시간을 요청한다.

<br>

### 4. 실행(launch)과 didFinishLaunching

**실행 유형**

| **유형**           | **프로세스**              | **특징**                                                    |
| ------------------ | ------------------------- | ----------------------------------------------------------- |
| **Cold launch**    | 새로 시작                 | 부팅 직후이거나 메모리에서 밀려난 뒤의 실행. 가장 느림       |
| **Warm launch**    | 새로 시작                 | cold 조건이 아닌 일반 launch                                |
| **Resume**         | 이미 살아 있음 (정지 포함) | `didFinishLaunching` 없이 `sceneWillEnterForeground`로 복귀. 가장 빠름 |

launch는 프로세스를 새로 시작하는 것이고 resume은 살아 있는 프로세스를 되살리는 것이어서, 최적화 대상도 다르다. 실행 시간 최적화는 launch에서 **첫 화면이 그려질 때까지의 시간**을 줄이는 일이다.

**didFinishLaunching에서 할 일과 미룰 일**

| **구분**                | **작업**                                           | **이유**                                          |
| ----------------------- | -------------------------------------------------- | ------------------------------------------------- |
| **지금 한다**           | 첫 화면을 구성하는 데 필요한 최소 설정             | 첫 프레임이 늦어지면 종료 대상이 됨 (아래 watchdog) |
| **첫 사용 시로 미룬다** | 영속 저장소, 위치 서비스 등 화면과 무관한 기능 초기화 | 쓰지 않는 사용자에게는 비용만 듦                  |
| **백그라운드 큐로 보낸다** | 데이터 동기화, 네트워크 호출                       | 메인 스레드를 막지 않음                           |

**워치독(watchdog)**: OS는 실행 시간과 응답성을 감시하다가 응답하지 않는 앱을 종료한다. 크래시 리포트에는 종료 코드 `0x8badf00d`로 남고, 허용 시간 안에 첫 프레임을 그리지 못하면 `scene-create`로 기록된다. 동기 네트워크, 큰 JSON 처리, 큰 Core Data 저장소의 동기 경량 마이그레이션이 대표적인 원인이다. Apple 문서는 일반 한도를 정해 두지 않았고, 예시 리포트의 허용 시간이 19.97초(wall clock)일 뿐이므로 특정 초에 기대지 말고 launch 경로의 일을 줄여야 한다.

**측정과 트레이드오프**

- 측정: 개발 중 프로파일링과 실사용 데이터로 첫 프레임까지의 시간을 재서, 느린 구간부터 줄인다
- 미루면 비용이 **첫 사용 시점으로 옮겨 간다**. 그 화면 진입이 느려질 수 있고, 비동기로 분리한 초기화는 끝나기 전에 접근하는 경우를 처리해야 한다

<br>

### 5. AppDelegate와 SceneDelegate의 역할 분리

iOS 12까지는 AppDelegate 하나가 **프로세스 생명주기와 UI 생명주기를 모두** 담당했다. iOS 13에서 iPadOS 멀티 윈도우가 도입되며 **한 프로세스가 여러 UI 인스턴스(씬)를 가질 수 있게 되었고**, UI 생명주기가 SceneDelegate로 분리되었다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-ios/unit01/delegate-split.png" width="100%">

| **항목**          | **AppDelegate**                                          | **SceneDelegate**                                           |
| ----------------- | -------------------------------------------------------- | ----------------------------------------------------------- |
| **단위**          | **프로세스** (앱당 1개)                                   | **UI 인스턴스(씬)** (여러 개 가능)                          |
| **시작 콜백**     | `didFinishLaunchingWithOptions`                          | `scene(_:willConnectTo:options:)`                           |
| **상태 전이**     | (iOS 13 이상에서는 씬으로 위임)                            | `sceneDidBecomeActive`, `sceneWillResignActive`, `sceneDidEnterBackground`, `sceneWillEnterForeground` |
| **종료·정리**     | `applicationWillTerminate`, `didDiscardSceneSessions`    | `sceneDidDisconnect`                                        |
| **적합한 작업**   | SDK 초기화, 푸시 토큰 등록(unit09), 전역 의존성 구성      | 윈도우 생성, 딥링크 처리(unit07), 화면 상태 저장·복원        |

- 씬을 사용하는 앱에서는 AppDelegate의 `applicationDidBecomeActive` 같은 UI 관련 콜백이 **호출되지 않고** SceneDelegate의 대응 메서드가 대신 호출됨
- `sceneDidDisconnect`는 사용자가 앱 전환기에서 씬을 닫거나 시스템이 자원을 회수할 때 호출되며, 프로세스 종료를 뜻하지는 않음. 백그라운드 진입 뒤에도 올 수 있음
- 씬 전이는 `UIScene.didEnterBackgroundNotification` 같은 `NotificationCenter` 알림으로도 관찰할 수 있어, 뷰 컨트롤러나 뷰모델이 델리게이트 없이 대응할 수 있음

```swift
final class SceneDelegate: UIResponder, UIWindowSceneDelegate {
    var window: UIWindow?

    func scene(_ scene: UIScene, willConnectTo session: UISceneSession,
               options connectionOptions: UIScene.ConnectionOptions) {
        guard let windowScene = scene as? UIWindowScene else { return }
        let window = UIWindow(windowScene: windowScene)
        window.rootViewController = UINavigationController(
            rootViewController: HomeViewController())
        window.makeKeyAndVisible()
        self.window = window
    }

    func sceneWillResignActive(_ scene: UIScene) {
        GameClock.shared.pause()          // Inactive: 타이머·게임 루프 정지
    }

    func sceneDidEnterBackground(_ scene: UIScene) {
        DraftStore.shared.saveAll()       // Background: 저장, 민감 화면 가리기
        PrivacyCover.show(in: window)
    }

    func sceneWillEnterForeground(_ scene: UIScene) {
        PrivacyCover.hide()
        SessionRefresher.refreshIfNeeded()   // 토큰 만료 확인 등
    }

    func sceneDidBecomeActive(_ scene: UIScene) {
        GameClock.shared.resume()
    }
}
```

> 💡 SwiftUI 앱은 `@main struct`의 `App` 프로토콜이 이 역할을 대신하며, `@Environment(\.scenePhase)`로 `active`·`inactive`·`background` 전이를 관찰한다. 필요하면 `@UIApplicationDelegateAdaptor`로 AppDelegate를 붙여 푸시 등록 같은 프로세스 단위 작업을 처리한다.

<br>

### 6. 백그라운드에서 작업 이어 가기

사용자가 앱을 보고 있지 않아도 일을 해야 할 때는 작업 성격에 따라 방법이 갈린다.

| **방법**                      | **적합한 작업**                                  | **실행 시간·시점**                                     |
| ----------------------------- | ------------------------------------------------ | ------------------------------------------------------ |
| **`beginBackgroundTask`**     | 백그라운드로 가는 순간 끝내야 하는 짧은 작업 (저장·전송 마무리) | 진입 직후 시작. 제한된 시간 (`backgroundTimeRemaining`로 확인) |
| **백그라운드 `URLSession`**   | 시간이 걸리는 다운로드·업로드                    | 오래 걸리는 전송용 (unit06 참고)                        |
| **`BGAppRefreshTask`**        | 짧은 콘텐츠 갱신                                 | 시스템이 시점 결정, 최대 30초                           |
| **`BGProcessingTask`**        | 오래 걸리는 정리·데이터베이스 유지보수           | 시스템이 시점 결정. 충전 중인 밤처럼 활동이 적은 때를 노려 예약 가능 |
| **Silent Push**               | 서버가 알려야 갱신할 콘텐츠 (unit09)             | 전달 후 30초 안에 완료 처리. 시간당 3회를 넘기면 제한   |
| **Background Modes**          | 오디오 재생, 위치 추적처럼 계속 실행돼야 하는 기능 | 선언한 기능이 동작하는 동안 실행                        |

**beginBackgroundTask**: 아래 코드는 백그라운드로 내려가는 순간 업로드를 마무리하도록 시간을 요청한다. Apple 문서는 확보 가능한 시간을 고정값으로 밝히지 않고 `backgroundTimeRemaining`으로 조회하라고 안내한다.

```swift
var taskID: UIBackgroundTaskIdentifier = .invalid

func sceneDidEnterBackground(_ scene: UIScene) {
    taskID = UIApplication.shared.beginBackgroundTask(withName: "flushUpload") {
        // 만료 핸들러: 시간이 다 되면 반드시 종료를 알려야 함
        UIApplication.shared.endBackgroundTask(self.taskID)
        self.taskID = .invalid
    }
    Uploader.shared.flush {
        UIApplication.shared.endBackgroundTask(self.taskID)
        self.taskID = .invalid
    }
}
```

> ⚠️ `beginBackgroundTask`를 호출하고 `endBackgroundTask`를 빠뜨리면 시스템이 앱을 **강제 종료**한다. 만료 핸들러에서도 반드시 종료를 호출해야 한다.

**예약한 작업이 정시에 실행되지 않는 이유**

- `BGTaskScheduler`의 `earliestBeginDate`는 **하한**일 뿐이다. 그 시각 전에는 시작하지 않는다는 뜻이고, 그 시각에 시작한다는 보장은 아니다
- 시점은 시스템이 정한다. Apple 문서는 예약부터 실행까지 **몇 시간이 걸릴 수 있다**고 안내하며, 판단 기준을 구체적으로 공개하지는 않는다
- Silent Push도 같다. 시스템은 이를 낮은 우선순위로 다루고 전달을 보장하지 않으며, 과도하면 제한한다. 앱이 강제 종료되면 대기 중이던 알림은 버려진다
- 그래서 갱신이 **꼭 제때** 필요한 기능은 이 방식에 의존하지 말고, 앱이 포그라운드로 돌아올 때 최신 상태를 다시 가져오도록 설계한다

<br>

### 7. 면접·실무 체크포인트

| **질문**                                              | **핵심 답변**                                                                 |
| ----------------------------------------------------- | ----------------------------------------------------------------------------- |
| **앱의 5개 상태는?**                                  | Not Running · Inactive · Active · Background · Suspended                       |
| **홈 버튼을 누르면 호출되는 콜백 순서는?**             | `sceneWillResignActive` → `sceneDidEnterBackground` → (유예 후) Suspended      |
| **데이터 저장은 어디에?**                             | `sceneDidEnterBackground`. `applicationWillTerminate`는 호출되지 않을 수 있음   |
| **Cold와 Warm launch의 차이는?**                      | 둘 다 프로세스를 새로 시작. 부팅 직후·메모리에서 밀려난 뒤가 cold. 프로세스가 살아 있으면 resume |
| **launch에서 무거운 일을 하면?**                      | 메인 스레드가 막혀 첫 프레임이 늦어지고 워치독이 앱을 종료 (`0x8badf00d`)       |
| **AppDelegate와 SceneDelegate를 나눈 이유는?**         | 한 프로세스가 여러 UI 인스턴스를 가질 수 있어 **프로세스 단위와 UI 단위를 분리**  |
| **BGTaskScheduler로 정시 실행을 보장할 수 있나?**      | 없음. `earliestBeginDate`는 하한이고 시점은 시스템이 결정                      |
| **Suspended에서 종료되면 앱은 알 수 있는가?**           | 알 수 없음. 다음 실행은 `didFinishLaunching`부터 다시 시작됨                    |

- 씬 전이에 맞춘 뷰 컨트롤러 단위의 작업 배치는 **unit02(뷰 컨트롤러 생명주기)**, 백그라운드 종료·메모리 경고·종료 후 화면 복원은 **unit03**을 참고할 것
