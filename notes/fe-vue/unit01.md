## 반응성 시스템 원리

Vue의 **반응성(Reactivity)**은 상태가 바뀌면 그 상태를 사용하는 화면·계산값이 자동으로 갱신되는 메커니즘이다. Vue 2는 `Object.defineProperty`, Vue 3는 `Proxy`로 이를 구현하는데, 두 방식의 차이가 곧 "어떤 변경을 감지할 수 있는가"의 차이로 이어지므로 원리를 정확히 이해해야 한다.

<br>

### 1. 반응성이란 무엇인가

일반 JavaScript에서는 변수를 바꿔도 그 변수로 계산한 값은 자동으로 다시 계산되지 않는다.

```typescript
let a = 1
let b = 2
let sum = a + b   // 3
a = 10
console.log(sum)  // 여전히 3 — a의 변경을 sum이 모른다
```

Vue는 이 문제를 **"누가 이 값을 읽었는지 기록하고(추적), 값이 바뀌면 기록된 쪽을 다시 실행한다(트리거)"**는 두 단계로 해결한다. 이 기록·재실행의 단위가 **이펙트(effect)**이며, 컴포넌트 렌더 함수·`computed`·`watch`가 모두 이펙트다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/fe-vue/unit01/track-trigger.png" width="100%">

그림에서 두 화살표의 방향을 보면 된다. ①은 이펙트가 상태를 **읽는** 순간(이때 기록), ②는 누군가 상태를 **쓰는** 순간(이때 기록된 이펙트를 재실행)이다. 재실행된 이펙트는 다시 읽으면서 의존성을 새로 기록한다.

> 💡 핵심은 "읽는 순간과 쓰는 순간을 가로챌 수 있어야 한다"는 점이다. 읽기를 가로채지 못하면 누가 의존하는지 알 수 없고, 쓰기를 가로채지 못하면 언제 갱신할지 알 수 없다. 두 버전의 차이는 **이 가로채기를 어떤 언어 기능으로 하느냐**에서 갈린다.

<br>

### 2. Vue 2 — Object.defineProperty 기반

Vue 2는 `data()`가 반환한 객체의 **모든 속성을 순회하며** 각 속성을 getter/setter로 바꿔 끼운다. getter에서 의존성을 수집하고, setter에서 갱신을 알린다.

```javascript
// Vue 2 반응성의 핵심을 단순화한 코드
function defineReactive(obj, key) {
  let value = obj[key]
  const dep = new Dep()           // 이 속성을 구독하는 이펙트 목록
  Object.defineProperty(obj, key, {
    get() {
      dep.depend()                // 현재 실행 중인 이펙트를 구독자로 등록
      return value
    },
    set(newValue) {
      if (newValue === value) return
      value = newValue
      dep.notify()                // 구독자 전부 재실행
    },
  })
}
```

getter/setter는 **초기화 시점에 존재하던 속성**에만 붙는다. 나중에 생긴 속성, 배열의 인덱스, 배열의 `length`에는 붙지 않는다. Vue 2의 `observe()`는 배열과 일반 객체만 대상으로 삼으므로 `Map`·`Set`도 반응형이 되지 않는다. 여기서 아래 감지 한계가 나온다.

| **변경 유형**                        | **Vue 2 감지** | **우회 방법**                      |
| ------------------------------------ | -------------- | ---------------------------------- |
| 기존 속성 값 변경                    | **감지**       | -                                  |
| **새 속성 추가** `obj.newKey = 1`    | 감지 불가      | `Vue.set(obj, 'newKey', 1)`        |
| **속성 삭제** `delete obj.key`       | 감지 불가      | `Vue.delete(obj, 'key')`           |
| **배열 인덱스 대입** `arr[0] = x`    | 감지 불가      | `Vue.set(arr, 0, x)` 또는 `splice` |
| **배열 길이 변경** `arr.length = 0`  | 감지 불가      | `arr.splice(0)`                    |
| `Map`·`Set`                          | 반응형 아님    | 일반 객체·배열로 대체              |

