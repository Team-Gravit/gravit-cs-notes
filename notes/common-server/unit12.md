## 관측성

**관측성(Observability)**은 시스템이 밖으로 내보내는 데이터(로그·메트릭·트레이스)만으로 **"지금 안에서 무슨 일이 일어나고 있는가"**를 알아낼 수 있는 성질이다. 서버와 서비스가 여러 개로 나뉘면 `ssh`로 한 대씩 들어가 로그를 뒤지기 어려우므로, 데이터를 모으고 연결하는 구조를 처음부터 설계한다.

<br>

### 1. 모니터링과 관측성, 세 가지 신호

- **모니터링**: 미리 정한 지표가 임계치를 넘으면 알린다. **알려진 문제**에 대한 대응이다
- **관측성**: 예상 못 한 문제도 데이터를 파고들어 원인을 추적한다. **모르는 문제**에 대한 준비다

| **신호** | **답하는 질문** | **비용과 한계** |
| --- | --- | --- |
| **메트릭(Metrics)**: 수치의 집계 | 지금 정상인가? 추세는? | 요청이 늘어도 숫자만 커져 **저렴**하고 알림·대시보드에 적합. 개별 요청은 알 수 없음 |
| **트레이스(Traces)**: 요청 하나의 경로와 구간별 시간 | 어디서 시간을 썼나? | 요청마다 여러 건이 쌓여 보통 **샘플링** |
| **로그(Logs)**: 시점별 이벤트 기록 | 그때 정확히 무슨 일이 있었나? | 상세하지만 요청에 비례해 쌓여 **저장·검색 비용이 큼** |

장애 대응에서는 세 신호를 차례로 이어서 쓴다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-server/unit12/incident-flow.png" width="100%">

> 💡 세 신호는 **`trace_id` 같은 공통 식별자**로 이어져야 한다. 그래야 느린 트레이스에서 해당 로그로 바로 넘어갈 수 있다.

<br>

### 2. 구조화 로그

문장형 로그는 사람이 읽기는 좋지만 **기계가 검색·집계하기 어렵다**. "사용자 7의 주문 실패만 찾기"를 하려면 로그가 **키-값 구조(JSON 등)**여야 한다.

```text
2026-09-08 10:21:03 ERROR OrderService
- 주문 실패 user=7 order=1001 reason=OUT_OF_STOCK
```

```json
{"ts": "2026-09-08T10:21:03Z", "level": "ERROR",
 "service": "order-api", "version": "1.4.2",
 "logger": "OrderService", "msg": "order failed",
 "user_id": 7, "order_id": 1001,
 "reason": "OUT_OF_STOCK", "duration_ms": 312,
 "trace_id": "4bf92f3577b34da6a3ce929d0e0e4736",
 "span_id": "00f067aa0ba902b7"}
```

```python
import json, logging, sys

class JsonFormatter(logging.Formatter):
    def format(self, record):
        payload = {
            "ts": self.formatTime(record, "%Y-%m-%dT%H:%M:%S%z"),
            "level": record.levelname,
            "logger": record.name,
            "msg": record.getMessage(),
            **getattr(record, "ctx", {}),  # user_id, trace_id 등
        }
        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)
        return json.dumps(payload, ensure_ascii=False)

# 파일이 아니라 stdout으로 → 수집기가 가져간다
handler = logging.StreamHandler(sys.stdout)
handler.setFormatter(JsonFormatter())
log = logging.getLogger("OrderService")
log.addHandler(handler)

log.error("order failed",
          extra={"ctx": {"user_id": 7, "order_id": 1001,
                         "reason": "OUT_OF_STOCK"}})
```

| **설계 원칙** | **방법** |
| --- | --- |
| **공통 필드 표준화** | `ts`, `level`, `service`, `version`, `trace_id`를 모든 서비스가 같은 이름으로 |
| **컨텍스트 자동 포함** | 요청이 들어올 때 `trace_id`·`user_id`를 스레드/코루틴 컨텍스트(MDC 등)에 넣고, 로거가 꺼내 붙임 |
| **의미 있는 레벨** | ERROR는 사람이 봐야 하는 것만. 잘못된 입력 같은 예상된 실패는 WARN·INFO |
| **민감 정보 보호** | 비밀번호·토큰·카드번호·주민번호는 기록 금지, 이메일·전화번호는 마스킹 |
| **수집은 밖에서** | 컨테이너(unit11)에서는 stdout → 수집 에이전트 → 중앙 저장소 |
| **비용 통제** | 디버그 로그 샘플링, 보관 기간 제한, 로그 레벨 동적 조정 |

