## 서브쿼리 기초 (단일행/다중행, IN, EXISTS)

**서브쿼리**(Subquery)는 다른 쿼리 안에 괄호로 들어 있는 SELECT 문이다. 서브쿼리를 품은 쪽을 **외부쿼리**(메인쿼리), 안쪽을 **내부쿼리**라 한다. 예시는 모두 MySQL 기준이며, 아래 두 테이블로 이어진다.

```
employee (salary 단위: 만원)                       department
id  name    dept_id  office_worker  salary        id  name
1   정대리  10       대리           400           10  개발
2   김사원  10       사원           300           20  영업
3   이인턴  20       인턴           200           30  인사
4   박과장  20       과장           500
5   최사원  20       사원           300
6   한부장  NULL     부장           700
```

<br>

### 1. 왜 서브쿼리가 필요한가

"정대리보다 급여가 높은 직원"에는 값이 두 개 필요하다. 기준값(정대리의 급여)과 그 기준으로 거른 결과다.

- 서브쿼리 없이: `SELECT salary ... WHERE name = '정대리'`로 400을 얻고, 그 값을 손으로 옮겨 `WHERE salary > 400`을 다시 실행한다. 두 쿼리 사이에 급여가 바뀌면 결과가 어긋난다
- 서브쿼리로: 기준값을 구하는 쿼리를 조건 자리에 넣어 **한 문장**으로 끝낸다

```sql
SELECT name, salary
FROM employee
WHERE salary > (SELECT salary FROM employee WHERE name = '정대리');
```

```
박과장 500, 한부장 700
```

서브쿼리의 장점은 세 가지다.

- 쿼리를 **구조화**하여 각 부분을 명확히 구분할 수 있다. "기준값 구하기"와 "기준으로 거르기"가 괄호로 나뉜다
- 복잡한 **JOIN**이나 **UNION**을 대체하는 또 다른 방법을 제공한다
- 단계별로 읽히므로 **가독성**이 좋다. 다만 중첩이 깊어지면 오히려 읽기 어려워진다

<br>

### 2. 서브쿼리 기본 규칙

| **규칙** | **이유** |
| --- | --- |
| **괄호 `()`로 감싼다** | 바깥 쿼리와 경계를 구분한다 |
| **끝에 세미콜론을 쓰지 않는다** | 문장의 끝은 바깥 쿼리 하나뿐이다 |
| **안쪽은 바깥 컬럼을 쓸 수 있고, 바깥은 안쪽 컬럼을 못 쓴다** | 안쪽의 이름 해석은 안 → 바깥 순서다. 바깥에는 서브쿼리의 값·집합·표 하나만 넘어온다 |
| **서브쿼리 자체는 SELECT 문이다** | 바깥은 SELECT 외에 INSERT, UPDATE, DELETE, SET, DO도 가능하다 |

> ⚠️ "서브쿼리에는 ORDER BY를 사용할 수 없다"는 말은 DBMS마다 달라 절대 규칙이 아니다. SQL Server는 `TOP`이나 `OFFSET … FETCH` 없이 서브쿼리에 ORDER BY를 쓰면 오류를 내고, 쓰더라도 `TOP`이 고를 행을 정할 뿐 결과 순서를 보장하지 않는다. MySQL은 문법 오류로 막지 않지만 두 가지 제약이 있다. `IN`·`ALL`·`ANY`·`SOME` 서브쿼리에 **LIMIT**을 함께 쓰면 오류 1235로 거부하고, 인라인 뷰의 ORDER BY는 바깥 쿼리가 집계·DISTINCT·HAVING·ORDER BY를 쓰거나 FROM의 유일한 소스가 아니면 무시된다. `IN`·`EXISTS`는 값이 있는지만 보므로 정렬이 의미 없다. 정렬은 바깥 쿼리 맨 끝에서 한 번 하고, 서브쿼리 안에서는 `LIMIT`·`TOP`으로 행을 고를 때만 쓴다.

<br>

### 3. 위치와 반환 형태로 나누기

서브쿼리는 **어디에 쓰는가**와 **무엇을 돌려주는가** 두 축으로 분류한다.

| **위치** | **이름** | **바깥에서 보는 모양** |
| --- | --- | --- |
| **WHERE 절** | 중첩 서브쿼리 | 값 하나 또는 값의 집합 |
| **FROM 절** | 인라인 뷰 | 테이블 하나 |
| **SELECT 절** | 스칼라 서브쿼리 | 컬럼 하나의 값 |

| **반환 형태** | **쓸 수 있는 연산자** |
| --- | --- |
| **단일행** (값 1개) | `=`, `>`, `<`, `>=`, `<=`, `<>` |
| **다중행** (값 여러 개) | `IN`, `ANY`, `ALL`, `EXISTS` |

<br>

### 4. 단일행과 다중행

`=`는 값 하나와 값 하나를 비교하는 연산자다. 오른쪽에 여러 행이 오면 비교 대상이 정해지지 않으므로 **오류 1242**(Subquery returns more than 1 row)가 난다.

