## 권한과 보안

안드로이드 앱은 **샌드박스** 안에서 실행되며, 카메라·위치·연락처처럼 사용자 프라이버시와 직결된 자원은 **런타임 권한(Runtime Permission)**으로 사용자 동의를 받아야 쓸 수 있다. 한편 앱이 저장하는 토큰·개인정보와 APK 안의 코드는 루팅된 기기나 리버스 엔지니어링에 노출될 수 있고, 서명 키도 잘못 다루면 공격 경로가 된다. 이 유닛은 권한 요청 흐름, 커스텀 권한, 안전한 저장, R8 난독화, 앱 서명을 정리한다.

<br>

### 1. 안드로이드 보안 모델의 기본

- **앱 샌드박스**: 앱마다 고유한 리눅스 UID가 부여되어 다른 앱의 프로세스·파일에 접근할 수 없다. 내부 저장소(`filesDir`)는 이 덕분에 별도 암호화 없이도 다른 앱이 읽지 못한다
- **권한(Permission)**: 샌드박스 밖의 자원(하드웨어, 사용자 데이터, 다른 앱의 컴포넌트)에 접근하려면 매니페스트에 선언하고, 보호 수준에 따라 승인을 받는다

보호 수준(`protectionLevel`)은 **권한이 사용자·다른 앱에 끼치는 위험**을 기준으로 나뉘고, 수준마다 시스템이 허용하는 방식이 다르다. 앱이 커스텀 권한을 만들 때는 `<permission android:protectionLevel="...">`로 이 값을 직접 선언한다.

| **보호 수준**       | **구분 기준과 허용 방식**                                             | **예시**                                                  |
| ------------------- | --------------------------------------------------------------------- | --------------------------------------------------------- |
| **일반(Normal)**    | 위험이 낮은 앱 수준 기능. 설치 시 **자동 허용**                       | `INTERNET`, `ACCESS_NETWORK_STATE`, `VIBRATE`             |
| **위험(Dangerous)** | 개인 데이터·기기 제어. **런타임에 사용자가 명시적으로 허용**          | `CAMERA`, `ACCESS_FINE_LOCATION`, `READ_CONTACTS`, `POST_NOTIFICATIONS` |
| **특수(Special)**   | 영향이 특히 큼. 설정 화면에서 사용자가 직접 켬                        | `SYSTEM_ALERT_WINDOW`, `SCHEDULE_EXACT_ALARM`, `MANAGE_EXTERNAL_STORAGE` |
| **서명(Signature)** | **선언한 앱과 같은 인증서**로 서명된 앱만. 사용자 확인 없이 자동 허용 | 같은 개발사 앱 간 내부 API                                |

다른 앱이 내 컴포넌트를 부를 수 있는지를 정하는 `android:exported`와 호출자 제한 방법은 unit01(인텐트와 보안)에서 다룬다. 이 유닛에서는 그 제한에 쓰이는 `signature` 권한(3절)을 본다.

<br>

### 2. 런타임 권한 흐름

Android 6.0(API 23)부터 위험 권한은 **설치 시가 아니라 사용 시점**에 요청한다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-aos/unit10/permission-flow.png" width="100%">

```kotlin
class CameraFragment : Fragment() {
    private val requestCamera = registerForActivityResult(
        ActivityResultContracts.RequestPermission()
    ) { granted ->
        if (granted) openCamera()
        else if (!shouldShowRequestPermissionRationale(Manifest.permission.CAMERA))
            showCameraUnavailable()   // 영구 거부로 보고 대체 경로 안내
        else showRationale()          // 다음 시도 전에 필요성 설명
    }

    fun onTakePhotoClicked() {
        when {
            ContextCompat.checkSelfPermission(requireContext(), Manifest.permission.CAMERA)
                == PackageManager.PERMISSION_GRANTED -> openCamera()
            shouldShowRequestPermissionRationale(Manifest.permission.CAMERA) -> showRationale()
            else -> requestCamera.launch(Manifest.permission.CAMERA)
        }
    }
}
```

`shouldShowRequestPermissionRationale`은 **거부 이력이 있고 영구 거부가 아닐 때 true일 수 있다**. 그래서 같은 `false`가 "아직 안 물어봄"과 "영구 거부" 두 상태를 뜻하고, 요청 결과 콜백이 이미 왔는지로 구분해야 한다. 다만 첫 대화상자를 선택 없이 닫은 경우에도 거부 결과와 `false`가 올 수 있어 영구 거부로 확정할 수는 없다. 공식 문서는 같은 권한을 **두 번 거부(Deny)**하면 대화상자가 다시 뜨지 않고 영구 거부로 취급된다고 설명한다.