> ⚠️ **식별자(주문 ID, 사용자 ID, `trace_id`)**가 빠진 로그는 장애 때 수만 줄 중 그 한 건을 찾을 수 없다. "나중에 무엇으로 검색할까"를 생각하고 남긴다.

<br>

### 3. 메트릭

### 3-1. 메트릭 타입

| **타입** | **의미와 예시** | **보는 법** |
| --- | --- | --- |
| **카운터(Counter)** | **증가만** 하는 누적값. 총 요청 수, 오류 수 | 절대값이 아니라 **증가율(rate)** |
| **게이지(Gauge)** | 오르내리는 **현재 값**. 활성 커넥션 수, 메모리 사용량 | 값 그대로. 수집 사이의 급등은 놓칠 수 있음 |
| **히스토그램(Histogram)** | 값의 **분포**를 구간별 개수로 집계. 응답 시간 | **백분위(p95·p99)** |

카운터는 프로세스가 재시작하면 0부터 다시 센다. 누적값은 줄어들 수 없으므로, **값이 감소하면 리셋으로 판단**하고 0부터 새로 늘어난 것으로 계산한다.

```
15초 간격 수집값:  100 → 250 → 400 → (재시작) 30 → 180
구간별 증가량:          150   150            30   150
초당 요청 수:     (150 + 150 + 30 + 150) ÷ 60초 = 8건
```

단순히 `마지막 값 - 처음 값`으로 계산하면 80밖에 안 나온다. Prometheus의 `rate()`는 이 리셋을 자동 보정한다. 단, 서버별 값을 먼저 합치면 리셋을 알아볼 수 없으므로 `sum(rate(http_requests_total[5m]))`처럼 **`rate()`를 먼저, 합산을 나중에** 한다.

<br>

### 3-2. 평균이 아니라 백분위

요청 100건 중 95건이 50ms, 5건이 3,000ms라면 다음과 같다.

| **지표** | **값** | **읽히는 의미** |
| --- | --- | --- |
| **평균** | 197.5ms | 괜찮아 보임. 실제로 이 시간이 걸린 요청은 없음 |
| **p95** | 50ms | 95%는 50ms 안에 끝남 |
| **p99** | 3,000ms | 느린 쪽 요청은 **3초**를 기다림 |

```java
// Micrometer: 처리 시간 히스토그램과 실패 카운터
Timer orderTimer = Timer.builder("order.process.duration")
    .publishPercentileHistogram()   // 구간별 개수를 내보냄
    .register(meterRegistry);

orderTimer.record(() -> orderService.process(request));
meterRegistry
    .counter("order.failed", "reason", "OUT_OF_STOCK")
    .increment();
```

서버마다 계산한 p99는 평균 내거나 합쳐도 전체 p99가 되지 않는다. 구간별 개수(히스토그램)는 서버끼리 더할 수 있어 수집 시스템이 전체 백분위를 근사할 수 있다. 앱에서 백분위를 직접 계산하는 `publishPercentiles()`의 값은 합산할 수 없다.

<br>

### 3-3. 레이블과 카디널리티

메트릭은 이름 + **레이블(태그)**로 식별하며, `status=500`처럼 차원을 붙이면 원하는 조합으로 집계할 수 있다. 대신 **레이블 값의 조합 하나마다 시계열이 하나씩** 생긴다.

| **레이블** | **시계열 수 (최대)** |
| --- | --- |
| `endpoint` 20종 × `status` 5종 | 100개 |
| 위 조합 × `user_id` 10만 명 | **1,000만 개** |

> ⚠️ `user_id`, 이메일처럼 값이 끝없이 늘어나는 것은 레이블로 쓰지 않는다. 저장량이 급증하는 **카디널리티 폭발**이 일어난다. 이런 정보는 로그·트레이스에 둔다.

