## 집계 함수와 GROUP BY·HAVING

"부서별 평균 급여"를 알고 싶을 때, 전체 행을 가져와 애플리케이션에서 부서마다 더하고 나누면 필요 없는 행까지 모두 네트워크로 옮겨야 한다. 여러 행을 하나의 값으로 요약하는 **집계 함수(Aggregate Function)**, 행을 그룹으로 묶는 **GROUP BY**, 그룹에 조건을 거는 **HAVING**은 이 계산을 DB 안에서 끝내게 해 준다. SELECT 문의 기본 문법은 unit07(DML)을 참고할 것.

<br>

<a id="aggregate-functions"></a>

### 1. 집계 함수 5종

집계 함수는 **여러 행의 값을 입력받아 단 하나의 값을 반환**한다.

| **함수**  | **기능 (적용 타입)**       | **NULL 처리**          |
| --------- | -------------------------- | ---------------------- |
| **COUNT** | 행의 개수 (모든 타입)      | COUNT(\*)만 NULL 포함  |
| **SUM**   | 합계 (숫자)                | **NULL 제외**          |
| **AVG**   | 평균 (숫자)                | **NULL 제외**          |
| **MAX**   | 최댓값 (숫자, 문자, 날짜)  | **NULL 제외**          |
| **MIN**   | 최솟값 (숫자, 문자, 날짜)  | **NULL 제외**          |

NULL은 "값을 모른다"는 뜻이다. 모르는 값을 0으로 취급해 합이나 평균에 넣으면 결과가 왜곡되므로, 집계 함수는 알려진 값만 계산 대상으로 삼는다. 반대로 COUNT(\*)는 값이 아니라 행을 세므로 NULL이 있어도 센다.

입력 행이 없거나 컬럼 값이 전부 NULL이면 SUM·AVG·MAX·MIN은 NULL을, COUNT(컬럼)은 0을 반환한다. COUNT(\*)는 전부 NULL이어도 행 수를 그대로 반환하고, 입력 행이 없을 때만 0이다(MySQL 문서 기준).

<br>

<a id="count-variants"></a>

### 2. COUNT(*) vs COUNT(컬럼)

- **COUNT(\*)**: NULL 여부와 무관하게 **행 자체의 개수**를 셈
- **COUNT(컬럼)**: 해당 컬럼 값이 **NULL이 아닌 행**만 셈
- **COUNT(DISTINCT 컬럼)**: NULL을 제외하고 **중복을 제거한 값의 개수**를 셈

```sql
-- employees: 전체 5행, bonus 컬럼에 NULL 2개, 중복 값 1쌍 존재
SELECT COUNT(*)              FROM employees;  -- 5
SELECT COUNT(bonus)          FROM employees;  -- 3 (NULL 제외)
SELECT COUNT(DISTINCT bonus) FROM employees;  -- 2 (NULL·중복 제외)
```

`AVG(bonus)`는 "합계 ÷ 전체 행 수"가 아니라 "합계 ÷ NULL이 아닌 행 수"다. NULL을 0으로 간주해 전체 평균을 구하려면 `AVG(COALESCE(bonus, 0))`를 기본으로 쓴다.

> ⚠️ **정수 나눗셈**: `SUM(bonus) / COUNT(*)`도 전체 평균을 구하는 식이지만, PostgreSQL처럼 정수끼리 나누면 소수부를 버리는 DB에서는 평균과 달라진다. `SUM(bonus) * 1.0 / COUNT(*)`처럼 쓴다. SQL Server는 `AVG`도 정수 컬럼이면 정수를 돌려주므로 `AVG(COALESCE(bonus, 0) * 1.0)`로 쓴다.

<br>

<a id="group-by"></a>

### 3. GROUP BY의 동작 원리