| **상황**                | **rationale** | **`launch()` 결과**                |
| ----------------------- | ------------- | ---------------------------------- |
| 한 번도 요청 안 함      | `false`       | 대화상자 표시                      |
| Deny 1회 후             | `true`        | 설명 UI를 보인 뒤 대화상자 표시    |
| Deny 2회 후 (영구 거부) | `false`       | 대화상자 없이 **거부 처리**        |

> 위 표의 값은 흐름을 이해하기 위한 예시이며, 기기·OS 버전에 따라 다를 수 있다.

**버전별 변화 (요청 로직에 영향을 주는 것)**

| **버전**           | **변화**                                                                                          |
| ------------------ | ------------------------------------------------------------------------------------------------- |
| **Android 10(29)** | 백그라운드 위치가 `ACCESS_BACKGROUND_LOCATION`으로 분리, 포그라운드 위치를 먼저 받은 뒤 **단계적 요청** |
| **Android 11(30)** | 위치·카메라·마이크에 "**이번만 허용**" 추가, 미사용 앱 권한 자동 초기화 |
| **Android 13(33)** | 알림에 `POST_NOTIFICATIONS` 도입, 저장소 권한이 `READ_MEDIA_IMAGES`·`VIDEO`·`AUDIO`로 세분화      |

> ⚠️ 권한이 없는데 API를 호출하면 `SecurityException`으로 크래시한다. 사용자는 설정에서 권한을 **언제든 회수**할 수 있고, 회수하면 시스템이 앱 프로세스를 종료한다. 다시 실행한 앱은 권한이 없는 상태로 시작하므로 "앱 시작 때 받았으니 됐다"가 아니라 **매 사용 시점마다 `checkSelfPermission`**을 확인해야 한다.

<br>

### 2-1. 최소 권한 원칙과 요청 UX

**최소 권한(Least Privilege)**은 기능에 필요한 만큼만, 필요한 시점에, 가장 좁은 범위로 요청한다는 원칙이다. 권한이 필요 없는 대안이 있으면 그것을 먼저 쓴다.

| **필요한 것** | **권한이 필요한 방식**   | **권한을 줄이는 대안**                                   |
| ------------- | ------------------------ | -------------------------------------------------------- |
| 사진 고르기   | `READ_MEDIA_IMAGES`      | **Photo Picker** — 사용자가 고른 항목에만 접근 허용      |
| 촬영          | `CAMERA`                 | `ACTION_IMAGE_CAPTURE` 인텐트로 카메라 앱에 위임         |
| 임의 파일 열기 | 저장소 전체 접근        | 시스템 파일 선택기(SAF)로 사용자가 고른 파일만           |
| 위치          | `ACCESS_FINE_LOCATION`   | `ACCESS_COARSE_LOCATION`만 선언 (정밀 위치는 필요할 때만) |

- **맥락 안에서 요청**: 앱 첫 실행에 여러 개를 한꺼번에 묻지 않고, 사용자가 해당 기능을 누를 때 묻는다
- **요청 전 설명**: 시스템 대화상자는 앱이 꾸밀 수 없으므로, 앱 UI(버튼 문구, 설명 화면)로 이유를 먼저 알린다
- **거부 대비**: 거부돼도 동작하는 대체 경로(갤러리 선택, 수동 입력)를 두고, 사용자의 결정을 존중해 반복해서 설득하지 않는다

<br>

### 3. 커스텀 권한 — 자사 앱끼리만 통신하기

내 컴포넌트를 `exported="true"`로 열어야 하는데 호출자를 같은 개발사 앱으로 한정하고 싶다면, 보호 수준이 `signature`인 **커스텀 권한**을 만들어 컴포넌트에 건다.

```xml
<!-- 앱 A (제공자) -->
<permission android:name="com.example.suite.permission.SYNC"
    android:protectionLevel="signature" />
<service android:name=".SyncService" android:exported="true"
    android:permission="com.example.suite.permission.SYNC" />

<!-- 앱 B (호출자): 같은 인증서로 서명돼 있으면 설치 시 자동 허용 -->
<uses-permission android:name="com.example.suite.permission.SYNC" />
```

