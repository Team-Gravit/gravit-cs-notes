## 데이터 저장소 선택

앱 데이터는 **크기·구조·수명·민감도**에 따라 저장 방식이 달라진다. 설정값 몇 개를 저장하는 데 관계형 DB를 쓰거나, 수천 건의 목록을 키-값 저장소에 JSON 문자열로 밀어 넣는 것은 모두 잘못된 선택이다. 이 유닛은 **SharedPreferences → DataStore**로 이어지는 키-값 저장소의 변화, **Room**을 도입하는 기준, 파일·외부 저장소의 위치를 정리한다. 이어서 앱을 지우거나 기기를 바꿨을 때 로컬 데이터가 어떻게 되는지, 서버 데이터를 캐싱할 때 낡은 값을 어떻게 다루는지까지 다룬다.

<br />

### 1. 저장소 선택의 기준

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-aos/unit07/storage-choice.png" width="100%">

그림에서 위쪽 분기(**읽는 방식**)가 저장소를 정한다. 아래 표는 읽는 방식 말고 추가로 따져야 하는 조건까지 묶은 것이다.

| **질문**                                 | **예**                                          | **아니오**                      |
| ---------------------------------------- | ----------------------------------------------- | ------------------------------- |
| **데이터가 구조화된 다건 레코드인가?**   | **Room**(SQLite)                                | 키-값 저장소 또는 파일          |
| **조회·정렬·조인·부분 갱신이 필요한가?** | **Room**                                        | 키-값 저장소 또는 파일          |
| **소수의 설정·플래그인가?**              | **DataStore**(신규) / SharedPreferences(레거시) | 파일 또는 DB                    |
| **바이너리(이미지·오디오)인가?**         | **파일**(내부 저장소 또는 캐시)                 | DB에 넣지 않음                  |
| **다른 앱과 공유해야 하는가?**           | MediaStore·SAF·ContentProvider                  | 앱 전용 내부 저장소             |
| **앱을 삭제해도 남아야 하는가?**         | MediaStore(공유 미디어)                         | 내부 저장소(삭제 시 함께 제거)  |

> 💡 "지금 몇 개인가"보다 "**어떻게 읽을 것인가**"를 먼저 묻는다. 키로 통째로 꺼내면 키-값, 조건으로 걸러 일부만 꺼내면 DB다. "즐겨찾기 중 최근 10개만"이 필요해지는 순간 키-값 저장소는 한계에 부딪힌다. 토큰·비밀번호 같은 민감 데이터의 저장은 unit10에서 다룬다.

<br />

### 2. SharedPreferences — 레거시 키-값 저장소

`SharedPreferences`는 XML 파일 하나에 키-값을 저장하는 가장 오래된 API다.

```kotlin
val prefs = context.getSharedPreferences("settings", Context.MODE_PRIVATE)

prefs.edit().putBoolean("dark_mode", true).commit()  // ① 호출 스레드에서 동기 디스크 쓰기
val dark = prefs.getBoolean("dark_mode", false)       // ② 첫 접근 때 파일 전체를 읽어 올린다
prefs.edit().putString("theme", "blue").apply()       // ③ 메모리는 즉시, 디스크는 비동기
```

| **한계**              | **원인**                                                              | **결과**                          |
| --------------------- | --------------------------------------------------------------------- | --------------------------------- |
| **메인 스레드 대기**  | `apply()`가 걸어 둔 디스크 쓰기를 프레임워크가 상태 전환 전에 기다린다 | 생명주기 전환 중 ANR              |
| **오류를 모름**       | `apply()`는 디스크 쓰기 실패를 알려 주지 않는다                       | 저장 실패를 놓침                  |
| **타입 안전성 없음**  | 키는 문자열, 값은 런타임 캐스팅                                       | 오타·타입 불일치를 런타임에 발견  |
| **다중 프로세스 불안** | 인스턴스가 프로세스 안에서만 싱글턴이라 다른 프로세스의 변경이 반영된다고 보기 어려움 | `MODE_MULTI_PROCESS`는 비권장(deprecated) |

