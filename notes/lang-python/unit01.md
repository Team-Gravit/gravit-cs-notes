## GIL과 동시성 모델

**GIL(Global Interpreter Lock, 전역 인터프리터 락)**은 CPython에서 한 번에 하나의 스레드만 파이썬 바이트코드를 실행하도록 강제하는 뮤텍스다. 파이썬에서 멀티스레드가 CPU 작업을 빠르게 하지 못하는 이유이자, 멀티프로세싱·asyncio 중 무엇을 선택할지 결정하는 기준이다.

<br>

### 1. GIL이 존재하는 이유

CPython은 객체마다 **레퍼런스 카운트(참조 횟수)**를 저장해 메모리를 관리한다(unit02 참고). 여러 스레드가 같은 객체의 카운트를 동시에 증감하면 경쟁 조건(Race Condition)이 생겨 객체가 너무 일찍 해제되거나 영원히 남을 수 있다.

| **보호 방식** | **장점** | **단점** |
| --- | --- | --- |
| **객체마다 락** | 병렬 실행 가능 | 락 획득·해제 비용, 데드락 위험 |
| **인터프리터 전체에 락 하나 (GIL)** | 단일 스레드 빠름, C 확장 작성 단순 | **멀티코어 병렬성 포기** |

> 💡 GIL은 파이썬 언어 명세가 아니라 **CPython 구현체의 선택**이다. Jython·IronPython에는 GIL이 없고, PyPy에는 있다. 면접에서 "파이썬은 GIL 때문에…"라고 답할 때 "CPython 기준"이라고 한정하면 정확하다.

<br>

### 2. GIL의 동작 방식

스레드는 GIL을 얻어야 바이트코드를 실행한다. GIL이 넘어가는 경로는 두 가지다.

| **경로** | **언제** | **누가 결정** |
| --- | --- | --- |
| **강제 전환** | 대기 스레드가 switch interval(이상적인 타임슬라이스 길이, 기본 5ms, `sys.setswitchinterval`) 동안 GIL을 못 받으면 보유 스레드에 반납을 요청 | 요청은 인터프리터, 누가 받을지는 **OS** |
| **자발적 반납** | 파일 읽기·소켓 대기·`time.sleep` 같은 블로킹 I/O 직전 | 스레드 스스로 |

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-python/unit01/gil-handoff.png" width="100%">

그림에서 ②~④를 보면, 두 스레드가 서로 다른 코어에 있어도 바이트코드를 실행하는 쪽은 한 번에 하나다. 전환은 일반적으로 바이트코드 명령 사이에서 일어난다.

**CPU 바운드 vs I/O 바운드**

| **작업 유형**    | **특징**                          | **GIL의 영향**                                   | **멀티스레드 효과** |
| ---------------- | --------------------------------- | ------------------------------------------------ | ------------------- |
| **CPU 바운드**   | 연산이 대부분 (수치 계산, 파싱)   | 스레드가 GIL을 두고 경쟁 → 사실상 직렬 실행      | **없음, 오히려 느려질 수 있음** |
| **I/O 바운드**   | 네트워크·디스크 대기가 대부분     | I/O 대기 중 GIL 반납 → 다른 스레드가 실행        | **있음**            |

```python
import threading, time

def cpu_task(n):
    total = 0
    for i in range(n):
        total += i * i
    return total

N = 10_000_000

start = time.perf_counter()
cpu_task(N); cpu_task(N)
print(f"순차 실행: {time.perf_counter() - start:.2f}s")

start = time.perf_counter()
ts = [threading.Thread(target=cpu_task, args=(N,)) for _ in range(2)]
for t in ts: t.start()
for t in ts: t.join()
print(f"스레드 2개: {time.perf_counter() - start:.2f}s")  # 순차와 비슷하거나 더 느림
```

<br>

### 2-1. 멀티코어에서 GIL 경합이 성능을 더 깎는 경우

코어가 늘면 병렬로 빨라질 것 같지만, GIL 때문에 코어는 놀고 **GIL을 넘기는 비용만 늘어난다.**

