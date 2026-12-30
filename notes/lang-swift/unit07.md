## actor와 데이터 격리

**actor**는 자신의 가변 상태를 **한 번에 하나의 작업만** 접근하도록 격리(isolation)하는 참조 타입으로, Swift Concurrency에서 데이터 경합(data race)을 막는 핵심 도구다. 여기에 "경계를 넘어도 안전한 타입"을 표시하는 **`Sendable`**과 UI 상태를 메인 스레드에 묶는 **`@MainActor`**가 더해져, Swift 6 언어 모드에서는 데이터 경합이 **컴파일 오류**로 검출된다.

<br>

### 1. 데이터 경합과 격리의 필요성

- **데이터 경합**: 두 개 이상의 스레드가 같은 메모리에 동시에 접근하고 그중 하나 이상이 쓰기일 때 발생. 결과가 비결정적이고 재현이 어려운 버그임
- 전통적 해법은 락(`NSLock`)·직렬 큐(`DispatchQueue`)로 **개발자가 규약을 지키는 것**이었으나, 한 곳이라도 빠뜨리면 컴파일러는 알지 못함
- Swift Concurrency는 "**가변 상태는 격리 영역(isolation domain) 안에서만 만진다**"는 규칙을 언어에 내장하고, 영역 사이를 오가는 값은 `Sendable`이어야 한다고 검사함

```swift
// 안티패턴: 클래스 + 락 — 락을 빼먹은 경로가 하나라도 있으면 경합
final class Counter {
    private var value = 0
    private let lock = NSLock()
    func increment() { lock.lock(); value += 1; lock.unlock() }
    var current: Int { value }      // 락 없이 읽음 → 경합 (컴파일러는 침묵)
}

// 개선: actor — 모든 접근이 자동으로 직렬화되고 외부에서는 await가 강제됨
actor SafeCounter {
    private var value = 0
    func increment() { value += 1 }
    var current: Int { value }
}
let counter = SafeCounter()
await counter.increment()
print(await counter.current)       // 외부 접근은 반드시 await
```

<br>

### 2. actor의 동작 원리

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-swift/unit07/actor-mailbox.png" width="100%">

- `actor`는 `class`처럼 참조 타입이지만 상속이 없고, 내부에 **직렬 실행기(serial executor)**와 **메일박스(대기 큐)**를 가짐
- 외부 호출은 큐에 들어가 **한 번에 하나씩** 처리되므로 상태를 동시에 만지는 일이 구조적으로 불가능함
- 액터 **내부**에서 자기 상태에 접근할 때는 `await`가 필요 없고, **다른 액터나 외부**에서 접근할 때만 필요함
- `nonisolated`를 붙인 멤버는 격리 밖에 있다. 불변 `let`, 또는 격리된 상태를 읽지 않는 메서드·계산 프로퍼티에만 쓸 수 있고, 안에서 격리된 멤버를 참조하면 오류이며 시그니처의 타입은 `Sendable`이어야 함

<br>

### 2-1. actor의 비용 — 안전의 대가

컴파일러가 격리를 강제하는 대신 치르는 비용은 세 가지다.

| **비용** | **왜 생기나** | **대응** |
| --- | --- | --- |
| **외부 호출이 전부 `await`** | 요청이 메일박스를 거치므로 **중단 지점**이 생김. 재개 시 다른 스레드에서 이어질 수 있음 | 여러 값이 필요하면 액터 메서드 하나로 묶어 호출 횟수를 줄임 |
| **같은 액터에 요청이 몰리면 줄을 섬** | 동기 구간은 한 번에 하나만 실행됨 | 상태를 나눠 액터를 여러 개로, 읽기 전용 데이터는 값 타입으로 |
| **`await` 사이에 상태가 바뀜** | 중단 중에 다른 요청이 끼어듦 (재진입) | 2-2 |

<br>

### 2-2. 재진입(Reentrancy) 함정

액터는 **중단 지점(`await`)에서 재진입**을 허용한다. 메서드가 `await`로 기다리는 동안 **다른 요청이 끼어들어 상태를 바꿀 수 있다**.

