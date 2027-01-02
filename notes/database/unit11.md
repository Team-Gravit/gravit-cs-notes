## 뷰(View)

**뷰**는 하나 이상의 테이블에서 유도된 **가상 테이블**이다. 이름을 붙여 **SELECT 문만 저장**해 두고 조회할 때마다 실행하며, 일반 뷰는 데이터를 따로 저장하지 않는다. 테이블처럼 쓰므로 다른 뷰나 쿼리에서도 참조할 수 있다. 이 노트의 예시는 MySQL 8.0 기준이고, 다른 DBMS와 다른 부분은 따로 표시한다.

<br>

<a id="why-views"></a>

### 1. 뷰가 필요한 이유

뷰가 없으면 두 가지 문제가 생긴다.

| **문제** | **뷰가 푸는 방법** |
| --- | --- |
| 같은 JOIN·GROUP BY 쿼리를 여러 곳에 복사해 쓴다. 조건이 바뀌면 전부 고쳐야 한다 | 쿼리를 뷰 하나로 두고 이름으로 조회한다 |
| 테이블을 그대로 열어 주면 `salary` 같은 민감 컬럼까지 노출된다 | 보여 줄 컬럼만 담은 뷰에만 조회 권한을 준다. 사용자별로 다른 뷰를 제공할 수 있다 |

뷰 권한만으로 조회가 되는지는 **누구의 권한으로 기반 테이블을 읽는지**에 달려 있다. MySQL의 기본값 `SQL SECURITY DEFINER`에서는 조회자에게 뷰의 `SELECT` 권한만 있으면 되고, 기반 테이블은 정의자(DEFINER)의 권한으로 읽는다. `SQL SECURITY INVOKER`로 만든 뷰는 조회자에게 기반 테이블 권한도 필요하다. PostgreSQL도 기본은 뷰 소유자의 권한이고, `security_invoker`를 켜면 조회자의 권한을 본다.

```sql
-- 급여를 뺀 직원 뷰
CREATE VIEW employee_public AS
SELECT id, name, department, position
FROM employees;

-- 반복되던 집계 쿼리를 뷰로 저장
CREATE VIEW monthly_sales AS
SELECT DATE_FORMAT(order_date, '%Y-%m') AS month,
       SUM(total_price) AS total_sales
FROM orders
GROUP BY DATE_FORMAT(order_date, '%Y-%m');

SELECT * FROM monthly_sales WHERE month = '2024-01';
```

뷰는 물리적 테이블 구조와 독립적인 논리적 구조를 제공하므로, 테이블 모양과 상관없이 비즈니스 로직에 맞는 데이터 표현(예: 월별 매출, 공개용 직원 목록)을 만들 수 있다.

> 💡 뷰는 기반 테이블과 애플리케이션 사이에 **이름과 컬럼 목록이라는 약속**을 둔다. 이 약속이 유지되는 한 테이블 구조가 바뀌어도 뷰 정의만 고치면 되고 쿼리는 그대로 쓴다. 약속 자체가 바뀌면(뷰의 컬럼 삭제 등) 애플리케이션도 영향받는다(§6 참고).

<br>

<a id="create-alter-drop"></a>

### 2. 뷰 생성·수정·삭제

```sql
CREATE VIEW active_customers AS
SELECT id, name, email
FROM customers
WHERE status = 'active';

-- 정의 교체 (없으면 새로 생성)
CREATE OR REPLACE VIEW active_customers AS
SELECT id, name, email, phone
FROM customers
WHERE status = 'active';

DROP VIEW active_customers;

-- 뷰가 존재하는 경우에만 삭제 (없으면 오류 없이 NOTE를 남긴다)
DROP VIEW IF EXISTS active_customers;
```

- `CREATE OR REPLACE VIEW`는 MySQL과 PostgreSQL에서 쓸 수 있다. 기존 뷰를 교체하려면 MySQL은 뷰에 대한 `DROP` 권한도 필요하고, PostgreSQL은 뷰의 소유자여야 한다
- 이미 있는 뷰만 고치는 `ALTER VIEW`도 있다. MySQL의 문법은 `CREATE VIEW`와 비슷하다

