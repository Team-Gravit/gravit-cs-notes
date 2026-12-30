## 백그라운드 작업

사용자가 화면을 보고 있지 않을 때 실행되는 **백그라운드 작업**은 배터리와 메모리를 소모하기 때문에, 안드로이드는 버전이 올라갈수록 제약을 강화해 왔다. 작업의 성격에 따라 **WorkManager**, **포그라운드 서비스(Foreground Service)**, **AlarmManager** 중 하나를 골라야 하며, 그 선택 기준과 배터리 최적화(Doze·앱 대기 버킷)가 거는 제약을 이해하는 것이 이 유닛의 목표다.

<br>

### 1. 백그라운드 제약의 흐름

| **버전**         | **핵심 변경**                                                                                                   |
| ---------------- | --------------------------------------------------------------------------------------------------------------- |
| **6.0 (API 23)** | **Doze**·**앱 대기(App Standby)** 도입 — 기기를 방치하면 네트워크·작업·알람을 미룸                              |
| **8.0 (API 26)** | **백그라운드 실행 제한** — 백그라운드 앱의 `startService()` 금지, 암시적 브로드캐스트는 대부분(예외 목록 제외) 매니페스트 리시버로 받을 수 없음 |
| **12 (API 31)**  | 백그라운드에서 **포그라운드 서비스 시작 금지**(예외 있음)                                                       |

8.0의 제한은 기본적으로 `targetSdk`가 26 이상인 앱에 적용되고, 런타임에 `registerReceiver()`로 등록한 리시버는 암시적 브로드캐스트도 받을 수 있다. 9.0의 앱 대기 버킷은 5-2, 13~15의 포그라운드 서비스·알림 규칙은 4에서 다룬다.

흐름은 일관된다. "**사용자가 인지하지 못하는 작업은 시스템이 일괄 관리하고, 인지하는 작업만 앱이 직접 실행하라**"는 방향이다.

> 💡 면접에서 "백그라운드에서 서비스를 돌리면 되지 않나요?"라는 답은 API 26 이전 지식으로 취급된다. 현재 기준 답변은 "**미룰 수 있으면 WorkManager, 사용자가 보고 있어야 하면 포그라운드 서비스, 정확한 시각이면 AlarmManager**"다.

<br>

### 2. 선택 기준 — 어떤 도구를 쓸 것인가

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-aos/unit06/choose-tool.png" width="100%">

위에서부터 차례로 물어 본다. 두 질문에 모두 "아니오"이면 WorkManager가 기본값이다.

| **도구**             | **맞는 작업**                                             | **보장하는 것과 한계**                                             |
| -------------------- | --------------------------------------------------------- | ------------------------------------------------------------------ |
| **WorkManager**      | 지연 가능하지만 반드시 끝나야 하는 작업 (동기화, 로그 업로드) | **프로세스 종료·재부팅 후에도 실행**. 시각은 보장 안 함. 알림 노출 없음(expedited는 임시 알림 가능) |
| **포그라운드 서비스** | 사용자가 인지하는 즉시·장기 작업 (음악, 내비, 진행 중 업로드) | 즉시 실행, **알림 필수**. 프로세스가 죽으면 소멸. 미룰 수 있는 동기화에는 부적합 |
| **AlarmManager**     | 시각 기반 알림·리마인더                                   | 예약 시각에 앱을 깨움 (exact 또는 inexact). 긴 작업은 못 하며 주기적 데이터 동기화에는 부적합 |

<br>

### 3. WorkManager

**WorkManager**는 Jetpack 라이브러리로, 작업을 **내부 DB에 영속화**해 두고 시스템 스케줄러(JobScheduler)에 맞춰 실행한다. 앱이 죽거나 기기가 재부팅돼도 작업은 남아 있다가 실행된다.

### 3-1. 제약 조건과 재시도를 설정하는 이유

