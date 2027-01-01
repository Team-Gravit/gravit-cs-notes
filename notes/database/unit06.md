## DDL(Data Definition Language)

데이터베이스의 **구조(테이블·인덱스·스키마)를 정의하는 언어**다. 행을 다루는 DML(unit07 참고)과 달리, 데이터가 담길 **그릇 자체**를 만들고 바꾸고 지운다. 이 노트의 SQL은 **MySQL 8.0** 기준이고, DBMS마다 문법이 다른 곳은 따로 표시한다. 명령어 분류 전체는 unit15를 참고한다.

<br>

<a id="ddl-commands"></a>

### 1. DDL의 명령어

| **명령어** | **대상** | **이 노트에서 볼 것** |
| --- | --- | --- |
| **CREATE** | 데이터베이스, 테이블, 인덱스 | 컬럼 타입·제약 선언 |
| **ALTER** | 테이블 구조 | MODIFY가 속성을 지우는 함정 |
| **DROP** | 객체 전체 | 외래 키가 있을 때 지우는 순서 |
| **TRUNCATE** | 테이블의 모든 행 | 테이블을 다시 만드는 방식 |

MySQL에서는 네 명령어에 공통인 특성이 하나 있다. **실행하는 순간 확정되고 되돌릴 수 없다**(4절). PostgreSQL·SQL Server는 트랜잭션 안에서 실행한 DDL을 대부분 롤백할 수 있다(unit15 참고). 그래서 MySQL에서 DDL은 DML보다 실행 전 확인이 훨씬 중요하다.

<br>

<a id="create-table"></a>

### 2. CREATE

외래 키가 참조하는 테이블이 먼저 있어야 하므로 `departments`부터 만든다. 데이터베이스는 만든다고 자동으로 선택되지 않아 `USE`가 필요하다.

```sql
CREATE DATABASE school;
USE school;

CREATE TABLE departments (
    department_id INT PRIMARY KEY,
    name          VARCHAR(50) NOT NULL
);

CREATE TABLE students (
    student_id    INT PRIMARY KEY,
    name          VARCHAR(50) NOT NULL,
    email         VARCHAR(100),
    department_id INT,
    created_at    DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (department_id) REFERENCES departments(department_id)
);
```

컬럼 하나는 **이름 + 타입 + 제약 + 기본값**으로 선언한다. 타입은 값의 성질로 고른다. 금액은 DECIMAL, 시각은 DATETIME·TIMESTAMP, 문자열은 업무상 허용하는 최대 길이를 `VARCHAR(n)`으로 잡는다(타입 선택 기준은 unit01 참고, 기본 키를 일련번호로 할지 UUID로 할지는 unit04 참고, 제약 문법은 unit05 참고).

> ⚠️ MySQL 8.0.13부터 기본값에 함수나 식을 쓸 수 있고, 이때는 괄호로 감싼다. 예외는 TIMESTAMP·DATETIME 컬럼의 `CURRENT_TIMESTAMP`뿐이다. DATE 컬럼에 오늘 날짜를 넣으려면 `DEFAULT (CURRENT_DATE)`처럼 쓴다.

<br>

<a id="alter-table"></a>

### 3. ALTER

| **작업** | **MySQL 문법** | **주의** |
| --- | --- | --- |
| **컬럼 추가** | `ADD phone VARCHAR(20)` | 기존 행에 채울 값이 필요하다(아래 표) |
| **컬럼 정의 변경** | `MODIFY name VARCHAR(100) NOT NULL` | 이름은 못 바꾸고, 속성을 다시 적어야 한다 |
| **컬럼 이름 변경** | `RENAME COLUMN name TO n_name` | 정의는 그대로 둔다 |
| **컬럼 삭제** | `DROP COLUMN phone` | 그 컬럼의 데이터도 사라진다 |
| **제약 추가** | `ADD CONSTRAINT uk_email UNIQUE (email)` | |
| **UNIQUE 삭제** | `DROP INDEX uk_email` | 같은 이름의 인덱스를 지운다 |
| **외래 키 삭제** | `DROP FOREIGN KEY 제약이름` | 이름은 `SHOW CREATE TABLE`로 확인 |

