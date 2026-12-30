## 데이터 영속화 선택

iOS 앱은 종료되어도 남아야 하는 데이터를 어디에 어떻게 저장할지 선택해야 한다. 이 유닛은 `UserDefaults`·`Keychain`·파일·`Core Data`·`SwiftData`의 **동작 원리와 보안 특성**을 비교하고, "이 데이터는 어디에 저장해야 하는가"를 판단하는 기준을 정리한다.

<br>

### 1. 영속화 선택이 중요한 이유

- 저장소마다 **크기 한계·보안 수준·쿼리 능력·동기화 지원**이 다르며, 잘못 고르면 성능 문제나 보안 취약점으로 직결됨
- 대표적인 실수: 인증 토큰을 `UserDefaults`에 저장(평문 노출), 수천 건의 목록을 `UserDefaults`에 통째로 저장(큰 plist 하나를 읽고 씀), 캐시를 Documents 폴더에 저장(백업 용량 낭비)
- "토큰은 어디에 저장하나요?"와 "Core Data와 SwiftData의 차이는?"은 iOS 면접에서 거의 매번 등장함

<br>

### 2. 저장소 한눈에 비교

| **저장소**       | **적합한 데이터**                                  | **보안과 쿼리**                           |
| ---------------- | -------------------------------------------------- | ----------------------------------------- |
| **UserDefaults** | 설정값·플래그처럼 **작고 단순한 값** (키-값 plist)   | 암호화 없음(평문), 쿼리 없음               |
| **Keychain**     | 토큰·비밀번호·인증서 등 **민감 정보**                | 하드웨어 기반 시스템 암호화, 쿼리 없음      |
| **파일**         | 이미지·문서·JSON 스냅샷 등 **덩어리 데이터**          | Data Protection 클래스로 파일 보호, 쿼리 없음 |
| **Core Data**    | **관계가 있는 구조화 데이터**, 대량 목록 (객체 그래프, 기본 SQLite 저장) | 파일 보호 + 선택적 암호화, **쿼리 있음** |
| **SwiftData**    | Core Data와 같은 용도, **SwiftUI 중심 새 프로젝트** (iOS 17 이상) | Core Data와 동일, **쿼리 있음** |

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-ios/unit05/storage-decision.png" width="100%">

> 💡 외부 라이브러리(Realm, SQLite 래퍼, GRDB 등)는 이 순서로 걸러 낸 뒤, 팀의 요구에 따라 추가로 검토한다.

<br>

### 3. UserDefaults

- `Library/Preferences/<번들ID>.plist` **한 파일**에 모든 키가 들어 있고, 앱 실행 시 전체 내용이 메모리에 캐시되므로 읽기가 빠름
- 저장할 수 있는 타입은 plist 호환 타입(`String`·`Int`·`Bool`·`Data`·`Date`·배열·딕셔너리)뿐이며, 커스텀 타입은 `Codable`로 `Data`로 바꿔 저장함
- 파일이 하나라서 큰 값을 넣으면 그 비용(로드 시간·메모리·파일 쓰기)을 **다른 모든 키가 함께 부담**함. 그래서 목록·이미지는 파일이나 DB로 보냄

```swift
struct DisplaySettings: Codable {
    var isDarkMode: Bool
    var fontScale: Double
}

enum SettingsStore {
    private static let key = "displaySettings"

    static func save(_ settings: DisplaySettings) {
        if let data = try? JSONEncoder().encode(settings) {
            UserDefaults.standard.set(data, forKey: key)
        }
    }

    static func load() -> DisplaySettings {
        guard let data = UserDefaults.standard.data(forKey: key),
              let s = try? JSONDecoder().decode(DisplaySettings.self, from: data)
        else { return DisplaySettings(isDarkMode: false, fontScale: 1.0) }
        return s
    }
}
```

> ⚠️ `UserDefaults`는 **암호화되지 않은 plist**다. 탈옥 기기나 백업 파일에서 그대로 읽을 수 있으므로 토큰·비밀번호·개인정보를 넣으면 안 된다. 익스텐션과 값을 공유하려면 `UserDefaults(suiteName:)`과 App Group을 사용한다(unit07 참고).

<br>

### 4. Keychain

Keychain은 Security 프레임워크가 제공하는 **시스템 수준의 하드웨어 기반 암호화 저장소**다. 항목은 AES-256-GCM 키로 암호화되고, 비밀 값을 꺼낼 때마다 Secure Enclave를 거치며 접근 조건(ACL)도 Secure Enclave 안에서 평가된다 (Apple Platform Security). 값이 앱 파일이 아니라 시스템이 관리하는 암호화 저장소에 있으므로, plist처럼 파일을 열어 읽는 방식이 통하지 않는다.

