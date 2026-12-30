## 외래키와 제약 조건

**제약 조건**은 잘못된 데이터가 테이블에 들어오지 못하게 DB가 직접 막는 규칙이다. 제약이 없으면 존재하지 않는 부서 번호(`dept_id = 999`)를 가진 직원 행이나 가격이 -100인 상품 행이 그대로 저장된다. 애플리케이션 검증이 빠진 경로 하나만 있어도 이런 행이 생기고, 한번 들어간 뒤에는 어느 행이 잘못인지 찾기 어렵다. **외래키**(FK, Foreign Key)는 그중 "다른 테이블의 행을 가리키는 값은 실제로 있어야 한다"는 규칙으로, **참조 무결성**을 지킨다.

<br>

### 1. 제약 조건 한눈에 보기

| **제약**        | **막는 것**                           | **NULL을 만나면**                       |
| --------------- | ------------------------------------- | --------------------------------------- |
| **PRIMARY KEY** | 중복 행, 값 없는 행 (키는 unit04 참고) | 허용하지 않는다                         |
| **NOT NULL**    | 값이 비어 있는 행                     | 거부한다                                |
| **UNIQUE**      | 같은 값이 둘 이상인 행                | NULL끼리는 같지 않다고 보아 여러 개 가능 |
| **CHECK**       | 조건을 어기는 값                      | 조건이 UNKNOWN이 되어 통과한다          |
| **DEFAULT**     | (막지 않고) 값이 없을 때 기본값 채움  | 값을 생략했을 때만 적용된다             |
| **FOREIGN KEY** | 부모에 없는 값을 가리키는 행          | 검사 대상에서 제외된다                  |

NULL은 "값 없음/알 수 없음"이라 `NULL = NULL`도 TRUE가 아니라 UNKNOWN이다(unit03 참고). 그래서 UNIQUE는 두 NULL을 중복이라 단정하지 못하고, CHECK는 FALSE로 확정될 때만 막는다. 값이 반드시 있어야 한다면 NOT NULL을 함께 건다.

```sql
CREATE TABLE products (
    id    INT PRIMARY KEY,
    name  VARCHAR(100) NOT NULL,
    code  VARCHAR(20)  UNIQUE,              -- NULL은 여러 행 가능
    price INT          CHECK (price > 0),   -- price가 NULL이면 통과
    stock INT          DEFAULT 0            -- INSERT에서 생략하면 0
);
```

한 테이블에 UNIQUE는 여러 컬럼에 각각 지정할 수 있다. 기본키는 테이블당 하나지만 UNIQUE는 `code`, `email`처럼 여러 속성에 걸 수 있고, `UNIQUE (a, b)`처럼 여러 컬럼 조합에 걸 수도 있다.

> 💡 UNIQUE가 NULL을 어떻게 다루는지는 DBMS마다 다를 수 있으므로 DBMS를 옮길 때는 이 동작을 직접 확인해야 한다.

<br>

### 2. 외래키(Foreign Key)

자식 테이블의 컬럼이 부모 테이블의 **기본키 또는 고유키**를 가리키게 선언하면, DB가 양방향으로 검사한다. 외래키는 속성 하나일 수도, 부모 키가 복합키일 때처럼 속성 여러 개의 집합일 수도 있고, 한 테이블에 여러 개 둘 수 있다.

| **방향**        | **연산**           | **규칙**                          |
| --------------- | ------------------ | --------------------------------- |
| **자식 쪽**     | INSERT, UPDATE     | FK 값은 부모에 있거나 NULL이어야 함 |
| **부모 쪽**     | DELETE, UPDATE(키) | 그 행을 가리키는 자식이 없어야 함   |

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/database/unit05/image1.png" width="100%">

<br>

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/database/unit05/fk-violations.png" width="100%">

부서 10·20만 있을 때 세 연산의 결과다. 마지막 행처럼 FK 값이 NULL이면 부모를 찾지 않는다. 복합 FK는 기본 설정에서 컬럼 하나라도 NULL이면 검사를 건너뛴다.

**NULL을 허용하는 FK의 의미**

| **FK 컬럼** | **관계**          | **예**                             |
| ----------- | ----------------- | ---------------------------------- |
| **NULL 허용** | 선택적 (부모 없이 존재 가능) | 소속 부서가 아직 없는 신입 직원 |
| **NOT NULL**  | 필수 (반드시 부모가 있음)    | 주문 항목은 반드시 어떤 주문에 속함 |

NULL을 허용하면 "부모 없는 자식"이 합법이 되므로, 필수여야 하는 관계에는 NOT NULL을 같이 걸어야 고아 행을 막을 수 있다. 식별/비식별 관계와의 연결은 unit02를 참고한다.

<br>

### 3. 참조 동작 옵션

부모가 삭제·수정될 때 자식을 어떻게 할지 `ON DELETE`/`ON UPDATE` 뒤에 지정한다. 생략하면 `NO ACTION`이다.

