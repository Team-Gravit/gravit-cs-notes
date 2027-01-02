## 인덱스와 실행 계획

**인덱스(Index)**는 원하는 행을 빠르게 찾기 위한 별도의 자료구조이고, **실행 계획(Execution Plan)**은 옵티마이저가 "이 쿼리를 어떤 순서·방법으로 처리하겠다"고 결정한 결과다.

주문 1,000만 건에서 한 사용자의 주문 120건을 찾는다고 하자(`WHERE user_id = 7`).

| **상황** | **찾는 방법** | **읽는 양** |
| --- | --- | --- |
| **인덱스 없음** | 처음부터 끝까지 비교 (풀 스캔) | **1,000만 행** |
| **`user_id` 인덱스** | 트리를 타고 내려가 해당 구간만 읽음 | 트리 몇 단계 + **120행** |

풀 스캔 비용은 데이터가 쌓일수록 같이 커진다. 개발할 때는 빠르던 쿼리가 운영에서 느려지는 대표적인 이유다.

<br>

### 1. B-Tree 인덱스의 구조

대부분의 RDBMS는 인덱스를 **B-Tree(정확히는 B+Tree)**로 구현한다. 키가 정렬된 채 저장되고, 루트에서 어느 리프까지든 깊이가 같다(균형 트리).

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-server/unit02/btree-structure.png" width="100%">

| **구조의 특징** | **결과** |
| --- | --- |
| **깊이가 얕고 균일함** | 탐색 **O(log N)**. 수천만 행이어도 보통 3~4단계 |
| **리프가 정렬된 연결 리스트** | 시작점만 찾으면 순서대로 읽음 → `BETWEEN`, `>`, `ORDER BY`, `LIKE 'abc%'`에 강함 |
| **정렬 순서가 전제** | 시작점을 정할 수 없는 조건(앞부분 와일드카드 등)에는 약함 |

<br>

### 1-1. 클러스터드 인덱스와 세컨더리 인덱스

MySQL InnoDB는 테이블 데이터 자체를 B+Tree에 담는다.

| **구분** | **클러스터드 인덱스** | **세컨더리 인덱스** |
| --- | --- | --- |
| **기준 키** | **PK** (테이블당 1개) | 개발자가 추가한 컬럼 (여러 개) |
| **리프에 있는 것** | **행 전체** (PK 순 정렬) | 인덱스 컬럼 값 + **PK 값** |
| **조회 흐름** | 트리 1번 탐색 | 트리 **2번** 탐색 |

세컨더리 인덱스 리프에는 행의 위치(물리 주소)가 아니라 **PK 값**이 있다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-server/unit02/secondary-lookup.png" width="100%">

- **얻는 것**: 페이지 분할 등으로 행이 다른 페이지로 옮겨 가도 세컨더리 인덱스는 고칠 필요가 없다. 물리 주소를 저장했다면 그 행을 가리키는 모든 인덱스를 갱신해야 한다.
- **치르는 것 ①**: 찾은 행마다 클러스터드 인덱스를 다시 탐색한다.
- **치르는 것 ②**: 모든 세컨더리 인덱스가 PK를 복사해 가지므로, **PK가 길면 인덱스 전체가 커진다.**

> ⚠️ 행을 다시 찾아갈 때 해당 페이지가 메모리에 없으면 **디스크 랜덤 I/O**가 된다. 결과 행이 많으면 이 비용이 풀 스캔보다 커져서 옵티마이저가 인덱스를 **일부러 안 쓴다**.

<br>

### 1-2. PK 선택 — 자동 증가 정수 vs 랜덤 UUID

클러스터드 인덱스는 PK 순서를 유지해야 하므로, **새 PK가 어디에 끼어드느냐**가 삽입 비용을 정한다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-server/unit02/pk-insert-order.png" width="100%">

랜덤 UUID(UUIDv4)를 PK로 쓰면 다음 문제가 생긴다.