모든 문장은 `ALTER TABLE students ...` 뒤에 붙인다. MySQL 8.0.19부터는 `DROP CONSTRAINT uk_email`처럼 **제약 종류와 상관없이 이름만으로** 지울 수도 있다.

컬럼을 추가할 때 기존 행에 들어가는 값은 정의에 따라 다르다.

| **새 컬럼의 정의** | **기존 행의 값** |
| --- | --- |
| **DEFAULT 지정** | 그 기본값 |
| **DEFAULT 없음, NULL 허용** | NULL |
| **DEFAULT 없음, NOT NULL** | 타입의 암묵적 기본값이 들어갈 수 있다(예: INT는 0, VARCHAR는 빈 문자열) |

NOT NULL 컬럼을 추가할 때는 의도하지 않은 0이나 빈 문자열이 남지 않도록 DEFAULT를 직접 정하는 편이 안전하다.

**MODIFY는 적지 않은 속성을 지운다.** NOT NULL·DEFAULT·COMMENT 같은 컬럼 속성은 새 정의에 쓰지 않으면 이어받지 않으므로 다시 적어야 한다. PRIMARY KEY·UNIQUE 같은 인덱스 속성은 다시 적는 대상이 아니다.

```sql
-- 현재: name VARCHAR(50) NOT NULL
ALTER TABLE students MODIFY name VARCHAR(100);
-- 결과: name VARCHAR(100)  ← NOT NULL이 사라져 NULL이 들어갈 수 있다

ALTER TABLE students MODIFY name VARCHAR(100) NOT NULL;  -- 유지하려면 다시 적는다
```

> ⚠️ `MODIFY`와 `RENAME COLUMN`은 오라클 호환을 위한 **MySQL 확장 문법**이다. 다른 DBMS에서는 문법이 다를 수 있다. 예를 들어 PostgreSQL은 `RENAME COLUMN`은 같은 형태지만, 타입은 `MODIFY` 대신 `ALTER COLUMN ... TYPE`으로 바꾼다.

큰 테이블의 ALTER가 쓰기를 막는 경우와 메타데이터 락은 unit01 8절을 참고한다.

<br>

<a id="implicit-commit"></a>

### 4. DDL은 롤백되지 않는다

DML은 COMMIT 전까지 ROLLBACK으로 취소할 수 있다. MySQL의 DDL은 다르다. `CREATE TABLE`, `ALTER TABLE`, `DROP TABLE`, `TRUNCATE TABLE`, `CREATE INDEX`, `DROP INDEX` 같은 DDL을 만나면 **진행 중인 트랜잭션을 먼저 COMMIT**하고, 대부분은 실행한 뒤에도 커밋한다. 단 `TEMPORARY` 테이블의 CREATE·DROP은 예외다. 이를 **암묵적 커밋**이라 한다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/database/unit06/ddl-implicit-commit.png" alt="트랜잭션에서 INSERT한 뒤 ALTER TABLE을 실행하면 암묵적 COMMIT으로 INSERT가 확정되어 이후 ROLLBACK할 것이 남지 않는다" width="100%">

그림에서 ②의 ALTER가 ①의 INSERT까지 확정해 버려서, ③의 ROLLBACK으로는 되돌릴 수 없다. DDL만 못 되돌리는 것이 아니라 **그 앞에서 하던 작업도 함께 확정**된다.

> ⚠️ "DDL을 트랜잭션으로 감싸면 실패 시 되돌릴 수 있다"는 MySQL에서는 오해다. 잘못 실행한 DROP·TRUNCATE는 ROLLBACK으로 되돌릴 수 없다. 트랜잭션 자체는 unit13 참고.

> 💡 롤백할 수 없다고 반쯤 바뀐 상태가 남는 것은 아니다. MySQL 8.0의 **원자적 DDL**(atomic DDL)은 InnoDB 테이블의 DDL 한 문장을, 도중에 서버가 멈춰도 전부 반영하거나 전부 취소한다. 사용자가 ROLLBACK할 수 있는 트랜잭션 DDL과는 다르다.

<br>

<a id="drop-truncate"></a>

### 5. DROP과 TRUNCATE

