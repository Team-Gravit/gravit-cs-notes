## 가비지 컬렉션

**가비지 컬렉션(Garbage Collection, GC)**은 힙에서 더 이상 쓰이지 않는 객체를 JVM이 자동으로 찾아 회수하는 메커니즘이다. 직접 해제하는 언어에서는 해제한 메모리를 다시 쓰는 오류(dangling pointer), 같은 메모리를 두 번 해제하는 오류, 해제를 빠뜨린 누수가 흔하다. GC는 이 오류들을 없애는 대신 **정지 시간**으로 비용을 낸다. 그래서 GC가 언제·어떻게·얼마나 멈추는지 알아야 지연 시간 급증과 메모리 누수를 진단할 수 있다.

<br>

### 1. 도달 가능성(Reachability)과 GC 루트

GC는 참조 카운트가 아니라 **도달 가능성**으로 생존을 판단한다. **GC 루트(GC Root)**에서 참조를 따라 닿는 객체는 살아 있고, 닿지 못하는 객체는 가비지다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-java/unit02/reachability-roots.png" width="100%">

그림 아래쪽 E와 F는 서로를 참조하지만 루트와 끊겨 있으므로 회수된다. 루트가 되는 대상은 다음과 같다.

- 실행 중인 스레드의 **스택 프레임 지역 변수·매개변수**
- 로딩된 클래스의 **static 필드**
- JNI 참조, 실행 중인 스레드 객체, `synchronized`로 잠긴 객체 등

> 💡 "순환 참조가 있으면 GC가 회수하지 못하는가?"는 단골 질문이다. 참조 카운팅(Python 기본 방식, Swift ARC)에서는 문제가 되지만, JVM은 **도달 가능성 기반의 추적(Tracing) GC**라서 순환 참조 자체는 누수 원인이 아니다. Java의 누수는 "쓰지 않는 객체를 루트에서 계속 붙잡고 있는 것"이다.

<br>

### 2. 참조 강도와 Reference 클래스

`java.lang.ref`는 "루트에서 닿더라도 GC가 회수해도 되는" 참조를 제공한다. 참조가 **강한 참조로는 닿지 않게 된 뒤** GC가 언제 다루는지가 다르다.

| **참조**                | **회수 시점**                                        | **용도**                         |
| ----------------------- | ---------------------------------------------------- | -------------------------------- |
| **Strong** (일반 참조)  | 도달 가능한 동안 회수되지 않음                       | 대부분의 코드                    |
| **SoftReference**       | 메모리가 부족해질 때(`OutOfMemoryError` 전) 회수      | 메모리 민감 캐시                 |
| **WeakReference**       | 강한 참조가 없어진 뒤 **그 객체가 있는 영역의 다음 GC**에서 회수 | `WeakHashMap`, 부가 정보 매핑    |
| **PhantomReference**    | `get()`은 항상 `null`. 회수 가능해진 뒤 큐로 통지만 받음 | 회수 후 정리 작업 (`Cleaner`)    |

**WeakHashMap과 Soft 캐시를 쓸 때**

- `WeakHashMap`은 **키**를 약하게 참조한다. 키가 다른 곳에서 강하게 잡혀 있지 않으면 엔트리가 사라진다. 값이 키를 강하게 참조하면 엔트리가 영원히 남고, 문자열 리터럴·캐시된 작은 `Integer`처럼 늘 잡혀 있는 키도 사라지지 않는다
- Weak는 다음 GC에서 바로 사라져 캐시로는 수명이 너무 짧고, 객체에 부가 정보를 붙였다가 객체가 죽으면 함께 정리하는 용도에 맞다
- Soft는 메모리 압박 전까지 남아 캐시에 쓸 수 있지만, 회수 시점을 JVM이 정하므로 예측할 수 없다

> ⚠️ Soft 캐시는 평소에 객체를 계속 쥐고 있어 Old를 채우고, 메모리가 모자랄 때 한꺼번에 비워져 적중률이 급락한다. 참조 객체가 많으면 GC가 이를 따로 처리해야 해서 부담도 늘어난다. 상한과 만료 정책이 있는 캐시(아래 §8의 LRU 예시)를 기본으로 하고, Soft·Weak는 보조 수단으로 쓴다.

<br>

### 2-1. finalize()에서 Cleaner로