| **문제** | **이유** |
| --- | --- |
| **삽입이 느려짐** | 트리 중간 곳곳에 삽입 → 페이지 분할이 잦음 |
| **공간 낭비** | 분할된 페이지에 빈칸이 남음(단편화) |
| **캐시 효율 저하** | 쓰는 위치가 흩어져 많은 페이지를 메모리에 올려야 함 |
| **인덱스 비대** | 문자열 UUID(36자)가 모든 세컨더리 인덱스에 복사됨 |

UUID가 필요하다면(외부 노출, 여러 서버에서 ID 생성) 이렇게 완화한다.

| **방법** | **효과** |
| --- | --- |
| **UUIDv7 사용** | 앞 48비트가 밀리초 타임스탬프라 생성 시간 순으로 정렬됨 |
| **`BINARY(16)`으로 저장** | 문자열(288비트) 대신 128비트 → 인덱스가 작아짐 |
| **PK는 정수, UUID는 별도 컬럼** | 내부는 짧은 증가 키, 외부에는 UUID(유니크 인덱스) 노출 |

<br>

### 2. 인덱스의 비용과 선택도

인덱스는 **읽기를 빠르게 하는 대신 쓰기를 느리게** 만든다. INSERT·DELETE는 인덱스 트리를, UPDATE는 바뀐 컬럼이 들어간 인덱스를 갱신해야 한다. 인덱스가 많으면 저장 공간과 옵티마이저의 판단 비용도 늘어난다.

그래서 검색(`WHERE`)·조인(`ON`)·정렬(`ORDER BY`)·그룹(`GROUP BY`)에 쓰이는 컬럼 중, **조건이 행을 충분히 걸러 주는 곳**에 만든다.

- **카디널리티(Cardinality)**: 컬럼에 있는 값의 종류 수. `user_id`는 높고 성별은 낮다
- **선택도(Selectivity)**: 조건에 해당하는 행의 비율. **적게 해당할수록** 인덱스가 유리하다

카디널리티가 낮아도 **분포가 치우쳐 있고 드문 값을 찾는다면** 인덱스는 효과적이다. `status` 값이 5종류일 때, 90%를 차지하는 `'DONE'` 조회는 풀 스캔이 더 싸지만 **1%**인 `'PENDING'` 조회는 99%를 건너뛴다.

```sql
-- 값별 분포 확인: 종류 수만 보지 말고 비율을 본다
SELECT status, COUNT(*) FROM orders GROUP BY status;

-- PostgreSQL: 부분 인덱스 (PENDING 행만 담아 작고 가볍다)
CREATE INDEX idx_orders_pending ON orders (created_at)
WHERE status = 'PENDING';

-- MySQL: 복합 인덱스 (상태로 좁히고 시간순으로 읽는다)
CREATE INDEX idx_orders_status ON orders (status, created_at);
```

<br>

### 3. 복합 인덱스와 컬럼 순서

**복합 인덱스(Composite Index)**는 **첫 번째 컬럼으로 먼저 정렬하고, 같은 값 안에서 두 번째 컬럼으로 정렬**한 구조다. `(user_id, created_at)` 인덱스의 리프에서 두 조건이 어디에 해당하는지 보자.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-server/unit02/composite-index.png" width="100%">

`user_id = 2`나 `user_id = 2 AND created_at > ...`는 읽을 구간이 좁아지지만, `created_at > ...`만으로는 좁힐 수 없다. 이를 **왼쪽 접두어(Leftmost Prefix) 규칙**이라 하며, 컬럼 순서는 다음 원칙으로 정한다.

| **원칙** | **이유** |
| --- | --- |
| **등치(`=`) 조건 컬럼을 앞에** | 등치로 좁힌 뒤 범위를 적용해야 스캔 구간이 최소 |
| **범위(`>`, `BETWEEN`) 컬럼은 뒤에** | 범위 이후의 컬럼은 스캔 구간을 더 좁히기 어려움 |
| **자주 단독으로 쓰는 컬럼을 앞에** | 접두어만으로 쓸 수 있어 인덱스 개수가 줄어듦 |
| **정렬(`ORDER BY`) 컬럼을 등치 컬럼 뒤에** | 인덱스 순서대로 읽으면 별도 정렬이 없어짐 (5절) |

