## 생명주기와 DOM 접근 시점

컴포넌트는 생성 → 마운트 → 갱신 → 언마운트를 거치고, 각 단계에 개입하는 **생명주기 훅(lifecycle hook)**을 제공한다. 이 유닛이 풀려는 문제는 세 가지다. `<script setup>` 최상위에서 자기 템플릿의 요소를 `querySelector`나 템플릿 ref로 읽으면 `null`이다. 상태를 바꾼 다음 줄에서 DOM을 읽으면 옛 값이다. 타이머와 리스너를 정리하지 않으면 컴포넌트가 사라진 뒤에도 콜백이 계속 돈다.

<br>

### 1. 생명주기 흐름

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/fe-vue/unit07/lifecycle-flow.png" width="100%">

그림에서 빨간 칸(DOM 없음)과 초록 칸(DOM 있음)의 경계가 `onMounted`다. `setup()`은 Options API의 `beforeCreate`·`created` 시점에 해당한다.

| **훅 (Options API)**                    | **DOM 상태** | **주 용도**                                  |
| --------------------------------------- | ------------ | -------------------------------------------- |
| **`setup()`** (`beforeCreate`·`created`) | 없음         | 상태·컴포저블 초기화, 데이터 요청 시작       |
| **`onBeforeMount`** (`beforeMount`)     | 없음         | 렌더 함수 실행 직전 마지막 준비              |
| **`onMounted`** (`mounted`)             | **생성됨**   | DOM 측정, 외부 라이브러리 초기화, 이벤트 등록 |
| **`onBeforeUpdate`** (`beforeUpdate`)   | 갱신 전      | 갱신 전 스크롤 위치 등 DOM 상태 저장         |
| **`onUpdated`** (`updated`)             | **갱신됨**   | 갱신 후 DOM 작업 (무한 루프 주의, 6절)       |
| **`onBeforeUnmount`** (`beforeUnmount`) | 존재         | 타이머·리스너·구독 해제                      |
| **`onUnmounted`** (`unmounted`)         | 제거됨       | 최종 정리                                    |

- Vue 2의 `beforeDestroy`·`destroyed`는 Vue 3에서 `beforeUnmount`·`unmounted`로 이름이 바뀌었다. 의미는 같다
- 에러 처리용 훅으로 `onErrorCaptured`가 있다. 자손 컴포넌트에서 전파된 에러를 잡아 처리한다
- `onMounted`·`onUpdated`·`onUnmounted` 등 대부분의 훅은 서버 사이드 렌더링 중에는 호출되지 않는다. `window`·`document` 접근은 이 훅 안에 둔다

> 💡 `<script setup>` 안의 코드는 `setup()` 시점에 실행된다. 스크립트 최상위에서는 자기 템플릿의 요소가 아직 없어 `document.querySelector`로 찾거나 템플릿 ref를 읽어도 `null`이므로, 그 DOM이 필요한 코드는 `onMounted` 안으로 옮긴다.

<br>

### 2. 훅 등록 규칙

생명주기 훅은 **`setup` 실행 중에 동기적으로** 호출해야 현재 컴포넌트 인스턴스에 등록된다. Vue는 "지금 setup 중인 컴포넌트"를 전역으로 추적하는데, `await`나 비동기 콜백 뒤에는 이 추적이 끝나 있기 때문이다. `<script setup>` 최상위 `await`만은 컴파일러가 인스턴스를 복원해 준다(unit04 참고).

```typescript
import { onMounted } from 'vue'

// 안티패턴: async 함수의 await 뒤에 훅 등록 → 경고와 함께 무시됨
async function init() {
  const data = await fetchData()
  onMounted(() => { /* 실행되지 않음 */ })
}
init()

// 개선: 훅은 먼저 동기적으로 등록하고, 비동기 작업은 훅 안에서
onMounted(async () => {
  const data = await fetchData()
})
```

- 컴포저블도 `setup` 최상위에서 동기적으로 호출해야 내부의 훅이 등록된다
- 같은 훅을 여러 번 등록하면 등록 순서대로 실행된다. 컴포저블마다 자기 정리 로직을 `onUnmounted`에 둘 수 있는 이유다

<br>

### 3. 템플릿 ref — DOM 요소에 직접 접근하기

`ref` 속성으로 요소나 자식 컴포넌트의 참조를 얻는다. 값은 **마운트 이후에만** 채워진다.