`finalize()`는 객체가 회수되기 전에 정리 코드를 실행하려는 장치였다. Java 9에서 deprecated, **Java 18에서 제거 예정(deprecated for removal)**이 되었다(JEP 421). 이유는 다음과 같다.

- 실행 시점을 예측할 수 없고, 실행된다는 보장도 없다
- 별도 스레드에서 돌고, `finalize()` 안에서 던진 예외는 무시된다
- 객체를 다시 살리는 코드를 쓸 수 있고, finalize 대상 객체는 회수가 GC 한 번 이상 늦어진다

대안은 `Cleaner`다. 내부적으로 `PhantomReference`를 써서 객체가 회수 가능해진 뒤 등록해 둔 정리 작업을 실행한다. 정리 작업이 객체 자신을 참조하면 객체가 회수되지 않으므로 필요한 값만 따로 넘긴다.

```java
class NativeRes implements AutoCloseable {
    private static final Cleaner CLEANER = Cleaner.create();
    private final Cleaner.Cleanable cleanable;

    NativeRes(long handle) {
        // 람다가 this를 잡으면 안 된다 (객체가 회수되지 않음)
        cleanable = CLEANER.register(this, () -> free(handle));
    }
    private static void free(long h) { /* 네이티브 자원 해제 */ }

    @Override public void close() { cleanable.clean(); }
}
```

> 💡 `Cleaner`도 GC 시점에 의존하므로 안전망일 뿐이다. 정상 경로에서는 `close()`로 즉시 해제하고(try-with-resources, unit05 참고), Cleaner는 `close()`를 빠뜨렸을 때의 대비로 둔다.

<br>

### 3. 기본 수집 알고리즘

| **알고리즘**     | **동작**                                         | **장점 / 단점**                                    |
| ---------------- | ------------------------------------------------ | -------------------------------------------------- |
| **Mark-Sweep**   | 도달 가능 객체를 표시(Mark)하고 나머지를 해제(Sweep) | 단순, 객체 이동 없음 / **단편화**, 빈 공간 탐색 비용 |
| **Mark-Compact** | Mark 후 생존 객체를 한쪽으로 밀어 정렬(Compact)  | 단편화 해소, 순차 할당 / 이동·참조 갱신으로 **정지 김** |
| **Copying**      | 생존 객체만 다른 공간으로 복사하고 원래 공간을 통째로 비움 | 생존이 적을수록 빠름 / 예비 공간이 필요            |

컬렉터는 이 알고리즘을 **영역별로 조합**한다. 선택 기준은 **생존율**이다.

- **Young**: 대부분 금방 죽어 복사할 객체가 적다. Copying은 복사량에 비례하므로 가장 싸다
- **Old**: 생존율이 높고 크다. Copying을 쓰면 대부분을 매번 복사해야 하고 그만큼의 예비 공간이 필요해, Mark-Sweep이나 Mark-Compact를 쓴다

<br>

### 3-1. 단편화와 Compaction

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-java/unit02/fragmentation.png" width="100%">

Compaction 없이 Sweep만 하면 ①처럼 총 여유는 충분한데 **연속 공간이 없어** 큰 객체를 놓지 못한다. 서비스에서는 이렇게 나타난다.

- 큰 객체를 Old에 넣지 못해 **Full GC**가 터지고, CMS에서는 동시 수집이 못 따라가는 "concurrent mode failure"가 그 대표 증상이었다
- Full GC로 압축한 뒤에도 연속 공간을 못 얻으면 `OutOfMemoryError`가 난다. 힙 사용량이 100%가 아닌데 OOM이 나는 이유다

Compact는 객체를 옮기고 참조를 고치느라 정지가 길다. G1은 힙 전체가 아니라 **선택한 리전의 생존 객체만 다른 리전으로 복사**해 단편화와 정지 시간을 함께 줄인다(§6).

<br>

### 4. 세대별 수집(Generational GC)

**약한 세대 가설** — 두 가지 경험적 관찰이 근거다.

- **대부분의 객체는 생성 직후 금방 쓰레기가 된다** (임시 문자열, 반복문 안의 객체)
- **오래 살아남은 객체는 계속 살아남을 가능성이 크다** (캐시, 싱글턴, 커넥션 풀)

그래서 힙을 **Young**과 **Old**로 나누고, 객체가 많이 죽는 Young을 자주·빠르게 수집한다. 힙의 물리적 구분은 unit01 참고.

<br>

