## computed와 watch

`computed`와 `watch`는 모두 반응형 상태의 변화에 반응하는 **이펙트**(unit01 참고)지만 목적이 다르다. `computed`는 **값을 만들어 내고 캐싱**하며, `watch`는 **변화에 대응해 부수 효과(side effect)를 실행**한다. 이 차이와 `watch`·`watchEffect`의 선택 기준, 그리고 감시자의 생성·정리 시점을 설명할 수 있어야 한다.

<br>

### 1. computed — 캐싱되는 파생 값

`computed`는 다른 반응형 상태에서 **계산된 값(파생 상태)**을 만든다. 템플릿에서 메서드로 같은 계산을 해도 결과는 같지만, 메서드는 **렌더링될 때마다 무조건 실행**되고 `computed`는 **의존성이 바뀌었을 때만** 재계산된다. 리스트 필터링·정렬처럼 비용이 큰 계산일수록 차이가 커진다.

```typescript
import { ref, computed } from 'vue'

const items = ref([
  { name: '노트북', price: 1_200_000, qty: 1 },
  { name: '마우스', price: 30_000, qty: 2 },
])

const total = computed(() =>
  items.value.reduce((sum, i) => sum + i.price * i.qty, 0)
)

console.log(total.value)   // 계산 실행 → 1,260,000
console.log(total.value)   // 캐시 반환, 계산 안 함
items.value[1].qty = 3     // 의존성 변경 → "더티" 표시만 함
console.log(total.value)   // 다음 접근 때 재계산 → 1,290,000
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/fe-vue/unit03/computed-dirty-cache.png" width="100%">

그림에서 볼 것은 ①이다. 의존성이 바뀌어도 그 자리에서 계산하지 않고 **더티 플래그만 세운다**(지연 평가). 계산 도중 읽은 반응형 값은 자동으로 의존성이 되므로 따로 선언할 필요가 없다.

> 💡 Vue 3.4부터는 `computed`가 다시 계산한 결과가 이전 값과 같으면 그 `computed`에 의존하는 이펙트(`watchEffect`, 렌더 등)를 다시 실행하지 않는다. 이전에는 의존성이 바뀌기만 해도 결과가 같아도 이펙트가 실행되었다.

<br>

### 2. computed의 규칙과 함정

**getter는 순수해야 한다**

공식 문서는 getter 안에서 **다른 상태를 바꾸거나, 비동기 요청을 하거나, DOM을 건드리지 말라**고 한다. `computed`는 의존성이 바뀔 때만 재평가되고 그 외에는 캐시를 돌려주므로, getter 안의 부수 효과는 기대한 때에 실행되지 않을 수 있다.
```typescript
// 안티패턴: computed 안에서 상태 변경·비동기 호출
const result = computed(() => {
  loading.value = true          // 다른 상태 변경
  fetch('/api')                 // 비동기 부수 효과 → 캐시된 동안에는 실행되지 않음
  return data.value
})

// 개선: 파생 값은 computed, 부수 효과는 watch로 분리 (4절 참고)
const result = computed(() => data.value?.filter(d => d.active) ?? [])
```

**반환값은 읽기 전용 스냅샷으로 다룬다.** 파생 값을 고치고 싶으면 `computed`의 결과가 아니라 **원본 상태**를 바꿔야 한다.

> ⚠️ `computed`가 **반응형이 아닌 값**(일반 변수, `Date.now()`)만 읽으면 의존성이 없어 **처음 계산된 뒤 갱신되지 않는다.** "computed가 안 바뀐다"는 문제의 대부분은 반응형 값을 읽지 않아서다.

<br>

### 3. writable computed — getter와 setter

기본적으로 `computed`는 getter만 가진 읽기 전용이며, 대입하면 경고가 난다. `get`·`set`을 함께 주면 **파생 값에 대입한 결과를 원본 상태에 되돌려 쓰는** 양방향 파생 값이 된다.

```typescript
const first = ref('길동')
const last = ref('홍')