```vue
<script setup lang="ts">
import { ref, onMounted } from 'vue'

const inputEl = ref<HTMLInputElement | null>(null)   // 템플릿의 ref="inputEl"과 이름 일치

console.log(inputEl.value)          // null — 아직 DOM 없음

onMounted(() => {
  inputEl.value?.focus()            // 마운트 후 → 실제 요소
})
</script>

<template>
  <input ref="inputEl" type="text" />
</template>
```

- Vue 3.5부터는 `useTemplateRef('inputEl')`로 변수명과 무관하게 참조를 얻을 수 있다. 3.5 미만에서는 변수명을 `ref` 속성값과 맞춰야 한다
- `v-for` 안의 `ref`는 마운트 후 **배열**로 채워지는데, 소스 배열과 같은 순서라는 보장이 없다. 순서가 필요하면 요소에서 id를 읽어 매핑한다
- `<script setup>` 컴포넌트는 기본적으로 **닫혀 있어** 자식 ref로 내부에 접근할 수 없고, `defineExpose({ ... })`로 노출한 것만 보인다

> ⚠️ `v-if`로 감싼 요소의 ref는 조건이 참이 되어 **렌더링된 이후**에야 채워진다. `onMounted`에서 조건이 거짓이면 `null`이다. 조건이 바뀐 직후 접근하려면 다음 절의 `nextTick`이 필요하다.

<br>

### 4. 상태 변경 직후 DOM이 옛 값인 이유

> ⚠️ **흔한 오해**: "`count.value++`를 실행하면 DOM도 바로 바뀐다." 실제로 Vue는 같은 틱의 변경을 큐에 모아 두었다가 동기 코드가 끝난 뒤 마이크로태스크에서 한 번에 렌더링한다(배칭). 공식 문서의 표현으로는 "다음 tick"에 컴포넌트당 한 번만 반영한다(unit01 참고).

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/fe-vue/unit07/nexttick-timeline.png" width="100%">

그림에서 ②는 동기 코드가 계속 실행되는 중이라 큐가 아직 비워지지 않은 지점이고, ③에서 `await nextTick()`으로 양보해야 렌더가 실행된다.

```typescript
import { ref, nextTick } from 'vue'

const count = ref(0)
const el = ref<HTMLElement | null>(null)

async function increment() {
  count.value++
  console.log(el.value?.textContent)   // "0" — 아직 이전 DOM

  await nextTick()                     // DOM 갱신 flush를 기다림
  console.log(el.value?.textContent)   // "1" — 갱신된 DOM
}
```

- `nextTick()`은 다음 DOM 갱신 flush를 기다리는 `Promise<void>`를 반환한다. 콜백 인자로도 쓸 수 있지만 `await` 형태가 읽기 쉽다
- 배칭 덕분에 `count.value++`를 100번 해도 렌더는 1번이다. 상태를 자유롭게 바꿔도 성능이 유지되는 이유다

<br>

### 5. nextTick이 필요한 대표 상황

| **상황**                                  | **왜 필요한가**                                | **대안**                                  |
| ----------------------------------------- | ---------------------------------------------- | ----------------------------------------- |
| **`v-if`로 요소를 켠 직후 포커스·측정**   | 조건이 참이 되어도 DOM은 flush 때 생성됨       | -                                         |
| **리스트 항목 추가 후 맨 아래로 스크롤**  | 새 항목의 DOM이 없어 `scrollHeight`가 옛 값    | `watch(list, ..., { flush: 'post' })`     |
| **데이터 변경 후 외부 라이브러리 갱신**   | 차트·에디터가 옛 DOM을 기준으로 다시 그림      | `onUpdated` (모든 갱신에 반응하므로 주의) |
| **테스트에서 상태 변경 후 DOM 검증**      | 렌더 전에 단언하면 항상 실패                   | 테스트 유틸의 `await nextTick()`          |

```vue
<script setup lang="ts">
import { ref, nextTick } from 'vue'

const editing = ref(false)
const titleInput = ref<HTMLInputElement | null>(null)

// 안티패턴: v-if를 켠 직후 접근 → titleInput.value는 아직 null
function startEditBad() {
  editing.value = true
  titleInput.value?.focus()          // 아무 일도 일어나지 않음
}

// 개선: 렌더링을 기다린 뒤 접근
async function startEdit() {
  editing.value = true
  await nextTick()
  titleInput.value?.focus()          // 정상 동작
}
</script>

<template>
  <input v-if="editing" ref="titleInput" />
  <button v-else @click="startEdit">편집</button>
</template>
```