GROUP BY 없이 집계 함수를 쓰면 **전체 행이 한 그룹**이 된다. 2절의 쿼리가 한 행만 돌려주는 이유다. HAVING만 단독으로 써도 전체를 한 그룹으로 보고 그 그룹을 남기거나 버린다. 반면 GROUP BY는 지정한 컬럼의 **값이 같은 행끼리 그룹으로 분할**한 뒤, 각 그룹마다 집계 함수를 적용해 **그룹당 한 행**을 반환한다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/database/unit16/group-split.png" alt="employees 4행을 dept_id가 같은 두 그룹으로 나눈 뒤 그룹마다 AVG를 적용해 한 행씩 만드는 과정" width="100%">

```sql
SELECT dept_id, AVG(salary) AS avg_sal, COUNT(*) AS cnt
FROM   employees
GROUP  BY dept_id;
```

| **dept_id** | **avg_sal** | **cnt** |
| ----------- | ----------- | ------- |
| **10**      | 4000        | 2       |
| **20**      | 4500        | 2       |

그룹 컬럼이 NULL인 행은 빠지지 않는다. **NULL끼리 한 그룹**으로 묶인다.

<br>

<a id="group-by-multiple-columns"></a>

### 3-1. 여러 컬럼으로 묶기

GROUP BY에 컬럼을 여러 개 쓰면 **모든 컬럼의 값이 동시에 같은 행끼리** 한 그룹이 된다. 컬럼 값의 **조합**이 그룹의 키다. 아래 데이터에서 `GROUP BY dept_id, job_title`은 (10, 개발), (10, 기획), (20, 개발)의 3그룹을 만든다.

| **dept_id** | **job_title** | **salary** |
| ----------- | ------------- | ---------- |
| 10          | 개발          | 3000       |
| 10          | 기획          | 5000       |
| 20          | 개발          | 4000       |
| 20          | 개발          | 5000       |

```sql
SELECT dept_id, job_title, AVG(salary) AS avg_sal, COUNT(*) AS cnt
FROM   employees
GROUP  BY dept_id, job_title;
-- (10, 개발, 3000, 1)  (10, 기획, 5000, 1)  (20, 개발, 4500, 2)
```

**컬럼 순서는 그룹 구성에 영향이 없다.** `GROUP BY dept_id, job_title`과 `GROUP BY job_title, dept_id`는 같은 3그룹을 만들고 집계값도 같다. 달라질 수 있는 것은 출력 행의 순서뿐인데, GROUP BY는 정렬을 보장하지 않으므로 순서가 필요하면 `ORDER BY`를 쓴다.

ROLLUP은 컬럼 순서대로 소계를 만들므로 순서가 결과를 바꾼다(5절). 인덱스는 컬럼의 왼쪽부터 맞을 때 가장 효율적으로 쓰인다(6절, unit14 참고). 다만 GROUP BY에 쓴 순서가 여기에 영향을 주는지는 DB마다 다르며, PostgreSQL 플래너는 GROUP BY 키 순서를 인덱스에 맞춰 바꿀 수 있다.

<br>

<a id="group-by-select-rule"></a>

### 3-2. GROUP BY 사용 시 SELECT 절 제약

그룹당 한 행만 출력되므로 SELECT 절에는 **그룹마다 값이 하나로 정해지는 식**만 올 수 있다. 그룹화되지 않은 컬럼은 그룹 안에 여러 값이 있어 어떤 값을 보여줄지 정할 수 없다. 아래 표의 함수 종속은 PostgreSQL과 MySQL 모두 기본 키에 대해 인식하며, MySQL은 유니크 NOT NULL 컬럼으로 묶은 경우도 인정한다.

| **올 수 있는 것** | **값이 하나인 이유** |
| --- | --- |
| **GROUP BY 컬럼** | 그룹의 키 |
| **집계 함수** | 그룹을 값 하나로 요약 |
| **기본 키로 묶었을 때의 다른 컬럼** | 키에 **함수적으로 종속** |
| **WHERE로 한 값에 고정한 컬럼** (MySQL) | 남은 행의 값이 모두 같음 |

> ⚠️ **비집계 컬럼 주의**: `GROUP BY dept_id` 상태에서 `SELECT name`은 표준 SQL에서 오류다. MySQL도 `ONLY_FULL_GROUP_BY` 모드가 **5.7.5부터 기본 활성**이라 오류를 낸다.