const fullName = computed({
  get: () => `${last.value}${first.value}`,
  set: (v: string) => { last.value = v[0]; first.value = v.slice(1) },
})
fullName.value = '김철수'   // last='김', first='철수'
```

**대표 용도: props를 v-model에 연결할 때**

자식은 props를 직접 고칠 수 없으므로 `v-model`에 props를 그대로 걸 수 없다. 이때 getter는 props를 읽고, setter는 `emit`으로 부모에게 변경을 요청하는 `computed`를 만들어 연결한다(v-model의 동작 원리와 `defineModel`은 unit05 참고).

```typescript
const props = defineProps<{ modelValue: string }>()
const emit = defineEmits<{ 'update:modelValue': [value: string] }>()

const text = computed({
  get: () => props.modelValue,
  set: (v) => emit('update:modelValue', v),
})
// <input v-model="text" />
```

getter가 항상 props를 읽으므로 자식에 부모 값과 어긋나는 별도 상태가 생기지 않는다.

**setter·getter 리뷰 기준**

- setter는 **원본 상태에 쓰거나 emit하는 일만** 한다. 요청·저장 같은 부수 효과가 필요하면 `watch`로 분리한다
- **왕복 일관성**: `x.value = v` 직후 `x.value`가 `v`(또는 의도한 정규화 결과)가 되어야 한다. getter가 setter의 입력을 되돌려주지 못하면 입력창에서 값이 되돌아가거나 덮어써진다
- 파생 값이 읽기만 필요하다면 setter를 만들지 않는다

<br>

### 4. watch — 변화에 반응하는 부수 효과

`watch`는 특정 소스를 감시하다가 바뀌면 콜백을 실행한다. 값을 반환하지 않고 **API 호출·저장·라우팅** 같은 부수 효과를 담당한다. 콜백은 `(새 값, 이전 값, onCleanup)`을 받는다.

```typescript
import { ref, watch } from 'vue'

const keyword = ref('')
const results = ref<string[]>([])

watch(keyword, async (newVal) => {
  if (!newVal) { results.value = []; return }
  results.value = await searchApi(newVal)   // 부수 효과: 네트워크 요청
})
```

**감시 소스로 올 수 있는 것**

| **소스 형태**       | **예시**                         | **비고**                                        |
| ------------------- | -------------------------------- | ----------------------------------------------- |
| **ref / computed**  | `watch(count, cb)`               | `.value` 없이 ref 자체를 전달                   |
| **getter 함수**     | `watch(() => state.count, cb)`   | `reactive`의 **특정 속성**을 볼 때 필수         |
| **reactive 객체**   | `watch(state, cb)`               | 자동으로 deep. 이전 값과 새 값이 같은 객체      |
| **배열(다중 소스)** | `watch([a, b], cb)`              | 하나라도 바뀌면 실행. 인자도 배열로 바뀜        |

```typescript
watch([a, () => state.b], ([newA, newB], [oldA, oldB]) => { /* ... */ })
```

다중 소스일 때 콜백은 **새 값 배열**과 **이전 값 배열**을 받고, 순서는 소스 배열과 같다.

> ⚠️ `watch(state.count, cb)`처럼 **reactive의 속성을 직접 넘기면** 숫자 값 하나가 전달될 뿐이라 감시되지 않는다(unit02의 구조 분해와 같은 원리). 반드시 `() => state.count` **getter**로 감싸야 한다.

**왜 reactive 객체는 deep이고, 이전 값은 같은가**

`reactive` 객체를 `watch`에 직접 넘기면 Vue가 암묵적으로 deep 감시자를 만든다. 또 변경 전후가 **같은 객체**를 가리키므로 `newValue === oldValue`가 된다. `reactive` 객체는 속성이 제자리에서 바뀌므로 이런 동작이 자연스럽다고 이해할 수 있다.

이전 값이 필요하면 getter가 **복사본을 반환**하게 한다. getter가 매번 다른 객체를 돌려주면 이전 실행의 결과가 이전 값으로 남는다.

```typescript
watch(() => ({ ...form }), (now, before) => { /* before.name !== now.name 비교 가능 */ })
watch(() => state.items.map(i => i.qty), (now, before) => { /* 중첩 값은 필요한 것만 꺼내 복사 */ })
```

<br>

### 5. watch의 주요 옵션

| **옵션**        | **기본값** | **설명**                                                                   |
| --------------- | ---------- | -------------------------------------------------------------------------- |
| **`immediate`** | `false`    | 등록 즉시 한 번 실행. 초기 데이터 로딩에 사용                              |
| **`deep`**      | `false`    | 중첩 속성 변경까지 감지. 모든 중첩 속성을 순회하므로 **큰 구조에서 비용 큼**. 3.5부터 숫자로 순회 깊이 지정 가능 |
| **`flush`**     | `'pre'`    | 콜백 시점. `'pre'`(렌더 직전) / `'post'`(렌더 후, DOM 접근) / `'sync'`(즉시, 배칭 없음) |
| **`once`**      | `false`    | 콜백을 한 번만 실행하고 자동 중지 (3.4 이상)                               |

`flush: 'pre'`가 기본이라 콜백이 바꾼 상태가 **같은 렌더에 반영**된다. 대신 콜백 안에서 컴포넌트 자신의 DOM을 읽으면 갱신 전 상태이므로 `flush: 'post'`나 `nextTick`을 쓴다(unit07 참고).

```typescript
watch(
  () => props.userId,
  async (id) => { user.value = await fetchUser(id) },
  { immediate: true }          // 등록 즉시(마운트 전)에도 한 번 실행
)