항목의 종류는 `kSecClass`(일반 비밀번호·인터넷 비밀번호·인증서·키 등)로 정하고, 식별 속성은 종류마다 다르다. 토큰 저장에 흔히 쓰는 일반 비밀번호는 `kSecAttrService`·`kSecAttrAccount` 조합으로 식별한다. 접근 가능 시점은 `kSecAttrAccessible`로 지정한다.

| **속성값**                    | **접근 가능 시점**                                  | **쓰는 경우**                  |
| ----------------------------- | --------------------------------------------------- | ------------------------------ |
| **WhenUnlocked** (미지정 시 기본값) | 기기 잠금 해제 상태에서만                       | 포그라운드에서만 쓰는 값        |
| **AfterFirstUnlock**          | 재부팅 후 첫 잠금 해제부터 다음 재부팅까지            | 백그라운드 작업에서 읽어야 하는 값 |
| **WhenPasscodeSet**           | 잠금 해제 상태 + 기기에 암호가 있을 때만 저장 가능. 암호를 지우면 항목 삭제 | 매우 민감한 값 |
| **`…ThisDeviceOnly` 접미사**  | 위 조건 그대로, 단 다른 기기에 백업을 복원할 때 이전되지 않음 | 기기에 묶어야 하는 값 |

Apple은 "앱이 허용하는 가장 제한적인 값을 쓰라"고 안내한다. 아래 코드는 포그라운드 전용 토큰이라는 가정으로 `WhenUnlockedThisDeviceOnly`를 쓴다.

```swift
import Security

enum KeychainStore {
    private static func query(_ service: String, _ account: String) -> [String: Any] {
        [kSecClass as String: kSecClassGenericPassword,
         kSecAttrService as String: service,
         kSecAttrAccount as String: account]
    }

    static func save(_ value: Data, service: String, account: String) throws {
        let q = query(service, account)
        // 갱신 먼저: 삭제 후 추가는 추가가 실패하면 기존 값까지 잃음
        var status = SecItemUpdate(q as CFDictionary,
                                   [kSecValueData as String: value] as CFDictionary)
        if status == errSecItemNotFound {
            var attrs = q
            attrs[kSecValueData as String] = value
            attrs[kSecAttrAccessible as String] = kSecAttrAccessibleWhenUnlockedThisDeviceOnly
            status = SecItemAdd(attrs as CFDictionary, nil)
        }
        guard status == errSecSuccess else { throw KeychainError.unhandled(status) }
    }

    static func read(service: String, account: String) throws -> Data? {
        var q = query(service, account)
        q[kSecReturnData as String] = true
        q[kSecMatchLimit as String] = kSecMatchLimitOne
        var result: AnyObject?
        let status = SecItemCopyMatching(q as CFDictionary, &result)
        if status == errSecItemNotFound { return nil }
        guard status == errSecSuccess else { throw KeychainError.unhandled(status) }
        return result as? Data
    }
}

enum KeychainError: Error { case unhandled(OSStatus) }
```

- 값을 바꿀 때 `SecItemDelete` 후 `SecItemAdd`로 교체하는 방식도 쓰이지만, 삭제만 성공하고 추가가 실패하면 기존 값을 잃으므로 위 코드는 `SecItemUpdate`를 먼저 시도함
- 같은 팀 ID의 앱끼리는 **Keychain Access Group**으로 항목을 공유할 수 있음
- C 스타일 API(`SecItemAdd`·`SecItemCopyMatching`)가 불편하므로 실무에서는 얇은 래퍼를 만들어 사용함

> 💡 Keychain 항목은 **앱을 삭제해도 남아 있을 수 있다**. 다만 Apple이 보장하는 동작이 아니라 구현 세부 사항이므로(Apple 개발자 포럼의 DTS 답변), 남는다고도 지워진다고도 가정하지 않는다. 재설치 후 "로그아웃했는데 로그인되어 있다"는 문제를 막으려면, 앱 삭제와 함께 사라지는 `UserDefaults`에 첫 실행 플래그를 두고 플래그가 없으면 Keychain 항목을 정리한다.

<br>

### 5. 파일 시스템과 디렉터리 정책

앱 샌드박스 안의 디렉터리는 **백업 여부와 시스템의 자동 정리 여부**가 다르다 (샌드박스 구조는 unit07 참고).

