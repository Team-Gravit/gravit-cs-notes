## 에러 처리

C 스타일의 `-1` 반환 코드나 `nil`은 호출자가 무시해도 컴파일러가 알려 주지 못하고, 왜 실패했는지도 전달하지 못한다. Swift는 **`throws`로 실패 가능성을 시그니처에 드러내고 `try`로 호출부에 확인을 강제**해 이 문제를 푼다. 실패를 값으로 보관해야 할 때는 **`Result`**를 쓴다. 이 유닛에서는 실패 표현 방식의 선택 기준, `Error`·`throws`·`do-catch`의 동작, Swift 6의 **타입 지정 throws**, 그리고 "어디서 잡고 어디까지 올릴 것인가"라는 **전파 전략**을 정리한다.

<br>

### 1. 실패를 표현하는 네 가지 방법

| **방식**                       | **호출자가 알 수 있는 것**     | **고르는 기준**                                                   |
| ------------------------------ | ------------------------------ | ----------------------------------------------------------------- |
| **Optional 반환**              | 실패했다는 사실뿐(원인 없음)   | 실패 모드가 **하나뿐**이고 원인이 필요 없을 때 (`Int("abc")`, 딕셔너리 조회) |
| **`throws`**                   | 실패 원인(에러 타입·연관값)    | 원인이 여럿이거나 호출자가 **원인별로 다르게 대응**할 때. IO·네트워크·입력 검증 |
| **`Result`**                   | 원인 + 값으로 보관·전달 가능   | 콜백 API, 부분 실패 수집, 결과 캐싱 (4절)                         |
| **`precondition`·`fatalError`** | 없음 — 프로그램이 멈춤         | 호출자가 복구할 수 없는 **프로그래머 오류**                       |

**Optional에서 throws로 바꿀 때의 문제**: 처음에는 `func parseAge(_:) -> Int?`로 충분했는데, 나중에 "비어 있음 / 형식 오류 / 범위 초과"를 구분해 달라는 요구가 생기면 반환 타입만으로는 원인을 담을 수 없다. 시그니처를 `throws -> Int`로 바꾸면 기존 호출부(`if let age = parseAge(s)`)가 **모두 컴파일 오류**가 되므로, 공개 API라면 소스 호환성을 깨는 변경이다. 새 함수를 추가하고 옛 함수는 래퍼로 남겨 단계적으로 옮긴다.

```swift
func parseAge(_ text: String) throws(ParseError) -> Int { ... }    // 새 API

@available(*, deprecated, message: "원인이 필요하면 throws 버전 사용")
func parseAgeOrNil(_ text: String) -> Int? { try? parseAge(text) }   // 옛 호출부는 유지
```

→ 처음부터 원인이 필요해질 가능성이 큰 API(네트워크·파일·파싱)는 Optional 대신 `throws`로 시작하는 편이 안전하다.

<br>

### 2. Swift 에러의 특징

- 에러는 `Error` 프로토콜을 채택한 **아무 타입**이나 될 수 있으며, 관례적으로 열거형으로 정의함
- `throws` 함수는 실패할 수 있음을 **시그니처에 명시**하고, 호출부는 반드시 `try`를 붙여야 함 → 실패 가능성을 "잊는" 것이 컴파일 오류가 됨
- Java·C++의 예외와 달리 **호출 스택을 풀지(unwinding) 않음**. 에러가 특별한 반환 값처럼 호출자에게 전달되므로 오버헤드가 작고, Swift 공식 문서도 `throw`의 성능 특성이 `return`과 비슷하다고 설명함. 어디서 던져질 수 있는지가 코드에 드러남
- 던질 수 있는 에러의 종류는 기본적으로 `any Error`이며, Swift 6부터는 `throws(SomeError)`로 **타입을 지정**할 수 있음(3절)

```swift
enum NetworkError: Error {
    case invalidURL
    case httpStatus(Int)
    case decoding(underlying: Error)     // 원인 에러를 감싸는 연관값
}

func fetchUser(id: Int) async throws -> User {
    guard let url = URL(string: "https://api.example.com/users/\(id)") else {
        throw NetworkError.invalidURL
    }
    let (data, response) = try await URLSession.shared.data(from: url)
    guard let http = response as? HTTPURLResponse,
          (200..<300).contains(http.statusCode) else {
        let code = (response as? HTTPURLResponse)?.statusCode ?? -1
        throw NetworkError.httpStatus(code)
    }
    do {
        return try JSONDecoder().decode(User.self, from: data)
    } catch {
        throw NetworkError.decoding(underlying: error)   // 저수준 → 도메인 에러
    }
}
```

> 💡 "Swift 에러는 예외(exception)인가?"에는 "문법은 비슷하지만 **스택 풀기가 없는 값 기반 전파**이며, `throws`와 `try`로 실패 경로가 정적으로 추적된다"고 답하면 된다.

