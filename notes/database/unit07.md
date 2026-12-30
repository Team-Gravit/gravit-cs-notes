## DML(Data Manipulation Language)

테이블에 저장된 **행을 읽고 바꾸는 언어**다. DDL이 테이블의 모양을 정한다면(unit06 참고) DML은 그 안의 데이터를 다룬다. 애플리케이션이 하는 일은 대부분 이 네 가지의 조합이다.

| **명령어** | **하는 일** | **영향 범위를 정하는 것** |
| --- | --- | --- |
| **SELECT** | 조회 | `WHERE`에 맞는 행 |
| **INSERT** | 삽입 | 넣는 행 (조건 없음) |
| **UPDATE** | 수정 | `WHERE`에 맞는 행 |
| **DELETE** | 삭제 | `WHERE`에 맞는 행 |

SELECT·UPDATE·DELETE의 범위는 모두 `WHERE`가 정한다. 그래서 `WHERE`를 정확히 읽고 쓰는 것이 이 유닛의 중심이다. 아래 예시는 모두 이 표를 기준으로 한다.

**students 테이블 (예시 데이터)**

| **student_id** (PK) | **name** | **email** | **department_id** |
| --- | --- | --- | --- |
| 1 | 홍길동 | hong@example.com | 1 |
| 2 | 김철수 | kim@example.com | 1 |
| 3 | 이영희 | NULL | 2 |
| 4 | 박민수 | park@example.com | NULL |

<br>

### 1. SELECT와 WHERE

`SELECT` 뒤에는 가져올 컬럼을 쓴다. `*`는 모든 컬럼이다.

```sql
SELECT * FROM students;                  -- 모든 컬럼
SELECT student_id, name FROM students;   -- 지정한 컬럼만
SELECT * FROM students WHERE department_id IN (1, 2) AND name LIKE '홍%';
```

`WHERE`는 조건이 **참(TRUE)인 행만** 남긴다. 거짓(FALSE)과 알 수 없음(UNKNOWN)은 모두 버린다. 아래 함정은 대부분 이 "알 수 없음"에서 나온다.

| **조건** | **의미** | **주의** |
| --- | --- | --- |
| `=`, `>`, `<` | 비교 | 한쪽이 NULL이면 결과는 UNKNOWN |
| `!=`, `<>` | 같지 않음 | MySQL은 둘을 같은 뜻으로 받는다 |
| `AND` | 두 조건을 모두 만족하는 행을 조회한다 | `OR`보다 먼저 계산된다 |
| `OR` | 두 조건 중 하나라도 만족하는 행을 조회한다 | 섞어 쓰면 괄호로 묶는다 |
| `NOT` | 조건을 부정한다 | `NOT department_id = 1`에서도 NULL 행은 UNKNOWN이라 빠진다 |
| `BETWEEN a AND b` | 범위 | **양 끝 포함** (`a <= x AND x <= b`) |
| `IN (…)` | 목록 중 하나 | 목록에 NULL이 끼면 `NOT IN`은 아무 행도 못 고른다 |
| `LIKE` | 패턴 | `%`는 임의 길이(0자 포함)의 문자열을 나타내는 와일드카드, `_`는 정확히 1자 |
| `IS NULL`, `IS NOT NULL` | NULL 판별 | NULL은 `=`로 비교할 수 없다 |

**결과를 직접 예측해 보자**

| **조건** | **결과 student_id** | **이유** |
| --- | --- | --- |
| `department_id = 1` | 1, 2 | |
| `department_id != 1` | **3** | 4번은 NULL이라 `NULL != 1`이 UNKNOWN → 탈락 |
| `department_id IS NULL` | 4 | |
| `email = NULL` | (없음) | `NULL = NULL`도 UNKNOWN. 아무 행도 못 고른다 |
| `email IS NULL` | 3 | |
| `student_id BETWEEN 2 AND 3` | 2, 3 | 양 끝 포함 |
| `name LIKE '홍%'` | 1 | `'%동'`은 끝, `'%길%'`은 포함 |

