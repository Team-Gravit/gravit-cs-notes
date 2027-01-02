## SQL 인젝션(SQL Injection)

**SQL 인젝션**은 사용자 입력값이 SQL 쿼리의 일부로 그대로 해석되어, 공격자가 데이터베이스를 임의로 조작할 수 있게 되는 취약점이다. OWASP Top 10 2021의 A03(인젝션)에 속하며, 2025판에서는 A05로 순위가 내려갔지만 여전히 목록에 남아 있다. 데이터 탈취, 관리자 계정 인증 우회 후 시스템 장악으로 이어질 수 있고, 한 번에 여러 문장을 실행할 수 있는 환경에서는 `DROP TABLE` 등으로 데이터가 전부 삭제될 수도 있다(2절).

<br>

<a id="principle"></a>

### 1. 원리

SQL 문장은 **구조**(키워드, 조건, 연산자)와 **값**(비교할 데이터)으로 이루어진다. 애플리케이션이 사용자 입력을 **문자열 연결**로 쿼리에 끼워 넣으면 DB는 구조와 값을 구분하지 못하고 문장 전체를 한꺼번에 해석한다. 그래서 입력에 `'`, `--`, `OR` 같은 SQL 문법을 섞으면 쿼리 구조가 바뀐다.

아래처럼 입력값을 문자열로 직접 이어 붙이면 위험하다.

```java
// 취약한 코드 — 입력값을 쿼리에 직접 연결
String id = request.getParameter("id");
String pw = request.getParameter("pw");
String sql = "SELECT * FROM users WHERE id = '" + id + "' AND pw = '" + pw + "'";
Statement stmt = conn.createStatement();
ResultSet rs = stmt.executeQuery(sql);
```

```python
# 파이썬에서도 동일한 문제 — f-string으로 직접 연결
id = request.args.get("id")
sql = f"SELECT * FROM users WHERE id = '{id}'"
cursor.execute(sql)
```

<br>

<a id="auth-bypass"></a>

### 2. 인증 우회 과정 (`' OR '1'='1`)

로그인 폼에서 id에 `admin`, 비밀번호 칸에 `' OR '1'='1` 을 입력하면 쿼리는 이렇게 완성된다.

```sql
SELECT * FROM users WHERE id = 'admin' AND pw = '' OR '1'='1'
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/web-security/unit02/login-bypass.png" alt="문자열 연결에서는 OR 조건이 참이 되어 비밀번호 없이 로그인을 통과하고, 파라미터 바인딩에서는 같은 입력이 값으로만 취급되어 로그인에 실패한다" width="100%">

그림의 ①에서 볼 곳은 **묶이는 순서**다. SQL은 `AND`를 `OR`보다 먼저 계산하므로 `(id='admin' AND pw='')`가 먼저 거짓으로 묶이고, 뒤에 붙은 `OR '1'='1'`이 항상 참이라 WHERE 전체가 참이 된다. 이 쿼리는 users 전체 행을 반환하므로, 앱이 결과가 있으면 로그인 성공으로 처리하는 구조라면 비밀번호를 몰라도 통과한다. 어느 계정으로 로그인되는지는 앱이 고르는 행(예: 첫 행)에 달렸고, 첫 행이 관리자 계정일 수도 있다.

**주석으로 뒤를 잘라내는 변형**도 있다. id에 `admin'--`를 넣으면 `--` 뒤(비밀번호 조건과 닫는 따옴표)가 주석이 되어 `WHERE id = 'admin'`만 남는다(MySQL은 `--` 뒤에 공백이 있어야 주석이므로 공백을 붙이거나 `#`을 쓴다).

**스택 쿼리**(Stacked Query)는 `;`로 문장을 끝내고 새 문장을 덧붙이는 방식이다. 드라이버와 DB가 한 번의 호출로 여러 문장을 실행하도록 허용할 때만 가능하고, MySQL은 별도 옵션을 켜야 한다.

```sql
'; DROP TABLE users--
```

그림의 ②는 구조를 먼저 고정하고 값을 따로 넣는 **파라미터 바인딩**(Prepared Statement, 7절)이다. `' OR '1'='1`을 넣어도 문자열 전체가 하나의 값(아이디나 비밀번호)으로 취급되어 일치하는 행이 없어 조회에 실패할 뿐, 쿼리 구조는 바뀌지 않는다.

<br>

<a id="attack-channels"></a>