<br>

<a id="view-execution"></a>

### 3. 뷰 조회는 어떻게 실행되나

뷰를 조회하면 저장된 SELECT가 **그때 실행**된다. 그래서 결과는 항상 기반 테이블의 최신 상태다. 옵티마이저는 이 SELECT를 병합 또는 구체화 방식으로 처리한다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/database/unit11/view-merge-vs-temptable.png" alt="병합은 뷰 정의를 바깥 쿼리에 합쳐 기반 테이블을 한 번에 조회하고, 구체화는 뷰를 먼저 실행해 만든 임시 테이블을 바깥 쿼리가 읽는다" width="100%">

| **ALGORITHM 값** | **방식** | **처리** |
| --- | --- | --- |
| `MERGE` | **병합** | 뷰 정의를 바깥 쿼리와 합쳐 SQL 하나로 만든다 |
| `TEMPTABLE` | **구체화** | 뷰를 먼저 실행해 임시 테이블에 담고, 바깥 쿼리가 그것을 읽는다 |
| `UNDEFINED` (기본) | **자동 선택** | 가능하면 병합을 택한다 |

**병합 예시**: 그림의 ①이다. 뷰 정의와 바깥 쿼리의 조건이 `AND`로 합쳐진다.

```sql
SELECT name FROM active_customers WHERE id = 2;
-- 실제 실행되는 쿼리
SELECT name FROM customers WHERE status = 'active' AND id = 2;
```

병합되면 같은 SQL을 직접 쓴 것과 비슷한 비용이 들고, 기반 테이블의 인덱스를 그대로 쓴다.

**구체화가 되는 경우**: 정의 안에서 먼저 계산이 끝나야 하는 구문이 있으면 병합할 수 없다. MySQL에서 이 목록은 파생 테이블·CTE의 병합을 막는 목록과 대체로 같다.

| **병합을 막는 구문** | **이유** |
| --- | --- |
| 집계·윈도우 함수, `GROUP BY`, `HAVING`, `DISTINCT` | 정의 안에서 행을 묶어 계산해야 결과가 정해진다 |
| `LIMIT`, `UNION` | 정의 안에서 행 범위·합집합이 먼저 정해져야 한다 |
| SELECT 절 서브쿼리 | 정의를 먼저 실행해야 값이 정해진다 |

- `ALGORITHM = TEMPTABLE`을 직접 지정해도 구체화된다. ALGORITHM 절이 없으면 `derived_merge` 플래그(기본 켜짐)에 따라 병합 여부가 정해진다

구체화된다고 항상 전체를 계산한 뒤 거르는 것은 아니다. MySQL 8.0.22부터는 가능하면 바깥 조건을 뷰 정의 안으로 밀어 넣는다(**파생 조건 푸시다운**). `GROUP BY` 컬럼의 조건은 집계 전 `WHERE`로, 집계 값의 조건은 `HAVING`으로 들어가며, 정의에 `LIMIT`이 있으면 밀어 넣지 못한다.

> ⚠️ 뷰를 쓴다고 쿼리가 빨라지지 않는다. 구체화되면 임시 테이블을 만드는 비용이 더해진다.

<br>

<a id="slow-view-query"></a>

### 4. 뷰 쿼리가 느릴 때

**뷰 이름만 보지 말고 실제로 어떻게 실행되는지 본다.** 순서는 다음과 같다.

1. 뷰를 조회하는 원래 쿼리에 `EXPLAIN`을 걸고(읽는 법은 unit18 참고), 이어서 `SHOW WARNINGS`로 옵티마이저가 다시 쓴 SQL을 본다. `EXPLAIN` 결과에 `<derived2>` 같은 파생 테이블 행이 있으면 구체화된 것이다
2. 구체화됐다면 정의에 §3의 병합 방해 구문이 있는지 확인한다
3. 바깥 `WHERE`가 기반 테이블의 인덱스 컬럼을 쓰는지 확인한다
4. 뷰 위에 뷰를 겹겹이 쌓았다면 한 단계로 줄인다