<br>

### 3-4. 무엇을 볼 것인가 — RED와 USE

| **관점** | **지표** | **대상** |
| --- | --- | --- |
| **RED** (요청 중심) | **R**ate(초당 요청 수), **E**rrors(오류율), **D**uration(응답 시간 분포) | API·서비스 |
| **USE** (자원 중심) | **U**tilization(사용률), **S**aturation(대기열), **E**rrors(오류) | CPU·메모리·커넥션 풀 |

RED로 사용자가 겪는 문제를 보고, USE로 어느 자원이 원인인지 좁힌다. 백엔드에서는 **커넥션 풀 활성·대기 수**(unit10), **스레드 풀 큐 길이**, **컨슈머 랙**(unit06), **캐시 히트율**(unit05), **복제 지연**(unit07)을 챙긴다.

<br>

### 3-5. 수집 방식 — Pull과 Push

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-server/unit12/pull-push.png" width="100%">

| **비교** | **Pull (Prometheus 등)** | **Push** |
| --- | --- | --- |
| **대상 파악** | 수집기가 알아야 함 → **서비스 디스커버리** 필요 | 서버가 보낼 주소만 알면 됨 |
| **죽은 서버** | 수집 실패로 바로 드러남 | 안 오는 이유를 따로 판단해야 함 |
| **네트워크** | 수집기가 서버에 접속할 수 있어야 함 | 방화벽·NAT 안에서도 밖으로 보내면 됨 |
| **적합** | 계속 떠 있는 서버 | 단명 작업, 접속해 올 수 없는 환경 |

**잠깐 실행되는 배치**는 Pull과 맞지 않는다. 수집 주기가 오기 전에 프로세스가 끝나면 가져갈 대상이 없어 지표가 사라진다. Prometheus에서는 배치가 끝날 때 결과를 **Pushgateway**에 밀어 넣고, Prometheus가 Pushgateway를 긁어 간다.

> ⚠️ Pushgateway는 밀어 넣은 값을 직접 삭제하기 전까지 계속 노출하고, 원래 작업의 생존 여부도 알려 주지 않는다. 공식 문서는 보통 **서비스 단위 배치 작업의 결과 수집**에만 쓰라고 권한다.

<br>

### 4. 분산 트레이싱

### 4-1. 트레이스와 스팬

요청 하나가 여러 서비스를 거칠 때, 각 구간의 시작·끝 시각을 기록해 하나의 ID로 묶은 것이 **트레이스(Trace)**이고, 구간 하나가 **스팬(Span)**이다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-server/unit12/trace-waterfall.png" width="100%">

바깥 스팬이 모두 길지만, 시간을 실제로 쓴 곳은 가장 안쪽의 빨간 DB 조회다.

- **trace_id**: 요청 전체를 식별한다
- **span_id / parent_span_id**: 구간과 호출 관계를 표현한다
- **스팬의 정보**: 서비스명, 작업명, 시작·종료 시각, 속성(HTTP 상태, SQL 요약), 오류 여부

<br>

### 4-2. 컨텍스트 전파

서비스 경계를 넘으려면 **호출할 때 trace_id를 함께 보내야** 한다. HTTP에서는 W3C Trace Context 표준의 `traceparent` 헤더를 쓴다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-server/unit12/traceparent.png" width="100%">

계측의 사실상 표준은 **OpenTelemetry**다. **자동 계측(Auto-instrumentation)**을 붙이면 HTTP 요청, DB 호출, 메시지 큐 호출처럼 **라이브러리를 거치는 구간**은 코드 수정 없이 스팬이 생긴다. 애플리케이션 내부 로직은 보통 직접 표시한다.

```java
// 수동 스팬 (OpenTelemetry)
Span span = tracer.spanBuilder("inventory.reserve").startSpan();
try (Scope scope = span.makeCurrent()) {
    span.setAttribute("product.id", productId);
    inventoryService.reserve(productId, qty); // DB 호출은 자식 스팬
} catch (Exception e) {
    span.recordException(e);
    span.setStatus(StatusCode.ERROR);
    throw e;
} finally {
    span.end();
}
```