배열은 인덱스마다 getter/setter를 붙이는 대신, 배열 객체의 프로토타입을 Vue가 만든 메서드 묶음으로 바꿔 끼워 `push`·`splice` 같은 변경 메서드를 감지한다. 항목이 객체이면 그 객체의 속성은 반응형이 되지만, 인덱스 자리 자체는 감시하지 않는다. 그래서 "메서드는 되고 인덱스 대입은 안 되는" 비대칭이 생겼다.

```
items = ['a', 'b']          (Vue 2 data)
items[0] = 'z'              → 값은 ['z','b'], 화면은 그대로 (인덱스에 setter 없음)
items.splice(0, 1, 'z')     → 같은 결과, 화면 갱신 (패치된 메서드가 알림)
```

> ⚠️ Vue 2에서 `this.user.age = 20`처럼 **`data`에 선언하지 않은 속성**을 추가하면 화면이 갱신되지 않는다. `data`에 미리 선언하거나 `this.$set`을 써야 한다.

<br>

### 3. Vue 3 — Proxy 기반

Vue 3는 객체를 하나씩 변환하는 대신, 객체 전체를 감싸는 **Proxy**를 만든다. Proxy는 속성 읽기·쓰기·추가·삭제·`in` 연산·순회를 **트랩(trap)**으로 가로챌 수 있어, 속성 목록을 미리 알 필요가 없다. Vue 3의 `reactive`는 `get`·`set`·`deleteProperty`·`has`·`ownKeys` 트랩을 구현한다. 아래 코드는 이 중 세 개만 남긴 단순화 버전이다.

```typescript
// Vue 3 reactive()의 핵심을 단순화한 코드
function reactive<T extends object>(target: T): T {
  return new Proxy(target, {
    get(obj, key, receiver) {
      track(obj, key)                              // 의존성 기록
      const result = Reflect.get(obj, key, receiver)
      return typeof result === 'object' && result !== null
        ? reactive(result)                         // 중첩 객체는 접근 시점에 지연 변환
        : result
    },
    set(obj, key, value, receiver) {
      const oldValue = (obj as any)[key]
      const ok = Reflect.set(obj, key, value, receiver)
      if (oldValue !== value) trigger(obj, key)    // 새 속성 추가도 여기서 잡힘
      return ok
    },
    deleteProperty(obj, key) {
      const ok = Reflect.deleteProperty(obj, key)
      trigger(obj, key)                            // 삭제도 감지
      return ok
    },
  })
}
```

<br>

### 4. 두 방식의 비교

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/fe-vue/unit01/defineproperty-vs-proxy.png" width="100%">

위쪽 `c`처럼 나중에 생긴 속성은 getter/setter가 없어 놓치고, 아래쪽 Proxy는 모든 접근이 트랩을 지나므로 놓치지 않는다.

| **항목**               | **Vue 2 (`Object.defineProperty`)**     | **Vue 3 (`Proxy`)**                |
| ---------------------- | --------------------------------------- | ---------------------------------- |
| **감지 단위**          | 개별 속성                               | **객체 전체**                      |
| **속성 추가·삭제**     | 감지 불가 (`Vue.set`/`Vue.delete` 필요) | **감지**                           |
| **배열 인덱스·length** | 감지 불가 (메서드만 패치)               | **감지**                           |
| **Map·Set**            | 반응형 아님                             | **지원** (전용 핸들러, 6절)        |
| **초기화 비용**        | 전체 트리 재귀 변환 (즉시)              | 접근 시점 지연 변환                |
| **원시값 반응성**      | `data`의 속성으로 가능 (2.7은 `ref`도 지원)| `ref`로 감쌈 (unit02 참고)         |
| **원본 객체와의 관계** | 원본 자체를 변경 (동일 객체)            | **원본과 다른 Proxy 객체**를 반환  |
| **브라우저 지원**      | 레거시 브라우저 지원 가능               | **IE 미지원**                      |

Vue 3에서는 새 속성 추가·삭제를 별도 API 없이 감지하므로, Vue 2의 우회 API인 `Vue.set`·`Vue.delete`는 사라졌다. `obj.newKey = 1`과 `delete obj.key`를 그대로 쓰면 된다.

Vue 3 공식 FAQ는 Vue 3가 폴리필할 수 없는 ES2016 기능에 의존해 IE를 지원하지 않는다고 설명하며, 레거시 브라우저가 필요하면 Vue 2를 쓰라고 안내한다.
<br>

