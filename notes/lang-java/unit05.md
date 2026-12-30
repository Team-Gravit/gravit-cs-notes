## 예외 체계와 설계

오류 코드를 반환값으로 돌려주는 방식은 호출자가 값을 검사하지 않으면 실패가 조용히 지나가고, 정상 값과 오류 값이 한 반환값에 섞인다. Java의 예외는 실패를 정상 흐름에서 분리하고 호출 스택을 따라 자동으로 전파하며, 원인 위치(스택 트레이스)까지 함께 남긴다. 어떤 예외를 던질지, 예외를 만드는 데 드는 비용, 예외 계층 설계, 트랜잭션과의 관계가 이 유닛의 범위다.

<br>

### 1. 예외 클래스 계층

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-java/unit05/exception-hierarchy.png" width="100%">

| **분류**           | **조건과 컴파일러 동작**                                          | **대표 예시**                                                  |
| ------------------ | ----------------------------------------------------------------- | -------------------------------------------------------------- |
| **Error**          | `Throwable`의 하위, `Exception`이 아님. 검사 안 함, 잡아서 복구하지 않음 | `OutOfMemoryError`, `StackOverflowError`, `NoClassDefFoundError` |
| **Checked 예외**   | `Exception`의 하위이면서 `RuntimeException`의 하위가 아님. catch 또는 `throws` **강제** | `IOException`, `SQLException`, `InterruptedException`          |
| **Unchecked 예외** | `RuntimeException`과 그 하위. 강제 없음                            | `NullPointerException`, `IllegalArgumentException`, `IllegalStateException`, `IndexOutOfBoundsException`, `UnsupportedOperationException` |

`Exception`은 애플리케이션이 처리할 수 있는 문제를 나타내고, `Error`는 JVM 수준의 문제다. 그림에서 볼 점은 `Exception` 아래가 둘로 갈린다는 것이다. `RuntimeException` 가지만 Unchecked고 나머지는 모두 Checked다. `catch (Throwable t)`로 `Error`까지 삼키면 안 된다 (메모리 오류는 **unit01** 참고).

<br>

### 2. Checked vs Unchecked

| **항목**        | **Checked 예외**                          | **Unchecked 예외**             |
| --------------- | ----------------------------------------- | ------------------------------ |
| **설계 의도**   | 호출자가 **복구할 수 있는** 상황          | 프로그래밍 오류·전제 조건 위반 |
| **전파 비용**   | 모든 중간 계층 시그니처에 `throws`가 번짐 | 시그니처 오염 없이 상위로 전파 |
| **람다·스트림** | `Function`·`Predicate` 등 `java.util.function`의 메서드가 `throws`를 선언하지 않아 람다 안에서 쓰면 컴파일 오류 | 문제없음 |

**선택 기준**: 호출자가 받아서 **다른 행동**을 할 수 있으면 Checked(파일이 없으면 기본 설정으로 진행). 로그를 남기고 실패 응답을 주는 것뿐이면 Unchecked. Spring, Hibernate 같은 프레임워크는 Unchecked 계층을 채택하며, 예를 들어 Spring은 `SQLException` 같은 Checked 예외를 Unchecked인 `DataAccessException` 계층으로 **번역**해 던진다. 람다 안에서 Checked 예외를 만나면 `UncheckedIOException` 같은 Unchecked로 감싸 던지는 것이 기본이다 (함수형 인터페이스는 **unit07** 참고).

```java
// 안티패턴: Checked 예외가 시그니처를 타고 서비스 계층까지 JDBC에 종속
public User findUser(Long id) throws SQLException { ... }
public UserDto getUser(Long id) throws SQLException { ... }

// 개선: 하위 기술 예외를 도메인 Unchecked 예외로 번역하고 원인(cause)을 보존
public User findUser(Long id) {
    try {
        return jdbc.query(...);
    } catch (SQLException e) {
        throw new RepositoryException("사용자 조회 실패: id=" + id, e);   // RuntimeException 하위
    }
}
```

`cause`를 넘기면 출력된 트레이스에 원래 예외가 `Caused by:`로 이어 붙는다. `cause`를 빼면 `SQLException`이 어디서 났는지 사라진다.

```
RepositoryException: 사용자 조회 실패: id=42
    at UserRepository.findUser(UserRepository.java:12)
Caused by: java.sql.SQLException: connection reset
    at ...
```

<br>

### 2-1. 오버라이딩과 throws 규칙