```sql
-- 안티패턴: 범위 컬럼이 앞 → 기간 전체를 훑어야 한다
CREATE INDEX idx_bad ON orders (created_at, status);
-- 개선: 등치(status) 먼저 → PAID 중 해당 기간만 읽는다
CREATE INDEX idx_good ON orders (status, created_at);

SELECT * FROM orders
WHERE status = 'PAID' AND created_at > '2026-01-01';
```

`idx_bad`에서도 `status`가 완전히 버려지지는 않는다. MySQL은 **인덱스 컨디션 푸시다운(ICP)**으로 인덱스 안의 `status` 값을 먼저 검사해 테이블 접근을 줄일 수 있다. 다만 **읽는 인덱스 구간은 줄지 않는다.**

> ⚠️ `(a, b)` 인덱스가 있으면 `(a)` 단독 인덱스는 대부분 **불필요한 중복**이다. 반대로 `b`만으로 조회하는 쿼리는 구간을 좁히지 못하므로 보통 별도 인덱스가 필요하다.

<br>

### 4. 커버링 인덱스

쿼리에 필요한 **모든 컬럼이 인덱스 안에 있어 클러스터드 인덱스에 접근하지 않는** 경우를 **커버링 인덱스(Covering Index)**라고 한다. 1-1절의 두 번째 탐색이 통째로 사라진다.

```sql
CREATE INDEX idx_orders_user ON orders (user_id, created_at);

-- 커버링: 인덱스에 다 있다 (id는 PK라서 자동 포함)
SELECT id, created_at FROM orders WHERE user_id = 7;

-- 커버링 아님: amount를 읽으러 행마다 테이블에 간다
SELECT id, created_at, amount FROM orders WHERE user_id = 7;
```

- MySQL 실행 계획의 `Extra`에 **`Using index`**가 보이면 커버링 인덱스가 동작한 것이다
- 커버링을 위해 컬럼을 무작정 추가하면 인덱스가 커져 쓰기·메모리 비용이 늘어난다

<br>

### 5. 정렬과 페이지네이션

목록 API는 대개 `ORDER BY ... LIMIT` 형태다.

```sql
SELECT * FROM orders WHERE user_id = 7
ORDER BY created_at DESC LIMIT 20;
```

이 사용자의 주문이 10만 건이라면 인덱스에 따라 일의 양이 달라진다.

| **인덱스** | **처리 과정** | **읽는 행** |
| --- | --- | --- |
| `(user_id)` | 전부 읽기 → 정렬 → 20개 선택 | **10만** |
| `(user_id, created_at)` | 이미 정렬됨 → 끝에서 20개 읽고 **중단** | **20** |

**OFFSET이 크면 다시 느려진다.** 앞의 건너뛴 행을 모두 읽고 버리기 때문이며, 커서(Keyset) 방식으로 피할 수 있다(database unit10 참고). OFFSET을 유지해야 한다면 커버링 인덱스로 PK만 먼저 뽑고 그 20개만 테이블에서 조인해, 버리는 행에 대한 테이블 접근을 없앤다.

<br>

### 6. 인덱스가 사용되지 않는 조건

인덱스가 있어도 **쓸 수 없거나**, 옵티마이저가 **쓰지 않기로 판단**할 수 있다.

**쓸 수 없는 경우** — 정렬된 값에서 시작점을 정할 수 없어 읽을 구간을 좁히지 못한다. 인덱스 전체를 훑는 스캔은 가능할 수 있다.