```sql
SELECT * FROM students WHERE department_id != 1;   -- 3번만. 4번은 빠진다
SELECT * FROM students
WHERE department_id != 1 OR department_id IS NULL; -- 3, 4
```

> 💡 MySQL의 `<=>`는 NULL까지 안전하게 비교하는 연산자다. `NULL <=> NULL`은 1, `1 <=> NULL`은 0이다. 다른 DBMS에서는 쓸 수 없으니 이식성이 필요하면 `IS NULL`을 쓴다.

> ⚠️ `LIKE '%동'`처럼 앞에 `%`가 오면 인덱스를 쓰지 못해 전체를 훑는다 (unit18 참고).

<br>

### 2. INSERT

테이블에 새 행을 넣는다. 컬럼 목록과 값 목록은 **순서대로 짝**이 맞아야 한다.

```sql
-- 단일 행
INSERT INTO students (student_id, name, email, department_id)
VALUES (5, '최지우', 'choi@example.com', 2);

-- 다중 행: VALUES 목록을 쉼표로 이어 붙인다
INSERT INTO students (student_id, name, email, department_id)
VALUES (6, '정하늘', 'jung@example.com', 1),
       (7, '강바다', NULL, NULL);
```

**컬럼 목록을 쓰는 이유**

| **항목** | **목록 생략** | **목록 명시** |
| --- | --- | --- |
| **값의 짝** | 테이블 정의 순서에 의존 | 이름으로 짝이 정해진다 |
| **컬럼이 추가되면** | 값 개수가 안 맞아 기존 INSERT가 실패한다 | 빠진 컬럼에 DEFAULT·NULL이 들어가 그대로 동작한다 (기본값 없는 NOT NULL 컬럼이면 실패) |
| **읽기** | 값이 어느 컬럼인지 알 수 없다 | 문장만 보고 알 수 있다 |

AUTO_INCREMENT나 DEFAULT가 있는 컬럼은 목록에서 빼면 된다. 기본값이 있는 컬럼을 굳이 넣지 않으면 서버가 파싱할 양도 줄어든다 (MySQL 공식 문서의 INSERT 최적화 항목).

<br>

### 2-1. 키 중복과 UPSERT

PK나 UNIQUE 컬럼에 이미 있는 값을 넣으면 **중복 키 오류**가 나고 그 행은 들어가지 않는다 (MySQL은 `ERROR 1062 Duplicate entry`). 제약 자체는 unit05 참고.

"있으면 수정, 없으면 삽입"이 필요할 때는 `SELECT`로 확인한 뒤 `INSERT`나 `UPDATE`를 고르지 않는다. 확인과 실행 사이에 다른 세션이 같은 키를 넣을 수 있기 때문이다. 한 문장으로 처리하는 문법이 DBMS마다 있다. MySQL은 `ON DUPLICATE KEY UPDATE`다.

```sql
INSERT INTO students (student_id, name, email)
VALUES (1, '홍길동', 'newhong@example.com') AS new
ON DUPLICATE KEY UPDATE email = new.email;
```

| **실행 결과** | **MySQL이 알려 주는 영향 행 수** |
| --- | --- |
| 키가 없어서 새로 삽입 | 1 |
| 키가 있어서 기존 행 수정 | 2 |
| 키가 있고 값이 이미 같아서 변화 없음 | 0 |

> ⚠️ UNIQUE 인덱스가 둘 이상인 테이블에서는 어느 키에 걸렸는지에 따라 한 행만 수정되어 결과를 예측하기 어렵다. MySQL 문서도 이런 테이블에는 이 절을 피하라고 권한다. `VALUES()` 함수로 새 값을 참조하는 옛 방식은 8.0.20부터 deprecated라서 위처럼 행 별칭(8.0.19부터)을 쓴다. 다른 DBMS에는 `MERGE` 같은 별도 문법이 있다.