```sql
-- 개발·영업 부서가 2행이라 = 는 오류
SELECT name FROM employee
WHERE dept_id = (SELECT id FROM department WHERE name IN ('개발', '영업'));

-- 다중행이면 IN
SELECT name FROM employee
WHERE dept_id IN (SELECT id FROM department WHERE name IN ('개발', '영업'));
```

```
정대리, 김사원, 이인턴, 박과장, 최사원   (한부장은 dept_id가 NULL이라 제외)
```

<br>

### 5. 다중행 연산자

ANY는 **OR**, ALL은 **AND**로 묶어 읽으면 쉽다. 서브쿼리가 개발 부서 급여 `(400, 300)`을 돌려줄 때를 보자.

| **연산자** | **참이 되는 조건** | **결과** |
| --- | --- | --- |
| **`salary > ANY (400, 300)`** | `> 400` OR `> 300`, 즉 최솟값보다 크다 | 정대리, 박과장, 한부장 |
| **`salary > ALL (400, 300)`** | `> 400` AND `> 300`, 즉 최댓값보다 크다 | 박과장, 한부장 |
| **`= ANY`** | 하나라도 같다 | **`IN`과 같다** |
| **`<> ALL`** | 모두와 다르다 | **`NOT IN`과 같다** |
| **`EXISTS`** | 서브쿼리가 행을 하나라도 돌려준다 | 값은 보지 않고 행의 유무만 본다 |

```sql
SELECT name FROM department d
WHERE EXISTS (SELECT 1 FROM employee e WHERE e.dept_id = d.id);
```

```
개발, 영업   (인사는 직원이 없어 탈락)
```

OR·AND로 읽으면 **빈 집합**도 설명된다. 항이 하나도 없는 OR는 거짓이고, 항이 하나도 없는 AND는 참이다. 그래서 서브쿼리 결과가 비어 있으면 `ANY`는 FALSE, `ALL`은 TRUE다.

<br>

### 6. NULL과 빈 집합의 함정

SQL 비교는 TRUE, FALSE 외에 **UNKNOWN**을 낸다. NULL과의 비교는 항상 UNKNOWN이고, WHERE는 TRUE인 행만 남긴다.

**NOT IN과 NULL**

`NOT IN`은 `<> ALL`이라 모든 비교를 AND로 묶는다. 값 중 하나가 NULL이면 AND 결과는 TRUE가 될 수 없다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/database/unit08/not-in-null.png" width="100%">

```sql
-- 직원이 없는 부서를 찾으려는 쿼리. employee.dept_id에 NULL(한부장)이 있어 0행
SELECT name FROM department WHERE id NOT IN (SELECT dept_id FROM employee);

-- NOT EXISTS는 NULL과의 비교가 끼지 않아 인사가 나온다
SELECT name FROM department d
WHERE NOT EXISTS (SELECT 1 FROM employee e WHERE e.dept_id = d.id);
```

> ⚠️ 서브쿼리 컬럼이 NULL을 가질 수 있으면 `NOT IN` 대신 `NOT EXISTS`를 쓴다. `IN`은 NULL이 섞여도 일치하는 값이 있으면 TRUE라 문제가 드러나지 않고, `NOT IN`만 오류 없이 0행이 되어 발견하기 어렵다.

**`> ALL`과 `> (SELECT MAX(...))`**

둘은 값이 있을 때는 같지만 예외 상황에서 갈린다. MySQL 매뉴얼도 서브쿼리를 쓸 때 NULL과 빈 테이블을 항상 따져 보라고 한다.

| **상황** | **`> ALL (...)`** | **`> (SELECT MAX(...))`** |
| --- | --- | --- |
| **서브쿼리가 빈 집합** | TRUE, 모든 행 통과 | MAX가 NULL → UNKNOWN, 0행 |
| **값에 NULL 포함** | 남은 비교가 모두 TRUE여도 UNKNOWN이라 탈락 | MAX가 NULL을 무시하고 계산, 통과 가능 |

서브쿼리 조건이 `dept_id = 99`(없는 부서)라면 `> ALL`은 6행 전부, MAX 버전은 0행이다. "모든 값보다 크다"를 그대로 표현하려면 `ALL`, 빈 결과나 NULL에서 결과가 직관적이어야 하면 MAX가 예측하기 쉽다.

<br>

### 7. 상관 서브쿼리와 비상관 서브쿼리

- **비상관**: 바깥 쿼리를 참조하지 않는다. 혼자서도 실행되는 쿼리다
- **상관**(correlated): 바깥 쿼리의 컬럼을 참조한다. 바깥 행 값이 달라지면 안쪽 결과도 달라진다

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/database/unit08/correlated-vs-uncorrelated.png" width="100%">

앞의 `EXISTS` 예시(`e.dept_id = d.id`)가 상관 서브쿼리다. "서브쿼리 실행 → 메인쿼리 실행"이라는 순서는 비상관 서브쿼리에만 맞다. 비상관은 바깥 행과 무관하게 값이 정해지므로 먼저 한 번 계산해 둘 수 있다. 상관 서브쿼리는 바깥 행의 값이 있어야 계산되므로 서브쿼리가 먼저 실행될 수 없고, 개념상 바깥 행마다 안쪽이 실행된다.