```swift
actor ImageCache {
    private var cache: [URL: Data] = [:]

    func image(for url: URL) async throws -> Data {
        if let cached = cache[url] { return cached }
        let data = try await download(url)      // ← 여기서 중단: 다른 호출이 같은 url을 또 다운로드
        cache[url] = data
        return data
    }
}
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-swift/unit07/reentrancy-timeline.png" width="100%">

그림에서 **호출 2가 들어오는 시점**을 보자. 호출 1이 `await`로 액터를 비웠기 때문에 `cache`는 아직 비어 있다. 경합은 없지만 **같은 URL을 두 번 내려받는다.**

해결은 **`await` 전의 동기 구간에서 "진행 중" 표시를 남기는 것**이다. 확인과 등록 사이에 `await`가 없으므로 그 구간은 원자적이다.

```swift
actor ImageCache {
    private var cache: [URL: Data] = [:]
    private var inFlight: [URL: Task<Data, Error>] = [:]

    func image(for url: URL) async throws -> Data {
        if let cached = cache[url] { return cached }
        if let running = inFlight[url] { return try await running.value }   // 진행 중이면 합류

        let task = Task { try await download(url) }   // 액터 격리를 상속 (4-1)
        inFlight[url] = task                          // await 전에 등록 — 이 구간은 끼어들 수 없음
        defer { inFlight[url] = nil }
        let data = try await task.value
        cache[url] = data
        return data
    }
}
```

- 원칙: **`await` 이후에는 상태를 다시 확인**하고, 깨지면 안 되는 조건(불변식)을 `await` 사이에 걸치지 않게 설계함

> ⚠️ 재진입은 데드락을 막기 위한 의도된 설계다. 두 액터가 서로를 기다리며 막히는 상황을 없애려고 `await` 중에는 다른 요청을 받는다(SE-0306). "액터 = 자동 락"이 아니라 "**동기 구간만 원자적**"이다.

<br>

### 2-3. 액터 안에서 블로킹하면

`await`가 아닌 **동기 블로킹**(오래 걸리는 연산, 동기 I/O, 세마포어 대기)은 재진입이 일어나지 않는다. 두 가지 피해가 겹친다.

| **피해** | **원인** |
| --- | --- |
| **그 액터가 멈춤** | 동기 작업이 끝나기 전에는 메일박스의 다음 요청을 꺼내지 못함 |
| **협력 풀이 마름** | 액터는 협력 스레드 풀(코어 수에 맞춰 제한된 풀) 위에서 돈다. 스레드가 다른 작업의 결과를 기다리며 막히면 나머지 `async` 작업이 스케줄되지 못함 |

최악은 풀 스레드가 전부 막혀 **앱 전체의 `async` 작업이 멈추는 것**이다. 특히 세마포어로 `async` 작업의 결과를 기다리는 패턴이 위험하다. 막힌 스레드를 풀어 줄 작업이 실행될 스레드가 없기 때문이다. Swift 동시성 런타임은 "스레드가 항상 앞으로 진행할 수 있다"는 계약을 전제로 하며, 세마포어·조건 변수는 이 계약을 깨뜨린다(Apple WWDC21 10254). 짧은 임계 구역의 락은 락을 쥔 스레드가 결국 풀어 주므로 계약을 지킨다.

**피하는 방법**

- 블로킹 API 대신 `async` API를 쓴다 (`URLSession`의 async 메서드 등)
- 액터 상태를 읽지 않는 무거운 계산은 `nonisolated` 함수로 빼서 액터 밖에서 돌린다 (4-2)
- 오래 막혀야 한다면 GCD 큐나 직접 만든 스레드에서 처리한다
- 락은 **짧은 임계 구역**에서만 쓴다. `await`는 스레드를 막지 않고 작업만 중단하므로 안전하다

<br>

### 3. Sendable — 격리 경계를 넘을 수 있는 타입

`Sendable`은 "이 값을 다른 격리 영역(스레드·액터)으로 **복사해 보내도 안전하다**"는 표시 프로토콜(marker protocol)이다. 요구 메서드는 없고 컴파일러가 구조를 검사한다.

| **타입 종류**                          | **Sendable 여부**                                    | **비고**                                                        |
| -------------------------------------- | ---------------------------------------------------- | --------------------------------------------------------------- |
| **값 타입 (struct·enum)**              | 모든 저장 프로퍼티가 Sendable이면 **암묵적 준수**    | `public` 타입은 명시 선언 필요                                  |
| **actor**                              | **항상 Sendable**                                    | 상태 접근이 직렬화되므로 참조를 넘겨도 안전                     |
| **final class, 모든 프로퍼티가 `let`** | 명시적으로 `Sendable` 채택 가능                      | 불변이므로 공유해도 안전                                        |
| **가변 프로퍼티가 있는 class**         | **불가**. 단, `@MainActor` 같은 전역 액터로 격리하면 암묵적 준수 | 락으로 직접 보호했다면 `@unchecked Sendable`로 책임 선언        |
| **클로저**                             | `@Sendable`로 표시 시 캡처 값도 Sendable이어야 함    | `Task { }`·`TaskGroup.addTask`의 클로저는 Swift 6.0부터 `@Sendable` 대신 `sending`이라, 넘긴 뒤 다시 쓰지 않는 비Sendable 값도 캡처 가능 |
| **표준 라이브러리 컬렉션**             | 요소가 Sendable이면 **조건부 준수**                  | `[Int]`는 Sendable, `[NSMutableArray]`는 아님                   |

```swift
struct UserDTO: Sendable {              // 모든 프로퍼티가 Sendable → 준수 가능
    let id: Int
    let name: String
}

