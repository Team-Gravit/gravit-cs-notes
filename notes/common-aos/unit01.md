## 4대 컴포넌트와 인텐트

안드로이드 앱은 하나의 `main()`에서 출발하지 않고, 시스템이 필요할 때 깨우는 **4대 컴포넌트(Activity·Service·BroadcastReceiver·ContentProvider)**의 조합으로 동작한다. 컴포넌트를 실행하고 서로 연결하는 메시지 객체가 **인텐트(Intent)**이며, 이 구조를 이해해야 생명주기·프로세스 수명·보안 등 이후 모든 개념이 자연스럽게 이어진다.

<br>

### 1. 안드로이드 앱 구조의 특징

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-aos/unit01/component-entry.png" width="100%">

- 앱에는 단일 진입점이 없다. 매니페스트(`AndroidManifest.xml`)에 등록된 컴포넌트를 **시스템이 직접 인스턴스화**한다
- 컴포넌트는 앱 **밖**에서도 실행된다. 다른 앱이 카메라 액티비티를 띄우거나, 시스템이 부팅 완료 브로드캐스트를 보내는 식이다
- 호출자는 상대 컴포넌트의 객체를 만들 수도, 참조할 수도 없다. 다른 앱의 컴포넌트는 **다른 프로세스**에 있고 그 인스턴스는 시스템이 만들기 때문이다
- 그래서 "이런 일을 해달라"는 요청을 직렬화 가능한 메시지, 곧 **인텐트**로 시스템에 맡기고, 시스템이 대상을 찾아 프로세스를 띄우고 콜백을 호출한다

> 💡 "앱의 진입점이 어디인가"라는 질문에 `MainActivity`라고만 답하면 부족하다. **런처 인텐트(`MAIN` + `LAUNCHER`)를 받는 액티비티**가 진입점일 뿐, 브로드캐스트나 서비스 시작으로도 프로세스가 생성될 수 있다고 설명해야 한다.

<br>

### 2. 4대 컴포넌트

| **컴포넌트**          | **역할**             | **콜백 스레드**                                    |
| --------------------- | -------------------- | -------------------------------------------------- |
| **Activity**          | 화면·사용자 상호작용 | 메인                                               |
| **Service**           | UI 없는 장기 작업    | 메인                                               |
| **BroadcastReceiver** | 이벤트 수신          | 메인 (`onReceive`)                                 |
| **ContentProvider**   | 데이터 공유          | `onCreate`는 메인, 데이터 접근 메서드는 여러 스레드 |

네 컴포넌트 모두 매니페스트에 선언하는 것이 기본이다. 리시버만 코드(`registerReceiver`)로도 등록할 수 있다.

> ⚠️ Service와 BroadcastReceiver는 이름 때문에 "백그라운드 스레드에서 돈다"고 오해하기 쉽다. 서비스는 UI가 없을 뿐 별도 스레드나 프로세스를 만들지 않으므로, 네트워크·DB 작업은 직접 코루틴이나 별도 스레드로 넘겨야 한다.

<br>

### 2-1. 액티비티(Activity)

사용자와 상호작용하는 **하나의 화면**을 담당한다. 시스템은 액티비티를 **백 스택(Back Stack)**으로 관리하며, 뒤로 가기를 누르면 스택 상단의 액티비티가 제거된다. 스택이 태스크 단위로 묶이는 방식은 §4에서 다룬다.

- 매니페스트에 `<activity>`로 선언해야 하며, 선언되지 않은 액티비티를 시작하면 `ActivityNotFoundException`이 발생한다
- 화면 전환·구성 변경마다 생명주기 콜백이 호출된다 (unit02 참고)

<br>

### 2-2. 서비스(Service)

UI 없이 **백그라운드에서 오래 걸리는 작업**을 수행한다.

| **종류**                   | **시작 → 종료**                                          | **대표 용도**         |
| -------------------------- | -------------------------------------------------------- | --------------------- |
| **시작된 서비스(Started)** | `startService()` → `stopSelf()` 또는 `stopService()`     | 파일 다운로드, 업로드 |
| **바인드 서비스(Bound)**   | `bindService()` → 모든 클라이언트가 `unbindService()`    | 음악 재생 제어, IPC   |
| **포그라운드 서비스**      | `startForegroundService()` → 알림 표시 필수, 명시적 중지 | 내비게이션, 음악 재생 |