> 💡 `watch`에 `flush: 'post'`를 주면 콜백이 **DOM 갱신 이후**에 실행되어(`watchPostEffect`는 `watchEffect`의 같은 옵션 별칭) 매번 `nextTick`을 쓰지 않아도 된다. "특정 상태가 바뀔 때마다 DOM을 다뤄야 한다"면 이벤트 핸들러의 `nextTick`보다 이쪽이 선언적이고 누락이 적다(unit03 참고).

<br>

### 6. 갱신 훅과 무한 루프

**`onBeforeUpdate`**는 반응형 상태 변경으로 DOM을 고치기 직전에, **`onUpdated`**는 고친 직후에 호출된다. 둘 다 특정 상태가 아니라 컴포넌트의 갱신 전체에 반응한다. 여러 변경이 한 렌더로 묶이므로 "이 상태가 바뀐 직후"를 잡으려면 `nextTick`이나 `watch`를 쓴다.

| **훅**             | **상태 변경**                                   | **이유**                                         |
| ------------------ | ----------------------------------------------- | ------------------------------------------------ |
| **`onBeforeUpdate`** | 안전 (공식 문서가 허용)                       | DOM 패치 전이라 변경이 이번 렌더에 반영됨       |
| **`onUpdated`**    | 위험 (무한 루프 가능)                           | 변경이 새 갱신을 예약하고, 그 갱신이 다시 호출됨 |

`onUpdated` 안에서 렌더에 쓰이는 상태를 바꾸면 **상태 변경 → 재렌더 → `onUpdated` 재호출 → 상태 변경**이 끝없이 이어진다. 피하는 방법은 세 가지다.

- **`watch`로 원인 상태를 지정**: `watch(list, fn, { flush: 'post' })`는 `list`가 바뀔 때만, DOM 갱신 후에 실행된다
- **조건 가드**: 값이 실제로 달라져야 할 때만 대입하도록 조건을 건다. 무조건 대입하면 매 갱신이 다음 갱신을 부른다
- **렌더와 무관한 값은 반응형으로 두지 않는다**: 일반 변수에 저장하면 갱신을 일으키지 않는다

<br>

### 7. 부모·자식 훅 실행 순서

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/fe-vue/unit07/hook-order.png" width="100%">

부모는 렌더하다가 자식을 만나면 그 자식의 마운트를 끝내야 자기 DOM 트리를 완성한다. 그래서 부모의 `onMounted`(⑥)는 모든 동기 자식(비동기 컴포넌트와 `<Suspense>` 안은 제외)이 마운트된 뒤에 호출된다. 언마운트도 부모의 `onBeforeUnmount`가 먼저 시작되지만, `onUnmounted`는 자식(③)이 부모(④)보다 먼저 호출된다.

> ⚠️ **흔한 오해**: "`onMounted`가 호출됐으니 화면에 붙은 DOM이 모두 완성됐다." 자식의 `onMounted`(⑤) 시점에는 부모가 아직 마운트를 끝내지 못했다. 자식이 부모 DOM의 크기·위치에 의존하면 값이 확정되기 전일 수 있으므로 그런 측정은 부모의 `onMounted`에서 한다.

<br>

### 8. v-if·v-show·KeepAlive와 생명주기

토글 방식에 따라 컴포넌트 인스턴스의 운명이 다르다. `v-if`와 `v-show`의 렌더링 차이는 unit06을 참고한다.

| **방식**        | **숨길 때**                          | **다시 보일 때**                     |
| --------------- | ------------------------------------ | ------------------------------------ |
| **`v-if`**      | 언마운트 (`onUnmounted`), 상태 소멸  | 새로 생성 (`setup`, `onMounted`)     |
| **`v-show`**    | CSS `display`만 변경, 훅 호출 없음   | 같은 인스턴스, 훅 호출 없음          |
| **`<KeepAlive>`** | 비활성화 (`onDeactivated`), 상태 유지 | 활성화 (`onActivated`), `onMounted` 없음 |

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/fe-vue/unit07/keepalive-states.png" width="100%">

