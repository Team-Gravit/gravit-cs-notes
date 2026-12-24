## 조인(JOIN)

**조인**은 두 개 이상의 테이블을 연결 조건으로 이어 한 결과로 조회하는 SQL 기법이다. 이 노트의 MySQL 동작은 8.0 기준이다.

<br>

### 1. 조인이 필요한 이유

주문 정보에 고객 이름·주소를 같이 저장하면 고객 한 명의 주소가 주문 수만큼 중복된다. 주소를 바꿀 때 일부 행만 고치면 값이 어긋난다(정규화는 unit12 참고). 그래서 고객과 주문을 따로 저장하고, 조회할 때 **키 값이 같은 행끼리** 조인해 합친다.

조인은 필요한 데이터만 선택적으로 결합할 수 있고, `ON`·`WHERE`에 조건을 달아 다양한 조건의 데이터 검색이 가능하다.

<br>

### 2. 조인 종류

A(id 1·2·3)와 B(id 1·3·4)를 `A.id = B.id`로 조인하면 남는 행이 종류마다 다르다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/database/unit09/join-types.png" width="100%">

| **종류** | **남기는 행** | **짝이 없으면** |
| --- | --- | --- |
| **INNER JOIN** | 양쪽에서 조건이 맞는 행 | 버린다 |
| **LEFT JOIN** | 왼쪽 전체 | 오른쪽 컬럼을 NULL로 채운다 |
| **RIGHT JOIN** | 오른쪽 전체 | 왼쪽 컬럼을 NULL로 채운다 |
| **FULL OUTER JOIN** | 양쪽 전체 | 없는 쪽을 NULL로 채운다 |
| **CROSS JOIN** | 모든 행의 조합(조건 없음) | 해당 없음 |

INNER JOIN 구문은 `FROM table_a A INNER JOIN table_b B ON A.key = B.key` 형태다. LEFT·RIGHT JOIN은 `INNER` 자리에 `LEFT`·`RIGHT`만 바꿔 쓴다.

```sql
SELECT A.name, B.value
FROM table_a A
INNER JOIN table_b B ON A.id = B.id;
```

table_a(1 A, 2 B, 3 C)와 table_b(1 100, 3 300)를 조인하면 INNER JOIN은 (A, 100), (C, 300) 두 행이다. LEFT JOIN은 여기에 B의 짝이 없는 (B, NULL)이 더해져 3행이 된다.

RIGHT·FULL OUTER JOIN도 같은 방식으로 짝 없는 행을 NULL로 채운다. 아래는 `id`로 조인한 결과다.

| **조인** | **입력** | **결과 (id, name, value)** |
| --- | --- | --- |
| **RIGHT JOIN** | A(1 A, 2 B), B(1 100, 3 300, 4 400) | (1, A, 100), (3, NULL, 300), (4, NULL, 400) |
| **FULL OUTER JOIN** | A(1 A, 2 B), B(1 100, 3 300) | (1, A, 100), (2, B, NULL), (3, NULL, 300) |

RIGHT JOIN 결과에서 id 3, 4는 A에 짝이 없어 name이 NULL이다. A의 id 2는 B에 짝이 없어 버려진다. FULL OUTER JOIN은 id 2(B, NULL)와 id 3(NULL, 300)을 모두 남긴다.

- MySQL 매뉴얼은 RIGHT JOIN이 LEFT JOIN과 대칭이라고 하며, 이식성을 위해 LEFT JOIN을 쓰길 권한다. 실제로 MySQL은 RIGHT JOIN을 LEFT JOIN으로 바꿔 처리한다
- **짝 없는 행 찾기**: `LEFT JOIN ... WHERE B.id IS NULL`은 B에 대응이 없는 A 행만 남긴다. 주문이 한 번도 없는 고객 조회가 대표적이다
- NULL로 채워진 컬럼은 `COALESCE(B.value, 0)`, `IFNULL()`로 기본값을 줄 수 있다

<br>

### 2-1. FULL OUTER JOIN의 MySQL 구현