### 3. 공격 유형과 정보를 얻는 통로

| **유형**        | **정보가 나오는 통로**                | **전제**                          |
| --------------- | ------------------------------------- | --------------------------------- |
| **Error-based** | DB 에러 메시지에 섞여 나온 값          | 에러 내용이 응답에 노출됨         |
| **Union-based** | 원래 쿼리 결과에 합쳐진 다른 테이블 행 | 결과 행이 화면에 출력됨           |
| **Blind**       | 응답 내용의 차이 또는 응답 시간        | 출력도 에러도 보이지 않아도 가능  |
| **Out-of-band** | 응답이 아닌 별도 채널(메일 등)         | DB 서버가 밖으로 보낼 수 있음     |

응답 안에서 보이는 통로가 막힐수록 공격은 Union → Blind 쪽으로 옮겨 간다. 그래서 에러 메시지를 숨겨도 인젝션 자체는 막히지 않는다.

<br>

<a id="union-based"></a>

### 4. UNION 기반: 컬럼 수와 타입 맞추기

`UNION`은 두 SELECT의 결과를 한 표로 합친다. 공격자는 원래 쿼리 뒤에 자기 SELECT를 붙여 다른 테이블의 데이터를 결과 화면에 실어 나르게 한다. 성공하려면 두 가지가 맞아야 한다.

| **조건**           | **이유**                                  |
| ------------------ | ----------------------------------------- |
| **컬럼 수 일치**   | UNION의 양쪽 SELECT는 컬럼 개수가 같아야 함 |
| **데이터 타입 호환** | 같은 위치의 컬럼끼리 타입이 맞아야 함       |

공격자는 원래 쿼리의 컬럼 수를 모르므로 **시행착오**로 알아낸다.

```sql
-- 1) ORDER BY 번호를 늘리다가 오류가 나는 직전 번호가 컬럼 수
' ORDER BY 1--      (정상)
' ORDER BY 3--      (정상)
' ORDER BY 4--      (오류 → 컬럼은 3개)

-- 2) NULL을 컬럼 수만큼 넣어 확인 (NULL은 대부분의 타입으로 변환됨)
' UNION SELECT NULL,NULL,NULL--

-- 3) NULL 하나씩을 문자열로 바꿔 문자열이 들어가는 컬럼을 찾음
' UNION SELECT 'a',NULL,NULL--

-- 4) 문자열 컬럼에 원하는 데이터를 실어 출력
' UNION SELECT username, password, NULL FROM users--
```

테이블·컬럼 이름도 모르면 DB의 메타데이터를 먼저 조회한다. MySQL·PostgreSQL·SQL Server는 `information_schema.tables`, `information_schema.columns`를 읽고, Oracle은 `all_tables`, `all_tab_columns`를 쓴다. Oracle은 23ai 이전 버전에서 모든 SELECT에 FROM이 필요해 `UNION SELECT NULL FROM DUAL`처럼 써야 한다.

> ⚠️ 공격자가 앱의 DB 계정으로 읽을 수 있는 범위가 곧 UNION으로 빼낼 수 있는 범위다. 앱 계정에 필요한 테이블 권한만 주면 다른 테이블은 컬럼 수와 타입을 맞춰도 읽지 못한다(8절 참고).

<br>

<a id="blind-injection"></a>

### 5. Blind SQL 인젝션

응답에 데이터도 에러도 보이지 않아도, 공격자는 **참/거짓을 묻는 조건**을 주입하고 응답의 차이로 답을 읽는다. 값 하나를 한 번에 알아내지 못하므로 **한 글자씩, 한 질문씩** 확정한다.

| **방식**        | **참/거짓을 읽는 신호**           | **주입 예 (조건이 참일 때 신호가 나옴)**              |
| --------------- | --------------------------------- | ----------------------------------------------------- |
| **Boolean 기반** | 응답 내용 차이 (환영 메시지 유무 등) | `AND ASCII(SUBSTRING(pw,1,1)) > 109`                  |
| **Time 기반**    | 응답 시간 차이                    | `IF(조건, SLEEP(5), 0)` (MySQL)                       |

예에서 글자 대신 코드 값(`m`은 109)을 비교하는 이유는 MySQL의 기본 콜레이션이 대소문자를 구분하지 않기 때문이다.

Time 기반은 화면 내용이 참이든 거짓이든 똑같을 때 쓴다. 조건이 참일 때만 DB가 일부러 지연되게 만든다. 지연 함수는 DB마다 다르다.

