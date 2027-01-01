## SQL 개요와 명령어 분류

**SQL(Structured Query Language)**은 관계형 데이터베이스에서 데이터를 정의·조작·제어하기 위한 표준 언어다. 명령어는 **무엇에 작용하는지**에 따라 DDL·DML·DCL·TCL로 나뉘고, 이 분류가 자동 커밋과 권한 설계를 가르는 기준이 된다.

<br>

### 1. SQL의 특징

| **특징** | **의미** | **이유·결과** |
| --- | --- | --- |
| **선언형** | "어떻게"가 아니라 **"무엇을"** 원하는지만 쓴다 | 절차형 언어(C, Java 등)와 달리 반복문·분기 없이 원하는 결과 집합만 선언한다. 접근 방법(인덱스를 탈지, 조인 순서를 어떻게 할지)은 옵티마이저가 정한다 (unit18 참고) |
| **집합 단위** | 한 문장이 조건에 맞는 **모든 행**을 한 번에 처리한다 | 반복문으로 행마다 읽고 쓰는 방식보다 왕복과 코드가 적다 |
| **표준 + 방언** | ANSI/ISO 표준 문법을 대부분의 RDBMS가 따른다 | 페이징처럼 DBMS마다 다른 문법(MySQL의 `LIMIT`, Oracle의 `ROWNUM`)이 있다 |

<br>

### 2. 명령어 4분류

| **분류** | **대표 명령어** | **작용하는 대상** |
| --- | --- | --- |
| **DDL** (정의어) | CREATE, ALTER, DROP, TRUNCATE | 테이블·인덱스·뷰 같은 객체의 **구조** |
| **DML** (조작어) | SELECT, INSERT, UPDATE, DELETE | 테이블에 저장된 **행(데이터)** |
| **DCL** (제어어) | GRANT, REVOKE | 사용자의 **권한** |
| **TCL** (트랜잭션 제어어) | COMMIT, ROLLBACK, SAVEPOINT | DML 변경의 **확정·취소** |

DDL에서 CREATE는 생성, ALTER는 변경, DROP은 삭제, TRUNCATE는 전체 데이터 삭제다. DML에서 SELECT는 조회, INSERT는 삽입, UPDATE는 수정, DELETE는 삭제다 (문법은 unit06, unit07 참고).

분류가 필요한 이유는 분류마다 **트랜잭션에서 하는 행동**과 **줘야 하는 권한**이 다르기 때문이다. DML은 롤백할 수 있지만 DDL은 보통 즉시 확정되고, 애플리케이션 계정에 DML만 줄지 DDL까지 줄지도 이 분류로 나눈다 (6절).

> 💡 SELECT만 따로 **DQL(Data Query Language)**로 분류하기도 한다. SQLD·정보처리기사에서는 SELECT를 DML에 포함하는 4분류가 기본이다.

<br>

### 2-1. 자동 커밋과 DDL

MySQL·Oracle에서는 DDL을 실행하는 순간 **진행 중이던 트랜잭션을 먼저 커밋**하고 자기 변경도 곧바로 확정한다. 다음 그림에서 DDL 이후의 ROLLBACK은 되돌릴 것이 없다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/database/unit15/ddl-autocommit.png" width="100%">

DDL은 행이 아니라 테이블 정의 같은 객체 구조를 바꾸는 문장이다. MySQL은 DDL 실행 전에 트랜잭션을 끝내고 대부분 실행 뒤에도 암묵적 커밋을 하며, Oracle도 "모든 DDL 앞뒤로 현재 트랜잭션을 암묵적으로 커밋"한다. DDL 앞에 쓴 UPDATE도 같이 확정되므로, 트랜잭션 도중에 DDL을 섞지 않는다.

DDL 말고도 암묵적 커밋을 일으키는 문장이 있다. MySQL은 `GRANT`·`REVOKE`·`CREATE ROLE`도 목록에 넣고, Oracle은 아예 GRANT·REVOKE를 DDL로 분류한다. 그래서 이 두 DBMS에서는 DCL도 자동 커밋이다.

> ⚠️ **DBMS마다 다르다**: MySQL·Oracle에서는 DDL을 롤백할 수 없다. 같은 TRUNCATE라도 PostgreSQL과 SQL Server는 트랜잭션 안에서 ROLLBACK할 수 있다.

| **DBMS** | **TRUNCATE와 트랜잭션** |
| --- | --- |
| **Oracle** | 모든 DDL 앞뒤로 암묵적 커밋이 일어나 롤백할 수 없다 |
| **MySQL** | 암묵적 커밋이 일어나 롤백할 수 없다 |
| **PostgreSQL** | 트랜잭션 안전(transaction-safe)이라 커밋 전이면 롤백된다 |
| **SQL Server** | 트랜잭션 안에서 롤백할 수 있다 |

> ⚠️ 이식성을 생각하면 "TRUNCATE는 롤백 불가"에 기대지 않는다. 운영 DB에서는 어느 DBMS든 실행 전에 백업을 확인한다.

<br>

### 2-2. DML과 TCL — SAVEPOINT 추적