watch(form, save, { deep: true })   // 폼의 모든 필드 변경을 감시 (남발 주의)
```

<br>

### 6. watchEffect — 의존성을 자동 추적하는 watch

`watchEffect`는 소스를 지정하지 않는다. 콜백을 **즉시 한 번 실행**하면서 그 안에서 읽은 반응형 값을 의존성으로 등록하고, 그중 하나라도 바뀌면 다시 실행한다.

```typescript
import { ref, watchEffect } from 'vue'

const userId = ref(1)
const data = ref(null)

watchEffect(async (onCleanup) => {
  const controller = new AbortController()
  onCleanup(() => controller.abort())     // 다음 실행 전·중지 시 이전 요청 취소
  const res = await fetch(`/api/users/${userId.value}`, { signal: controller.signal })
  data.value = await res.json()
})
// userId만 읽었으므로 userId가 바뀔 때만 재실행
```

> 💡 `watchEffect`는 **동기 실행 구간에서 읽은 값만** 추적한다. 첫 `await` 뒤에 읽은 반응형 값은 의존성이 아니므로, 필요한 값은 `await` 전에 읽어 두어야 한다.

| **항목**              | **`watch`**                          | **`watchEffect`**                        |
| --------------------- | ------------------------------------ | ---------------------------------------- |
| **의존성 지정**       | **명시적** (소스 직접 지정)          | 암묵적 (콜백에서 읽은 값 자동 추적)      |
| **최초 실행**         | 지연 (`immediate: true`로 변경 가능) | **즉시 실행**                            |
| **이전 값 접근**      | **가능** (`(newVal, oldVal)`)        | 불가능                                   |
| **적합한 상황**       | "A가 바뀌면 B를 해라"처럼 인과가 명확할 때 | 여러 값을 조합해 동기화하는 선언적 로직 |

이전 값이 필요하거나 특정 값의 변경에만 반응해야 하면 `watch`, 짧은 동기화 로직이면 `watchEffect`가 간결하다. `watchEffect`는 콜백을 읽어야 무엇에 반응하는지 알 수 있으므로, 콜백이 길어지면 소스를 한눈에 보여 주는 `watch`로 옮긴다.

<br>

### 7. 감시자의 생성과 정리

`watch`·`watchEffect`는 **호출하는 순간 생성**된다. 컴포넌트의 `setup()`/`<script setup>`에서 **동기적으로** 만들면 그 컴포넌트 인스턴스에 묶여 **언마운트 시 자동으로 중지**된다.

| **생성 위치**                                  | **정리**                                    | **이유**                              |
| ---------------------------------------------- | ------------------------------------------- | ------------------------------------- |
| **setup 안, 동기 실행**                        | 언마운트 때 자동 중지                       | 컴포넌트 인스턴스에 묶임              |
| **`setTimeout`·`await` 뒤 등 비동기 콜백 안**  | **직접 중지해야 함**                        | 인스턴스에 묶이지 않음 (`<script setup>` 최상위 `await` 뒤는 예외로 묶임) |

비동기 시점에 만든 감시자를 중지하지 않으면 컴포넌트가 사라진 뒤에도 남아 **메모리 누수**가 생긴다. 중지는 `watch`가 반환하는 함수를 호출한다. 비동기 데이터를 기다려야 한다면 감시자를 **동기적으로 만들고 콜백 안에서 조건을 검사**하는 편이 안전하다.

```typescript
const stop = watch(source, cb)
stop()                                  // 수동 중지