- targetSdk 26(Android 8.0) 이상인 앱은 백그라운드 상태에서 `startService()`로 서비스를 시작할 수 없다(일시 예외 있음). 대안은 `WorkManager`다. targetSdk 31 이상이면 백그라운드에서 포그라운드 서비스를 시작하는 것도 대부분 막힌다
- 포그라운드 서비스의 시작 조건과 대안은 unit06에서 다룬다

<br>

### 2-3. 브로드캐스트 리시버(BroadcastReceiver)

시스템이나 다른 앱이 보내는 **이벤트(브로드캐스트)를 수신**하는 컴포넌트다. 배터리 부족, 네트워크 변경, 부팅 완료 등이 대표적이다. 등록 방식에 따라 **수명**이 다르다.

| **항목**           | **매니페스트 선언**                     | **코드 등록(`registerReceiver`)**             |
| ------------------ | --------------------------------------- | --------------------------------------------- |
| **수신 가능 시점** | 설치 직후부터. 앱이 안 떠 있어도 수신   | 등록 ~ `unregisterReceiver`, 또는 context 소멸 |
| **앱이 꺼져 있으면** | 시스템이 앱 프로세스를 띄워 전달      | 수신하지 못함                                 |
| **쓰는 곳**        | 앱이 실행 중이 아니어도 받아야 하는 이벤트 | 화면이 떠 있는 동안만 필요한 이벤트          |

```kotlin
// 코드 등록: 받는 동안만 등록하고 반드시 해제한다
override fun onStart() {
    super.onStart()
    ContextCompat.registerReceiver(
        this, receiver, IntentFilter(Intent.ACTION_BATTERY_LOW),
        ContextCompat.RECEIVER_EXPORTED, // 시스템 브로드캐스트 수신
    )
}
override fun onStop() {
    super.onStop()
    unregisterReceiver(receiver) // 안 하면 context를 붙든 채 누수 (unit05 참고)
}
```

**Android 8.0의 암시적 브로드캐스트 제한**

- 대상 SDK 26 이상이면 특정 앱을 겨냥하지 않은(암시적) 브로드캐스트는 대부분 매니페스트로 받을 수 없다
- 이유: 같은 브로드캐스트를 매니페스트에 선언한 앱이 많으면, 이벤트 하나에 시스템이 수많은 앱을 한꺼번에 띄워 성능과 배터리에 큰 부담이 되기 때문이다
- 대안: 앱이 실행 중일 때 쓰는 **코드 등록**, 또는 예약 작업(WorkManager, unit06 참고)
- 예외: 부팅 완료(`BOOT_COMPLETED`), 로케일 변경, 시간 변경처럼 드물게 오거나 대체 수단이 없는 일부 브로드캐스트는 계속 매니페스트로 받을 수 있다

**`onReceive()`에서 오래 걸리는 일**

- `onReceive()`는 메인 스레드에서 실행되므로 오래 걸리면 화면이 멈추고 ANR이 난다 (unit04 참고)
- 해결책은 스레드를 띄우는 것으로 끝나지 않는다. 매니페스트 리시버만 있는 프로세스는 `onReceive()`가 끝나면 시스템이 종료할 수 있어, 만든 스레드가 도중에 죽는다
- 짧은 작업은 `goAsync()`로 브로드캐스트를 연장한다. 그래도 **10초 안에** 끝내야 한다
- 그보다 긴 작업은 예약 작업(WorkManager 등)으로 넘긴다

```kotlin
override fun onReceive(context: Context, intent: Intent) {
    val pending = goAsync() // onReceive 반환 후에도 브로드캐스트 유지
    CoroutineScope(Dispatchers.Default).launch {
        try { saveToDb(intent) } finally { pending.finish() }
    }
}
```

<br>

### 2-4. 콘텐츠 프로바이더(ContentProvider)

앱의 데이터를 **다른 앱에 표준화된 URI 인터페이스로 공개**하는 컴포넌트다. 연락처, 미디어 저장소가 대표적이며, `content://authority/path` 형태의 URI로 접근한다.