| **명령어** | **하는 일** | **MySQL에서 눈여겨볼 점** |
| --- | --- | --- |
| **TRUNCATE TABLE** | 테이블을 **다시 만들어** 행을 비움 | DELETE보다 빠르고, 트리거와 영향 행 수가 다르다 |
| **DROP TABLE** | 정의와 데이터를 모두 제거 | `IF EXISTS`가 없으면 없는 테이블에서 오류 |
| **DROP DATABASE** | 데이터베이스를 제거 | 안의 객체도 함께 사라진다 |

```sql
TRUNCATE TABLE students;         -- 행만 비운다
DROP TABLE IF EXISTS students;   -- 테이블이 없으면 오류 대신 Note(SHOW WARNINGS로 확인)
DROP DATABASE school;            -- 데이터베이스째 제거
```

DELETE·TRUNCATE·DROP의 분류와 롤백 차이는 unit15 3절에 정리되어 있다. 여기서는 TRUNCATE가 "WHERE 없는 DELETE"가 아닌 이유를 본다. 행을 지우는 DML이 아니라 테이블을 다시 만드는 DDL이기 때문에 `ON DELETE` 트리거가 실행되지 않고, 지운 행 수도 돌려주지 않으며(보통 `0 rows affected`), **AUTO_INCREMENT가 시작값으로 돌아간다**.

```
id 1, 2를 넣은 뒤
DELETE FROM t;          → 다음 INSERT의 id = 3   (카운터 유지)
TRUNCATE TABLE t;       → 다음 INSERT의 id = 1   (카운터 초기화)
```

> 💡 DELETE로 비운 뒤에도 id가 이어지는 것은 카운터를 테이블이 따로 기억하기 때문이다. id를 처음부터 다시 쓰고 싶을 때만 TRUNCATE를 고려한다.

**외래 키가 참조하는 부모는 먼저 지울 수 없다.** 자식 테이블이 비어 있어도 MySQL(InnoDB)이 부모의 DROP과 TRUNCATE를 막는다. 아래는 위 예제와 별개로, 2절의 두 테이블이 있는 상태에서 시작한다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/database/unit06/fk-drop-order.png" alt="테이블은 부모 departments부터 만들고 자식 students부터 지우며, 참조되는 부모를 먼저 지우면 DROP과 TRUNCATE가 오류가 난다" width="100%">

```sql
DROP TABLE departments;       -- 오류: students의 외래 키가 참조 중
TRUNCATE TABLE departments;   -- 오류: 다른 테이블의 외래 키가 참조하는 InnoDB 테이블은 TRUNCATE 불가
DROP TABLE students;          -- 자식을 먼저 지우면
DROP TABLE departments;       -- 부모도 지워진다
```

> ⚠️ `SET foreign_key_checks = 0`으로 검사를 끄면 부모를 지울 수 있다. 하지만 자식 행이 사라진 부모를 가리킨 채 남고, 검사를 끈 동안 들어온 행은 다시 켜도 검사되지 않는다. 운영에서는 순서를 지켜 지운다.

<br>

<a id="index-ddl"></a>

### 6. 인덱스 DDL

인덱스도 DDL로 만들고 지운다. 구조와 동작 원리는 unit14에서 다룬다.

```sql
CREATE INDEX idx_students_created ON students (created_at);
CREATE UNIQUE INDEX uk_departments_name ON departments (name);
DROP INDEX idx_students_created ON students;
```

**만들기 전후에 확인할 것**

1. 느린 쿼리를 실행 계획으로 확인한다(unit18 참고)
2. 그 쿼리의 WHERE·JOIN·ORDER BY에 쓰이는 컬럼을 고른다. 컬럼이 여럿이면 순서가 중요하다(unit14 복합 인덱스 참고)
3. 만든 뒤 실행 계획에서 실제로 쓰이는지 다시 확인한다

인덱스는 많을수록 좋은 것이 아니다. INSERT·UPDATE·DELETE마다 인덱스도 함께 고쳐야 하고 저장 공간도 차지한다(unit14 참고). 쓰이지 않는 인덱스는 `DROP INDEX`로 정리한다.

> 💡 외래 키에 필요한 인덱스는 지울 수 없다. 외래 키 컬럼으로 시작하는 다른 인덱스를 먼저 만들거나 외래 키 제약을 먼저 지워야 한다. `CREATE INDEX`와 `DROP INDEX`도 암묵적 커밋을 일으킨다.