| **구분**     | **내용**                                                                                        |
| ------------ | ----------------------------------------------------------------------------------------------- |
| **이점**     | 같은 인증서의 앱에만, 사용자 확인 없이 자동 허용되어 UX 부담이 없다                             |
| **이름 충돌** | 인증서가 다른 패키지가 같은 이름의 권한을 선언하면 설치가 막힌다. 패키지명을 접두어로 붙인다    |
| **한계**     | 서명 키가 곧 신뢰의 근거라서, 키가 유출되면 공격자가 서명한 앱도 같은 권한을 얻는다             |
| **확장**     | 다른 인증서의 앱도 허용하려면 허용 인증서를 지정하는 `knownSigner`(Android 12+)를 쓴다          |

`signatureOrSystem`은 API 23에서 폐기되었으므로 `signature`를 쓴다. 이 권한이 통하려면 여러 앱이 **같은 서명 키**를 써야 하므로 6절의 키 관리와 이어진다.

<br>

### 4. 민감 데이터 저장

앱 샌드박스는 **루팅되지 않은 기기의 다른 앱**으로부터 데이터를 지킬 뿐, 루팅 기기·백업 추출·기기 분실 상황에서는 평문 파일이 그대로 읽힌다. 인증 토큰·개인 식별 정보·결제 관련 데이터는 추가 보호가 필요하다.

| **데이터**                | **저장 방식**                                          | **비고**                                |
| ------------------------- | ------------------------------------------------------ | --------------------------------------- |
| **비밀번호**              | **저장하지 않음**                                      | 서버가 발급한 토큰으로 대체             |
| **액세스·리프레시 토큰**  | Keystore 키로 암호화한 뒤 내부 저장소(DataStore·파일)  | 만료 짧게, 리프레시는 서버에서 회전     |
| **API 키(클라이언트 측)** | 가능하면 서버 프록시로 이동                            | APK에 넣으면 난독화해도 **추출 가능**   |
| **개인정보 캐시**         | 최소 수집, 내부 저장소, 필요 시 암호화                 | 외부 저장소·로그에 남기지 않음          |
| **생체 인증 보호 데이터**  | `BiometricPrompt` + Keystore 키(사용자 인증 필수 옵션) | 키 사용 자체를 생체 인증에 묶음         |

<br>

### 4-1. Android Keystore

**Android Keystore**는 키 재료(key material)가 **앱 프로세스 안으로 들어오지 않게** 한다. 앱이 평문·암호문을 넘기면 시스템 프로세스가 암호화·복호화 연산을 대신 수행한다. 그래서 앱 프로세스가 뚫려도 공격자는 키를 *쓸 수는* 있어도 힙 덤프 등으로 *꺼내 가지는* 못한다. 키는 기기가 지원하면 TEE나 StrongBox(별도 보안 칩) 같은 **보안 하드웨어에 묶일 수 있고**, 이 경우 OS가 뚫려도 키를 기기 밖으로 추출하지 못한다. 단, 하드웨어가 해당 알고리즘·블록 모드 조합을 지원할 때만 적용되므로 실제 위치는 `KeyInfo.getSecurityLevel()`(targetSdk 29+)로 확인한다.

```kotlin
object TokenCipher {
    private const val ALIAS = "auth_token_key"

    private fun key(): SecretKey {
        val ks = KeyStore.getInstance("AndroidKeyStore").apply { load(null) }
        (ks.getEntry(ALIAS, null) as? KeyStore.SecretKeyEntry)?.let { return it.secretKey }
        return KeyGenerator.getInstance("AES", "AndroidKeyStore").apply {
            init(KeyGenParameterSpec.Builder(ALIAS, PURPOSE_ENCRYPT or PURPOSE_DECRYPT)
                .setBlockModes(BLOCK_MODE_GCM)
                .setEncryptionPaddings(ENCRYPTION_PADDING_NONE)
                .build())
        }.generateKey()
    }

    fun encrypt(plain: ByteArray): ByteArray {
        val cipher = Cipher.getInstance("AES/GCM/NoPadding")
            .apply { init(Cipher.ENCRYPT_MODE, key()) }
        return cipher.iv + cipher.doFinal(plain)     // IV(12바이트)를 앞에 붙여 저장
    }

    fun decrypt(stored: ByteArray): ByteArray {
        val cipher = Cipher.getInstance("AES/GCM/NoPadding").apply {
            init(Cipher.DECRYPT_MODE, key(), GCMParameterSpec(128, stored.copyOfRange(0, 12)))
        }
        return cipher.doFinal(stored.copyOfRange(12, stored.size))
    }
}
```

- 키 연산은 느릴 수 있어 공식 문서도 **메인 스레드에서 쓰지 말라**고 한다. 암호화된 바이트는 DataStore나 내부 파일에 저장한다 (unit07 참고)
- Jetpack Security의 `EncryptedSharedPreferences`를 포함한 **`security-crypto`의 모든 API는 1.1.0-alpha07(2025-04)에서 폐기(deprecated)**되었다. 공식 안내는 "플랫폼 API와 Android Keystore 직접 사용"이며, 위 코드처럼 Keystore를 직접 쓰거나 Tink 같은 라이브러리와 DataStore를 조합한다