- `query()`, `insert()`, `update()`, `delete()` 등 CRUD 메서드를 구현하며, 내부 저장소는 보통 SQLite(Room)다. 밖에서는 테이블처럼 보이지만 내부 구현은 자유다
- 데이터 접근 메서드는 여러 스레드가 동시에 호출할 수 있으므로 스레드 안전해야 한다
- 앱 프로세스가 시작될 때 `Application.onCreate()`보다 먼저 초기화되므로, 라이브러리 초기화 용도(`App Startup`)로도 활용된다

**파일·인텐트 대신 프로바이더를 쓰는 이유**

| **공유 방식**              | **접근 제어**                                      | **한계**                                  |
| -------------------------- | -------------------------------------------------- | ----------------------------------------- |
| **외부 저장소 파일**       | 파일 시스템 권한에 묶여 다른 앱이 읽을 수 있다     | 읽기·쓰기를 앱 단위로 통제할 수 없다      |
| **인텐트 엑스트라**        | 받는 쪽에 값을 통째로 복사해 넘긴다                | 큰 데이터·계속 바뀌는 데이터에 부적합     |
| **ContentProvider**        | 읽기·쓰기 권한 분리, URI 경로별·임시 권한          | 구현과 manifest 설정이 필요하다           |

- 프로바이더는 저장소 구조를 숨기고 URI 뒤에서 읽기·쓰기를 검사할 수 있다
- 데이터가 바뀌면 `ContentResolver.notifyChange()`로 알려 `ContentObserver`가 감지하게 할 수 있다
- 앱 안에서만 쓰는 데이터라면 프로바이더가 필요 없다. 복잡한 데이터·파일 공유, 위젯, 검색 제안, 동기화 어댑터 등이 필요할 때 만든다

<br>

### 3. 인텐트(Intent)

인텐트는 "무엇을 하고 싶다"는 **의도를 담은 메시지 객체**다. 액티비티 시작(`startActivity`), 서비스 시작(`startService`), 브로드캐스트 전송(`sendBroadcast`)에 공통으로 사용된다.

| **구성 요소**          | **설명**                                                    |
| ---------------------- | ----------------------------------------------------------- |
| **컴포넌트 이름**      | 대상 클래스 (명시적 인텐트에서만 지정)                      |
| **액션(Action)**       | 수행할 동작 (`ACTION_VIEW`, `ACTION_SEND` 등)               |
| **데이터·타입**        | 대상 URI와 MIME 타입                                        |
| **카테고리(Category)** | 추가 분류 (`CATEGORY_LAUNCHER`, `CATEGORY_BROWSABLE` 등)    |
| **엑스트라(Extras)**   | 키-값 부가 데이터 (`Bundle`)                                |
| **플래그(Flags)**      | 백 스택 동작 제어 (`FLAG_ACTIVITY_NEW_TASK` 등, §4 참고)    |

<br>

### 3-1. 명시적 인텐트(Explicit Intent)

대상 컴포넌트의 **클래스를 직접 지정**한다. 같은 앱 내부의 화면 전환·서비스 시작에 사용한다.

```kotlin
val intent = Intent(this, DetailActivity::class.java).apply {
    putExtra("itemId", 42L)
}
startActivity(intent)

// 받는 쪽 (DetailActivity)
val itemId = intent.getLongExtra("itemId", -1L)
```

<br>

### 3-2. 암시적 인텐트(Implicit Intent)

대상 클래스를 지정하지 않고 **액션·데이터·카테고리만 명시**한다. 시스템이 매니페스트의 **인텐트 필터(Intent Filter)**와 대조해 처리할 수 있는 컴포넌트를 찾는다. 브라우저 열기, 공유하기처럼 "누가 처리하든 상관없는" 작업에 쓴다.

```kotlin
val intent = Intent(Intent.ACTION_VIEW, Uri.parse("https://developer.android.com"))
try {
    startActivity(intent)
} catch (e: ActivityNotFoundException) {
    // 처리할 앱이 없다
}
```

```xml
<!-- 받는 쪽: "나는 이런 인텐트를 처리할 수 있다" 선언 -->
<activity android:name=".ShareActivity" android:exported="true">
    <intent-filter>
        <action android:name="android.intent.action.SEND" />
        <category android:name="android.intent.category.DEFAULT" />
        <data android:mimeType="text/plain" />
    </intent-filter>
</activity>
```

