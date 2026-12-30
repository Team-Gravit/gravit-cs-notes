## 캐시 전략

상품 페이지를 열 때마다 같은 쿼리가 DB로 가면, 트래픽이 늘수록 DB의 CPU와 커넥션이 먼저 바닥난다. **캐시(Cache)**는 비용이 큰 연산(DB 조회, 외부 API, 복잡한 계산)의 결과를 더 빠른 저장소에 복사해 두고 재사용하는 기법이며, **원본과 달라지는 문제**와 **미스가 DB로 몰리는 문제**를 설계로 막아야 한다.

<br>

### 1. 캐시가 효과적인 조건

| **방법** | **줄이는 것** | **남는 부담** |
| --- | --- | --- |
| **인덱스** (unit02) | 쿼리 한 번의 비용 | 요청은 여전히 모두 DB로 감 |
| **읽기 레플리카** (unit07) | DB 한 대에 몰리는 읽기 | DB 서버 추가, 복제 지연 |
| **캐시** | DB까지 가는 요청 수 | 정합성 관리 |

캐시는 다음 조건을 만족할수록 효과가 크다.

- **읽기가 쓰기보다 압도적으로 많음**(상품 정보, 게시글, 설정값): 쓸 때마다 캐시를 갱신·삭제해야 하므로 쓰기가 잦으면 이득이 준다
- **접근이 일부 키에 집중됨**(핫 데이터): 상위 20% 데이터가 80% 요청을 받는다면 작은 캐시로도 적중률이 높다
- **몇 초~몇 분 오래된 값(stale)이 허용됨**: 잔액·재고처럼 틀린 값의 비용이 크면 캐시하지 않고 락으로 보호한다(unit03)

**적중률(Hit Ratio) = 캐시 히트 수 / 전체 조회 수**다. 적중률 90%면 DB 읽기 부하가 1/10, 99%면 1/100이 된다. 50%면 1/2에 그쳐 캐시 관리 비용에 비해 이득이 적다.

| **구분** | **로컬 캐시** (프로세스 메모리) | **글로벌 캐시** (Redis·Memcached) |
| --- | --- | --- |
| **속도** | **가장 빠름** (네트워크 없음) | 네트워크 왕복 필요 (1ms 내외) |
| **일관성** | 서버마다 다른 값 가능 | **모든 서버가 같은 값** |
| **용량** | 힙 메모리 한계, GC 영향 | 별도 서버라 크게 확장 가능 |
| **적합** | 거의 안 변하는 설정·코드 | 세션, 상품 정보 등 공유 데이터 |

<br>

### 2. 읽기 전략과 쓰기 전략

**Look-aside(Cache-aside)**는 애플리케이션이 캐시를 먼저 보고, 없으면 DB에서 읽어 채우는 읽기 전략이다. 가장 널리 쓰인다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-server/unit05/look-aside.png" width="100%">

```python
def get_product(product_id: int) -> dict:
    key = f"product:{product_id}"
    cached = redis.get(key)
    if cached is not None:
        return json.loads(cached)                    # 히트
    product = db.query_one(                          # 미스
        "SELECT * FROM product WHERE id = %s", product_id)
    if product is not None:                          # 없는 경우는 6절
        redis.set(key, json.dumps(product), ex=300)  # TTL 5분
    return product
```

- **장점**: 구현이 단순하고 요청된 데이터만 캐시된다. 캐시가 죽어도 DB로 서비스를 이어갈 수 있다(DB가 그 부하를 버티는지 사전 점검, unit10)
- **단점**: 첫 요청은 항상 미스(콜드 스타트)이고, 캐시를 채우는 코드가 애플리케이션에 흩어진다

**Read-through**는 미스가 나면 캐시 라이브러리·서버가 대신 DB를 읽어 채운다. 코드는 간결하지만 캐시 계층이 DB 접근 방법을 알아야 한다. 로컬 캐시 라이브러리의 로더(loader) 기능이 이 방식이다.

| **쓰기 전략** | **동작** | **장단점** |
| --- | --- | --- |
| **Write-through** | 한 번의 쓰기에서 **캐시와 DB를 함께** 갱신 | 정상 동작 시 캐시가 최신이고 읽기 미스가 적음. 쓰기 지연이 늘고 안 읽는 데이터도 캐시됨. 한쪽 쓰기만 실패하면 어긋날 수 있음 |
| **Write-back** (behind) | **캐시에만 쓰고** 나중에 모아서 DB 반영 | 쓰기가 매우 빠르고 DB 쓰기 감소. 캐시 장애 시 **데이터 유실** 위험 |
| **Write-around** | **DB에만 쓰고** 캐시는 건드리지 않음(또는 삭제) | 쓰기가 단순하고 캐시 오염이 없음. 직후 읽기는 미스 |

- 일반 웹 서비스의 기본 조합은 **Look-aside + Write-around(쓰기 시 캐시 삭제)**다. 단순하고 정합성 문제가 적다
- **Write-through**는 프로필 수정 직후 조회처럼 "쓰자마자 읽는" 데이터에 유리하다
- **Write-back**은 조회수·좋아요처럼 쓰기가 폭주하고 유실을 감수할 수 있는 카운터에 제한적으로 쓴다