> ⚠️ **흔한 오해 — "apply()는 비동기라 안전하다"** → 실제로는 `apply()`가 메모리 반영 후 비동기 디스크 쓰기를 예약할 뿐이고, 프레임워크는 **Activity·Service가 시작·정지하기 전에 이 쓰기가 끝나기를 기다린다**(공식 문서에 ANR의 흔한 원인으로 적혀 있다). 쓰기가 몰려 있으면 호출한 곳이 아니라 **생명주기 전환 지점**에서 메인 스레드가 멈춘다. ANR 자체는 unit04 참고.

"트랜잭션이 없다"는 표현은 정확하지 않다. 편집 하나(`commit`/`apply`)는 원자적으로 적용된다. 빠진 것은 **읽기-수정-쓰기를 묶는 보장**이다. 두 편집기가 동시에 수정하면 마지막에 호출한 쪽이 이긴다.

<br />

### 3. DataStore — 코루틴 기반 키-값 저장소

**Jetpack DataStore**(`androidx.datastore` 1.3.0이 현재 안정 버전)는 SharedPreferences의 대체제로, **코루틴과 Flow 위에서 비동기·트랜잭션 방식**으로 동작한다. 구현은 둘이다. 직렬화기를 직접 주면 JSON 같은 다른 형식도 쓸 수 있다.

| **항목**             | **Preferences DataStore**         | **Proto DataStore**                         |
| -------------------- | --------------------------------- | ------------------------------------------- |
| **스키마**           | 없음 (키-값)                      | **Protocol Buffers로 정의** (타입 안전)     |
| **마이그레이션**     | SharedPreferences에서 쉬움        | .proto 정의와 빌드 설정 필요                |
| **적합한 경우**      | 단순 설정, 빠른 전환              | 구조화된 설정 객체, 타입 안전이 중요한 경우 |

```kotlin
// 파일 하나당 인스턴스 하나: 최상위 확장 프로퍼티로 싱글턴을 보장한다
private val Context.settingsStore: DataStore<Preferences> by preferencesDataStore(name = "settings")

class SettingsRepository(private val context: Context) {
    private val darkModeKey = booleanPreferencesKey("dark_mode")

    // 읽기: 값이 바뀔 때마다 Flow가 새 값을 방출한다
    val darkMode: Flow<Boolean> = context.settingsStore.data
        .catch { e -> if (e is IOException) emit(emptyPreferences()) else throw e }
        .map { prefs -> prefs[darkModeKey] ?: false }

    // 쓰기: suspend + 트랜잭션 (읽기-수정-쓰기가 하나의 원자적 단위)
    suspend fun setDarkMode(enabled: Boolean) {
        context.settingsStore.edit { prefs -> prefs[darkModeKey] = enabled }
    }
}
```

| **SharedPreferences의 문제**   | **DataStore의 해법**                                                         |
| ------------------------------ | ---------------------------------------------------------------------------- |
| 메인 스레드에서 I/O            | I/O가 기본적으로 `Dispatchers.IO`에서 수행되고 읽기·쓰기가 suspend/Flow            |
| 쓰기 실패를 모름               | `edit {}`가 예외로 알려 준다 (위 코드의 `catch`가 읽기 쪽 `IOException` 처리) |
| 변경을 UI가 알아채기 어려움    | 읽기가 `Flow`라서 설정 변경이 UI에 자동 반영 (unit09 단방향 흐름과 맞음)      |
| 기존 데이터·다중 프로세스      | `SharedPreferencesMigration`으로 첫 접근 때 자동 이전, 1.1.0부터 `MultiProcessDataStoreFactory`로 다중 프로세스 지원 |