final class ThreadSafeLogger: @unchecked Sendable {   // 내부에서 락으로 보호함을 개발자가 보증
    private let lock = NSLock()
    private var lines: [String] = []
    func log(_ s: String) { lock.lock(); lines.append(s); lock.unlock() }
}
```

> 💡 값 타입이 동시성에서 유리한 이유가 여기서 드러난다. `struct`는 복사되어 전달되므로 격리 영역이 달라도 서로 간섭하지 않아 대부분 자동으로 `Sendable`이다(unit01 참고). 반면 `class`는 참조가 공유되므로 컴파일러가 안전을 보장할 수 없다.

> ⚠️ `@unchecked Sendable`은 "컴파일러 검사를 끄겠다"는 선언이다. 실제로 동기화가 되어 있지 않다면 Swift 6가 약속하는 경합 검출이 무력화된다. 마이그레이션 중 임시 조치로만 쓰고, 가능하면 액터나 값 타입으로 재설계한다.

<br>

### 4. @MainActor와 Task의 격리 상속

**`@MainActor`**는 메인 스레드에서 실행되는 **전역 액터(global actor)**다. UIKit·SwiftUI의 뷰와 상태는 메인 스레드에서만 만져야 하므로, 이를 타입 시스템으로 보장한다. **타입·메서드·프로퍼티·클로저 어디에나** 붙일 수 있고(지역 변수는 불가), 타입에 붙이면 모든 멤버가 메인 액터에 격리된다.

```swift
@MainActor
final class ProfileViewModel: ObservableObject {
    @Published var name = ""                 // 메인 액터 격리 → 백그라운드에서 대입하면 컴파일 오류

    func load() async {
        let dto = await api.fetchProfile()   // 네트워크 호출은 액터 밖(협력 풀)에서 실행
        name = dto.name                      // await 복귀 후 자동으로 메인 액터로 돌아옴
    }
}