| **옵션**        | **부모 삭제·수정 시**                         | **DBMS 주의**                                      |
| --------------- | --------------------------------------------- | -------------------------------------------------- |
| **CASCADE**     | 자식도 함께 삭제·수정                         | 연쇄 동작은 트리거를 실행하지 않는다 (MySQL)        |
| **SET NULL**    | 자식의 FK를 NULL로                            | 자식 컬럼이 NOT NULL이면 쓸 수 없다                |
| **SET DEFAULT** | 자식의 FK를 기본값으로                        | InnoDB는 정의 자체를 거부, PostgreSQL은 지원        |
| **RESTRICT**    | 자식이 있으면 즉시 거부                       | 검사를 뒤로 미룰 수 없다                           |
| **NO ACTION**   | 자식이 있으면 거부 (기본값)                   | PostgreSQL은 검사 시점을 미룰 수 있음, InnoDB는 RESTRICT와 동일 |

**NO ACTION과 RESTRICT**는 둘 다 자식이 있으면 거부한다. InnoDB에서는 둘이 같지만, PostgreSQL에서 NO ACTION은 제약이 DEFERRABLE이면 트랜잭션 끝에 검사하므로 그 전에 자식을 정리하면 통과한다. RESTRICT는 검사를 미룰 수 없어 항상 즉시 거부한다.

```sql
CREATE TABLE employees (
    employee_id   INT PRIMARY KEY,
    name          VARCHAR(50) NOT NULL,
    department_id INT,
    FOREIGN KEY (department_id)
        REFERENCES departments(department_id)
        ON DELETE SET NULL
        ON UPDATE CASCADE
);
```

부서 20(영업)에 직원 2명이 속한 상태에서 `DELETE FROM departments WHERE department_id = 20`을 실행하면 옵션별 결과는 다음과 같다.

```
옵션         departments      employees (dept 20였던 2행)
RESTRICT     삭제 거부        그대로
SET NULL     20 삭제          department_id → NULL (행은 유지)
CASCADE      20 삭제          2행 모두 삭제
```

`ON UPDATE SET NULL`도 문법상 가능하지만 부모의 키 값이 바뀔 때 자식이 소속을 잃으므로 위 예시는 `ON UPDATE CASCADE`를 썼다. 키는 보통 바뀌지 않아 ON UPDATE는 거의 쓰이지 않는다.

<br>

### 4. CASCADE의 위험과 삭제 설계

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/database/unit05/cascade-chain.png" width="100%">

계층 구조(카테고리 → 하위 카테고리 → 상품)에 CASCADE가 걸려 있으면 행 하나를 지운 결과가 테이블을 건너 번진다. 지운 사람은 1행을 지웠다고 생각하지만 실제로는 수천 행이 사라질 수 있고, MySQL에서는 연쇄 동작이 트리거를 실행하지 않아 삭제 트리거로 남기던 감사 로그도 비게 된다.

| **방식**            | **동작**                              | **비용**                                   |
| ------------------- | ------------------------------------- | ------------------------------------------ |
| **CASCADE**         | DB가 자식까지 지움                    | 실수 한 번에 대량 삭제, 복구는 백업뿐      |
| **RESTRICT + 순서 삭제** | 자식을 먼저 지우고 부모를 지움      | 코드가 삭제 순서를 알아야 함               |
| **soft delete**     | `deleted_at`만 채우고 행은 남김       | 조회마다 조건 필요, FK가 지워진 부모도 허용 |

로그 같은 종속 데이터(주문 항목 → 주문)처럼 부모 없이 의미가 없는 경우에는 CASCADE가 맞다. 반면 사용자·카테고리처럼 다른 곳에서 많이 참조하는 부모는 RESTRICT를 기본으로 두고 soft delete로 지우는 편이 안전하다. soft delete는 행이 남아 있으므로 FK가 삭제된 부모를 계속 허용하고, UNIQUE 값도 삭제 후 재사용할 수 없다는 점을 감안해야 한다.

<br>

### 5. 자기 참조와 순환 참조

**자기 참조**는 같은 테이블의 다른 컬럼을 가리키는 FK다. 카테고리 트리나 대댓글처럼 계층을 한 테이블에 담을 때 쓴다.

```sql
CREATE TABLE comments (
    id        INT PRIMARY KEY,
    parent_id INT NULL,                           -- 루트 댓글은 NULL
    body      TEXT NOT NULL,
    FOREIGN KEY (parent_id) REFERENCES comments(id)
);
```

- 루트 행의 `parent_id`는 NULL이어야 한다. NOT NULL이면 첫 행을 넣을 수 없다
- 삽입은 부모를 먼저, 삭제는 자식을 먼저 해야 한다 (CASCADE면 하위 전체가 같이 삭제됨)
- MySQL에서는 한 컬럼이 자기 자신을 참조하는 것은 안 되고, 같은 테이블의 다른 컬럼은 가능하다. MySQL 8.4까지는 컬럼 옆에 바로 쓴 `REFERENCES`를 무시하므로 위처럼 `FOREIGN KEY` 절로 적는다