> 💡 "토큰을 암호화해 저장했으니 안전하다"는 절반만 맞다. 앱이 실행 중이면 복호화된 토큰이 메모리에 있고, 루팅 기기에서는 훅킹으로 가로챌 수 있다. 저장소 암호화는 **분실·백업·다른 앱 접근**에 대한 방어이고, 근본적으로는 **토큰 수명을 짧게** 하고 서버에서 이상 징후 시 폐기하는 설계가 함께 필요하다.

<br>

### 4-2. 네트워크와 로그에서의 노출 방지

- **평문 HTTP 차단**: targetSdk 28(Android 9) 이상인 앱은 기본으로 `cleartext` 트래픽이 금지된다. 개발 서버용 예외는 `network_security_config.xml`에 도메인 단위로만 열고, 릴리스에는 포함하지 않는다
- **인증서 고정**: `<pin-set>` 또는 OkHttp `CertificatePinner`로 중간자 공격을 막을 수 있으나, 인증서 교체 시 앱 업데이트 없이는 통신이 끊기므로 백업 핀이 필요하다 (network unit19·web-security unit10 참고)
- **로그**: 로그는 `adb logcat`으로 읽을 수 있으므로, 릴리스 빌드에서 토큰·개인정보가 `Log`나 로깅 인터셉터로 출력되지 않게 `BuildConfig.DEBUG`로 분기한다 (unit08 참고)
- **백업 제외**: `android:allowBackup`·`dataExtractionRules`로 민감 파일을 클라우드 백업·기기 이전 대상에서 제외한다

<br>

### 5. 난독화와 코드 보호 — R8

APK·AAB 안의 DEX 바이트코드는 `jadx` 같은 도구로 **거의 원본에 가깝게 디컴파일**된다. **R8**은 안드로이드 빌드의 기본 앱 최적화 도구로 세 가지 일을 한다.

| **기능**                 | **동작**                                                    | **효과**                           |
| ------------------------ | ----------------------------------------------------------- | ---------------------------------- |
| **코드 축소(Shrinking)** | 도달 불가능한 클래스·메서드·필드 제거                       | APK 크기 감소, 공격 표면 축소      |
| **난독화(Obfuscation)**  | 클래스·멤버 이름을 `a`, `b`, `c`처럼 짧은 이름으로 변경     | 디컴파일 결과의 **가독성 저하**    |
| **최적화(Optimization)** | 인라인, 죽은 코드 제거, 클래스 병합                         | 실행 성능 향상, 크기 감소          |

```kotlin
// build.gradle.kts (app 모듈) — release 빌드 타입
isMinifyEnabled = true        // R8 축소·난독화·최적화
isShrinkResources = true      // 미사용 리소스 제거
proguardFiles(getDefaultProguardFile("proguard-android-optimize.txt"), "proguard-rules.pro")
```

**흔한 함정**

- **리플렉션·직렬화**: Gson처럼 필드명을 런타임에 읽는 라이브러리는 난독화되면 필드가 `a`로 바뀌어 파싱이 깨진다. `proguard-rules.pro`에 `-keep class com.example.app.data.remote.dto.** { *; }`와 `-keepattributes *Annotation*, Signature`를 넣거나, 코드 생성 기반 라이브러리(Kotlinx Serialization, Moshi codegen)를 쓴다
- **R8 전체 모드(full mode)**: AGP 8.0부터 기본으로 켜진다(끄려면 `android.enableR8.fullMode=false`). 리플렉션 같은 동적 기능에 더 엄격한 가정을 하므로 이전에 통과하던 코드가 제거·병합되어 추가 keep 규칙이 필요할 수 있다. 릴리스 빌드는 실제 기기에서 테스트한다
- **크래시 스택 해독**: 빌드마다 생성되는 **`mapping.txt`**를 보관하고 Crashlytics·Play Console에 업로드해야 한다

**mapping.txt로 스택 트레이스 복원 예시** (줄 번호와 이름은 예시 값이고, 형식만 R8 mapping 파일을 따른다)

```text
# 릴리스 크래시 로그 (난독화됨)
java.lang.NullPointerException
    at a.b.c.d.a(SourceFile:6)

# mapping.txt 일부: 난독화 줄 5~7 → 원본 줄 42~44
com.example.app.data.TokenStore -> a.b.c.d:
    5:7:void save(java.lang.String):42:44 -> a

# 복원 결과: 6 = 5 + 1 → 원본 줄 43
    at com.example.app.data.TokenStore.save(TokenStore.kt:43)
```