<br>

### 2-2. 대량 INSERT

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/database/unit07/insert-batch.png" width="100%">

한 건씩 넣으면 문장마다 서버로 요청을 보내고 파싱하고 인덱스를 갱신한다. 그림에서 위쪽 화살표 수가 곧 이 비용의 횟수다. MySQL 문서는 이 비용을 연결·요청 전송·파싱·행 삽입·인덱스 삽입 항목으로 나누고, 여러 행을 한 문장에 담으면 한 건씩 넣는 것보다 **훨씬 빠르다**고 설명한다.

| **방법** | **쓰는 때** |
| --- | --- |
| **한 건씩** | 사용자 요청 하나가 행 하나를 만드는 일반 서비스 코드 |
| **다중 행 INSERT** | 한 번에 여러 행을 넣는 배치. 적당한 크기로 끊어 반복한다 |
| **LOAD DATA** | 텍스트 파일을 통째로 적재할 때. MySQL 문서는 INSERT보다 보통 20배 빠르다고 한다 |

문장 하나에 너무 많은 행을 넣으면 실패했을 때 다시 해야 할 양도 커진다. 그래서 일정 크기 단위(청크)로 나눠 반복한다.

**INSERT ... SELECT**는 다른 조회 결과를 곧바로 넣는다. 값을 앱으로 가져왔다 다시 보낼 필요가 없다.

```sql
INSERT INTO students_backup (student_id, name)
SELECT student_id, name FROM students WHERE department_id = 1;
```

<br>

### 3. UPDATE

```sql
UPDATE students
SET name = '홍길동수정', email = 'updated@example.com'   -- 여러 컬럼은 쉼표로
WHERE student_id = 1;
```

`UPDATE`는 **실제로 값이 바뀐 행 수**를 돌려준다. 이미 같은 값으로 설정한 행은 수정하지 않으므로 세지 않는다. `WHERE`를 잘못 쓰면 이 숫자가 기대와 달라서 알아챌 수 있다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/database/unit07/where-missing.png" width="100%">

`WHERE`가 없으면 **모든 행**이 대상이다 (MySQL 문서: "With no WHERE clause, all rows are updated"). 문법 오류가 아니므로 DBMS는 막지 않고 그대로 실행한다. 위 그림 ②를 SQL로 쓰면 아래와 같다.

```sql
UPDATE students SET department_id = 9;    -- 4행 모두 department_id = 9
```

**예방하는 장치**

| **장치** | **방법** | **효과** |
| --- | --- | --- |
| **먼저 SELECT** | 같은 `WHERE`로 `SELECT`부터 돌려 대상 행을 눈으로 확인 | 범위를 실행 전에 안다 |
| **트랜잭션** | `BEGIN` → 실행 → 영향 행 수 확인 → `COMMIT` 또는 `ROLLBACK` | 틀렸으면 되돌린다 |
| **safe-updates** | `mysql --safe-updates` (세션에서는 `SET sql_safe_updates=1`) | 키 조건이나 `LIMIT`이 없는 UPDATE·DELETE는 오류 |

> 💡 safe-updates는 `WHERE`에 **키(인덱스) 조건**이 있거나 `LIMIT`이 있어야 통과한다. 키 컬럼을 써도 옵티마이저가 그 인덱스를 쓰지 않기로 하면 오류가 날 수 있다.

**이미 실행해 버렸다면**

트랜잭션 안이고 아직 COMMIT 전이면 `ROLLBACK`으로 되돌릴 수 있다. 자동 커밋 모드에서는 문장이 끝나는 순간 확정되어 불가능하다. 이미 COMMIT했다면 미리 만들어 둔 백업과 변경 이력으로 사고 직전 시점까지 복원(시점 복구)해야 해서 어렵고 비싸다. 위의 예방 장치가 훨씬 싸다. 트랜잭션과 커밋은 unit13 참고.

<br>

### 3-1. 여러 사용자가 같은 행을 수정할 때