**순환 참조**는 `teams.leader_id → users`, `users.team_id → teams`처럼 서로를 가리킨다. 어느 쪽을 먼저 넣어도 상대 행이 없어서 검사에 걸린다. 해결책은 검사 시점에 달려 있다.

| **검사 시점**           | **동작**                          | **순환 삽입**                         |
| ----------------------- | --------------------------------- | ------------------------------------- |
| **IMMEDIATE** (기본)    | 문장이 끝날 때마다 검사 (InnoDB는 행마다) | 한쪽 FK를 NULL로 넣고 나중에 UPDATE    |
| **DEFERRED**            | 트랜잭션 COMMIT 때 한 번 검사     | 순서 상관없이 넣고 커밋 전에 맞추면 됨 |

```sql
-- PostgreSQL: 지연 가능 FK
ALTER TABLE teams ADD CONSTRAINT fk_leader
    FOREIGN KEY (leader_id) REFERENCES users(id)
    DEFERRABLE INITIALLY DEFERRED;

BEGIN;
INSERT INTO teams (id, leader_id) VALUES (1, 10);   -- users 10은 아직 없음
INSERT INTO users (id, team_id)   VALUES (10, 1);
COMMIT;                                              -- 이때 검사, 통과
```

PostgreSQL에서 DEFERRABLE은 UNIQUE·PRIMARY KEY·EXCLUDE·FK에만 쓸 수 있고 NOT NULL·CHECK는 지연할 수 없다. InnoDB는 NO ACTION도 즉시 거부하므로 NULL을 거치는 방식으로 풀거나, 순환 자체가 필요한지 설계를 다시 본다. 트랜잭션 개념은 unit13을 참고한다.

<br>

### 6. FK 컬럼의 인덱스

부모 행을 지우거나 키를 바꾸려면 DB는 "이 행을 가리키는 자식이 있나"를 자식 테이블에서 찾아야 한다. 이 탐색이 자식 FK 컬럼의 인덱스에 달려 있다.

| **DBMS**        | **자식 FK 컬럼 인덱스**                                        |
| --------------- | -------------------------------------------------------------- |
| **MySQL(InnoDB)** | 없으면 자동 생성 (다른 인덱스가 생기면 자동 인덱스는 조용히 삭제될 수 있음) |
| **PostgreSQL**  | 자동 생성하지 않음. 필요하면 직접 만든다(부모를 자주 삭제·수정하면 권장). 부모 쪽은 PK·UNIQUE라 이미 있음 |

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/database/unit05/fk-index-scan.png" width="100%">

PostgreSQL에서 인덱스를 만들지 않으면 부모 행을 지우거나 키를 바꿀 때마다 자식 테이블을 훑는다. 자식이 수백만 행이고 부모를 한 번에 많이 지우면 스캔이 삭제한 행 수만큼 반복되어 문장 하나가 오래 걸린다. 오래 걸리는 동안 트랜잭션이 열려 있어 락 경합도 길어진다(unit17 참고). MySQL은 인덱스가 자동이라 이 문제가 드러나지 않지만, MySQL에서 PostgreSQL로 스키마를 옮기면 인덱스가 빠지기 쉽다.

그렇다고 모든 FK에 무조건 거는 것은 아니다. 인덱스는 INSERT·UPDATE·DELETE마다 함께 갱신되고 저장 공간도 쓴다(unit14 참고).

| **상황**                                             | **인덱스**                                  |
| ---------------------------------------------------- | ------------------------------------------- |
| 부모를 삭제·수정하거나 자식을 FK로 조인·조회한다     | 만든다                                      |
| FK가 이미 복합 인덱스의 맨 앞 컬럼이다               | 별도로 만들지 않아도 된다 (unit14 참고)     |
| 부모가 거의 안 바뀌는 코드 테이블이고 자식도 작다    | 생략해도 된다                               |

<br>

### 7. 흔한 오해 정리

| **오해**                       | **사실**                                                           |
| ------------------------------ | ------------------------------------------------------------------ |
| FK는 PK만 참조한다             | PK 또는 고유 키를 참조한다                                         |
| FK는 NULL이 안 된다            | 가능하며 NULL은 검사하지 않는다. 필수 관계는 NOT NULL을 같이 건다 |
| FK를 걸면 인덱스가 생긴다      | MySQL(InnoDB)만 자동, PostgreSQL은 자동 생성하지 않는다(필요하면 직접 만든다) |
| NO ACTION과 RESTRICT는 같다    | InnoDB에서는 같다. PostgreSQL은 NO ACTION의 검사만 미룰 수 있다   |
| CASCADE는 편하고 안전하다      | 대량 연쇄 삭제가 일어나고 (MySQL은) 트리거가 실행되지 않는다      |