| **디렉터리**                    | **백업 · 시스템 삭제**                       | **용도**                                   |
| ------------------------------- | -------------------------------------------- | ------------------------------------------ |
| **Documents**                   | 백업 포함, 삭제 없음                          | 사용자가 만든 문서, 재생성 불가능한 데이터 (파일 공유로 노출 가능) |
| **Library/Application Support** | 백업 포함, 삭제 없음                          | 앱이 만든 DB 파일·설정 등 사용자에게 안 보이는 데이터 |
| **Library/Caches**              | 백업 제외, 디스크가 매우 부족할 때 삭제 가능   | 재다운로드·재생성 가능한 이미지·응답 캐시   |
| **tmp**                         | 백업 제외, 앱이 실행 중이 아닐 때 삭제 가능    | 처리 중 임시 파일                           |

파일 단위 보호는 `FileProtectionType`(`.complete`, `.completeUnlessOpen`, `.completeUntilFirstUserAuthentication`)으로 지정한다. 잠금 상태에서 백그라운드 작업이 파일에 접근해야 한다면 `.complete`는 피해야 한다.

<br>

### 5-1. Caches와 tmp: 사라질 것을 전제로 설계

- Apple 문서상 Caches는 디스크가 매우 부족할 때 드물게 삭제되며, 앱이 실행 중일 때는 삭제되지 않음. tmp는 앱이 실행 중이 아닐 때 정리될 수 있음
- 따라서 **다음 실행 때 파일이 없을 수 있다**고 보고, 접근 경로 하나에서 "있으면 쓰고 없으면 다시 만든다"로 처리함
- 원본이 이 파일뿐인 데이터는 Caches에 두면 안 됨. Caches의 파일은 항상 **원본의 사본**이어야 함

```swift
func imageData(for url: URL) async throws -> Data {
    let file = cacheDir.appendingPathComponent(url.lastPathComponent)
    if let data = try? Data(contentsOf: file) { return data }   // 캐시 적중
    let (data, _) = try await URLSession.shared.data(from: url) // 삭제됐으면 재다운로드
    try? data.write(to: file, options: .atomic)
    return data
}
```

<br>

### 5-2. 백업에서 제외할 파일

Caches와 tmp는 시스템이 지울 수 있는 자리라 백업에서 기본 제외된다. 문제는 **정리되면 곤란하지만 백업할 필요도 없는 파일**이다. 이런 파일을 Documents나 Application Support에 두면 사용자의 iCloud 백업 용량만 불필요하게 차지한다.

| **데이터 성격**                               | **둘 곳**                        | **백업**                     |
| --------------------------------------------- | -------------------------------- | ---------------------------- |
| 재생성 가능, 사라져도 무방 (이미지 캐시)         | Caches                           | 기본 제외                    |
| 재생성 가능하지만 사라지면 곤란 (내려받은 영상)   | Application Support              | `isExcludedFromBackup = true` |
| 재생성 불가 (사용자 문서, DB)                   | Documents / Application Support  | 포함                         |

```swift
var url = downloadsURL
var values = URLResourceValues()
values.isExcludedFromBackup = true
try url.setResourceValues(values)
```

- 이 값은 시스템에 주는 **힌트**이며 백업·복원에서 절대 빠진다는 보장은 아님 (Apple 문서)
- 파일 작업이 값을 초기화할 수 있어 **파일을 저장할 때마다 다시 설정**해야 함
- 제외한 파일은 복원된 기기에 없을 수 있으므로 5-1처럼 다시 받는 경로를 갖춤

<br>

### 5-3. 쓰는 도중 종료되어도 깨지지 않게 저장

같은 파일에 직접 쓰다가 앱이 종료되면 중간까지만 쓰인 파일이 남아 다음 실행에서 디코딩이 실패한다. `.atomic` 옵션은 **임시 파일에 먼저 쓰고, 쓰기가 끝나면 원본을 교체**한다. 도중에 끊겨도 원본은 이전 상태 그대로다.

```swift
let data = try JSONEncoder().encode(notes)
try data.write(to: fileURL, options: .atomic)
```

<br>

### 5-4. Codable JSON 파일의 한계와 DB로의 이전

JSON 파일은 즐겨찾기 목록이나 마지막 응답 스냅샷처럼 **항상 통째로 읽어 보여 주는 데이터**에 적합하다. 한계는 파일이 쿼리를 모른다는 데서 나온다.

| **항목**       | **JSON 파일**                                  | **Core Data / SwiftData**              |
| -------------- | ---------------------------------------------- | -------------------------------------- |
| **읽기**       | 전체를 읽어 디코딩한 뒤 메모리에서 필터          | 조건에 맞는 객체만 저장소에서 가져옴    |
| **수정**       | 한 건만 바뀌어도 전체를 다시 인코딩해 씀         | 바뀐 객체만 저장                        |
| **관계·정렬**  | 직접 구현                                      | 관계 정의와 정렬 조건을 지원            |