> ⚠️ **DataStore는 SharedPreferences의 완전한 상위호환이 아니다.** ① 같은 프로세스에서 같은 파일에 인스턴스를 둘 이상 두면 읽기·갱신 때 `IllegalStateException`이 난다(공식 문서는 DataStore의 모든 기능이 깨질 수 있다고 설명한다). 인스턴스 하나가 쓰기를 직렬화해 일관성을 지키기 때문으로 이해할 수 있다. 싱글턴(최상위 프로퍼티 또는 DI)으로 관리한다. ② **부분 갱신을 지원하지 않는다.** 값 하나를 바꿔도 객체 전체를 다시 쓰는 방식이라 목록처럼 커지는 데이터에는 맞지 않다. 공식 문서도 큰 데이터셋·부분 갱신·참조 무결성이 필요하면 Room을 권한다.

<br />

### 4. Room — 구조화 데이터를 위한 SQLite 추상화

**Room**은 SQLite 위에 **컴파일 타임 SQL 검증·객체 매핑·Flow 통합**을 얹은 Jetpack 라이브러리다. 직접 `SQLiteOpenHelper`를 쓰는 것보다 보일러플레이트와 런타임 오류가 크게 줄어든다.

### 4-1. 도입 기준

| **조건**                 | **이 조건이 Room을 부르는 이유**                                   | **예**                    |
| ------------------------ | ------------------------------------------------------------------ | ------------------------- |
| **조건 조회·정렬·페이징** | 키-값 저장소는 전체를 읽은 뒤 앱에서 걸러야 한다. DB는 쿼리로 일부만 읽는다 | 최근순 20개, 특정 사용자 글 |
| **계속 늘어나는 레코드** | DataStore는 부분 갱신이 없어 한 건 추가에도 전체를 다시 써야 한다       | 채팅 메시지, 검색 기록    |
| **엔티티 간 관계**       | 외래키·조인으로 표현한다                                           | 사용자-게시글-댓글        |
| **서버 데이터의 로컬 사본** | 오프라인 우선(offline-first)으로 목록을 유지한다                | 게시글 캐시               |
| **변경을 UI가 관찰**     | 테이블이 바뀌면 `Flow<List<T>>`가 다시 방출한다                    | 즐겨찾기 목록             |

키 몇 개의 설정, 한 번 읽고 마는 임시 데이터, 바이너리 파일은 Room이 과하다.

<br />

### 4-2. 구성 요소와 사용

```kotlin
@Entity(tableName = "articles")
data class ArticleEntity(
    @PrimaryKey val id: Long,
    val title: String,
    val savedAt: Long,
    val fetchedAt: Long,   // 서버에서 받은 시각 (7-1의 TTL 계산용)
    @ColumnInfo(name = "is_read") val isRead: Boolean = false
)

@Dao
interface ArticleDao {
    @Query("SELECT * FROM articles ORDER BY savedAt DESC LIMIT :limit")
    fun recent(limit: Int): Flow<List<ArticleEntity>>   // 테이블 변경 시 자동 재방출

    @Upsert   // Room 2.5.0+ : 있으면 갱신, 없으면 삽입
    suspend fun upsertAll(items: List<ArticleEntity>)

    @Query("UPDATE articles SET is_read = 1 WHERE id = :id")
    suspend fun markRead(id: Long)
}

@Database(entities = [ArticleEntity::class], version = 2)
abstract class AppDatabase : RoomDatabase() {
    abstract fun articleDao(): ArticleDao
}
```

- **Entity**는 테이블, **DAO**는 쿼리 인터페이스(SQL은 컴파일 때 검증), **Database**는 진입점이자 싱글턴이다. `TypeConverter`로 `Date`·enum을 컬럼으로 바꾸고 `@Relation`·`@Embedded`로 관계를 표현한다
- 2.x에서 메인 스레드의 동기 DAO 호출은 기본적으로 `IllegalStateException`이다. 디스크 I/O가 UI를 막기 때문이다. `allowMainThreadQueries()`로 풀 수 있지만 쓰지 않는다. `suspend`·`Flow` DAO는 Room이 자체 스레드에서 실행한다