| **설정**                 | **동작**                                                                 | **왜 필요한가**                                              |
| ------------------------ | ------------------------------------------------------------------------ | ------------------------------------------------------------ |
| **Constraints**          | 네트워크 종류·충전·배터리·저장 공간 조건이 모두 맞을 때까지 실행을 보류. 실행 중 조건이 깨지면 중단했다가 조건이 다시 맞을 때 재시도 | 조건이 안 맞는 상태에서 돌리면 반드시 실패하거나, 배터리·데이터만 낭비한다 |
| **BackoffPolicy**        | `Result.retry()` 뒤 재시도 간격을 정함. 기본은 `EXPONENTIAL` 30초, 최소 10초 | 일시적 오류에 즉시 재시도하면 서버와 배터리에 부담만 준다. 간격을 늘려 회복 시간을 번다 |
| **`enqueueUniqueWork`**  | 같은 이름의 작업이 있으면 `KEEP`(무시)·`REPLACE`(교체)·`APPEND`(연결)로 처리 | 앱 시작마다 `enqueue`를 호출하는 코드에서 중복 예약을 막는다 |

간격은 `EXPONENTIAL`이면 매 재시도마다 2배, `LINEAR`이면 일정량씩 늘어난다. 지연은 몇 초 흔들릴 수 있지만 설정한 값보다 짧아지지는 않는다.

```
runAttemptCount 0 → IOException → retry()    (≈30초 뒤)
runAttemptCount 1 → IOException → retry()    (≈60초 뒤)
runAttemptCount 2 → IOException → retry()    (≈120초 뒤)
runAttemptCount 3 → IOException → failure()  (종료)
```

### 3-2. OneTime과 Periodic

| **구분**       | **OneTimeWorkRequest**       | **PeriodicWorkRequest**                                          |
| -------------- | ---------------------------- | ---------------------------------------------------------------- |
| **실행 횟수**  | 한 번                        | 주기마다 반복                                                    |
| **주기의 뜻**  | —                            | **반복 사이의 최소 간격**. 정확한 주기가 아니라 실행 창 안 어딘가에서 실행된다 |
| **시간 설정**  | `setInitialDelay`로 시작 지연 | 최소 **15분**. `flexInterval`로 주기 끝 구간만 실행 창으로 지정 가능 |

15분은 JobScheduler의 최소 주기와 같고, WorkManager가 그 위에서 돌기 때문에 이 하한을 그대로 따른다. 주기 작업에 제약 조건을 걸면 간격이 지나도 조건이 맞을 때까지 실행하지 않고, 조건이 오래 안 맞으면 그 회차는 밀리거나 건너뛴다.

**15분보다 짧거나 정확한 시각이 필요하면** WorkManager가 답이 아니다. Doze 중에는 JobScheduler가 멈춘다(5-1).

| **요구**                        | **대안**                                                       |
| ------------------------------- | -------------------------------------------------------------- |
| 앱이 떠 있는 동안 짧은 주기     | 코루틴 `delay`나 `Handler` (앱 프로세스가 살아 있을 때만 동작) |
| 정확한 시각                     | exact 알람 (5-3)                                               |
| 사용자가 인지하는 지속 작업     | 포그라운드 서비스 (4)                                          |

### 3-3. Worker 구현과 재시도 판단

```kotlin
class UploadLogsWorker(ctx: Context, params: WorkerParameters) :
    CoroutineWorker(ctx, params) {

    override suspend fun doWork(): Result {
        val path = inputData.getString("path")
            ?: return Result.failure()   // 입력 오류: 재시도 무의미
        return try {
            LogUploader.upload(File(path))   // suspend 함수
            Result.success()
        } catch (e: IOException) {   // 일시적 네트워크 오류
            if (runAttemptCount < 3) Result.retry()
            else Result.failure()
        }
    }
}
```

```kotlin
val constraints = Constraints.Builder()
    .setRequiredNetworkType(NetworkType.UNMETERED) // Wi-Fi
    .setRequiresBatteryNotLow(true)
    .build()

val request = OneTimeWorkRequestBuilder<UploadLogsWorker>()
    .setInputData(workDataOf("path" to logFile.path))
    .setConstraints(constraints)
    .setBackoffCriteria(BackoffPolicy.EXPONENTIAL, 30, TimeUnit.SECONDS)
    .build()

WorkManager.getInstance(context).enqueueUniqueWork(
    "upload-logs", ExistingWorkPolicy.KEEP, request
)
```

반환값은 오류의 성격으로 고른다.