watch(source, cb, { once: true })       // 3.4+: 첫 실행 후 자동 중지
```

한 번만 필요할 때의 선택 기준은 다음과 같다.

- **첫 변경에 한 번만** 반응하면 되면 `once: true`가 간단하다(3.4 이상)
- **조건이 맞을 때** 멈춰야 하면(예: 값이 특정 상태가 되면 종료) 콜백 안에서 `stop()`을 호출한다. 3.4 미만에서도 쓸 수 있다

<br>

### 8. computed vs watch — 무엇을 써야 하는가

| **기준**                  | **`computed`**              | **`watch` / `watchEffect`**       |
| ------------------------- | --------------------------- | --------------------------------- |
| **목적**                  | 다른 상태에서 **값을 도출** | 상태 변화에 **부수 효과 실행**    |
| **반환값**                | 있음 (읽기 전용 ref)        | 없음 (중지 함수만 반환)           |
| **캐싱**                  | **있음**                    | 없음                              |
| **비동기·상태 변경 허용** | 불가                        | **가능**                          |
| **실행 시점**             | 읽을 때 (지연)              | 의존성 변경 직후 (flush 옵션 따름) |

```typescript
// 안티패턴: 파생 값을 watch로 동기화 (상태를 두 벌 관리하게 됨)
const fullName = ref('')
watch([first, last], () => { fullName.value = `${last.value}${first.value}` })

// 개선: 파생 값은 computed 하나로 끝낸다
const fullName = computed(() => `${last.value}${first.value}`)
```

> 💡 판단 기준은 "이 값이 다른 상태로부터 **계산될 수 있는가**?"다. 계산될 수 있으면 `computed`, 계산이 아니라 **행동**(요청·저장·이동)이 필요하면 `watch`다. `watch`로 파생 상태를 만들면 원본과 파생 값을 따로 저장하게 되어 둘의 동기화를 직접 책임져야 한다.

<br>

### 9. 면접·실무 체크포인트

- **`computed` vs 메서드**: 의존성 기반 **캐싱** vs 렌더마다 재실행
- **`computed` vs `watch`**: **값 도출(순수)** vs **부수 효과**. 파생 값을 `watch`로 만들지 않는다
- **writable computed**: props를 `v-model`에 연결할 때 get은 props, set은 emit
- **`reactive` 속성 감시**: Composition API의 `watch`에는 값이 아닌 **getter 함수**를 넘긴다. Options API의 `watch: {}`는 Vue 2·3 모두 `'user.name'` 같은 점으로 구분한 단순 경로를 키로 쓸 수 있다
- **`deep: true`**: 객체 전체를 순회하므로 가능하면 필요한 속성만 getter로 감시한다
- **비동기로 만든 감시자**: 자동 중지되지 않으므로 직접 중지한다
- **Vue 2와의 차이**: Vue 2는 Options API의 `computed: {}`·`watch: {}` 블록으로 선언한다. `watchEffect`는 Composition API의 함수이며, Vue 2.7은 Composition API를 내장 지원한다(unit04 참고)