| **상황** | **왜 느려지나** | **증상** |
| --- | --- | --- |
| **CPU 스레드끼리 경합** | 대기 스레드가 interval마다 반납을 요청하고, 보유 스레드는 GIL을 넘긴 뒤 다시 되찾아야 함. 전환 비용만 추가됨 | 스레드 수를 늘릴수록 순차 실행보다 느려짐 |
| **CPU 스레드 + I/O 스레드 (convoy effect)** | I/O 스레드는 I/O 호출마다 GIL을 놓는다. I/O가 바로 끝나도 CPU 스레드가 GIL을 놓아 줄 때까지(최대 interval) 기다려야 함 | I/O 호출이 많을수록, CPU 스레드가 많을수록 응답 지연이 쌓임 |

두 번째가 CPython 3.2의 새 GIL에서 보고된 convoy effect다([bpo-7946](https://www.python.org/pipermail/new-bugs-announce/2010-February/006827.html)). 같은 프로세스에 CPU 스레드를 섞어 두면 I/O 스레드의 지연이 커지므로, 둘을 프로세스로 분리하는 편이 낫다.

> ⚠️ CPU 바운드 작업을 스레드로 나누면 GIL 경합과 전환 비용이 더해져 **단일 스레드보다 느려지는 경우**가 흔하다. "스레드를 늘렸는데 왜 느려졌나"는 GIL을 이해했는지 묻는 대표 질문이다.

<br>

### 3. GIL이 있어도 스레드 안전하지 않은 이유

GIL은 **바이트코드 명령 하나 단위**로 원자성을 보장할 뿐, 파이썬 코드 한 줄을 원자적으로 만들지 않는다. `count += 1`은 읽기 → 더하기 → 저장의 여러 바이트코드로 나뉘므로 중간에 스레드가 전환될 수 있다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-python/unit01/race-interleaving.png" width="100%">

①에서 A가 읽은 직후 전환되면, B도 같은 값 0을 읽는다. 둘 다 0+1을 저장하므로 갱신 하나가 사라진다.

```python
import threading

count = 0
lock = threading.Lock()

def unsafe():
    global count
    for _ in range(100_000):
        count += 1          # 읽기-수정-쓰기 사이에 전환 가능 → 값 유실

def safe():
    global count
    for _ in range(100_000):
        with lock:          # 임계 구역을 명시적으로 보호
            count += 1
```

**어디까지 원자적인가** — 공식 FAQ는 "바이트코드 하나와 그 아래 C 구현은 원자적"이라는 기준으로 목록을 든다.

| **구분** | **연산** | **이유** |
| --- | --- | --- |
| **원자적** | `L.append(x)`, `x = L.pop()`, `L.sort()`, `D[x] = y` | 단일 C 호출 |
| **원자적이지 않음** | `i = i + 1`, `L.append(L[-1])`, `D[x] = D[x] + 1` | 읽고 판단해서 쓰는 복합 연산 |

단, 이 목록은 **내장 타입의 단순 연산**을 대상으로 한다. FAQ에 따르면 다른 객체를 교체하는 연산은 그 객체의 참조 카운트가 0이 될 때 `__del__`을 호출할 수 있어 결과에 영향을 줄 수 있고, 확신이 없으면 뮤텍스를 쓰라고 권한다. 키나 원소가 파이썬으로 작성한 `__hash__`·`__eq__`를 가진 경우도 그 코드가 실행되는 도중 전환될 수 있다고 볼 수 있다(FAQ의 원자성 기준에서 추론한 것이다). 복합 연산은 `Lock`·`RLock`·`queue.Queue` 등으로 보호한다(락의 일반 원리는 operating-system unit08 참고).

<br>

### 4. 동시성 도구 세 가지

### 4-1. threading — I/O 대기를 겹치기

- 스레드 생성 비용이 낮고 메모리를 공유하므로 데이터 전달이 쉬움
- I/O 대기 중 GIL을 반납하므로 **네트워크 요청 수십 개 병행** 같은 상황에 적합함
- 고수준 API인 `concurrent.futures.ThreadPoolExecutor`로 풀을 관리함(6절)

<br>

### 4-2. multiprocessing — GIL을 우회해 진짜 병렬 실행

프로세스마다 **독립된 인터프리터와 GIL**을 가지므로 CPU 코어를 모두 활용할 수 있다.

```python
from concurrent.futures import ProcessPoolExecutor

def cpu_task(n):
    return sum(i * i for i in range(n))

if __name__ == "__main__":            # 자식 프로세스가 모듈을 재import하므로 필수
    with ProcessPoolExecutor() as pool:
        results = list(pool.map(cpu_task, [10_000_000] * 4))
    print(results)
```

- 인자와 반환값은 **pickle로 직렬화**되어 프로세스 간에 복사되므로 큰 데이터를 자주 주고받으면 오히려 느려짐
- 프로세스 생성·메모리 비용이 스레드보다 훨씬 큼

| **시작 방식** | **동작** | **기본값인 곳** |
| --- | --- | --- |
| **spawn** | 새 인터프리터를 띄워 모듈을 import | Windows, macOS |
| **forkserver** | 별도 서버 프로세스가 자식을 fork | **3.14부터 Linux 등 macOS를 제외한 Unix** |
| **fork** | 부모 메모리를 그대로 복제 | 3.13까지 Unix (3.14부터는 어느 OS에서도 기본값 아님) |

> ⚠️ `spawn`·`forkserver`에서는 자식이 메인 모듈을 import하므로, `if __name__ == "__main__":` 가드가 없으면 자식이 다시 프로세스를 만들려다 `RuntimeError`로 실패한다. 같은 이유로 REPL이나 람다로 정의한 함수는 `ProcessPoolExecutor`에 넘길 수 없다. (3.12부터는 멀티스레드 상태에서 `fork`를 쓰면 경고가 발생한다.)

<br>

### 4-3. asyncio — 단일 스레드 협력적 동시성

이벤트 루프 하나가 **코루틴을 번갈아 실행**하며, `await` 지점에서만 제어권을 넘긴다. 스레드가 하나이므로 GIL 경합·락이 거의 필요 없고, 수천 개의 동시 연결을 적은 메모리로 처리할 수 있다.

```python
import asyncio

async def fetch(i):
    await asyncio.sleep(1)          # 실제로는 aiohttp 등 비동기 I/O
    return i

async def main():
    results = await asyncio.gather(*(fetch(i) for i in range(1000)))
    print(len(results))             # 약 1초 만에 1000개 완료

asyncio.run(main())
```

> ⚠️ **블로킹 호출 금지**: 코루틴 안에서 `time.sleep`, `requests.get` 같은 동기 함수를 호출하면 이벤트 루프 전체가 멈춘다. 불가피하면 `await asyncio.to_thread(func)`로 스레드에 위임한다.

<br>

### 5. 선택 기준 비교

| **항목**          | **threading**            | **multiprocessing**       | **asyncio**                     |
| ----------------- | ------------------------ | ------------------------- | ------------------------------- |
| **적합한 작업**   | **I/O 바운드**(소규모)   | **CPU 바운드**            | **I/O 바운드**(대규모 연결)     |
| **병렬성**        | 없음 (GIL)               | **있음** (코어 수만큼)    | 없음 (단일 스레드)              |
| **메모리 공유**   | 공유 (락 필요)           | 독립 (IPC·pickle 필요)    | 공유 (락 거의 불필요)           |
| **전환 방식**     | 선점형 (인터프리터 결정) | OS 스케줄링               | **협력형** (`await` 지점)       |
| **라이브러리 요구** | 기존 동기 코드 그대로  | 함수가 pickle 가능해야 함 | **비동기 지원 라이브러리 필요** |
| **비용**          | 낮음                     | 높음                      | 매우 낮음                       |

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/lang-python/unit01/concurrency-choice.png" width="100%">

<br>

### 5-1. 스레드로 병렬화되는 작업과 안 되는 작업

기준은 하나다. **시간의 대부분을 GIL 없이 보내는가.** GIL을 쥔 채 파이썬 바이트코드를 도는 작업은 직렬이고, GIL을 놓은 채 대기하거나 C 코드를 도는 작업은 스레드로 겹친다.

| **작업** | **GIL** | **스레드 효과** |
| --- | --- | --- |
| **순수 파이썬 루프·객체 연산** | 계속 보유 | 없음 |
| **파일·소켓 I/O, `sleep`** | 대기 중 반납 | 대기 시간이 겹침 |
| **`zlib` 압축, `hashlib` 해시** | 연산 중 반납 | 여러 코어를 실제로 사용 |
| **NumPy 같은 C 확장의 큰 연산** | 연산 중 해제 | 여러 코어를 실제로 사용 |

`zlib`·`hashlib`이 연산 중 GIL을 놓는다는 점은 C API 문서에 명시되어 있다.

C 확장은 오래 걸리는 연산 동안 GIL을 해제한다. 단, GIL 없이는 파이썬 객체를 만질 수 없으므로(레퍼런스 카운트가 깨진다, 1절) 해제 구간에서는 순수 C 데이터만 다룬다.

<br>

### 5-2. CPU 병목 진단과 대안 선택

"스레드를 늘렸는데 안 빨라진다"면 먼저 병목이 CPU인지 대기인지 가른다. 벽시계 시간(`perf_counter`)과 CPU 시간(`process_time`)을 같이 재면 된다.

```python
import time

w0, c0 = time.perf_counter(), time.process_time()
work()
wall, cpu = time.perf_counter() - w0, time.process_time() - c0
print(f"wall={wall:.2f}s cpu={cpu:.2f}s")
# cpu ≈ wall → CPU 바운드 / cpu ≪ wall → 대기(I/O) 바운드
```

CPU 바운드로 판명되면 `cProfile`로 시간을 쓰는 함수를 찾고, 병목의 모양에 맞춰 대안을 고른다.

| **병목 모양** | **대안** | **이유** |
| --- | --- | --- |
| **독립적인 작업이 많은 순수 파이썬 연산** | `ProcessPoolExecutor` | 프로세스마다 GIL이 따로 있음 |
| **큰 배열의 수치 연산** | NumPy 벡터화 | 파이썬 루프가 C 루프로 바뀌고 GIL도 해제됨 |
| **핫 루프 하나** | C·Cython·Rust 확장으로 이식 | 해당 구간만 GIL을 놓고 실행 |
| **대기가 대부분** | `asyncio` / `threading` | 병렬이 아니라 대기 겹치기가 목적 |

> 💡 프로세스로 쪼갤 때는 작업 하나가 **pickle 복사 비용보다 충분히 오래 걸려야** 이득이다. 작은 작업을 수없이 넘기면 직렬화 비용이 연산을 앞선다.

<br>

### 6. concurrent.futures — 스레드 풀과 프로세스 풀

`ThreadPoolExecutor`와 `ProcessPoolExecutor`는 모두 `Executor`의 서브클래스라서 **같은 인터페이스**(`submit` → `Future`, `map`, `with` 문)를 쓴다. 풀 클래스만 바꾸면 코드가 그대로 돈다. 다른 점은 실행 단위(스레드 vs 프로세스)이고, 나머지 제약은 거기서 나온다.

| **항목** | **ThreadPoolExecutor** | **ProcessPoolExecutor** |
| --- | --- | --- |
| **실행 단위** | 스레드 (GIL 공유) | 프로세스 (GIL 독립) |
| **인자·결과 전달** | 메모리 공유, 복사 없음 | pickle 직렬화 (함수·인자가 pickle 가능해야 함) |
| **적합한 작업** | I/O 바운드, GIL을 놓는 C 연산 | CPU 바운드 |
| **기본 `max_workers`** | `min(32, (CPU 수 or 1) + 4)` | CPU 수 (Windows는 최대 61) |

기본값의 CPU 수는 3.13부터 `os.process_cpu_count()` 기준이다(그 전에는 `os.cpu_count()`).

**예외와 비정상 종료**

- 워커 안에서 예외가 나면 풀은 죽지 않는다. 예외가 `Future`에 담겨 **`future.result()`를 호출할 때 같은 예외로 다시 발생**한다(`map`은 해당 값을 꺼낼 때)
- 워커 프로세스가 외부에서 kill되는 등 **비정상 종료**하면 `BrokenProcessPool`이 발생한다. 3.3 이전에는 동작이 정의되지 않아 멈추기도 했다
- `BrokenProcessPool`이 난 풀은 더 쓸 수 없으므로 새 풀을 만들어 실패한 작업만 다시 제출한다

```python
from concurrent.futures import ProcessPoolExecutor, as_completed
from concurrent.futures.process import BrokenProcessPool

with ProcessPoolExecutor(max_workers=4) as pool:
    futs = {pool.submit(job, x): x for x in items}
    for f in as_completed(futs):
        try:
            print(futs[f], f.result())
        except BrokenProcessPool:
            print("워커가 비정상 종료 → 풀을 새로 만들어 재시도")
            break
        except Exception as e:             # 작업 코드가 던진 예외
            print(futs[f], "실패:", e)
```

**worker 수 정하기**

| **작업** | **시작값** | **너무 많으면** | **너무 적으면** |
| --- | --- | --- | --- |
| **CPU 바운드** | 코어 수 | 전환 비용과 프로세스 메모리만 늘고 빨라지지 않음 | 코어가 놂 |
| **I/O 바운드** | 코어 수 × (1 + 대기 시간 / 계산 시간) 정도의 어림값 | 스레드 메모리, 상대 서버·DB의 동시 연결 한도 초과 | 대기 시간이 겹치지 않아 처리량 저하 |

어림값에서 출발해 **워커를 늘려 가며 처리량을 직접 재고**, 처리량이 더 오르지 않거나 외부 한도(DB 커넥션 풀 크기 등)에 닿는 지점을 상한으로 잡는다.

<br>

### 7. GIL의 미래

- **3.12 (PEP 684)** — 서브인터프리터마다 독립 GIL. C API 수준에서만 쓸 수 있었다
- **3.13 (PEP 703)** — **free-threaded 빌드(실험적)**. `python3.13t`로 GIL 없이 실행하고 `sys._is_gil_enabled()`로 확인한다
- **3.14 (PEP 779·734)** — free-threaded 빌드가 공식 지원으로 승격되었고, `concurrent.interpreters` 모듈과 `InterpreterPoolExecutor`로 서브인터프리터를 파이썬에서 직접 쓸 수 있다

free-threaded 빌드는 **별도로 컴파일된 인터프리터**이며 기본 배포판에서는 GIL이 여전히 켜져 있다. GIL을 없애려면 레퍼런스 카운팅 등을 스레드 안전하게 바꿔야 하므로 3.14 기준 **단일 스레드 성능이 5~10% 낮아지고**, 호환되지 않는 C 확장이 아직 많다.

<br>

### 8. 면접·실무 체크포인트

| **질문**                                              | **핵심 답변**                                                                 |
| ----------------------------------------------------- | ----------------------------------------------------------------------------- |
| **GIL이 뭔가요?**                                     | CPython에서 한 번에 한 스레드만 바이트코드를 실행하게 하는 락. 레퍼런스 카운팅 보호 목적 |
| **멀티스레드로 CPU 작업이 빨라지지 않는 이유는?**     | 스레드가 GIL을 두고 경쟁해 사실상 직렬 실행, 전환 비용까지 추가됨               |
| **그럼 스레드는 언제 쓰나요?**                        | GIL을 놓고 대기하거나 C 코드를 도는 작업: **I/O 바운드**, zlib·NumPy 같은 연산  |
| **GIL이 있으면 락이 필요 없나요?**                    | 아니다. `+=` 같은 복합 연산은 바이트코드 여러 개라 중간 전환이 가능함          |
| **multiprocessing 주의점은?**                         | pickle 직렬화 비용, `__main__` 가드, OS별 시작 방식 차이                        |
| **asyncio와 스레드의 차이는?**                        | 협력형 vs 선점형. asyncio는 `await`에서만 전환되며 블로킹 호출 시 루프 정지    |
| **C 확장에서 GIL을 놓을 때 주의점은?**                | 해제 구간에서는 파이썬 객체·C API 금지. 데이터는 구간 밖에서 꺼내고 넣는다      |
| **3.13 free-threaded 빌드란?**                        | GIL을 제거한 실험적 별도 빌드(3.14부터 공식 지원). 기본 빌드는 여전히 GIL 사용  |