재정의하는 메서드는 부모 메서드가 선언한 Checked 예외의 **같은 타입이나 하위 타입만** 던질 수 있다. 아무것도 선언하지 않는 것은 항상 허용되고, Unchecked 예외에는 제한이 없다 (JLS 8.4.8.3).

```java
class Base { void read() throws IOException { } }
class A extends Base { @Override void read() throws FileNotFoundException { } }  // 하위 타입: OK
class B extends Base { @Override void read() { } }                               // 선언 없음: OK
class C extends Base { @Override void read() throws Exception { } }              // 컴파일 오류
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-java/unit05/override-throws.png" width="100%">

이유는 호출자가 **컴파일 시점 타입**의 시그니처만 보고 예외를 처리하기 때문이다. `Base b = new C(); b.read();`를 쓰는 호출자는 `IOException`만 처리하면 된다고 믿는데, `C`가 더 넓은 `Exception`을 던질 수 있으면 처리되지 않은 Checked 예외가 새어 나온다. 던지는 예외 종류도 메서드 계약의 일부라서, 하위 타입이 이를 넓히면 부모 자리에 자식을 넣을 수 없다(리스코프 치환 원칙 위반). 그래서 컴파일러가 선언 단계에서 막는다. 반대로 더 좁히거나 아예 던지지 않는 것은 부모 계약 안에 들어가므로 허용된다. Unchecked 예외는 호출자가 처리를 약속하지 않으므로 계약에 들어가지 않는다.

<br>

### 3. 예외 처리 비용

### 3-1. 비용이 발생하는 지점

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-java/unit05/exception-cost.png" width="100%">

예외는 던질 때보다 **만들 때** 비싸다. 생성자가 `fillInStackTrace()`를 호출해 현재 스레드의 스택 프레임 정보를 기록하므로(②) 생성 비용이 든다. `throw`하면(③) 스택을 거슬러 올라가며 프레임마다 예외 테이블을 조회해 맞는 catch를 찾고, 지나는 프레임의 `finally`를 실행한다(④). 정상 경로에서는 `try` 진입에 별도 비용이 없다. 처리 위치가 실행 코드가 아니라 예외 테이블에 기록되어 있어서, 예외가 던져질 때만 조회하기 때문이다. 그래서 정상적인 제어 흐름에 예외를 쓰면 안 된다.

> 💡 HotSpot은 `NullPointerException`, `ArrayIndexOutOfBoundsException` 같은 JVM이 직접 던지는 예외가 JIT 컴파일된 코드(C2)에서 자주 반복되면, 스택 트레이스 없는 미리 만들어 둔 예외 객체로 바꿔 던진다(`OmitStackTraceInFastThrow`, 기본 켜짐). 로그에서 트레이스가 사라진 예외가 보이면 이 때문이며, `-XX:-OmitStackTraceInFastThrow`로 끌 수 있다.

<br>

### 3-2. 제어 흐름으로 예외를 쓰는 안티패턴

```java
// 안티패턴: 존재 여부 확인에 예외 사용
public boolean exists(String id) {
    try { repository.get(id); return true; }
    catch (NotFoundException e) { return false; }
}

// 개선: Optional 또는 boolean을 반환하는 API 사용
public boolean exists(String id) {
    return repository.find(id).isPresent();
}
```

반복 종료를 `ArrayIndexOutOfBoundsException`으로 처리하거나, 숫자 여부를 `Integer.parseInt` 예외로 판별하는 것도 같은 안티패턴이다. 정말 필요한 경우에만 예외 클래스에서 `fillInStackTrace()`를 재정의해 `this`를 반환하거나, `Throwable`의 4개 인자 생성자에 `writableStackTrace=false`를 넘겨 스택 캡처를 끈다. 스택이 없으면 원인 추적이 불가능하므로 진짜 오류에는 적용하지 않는다.

> ⚠️ "예외가 느리니 쓰지 말라"가 아니라 "**예외적인 상황에만 쓰라**"는 뜻이다. 파일 없음, 네트워크 단절은 반복문 안에서 수없이 발생하지 않는다.

<br>

### 4. 커스텀 예외 계층 설계

### 4-1. 계층 구조

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-java/unit05/business-exception-tree.png" width="100%">

하나의 루트 Unchecked 예외를 두고 그 아래를 원인별로 나눈다. 루트가 있으면 전역 처리기에서 "우리 예외"와 "예상 못 한 예외"를 한 번에 구분하고, 루트가 들고 있는 에러 코드와 HTTP 상태로 응답을 만든다.

```java
public class BusinessException extends RuntimeException {
    private final ErrorCode errorCode;