**마이그레이션을 빼먹으면** — 사용자 기기의 DB는 `version = 1`, 새 앱 코드는 `version = 2`일 때:

| **앱 업데이트 시 설정**                | **결과**                                                       | **사용자 데이터**   |
| -------------------------------------- | -------------------------------------------------------------- | ------------------- |
| `Migration(1, 2)` 제공                 | `ALTER TABLE` 등을 실행해 스키마만 변경                        | **유지**            |
| 마이그레이션 없음                      | `IllegalStateException`(1에서 2로의 마이그레이션이 필요하나 없음) | 앱이 DB를 못 연다   |
| `fallbackToDestructiveMigration()`     | 테이블을 지우고 새로 만든다                                    | **전부 삭제**       |

개발 중에는 편하지만, 출시 후 `fallbackToDestructiveMigration()`은 업데이트한 모든 사용자의 로컬 데이터를 지운다. 릴리스에서는 명시적 `Migration`을 쓴다.

<br />

### 5. 파일 저장소와 범위 지정 저장소

| **위치 (API)**                        | **앱 삭제 시** | **용도·권한**                                      |
| ------------------------------------- | -------------- | -------------------------------------------------- |
| **내부 저장소** `filesDir`            | 삭제           | 앱 전용 파일. 권한 불필요                          |
| **내부 캐시** `cacheDir`              | 삭제           | 재생성 가능한 임시 데이터. 시스템이 지울 수 있음   |
| **외부 앱 전용** `getExternalFilesDir()` | 삭제        | 큰 파일. API 19+ 권한 불필요. SD 카드가 빠지면 접근 불가 |
| **공유 미디어** `MediaStore`          | **유지**       | 사진·동영상·음악. 아래 권한 규칙 참고              |
| **문서·임의 파일** SAF                | 유지           | 사용자가 고른 문서. 선택 자체가 권한               |

- Android 10(API 29)부터 **범위 지정 저장소**가 적용되어 외부 저장소를 자유롭게 읽고 쓸 수 없다
- **MediaStore 권한**: API 29+에서 **앱이 직접 만든 미디어**는 권한 없이 읽고 고친다. **다른 앱이 만든 미디어**를 읽으려면 저장소 권한이 필요하다(버전에 따라 `READ_MEDIA_IMAGES` 등 또는 `READ_EXTERNAL_STORAGE`). 앱을 지웠다 다시 설치한 뒤에는 이전에 만든 파일도 권한이 필요하다. `READ_MEDIA_IMAGES`·`READ_MEDIA_VIDEO`는 Google Play 정책상 쓸 수 있는 경우가 제한되므로 **사진 선택기(photo picker)**가 권장된다

**`cacheDir`에 둘 수 있는 것과 없는 것** — 저장 공간이 부족하면 시스템이 이 파일을 지울 수 있고, 사용자가 캐시를 지워도 사라진다. 공식 문서도 읽기 전에 파일이 있는지 확인하라고 하고, 시스템 정리에 기대지 말고 앱이 직접 관리하라고 한다.

| **cacheDir에 둔다**                  | **cacheDir에 두지 않는다**                          |
| ------------------------------------ | --------------------------------------------------- |
| 다시 내려받을 수 있는 이미지 썸네일  | 사용자가 작성한 글·사진 등 **유일한 사본**          |
| 서버에서 재조회할 수 있는 응답 사본  | 서버에 아직 못 보낸 변경(동기화 큐)                 |
| 변환·압축 중간 산출물                | 로그인 상태·설정처럼 사라지면 동작이 달라지는 값    |

지워질 걸 전제로 설계한다는 것은 **파일이 없을 때 만들어 내는 경로를 함께 두는 것**이다.