- 이전 신호: 로드·저장 시간이 체감되거나 메모리가 눈에 띄게 늘 때, 일부만 조회·검색·정렬하거나 객체 간 관계가 필요해질 때. 건수 기준은 정해져 있지 않으므로 로드·저장 시간을 측정해 판단함
- 이전 절차:
  1. 스키마를 JSON 모델의 필드와 같게 만든다
  2. 첫 실행 시 JSON 파일이 있고 "이전 완료" 표시가 없으면, 백그라운드 컨텍스트에서 디코딩해 insert하고 `save()`한다
  3. `save()`가 성공한 뒤에 완료 표시를 남기고 JSON 파일을 삭제한다
  4. 도중에 종료되면 완료 표시가 없으므로 다음 실행에서 다시 수행한다. 중복 삽입은 고유 id로 막는다

<br>

### 6. Core Data와 SwiftData

### 6-1. Core Data의 구조와 스레드 규칙

Core Data는 데이터베이스가 아니라 **객체 그래프 관리 프레임워크**다. 저장 방식은 SQLite가 기본이지만, 개발자는 SQL이 아니라 관리 객체(`NSManagedObject`)를 다룬다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-ios/unit05/coredata-stack.png" width="100%">

- **보호와 학습 비용**: 저장소 파일에는 파일 보호(Data Protection)가 적용되고 암호화는 선택 사항임. 성숙하고 강력하지만 모델·코디네이터·컨텍스트와 아래의 큐 규칙, 병합 정책까지 익혀야 해서 **학습 비용이 높은 편**임
- **컨텍스트는 큐에 묶임**: `viewContext`는 메인 큐, `newBackgroundContext()`·`performBackgroundTask`는 private 큐에서 실행됨. 객체는 만든 컨텍스트의 큐에서만 접근하고, 다른 컨텍스트로는 `objectID`로 넘김
- **메인에서 오래 걸리는 일은 금물**: 메인 스레드는 화면 그리기와 터치 처리를 맡으므로, 대량 fetch·save가 끝날 때까지 UI가 멈추거나 끊김. 대량 작업은 백그라운드 컨텍스트로 보냄
- **지연 로딩(faulting)**: 관계 객체는 실제 접근 시점까지 로드하지 않아 메모리를 아낌
- 스키마 변경 시 **경량 마이그레이션**(속성 추가 등)은 자동, 구조가 크게 바뀌면 매핑 모델이 필요함

```swift
let request: NSFetchRequest<Note> = Note.fetchRequest()
request.predicate = NSPredicate(format: "isArchived == NO AND updatedAt >= %@", since as NSDate)
request.sortDescriptors = [NSSortDescriptor(key: "updatedAt", ascending: false)]
request.fetchLimit = 50

container.performBackgroundTask { context in
    let ids = ((try? context.fetch(request)) ?? []).map(\.objectID)
    DispatchQueue.main.async {
        let notes = ids.map { container.viewContext.object(with: $0) }  // 메인에서 다시 꺼냄
    }
}
```

<br>

### 6-2. 같은 객체를 동시에 수정할 때: 병합 정책

컨텍스트마다 객체 사본을 따로 들고 있다. 두 컨텍스트가 같은 객체를 고친 뒤 차례로 저장하면, 나중에 저장하는 쪽은 저장소 값이 이미 바뀐 것을 만난다. 어떻게 처리할지는 컨텍스트의 `mergePolicy`가 정한다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-ios/unit05/merge-conflict.png" width="100%">

| **정책**                       | **충돌 시 동작**                                    |
| ------------------------------ | --------------------------------------------------- |
| **error** (기본값)             | 저장이 실패하고 오류가 반환됨                         |
| **mergeByPropertyObjectTrump** | 속성 단위로 병합하되, 같은 속성은 메모리의 변경이 이김 |
| **mergeByPropertyStoreTrump**  | 속성 단위로 병합하되, 같은 속성은 저장소 값이 이김     |
| **overwrite**                  | 저장된 객체 전체를 내 값으로 덮어씀                   |
| **rollback**                   | 저장하지 않은 내 변경을 버림                          |

```swift
context.mergePolicy = NSMergePolicy.mergeByPropertyObjectTrump  // 사용자 입력을 우선
```