**뷰에 인덱스를 만들 수 있나?** 일반 뷰는 저장된 행이 없어서 뷰 자체에 인덱스를 둘 수 없다. 병합되면 기반 테이블 인덱스를 쓰고, 구체화되면 임시 테이블이므로 옵티마이저가 필요할 때 실행 중에 인덱스를 붙이기도 한다(MySQL 파생 테이블).

뷰 결과를 실제로 저장해 두는 **구체화 뷰**는 이야기가 다르다.

| **DBMS** | **구체화 뷰** | **특징** |
| --- | --- | --- |
| **PostgreSQL** | `CREATE MATERIALIZED VIEW` | 생성 시점의 결과를 저장한다. `REFRESH MATERIALIZED VIEW`로 갱신하기 전까지는 옛 데이터다 |
| **SQL Server** | 인덱스드 뷰 | 뷰에 고유 클러스터 인덱스를 만들면 결과가 저장되고 기반 테이블 변경 때마다 갱신된다 |

> ⚠️ 구체화 뷰는 조회가 빠른 대신 최신성(PostgreSQL)이나 쓰기 비용(SQL Server)을 내준다.

<br>

<a id="updatable-view"></a>

### 5. 뷰를 통한 수정

뷰의 한 행이 **기반 테이블의 어느 행인지 하나로 정해져야** 수정할 수 있다. 아래 조건에 해당하면 수정할 수 없다.

| **수정 불가 조건** | **왜 안 되나** |
| --- | --- |
| 집계·윈도우 함수, `GROUP BY`, `HAVING`, `DISTINCT` | 뷰의 한 행이 여러 기반 행을 요약한 값이라, `order_count = 5`를 고쳐도 어느 주문 5건을 바꿀지 정할 수 없다 |
| `UNION` | 뷰의 행이 어느 기반 테이블의 행인지 하나로 정해지지 않는다 |
| `ALGORITHM = TEMPTABLE` | 임시 테이블에 복사된 값을 고쳐도 기반 테이블에 반영되지 않는다 |
| 상수만 참조 | 고칠 기반 테이블이 없다 |

- 이 구문이 없는 **단순 뷰**(보통 단일 테이블 기반)는 보통 `INSERT`·`UPDATE`·`DELETE`가 가능하다(SELECT 절 서브쿼리 등 다른 제약도 있다). 반대로 위 구문이 들어간 복잡한 뷰는 세 가지 모두 불가능하다
- `INSERT`까지 하려면 추가 조건이 있다: 기본값이 없는 컬럼이 모두 뷰에 있어야 하고, 뷰 컬럼은 `col1 + 3`이나 `UPPER(col2)` 같은 식이 아니라 단순 컬럼 참조여야 한다
- MySQL은 병합 가능한 `INNER JOIN` 뷰도 한 번에 한 테이블의 컬럼만 바꾸면 `UPDATE`를 허용하고, `INSERT`는 한 테이블에만 넣을 때 허용한다. `DELETE`는 조인 뷰에서 안 된다. 즉 "단일 테이블"은 흔한 경우일 뿐 MySQL의 필수 조건이 아니다

```sql
-- GROUP BY 뷰: 한 행이 여러 orders 행의 요약이라 수정 불가
CREATE VIEW customer_stats AS
SELECT customer_id, COUNT(*) AS order_count
FROM orders
GROUP BY customer_id;

INSERT INTO customer_stats VALUES (101, 5);   -- 오류 발생
```

**WITH CHECK OPTION**은 수정 결과가 뷰의 `WHERE` 조건을 만족하는지 검사한다. 아래 테이블로 따라가 보자.

| **id** | **name** | **status** |
| --- | --- | --- |
| 1 | 김 | active |
| 2 | 이 | active |
| 3 | 박 | inactive |