```kotlin
suspend fun thumbnail(id: String): File {
    val f = File(context.cacheDir, "thumb_$id.jpg")
    if (f.exists()) return f                  // 있으면 재사용
    return download(id).copyTo(f, overwrite = true)   // 지워졌으면 다시 받는다
}
```

<br />

### 6. 앱 삭제·재설치·기기 변경 시 로컬 데이터의 운명

앱을 지우면 앱 전용 저장소(`filesDir`·DB·SharedPreferences·DataStore 파일·외부 앱 전용)가 함께 지워진다. 그런데 **같은 계정으로 다시 설치하거나 새 기기를 설정하면 Auto Backup이 일부를 되돌려 준다.**

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-aos/unit07/backup-restore.png" width="100%">

그림의 ③에 주목한다. 복원은 **파일을 그대로 되돌릴 뿐**, 그 파일이 의존하는 기기 쪽 상태(Keystore 키, 서버가 기기별로 발급한 토큰)까지 되돌리지는 않는다.

| **항목**           | **Auto Backup 규칙**                                                                               |
| ------------------ | -------------------------------------------------------------------------------------------------- |
| **대상(기본)**     | SharedPreferences, `filesDir`, DB(`getDatabasePath`), `getExternalFilesDir()` — DataStore 파일도 `files/datastore/`에 있어 포함 |
| **항상 제외**      | `cacheDir`, `codeCacheDir`, `noBackupFilesDir`                                                     |
| **한도·시점**      | 앱당 25MB(넘으면 백업 안 함). 사용자가 백업을 켜고, 마지막 백업 후 24시간이 지났고, 기기가 유휴이며 Wi-Fi일 때(사용자가 모바일 데이터 백업을 허용했다면 예외). 복원은 설치 직후 앱 실행 전 |
| **켜고 끄기**      | API 23+ 대상 앱은 자동 참여. `android:allowBackup` 기본값은 `true`                                 |

**제외하는 법** — Android 12(API 31) 이상 대상 앱은 `android:dataExtractionRules`, Android 11 이하는 `android:fullBackupContent`에 XML을 연결한다. `<include>`를 하나라도 쓰면 그 파일만 백업되고, `<exclude>`가 `<include>`보다 우선한다.

```xml
<!-- res/xml/data_extraction_rules.xml -->
<data-extraction-rules>
  <cloud-backup>
    <exclude domain="sharedpref" path="auth.xml"/>
    <exclude domain="file" path="datastore/session.preferences_pb"/>
  </cloud-backup>
  <device-transfer>
    <exclude domain="sharedpref" path="auth.xml"/>
    <exclude domain="file" path="datastore/session.preferences_pb"/>
  </device-transfer>
</data-extraction-rules>
```

> ⚠️ 설정·DB처럼 복원돼도 무해한 것과 달리, **인증 토큰 파일과 기기별 식별자(FCM 등록 토큰)는 제외 대상**이다. Keystore 키는 백업되지 않아 복원된 암호문을 풀 수 없고(Keystore는 unit10 참고), 낡은 FCM 토큰은 앱을 예상 밖으로 동작시킨다. 이런 값은 백업에 기대지 말고 재설치 후 **다시 로그인·재발급**하도록 설계한다. 민감 데이터 앱이라면 `allowBackup="false"`도 선택지다. 설정 파일과 민감 상태는 **DataStore 파일을 나눠** 규칙을 따로 건다.

**로컬에 두는가, 서버에 두는가** — 로컬에만 있는 데이터는 앱 삭제·기기 분실 때 사라진다. 기준은 "사라져도 되는가"다.