| **반환**            | **쓰는 경우**                                              | **결과**                       |
| ------------------- | ---------------------------------------------------------- | ------------------------------ |
| **`success()`**     | 작업 완료                                                  | 종료                           |
| **`retry()`**       | **일시적 오류** — 타임아웃, 연결 끊김, 서버 5xx            | 백오프 간격 뒤 다시 실행       |
| **`failure()`**     | **영구적 오류** — 입력 누락, 인증 거부·잘못된 요청(4xx), 파싱 실패 | 종료. 다시 시도해도 결과가 같다 |

`retry()`를 반환하는 한 작업은 계속 재스케줄된다. 영구 오류에 `retry()`를 돌려주면 같은 실패가 끝없이 반복되며 배터리와 네트워크만 쓴다. 그래서 `runAttemptCount`로 상한을 두고, 상한을 넘으면 `failure()`로 끝낸다.

### 3-4. Expedited Work

`setExpedited()`는 사용자 요청에 가까운 짧은 작업(수 분 이내)을 바로 시작하게 한다 (WorkManager 2.7.0부터). 시스템은 앱 대기 버킷과 프로세스 중요도에 따라 **실행 시간 할당량(quota)**을 주고, 앱이 백그라운드에 있을 때만 이 할당량이 적용된다. 할당량이 소진됐을 때의 동작은 `OutOfQuotaPolicy`로 정한다.

| **정책**                                | **동작**                         |
| --------------------------------------- | -------------------------------- |
| `RUN_AS_NON_EXPEDITED_WORK_REQUEST`     | 일반 작업으로 강등해 실행        |
| `DROP_WORK_REQUEST`                     | 요청을 취소                      |

포그라운드 서비스는 할당량 때문이 아니라 호환성 때문에 등장한다. Android 12 미만에서는 expedited 작업이 포그라운드 서비스로 실행될 수 있어 Worker에 `getForegroundInfo()`를 구현해야 하며, 구현하지 않으면 구버전에서 런타임 오류가 난다.

> ⚠️ WorkManager는 "**언젠가 반드시**"를 보장하지, "**지금 당장**"을 보장하지 않는다. Doze 중에는 JobScheduler가 멈추고(5-1), 앱 대기 버킷이 낮으면 더 드물게 실행된다(5-2). 사용자가 버튼을 눌러 결과를 기다리는 작업에는 코루틴(`viewModelScope`)을 쓰고(6), WorkManager는 화면을 떠나도 완료돼야 하는 작업에 쓴다.

<br>

### 4. 포그라운드 서비스

**포그라운드 서비스**는 사용자에게 **알림으로 실행 사실을 노출**하는 대신, 시스템이 포그라운드 프로세스 수준의 우선순위를 부여해 종료를 거의 하지 않는 서비스다 (unit04 참고). 서비스 자체의 정의와 콜백은 unit01을 참고한다.

```kotlin
class MusicService : Service() {
    override fun onStartCommand(
        intent: Intent?, flags: Int, startId: Int
    ): Int {
        val notification = NotificationCompat
            .Builder(this, CHANNEL_ID)
            .setContentTitle("재생 중")
            .setSmallIcon(R.drawable.ic_play)
            .setOngoing(true)
            .build()

        // startForegroundService()로 시작했다면 여기서 바로 호출한다
        ServiceCompat.startForeground(
            this, NOTIFICATION_ID, notification,
            ServiceInfo.FOREGROUND_SERVICE_TYPE_MEDIA_PLAYBACK
        )
        return START_STICKY
    }

    override fun onBind(intent: Intent?): IBinder? = null
}
```

```xml
<!-- API 34+: 공통 권한 + 타입별 권한 + 타입 선언 -->
<uses-permission android:name="android.permission.FOREGROUND_SERVICE" />
<uses-permission
    android:name="android.permission.FOREGROUND_SERVICE_MEDIA_PLAYBACK" />
<service
    android:name=".MusicService"
    android:foregroundServiceType="mediaPlayback"
    android:exported="false" />
```