await MainActor.run { label.text = "완료" }   // 특정 블록만 메인에서 실행
```

> 💡 `DispatchQueue.main.async { }`로 감싸던 UI 갱신은 `@MainActor` 격리로 대체된다. 차이는 **컴파일러가 강제**한다는 점이다. 격리되지 않은 곳에서 `await` 없이 `@MainActor` 프로퍼티에 접근하면 실행 전에 오류로 잡힌다.

<br>

### 4-1. Task { }와 Task.detached — 격리를 물려받는가

`Task { }`는 주변 **액터 격리를 상속**하므로 `Task { self.count += 1 }`처럼 액터의 가변 상태와 비Sendable 값을 그대로 다룰 수 있다. 반면 `Task.detached { }`는 격리를 상속하지 않아 캡처하는 값이 Sendable이거나 넘긴 뒤 다시 쓰지 않는 값이어야 한다(unit06 참고).

<br>

### 4-2. 메인 액터의 무거운 계산 빼기

`@MainActor` 안에서 도는 동기 계산은 메인을 붙잡아 UI를 멈춘다. 해법은 **계산을 메인 격리 밖으로 옮기는 것**이다.

```swift
@MainActor
final class ReportViewModel {
    var summary = ""

    func refresh(_ rows: [Row]) async {                       // Row는 Sendable struct
        let text = await Task.detached(priority: .userInitiated) {
            Self.makeSummary(rows)                            // 메인 밖에서 실행
        }.value
        summary = text                                        // 메인으로 복귀 후 대입
    }