이 모드를 끄면 MySQL은 그룹에서 **임의의 값**을 골라 반환한다. `ORDER BY`로도 어떤 값이 뽑힐지 바꿀 수 없어 버그의 원인이 된다. 어떤 값이든 상관없다면 `ANY_VALUE(name)`으로 의도를 드러낸다.

<br>

<a id="where-vs-having"></a>

### 4. HAVING vs WHERE

둘 다 "조건 필터"지만 **적용 대상과 실행 시점**이 다르다. 실행 순서는 `FROM → WHERE → GROUP BY → HAVING → SELECT`이다(unit15 참고).

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/database/unit16/where-having-flow.png" alt="employees 1,000행을 WHERE로 400행으로 줄이고 GROUP BY로 12개 그룹을 만든 뒤 HAVING으로 5개 그룹을 남기는 흐름" width="100%">

| **항목**           | **WHERE**             | **HAVING**                |
| ------------------ | --------------------- | ------------------------- |
| **필터링 대상**    | 개별 **행**           | **그룹**                  |
| **실행 시점**      | **GROUP BY 이전**     | **GROUP BY 이후**         |
| **집계 함수 사용** | 불가능                | **가능**                  |

집계값은 그룹이 만들어진 뒤에야 정해지므로, 그 전에 실행되는 WHERE는 집계 함수를 쓸 수 없다. 그림에서 보듯 HAVING은 집계가 끝난 그룹을 받는다.

```sql
SELECT dept_id, AVG(salary) AS avg_sal
FROM   employees
WHERE  hire_date >= '2024-01-01'   -- 행 필터: 그룹화 전에 적용
GROUP  BY dept_id
HAVING AVG(salary) >= 4000;        -- 그룹 필터: 집계 후에 적용
```

> 💡 HAVING으로도 걸 수 있는 일반 조건(예: `dept_id = 10`)은 WHERE에 두는 것이 좋다. WHERE가 먼저 실행되어 그룹화 대상 행 수를 줄이므로 성능상 유리하다.

<br>

<a id="having-multiple-conditions"></a>

### 4-1. HAVING에서 여러 집계 조건 쓰기

HAVING은 WHERE처럼 `AND`·`OR`로 조건을 조합하며, 조건마다 다른 집계 함수를 써도 된다. "주문 5건 이상이면서 총액 100만원 이상인 고객":

```sql
SELECT customer_id, COUNT(*) AS cnt, SUM(amount) AS total
FROM   orders
GROUP  BY customer_id
HAVING COUNT(*) >= 5 AND SUM(amount) >= 1000000;
```

<br>

<a id="having-alias"></a>

### 4-2. SELECT 별칭을 HAVING에서 쓸 수 있을까

논리적 실행 순서에서 SELECT가 HAVING보다 **뒤**라서, HAVING 시점에는 별칭이 아직 없다. 그래서 표준 SQL은 허용하지 않는다.

| **DB**                     | **HAVING에서 별칭** |
| -------------------------- | ------------------- |
| **MySQL**                  | 허용 (표준의 확장)  |
| **Oracle 최신 버전**       | 허용                |
| **PostgreSQL, SQL Server** | 불가, 식을 다시 씀  |

MySQL의 `HAVING cnt >= 5`는 PostgreSQL·SQL Server 등으로 옮기면 오류가 난다. 이식성이 중요하면 `HAVING COUNT(*) >= 5`처럼 식을 그대로 쓴다.

<br>

<a id="having-vs-subquery"></a>

### 4-3. HAVING vs 서브쿼리·CTE로 감싸기

집계값에 거는 단순 조건은 HAVING이 가장 짧다. 집계 결과를 한 번 더 가공해야 하면 집계 쿼리를 서브쿼리나 CTE로 감싸고 바깥에서 WHERE로 거른다. **윈도 함수**(행을 합치지 않고 행마다 집계·순위를 붙이는 함수)가 대표적이다. HAVING 이후에 계산되므로 HAVING에서 쓸 수 없다.