| **규칙**                | **적용 대상**                | **어기면**                                                             |
| ----------------------- | ---------------------------- | ---------------------------------------------------------------------- |
| **백그라운드에서 시작 금지** | API 31+ 타깃 앱           | `ForegroundServiceStartNotAllowedException`. 정확한 알람 등은 예외     |
| **`startForeground()` 호출** | `startForegroundService()`로 시작한 서비스 | 이 메서드는 서비스가 곧 `startForeground()`를 호출하겠다는 약속이므로 `onStartCommand()`에서 바로 호출한다 |
| **타입 선언과 권한**    | API 34+ 타깃 앱              | 타입별 권한이 없으면 `SecurityException`, 매니페스트에 없는 타입이면 `IllegalArgumentException` |
| **시간 제한**           | API 35+ 타깃, `dataSync`·`mediaProcessing` | 24시간 중 **총 6시간** 후 `onTimeout()` 호출              |

타입은 `mediaPlayback`·`location`·`dataSync`·`camera`·`microphone` 등이며, 타입에 따라 런타임 권한도 있어야 한다(예: `camera`는 `CAMERA`). 시간 제한은 타입별로 따로 집계되고 사용자가 앱을 포그라운드로 가져오면 초기화된다.

```kotlin
override fun onTimeout(startId: Int, fgsType: Int) {
    stopSelf()   // 몇 초 안에 멈추지 않으면 앱이 크래시한다
}
```

`onTimeout()`에서 `stopSelf()`를 부르지 않으면 시스템이 예외를 던져 앱이 종료된다. 이미 6시간을 다 쓴 상태에서 같은 타입을 시작하면 `ForegroundServiceStartNotAllowedException`이 나므로, 데이터 동기화는 WorkManager로 옮기는 것이 안전하다. 서비스의 콜백도 메인 스레드에서 실행되므로 실제 작업은 코루틴·스레드로 분리한다 (unit01 참고).

**알림 권한과의 관계**: Android 13부터 알림에는 런타임 권한 `POST_NOTIFICATIONS`가 필요하다 (unit10 참고). 사용자가 거부해도 포그라운드 서비스는 시작되지만 알림이 숨겨지므로, 알림이 항상 눈에 보인다고 가정하고 설계하지 않는다.

<br>

### 5. 배터리 최적화가 거는 제약

### 5-1. Doze

화면이 꺼진 채 기기가 정지 상태로 방치되면 **Doze**에 진입한다. 시스템은 주기적으로 짧은 **유지 관리 창(Maintenance Window)**을 열어 밀린 작업·동기화·알람을 한꺼번에 실행하고, 오래 방치될수록 창의 간격이 벌어진다.

| **대상**                              | **Doze 중 동작**                                           |
| ------------------------------------- | ---------------------------------------------------------- |
| **네트워크**                          | 접근 중단                                                  |
| **웨이크락**                          | 무시                                                       |
| **일반 알람** (`setExact()`·`setWindow()` 포함) | 다음 유지 관리 창으로 지연                       |
| **JobScheduler·WorkManager**          | 실행 안 됨 (WorkManager가 내부적으로 JobScheduler 사용)    |
| **`setAlarmClock()` 알람**            | 정상 발화 (시스템이 직전에 Doze를 해제)                    |

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-aos/unit06/doze-windows.png" width="100%">

그림에서 볼 것은 두 가지다. 창2 직후에 도착한 작업은 창3이 열릴 때까지 기다리고, 뒤로 갈수록 창 사이가 길어서 대기도 길어진다. 사용자가 기기를 움직이거나 화면을 켜거나 충전기를 연결하면 Doze가 풀리고 밀린 작업이 실행된다.

### 5-2. 앱 대기 버킷

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-aos/unit06/standby-buckets.png" width="100%">

Android 9(API 28)부터 시스템은 최근 사용 빈도로 앱을 버킷(Active → Working set → Frequent → Rare, Android 12부터 Restricted 추가)에 나누고, 버킷이 낮을수록 작업과 알람을 더 드물게 실행한다. 이 제한은 배터리를 쓰는 동안 적용되고 충전 중에는 풀린다.

**Restricted**는 제한이 가장 강한 버킷이다. Android 13 이상에서는 사용자가 8일(12·12L은 45일) 동안 상호작용하지 않으면 진입한다(예외 앱 있음). 이 버킷에서는 작업이 하루 한 번 10분짜리 묶음 세션에서만 돌고, 알람은 하루 1회이며, expedited 작업 할당량도 줄어든다. 다른 버킷과 달리 충전 중에도 제한이 적용된다(충전·유휴·비종량 네트워크이면 완화). 버킷은 시스템이 정하므로 앱이 조작하지 않고, 어느 버킷에서든 동작하도록 설계한다.