위 그림은 **논리적 순서**일 뿐이다. MySQL 매뉴얼에 따르면 옵티마이저는 WHERE·ON 최상위의 `IN`, `= ANY`, `EXISTS` 서브쿼리가 일정 조건을 만족하면 **세미조인**으로 바꿔 JOIN처럼 실행할 수 있다. 이 조건을 벗어나면 세미조인 변환은 일어나지 않으므로, 실제 실행 방식은 쿼리 모양마다 달라 EXPLAIN으로 확인한다(unit18 참고).

**예: 자기 부서 평균보다 급여가 높은 직원**

```sql
-- ① 상관 서브쿼리
SELECT name FROM employee e
WHERE salary > (SELECT AVG(salary) FROM employee x WHERE x.dept_id = e.dept_id);

-- ② 부서별 평균을 인라인 뷰로 만들어 JOIN
SELECT e.name FROM employee e
JOIN (SELECT dept_id, AVG(salary) AS avg_sal FROM employee GROUP BY dept_id) t
  ON e.dept_id = t.dept_id
WHERE e.salary > t.avg_sal;

-- ③ 윈도우 함수 (WHERE에 직접 못 쓰므로 한 번 감싼다)
SELECT name FROM (
  SELECT name, salary, AVG(salary) OVER (PARTITION BY dept_id) AS avg_sal FROM employee
) t
WHERE salary > avg_sal;
```

```
부서 10 평균 350 → 정대리(400)    부서 20 평균 333.3 → 박과장(500)    세 쿼리 모두 정대리, 박과장
```

| **방식** | **평균을 구하는 시점** | **특징** |
| --- | --- | --- |
| **상관 서브쿼리** | 개념상 바깥 행마다 | 가장 직관적이다 |
| **GROUP BY + JOIN** | 부서별로 먼저 집계해 두고 결합 | 집계 결과를 재사용한다 |
| **윈도우 함수** | 모든 행에 평균 컬럼을 붙임 | 행이 줄지 않아 다른 컬럼과 같이 쓰기 좋다 |

한부장은 dept_id가 NULL이라 `=` 비교가 UNKNOWN이 되어 세 방식 모두 제외된다.

<br>

### 8. 인라인 뷰 (FROM 절)

FROM 절의 서브쿼리는 결과가 하나의 임시 테이블처럼 쓰이며, 바깥은 `별칭.컬럼`으로 그 컬럼을 가리킨다. MySQL 매뉴얼은 FROM 절의 모든 테이블에 이름이 있어야 하므로 별칭이 **필수**라고 한다. 빠뜨리면 오류가 난다.

```sql
SELECT t.name, t.salary
FROM (SELECT * FROM employee WHERE office_worker = '사원') AS t;
```

```
김사원 300, 최사원 300
```

| **구분** | **수명** | **재사용** |
| --- | --- | --- |
| **인라인 뷰** | 그 쿼리 안에서만 | 불가, 필요하면 다시 씀 |
| **CTE** (`WITH`) | 그 문장 안에서만 | 이름이 있어 한 문장에서 여러 번 참조 |
| **뷰** (unit11 참고) | DB에 저장된 객체 | 어떤 쿼리에서나 |

<br>

### 9. 스칼라 서브쿼리 (SELECT 절)

SELECT 목록의 한 칸에는 값 하나만 들어간다. 그래서 반환 행이 **0행이면 NULL**, **2행 이상이면 오류 1242**다.

```sql
SELECT name, salary, (SELECT ROUND(AVG(salary), -1) FROM employee) AS 평균급여
FROM employee
WHERE name = '정대리';
```

```
정대리  400  400     (전체 평균 2400 / 6 = 400)
```

위 예시는 비상관이라 값이 같다. 하지만 상관 스칼라 서브쿼리는 개념상 **결과 행마다** 안쪽을 계산하므로 행이 많을수록 비용이 커진다. 이럴 때는 7절처럼 GROUP BY + JOIN으로 바꿔 집계를 한 번만 하게 한다.

<br>

### 10. DML과 서브쿼리

서브쿼리는 INSERT, UPDATE, DELETE의 **바깥 문장 안**에도 들어간다.

```sql
-- 영업 부서 직원 백업 (INSERT ... SELECT)
INSERT INTO employee_backup SELECT * FROM employee WHERE dept_id = 20;

-- 영업 부서 급여 인상: 서브쿼리가 여러 행을 줄 수 있으니 = 대신 IN
UPDATE employee SET salary = salary + 10
WHERE dept_id IN (SELECT id FROM department WHERE name = '영업');

-- 개발 부서 직원 삭제
DELETE FROM employee
WHERE dept_id IN (SELECT id FROM department WHERE name = '개발');
```

> ⚠️ `UPDATE`·`DELETE`에서 **같은 테이블**을 서브쿼리로 읽으면 MySQL은 일반적으로 오류 1093(You can't specify target table ... for update in FROM clause)으로 막는다.