| **상황** | **예시** | **개선** |
| --- | --- | --- |
| **컬럼 가공** | `YEAR(created_at) = 2026` | `created_at >= '2026-01-01' AND created_at < '2027-01-01'` |
| **암시적 형변환** | `phone = 01012345678` (phone은 VARCHAR) | 컬럼 타입에 맞춰 `'010...'` |
| **앞부분 와일드카드** | `name LIKE '%철수'` | 전문 검색 인덱스 검토 |
| **앞 컬럼 누락** | `(a, b)` 인덱스에 `b = 1` | 인덱스 추가 또는 순서 변경 |

**안 쓰기로 하는 경우** — 해당 행이 많아 풀 스캔이 더 싸다.

| **상황** | **예시** | **참고** |
| --- | --- | --- |
| **선택도가 나쁨** | 전체의 30%가 해당하는 조건 | 정상 동작 |
| **부정 조건** | `status != 'DONE'`, `NOT IN` | `!=`·`<>`는 B-Tree에서 range 조건이 될 수 있어, 해당 행이 적으면 range 스캔도 가능. 긍정 조건(`IN`)으로 재작성 검토 |
| **NULL 아님** | `col IS NOT NULL` | 대부분이 NULL이 아니면 풀 스캔 |
| **OR로 다른 컬럼 결합** | `a = 1 OR b = 2` | 인덱스 병합이 안 되면 `UNION` 검토 |

> 💡 "인덱스를 안 탄다 = 버그"가 아니다. 먼저 실행 계획과 통계(카디널리티·예상 행 수)를 보고 옵티마이저가 왜 그렇게 골랐는지 확인한다.

<br>

### 7. 실행 계획 읽기

`EXPLAIN`을 붙이면 옵티마이저가 고른 접근 방식이 나온다. MySQL에서는 **`type`, `key`, `rows`, `Extra`**를 먼저 본다.

```sql
EXPLAIN SELECT id, created_at FROM orders
WHERE user_id = 7 ORDER BY created_at DESC LIMIT 20;
```

```text
 type: ref                -- 어떻게 접근하나
  key: idx_orders_user    -- 실제로 쓴 인덱스
 rows: 120                -- 읽을 것으로 예상한 행 수
Extra: Backward index scan; Using index
```

| **type** (좋음 → 나쁨) | **의미** | **판단** |
| --- | --- | --- |
| **const** | PK·유니크 인덱스로 1행 조회 | 최상 |
| **ref** | 유니크가 아닌 인덱스로 등치 조회 | 양호 |
| **range** | 인덱스 범위 스캔 (`BETWEEN`, `>`, `IN`) | 범위가 좁으면 양호 |
| **index** | 인덱스 **전체**를 스캔 | 주의 |
| **ALL** | 테이블 풀 스캔 | 대용량이면 위험 |

| **Extra** | **의미** |
| --- | --- |
| **Using index** | 커버링 인덱스 동작 |
| **Using index condition** | ICP로 인덱스에서 먼저 거른 뒤 행을 읽음 |
| **Using where** | `WHERE` 조건으로 행을 추가 필터링 |
| **Backward index scan** | 인덱스를 뒤에서부터 읽음 |
| **Using filesort** | 별도 정렬 수행 → `ORDER BY` 컬럼의 인덱스 검토 |
| **Using temporary** | 임시 테이블 생성(`GROUP BY` 등) → 대용량이면 튜닝 대상 |

`EXPLAIN`은 예상치다. **`EXPLAIN ANALYZE`**(PostgreSQL, MySQL 8.0.18 이상)는 쿼리를 **실제로 실행**해 실제 시간과 행 수를 함께 보여 준다. 예상 행 수와 실제가 크게 다르면 통계를 갱신한다(PostgreSQL `ANALYZE`, MySQL `ANALYZE TABLE`).

> ⚠️ **인덱스는 락 범위에도 영향을 준다**: InnoDB는 `UPDATE`·`DELETE`가 스캔한 레코드에 락을 건다. 알맞은 인덱스가 없어 풀 스캔하면 기본 격리 수준(REPEATABLE READ)에서는 모든 행이 잠겨 락 대기와 데드락 위험이 커진다(unit03).