### 4-1. Minor GC — Young 수집 흐름

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-java/unit02/young-gc-flow.png" width="100%">

- HotSpot의 최대 임계값(`-XX:MaxTenuringThreshold`)은 **15**다. 실제 승격 시점은 JVM이 Survivor 사용률을 보고 이 값 이하로 동적으로 조정할 수 있다
- Survivor에 담기 어려울 만큼 큰 객체는 **Old로 바로 할당**되기도 한다

<br>

### 4-2. Major GC · Full GC와 카드 테이블

"Major GC"는 JVM 명세의 용어가 아니라 Old 수집을 가리키는 관용어라서 컬렉터마다 실제 동작이 다르다.

- **Serial·Parallel**: Old가 차면 Young과 Old를 함께 수집하는 Full GC로 처리한다
- **G1**: Old 점유율이 임계값(`-XX:InitiatingHeapOccupancyPercent`)을 넘으면 동시 마킹 뒤 **Mixed GC**로 Old 리전을 나눠 수집한다. 할당 속도를 못 따라가면 Full GC로 떨어진다
- **Full GC**: Young·Old와 메타스페이스까지 전부 수집하고 압축한다. Serial·Parallel·G1에서는 **모든 앱 스레드를 멈추는 STW**다
- **카드 테이블(Card Table)**: Old 객체가 Young 객체를 참조하는 위치를 표시해 두는 자료구조다. Minor GC가 Old 전체를 훑지 않고 표시된 카드만 확인하게 한다

> ⚠️ **조기 승격(Premature Promotion)**은 흔한 튜닝 함정이다. Young이 너무 작거나 Minor GC가 너무 잦으면 잠깐 쓰고 버릴 객체까지 Old로 올라가 Old가 빨리 차고 Full GC가 늘어난다. Minor GC 빈도와 Old 증가 속도를 GC 로그로 함께 봐야 원인을 찾는다.

<br>

### 5. Stop-The-World(STW)

**STW**는 GC가 정확한 객체 그래프를 얻으려고 **애플리케이션 스레드를 모두 멈추는 것**이다. 스레드는 아무 지점에서나 멈추지 않고 **세이프포인트(Safepoint)**에서 멈춘다(인터프리터는 바이트코드 사이, JIT 코드는 컴파일러가 확인 코드를 넣어 둔 곳). 긴 반복문 안에 세이프포인트가 없으면 다른 스레드가 그 스레드를 기다리는 "세이프포인트 지연"이 생기기도 한다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-java/unit02/stw-timeline.png" width="100%">

- **처리량(Throughput)**: 전체 실행 시간 중 GC가 아닌 애플리케이션 실행에 쓴 비율
- **지연 시간(Latency)**: 한 번의 STW가 지속되는 시간 (최대값·백분위수로 관리)
- 튜닝은 둘 사이의 균형이다. 위 그림의 Full GC 같은 긴 정지가 응답 시간 급증의 원인이다

<br>

### 6. 컬렉터별 특성과 선택 기준

| **컬렉터**     | **방식과 정지 특성**                                          | **기본 여부 · 버전**                                    |
| -------------- | ------------------------------------------------------------- | ------------------------------------------------------- |
| **Serial**     | 단일 스레드. Young Copying, Old Mark-Compact. 정지가 힙에 비례 | 프로세서 2개 미만 또는 물리 메모리 1792MB 미만이면 기본  |
| **Parallel**   | Serial을 다중 스레드로 병렬화. 전체 정지, 처리량 우선          | Java 8까지 기본                                          |
| **CMS**        | Old를 앱과 동시에 Mark-Sweep. 단편화 시 긴 Full GC             | Java 9 deprecated, **Java 14 제거**                      |
| **G1**         | 힙을 리전으로 나누고 **가비지가 많은 리전부터 수집**, 목표 정지 시간(`-XX:MaxGCPauseMillis`) 기반 | **Java 9부터 기본**                                      |
| **ZGC**        | 컬러드 포인터·로드 배리어로 거의 모든 작업을 동시 수행. 목표는 1ms 미만 정지, 힙 크기와 무관 | 기본 아님. 15 정식, 21 세대별 추가, **23 세대별이 기본**, 24 비세대 제거 |
| **Shenandoah** | ZGC와 비슷한 동시 컴팩션                                      | 15 정식. 일부 OpenJDK 빌드에서만 제공                    |