### 5. Proxy 방식의 함정

Proxy가 만능은 아니다. "원본과 다른 객체를 반환한다", "가로채지 않는 값이 있다"에서 새로운 종류의 실수가 생긴다.

<br>

### 5-1. 흔한 오해와 실제

| **오해**                           | **실제**                                                          | **대응**                       |
| ---------------------------------- | ----------------------------------------------------------------- | ------------------------------ |
| 원본 객체를 바꿔도 반응한다        | `reactive()`가 돌려준 **Proxy만** 트랩을 지난다. 원본 수정은 무시 | 항상 반환값만 사용             |
| Proxy니까 모든 값이 감지된다       | Proxy가 되지 않는 값이 있다 (5-2)                                 | `markRaw`·`freeze` 의도 확인   |
| 구조 분해해도 반응성이 유지된다    | 원시값을 꺼내는 순간 트랩 밖이다                                  | `toRefs` (unit02 참고)         |
| 비동기 콜백 안에서 읽어도 추적된다 | 이펙트 실행이 끝난 뒤에는 추적하지 않는다 (7절)                   | `await` 전에 읽기              |

```typescript
import { reactive } from 'vue'

const raw = { count: 0 }
const state = reactive(raw)

console.log(state === raw)   // false — 서로 다른 객체
raw.count++                  // 원본을 직접 바꾸면 추적되지 않음 → 화면 갱신 없음
state.count++                // Proxy를 통해 바꿔야 감지됨
```

<br>

### 5-2. 반응형으로 만들지 않는 값

`reactive()`는 `Object`·`Array`와 `Map`·`Set`·`WeakMap`·`WeakSet`만 Proxy로 감싼다. 그 밖의 타입(예: `Date`)은 그대로 반환하고, 아래 두 경우도 감싸지 않는다.

| **방법**       | **효과**                                                         | **용도**                                  |
| -------------- | ---------------------------------------------------------------- | ----------------------------------------- |
| `markRaw(obj)` | 그 객체를 Proxy로 만들지 않음 (루트 수준에서만 유효)             | 차트·지도 라이브러리 인스턴스             |
| `Object.freeze` | 확장 불가 객체는 Proxy 없이 그대로 반환                         | 변하지 않는 대형 상수 데이터              |

> ⚠️ `markRaw`의 제외는 **루트 수준**에서만 적용된다. 표시하지 않은 객체 안에 중첩해 넣었다가 다시 꺼내면 Proxy 버전이 돌아와 정체성(`===`) 문제가 생길 수 있다. Proxy가 아닌 원본이 필요하면 `toRaw()`로 꺼낸다.

**큰 데이터가 느려지는 이유**: `reactive`는 중첩 객체를 접근할 때마다 깊게 Proxy로 감싸고 속성 읽기마다 `track`을 하므로, 수천 개 객체의 목록이면 이 비용이 쌓인다. 읽기 전용이면 `Object.freeze`, 라이브러리 인스턴스면 `markRaw`로 Proxy 변환을 피하고, 통째로 교체하는 큰 목록이면 `.value` 교체만 추적하는 `shallowRef`를 쓴다(unit02 참고).

> ⚠️ 반응형 객체를 `structuredClone`에 그대로 넘기면 Proxy를 복제하지 못해 오류가 난다. `JSON.stringify`는 결과는 맞지만 추적 오버헤드가 생기고, 서드파티 라이브러리는 Proxy 때문에 예기치 않게 동작할 수 있다. 이럴 때는 `toRaw()`로 원본을 꺼내 넘긴다(`structuredClone(toRaw(state))`). 공식 문서는 `toRaw`를 추적 없이 읽거나 변경 알림 없이 쓰는 탈출구로 설명하며, 원본 참조를 오래 들고 있지 말라고 권한다.

<br>

### 6. 배열과 컬렉션

Vue 3에서 `arr[0] = x`, `arr.length = 0`, `arr.push(x)`는 모두 Proxy의 `set` 트랩을 지나므로 감지된다. 다만 배열 메서드는 내부에서 인덱스와 `length`를 읽고 쓰기 때문에, Vue가 일부 메서드를 **감싸서** 두 가지 문제를 처리한다.