사용자가 방금 입력한 값을 지키려면 UI 쪽 컨텍스트에 ObjectTrump를, 서버에서 받은 값을 반영하는 컨텍스트에는 StoreTrump를 주는 식으로 쓰는 쪽마다 다르게 정한다. 백그라운드 저장 결과를 `viewContext`에 반영하는 일은 병합 정책이 아니라 `automaticallyMergesChangesFromParent`로 설정한다.

<br>

### 6-3. SwiftData

SwiftData(iOS 17 이상)는 Core Data의 저장 계층을 그대로 쓰면서 **Swift 매크로와 타입 안전한 API**로 감싼 것이다.

```swift
@Model
final class Note {
    var title: String
    var updatedAt: Date
    var isArchived: Bool
    @Relationship(deleteRule: .cascade) var attachments: [Attachment] = []

    init(title: String, updatedAt: Date = .now, isArchived: Bool = false) {
        self.title = title
        self.updatedAt = updatedAt
        self.isArchived = isArchived
    }
}

// 조회: #Predicate 매크로로 컴파일 타임 검증
let descriptor = FetchDescriptor<Note>(
    predicate: #Predicate { !$0.isArchived },
    sortBy: [SortDescriptor(\.updatedAt, order: .reverse)]
)
let notes = try modelContext.fetch(descriptor)
```

| **항목**       | **Core Data**                              | **SwiftData**                            |
| -------------- | ------------------------------------------ | ---------------------------------------- |
| **모델 정의**  | `.xcdatamodeld` 에디터 + `NSManagedObject`  | `@Model` 매크로가 붙은 Swift 클래스        |
| **조회 조건**  | 문자열 `NSPredicate` (오타는 런타임에 발견) | `#Predicate` 매크로 (컴파일 타임 검증)     |
| **UI 연동**    | `NSFetchedResultsController`                | SwiftUI `@Query`로 자동 갱신              |
| **최소 버전**  | 오래전부터 지원                             | **iOS 17 이상**                           |

- **스레드 설계**: SwiftUI 환경에 주입되는 `ModelContext`는 메인 액터에 묶여 있고 변경을 자동 저장함. 백그라운드 작업은 `@ModelActor`로 만든 액터가 자기 컨텍스트로 직렬 처리하며, 모델 객체 대신 식별자(`persistentModelID`)를 경계 너머로 넘김

- **선택**: Core Data는 오래 쓰여 와서 자료와 사례가 많고, SwiftData는 iOS 17부터 쓸 수 있는 Core Data 위의 새 API라 지원 하한이 선택을 좌우함

> ⚠️ iOS 16 이하를 지원해야 하면 SwiftData는 선택지가 아니다. UIKit 프로젝트에서도 `ModelContainer`로 `ModelContext`를 직접 만들어 쓸 수 있다. 다만 화면 자동 갱신을 맡는 `@Query`는 SwiftUI 뷰에서 쓰는 매크로라, UIKit에서는 갱신 코드를 직접 짜야 한다. 이미 Core Data 스택이 있고 옮길 이유가 없다면 유지한다.

<br>

### 7. 데이터가 늘어 조회가 느려질 때

수만 건이 되어 느려졌다면 고치기 전에 **측정부터** 한다. 느린 구간이 메인 스레드라면 백그라운드 컨텍스트로 옮기고, 가져오는 양(`fetchLimit` 등)과 조건 속성의 인덱스, 관계 접근 시 건마다 터지는 fault, 객체마다 호출하는 `save()`를 차례로 점검한다. 조회 튜닝의 일반 원리는 database unit18, 인덱스 원리는 database unit14를 참고한다.

<br>

### 8. 면접·실무 체크포인트

- **인증 토큰 저장 위치**: Keychain. `UserDefaults`는 평문 plist라 부적합함. 백그라운드에서 읽어야 하면 `AfterFirstUnlock`
- **Caches vs Documents**: 재생성 가능 여부로 구분하고, 사라져도 다시 만드는 경로를 갖춤. 재생성 가능한 대용량이 Documents에 있다면 `isExcludedFromBackup`
- **Core Data는 DB인가?**: 아니다. 객체 그래프 관리 프레임워크이며 SQLite는 기본 저장 방식일 뿐임. 컨텍스트는 자기 큐에서만 쓰고, 동시 수정은 `mergePolicy`가 결정함(기본은 저장 실패)
- **SwiftData를 쓰지 못하는 조건**: iOS 16 이하 지원. UIKit에서도 `ModelContext`는 직접 만들어 쓸 수 있으나, `@Query`는 SwiftUI 뷰용이라 갱신 코드를 직접 짜야 함
- 샌드박스 디렉터리 구조와 앱 간 데이터 공유는 **unit07**, 민감 정보 취급 원칙은 **unit10**을 참고할 것