| **DB**         | **지연 구문**            |
| -------------- | ------------------------ |
| **MySQL**      | `SLEEP(5)`               |
| **PostgreSQL** | `pg_sleep(5)`            |
| **SQL Server** | `WAITFOR DELAY '0:0:5'`  |

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/web-security/unit02/blind-time-based.png" alt="공격자가 조건과 SLEEP을 주입해 응답이 5초 늦는지로 참을 판별하고 범위를 반으로 줄여 반복한다" width="100%">

그림에서 ②가 참일 때만 5초가 걸린다는 점을 보라. 첫 글자의 코드가 109(`m`)보다 큰지, 그다음은 115(`s`)보다 큰지 묻는 식으로 범위를 **반씩 줄이면** 한 글자를 가려내는 데 필요한 요청 수가 문자 범위의 이진 탐색 횟수(7비트 ASCII라면 약 7번)로 줄어든다. 이 반복을 자동으로 돌려 주는 도구가 있어서 사람이 손으로 하지 않는다.

**느려도 쓰이는 이유**: 출력도 에러도 없고 내용 차이마저 없을 때, 응답 안에서 읽을 수 있는 남은 신호가 시간이기 때문이다. DB가 외부로 연결을 보낼 수 있다면 대역 외(Out-of-band) 채널도 쓸 수 있다.

Blind 공격도 주입한 조건이 쿼리 구문이 되어야 성립하므로, 파라미터 바인딩(7절)이 근본 차단이고 탐지·요청 제한 같은 수단은 보조일 뿐이다.

<br>

<a id="second-order"></a>

### 6. 2차 인젝션(Second-Order)

**2차 인젝션**은 악성 입력이 **저장되는 시점에는 아무 일도 일으키지 않다가**, 나중에 다른 쿼리가 그 값을 꺼내 SQL에 이어 붙일 때 실행되는 공격이다. 일반 인젝션은 입력을 보낸 요청 안에서 바로 터지지만, 2차는 저장과 실행 사이에 시간 차가 있다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/web-security/unit02/second-order.png" alt="가입 때 바인딩해 저장한 이름이 나중에 비밀번호 변경 쿼리에 문자열로 연결되면서 구문이 된다" width="100%">

저장 단계(①②)는 바인딩해서 안전했다. 위험은 ④에서 생긴다. 이스케이프를 해서 저장한 경우에도 DB에는 **이스케이프 문자가 빠진 원래 값**(`admin'--`)이 들어간다. 이스케이프는 쿼리 문자열 안에서 따옴표를 무력화하는 처리일 뿐 저장되는 값을 바꾸지 않기 때문이다. 이 값을 "우리 DB에 있는 믿을 수 있는 값"이라 여기고 다시 문자열 연결로 쿼리에 넣으면, 따옴표와 주석이 구문으로 해석된다.

```python
# 저장은 안전
cursor.execute("INSERT INTO users(name) VALUES (%s)", (name,))

# 나중에 꺼내 쓸 때 취약 — DB에서 꺼낸 값도 입력이다
cursor.execute("SELECT name FROM users WHERE id=%s", (uid,))
name = cursor.fetchone()[0]
cursor.execute(f"UPDATE users SET pw='{new_pw}' WHERE name='{name}'")

# 안전 — 꺼낸 값도 항상 바인딩
cursor.execute("UPDATE users SET pw=%s WHERE name=%s", (new_pw, name))
```

저장된 이름이 `admin'--`라면 취약한 UPDATE는 `WHERE name='admin'--'`로 완성된다. 뒤가 주석이 되어 `WHERE name='admin'`만 남으므로 공격자가 **admin의 비밀번호를 바꾸게 된다**(MySQL이라면 이름이 `admin'#` 같은 형태여야 한다).

**원칙**: 신뢰 경계는 "사용자 입력"이 아니라 "쿼리에 들어가는 모든 값"이다. 요청 파라미터든 DB에서 꺼낸 값이든 다른 서비스의 응답이든 **쿼리에 넣을 때는 언제나 바인딩**한다.

<br>

<a id="prepared-statement"></a>

### 7. 방어 — Prepared Statement (핵심)

가장 근본적인 방어는 **Prepared Statement(파라미터 바인딩)**다. 쿼리의 **구조를 먼저 확정**한 뒤 입력값을 **데이터로만** 채워 넣으므로, 입력값이 아무리 SQL 문법을 담고 있어도 구문으로 해석되지 않는다.