```sql
CREATE VIEW active_customers AS
SELECT id, name, status FROM customers
WHERE status = 'active';   -- WITH CHECK OPTION이 없다

UPDATE active_customers SET status = 'inactive' WHERE id = 1;
-- 성공: customers의 1번 행이 inactive가 된다
SELECT * FROM active_customers;   -- 2번 행만 남는다
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/database/unit11/check-option.png" alt="status를 inactive로 바꾸는 UPDATE가 CHECK OPTION이 없으면 성공해 행이 뷰에서 사라지고, 있으면 거부되어 행이 active로 남는다" width="100%">

뷰 끝에 `WITH CHECK OPTION`을 붙이고 같은 `UPDATE`를 실행하면 `CHECK OPTION failed` 오류로 거부되고 1번 행은 `active`로 남는다. 뷰를 통해 넣은 행이 뷰에서 바로 보이지 않는 상황도 같은 방식으로 막는다.

다른 뷰를 기반으로 한 뷰에서는 검사 범위를 고른다. 키워드를 생략하면 `CASCADED`다(MySQL·PostgreSQL 공통).

| **키워드** | **이 뷰의 조건** | **아래 뷰의 조건** |
| --- | --- | --- |
| `LOCAL` | 검사 | 그 뷰에도 CHECK OPTION이 있을 때만 검사 |
| `CASCADED` | 검사 | CHECK OPTION이 없어도 모두 검사 |

<br>

<a id="base-table-changes"></a>

### 6. 기반 테이블이 바뀌면

뷰는 정의된 SELECT를 저장할 뿐이라서, MySQL에서는 기반 테이블 변경에 이렇게 반응한다.

| **기반 테이블 변경** | **뷰에 생기는 일** |
| --- | --- |
| 컬럼 추가 | 뷰에는 나타나지 않는다. 정의가 만들어질 때 컬럼 목록이 고정되기 때문이다 |
| 뷰가 쓰던 컬럼 삭제 | 정의는 그대로 남고, 뷰를 조회할 때 오류가 난다 |
| 테이블 삭제 | 뷰는 남아 있지만 사용하면 오류가 난다 |

MySQL에서 이런 오류는 변경하는 순간이 아니라 **뷰를 처음 쓰는 순간** 드러난다. `CHECK TABLE 뷰이름`으로 정의에 문제가 없는지 미리 점검할 수 있다. PostgreSQL은 뷰가 참조하는 테이블이나 컬럼의 삭제를 기본으로 거부하고, `CASCADE`를 붙이면 뷰까지 지운다.

`SELECT *`로 만든 뷰도 정의 시점의 컬럼 목록으로 고정되므로, 뷰는 컬럼을 명시해 만든다.

> 💡 뷰 정의를 바꿀 때는 기존 컬럼은 두고 컬럼을 추가하는 쪽이 기존 쿼리에 안전하다. PostgreSQL의 `CREATE OR REPLACE VIEW`는 기존 컬럼의 이름·순서·타입을 유지해야 하고 새 컬럼은 끝에만 붙일 수 있다. `WHERE` 조건이나 계산식은 바꿀 수 있다.

<br>

<a id="view-vs-alternatives"></a>

### 7. 뷰·인라인 뷰·CTE·테이블 비교

| **구분** | **저장** | **수명·재사용** |
| --- | --- | --- |
| **뷰** | SELECT만 저장 | DB에 남고 여러 쿼리가 공유한다. 권한도 따로 줄 수 있다 |
| **인라인 뷰·CTE** | 없음 | 한 쿼리 안에서만 쓴다 (unit08 참고) |
| **구체화 뷰** | 결과 저장 | 갱신 방식에 따라 옛 데이터일 수 있다 |
| **테이블** | 데이터 저장 | 직접 쓰고 인덱스를 건다 |

- 여러 쿼리가 같은 조회를 반복하거나 권한을 나눠야 하면 **뷰**
- 한 쿼리 안에서만 필요한 중간 결과는 **CTE·인라인 뷰**. 정의를 DB에 남기지 않아 변경 영향이 작다
- 무거운 집계를 자주 읽고 약간 옛 데이터를 허용하면 **구체화 뷰**나 별도 집계 테이블
- 분기와 여러 문장이 필요한 절차는 SELECT 하나로 표현하는 뷰의 범위를 벗어난다. 저장 프로시저 같은 다른 수단을 쓴다