| **메서드**                          | **Vue의 처리**                                              | **이유**                                  |
| ----------------------------------- | ----------------------------------------------------------- | ----------------------------------------- |
| `push` `pop` `shift` `unshift` `splice` | 실행 동안 **추적을 일시 중지**                          | `length` 읽기·쓰기로 인한 무한 루프 방지  |
| `includes` `indexOf` `lastIndexOf`  | 먼저 받은 인자로 검색, 실패하면 **원본 값으로 재검색**      | 원본 ≠ Proxy 때문에 찾지 못하는 경우 방지 |

**무한 루프**: 이펙트 A와 B가 같은 배열에 `push`한다고 하자. `push`가 `length`를 읽는 순간 A가 `length`를 구독하고, B의 `push`가 `length`를 쓰면 A가 재실행된다. A의 `push`는 다시 B를 깨우므로 서로 끝없이 호출한다. 변경 메서드 안에서는 추적을 멈춰 이 구독 자체가 생기지 않게 한다.

**검색 실패**: 배열이 `reactive`이면 `list[0]`처럼 꺼낸 객체는 Proxy다. Vue는 `includes`·`indexOf`·`lastIndexOf`를 감싸 원본 배열(`toRaw`)에서 검색하므로 원본 객체 `raw`로 `includes(raw)`를 불러도 찾는다. 인자가 Proxy인 경우(예: `includes(list[0])`)에는 못 찾으면 원본 값으로 다시 검색한다. 하지만 `find(x => x === raw)`처럼 직접 비교하는 코드는 감싸지 못하므로 Proxy와 원본의 `===` 불일치 함정에 빠진다.

```typescript
const raw = { id: 1 }
const list = reactive([raw])

list.includes(raw)            // true  — Vue가 원본 배열에서 검색
list.includes(list[0])        // true  — 인자가 Proxy면 원본 값으로 재검색
list.find(x => x === raw)     // undefined — x는 Proxy, raw는 원본
```

**Map·Set**: Vue 3는 이 타입들을 일반 객체·배열과 다른 **컬렉션 타입**으로 분류해 전용 핸들러로 처리한다. 일반 객체처럼 속성 읽기·쓰기를 가로채는 방식이 아니라 `map.set(k, v)`·`set.add(v)` 같은 메서드 호출을 가로채는 방식이다. Vue 2에서는 반응형이 아니었으므로, Vue 3에서 컬렉션을 상태로 쓸 때는 항상 이 메서드들로 변경한다.

<br>

### 7. 이펙트의 추적 범위와 수명

**추적은 이펙트가 동기적으로 실행되는 동안만 일어난다.** 이펙트는 실행 직전에 자신을 "현재 이펙트"로 지정하고, 그동안 일어난 읽기만 기록한다. 그래서 `await` 뒤에서 읽은 값은 의존성이 되지 않는다.

```typescript
watchEffect(async () => {
  const id = userId.value                      // await 전 → 추적됨
  const res = await fetch(`/api/users/${id}`)
  console.log(filter.value)                    // await 후 → 추적되지 않음
})
```

Vue 공식 문서도 `watchEffect`는 동기 실행 중에만 추적하며, 비동기 콜백이면 첫 `await` 전에 읽은 속성만 추적된다고 설명한다. 필요한 값은 `await` 전에 모두 읽어 둔다.

**이펙트의 수명**은 누가 만들었는지에 달려 있다.

| **생성 위치**                             | **정리**                                                    |
| ----------------------------------------- | ----------------------------------------------------------- |
| `setup()`·`<script setup>` 안에서 동기 생성 | 컴포넌트에 묶여 **언마운트 시 자동 정지**                 |
| 비동기 콜백 안에서 생성                   | 컴포넌트에 묶이지 않아 **반환된 정지 함수를 직접 호출**해야 함 |

공식 문서가 직접 다루는 경우는 위 두 가지다. 컴포넌트 밖(전역 스토어 등)에서 만든 이펙트도 소유 컴포넌트가 없으므로 같은 방식으로 직접 정지해야 한다고 보는 것은 같은 원리에서 나온 추론이다.