기본 격리 수준(REPEATABLE READ)에서 InnoDB의 UPDATE·DELETE는 스캔한 인덱스 레코드마다 배타 락을 건다. **`WHERE` 조건에 걸리지 않는 행이라도 스캔했다면** 잠긴다. 적절한 인덱스가 없어 테이블 전체를 훑으면 모든 행이 잠기고, 다른 사용자의 INSERT까지 막힌다 (MySQL 공식 문서). READ COMMITTED에서는 조건에 맞지 않는 행의 락을 바로 푼다. 같은 행을 동시에 수정하면 늦게 온 쪽은 먼저 온 쪽이 COMMIT·ROLLBACK할 때까지 기다린다.

락 종류와 데드락 예방은 unit17 참고. 데드락의 일반 원리는 operating-system unit09 참고.

<br>

### 4. DELETE

```sql
DELETE FROM students WHERE student_id = 1;   -- 1번 행만 삭제
DELETE FROM students;                        -- WHERE 없음: 모든 행 삭제 (테이블 구조는 남는다)
```

`WHERE`가 없으면 모든 행을 지운다 (MySQL 문서: "With no WHERE clause, all rows are deleted"). UPDATE와 같은 함정이고, 예방 장치도 같다.

> ⚠️ 모든 행을 비우는 일이 목적이면 `TRUNCATE`가 더 빠르다. 다만 MySQL의 `TRUNCATE TABLE`은 암묵적 커밋을 일으켜, 트랜잭션 안에서 실행하면 앞선 작업까지 확정되고 롤백할 수 없다. DELETE·TRUNCATE·DROP의 차이는 unit15, TRUNCATE 문법은 unit06 참고.

<br>

### 5. 대량 UPDATE·DELETE는 나눠서

수백만 행을 한 문장으로 지우면 그 문장이 끝날 때까지 락을 쥐고, 중간에 실패하면 전부 되돌려야 한다. 위 3-1의 락이 오래 유지되어 다른 요청이 줄줄이 기다린다.

MySQL은 단일 테이블 UPDATE·DELETE에 `ORDER BY`와 `LIMIT`을 쓸 수 있다. 문서가 권하는 방식은 `LIMIT` 단위로 **영향 행 수가 `LIMIT`보다 작아질 때까지 반복**하는 것이다.

```sql
DELETE FROM access_log
WHERE created_at < '2025-01-01'
ORDER BY log_id
LIMIT 1000;          -- 영향 행 수가 1000 미만이 될 때까지 앱이 반복 실행
```

한 번에 지우는 양이 작아서 락을 쥐는 시간이 짧고, 중간에 멈춰도 이미 끝난 묶음은 남는다. `UPDATE`도 같은 방식이다. 단, 두 테이블 이상을 묶는 UPDATE·DELETE에는 `ORDER BY`·`LIMIT`을 쓸 수 없다.

<br>

### 6. JOIN·서브쿼리와 함께 쓰는 UPDATE·DELETE

다른 테이블의 값을 보고 수정·삭제해야 할 때 MySQL은 `JOIN`을 쓰는 다중 테이블 문법을 지원한다. JOIN 자체는 unit09 참고.

```sql
-- 다른 테이블 값으로 수정
UPDATE students s JOIN departments d ON s.department_id = d.department_id
SET s.name = CONCAT(d.name, ' ', s.name);

-- 짝이 없는 행만 삭제
DELETE s FROM students s LEFT JOIN departments d ON s.department_id = d.department_id
WHERE d.department_id IS NULL;
```

> ⚠️ **수정·삭제하는 테이블을 같은 문장의 서브쿼리에서 직접 조회할 수 없다.** MySQL은 UPDATE에서 `ERROR 1093`을 낸다. 문서가 소개하는 우회는 서브쿼리를 파생 테이블로 만들어 JOIN하는 것이다. 서브쿼리를 쓰는 DML은 unit08 참고.