### 5-3. 정확한 알람과 예외 요청

정확한(exact) 알람은 시스템이 다른 요청과 쉽게 묶어 처리할 수 없고, 특히 절전 상태에서 울릴 때 배터리 비용이 크다. 그래서 알람 시계·캘린더처럼 정확한 시각이 핵심 기능일 때만 쓰고, 나머지는 `setWindow()` 같은 inexact 알람이나 WorkManager로 처리한다.

| **방법·권한**                         | **내용**                                                                         |
| ------------------------------------- | -------------------------------------------------------------------------------- |
| **`setExactAndAllowWhileIdle()`**     | Doze 중에도 울리지만 앱당 **9분에 한 번**보다 자주는 못 울린다 (`setAndAllowWhileIdle()`도 같다) |
| **`SCHEDULE_EXACT_ALARM`** (API 31+)  | 사용자가 설정에서 허용해야 한다. Android 14 이상 기기에 새로 설치한 타깃 API 33+ 앱은 대부분 기본적으로 거부 상태다. 권한이 철회되면 앱이 종료되고 예약된 정확한 알람이 취소되므로 `canScheduleExactAlarms()`로 확인 |
| **`USE_EXACT_ALARM`** (API 33+)       | 자동 부여되고 사용자가 철회할 수 없지만, 허용 용도가 제한적이며 Play 정책 대상 |

**배터리 최적화 제외 요청**(`REQUEST_IGNORE_BATTERY_OPTIMIZATIONS`)은 Play 정책상 Doze·대기 모드가 앱의 핵심 기능을 깨뜨릴 때만 허용된다. FCM으로 해결되는 메신저는 해당하지 않고, FCM을 쓸 수 없는 경우나 안전 앱·자동화 앱·주변기기 상시 연결 앱 같은 용도가 인정된다.

> 💡 FCM의 `RemoteNotification` 메시지는 사용자에게 바로 보여야 하는 알림용이다. Doze나 앱 대기 중에도 전달되고 앱에 잠시 네트워크 접근이 열린다. 폴링을 대체하는 데이터 동기화용 푸시는 `BackgroundSync` 메시지를 쓰며, 이 메시지는 지연되거나 제한될 수 있다. "주기적으로 서버를 확인하는 서비스"를 설계하기 전에 서버 푸시로 뒤집을 수 없는지 먼저 검토한다.

<br>

### 6. 앱이 살아 있는 동안의 작업 — 코루틴

사용자가 결과를 기다리는 작업은 `viewModelScope`의 코루틴으로 처리한다. 이 작업은 프로세스와 함께 사라지므로 화면을 떠나도 끝나야 하는 작업만 WorkManager가 맡는다. 블로킹 호출은 메인 스레드를 막지 않도록 IO 디스패처로 옮겨 실행한다. 디스패처 선택 기준, 병렬 실행과 예외 전파, `CancellationException` 처리는 lang-kotlin unit02·03을 참고한다.

<br>

### 7. 정리 — 면접·실무 체크포인트

| **질문**                                              | **핵심 답변**                                                                                       |
| ----------------------------------------------------- | --------------------------------------------------------------------------------------------------- |
| **WorkManager와 포그라운드 서비스 선택 기준은?**      | **지연 가능·완료 보장**이면 WorkManager, **사용자가 인지하는 즉시·장기 작업**이면 포그라운드 서비스 |
| **`retry()`와 `failure()`는 어떻게 가르나?**          | 일시적 오류는 `retry()`(백오프), 영구적 오류는 `failure()`. `runAttemptCount`로 상한을 둔다         |
| **PeriodicWork의 한계와 대안은?**                     | 최소 15분이며 정확한 주기가 아니다. 더 짧거나 정확해야 하면 exact 알람·포그라운드 서비스            |
| **포그라운드 서비스의 필수 요소는?**                  | 알림, `FOREGROUND_SERVICE` 권한, **API 34+ 타입 선언과 타입별 권한**                                |

프로세스 우선순위와 ANR은 **unit04**, 백그라운드 작업 결과를 저장하는 방법은 **unit07**, 알림·권한은 **unit10**을 참고할 것.