DML은 COMMIT 전까지 확정되지 않고, TCL로 확정·취소한다. `SAVEPOINT`는 트랜잭션 중간에 되돌아갈 지점을 표시한다. 계좌 1은 50000원, 계좌 2는 30000원으로 시작한다.

```sql
UPDATE accounts SET balance = balance - 10000 WHERE id = 1;  -- ① 계좌 1: 40000
SAVEPOINT sp1;                                                -- ② 지점 표시
UPDATE accounts SET balance = balance + 10000 WHERE id = 2;  -- ③ 계좌 2: 40000
ROLLBACK TO SAVEPOINT sp1;                                    -- ④ ③만 취소 → 계좌 2: 30000
COMMIT;                                                       -- ⑤ ①만 확정
```

| **단계** | **계좌 1** | **계좌 2** |
| --- | --- | --- |
| ① 출금 | 40000 | 30000 |
| ③ 입금 | 40000 | 40000 |
| ④ sp1로 롤백 | 40000 | 30000 |
| ⑤ COMMIT | **40000** | **30000** |

④에서 취소된 것은 sp1 **이후**의 작업뿐이라 ①의 출금은 살아 있다. 트랜잭션의 성질과 상태는 unit13을 참고한다.

<br>

### 3. DELETE vs TRUNCATE vs DROP

셋 모두 "삭제"지만 **무엇을 지우는지**와 **되돌릴 수 있는지**가 다르다.

| **명령어** | **지우는 대상** | **분류와 롤백** |
| --- | --- | --- |
| **DELETE** | 조건에 맞는 행 (`WHERE` 사용 가능) | DML, 커밋 전이면 **롤백 가능** |
| **TRUNCATE** | 모든 행, 구조는 유지 (`WHERE` 불가) | DDL, 롤백은 DBMS마다 다름 (2-1) |
| **DROP** | **테이블 구조 자체** | DDL, MySQL·Oracle은 롤백 불가 |

저장 공간도 다르다. DELETE는 행만 지워 확보한 공간을 그 테이블이 다시 쓰게 두고, TRUNCATE는 테이블의 저장 공간을 초기화한다. 공간을 실제로 돌려주는 방식은 DBMS마다 다르다(예: MySQL InnoDB는 file-per-table이면 테이블스페이스를 다시 만들어 OS에 돌려준다).

속도 차이는 지우는 방식에서 나온다. DELETE는 행을 하나씩 지우며 행마다 로그를 남긴다. TRUNCATE는 행을 스캔하지 않고 한꺼번에 비운다. SQL Server는 행 삭제 대신 데이터 페이지 해제만 기록하고, MySQL은 테이블을 drop하고 다시 만든다.

이 차이 때문에 TRUNCATE에는 DELETE와 다른 동작이 따라온다.

- **트리거**: ON DELETE 트리거가 실행되지 않는다 (MySQL, PostgreSQL, SQL Server 공통)
- **자동 증가 값**: MySQL의 AUTO_INCREMENT와 SQL Server의 IDENTITY가 처음 값으로 돌아간다. DELETE는 유지한다. PostgreSQL은 기본이 유지(`CONTINUE IDENTITY`)이고 `RESTART IDENTITY`를 줘야 돌아간다
- **외래키**: SQL Server는 다른 테이블이 외래키로 참조하는 테이블을 TRUNCATE할 수 없다

| **흔한 오해** | **실제** |
| --- | --- |
| TRUNCATE는 DML이다 | MySQL은 TRUNCATE를 DDL로 규정한다. 그래서 암묵적 커밋이 일어난다 |
| DELETE와 TRUNCATE는 같다 | 결과 행 수는 같아도 로그·트리거·자동 증가 값·롤백이 다르다 |
| DROP은 데이터만 지운다 | 데이터와 테이블 정의가 모두 사라진다. 비우기만 하려면 TRUNCATE나 DELETE를 쓴다 |

> ⚠️ 면접에서는 "TRUNCATE는 롤백 불가"로만 답하지 말고 "MySQL에서는 암묵적 커밋 때문에 불가, PostgreSQL·SQL Server는 가능"까지 말한다.

<br>

### 4. SELECT의 논리적 실행 순서

SQL은 **작성 순서와 실행 순서가 다르다**. 아래 데이터로 순서를 따라가 보자 (예시 SQL은 MySQL 기준이다).

| **dept_id** | **salary** | **hire_date (WHERE 통과 ✓)** |
| --- | --- | --- |
| 10 | 5000 | 2024-03 ✓ |
| 10 | 4200 | 2023-05 ✗ |
| 10 | 3000 | 2024-06 ✓ |
| 20 | 4500 | 2024-02 ✓ |
| 20 | 4100 | 2024-09 ✓ |
| 30 | 3500 | 2024-01 ✓ |
| 30 | 2800 | 2023-11 ✗ |
| 40 | 6000 | 2023-08 ✗ |