```java
// 안전한 코드 — 파라미터 바인딩 (? 자리표시자)
String sql = "SELECT * FROM users WHERE id = ? AND pw = ?";
PreparedStatement pstmt = conn.prepareStatement(sql);
pstmt.setString(1, id);   // 값은 데이터로만 취급됨
pstmt.setString(2, pw);
ResultSet rs = pstmt.executeQuery();
```

```python
# 파이썬 — 플레이스홀더 사용
sql = "SELECT * FROM users WHERE id = %s AND pw = %s"
cursor.execute(sql, (id, pw))   # 값은 데이터로만 전달됨
```

> 💡 바인딩은 두 방식으로 구현된다. **서버 측 prepare**는 구조(템플릿)와 값을 DB에 따로 보내 DB가 구조를 먼저 파싱한다. **클라이언트 측 에뮬레이션**은 드라이버가 값을 이스케이프해 완성된 문자열을 만들어 보낸다. MySQL Connector/J는 `useServerPrepStmts` 기본값이 `false`라 후자로 동작한다. 코드에서 `?`를 쓰는 방식은 같지만 구조 분리가 일어나는 위치가 다르다.

**바인딩이 되지 않는 자리**: `?`는 **값**의 자리에만 쓸 수 있다. 테이블명·컬럼명·`ORDER BY` 컬럼과 `ASC/DESC` 같은 **구조 요소**는 바인딩할 수 없고 이스케이프로도 막기 어렵다. 이런 곳은 사용자 입력을 직접 쓰지 말고, 앱이 가진 **허용 목록(allow-list)**에서 고르게 한다.

```java
// 정렬 컬럼은 허용 목록으로 매핑 — 입력 문자열을 SQL에 넣지 않는다
Map<String, String> SORTABLE = Map.of("name", "name", "date", "created_at");
String col = SORTABLE.get(sortParam);
if (col == null) throw new IllegalArgumentException();
String dir = "desc".equals(dirParam) ? "DESC" : "ASC";
String sql = "SELECT * FROM posts ORDER BY " + col + " " + dir;
```

<br>

<a id="extra-defense"></a>

### 8. 추가 방어와 흔한 오해

방어는 한 겹이 아니라 여러 겹으로 둔다. 바인딩이 막아 주지 못하는 부분과 뚫렸을 때의 피해를 다른 수단이 나눠 맡는다.

| **수단**             | **막는 것**                                                    |
| -------------------- | -------------------------------------------------------------- |
| **파라미터 바인딩**  | 값이 구문이 되는 것 (근본)                                      |
| **허용 목록**        | 바인딩이 안 되는 식별자·정렬 방향                               |
| **최소 권한**        | 뚫렸을 때 읽거나 지울 수 있는 범위 (DBA·관리자 권한을 앱 계정에 주지 않음) |
| **에러 메시지 은닉** | Error-based에서 구조 정보가 새는 것                              |
| **입력값 검증**      | 허용된 형식(길이·문자 집합)만 통과시켜 틀린 입력을 일찍 거름 (unit13 참고) |

| **오해**                           | **실제**                                                                      |
| ---------------------------------- | ----------------------------------------------------------------------------- |
| **특수문자를 이스케이프하면 충분** | 이스케이프 규칙은 DB 방언마다 다르고 실수하기 쉬워 OWASP도 권하지 않는다. 값에 쓰는 이스케이프로는 식별자를 막지 못한다 |
| **입력 검증을 하면 안전**          | 검증은 보조다. 이름에 `O'Brien`처럼 정상적으로 따옴표가 들어가는 입력은 막을 수 없다 |
| **ORM을 쓰면 안전**                | ORM의 바인딩 API를 쓰면 안전하지만 JPQL·HQL 문자열을 직접 연결하면 취약하다      |
| **Prepared Statement면 끝**        | 값 자리에서만 안전하다. 식별자·ORDER BY는 따로 막고, 호출 인자를 바인딩해도 저장 프로시저 안에서 문자열을 이어 붙여 만드는 동적 SQL은 취약하다 |

> 💡 **핵심 원리**: SQL 인젝션은 구조와 값을 한 문자열에 섞은 데서 생기고, 방어는 구조를 먼저 고정하고 값은 값으로만 전달하는 것이다.