정리하지 않은 이펙트는 상태가 가진 구독자 목록(`WeakMap<대상, Map<키, Set<이펙트>>>`)에 계속 남는다. 상태가 전역처럼 오래 살면 이펙트와 그 클로저가 잡고 있는 값도 해제되지 않아 **메모리 누수**가 된다. 여러 이펙트를 한 번에 정리하려면 `effectScope()`로 묶는다.

```typescript
const scope = effectScope()
scope.run(() => {
  watchEffect(() => console.log(count.value))
  onScopeDispose(() => console.log('정리'))   // scope.stop() 때 호출
})
scope.stop()   // scope 안의 이펙트 전부 정지
```

> 💡 컴포넌트의 `setup()`도 이펙트 스코프 안에서 실행되므로 `onScopeDispose`는 컴포저블에서 `onUnmounted` 대신 쓸 수 있다. 감시 콜백 안에서 타이머·요청을 정리하는 `onWatcherCleanup`은 unit03에서 다룬다.

<br>

### 8. 갱신은 언제 일어나는가 — 배칭

Vue는 상태가 바뀔 때마다 즉시 렌더링하지 않는다. 같은 틱(tick) 안에서 일어난 변경을 **큐에 모아 한 번만** 렌더링한다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/fe-vue/unit01/batching-queue.png" width="100%">

변경이 세 번이어도 큐에는 같은 렌더 이펙트가 한 번만 올라간다. 이 큐는 `Promise.resolve().then(flushJobs)`로 예약되므로, 동기 코드가 모두 끝난 뒤 **마이크로태스크에서 렌더가 1회** 실행된다(Vue 3 스케줄러 소스). 그래서 갱신된 DOM을 읽으려면 `nextTick`을 기다려야 한다(unit07 참고).

> 💡 Vue 3.4부터 `computed`를 읽는 `watchEffect` 콜백은 computed 결과가 실제로 바뀐 경우에만 실행된다(공식 3.4 릴리스 글). `computed`의 규칙은 unit03에서 다룬다.

<br>

### 9. 면접·실무 체크포인트

| **질문**                                              | **핵심 답변**                                                                                 |
| ----------------------------------------------------- | --------------------------------------------------------------------------------------------- |
| **Vue의 반응성은 어떻게 동작하는가?**                 | 읽기 시 의존성을 **추적(track)**하고, 쓰기 시 등록된 이펙트를 **트리거(trigger)**해 재실행함  |
| **Vue 2와 Vue 3의 반응성 차이는?**                    | Vue 2는 `defineProperty`로 **속성 단위**, Vue 3는 `Proxy`로 **객체 전체**를 가로챔            |
| **Vue 2에서 배열 인덱스 대입이 감지되지 않는 이유는?** | 인덱스에 getter/setter가 없고, 변경 메서드만 프로토타입 패치로 처리했기 때문                  |
| **Vue 3에서 반응성이 끊기는 대표 상황은?**            | **원본 객체 직접 수정**, **구조 분해·재할당**, `markRaw`·동결 객체, `await` 뒤의 읽기          |
| **`push` 같은 메서드에서 무한 루프를 어떻게 막는가?** | 변경 메서드 실행 중 **추적을 일시 중지**해 `length` 구독이 생기지 않게 함                     |
| **reactive 배열에서 `includes(raw)`가 되는 이유는?**  | Vue가 **원본 배열에서 검색**하고, 인자가 Proxy이면 실패 시 **원본 값으로 재검색**하도록 감쌌기 때문 |
| **컴포넌트 밖 이펙트는 어떻게 정리하는가?**           | 소유자가 없으므로 반환된 정지 함수를 호출하거나 `effectScope`로 묶어 `scope.stop()`           |
| **Vue 3가 IE를 지원하지 않는 이유는?**                | 폴리필할 수 없는 최신 언어 기능(ES2016)에 의존하기 때문 (공식 FAQ)                            |
| **왜 Proxy로 바꿨는가?**                              | 감지 한계 제거(추가·삭제·인덱스·Map/Set), 지연 변환으로 초기화 비용 감소, 코드 단순화         |

- `ref`·`reactive`·`shallowRef`의 세부 규칙은 **unit02**, 이펙트의 대표 사례인 `computed`·`watch`는 **unit03**을 참고할 것