    public BusinessException(ErrorCode errorCode, String detail) {
        super(errorCode.message() + " - " + detail);
        this.errorCode = errorCode;
    }

    public BusinessException(ErrorCode errorCode, String detail, Throwable cause) {
        super(errorCode.message() + " - " + detail, cause);   // 원인 보존
        this.errorCode = errorCode;
    }

    public ErrorCode errorCode() { return errorCode; }
}

public class UserNotFoundException extends BusinessException {
    public UserNotFoundException(Long id) { super(ErrorCode.USER_NOT_FOUND, "id=" + id); }
}

public enum ErrorCode {
    USER_NOT_FOUND(404, "사용자를 찾을 수 없습니다"),
    DUPLICATE_EMAIL(400, "이미 사용 중인 이메일입니다");

    private final int status;
    private final String message;
    ErrorCode(int status, String message) { this.status = status; this.message = message; }
    public int status() { return status; }
    public String message() { return message; }
}
```

<br>

### 4-2. 설계 원칙

| **원칙**                    | **설명**                                                                         |
| --------------------------- | -------------------------------------------------------------------------------- |
| **추상화 수준에 맞는 예외** | 서비스 계층이 `SQLException`을 노출하지 않도록 하위 예외를 상위 개념으로 번역    |
| **원인 체이닝 유지**        | 번역할 때 `cause`를 넘겨 원래 스택 트레이스를 보존                               |
| **진단 정보 포함**          | "실패했습니다"가 아니라 어떤 값으로 무엇을 하다 실패했는지 (`id=42`)             |
| **예외 삼키기 금지**        | 빈 `catch`, 또는 로그만 남기고 정상 진행하면 장애가 숨고 트랜잭션도 어긋남 (7절) |
| **표준 예외 재사용**        | 인자 오류는 `IllegalArgumentException`, 상태 오류는 `IllegalStateException`      |
| **한 곳에서 응답으로 변환** | 컨트롤러마다 `try-catch` 대신 전역 처리기로 일괄 변환                            |

도메인 예외를 Unchecked로 통일하는 데에는 시그니처 오염을 피하는 것 외에 트랜잭션 롤백 기본 규칙과 맞추려는 이유도 있다(7절).

<br>

### 5. finally와 자원 해제

### 5-1. finally의 return은 예외를 지운다

`finally`가 `return` 같은 급작스러운 종료로 끝나면, `try` 문 전체가 그 이유로 종료되고 `try`에서 던진 예외는 **버려진다** (JLS 14.20.2).

```java
static int f() {
    try { throw new IllegalStateException("원인"); }   // ① 예외 R 발생
    finally { return 1; }                              // ② finally 실행 → return으로 종료(S)
}
// ③ try 문은 S(return 1)로 끝나고 R은 폐기 → f() == 1, 예외는 어디에도 나타나지 않는다
```

javac는 이 패턴을 `-Xlint:finally`를 켜야만 경고하며 기본으로는 조용하다 ([OpenJDK 회귀 테스트](https://sources.debian.org/src/openjdk-11/11.0.22%2B7-2/test/langtools/tools/javac/FinallyWarn.java)). `finally`에서는 `return`, `throw`를 쓰지 않는다.

<br>

### 5-2. try-with-resources

Java 7부터 `AutoCloseable` 자원을 `try (...)`에 선언하면 블록이 끝날 때 자동으로 `close()`가 호출된다. 선언의 **역순**으로 닫히며, 본문 예외가 있는 상태에서 `close()`가 던진 예외는 본문 예외에 **억제 예외(suppressed)**로 붙는다 (JLS 14.20.3, [Java 튜토리얼](https://docs.oracle.com/javase/tutorial/essential/exceptions/tryResourceClose.html)).

```java
// 안티패턴: close() 예외가 try의 예외를 덮어씀 (finally의 예외가 이김)
Connection conn = null;
try { conn = dataSource.getConnection(); ... }
finally { if (conn != null) conn.close(); }