MySQL 8.0의 JOIN 문법에는 `LEFT|RIGHT [OUTER] JOIN`만 있고 FULL OUTER JOIN은 없다. 그래서 MySQL에서는 LEFT JOIN과 RIGHT JOIN을 UNION으로 합쳐 FULL OUTER JOIN을 구현한다.

```sql
SELECT A.id, A.name, B.value FROM table_a A LEFT JOIN table_b B ON A.id = B.id
UNION
SELECT B.id, A.name, B.value FROM table_a A RIGHT JOIN table_b B ON A.id = B.id;
```

`UNION`은 기본이 `DISTINCT`라 중복 행을 제거한다. 양쪽에 모두 있는 행은 LEFT·RIGHT 결과에 한 번씩 나오므로 한 번으로 줄어 의도에 맞는다. 하지만 결과에 값이 모두 같은 서로 다른 행이 있으면 그 행들도 하나로 합쳐질 수 있다. 이를 피하려면 `UNION ALL`로 합치되 RIGHT 쪽에 `WHERE A.id IS NULL`을 붙여 A에 없는 행만 가져온다.

<br>

### 3. ON과 WHERE는 위치에 따라 결과가 다르다

흔한 오해는 "조건은 ON에 쓰든 WHERE에 쓰든 같다"이다. INNER JOIN에서는 같지만 **LEFT JOIN에서는 다르다**. ON은 어느 행을 짝지을지 정하고, WHERE는 만들어진 결과에서 행을 거른다. 고객 1(Kim)·2(Lee)·3(Park), 주문은 Kim 100·200, Park 300이다. Lee는 주문이 없다.

| **조건 위치** | **결과** | **Lee** |
| --- | --- | --- |
| `ON ... AND o.amount >= 200` | Kim 200, Lee NULL, Park 300 | 유지 |
| `WHERE o.amount >= 200` | Kim 200, Park 300 | 사라짐 |

WHERE는 NULL로 채워진 행에서 `NULL >= 200`이 참이 아니어서 Lee를 지운다. 옵티마이저는 이런 LEFT JOIN을 아예 INNER JOIN으로 바꾼다. 외부 조인의 **오른쪽 테이블 조건은 ON에** 써야 왼쪽 행이 남는다.

> ⚠️ 조인 키가 NULL인 행은 어느 쪽과도 매칭되지 않는다. `NULL = NULL`은 참이 아니라 NULL이기 때문이다. INNER JOIN에서는 그 행이 사라지고, LEFT JOIN에서는 짝 없는 행으로 남는다.

<br>

### 4. 1:N 조인과 행 증식

조인 결과의 행 수는 **조건에 맞는 쌍의 수**다. 1:N 관계에서는 1쪽 행이 N쪽 행마다 한 번씩 복제된다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/database/unit09/join-fanout.png" width="100%">

주문 금액 100인 주문에 상품이 2개면, `orders`와 `order_items`를 조인한 결과에서 금액 100이 두 번 나오고 `SUM(o.amount)`는 200이 된다. 회원과 주문을 조인해 회원별 주문 금액을 합산할 때 값이 크게 나오는 대표 원인은 **집계 대상이 아닌 1:N 테이블이 같이 조인된 것**이다.

**여러 1:N을 함께 조인하면 곱으로 늘어난다.** 주문 1건에 상품 3개, 결제 2건이면 `orders` → `order_items` → `payments`를 이어 붙였을 때 그 주문은 3 × 2 = 6행이 된다. 서로 관련 없는 두 자식이 곱해진다. 합계를 구하면 상품 쪽 값은 2배, 결제 쪽 값은 3배로 부풀려진다.

**해결: 조인 전에 자식 테이블을 키 단위로 먼저 집계한다.** 집계한 결과는 키당 1행이라 조인해도 행이 늘지 않는다(서브쿼리는 unit08, GROUP BY는 unit16 참고).

```sql
SELECT o.id, i.item_cnt, p.paid_sum
FROM orders o
LEFT JOIN (SELECT order_id, COUNT(*) AS item_cnt
           FROM order_items GROUP BY order_id) i ON i.order_id = o.id
LEFT JOIN (SELECT order_id, SUM(amount) AS paid_sum
           FROM payments GROUP BY order_id) p ON p.order_id = o.id;
```