**G1의 리전 구조**

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-java/unit02/g1-regions.png" width="100%">

G1이라는 이름은 가비지 비율이 높은 리전을 먼저 수집해 목표 정지 시간 안에 최대 효과를 내는 데서 왔다. 거대 객체(리전 크기의 절반 이상)는 **연속된 리전**이 필요하다. 연속 공간을 못 찾으면 힙이 다 차기 전에 Full GC가 날 수 있어, 거대 객체 할당이 잦으면 리전 크기(`-XX:G1HeapRegionSize`)를 키운다.

> 💡 별도 설정이 없으면 공식 문서 기준으로 프로세서 2개 이상·물리 메모리 1792MB 이상인 server-class 머신에서는 **G1**, 그 외에는 Serial이 기본으로 선택된다. 실제로 무엇이 선택됐는지는 `java -XX:+PrintFlagsFinal -version | grep "Use.*GC"`로 확인한다. 저지연이 최우선이면 `-XX:+UseZGC`를 검토한다. 21에서는 세대별 ZGC를 `-XX:+ZGenerational`로 켰지만, 23부터는 기본이고 24에서 비세대 모드가 제거되어 이 옵션이 필요 없다.

<br>

### 7. System.gc()와 의도하지 않은 Full GC

`System.gc()`는 대부분의 컬렉터에서 **Full GC를 요청**하므로 애플리케이션 코드에서 직접 호출하지 않는다. 직접 호출하지 않았는데도 사용 중인 라이브러리 등에서 호출되는 경우가 있을 수 있으니, Full GC가 의심되면 GC 로그의 원인(cause)에 `System.gc()`가 찍혀 있는지 먼저 확인한다.

<br>

### 8. 흔한 함정과 실무 팁

**메모리 누수를 만드는 코드**

```java
// 안티패턴: 정적 컬렉션에 추가만 하고 제거하지 않음
private static final Map<String, Session> CACHE = new HashMap<>();

static void register(Session s) {
    CACHE.put(s.id(), s);   // 만료된 세션을 절대 지우지 않음
}
```

```java
// 개선: 상한이 있는 LRU 캐시
class LruCache<K, V> extends LinkedHashMap<K, V> {
    private final int max;

    LruCache(int max) { super(16, 0.75f, true); this.max = max; }

    @Override
    protected boolean removeEldestEntry(Map.Entry<K, V> e) {
        return size() > max;   // 상한을 넘으면 가장 오래 안 쓴 것 제거
    }
}
```

`LinkedHashMap`은 스레드 안전하지 않으므로 여러 스레드가 쓰면 동기화가 필요하다(unit08·09 참고). `ThreadLocal`을 스레드 풀에서 쓰고 `remove()`하지 않는 경우, 리스너·콜백을 등록하고 해제하지 않는 경우도 대표적인 누수 원인이다.

**GC 로그와 튜닝 순서**

```bash
java -Xlog:gc*:file=gc.log:time,uptime \
     -Xms2g -Xmx2g -XX:+UseG1GC -jar app.jar   # Java 9+ 통합 로깅
```

1. 기본 컬렉터로 **GC 로그를 먼저 수집**하고 Full GC 빈도·최대 정지 시간·Old 증가 추세를 본다
2. 누수가 의심되면 옵션 튜닝보다 **힙 덤프로 원인 객체를 찾는 것**이 먼저다
3. 그다음 힙 크기(`-Xms`=`-Xmx`로 고정해 리사이징 비용 제거), 목표 정지 시간, 컬렉터 순으로 조정한다

<br>

### 9. 정리

| **항목**             | **핵심**                                                                 |
| -------------------- | ------------------------------------------------------------------------ |
| **생존 기준**        | GC 루트에서의 도달 가능성. 참조 강도(Soft·Weak·Phantom)는 회수 시점만 다름 |
| **알고리즘 조합**    | 생존율 낮은 Young은 Copying, 높은 Old는 Mark-Sweep/Compact. Compact가 단편화를 막음 |
| **Minor vs Full GC** | Minor는 Young만 빠르게, Full은 전체를 수집하며 긴 STW                     |
| **컬렉터 선택**      | 기본 G1, 처리량 우선이면 Parallel, 저지연·대용량 힙이면 ZGC                |

- 힙·메타스페이스 구조는 unit01, 스레드 풀과 `ThreadLocal` 관리는 unit09를 함께 볼 것