**`onActivated`·`onDeactivated`가 필요한 이유**: KeepAlive 안의 컴포넌트는 캐시에서 다시 꺼내질 때 마운트가 아니라 활성화만 일어나서 `onMounted`가 다시 호출되지 않고, 비활성화될 때도 `onUnmounted`가 호출되지 않는다. 이 두 훅이 없으면 다음 버그가 생긴다.

- 다른 탭으로 이동했는데 `setInterval`이 계속 돌아 백그라운드에서 요청을 보낸다 (정리할 훅이 호출되지 않음)
- 탭으로 돌아왔는데 `onMounted`에서 불러온 데이터가 옛 값 그대로다 (재조회할 훅이 호출되지 않음)

```typescript
let timer: ReturnType<typeof setInterval> | undefined

onActivated(() => {                // 최초 마운트 때도, 캐시에서 복귀할 때도 호출됨
  refresh()
  timer = setInterval(refresh, 5000)
})
onDeactivated(() => {              // 캐시로 들어갈 때도, 언마운트될 때도 호출됨
  clearInterval(timer)
})
```

이 두 훅은 최초 마운트·최종 언마운트에도 호출되므로 한 쌍만으로 모든 경우의 시작과 정리가 덮인다.

캐시된 인스턴스는 상태와 함께 메모리에 남으므로, `<KeepAlive>`의 `include`로 캐시할 컴포넌트를 고르고 `max`로 개수 상한을 둔다.

<br>

### 9. 정리 책임과 메모리 누수

**Vue가 자동으로 정리하는 것과 아닌 것**

| **대상**                                               | **언마운트 시**       | **이유**                                                  |
| ------------------------------------------------------ | --------------------- | --------------------------------------------------------- |
| **`watch`·`watchEffect`·`computed` (setup 안에서 동기 생성)** | 자동 해제       | 컴포넌트 인스턴스에 묶여 있어 인스턴스와 함께 stop        |
| **비동기 콜백 안에서 만든 `watch`**                    | 직접 `stop()` 호출    | 인스턴스에 묶이지 않음                                    |
| **`setInterval`·`addEventListener`·WebSocket·외부 라이브러리** | 직접 해제     | Vue 밖의 자원이라 Vue는 등록 사실 자체를 모름             |

브라우저 API는 콜백을 직접 붙들고 있다. 리스너 콜백이 컴포넌트의 상태를 클로저로 참조하면 컴포넌트가 화면에서 사라져도 그 상태가 메모리에 남고, 콜백은 계속 실행된다.

**등록과 해제를 한곳에서 관리하는 방법**

- **컴포저블로 묶기**: 등록과 해제를 한 함수에 넣으면 호출하는 쪽은 짝을 신경 쓰지 않는다. 컴포넌트에 묶이지 않게 `onUnmounted` 대신 `onScopeDispose`를 쓸 수도 있다(컴포넌트의 `setup()`도 이펙트 스코프 안에서 실행되므로 컴포넌트 안에서도 동작한다)
- **watch 안의 자원**: 콜백이 다시 실행되기 직전 또는 감시자가 멈출 때 정리할 함수를 등록한다. `onCleanup` 인자나 `onWatcherCleanup()`(3.5+)을 쓰며, 후자는 `await` 뒤에서 호출할 수 없다

```typescript
function useWindowEvent(type: string, handler: EventListener) {
  onMounted(() => window.addEventListener(type, handler))
  onUnmounted(() => window.removeEventListener(type, handler))
}

watch(id, (newId) => {
  const controller = new AbortController()
  fetch(`/api/${newId}`, { signal: controller.signal })
  onWatcherCleanup(() => controller.abort())        // id가 바뀌면 이전 요청 취소
})
```

<br>

### 10. 면접·실무 체크포인트

- **`setup`과 `onMounted`의 차이, `nextTick`이 필요한 이유**: DOM은 `onMounted`부터 있고, 상태 변경은 배칭되어 다음 flush에서 렌더된다
- **`onUpdated` 안의 상태 변경**: 재렌더 → 재호출 루프. `watch` + `flush: 'post'`나 조건 가드로 피한다
- **토글과 훅**: `v-if`는 언마운트·재생성, `v-show`는 훅 없음, KeepAlive는 `onActivated`/`onDeactivated`
- **정리 책임**: Vue는 자기 이펙트만 해제한다. 타이머·전역 리스너·구독은 직접 해제한다