<br>

### 4-3. 비동기 구간에서 끊기는 이유

현재 trace_id 같은 컨텍스트는 보통 **스레드 로컬**처럼 지금의 실행 흐름에 묶인 저장소에 있다. 작업을 스레드 풀이나 메시지 큐(unit06)로 넘기면 **다른 스레드·프로세스가 나중에 실행**하므로 컨텍스트가 따라가지 않는다. 그대로 두면 컨슈머는 새 트레이스를 시작해 흐름이 둘로 끊긴다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-server/unit12/async-context.png" width="100%">

| **비동기 구간** | **이어 주는 방법** |
| --- | --- |
| **메시지 큐** | 발행할 때 메시지 헤더에 `traceparent`를 넣고, 컨슈머가 꺼내 부모 컨텍스트로 사용 |
| **스레드 풀** | 제출 시점의 컨텍스트가 복원되도록 작업(`Context.current().wrap(task)`)이나 실행기(Executor)를 감쌈 |
| **코루틴** | 컨텍스트를 코루틴 컨텍스트에 담아 스레드가 바뀌어도 유지 |

<br>

### 4-4. 샘플링 — head와 tail

모든 트레이스를 저장하면 비용이 크므로 일부만 남긴다. 핵심 차이는 **언제 결정하는가**다.

| **비교** | **Head-based** | **Tail-based** |
| --- | --- | --- |
| **결정 시점** | 요청을 시작할 때 (예: 10%만) | 스팬이 전부 또는 대부분 모인 뒤 |
| **판단 근거** | 아직 결과를 모름 | 오류 여부, 전체 지연 시간 |
| **장점** | 단순하고 비용이 낮음 | 오류·느린 요청을 골라 남길 수 있음 |
| **단점** | 오류 요청도 확률에 밀려 버려질 수 있음 | 결정 전까지 스팬을 버퍼에 쌓아야 해 메모리·운영 부담이 큼 |

Head 방식은 결정을 `traceparent`의 플래그에 실어 보내 뒤의 서비스도 같은 결정을 따르게 할 수 있다.

<br>

### 5. 헬스 체크

**헬스 체크**는 실패하면 재시작하는 **liveness**와 트래픽에서 제외하는 **readiness**로 나뉘며, DB 같은 외부 의존성은 liveness에 넣지 않는다(unit11 참고). 그 의존성이 일부 기능에만 필요하면 readiness 대신 서킷 브레이커로 그 기능만 대체 처리한다(unit10 참고).

헬스 체크는 **검사한 것만** 보장한다. `200 OK`만 돌려주는 얕은 검사는 다음을 놓친다.

| **놓치는 원인** | **감지 방법** |
| --- | --- |
| **특정 API의 버그** | 엔드포인트별 오류율(RED) |
| **외부 API 장애** | 의존성 호출의 오류율·지연, 트레이스 |
| **커넥션 풀 고갈** (헬스 체크는 DB를 안 씀) | 풀 대기 수(USE) |
| **서버 밖의 경로 문제** (DNS, 인증서, 로드밸런서 설정) | **합성 모니터링**: 외부에서 로그인·주문 같은 시나리오를 주기적으로 실행 |

<br>

### 6. 알림 설계

| **원칙** | **방법과 이유** |
| --- | --- |
| **증상 기반** | "CPU 80%"보다 "오류율 2% 초과", "p99 1초 초과". CPU가 높아도 사용자는 멀쩡할 수 있고, 낮아도 락 대기로 느릴 수 있음 |
| **SLO 기반** | 목표(SLO)를 정하고 남은 **오류 예산(Error Budget)**이 빨리 줄수록 강하게 알림 |
| **알림 피로 방지** | 새벽에 울리는 알림은 **사람이 바로 조치해야 하는 것**만. 나머지는 제거하거나 대시보드로 |
| **런북(Runbook) 연결** | 알림에 확인·조치 절차 문서를 링크해 대응 시간 단축 |

> 💡 월간(30일) 가용성 SLO가 99.9%라면 오류 예산은 0.1%, 즉 약 **43분**의 중단에 해당한다.