| **데이터**                              | **둘 곳**                      | **이유**                                       |
| --------------------------------------- | ------------------------------ | ---------------------------------------------- |
| **사용자가 만든 콘텐츠·계정·결제 내역** | **서버가 원본**, 로컬은 사본   | 잃으면 복구할 수 없다                          |
| **서버에서 다시 받는 목록·응답**        | 로컬 캐시(Room·파일)           | 지워져도 다시 받으면 된다                      |
| **기기 고유 설정·식별자**               | 로컬 전용, 백업 제외           | 다른 기기에서는 의미가 없다                    |
| **인증 토큰**                           | 로컬(암호화), 백업 제외        | 재설치 후 재로그인으로 복구                    |
| **서버에 아직 못 보낸 작성물**          | 로컬(Room) → 동기화 후 서버    | 동기화 전까지 로컬이 **유일한 사본**           |

<br />

### 7. 서버 데이터의 로컬 캐시와 동기화

### 7-1. 메모리 캐시와 디스크 캐시 (+ 만료)

| **항목**      | **메모리 캐시**                          | **디스크 캐시 (Room·파일)**                 |
| ------------- | ---------------------------------------- | ------------------------------------------- |
| **수명**      | 프로세스가 죽으면 사라짐 (unit04 참고)   | 프로세스를 넘어 유지, 앱 삭제 때까지        |
| **속도**      | 가장 빠름                                | 디스크 I/O                                  |
| **용량**      | 힙 안에서 제한적 (`LruCache`로 상한 관리) | 훨씬 큼 (사용 가능한 저장 공간)             |
| **쓰는 상황** | 스크롤 중 반복 접근하는 비트맵, 방금 본 화면의 데이터 | 오프라인 표시, 콜드 스타트 직후 즉시 표시   |

둘은 겹쳐 쓴다. 메모리에서 찾고, 없으면 디스크, 그래도 없으면 서버 순이다.

**만료(TTL) 관리** — 레코드에 `fetchedAt`을 함께 저장하고 읽을 때 현재 시각과 비교한다. TTL은 **데이터가 얼마나 빨리 낡는지**로 정한다. 시세처럼 바로 낡는 값은 짧게, 약관처럼 거의 안 바뀌는 값은 길게 둔다. 시간 만료와 별개로, 사용자가 수정한 직후에는 해당 항목을 **즉시 무효화**하고, 디스크 캐시는 용량 상한을 넘으면 오래된 것부터 지운다.

```kotlin
fun isFresh(e: ArticleEntity, ttlMs: Long) = now() - e.fetchedAt < ttlMs
```

<br />

### 7-2. 낡은 데이터(stale data)에 대응하기

| **전략**                 | **동작**                                                | **적합한 경우**                  |
| ------------------------ | ------------------------------------------------------- | -------------------------------- |
| **캐시 우선**            | TTL 안이면 네트워크를 건너뛴다                          | 거의 안 바뀌는 데이터            |
| **네트워크 우선**        | 서버를 먼저 호출하고, 실패하면 캐시를 보여 준다         | 항상 최신이어야 하는 데이터      |
| **stale-while-revalidate** | **낡았어도 캐시를 먼저 보여 주고**, 뒤에서 갱신한다   | 목록·피드처럼 빠른 첫 화면이 중요한 경우 |

stale-while-revalidate는 원래 HTTP `Cache-Control` 확장(RFC 5861)이다. 앱 레벨에서는 Room을 화면의 원본으로 삼으면 자연스럽게 만들어진다(HTTP 캐시는 common-web unit09, 네트워크 재시도는 unit08 참고).

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-aos/unit07/swr-flow.png" width="100%">

그림에서 ②가 ④보다 먼저인 점을 본다. 화면은 서버를 기다리지 않고, ④의 저장이 끝나면 Room의 Flow가 알아서 새 값을 방출한다.

```kotlin
fun articles(): Flow<List<ArticleEntity>> = dao.recent(20)   // ① 화면은 항상 로컬만 구독

suspend fun refresh() {                                       // ② 화면 진입·당겨서 새로고침 때 호출
    val remote = api.fetchArticles()
    dao.upsertAll(remote.map { it.toEntity(fetchedAt = now()) })  // ③ 저장하면 ①이 다시 방출
}
```