> 💡 Look-aside는 **읽기** 전략, Write-through는 **쓰기** 전략이다. 두 축은 독립적이라 조합해서 쓴다.

<br>

### 3. TTL과 퇴출

**TTL(Time To Live)**은 캐시 항목의 수명이며 "**얼마나 오래된 값까지 허용하는가**"라는 업무 질문에서 정한다. TTL이 없으면 옛 값이 계속 남을 수 있고, 너무 짧으면 캐시 효과가 사라진다.

| **데이터 성격** | **TTL 예시** | **근거** |
| --- | --- | --- |
| **거의 안 바뀜** (카테고리, 설정) | 수 시간~1일 | 변경 시 명시적 삭제로 보완 |
| **자주 조회, 가끔 변경** (상품) | 수 분 | 변경 시 삭제 + TTL은 안전망 |
| **실시간성 중요** (재고, 잔액) | 화면 표시용이면 수 초, 차감 판단에는 캐시 안 함 | 틀린 값의 비용이 큼 |
| **외부 API 응답** (환율, 날씨) | 제공자 갱신 주기 | 호출 비용·쿼터 절약 |

- 변경 시 삭제가 있으면 TTL은 삭제가 누락됐을 때의 안전망이므로 길게 잡아도 된다
- 함께 저장한 키가 **동시에 만료**되지 않도록 무작위 값(**지터**, Jitter)을 더한다: `ttl = 300 + random(0, 60)`

TTL이 남아 있어도 메모리 한도(`maxmemory`)를 넘으면 **퇴출 정책(Eviction Policy)**이 동작한다. Redis의 `maxmemory-policy` 기본값 **`noeviction`**은 아무것도 지우지 않고 새 데이터를 쓰는 명령에 에러를 낸다. 캐시로 쓸 때는 오래 안 쓴 키를 지우는 `allkeys-lru`나 드물게 쓰는 키를 지우는 `allkeys-lfu` 등을 고른다.

<br>

### 4. 적중률이 낮을 때

Redis는 `INFO stats`의 `keyspace_hits`, `keyspace_misses`로 적중률을 계산한다. 기대보다 낮으면 **키가 왜 캐시에 없는지**를 나눠 본다.

| **원인** | **확인할 것** | **개선** |
| --- | --- | --- |
| **TTL이 짧음** | `expired_keys`가 많음 | TTL을 늘리고 변경 시 삭제로 보완 |
| **메모리 부족** | `evicted_keys`가 많음 | 용량 증설, 큰 값 줄이기, 퇴출 정책 변경 |
| **잦은 무효화** | 쓰기 때마다 삭제됨 | 자주 바뀌는 필드를 별도 키로 분리 |
| **키가 너무 잘게 나뉨** | 키에 시각·요청 ID가 섞임 | 결과와 무관한 값은 키에서 제외 |
| **콜드 스타트** | 재시작·노드 추가 직후에 낮음 | 인기 키를 미리 채움(**워밍**) |
| **없는 데이터 조회** | 미스 후 DB 결과도 비어 있음 | 6절의 방법 적용 |

<br>

### 5. 캐시 스탬피드 (Cache Stampede)

인기 키가 **만료되는 순간** 많은 요청이 동시에 미스를 겪고 **모두 DB로 몰리는** 현상이다. **썬더링 허드(Thundering Herd)**라고도 부른다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-server/unit05/stampede-lock.png" width="100%">

| **대응 기법** | **원리** |
| --- | --- |
| **락(뮤텍스)으로 재계산 단일화** | 한 요청만 DB를 조회하고 나머지는 기다렸다가 캐시에서 읽음 |
| **확률적 조기 갱신 (PER)** | 만료 직전에 일부 요청이 확률적으로 미리 갱신해 만료 순간을 분산 |
| **Stale-while-revalidate** | 만료된 값을 일단 반환하고 백그라운드에서 갱신 |
| **TTL 지터** | 여러 키의 만료 시각을 흩어 놓음 |
| **워밍·배치 갱신** | 만료 전에 스케줄러가 주기적으로 다시 채움 |

```python
def get_with_lock(key, loader, ttl=300):
    for _ in range(20):                      # 대기 횟수 상한
        value = redis.get(key)
        if value is not None:
            return value
        token = acquire(key, ttl_ms=5000)    # 분산 락 획득 (unit04)
        if token:
            try:
                value = redis.get(key)       # 그새 채워졌는지 확인
                if value is None:
                    value = loader()
                    redis.set(key, value, ex=ttl + random.randint(0, 60))
                return value
            finally:
                release(key, token)          # 내 락만 해제
        time.sleep(0.05)
    raise TimeoutError(key)
```

락에는 만료 시간을 두고, 해제할 때는 **내가 잡은 락만** 지운다(unit04 참고).

> ⚠️ 락 방식은 나머지 요청이 대기하므로 상한이 필요하다. 트래픽이 매우 큰 키는 아예 **만료시키지 않고 배치로 갱신**하는 편이 안전하다.

<br>