    nonisolated private static func makeSummary(_ rows: [Row]) -> String { /* 무거운 계산 */ "" }
}
```

`detached`를 쓸 때의 주의점은 4-1과 같다. **Sendable 값만 캡처**하고, 결과를 메인 상태에 넣을 때는 `await`로 돌아와야 하며, 취소는 직접 확인한다.

`nonisolated async` 함수는 `NonisolatedNonsendingByDefault` 플래그(SE-0461, Swift 6.2)를 켠 모듈에서는 **호출자의 격리**에서 실행된다. 그런 모듈에서 무거운 `async` 함수를 메인 밖으로 빼려면 `@concurrent`를 붙인다(unit06 참고).

<br>

### 5. Swift 6 엄격 동시성(Strict Concurrency)

| **항목**                         | **Swift 5 언어 모드**                                  | **Swift 6 언어 모드**                                  |
| -------------------------------- | ------------------------------------------------------ | ------------------------------------------------------ |
| **비Sendable 값 전달** (`await` 없이 액터 상태에 접근하는 격리 위반은 두 모드 모두 오류) | 기본 무시, `-strict-concurrency=complete`로 **경고**   | **컴파일 오류**                                        |
| **전역 가변 변수 (`var`)**       | 허용                                                   | 오류 — 액터 격리하거나 `let`, 또는 `nonisolated(unsafe)` |
| **점진적 적용**                  | 타깃별 경고 확인 후 정리                               | 타깃(모듈) 단위로 언어 모드 전환 (SwiftPM `.swiftLanguageMode(.v6)`) |
| **Swift 6.2 완화 옵션**          | -                                                      | 기본 격리를 `MainActor`로 두는 설정(SE-0466) 등 도입   |

- Swift 6 **컴파일러**와 Swift 6 **언어 모드**는 다르다. Swift 6 컴파일러로도 Swift 5 언어 모드를 유지할 수 있고, 모드는 모듈(타깃) 단위로 켠다. 순서는 5-3에서 다룬다
- 흔한 오류와 대응: 비Sendable 클래스를 `Task`에 캡처 → 값 타입·액터로 변경, 싱글턴 전역 `var` → `@MainActor` 또는 `actor`로 격리, 콜백 클로저가 메인 격리 상태를 건드림 → `@MainActor` 클로저로 표시

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-swift/unit07/isolation-map.png" width="100%">

<br>

### 5-1. 컴파일 타임 검사의 장점과 한계

**장점**: 테스트로 재현하기 어려운 경합을 실행 전에 잡고, 검사 비용이 실행 시간에 들지 않는다. **한계**는 컴파일러가 "볼 수 있는 정보"까지만 검사한다는 점이다.

| **못 잡는 경우** | **예** | **책임** |
| --- | --- | --- |
| **논리적 경쟁 (race condition)** | `await` 사이에 상태가 바뀌는 재진입 (2-2) | 설계로 막음 (데이터 경합만 막아 줌) |
| **검사를 끄겠다고 약속한 곳** | `@unchecked Sendable`, `nonisolated(unsafe)` | 개발자가 동기화를 보증 |
| **컴파일러가 볼 수 없는 정보** | Swift 6 이전 모듈·Objective-C의 `Sendable`·격리 표시 누락 | 경계에서 직접 방어 (5-2) |
| **블로킹** | 풀 스레드를 막는 세마포어 (2-3) | 데이터 경합이 아니라 컴파일러가 검사하지 않음 |

<br>

### 5-2. 레거시·Objective-C 코드와 만났을 때

`Sendable` 표시가 없는 외부 모듈은 `@preconcurrency import`로 진단을 억제하거나 낮출 수 있지만 **안전해지는 것은 아니다.** 비Sendable 객체를 넘겨야 한다면 객체 대신 `Sendable` 값 타입(DTO)으로 **복사해서** 경계를 넘긴다.

<br>

### 5-3. 기존 GCD 프로젝트에 도입하는 순서

리팩터링을 한꺼번에 하지 않고, Swift 5 모드에서 `complete` 경고를 먼저 켜 정리한 뒤 모듈 단위로 Swift 6 모드로 전환한다. UI 상태는 `@MainActor`로, 직렬 큐·락으로 보호하던 독립 가변 상태는 `actor`로 옮기는 것이 기본이다.

> ⚠️ 직렬 큐의 `async { }` 블록은 끝날 때까지 다른 블록이 끼어들지 못한다. actor로 옮기며 메서드 중간에 `await`를 넣으면 이 보장이 사라진다(2-2). 변환할 때 `await`가 새로 생기는 지점마다 상태를 다시 확인한다.

<br>

### 6. 면접·실무 체크포인트

| **질문**                                              | **핵심 답변**                                                                                  |
| ----------------------------------------------------- | ---------------------------------------------------------------------------------------------- |
| **actor와 class의 차이는?**                           | 상태 접근이 직렬화되고 외부 접근에 `await`가 강제됨. 상속 불가, 항상 Sendable                  |
| **actor의 대가는?**                                   | 외부 호출이 모두 `await`(중단 지점), 한 액터에 몰리면 직렬 대기, 재진입으로 `await` 사이 상태 변화 |
| **actor는 재진입이 가능한가?**                        | 가능하다. `await` 중 다른 요청이 처리되므로 `await` 후 상태를 재확인하고, 진행 중 `Task`를 저장해 중복을 막음 |
| **액터 안에서 블로킹하면?**                           | 그 액터가 멈추고 협력 풀 스레드가 고갈될 수 있음. `async` API·`nonisolated` 분리로 회피            |
| **Sendable이란?**                                     | 격리 경계를 넘어도 안전한 타입임을 나타내는 마커 프로토콜. 값 타입은 대부분 자동 준수          |
| **`Task { }`와 `Task.detached`의 차이는?**            | 앞은 주변 격리·우선순위를 상속하고, 뒤는 상속하지 않아 캡처 값이 격리 경계를 넘음                   |
| **메인에서 무거운 계산이 UI를 멈추면?**               | `nonisolated`/`@concurrent` 함수나 `detached`로 메인 밖에서 계산하고 결과만 메인에서 대입       |
| **컴파일러가 못 잡는 경합은?**                        | 논리적 경쟁, `@unchecked Sendable`·`nonisolated(unsafe)`, 표시 없는 레거시·ObjC 코드           |
| **레거시 코드는 어떻게 다루나?**                      | `@preconcurrency import`, 경계에서 Sendable 값으로 복사. 최후에 `@unchecked`                     |
| **GCD 프로젝트에 엄격한 동시성을 도입하는 순서는?**   | Swift 5 모드에서 `complete` 경고 → 상태 분류(UI는 `@MainActor`, 독립 상태는 `actor`) → 모듈별 6 모드 |

- 격리의 세 도구는 **actor(자체 상태 보호)**, **Sendable(경계 통과 허가)**, **@MainActor(UI 격리)**
- 비Sendable 오류는 주로 **참조 타입 공유**에서 오므로, unit01의 "값 타입 기본" 원칙이 동시성 안전의 출발점임