**인텐트 필터 매칭** — 액션·카테고리·데이터 세 테스트를 **모두** 통과해야 한다.

| **테스트**   | **통과 조건**                                                               |
| ------------ | --------------------------------------------------------------------------- |
| **액션**     | 인텐트의 액션이 필터의 액션 중 하나와 같다. 필터에 액션이 없으면 모두 실패   |
| **카테고리** | 인텐트의 카테고리가 **전부** 필터에 있어야 한다. 필터에 더 있어도 된다       |
| **데이터**   | URI(스킴·호스트·경로)와 MIME 타입을 각각 비교. 한쪽만 있어도 규칙이 따로 있다 |

`startActivity()`는 암시적 인텐트에 `CATEGORY_DEFAULT`를 자동으로 붙이므로, 필터에 `DEFAULT`가 없으면 어떤 인텐트도 매칭되지 않는다. 위 `ShareActivity` 필터에 다음 인텐트를 보내면:

| **인텐트**                         | **결과** | **이유**                                             |
| ---------------------------------- | -------- | ---------------------------------------------------- |
| `SEND` + `text/plain`              | 통과     | 세 테스트 모두 통과                                  |
| `SEND` + `image/png`               | 실패     | MIME 타입이 필터에 없다                              |
| `VIEW` + `text/plain`              | 실패     | 액션이 필터에 없다                                   |
| `SEND` (타입 없음)                 | 실패     | 인텐트에 데이터가 없는데 필터는 MIME 타입을 요구한다 |
| `SEND` + `content://…` + `text/plain` | 통과  | 필터에 MIME만 있으면 `content:`·`file:` URI를 처리한다고 본다 |

필터에서 `DEFAULT` 카테고리를 빼면 첫 행도 실패한다. 여러 앱이 매칭되면 시스템은 **선택 대화상자(Chooser)**를 띄우거나 사용자가 지정한 기본 앱으로 보낸다.

| **항목**        | **명시적 인텐트**                | **암시적 인텐트**                       |
| --------------- | -------------------------------- | --------------------------------------- |
| **대상 지정**   | **클래스 이름** 직접 지정        | **액션·데이터·카테고리**로 간접 지정    |
| **인텐트 필터** | 불필요                           | 수신 측에 **필수**                      |
| **주 용도**     | 앱 내부 화면 전환, 서비스 시작   | 타 앱 기능 호출 (공유, 브라우저, 전화)  |
| **실패 가능성** | 낮음                             | 처리 앱이 없으면 예외                   |
| **보안**        | 안전                             | 다른 앱이 가로챌 수 있다 (§5)           |

처리할 앱이 없으면 `startActivity()`는 `ActivityNotFoundException`을 던진다. 미리 확인하려면 `intent.resolveActivity(packageManager) != null`로 사전 확인(pre-check)할 수 있다.

> 💡 targetSdk 30(Android 11) 이상이면 **패키지 가시성(Package Visibility)** 때문에 `resolveActivity()`·`queryIntentActivities()`는 `<queries>`에 선언하지 않은 다른 앱을 보지 못할 수 있다. 앱이 설치돼 있어도 사전 확인이 실패할 수 있으므로 매니페스트에 `<queries>`로 대상 인텐트를 선언해야 사전 확인이 맞게 동작한다. `ACTION_VIEW`·`ACTION_SEND`가 자동으로 보이는 예외라는 규칙은 없다. 자동으로 보이는 앱은 자기 앱, 일부 시스템 패키지, 내 앱을 설치한 앱(설치 관리자) 등으로 정해져 있다. 반면 `startActivity()`는 대상 앱이 보이는지와 무관하게 실행되므로, 사전 확인이 꼭 필요하지 않다면 위 코드처럼 예외를 잡는 편이 가장 간단하다. (공식 문서: Android Developers 「Package visibility」)

<br>

### 4. 태스크·백 스택과 launchMode

**태스크**는 사용자가 한 가지 일을 할 때 쓰는 액티비티 묶음이고, 백 스택은 그 안에서 연 순서대로 쌓은 스택이다. 기본(`standard`)에서는 같은 액티비티를 또 열면 **새 인스턴스가 쌓인다**. 인스턴스를 재사용하거나 새 태스크를 만들려면 `launchMode`를 쓴다.