// 개선 (Java 9+는 이미 선언된 effectively final 변수도 사용 가능)
try (Connection conn = dataSource.getConnection();
     PreparedStatement ps = conn.prepareStatement(sql)) {
    ...
} catch (SQLException e) {
    for (Throwable s : e.getSuppressed()) log.warn("close 중 예외", s);
    throw new RepositoryException("조회 실패", e);
}
```

자원 a, b를 열고, 본문이 `RuntimeException("본문")`을 던지고, 두 `close()`도 각각 예외를 던지는 경우의 순서다.

```
open a → open b → 본문 예외 발생 → close b → close a
잡힌 예외: 본문  /  getSuppressed(): close-b, close-a
```

- **멀티 캐치**(`catch (IOException | SQLException e)`)의 `e`는 암묵적으로 `final`이다
- `InterruptedException`을 잡았다면 `Thread.currentThread().interrupt()`로 인터럽트 상태를 복원한다 (**unit09** 참고)

> 💡 catch는 **구체적인 타입부터** 나열한다. 상위 타입을 먼저 쓰면 아래 catch는 도달 불가능해 컴파일 오류가 난다. `catch (Exception e)`는 전역 처리기 같은 마지막 방어선에서만 쓴다.

<br>

### 6. 실패와 "값 없음"을 표현하는 방법

| **방법**        | **쓰는 상황**                                               | **주의**                                       |
| --------------- | ----------------------------------------------------------- | ---------------------------------------------- |
| **예외**        | 호출자가 정상 경로에서 기대하지 않는 실패 (장애, 전제 위반) | 흔한 분기에 쓰면 비용과 가독성 문제 (3절)      |
| **null**        | 클래스 내부, 관례가 굳은 API(`Map.get`)                     | 호출자가 검사를 빠뜨리면 NPE, 의미가 불분명함  |
| **Optional**    | 반환값이 없는 것이 **정상**인 조회                          | 반환 타입에 쓴다. 실패 이유는 담을 수 없음     |
| **Result 타입** | 실패가 흔하고 **이유를 값으로** 돌려줘야 할 때 (검증 결과)  | 표준 라이브러리에 없어 직접 정의해야 함        |

고르는 순서는 세 질문이다. ① 실패가 정상 흐름의 일부인가 → 아니면 예외. ② 실패 이유를 호출자가 알아야 하는가 → 알아야 하면 Result, 아니면 Optional. ③ 호출자가 복구할 수 있는가 → 복구 가능하면 Checked, 아니면 Unchecked 예외. Result는 `sealed interface`와 `record`로 직접 만든다.

```java
sealed interface Result<T> {
    record Ok<T>(T value) implements Result<T> {}
    record Fail<T>(String reason) implements Result<T> {}
}
```

<br>

### 7. 예외 종류와 트랜잭션 롤백

Spring의 선언적 트랜잭션은 기본 설정에서 `RuntimeException`과 `Error`일 때만 롤백 표시를 하고, Checked 예외는 롤백하지 않고 커밋한다 ([Spring 문서](https://docs.spring.io/spring-framework/reference/data-access/transaction/declarative/rolling-back.html)). 그래서 도메인 예외를 처음부터 `RuntimeException` 하위로 두면 기본 규칙과 일치해 일부 변경만 커밋되는 일을 피할 수 있다. 4절에서 도메인 예외를 Unchecked로 통일하는 트랜잭션 쪽 이유다. 롤백 규칙의 세부(`rollbackFor`, 삼킨 예외와 rollback-only, 전파 속성)는 **be-spring unit05**, **database unit13** 참고.

<br>

### 8. 면접·실무 체크포인트

| **질문**                                       | **핵심 답변**                                                                         |
| ---------------------------------------------- | ------------------------------------------------------------------------------------- |
| **Checked와 Unchecked 선택 기준은?**           | 호출자가 복구할 수 있으면 Checked, 아니면 Unchecked. 실무는 대부분 Unchecked          |
| **오버라이딩 시 던질 수 있는 예외는?**         | 부모가 선언한 Checked의 같은 타입·하위 타입만. 호출자가 부모 시그니처만 보고 처리하므로 |
| **예외가 비싼 이유는?**                        | 생성 시 `fillInStackTrace()`가 현재 스레드의 스택 프레임 정보를 기록. 정상 제어 흐름에 쓰면 안 되는 이유   |
| **try-with-resources의 장점은?**               | 자동 `close()`, 역순 해제, `close()` 예외가 억제 예외로 보존되어 원래 예외가 유실되지 않음 |
| **Checked 예외를 던졌는데 롤백이 안 되는 이유는?** | 기본은 Unchecked만 롤백 (be-spring unit05 참고)                                       |