> ⚠️ 난독화는 **지연 수단이지 방어가 아니다**. 이름을 바꿔도 문자열 상수(API 키, 서버 URL)와 로직 흐름은 그대로 남는다. 클라이언트에 비밀을 두지 않는 설계가 우선이고, 결제·치트 방지처럼 위조 여부가 중요한 경우에는 **Play Integrity API** 같은 서버 검증을 추가한다.

<br>

### 6. 앱 서명과 서명 키 관리

난독화가 코드를 읽기 어렵게 한다면, **서명은 이 APK가 누구의 것이고 같은 앱의 업데이트인지**를 보증한다. 모든 APK는 설치·업데이트 전에 인증서로 서명되어야 한다.

| **보증**          | **내용**                                                                              |
| ----------------- | ------------------------------------------------------------------------------------- |
| **출처·무결성**   | 인증서가 곧 개발자 신원이다. 서명 후 내용이 바뀌면 서명 검증에 실패한다               |
| **업데이트 동일성** | 새 버전의 인증서가 기존 앱과 **같아야** 업데이트를 허용한다. 예외로 Android 9부터는 이전 키로 새 키를 증명하는 **키 교체**(서명 체계 v3)가 가능하다. 그 증명이 없는 다른 키라면 패키지명을 바꿔 새 앱으로 설치해야 한다 |
| **권한 공유**     | 같은 인증서의 앱끼리는 `signature` 권한으로 기능을 공유한다 (3절)                     |

Play App Signing은 키를 둘로 나눈다.

| **키**         | **용도**                                                  | **보관**                    |
| -------------- | --------------------------------------------------------- | --------------------------- |
| **앱 서명 키** | 사용자 기기에 설치되는 APK 서명. 키 업그레이드를 요청하지 않는 한 바뀌지 않음 | Google이 보관               |
| **업로드 키**  | 개발자가 AAB를 올릴 때 서명. Google이 업로더 신원 확인    | 개발자가 보관               |

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-aos/unit10/play-app-signing.png" width="100%">

| **상황**                                     | **결과**                                                                    |
| -------------------------------------------- | --------------------------------------------------------------------------- |
| 서명 키를 직접 관리하다 **분실**             | 직접 관리하는 키는 재설정할 수 없어, 기존 앱의 업데이트를 더는 올릴 수 없다 |
| 서명 키를 직접 관리하다 **유출**             | 제3자가 같은 서명으로 악의적 앱을 만들어 정품처럼 보이게 할 수 있다         |
| Play App Signing에서 **업로드 키 분실·유출** | Google이 업로드 키를 재설정해 주며, 사용자에게 가는 앱 서명 키는 그대로다   |

<br>

### 7. 정리 — 면접·실무 체크포인트

| **질문**                                    | **핵심 답변**                                                                                                  |
| ------------------------------------------- | -------------------------------------------------------------------------------------------------------------- |
| **영구 거부는 어떻게 판별하고, 왜 매번 확인하나?** | 거부 결과 후 `shouldShowRequestPermissionRationale`이 **false**면 영구 거부로 추정(요청 전이나 대화상자를 선택 없이 닫은 뒤에도 false일 수 있어 요청 이력과 함께 판단). 권한은 **언제든 회수**되고 회수 시 프로세스가 종료되므로 매 사용 시점에 `checkSelfPermission` |
| **자사 앱끼리만 통신하려면?**               | `protectionLevel="signature"` 커스텀 권한. 키 유출 시 무력해지고, 앱들이 같은 서명 키를 써야 함                |
| **토큰 저장과 Keystore가 안전한 이유는?**   | Keystore 키로 암호화해 내부 저장소에. 키가 앱 프로세스에 들어오지 않아 연산만 요청하고, 기기가 지원하면 TEE·StrongBox에 묶임. `EncryptedSharedPreferences`는 폐기됨 |
| **R8의 한계, 크래시 복원, 서명 키 분실은?** | 이름만 바뀌고 문자열·로직은 남음(비밀은 클라이언트에 두지 않음). 로그는 `mapping.txt`로 복원. Play App Signing이면 업로드 키만 재설정, 자체 관리 키는 업데이트 불가 |

- 인텐트·컴포넌트 노출(`exported`)은 **unit01**, 저장소는 **unit07**, 네트워크 로깅은 **unit08**을 참고할 것