<br>

### 3. try의 세 형태와 do-catch

| **형태**    | **에러 발생 시 동작**                               | **적합한 상황**                                                       |
| ----------- | --------------------------------------------------- | --------------------------------------------------------------------- |
| **`try`**   | 현재 스코프의 `catch`로 가거나, 함수 밖으로 **전파** | 기본 선택. 처리하거나 위로 올릴 때                                    |
| **`try?`**  | 에러를 버리고 **nil** 반환 (결과는 옵셔널)          | 실패 이유가 중요하지 않고 "없으면 말고"가 자연스러울 때               |
| **`try!`**  | **크래시**                                          | 실패가 곧 프로그래머 오류인 경우(번들 리소스 로드 등). 외부 입력에는 금지 |

```swift
do {
    let user = try await fetchUser(id: 1)
    print(user.name)
} catch NetworkError.httpStatus(let code) where code == 404 {
    print("사용자를 찾을 수 없음")                     // ① 패턴 + where
} catch let error as NetworkError {
    print("네트워크 계층 실패: \(error)")             // ② 타입 캐스팅
} catch {
    print("알 수 없는 오류: \(error)")                // ③ 암묵적 error 상수
}
```

`catch` 절은 **위에서 아래로** 처음 매칭되는 하나만 실행된다. 던져진 에러에 따라 선택되는 절은 다음과 같다.

| **던져진 에러**                  | **실행되는 절** | **이유**                                  |
| -------------------------------- | --------------- | ----------------------------------------- |
| `NetworkError.httpStatus(404)`   | ①               | 패턴과 `where` 모두 참                    |
| `NetworkError.httpStatus(500)`   | ②               | ①의 `where`가 거짓 → `NetworkError`로 캐스팅 성공 |
| `NetworkError.invalidURL`        | ②               | ①의 패턴이 불일치 → ②에서 매칭            |
| `URLError(.timedOut)`            | ③               | ①·② 모두 불일치                           |

`catch` 절이 모든 에러를 다룰 필요는 없다. 잡히지 않은 에러는 바깥으로 전파되며, **비던짐(nonthrowing) 함수 안에서는 둘러싼 `do-catch`가 반드시 처리**해야 하고 `throws` 함수에서는 호출자가 처리해도 된다.

**`defer`**는 정상 종료든 에러든 **스코프를 벗어날 때 실행**되므로 파일 닫기·락 해제 같은 정리에 쓴다. 여러 개면 **등록의 역순**으로 실행되고, 에러가 나서 아직 등록되지 않은 `defer`는 실행되지 않는다. `defer` 블록 안에서는 에러를 던지거나 `return`·`break`처럼 제어를 밖으로 넘길 수 없다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-swift/unit08/defer-unwind.png" width="100%">

그림에서 볼 것은 ③에서 에러가 난 뒤 **등록을 마친 `defer`만 정리를 수행한다**는 점이다. 그래서 정리가 필요한 자원은 획득한 직후에 `defer`를 바로 등록한다.

**`rethrows`**는 "전달받은 클로저가 throw할 때만 나도 throw한다"는 뜻으로, `map`·`filter` 같은 고차 함수에 쓰인다. 던지지 않는 클로저를 넘기면 호출부에 `try`가 필요 없다.

> ⚠️ `try?`는 편리하지만 **실패 원인을 삼킨다**. 디코딩 실패로 화면이 비어 있는데 로그조차 없는 상황이 여기서 나온다. 실패가 사용자 경험에 영향이 없을 때만 쓰고, 그렇지 않으면 `do-catch`로 로그를 남긴다. `try!`의 위험은 unit03의 강제 언래핑과 같다.

<br>

### 3-1. 프로그래머 오류 — assert·precondition·fatalError

복구할 수 없는 실패는 `throws`로 올리지 않고 **그 자리에서 멈춰** 원인 지점을 드러낸다. 셋은 빌드 설정에 따라 동작이 다르다.

| **함수**           | **Debug (`-Onone`)**       | **Release (`-O`)**                    |
| ------------------ | -------------------------- | ------------------------------------- |
| **`assert`**       | 조건이 거짓이면 중단       | 조건을 **평가하지 않음**, 아무 효과 없음 |
| **`precondition`** | 조건이 거짓이면 중단       | 조건이 거짓이면 **중단**              |
| **`fatalError`**   | 조건 없이 메시지 출력 후 중단 | 동일                               |

`-Ounchecked` 빌드에서는 `assert`·`precondition` 모두 조건을 평가하지 않고, 옵티마이저가 조건이 항상 참이라고 가정한다.

- **`assert`**: 개발 중 내부 가정 검증. Release에서 사라지므로 조건 안에 부작용을 넣지 않음
- **`precondition`**: 호출자가 지켜야 할 계약(인덱스 범위 등). Release에서도 유지됨
- **`fatalError`**: 도달하면 안 되는 분기, 미구현 코드. 조건 없이 항상 멈춤