갱신에 실패하면 화면은 캐시를 그대로 두고 "마지막 갱신 시각"이나 오류 안내를 덧붙인다. 읽기를 로컬 한 곳으로 모으는 구조(단일 진실 공급원)의 이유는 unit09를 참고한다.

<br />

### 8. 잃으면 안 되는 입력의 임시 저장

입력 중인 화면 상태는 구성 변경과 프로세스 종료에서 살리는 도구(ViewModel·`SavedStateHandle`)를 먼저 쓴다(unit03 참고). 그 수명은 **사용자가 앱을 완전히 닫거나 기기를 재부팅하기 전까지**다. 작성 중인 글처럼 잃으면 곤란한 입력은 한 단계 더 가서 **영구 저장소(Room 초안 테이블, 단일 값이면 DataStore)**에 저장한다.

저장 시점은 세 가지를 섞는다: ① 입력이 **잠시 멈췄을 때**(디바운스), ② 화면을 **떠날 때**(`onStop`, unit02 참고), ③ 사용자가 **저장을 누를 때**.

| **저장 빈도**           | **얻는 것**                 | **치르는 값**                                      |
| ----------------------- | --------------------------- | -------------------------------------------------- |
| **키 입력마다**         | 유실 구간이 거의 없다       | 디스크 쓰기가 잦아 배터리·지연 부담                |
| **디바운스**            | 쓰기 횟수가 크게 준다       | 최대 디바운스 시간만큼의 입력은 유실될 수 있다     |
| **화면 이탈 때만**      | 쓰기가 가장 적다            | 이탈 전에 프로세스가 죽거나 크래시하면 전부 유실   |

```kotlin
draftText
    .debounce(500)                       // 입력이 0.5초 멈추면 (값은 예시)
    .distinctUntilChanged()
    .onEach { dao.upsertDraft(DraftEntity(id, it, now())) }
    .launchIn(viewModelScope)
```

`viewModelScope`는 화면을 떠나면 취소되므로 **대기 중이던 마지막 입력**이 사라질 수 있다. 그래서 `onStop`에서 현재 값을 한 번 더 저장한다. 프로세스 종료 상황을 재현하는 방법은 unit03을 참고한다.

<br />

### 9. 정리 — 면접·실무 체크포인트

| **질문**                                          | **핵심 답변**                                                                                     |
| ------------------------------------------------- | ------------------------------------------------------------------------------------------------- |
| **SharedPreferences 대신 DataStore를 쓰는 이유는?** | 코루틴 기반 비동기 I/O, 원자적 편집, 오류 전달, Flow 관찰. `apply()`가 생명주기 전환에서 메인을 막는 문제 해소 |
| **Room 마이그레이션을 빼먹으면?**                 | 마이그레이션 없음 → 예외, `fallbackToDestructiveMigration` → **사용자 데이터 삭제**                |
| **이미지를 DB에 넣으면 안 되는 이유는?**          | 큰 BLOB가 행에 들어가 `SELECT *` 목록 조회가 이미지까지 읽고 DB·백업 용량(25MB 한도)이 커진다. 파일로 저장하고 DB에는 **경로**만 보관 |
| **앱을 지우고 다시 깔면 로컬 데이터는?**          | 앱 전용 저장소는 삭제되지만 Auto Backup이 일부를 복원한다. 토큰·기기 종속 값은 백업 규칙으로 제외    |
| **stale data는 어떻게 다루나?**                   | TTL(`fetchedAt`)과 stale-while-revalidate: 로컬을 먼저 보이고 뒤에서 갱신 |
| **작성 중인 글은 어디에 저장하나?**               | 영구 저장소(Room 초안)에 디바운스와 `onStop` 저장을 함께 사용                                     |