<br>

### 4-1. DISTINCT로 덮으면 안 되는 이유

`DISTINCT` 또는 `GROUP BY`로 중복을 제거할 수 있지만, `SUM(DISTINCT o.amount)`나 `SELECT DISTINCT`로 덮으면 **복제된 행과 정상적인 같은 값을 구별하지 못한다.** 금액이 모두 100인 주문 두 건(#1, #2)이 있으면 `SUM(DISTINCT amount)`는 100이다. 실제 합은 200이다. `COUNT(DISTINCT o.id)`처럼 키를 세는 것은 맞더라도, 행이 불어났다는 사실을 가려서 같은 쿼리의 다른 집계가 틀려도 눈에 띄지 않는다.

조인 결과는 이렇게 검증한다.

| **검증** | **방법** |
| --- | --- |
| **행 수 비교** | 기준 테이블 `COUNT(*)`와 조인 후 `COUNT(*)`를 비교한다. 1:1·LEFT라면 같아야 한다 |
| **합계 대조** | 조인 없이 `SELECT SUM(amount) FROM orders`로 구한 값과 맞춘다 |
| **키 중복 확인** | `GROUP BY 키 HAVING COUNT(*) > 1`로 1이어야 할 쪽에 중복이 있는지 본다 |

<br>

### 5. CROSS JOIN

두 테이블의 모든 행을 짝지은 **카테시안 곱**을 만든다. 결과 행 수는 두 행 수의 곱이다. MySQL에서는 `JOIN`, `CROSS JOIN`, `INNER JOIN`이 문법상 같아서(표준 SQL은 다르다), **조건이 없으면 어느 쪽이든 카테시안 곱**이 나온다. 쉼표 조인(`FROM a, b`)도 조건이 없으면 같다.

예를 들어 table_a(1 A, 2 B)와 table_b(100, 200)를 CROSS JOIN하면 행 2개와 2개의 조합인 2 × 2 = 4행이 나온다.

| **id** | **name** | **value** |
| --- | --- | --- |
| 1 | A | 100 |
| 1 | A | 200 |
| 2 | B | 100 |
| 2 | B | 200 |

**의도치 않게 생기는 경우**

- `ON`을 빼먹은 JOIN, 쉼표 조인에서 `WHERE` 연결 조건을 빼먹은 경우
- 3개 이상 조인할 때 한 테이블을 다른 테이블과 연결하는 조건이 없는 경우
- `ON a.x = a.y`처럼 한 테이블 컬럼끼리만 비교해 두 테이블을 잇지 못한 경우

100만 건 테이블과 1만 건 테이블에서 조건이 빠지면 100만 × 1만 = **100억 행**이 만들어진다. 쿼리가 끝나지 않고 CPU·임시 공간·네트워크를 모두 점유한다. 실행 전에 `EXPLAIN`의 `rows` 추정치가 두 테이블 행 수의 곱처럼 커지는지 확인하고(unit18 참고), 조인 결과를 `COUNT(*)`로 먼저 세어 보며, 개발 DB의 작은 데이터로 돌려 본다.

**의도적으로 쓰는 경우: 빈 조합 채우기.** 날짜 × 상품의 모든 조합을 CROSS JOIN으로 만들고, 실제 판매 기록을 LEFT JOIN으로 붙인 뒤 NULL을 0으로 바꾼다. 팔리지 않은 날도 0으로 나온다.

```sql
SELECT d.day, p.name, COALESCE(SUM(s.qty), 0) AS qty
FROM calendar d
CROSS JOIN products p
LEFT JOIN sales s ON s.day = d.day AND s.product_id = p.id
GROUP BY d.day, p.name;
```

| **day** | **name** | **qty** |
| --- | --- | --- |
| 12-01 | 사과 | 3 |
| 12-01 | 배 | 0 |
| 12-02 | 사과 | 0 |
| 12-02 | 배 | 5 |

<br>

### 6. SELF JOIN

같은 테이블을 **별칭을 달리해 두 번** 조인하는 것이다. 한 테이블 안의 행끼리 관계를 맺을 때 쓴다. 직원과 상사처럼 `manager_id`가 같은 테이블의 `id`를 가리키는 구조가 대표적이다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/database/unit09/self-join.png" width="100%">

```sql
SELECT e.name AS employee, m.name AS manager
FROM employees e
LEFT JOIN employees m ON e.manager_id = m.id;
```

최상위 직원은 `manager_id`가 NULL이라 INNER JOIN이면 빠진다. LEFT JOIN이면 manager가 NULL인 행으로 남는다.

**깊이가 정해지지 않은 조직도의 한계.** SELF JOIN 한 번은 한 단계 위(직속 상사)만 본다. 상사의 상사까지 보려면 JOIN을 단계 수만큼 쓰고, 최상위까지의 경로는 깊이를 미리 알아야 쓸 수 있다. 조직이 한 단계 깊어지면 쿼리를 고쳐야 한다. 깊이를 모르는 계층은 재귀 CTE(`WITH RECURSIVE`)로 풀 수 있다.

**이전 행과 비교하는 SELF JOIN.** `ON b.id = a.id - 1`처럼 자기 자신을 조인해 바로 앞 행과 비교하는 방식은 id가 빈틈없이 이어진다는 가정이 필요하고, 같은 테이블을 두 번 읽는 조인이라 조인 키에 인덱스가 없으면 7절의 비용을 그대로 치른다. 이 용도에는 윈도우 함수 `LAG`가 조인 없이 이전 행 값을 읽어 주므로 더 적합하다.

<br>

### 7. 다중 조인과 성능

```sql
-- 사용자, 주문, 상품 정보 조회
SELECT u.user_id, u.name, o.order_id, o.order_date, p.product_name, p.price
FROM users u
LEFT JOIN orders o   ON u.user_id = o.user_id
LEFT JOIN products p ON o.product_id = p.product_id
WHERE u.user_id = 1;
```

users, orders, products를 LEFT JOIN하고 `WHERE u.user_id = 1`로 한 사용자만 조회한다. 조건이 왼쪽 테이블(`users`) 컬럼이라 3절처럼 왼쪽 행이 사라지지 않는다. 주문이 없으면 `order_id`·`product_name`이 NULL인 한 행이 남는다.

**작성 순서와 실행 순서.** 쿼리는 왼쪽부터 차례로 결합하는 것처럼 읽히지만, 실제 순서는 **옵티마이저가 정한다.** MySQL 매뉴얼도 옵티마이저가 테이블을 비효율적인 순서로 처리하는 드문 경우에 `STRAIGHT_JOIN`으로 순서를 고정하라고 안내한다. 단 `A LEFT JOIN B`에서는 B가 A에 의존하므로 **B는 항상 A를 읽은 뒤에** 읽는다. 순서를 바꿔도 결과가 같은 INNER JOIN만 자유롭게 재배치된다.

**조인 알고리즘.** MySQL은 기본적으로 **중첩 루프 조인**을 쓴다. 바깥 테이블의 행을 하나씩 읽고, 행마다 안쪽 테이블에서 짝을 찾는다.

| **안쪽 테이블 상태** | **동작** |
| --- | --- |
| **조인 키에 인덱스** | 바깥 행마다 인덱스로 짝을 바로 찾는다 |
| **인덱스 없음** | 안쪽 테이블을 반복해서 읽어야 한다. 조인 키가 `=`이면 해시 조인이 대신할 수 있다 |

- 바깥 행이 적을수록 안쪽을 찾는 횟수가 줄어든다. 행 수가 적은 테이블을 바깥에 두는 것이 유리한 까닭이며, 이 선택은 옵티마이저가 한다
- 인덱스 구조와 선택은 unit14, 실행 계획 확인은 unit18 참고
- `SELECT *` 대신 필요한 컬럼만 고르면 조인 결과로 옮기는 데이터가 줄어든다