| **launchMode**   | **이미 인스턴스가 있을 때**                                  | **용도**                       |
| ---------------- | ------------------------------------------------------------ | ------------------------------ |
| `standard`       | 항상 새 인스턴스를 쌓는다 (기본)                             | 대부분의 화면                  |
| `singleTop`      | 스택 **맨 위**에 있으면 재사용, 아니면 새로 쌓는다           | 알림·딥링크로 같은 화면 재진입 |
| `singleTask`     | 태스크에 있으면 재사용하고 **그 위 액티비티를 모두 제거**    | 앱의 홈·메인 화면              |
| `singleInstance` | `singleTask`와 같되, 그 태스크에는 이 액티비티 하나만 둔다   | 거의 쓰지 않는다               |

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-aos/unit01/launchmode-stack.png" width="100%">

재사용된 인스턴스는 새 인텐트를 `onCreate()`가 아니라 **`onNewIntent()`**로 받는다. 예를 들어 알림을 눌러 이미 맨 위에 떠 있는 화면으로 들어올 때 `singleTop`이면 화면을 또 만들지 않고 기존 인스턴스가 새 인텐트를 받는다.

```kotlin
override fun onNewIntent(intent: Intent) {
    super.onNewIntent(intent)
    setIntent(intent) // getIntent()도 새 인텐트를 가리키게
    handle(intent)
}
```

**매니페스트 vs 인텐트 플래그**

- 같은 효과를 호출 쪽 `Intent`의 플래그로도 낼 수 있다: `FLAG_ACTIVITY_SINGLE_TOP`은 `singleTop`과 같다. `FLAG_ACTIVITY_NEW_TASK`는 `singleTask`처럼 새 태스크에서 시작하거나 기존 태스크를 앞으로 가져오지만, 대상 위의 액티비티까지 제거하려면 `FLAG_ACTIVITY_CLEAR_TOP`을 함께 쓴다. `CLEAR_TOP`은 매니페스트에 대응 값이 없다
- 둘이 충돌하면 **호출 쪽 플래그가 이긴다**
- 매니페스트는 그 액티비티를 **누가 열어도** 같은 방식으로 만들고, 플래그는 **그 호출 지점에만** 적용된다. 특정 경로만 다르게 하려면 플래그가 낫다

> ⚠️ `singleTask`·`singleInstance`는 새 태스크를 시작하므로 `MAIN`+`LAUNCHER` 필터가 있는 액티비티에만 쓴다. 그렇지 않으면 홈으로 나간 뒤 그 태스크로 돌아올 방법이 없다. 또 `singleTask`는 재사용 시 위의 액티비티를 **파괴**하므로 그 화면의 상태가 사라진다. 기본값으로 충분한 경우가 대부분이라 남용하지 않는다.

<br>

### 5. 인텐트와 보안

**컴포넌트 노출**

- **`android:exported`**: 다른 앱이 이 컴포넌트를 시작할 수 있는지 결정한다. targetSdk 31(Android 12) 이상에서 인텐트 필터가 있는 액티비티·서비스·리시버는 이 값을 **명시하지 않으면** 빌드가 실패하고, 이미 빌드된 앱은 Android 12 이상 기기에 설치되지 않는다. `LAUNCHER` 액티비티는 `true`, 대부분의 나머지는 `false`다
- **서비스는 명시적 인텐트로만 시작**한다. 암시적 인텐트는 어떤 서비스가 응답할지 알 수 없고 사용자도 볼 수 없기 때문이다. Android 5.0(API 21)부터 암시적 인텐트로 `bindService()`를 호출하면 예외가 난다
- **암시적 인텐트의 가로채기**: 필터만 맞으면 어떤 앱이든 받을 수 있다. 민감한 값은 암시적 브로드캐스트에 싣지 말고 `setPackage()`나 권한으로 대상을 제한한다
- **PendingIntent**: 다른 앱(알림, 알람 매니저)이 "내 앱의 권한으로" 인텐트를 나중에 실행하도록 위임하는 토큰이다. targetSdk 31 이상이면 `FLAG_IMMUTABLE` 또는 `FLAG_MUTABLE`을 반드시 지정해야 한다