> 💡 배열 인덱스 초과·강제 언래핑 실패 같은 프로그래머 오류는 throw되지 않고 **즉시 크래시**한다. 복구 가능한 실패(네트워크·입력)만 `throws` 대상이다.

<br>

### 4. 타입 지정 throws (Swift 6)

Swift 6.0에 구현된 SE-0413으로 `throws(MyError)`처럼 **던질 수 있는 에러 타입을 하나로 제한**할 수 있다. `catch`의 `error`가 `any Error`가 아닌 구체 타입이 되어 캐스팅과 기본 `catch`가 사라진다.

```swift
enum ParseError: Error { case empty, invalidFormat }

func parseAge(_ text: String) throws(ParseError) -> Int {
    guard !text.isEmpty else { throw .empty }          // .empty로 축약 가능
    guard let n = Int(text) else { throw .invalidFormat }
    return n
}

do {
    let age = try parseAge("abc")
} catch {
    switch error {                       // error: ParseError, 완전해야 함
    case .empty:         print("빈 입력")
    case .invalidFormat: print("형식 오류")
    }
}
```

| **비교**            | **`throws` (기존)**               | **`throws(E)` (Swift 6)**                                |
| ------------------- | --------------------------------- | -------------------------------------------------------- |
| **에러 타입**       | `any Error` (existential)         | **구체 타입 E**                                          |
| **catch에서 분기**  | `catch` 패턴이나 `as?`로 타입을 확인. 나머지 에러는 기본 `catch`로 받거나 호출자로 전파 | `switch`로 **완전성 검사** 가능                          |
| **성능**            | `any Error`의 코드 크기·힙 할당·실행 성능 오버헤드 | 오버헤드 회피. 메모리를 할당할 수 없는 Embedded Swift 같은 환경에 적합 |
| **API 진화**        | 새 에러 추가가 자유로움           | 에러 케이스 추가가 **호출부를 깨뜨림** (`switch` 완전성) |
| **권장 용도**       | 공개 라이브러리·다양한 실패 원인  | 모듈 내부, 닫힌 실패 집합, 제네릭 에러 전달              |

> ⚠️ SE-0413도 **타입 미지정 `throws`를 대부분의 Swift 코드의 더 나은 기본값**으로 본다. 에러는 대개 전파되거나 화면에 표시될 뿐 모든 케이스를 처리하지 않고, 에러 타입을 고정하면 구현의 진화가 제약되기 때문이다. 공개 API에 `throws(E)`를 쓰면 에러 케이스를 하나 추가하는 것이 호출부를 깨는 변경이 된다.

`throws(Never)`는 `Never` 값을 만들 수 없으므로 던지지 않는 함수와 같다. SE-0413은 `rethrows`의 의미를 바꾸지 않아 타입 미지정 그대로 남지만, 표준 라이브러리는 제네릭 에러 타입 매개변수로 같은 일을 표현하는 쪽으로 옮겨 가고 있다.

```swift
func map<U, E: Error>(_ f: (Element) throws(E) -> U) throws(E) -> [U]
// 클로저가 던지는 에러 타입 E를 그대로 전달, 클로저가 안 던지면 E = Never
```

<br>

### 5. Result — 실패를 값으로 다루기

`Result<Success, Failure: Error>`는 성공 또는 실패를 담는 열거형이다. `throws`가 **제어 흐름**이라면 `Result`는 **값**이므로 저장·전달·나중에 처리가 가능하다.

```swift
// 콜백 API: throws를 쓸 수 없으므로 Result로 실패를 값으로 전달
func load(completion: @escaping (Result<User, NetworkError>) -> Void) { ... }

let result = Result { try parseAge("42") }   // throws → Result
let age = try result.get()                   // Result → throws
let label = result.map { "\($0)세" }         // 언래핑 없이 성공 값만 가공
                  .mapError { NetworkError.decoding(underlying: $0) }
```

| **기준**           | **`throws` / `try`**              | **`Result`**                                        |
| ------------------ | --------------------------------- | --------------------------------------------------- |
| **성격**           | 제어 흐름 — 즉시 처리하거나 전파  | **값** — 보관·전달·지연 처리                        |
| **여러 결과 수집** | 하나가 throw하면 흐름이 끊김      | `[Result<T, E>]`로 **부분 실패** 표현 가능          |
| **에러 타입 명시** | Swift 6 `throws(E)`               | `Failure` 제네릭으로 처음부터 명시                  |
| **적합한 상황**    | 동기·비동기(`async throws`) 함수  | 콜백 API, 결과 캐싱, 부분 실패 수집, 재시도 큐      |