```sql
SELECT   dept_id, AVG(salary) AS avg_sal
FROM     employees
WHERE    hire_date >= '2024-01-01'
GROUP BY dept_id
HAVING   AVG(salary) >= 4000
ORDER BY avg_sal DESC
LIMIT    1;
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/database/unit15/sql-exec-order.png" width="100%">

그림에서 **숫자가 줄어드는 지점**을 본다. WHERE에서 8행이 5행이 되고, GROUP BY가 5행을 부서별 3그룹(10: 평균 4000, 20: 평균 4300, 30: 평균 3500)으로 묶고, HAVING이 평균 4000 미만인 30번 그룹을 버린다. 최종 결과는 `20 | 4300` 한 행이다.

**WHERE와 HAVING의 자리**도 여기서 정해진다. WHERE는 그룹화 **전**이라 행 하나의 값으로만 거를 수 있고, HAVING은 그룹화 **후**라 `AVG(salary)` 같은 집계 결과로 거른다. 집계가 필요 없는 조건(예: `dept_id = 10`)은 WHERE에 쓰는 편이 유리하다. 그룹으로 묶기 전에 행이 줄어 묶을 양이 적기 때문이다 (unit16 참고).

**별칭을 쓸 수 있는 위치**도 이 순서로 설명된다. 별칭 `avg_sal`은 ⑤ SELECT에서 만들어지므로 ② WHERE 시점에는 없다. 표준 SQL은 WHERE에서 별칭 참조를 허용하지 않는다. ⑥ ORDER BY는 SELECT 뒤라서 쓸 수 있다.

<br>

### 5. NULL과 3값 논리

**NULL**은 "값이 없음(알 수 없음)"이라는 표시다. 0이나 빈 문자열은 NULL이 아니라 **값**이다(Oracle은 예외로 빈 문자열을 NULL로 다룬다). MySQL에서 `0 IS NULL`과 `'' IS NULL`은 둘 다 거짓이다.

NULL이 낀 비교는 TRUE도 FALSE도 아닌 **UNKNOWN**이 되고, WHERE는 결과가 TRUE인 행만 통과시킨다. 그래서 `= NULL`은 어떤 행도 고르지 못한다.

| **식** | **결과** | **이유** |
| --- | --- | --- |
| `salary = NULL` | UNKNOWN | 알 수 없는 값과 같은지는 알 수 없다 |
| `NULL = NULL` | UNKNOWN | 양쪽 다 알 수 없으니 같은지도 모른다 |
| `salary IS NULL` | TRUE 또는 FALSE | NULL 여부를 묻는 전용 연산자다 |

같은 원리로 `NOT IN` 목록에 NULL이 섞이면 결과가 통째로 비는 함정이 생긴다 (unit08 참고). 집계 함수가 NULL을 다루는 방식과 `COALESCE`로 기본값을 채우는 방법은 unit16을 참고한다.

<br>

### 6. DCL과 권한 설계

`GRANT`는 권한을 주고 `REVOKE`는 회수한다. MySQL·Oracle에서는 둘 다 자동 커밋이라 ROLLBACK으로 되돌릴 수 없다 (2-1).

```sql
-- 사용자에게 students 테이블 조회 권한 부여
GRANT SELECT ON students TO user1;
-- 부여한 권한 회수
REVOKE SELECT ON students FROM user1;
```

실무에서는 아래처럼 DB 단위로 범위를 정한다.

```sql
GRANT SELECT, INSERT, UPDATE, DELETE ON app_db.* TO 'app_user'@'%';
REVOKE DELETE ON app_db.orders FROM 'app_user'@'%';  -- 부여한 권한 중 일부만 회수
```

**최소 권한 원칙**: 계정에는 일을 하는 데 필요한 **최소한의 권한**만 준다. 2절의 분류가 그대로 계정을 나누는 기준이 된다.

| **계정** | **주는 권한** | **쓰는 곳** |
| --- | --- | --- |
| **애플리케이션** | 필요한 테이블의 SELECT·INSERT·UPDATE·DELETE | 서비스 서버의 커넥션 풀 |
| **마이그레이션** | CREATE·ALTER·DROP·INDEX | 배포 때만 사용 |
| **읽기 전용** | SELECT | 리포트·분석 |
| **관리자(DBA)** | 전체 | 사람이 직접 접속할 때만 |

애플리케이션 계정에 DBA 수준 권한을 주면, 코드 버그나 침해가 곧 **DB 전체의 사고**가 된다. 예를 들어 SQL 인젝션 취약점이 있을 때 계정이 DML 권한만 가졌다면 피해는 그 테이블의 데이터 조회·변조로 제한된다. 그러나 DROP·GRANT 권한까지 있으면 공격자가 테이블을 지우거나 새 권한을 만들 수 있고, MySQL·Oracle에서는 DDL이 자동 커밋이라 되돌릴 수도 없다. 권한은 취약점을 막지는 못하지만 **피해 범위를 줄인다** (web-security unit02 참고).

<br>

### 7. 관련 유닛

- DDL 문법은 unit06, DML 문법은 unit07, 트랜잭션은 unit13을 참고한다
- 집계와 HAVING은 unit16, 옵티마이저와 실행 계획은 unit18을 참고한다