```sql
-- 급여 합계 순위가 3위 안인 부서
SELECT dept_id, total
FROM  (SELECT dept_id, SUM(salary) AS total,
              RANK() OVER (ORDER BY SUM(salary) DESC) AS rnk
       FROM   employees
       GROUP  BY dept_id) AS ranked
WHERE  rnk <= 3;
```

<br>

<a id="rollup-cube"></a>

### 5. ROLLUP과 CUBE

GROUP BY의 확장 기능으로, 그룹별 집계에 **소계·총계 행을 추가**로 생성한다. 소계·총계가 필요한 보고서성 집계에 사용한다.

| **구문**              | **만드는 그룹 조합 (A, B 기준)** |
| --------------------- | -------------------------------- |
| **ROLLUP(A, B)**      | (A, B), (A), ()                  |
| **CUBE(A, B)**        | (A, B), (A), (B), ()             |
| **GROUPING SETS**     | 원하는 조합만 직접 지정          |

ROLLUP은 컬럼 목록의 **접두사**(앞쪽부터 이어진 부분)만 만들므로 `ROLLUP(A, B)`와 `ROLLUP(B, A)`는 결과가 다르다. CUBE는 가능한 모든 부분집합(B별 소계 포함)을 만든다. `()`는 전체 총계다.

```sql
-- 부서별·직급별 급여 합계 + 부서별 소계 + 총계
SELECT dept_id, job_title, SUM(salary)
FROM   employees
GROUP  BY ROLLUP(dept_id, job_title);
```

소계·총계 행에서 그룹화되지 않은 컬럼은 **NULL**로 표시된다. 원래 데이터의 NULL도 한 그룹이 되므로(3절), 둘을 구분하려면 `GROUPING(컬럼)`을 쓴다(소계용 NULL이면 1).

> 💡 **MySQL 문법**: MySQL은 `GROUP BY dept_id, job_title WITH ROLLUP`이 기본 형태다(8.4 문서에는 `ROLLUP(...)` 대체 문법도 있다). CUBE는 MySQL 8.4 문서에 없다.

같은 결과를 집계 수준마다 SELECT를 따로 쓰고 UNION ALL로 합쳐 얻을 수도 있지만, 표준 소계 조합이면 한 번의 GROUP BY로 끝나는 ROLLUP이 더 간결하고 유지보수하기 쉽다.

<br>

<a id="slow-aggregation"></a>

### 6. 대용량 집계가 느릴 때

**DB 공통: 정렬 또는 해시.** 그룹 키로 정렬해 같은 그룹을 붙여 집계하거나, 해시 테이블에 그룹별 값을 누적해 집계한다. 어느 쪽을 쓸지는 옵티마이저가 고른다.

**MySQL: 인덱스를 쓸 수 있는지에 따라 갈린다.**

| **처리 방식** | **조건과 동작** |
| --- | --- |
| **Loose Index Scan** | 집계 함수가 없거나 MIN·MAX만 쓸 때 가능. 그룹마다 일부 키만 읽음 |
| **Tight Index Scan** | 위 조건은 안 맞지만 인덱스 순서를 쓸 수 있을 때. 범위 전체를 읽음 |
| **임시 테이블** | 인덱스를 못 쓸 때. 그룹을 모아 집계 |

인덱스가 GROUP BY 컬럼 순서로 정렬돼 있고 **왼쪽부터** 이어지면 임시 테이블과 정렬을 생략할 수 있다. GROUP BY 컬럼만으로 이어지지 않아도, 빠진 앞·중간 컬럼이 WHERE에서 상수 등치 조건이면 된다 (unit14 참고).

느린 집계는 `EXPLAIN`으로 임시 테이블·정렬 여부와 인덱스 사용을 먼저 확인한다 (unit18 참고). 그다음 WHERE로 그룹화 전에 행을 줄이고, WHERE 등치 컬럼과 GROUP BY 컬럼을 이어 인덱스를 설계한다 (unit14 참고).