> ⚠️ **인텐트 엑스트라는 신뢰할 수 없는 입력**: `exported="true"`인 컴포넌트가 받는 인텐트는 임의의 앱이 보낼 수 있다. 엑스트라에서 꺼낸 값으로 파일 경로·URL을 구성한다면 반드시 검증해야 한다 (unit10 참고).

**프로바이더 접근 제어**

`exported="true"`인 프로바이더에 권한을 설정하지 않으면 **모든 앱이 읽고 쓸 수 있다**(targetSdk 17 이상이면 `exported` 기본값은 `false`). `<provider>`에 다음을 설정한다. 범위가 좁은 설정이 넓은 설정보다 우선한다.

| **설정**                                | **범위**                        | **비고**                                       |
| --------------------------------------- | ------------------------------- | ---------------------------------------------- |
| `android:permission`                    | provider 전체의 읽기·쓰기       | 가장 넓다                                      |
| `readPermission` / `writePermission`    | provider 전체, 읽기·쓰기 분리   | `permission`보다 우선                          |
| `<path-permission>`                     | URI 경로별                      | provider 수준보다 우선                         |
| `grantUriPermissions`                   | 임시 권한                       | `true`면 전체, `false`면 `<grant-uri-permission>`으로 지정한 URI만 |

- 임시 권한은 권한이 없는 앱에게 특정 URI만 잠시 열어 준다. 인텐트에 `FLAG_GRANT_READ_URI_PERMISSION`·`FLAG_GRANT_WRITE_URI_PERMISSION`을 달아 보내면 받는 앱이 그 URI에 접근할 수 있다
- 잘못 노출하면 최악의 경우 데이터가 통째로 유출되거나 변조된다. 권한 없이 `exported`된 provider는 누구나 접근하고, `selection`을 SQL에 그대로 이어 붙이면 SQL 인젝션도 가능하다 (web-security unit02 참고). `selectionArgs`로 바인딩한다
- 외부 저장소 파일은 provider 권한으로 보호되지 않는다. provider가 쓰는 파일과 DB는 앱 전용 저장소에 두어야 한다

**FileProvider — 파일을 안전하게 넘기기**

`file://` URI로 파일을 넘기면 그 파일의 시스템 권한을 풀어야 해서 **모든 앱**에 열리고, 바꾸기 전까지 유지된다. `FileProvider`는 `content://` URI를 만들어 **받는 앱 하나에만, 필요한 동안만** 권한을 준다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-aos/unit01/fileprovider-grant.png" width="100%">

```xml
<provider
    android:name=".MyFileProvider"
    android:authorities="${applicationId}.fileprovider"
    android:exported="false"
    android:grantUriPermissions="true">
    <meta-data android:name="android.support.FILE_PROVIDER_PATHS"
        android:resource="@xml/file_paths" />
</provider>
```

- `MyFileProvider`는 `FileProvider`를 상속한 빈 클래스다. 공식 문서는 직접 쓰지 말고 상속해서 쓰라고 한다
- `exported="false"`여도 `grantUriPermissions="true"`라서 URI를 받은 앱은 열 수 있다
- `file_paths.xml`에 적은 **디렉터리**의 파일만 URI로 만들 수 있다. 범위 밖 파일은 `IllegalArgumentException`이다

<br>

### 6. 정리 — 면접·실무 체크포인트

| **질문**                                    | **핵심 답변**                                                                                         |
| ------------------------------------------- | ----------------------------------------------------------------------------------------------------- |
| **Service는 별도 스레드인가?**              | **아니다.** 메인 스레드에서 실행되므로 무거운 작업은 직접 스레드를 분리해야 한다                      |
| **리시버 등록 방식 차이는?**                | 매니페스트는 앱이 꺼져 있어도 수신, 코드 등록은 해제(또는 context 소멸)까지만 수신                    |
| **인텐트 필터 매칭 조건은?**                | 액션·카테고리·데이터 세 테스트 통과. 암시적 `startActivity`는 `DEFAULT` 카테고리가 필요               |
| **`singleTop`은 무엇이 다른가?**            | 맨 위에 이미 있으면 새로 만들지 않고 `onNewIntent()`로 새 인텐트를 받는다                              |

- 서비스·브로드캐스트의 시작 제약과 백그라운드 실행은 **unit04·unit06**에서 이어진다