### 6. 캐시 관통 (Cache Penetration)

**DB에도 없는 키**는 캐시에 저장할 값이 없다. 그래서 같은 요청이 올 때마다 미스가 나고 DB까지 간다.

**방법 1: '없음'도 캐싱한다.** 빈 결과를 특별한 값으로 저장하면 두 번째 요청부터 캐시에서 끝난다. 부작용은 두 가지다.

- 이후에 데이터가 생겨도 '없음'을 반환한다 → **TTL을 짧게** 두고, 데이터를 생성할 때 그 키를 삭제한다
- 없는 키가 메모리를 차지한다 → TTL을 짧게 두고, 형식이 틀린 ID는 조회 전에 거절한다

**방법 2: Bloom Filter로 미리 거른다.** 공격자가 **매번 다른** 없는 키를 보내면 '없음' 캐시는 재사용되지 않고 쌓이기만 한다. Bloom Filter는 존재하는 모든 키를 해시해 비트 배열에 표시해 두고, 조회한 키의 비트 중 하나라도 0이면 "없다"고 답한다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-server/unit05/bloom-filter.png" width="100%">

- **오탐(false positive)은 있다**: 다른 키들이 해당 비트를 모두 켜 두었으면 없는 키도 "있을 수 있다"가 된다
- **미탐(false negative)은 없다**: 단, 새 데이터는 생성할 때 필터에도 넣어야 한다
- **작다**: 오탐률 1%면 키 하나에 약 10비트다. 예상 개수를 넘겨 넣으면 오탐률이 올라간다
- **삭제가 어렵다**: 비트를 여러 키가 함께 쓴다. 삭제가 필요하면 Cuckoo Filter를 쓴다

형식 검증과 요청 속도 제한(unit10)은 DB 앞에서 요청 자체를 줄이므로 함께 쓴다.

<br>

### 7. 캐시-DB 정합성

원본이 바뀌면 캐시도 바뀌거나 사라져야 한다. 기본 선택은 **갱신이 아니라 삭제**다. 갱신 방식에서는 DB에 2000 → 3000 순으로 쓴 두 요청이 캐시에는 반대 순서로 도착해, 캐시만 2000으로 남을 수 있다.

순서는 **DB 먼저, 캐시 삭제는 나중**이다. 반대로 하면 삭제와 DB 쓰기 사이에 읽기가 끼어들어 옛 값을 다시 채운다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-server/unit05/delete-first-race.png" width="100%">

DB를 먼저 써도 읽기가 옛 값을 가져간 뒤 **삭제보다 늦게 캐시에 저장**하면 옛 값이 남는다. DB 읽기와 캐시 저장 사이에 쓰기와 삭제가 모두 끝나야 해서 드물 뿐이다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-server/unit05/late-set-race.png" width="100%">

삭제 시점은 **트랜잭션 커밋 뒤**여야 한다. 커밋 전에 지우면 다른 요청이 아직 옛 값인 DB를 읽어 다시 채운다.

```java
@Transactional
public void updatePrice(Long productId, long newPrice) {
    productRepository.updatePrice(productId, newPrice);
    eventPublisher.publishEvent(new PriceChanged(productId));
}

@TransactionalEventListener  // 기본값: 커밋 후(AFTER_COMMIT) 실행
public void evict(PriceChanged event) {
    cache.evict(event.productId());  // 롤백되면 실행되지 않음
}
```

서버마다 로컬 캐시가 있으면 한 서버의 삭제가 다른 서버에 닿지 않으므로 Pub/Sub 같은 **무효화 브로드캐스트**가 필요하다.

> 💡 정합성 대책은 ① 갱신 대신 삭제 ② DB 먼저, 삭제 나중 ③ 커밋 이후에 삭제 ④ TTL 안전망이다. TTL은 늦은 저장, 삭제 실패, 레플리카의 옛 값 캐싱(unit07)까지 만료로 정리한다. 강한 정합성이 필요한 데이터는 캐시하지 않는다. TTL을 짧게 둬도 만료 전에는 옛 값이 보인다.

<br>

### 8. 캐시 노드를 늘릴 때의 키 분배

글로벌 캐시를 여러 노드로 나눌 때 `해시값 % 노드 수`로 정하면, 노드를 늘릴 때 대부분의 키가 다른 노드를 가리켜 미스가 DB로 몰린다(unit07 참고). **일관된 해싱(Consistent Hashing)**은 노드와 키를 같은 원(해시 링)에 배치해, 노드를 넣거나 뺄 때 **이웃 구간의 키만** 옮긴다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-server/unit05/consistent-hashing.png" width="100%">

- 노드가 링에 한 점씩만 있으면 구간 크기가 들쭉날쭉하다. 노드마다 여러 점을 두는 **가상 노드**로 부하를 고르게 한다
- 일관된 해싱의 대안으로, 키를 고정된 수의 슬롯에 먼저 대응시키고 슬롯 단위로 노드에 나눠 주는 **해시 슬롯** 방식(Redis Cluster 등)도 있다. 노드가 바뀌어도 키의 슬롯은 그대로라서 일부 슬롯만 옮기면 된다