> 💡 `async throws`로 실패를 표현할 수 있으므로 **기본은 `throws`**, `Result`는 "실패를 값으로 보관해야 하는 상황"에만 쓴다. "언제 Result를 쓰나?"에는 "여러 작업의 부분 실패를 모을 때, 콜백 기반 API를 감쌀 때"라고 답한다(unit06 TaskGroup 참고).

<br>

### 6. 전파 전략 — 어디서 잡을 것인가

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-swift/unit08/error-layers.png" width="100%">

그림에서 볼 것은 **각 계층이 아래 계층의 에러를 그대로 노출하지 않고 한 단계씩 번역해 올린다**는 점이다.

| **동작**                  | **하는 곳**                | **방법**                                                          |
| ------------------------- | -------------------------- | ----------------------------------------------------------------- |
| **전파(propagate)**       | 저수준 함수                | 의미 있게 처리할 수 없으면 `throws`로 그대로 올림                 |
| **변환(translate)**       | 계층 경계                  | 도메인 에러로 감싸고 원인은 `underlying:` 연관값으로 보존         |
| **복구(recover)**         | 대안이 있는 곳             | 캐시 폴백·재시도·기본값. 빈 `catch {}`는 에러를 삼키는 안티패턴   |
| **최종 처리(handle)**     | UI 계층                    | 사용자 메시지·로그·분석 이벤트로 마무리                           |

```swift
// 안티패턴: 삼키기 — 왜 기본값이 됐는지 아무도 모름
func loadSettings() -> Settings {
    (try? decoder.decode(Settings.self, from: data)) ?? Settings()
}

// 개선: 복구는 하되 원인은 기록하고, 그 외는 위로 올림
func loadSettings() throws -> Settings {
    do {
        return try decoder.decode(Settings.self, from: data)
    } catch let error as DecodingError {
        logger.warning("설정 디코딩 실패, 기본값 사용: \(error)")
        return Settings()                      // 명시적 복구 + 로그
    }   // DecodingError 외 에러는 비완전 catch라 호출자로 전파
}
```

**사용자 메시지**: 도메인 에러 타입이 `LocalizedError`(Foundation)를 채택해 `errorDescription`으로 표시 문구를 제공하면, UI 계층은 `error.localizedDescription`을 보여 주기만 하면 된다.

<br>

### 7. 비동기 코드의 에러와 취소

`Task { }` 안에서 던져진 에러는 호출자에게 자동으로 올라가지 않고 **Task 값을 읽는 시점**에 드러난다. `try await task.value`는 그 자리에서 throw하고 `await task.result`는 `Result`의 `.failure`로 돌려주므로, 비구조적 `Task`는 내부에서 `do-catch`로 처리하거나 결과가 필요한 곳에서 받아야 한다(unit06 참고).

**`CancellationError`는 일반 에러와 다르게 다룬다.** 이는 서버 오류 같은 **실패가 아니라 의도된 중단**이므로, 포괄 `catch`보다 먼저 `catch is CancellationError`로 걸러 에러 알림·재시도·실패 로그 대상에서 뺀다(협력적 취소는 unit06 참고).

<br>

### 8. 면접·실무 체크포인트

| **질문**                                   | **핵심 답변**                                                                      |
| ------------------------------------------ | ---------------------------------------------------------------------------------- |
| **Swift 에러와 Java 예외의 차이는?**       | 스택 풀기 없는 값 기반 전파, `throws`·`try`로 실패 경로가 정적으로 드러남          |
| **Optional 반환과 throws는 어떻게 고르나?** | 실패 모드가 하나이고 원인이 필요 없으면 Optional, 원인별 대응이 필요하면 `throws`. 나중에 원인이 필요해지면 호출부가 깨지므로 처음부터 판단 |
| **try? / try!의 차이는?**                  | `try?`는 nil로 삼킴, `try!`는 크래시. 외부 입력에는 둘 다 신중                      |
| **assert / precondition / fatalError는?**  | `assert`는 Debug만, `precondition`은 Release에서도 중단, `fatalError`는 항상 중단   |
| **throws와 Result의 선택 기준은?**         | 기본은 `throws`. 실패를 값으로 보관·수집·지연 처리할 때만 `Result`                 |
| **타입 지정 throws의 장단점은?**           | `switch` 완전성·오버헤드 회피 vs 에러 추가 시 호출부 깨짐. 공개 API는 기존 `throws` |
| **에러를 어디서 잡아야 하나?**             | 복구·변환·표시할 수 있는 계층에서. 잡았으면 처리, 못 하면 올림, 올릴 때는 도메인 언어로 번역 |
| **CancellationError는 어떻게 다루나?**     | 실패가 아니라 취소이므로 별도 `catch`로 걸러 알림·재시도에서 제외                   |
| **defer는 에러가 나도 실행되나?**          | 실행된다. 스코프 종료 시 항상, 선언의 역순으로 실행                                |
