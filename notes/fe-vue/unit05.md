## 컴포넌트 통신

컴포넌트는 독립적인 단위라 서로 데이터를 주고받을 **통로**가 필요하다. Vue는 컴포넌트 사이의 관계에 따라 통로를 달리 제공하며, 각 통로의 **적정 범위**를 지키는 것이 유지보수 가능한 컴포넌트 트리의 조건이다.

<br>

### 1. 통신 방법 선택 기준

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/fe-vue/unit05/comm-choice.png" width="100%">

| **방법**             | **명시성 · 결합도**     | **대표 용도**                     |
| -------------------- | ----------------------- | --------------------------------- |
| **props / emit**     | 높음 · 낮음             | 대부분의 컴포넌트 인터페이스      |
| **v-model**          | 높음 · 낮음             | 입력 컴포넌트, 폼 요소 래핑       |
| **provide / inject** | 낮음 · 중간             | 테마·로케일, 복합 컴포넌트 내부   |
| **Pinia**            | 중간 · 낮음             | 앱 전역 상태                      |

명시성은 값이 어디서 와서 어디로 가는지가 코드에 드러나는 정도다. provide/inject는 후손이 무엇을 주입받는지 선언부만 봐서는 알기 어려워 명시성이 낮고, 조상의 키 계약에 기대므로 결합도가 중간이다. 이 외에 부모가 자식의 메서드를 직접 부르는 **template ref + defineExpose**(§7)가 있다.

<br>

### 2. 단방향 데이터 흐름

대원칙은 **"데이터는 아래로, 이벤트는 위로"**다. 그림에서 ③→④를 보면, 자식은 변경을 **요청**만 하고 값을 바꾸는 것은 부모다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/fe-vue/unit05/one-way-flow.png" width="100%">

- 자식이 props를 직접 수정하면 **데이터의 출처가 두 곳**이 되어 어디서 바뀌었는지 추적할 수 없고, 부모가 다시 갱신될 때마다 props가 최신 값으로 덮어써진다
- Vue는 props를 직접 대입하면 콘솔에 경고를 낸다. 초기값만 필요하면 `ref(props.x)`로 복사하고, 가공이 필요하면 `computed`로 파생한다

> ⚠️ 객체·배열 props는 **참조**로 전달된다. 자식이 `props.user.name = ...`처럼 내부를 바꾸는 것은 Vue가 막지 않는다(검사 비용이 너무 크다). 규율로 지켜야 하며, 부모가 `readonly()`로 감싸 내려 주는 방법도 있다.

<br>

### 3. props — 선언·검증·기본값

`<script setup>`에서는 `defineProps`로 선언한다. 두 매크로(`defineProps`·`defineEmits`)는 컴파일러 매크로라 import 없이 쓴다. 반환값 `props`는 반응형 객체라 `props.x`로 읽으면 computed·watch가 의존성으로 추적하고, 부모가 값을 바꾸면 자식에서 갱신된다.

```vue
<script setup lang="ts">
interface Props {
  user: { id: number; name: string }
  size?: 'sm' | 'lg'
  tags?: string[]
}
// 객체·배열 기본값은 함수로 감싼다
const props = withDefaults(defineProps<Props>(), {
  size: 'sm',
  tags: () => [],
})
</script>
```

타입 기반 선언은 컴파일러가 런타임 선언(`{ type, required }`)으로 바꿔 준다. JS에서는 런타임 선언을 직접 쓴다.

| **옵션**      | **역할**                                                          |
| ------------- | ----------------------------------------------------------------- |
| **type**      | 타입 검사. 배열로 여러 타입을, 클래스를 주면 `instanceof`로 검사  |
| **required**  | 필수 여부. 지정하지 않으면 모든 props는 선택                      |
| **default**   | 값이 `undefined`일 때 쓰는 기본값                                 |
| **validator** | 값이 허용 범위인지 `true`/`false`로 판정 (3.4+는 두 번째 인자로 전체 props도 받음) |

```js
defineProps({
  status: {
    type: String,
    validator: (v) => ['success', 'warning', 'danger'].includes(v),
  },
  options: { type: Object, default: () => ({ dense: false }) },   // 팩토리
})
```

- **팩토리 함수를 쓰는 이유**: `default` 옵션과 `withDefaults`의 객체·배열 기본값은 함수로 반환해야 한다(공식 규칙). 3.5 이상의 구조 분해 기본값은 감싸지 않아도 된다. 리터럴 하나를 모든 인스턴스가 공유하면, 한 인스턴스가 내부를 바꿀 때 다른 인스턴스까지 바뀌기 때문에 인스턴스마다 새 객체를 만들게 한다. `type: Function`의 `default`는 팩토리가 아니라 그 함수 자체가 기본값이다
- **검증 실패 시**: 콘솔 **경고**만 나오고 개발 빌드에서만 동작한다. 프로덕션에서는 경고조차 없으므로 검증은 개발 중 실수를 잡는 안전망이고, 외부 입력(API 응답 등)의 방어는 따로 해야 한다
- **검증 시점**: props는 컴포넌트 인스턴스가 만들어지기 **전에** 검증된다. 그래서 `default`·`validator` 안에서는 `data`·`computed` 같은 인스턴스 속성을 쓸 수 없고, `defineProps()` 인자 안에서는 `<script setup>`의 다른 변수도 쓸 수 없다

**구조 분해와 반응성**

```ts
// Vue 3.5 이상: defineProps에서 바로 구조 분해하면 컴파일러가 props.user로 바꿔 준다
const { user, size = 'sm' } = defineProps<Props>()
watch(() => user.id, load)     // watch(user, ...)는 값을 넘기는 것이라 동작하지 않음 → getter로 감싼다

// 3.4 이하이거나, 이미 만든 props 객체에서 꺼내면 값 복사라 반응성이 끊김 (unit02 참고)
const props = defineProps<Props>()
const { user: u } = props      // 이후 부모가 바꿔도 u는 그대로
```

"props 직접 수정은 경고"와 "구조 분해"는 별개 문제다. 3.5의 변환은 읽기 쪽 문법을 `props.x`로 바꿔 줄 뿐, props를 쓰기 가능하게 만들지는 않는다.

<br>

### 4. emit — 선언·이름·페이로드

```vue
<!-- 자식 -->
<script setup lang="ts">
const emit = defineEmits<{
  select: [id: number]                 // 이벤트명: [페이로드 타입]
  remove: [id: number, reason: string]
}>()
</script>
<template>
  <button @click="emit('select', 42)">선택</button>
</template>
```

**선언 방식 — TS 여부에 따른 비교**

| **방식**                                  | **쓰는 곳** | **얻는 것**                                  |
| ----------------------------------------- | ----------- | -------------------------------------------- |
| **타입 기반** `defineEmits<{ select: [id: number] }>()` | TS          | 이벤트명·페이로드 타입 검사, 자동 완성       |
| **배열** `defineEmits(['select'])`        | JS          | 이벤트 이름 선언 (페이로드 검사 없음)        |
| **객체** `defineEmits({ submit: (p) => ok })` | JS·TS   | 검증 함수가 페이로드를 보고 `true`/`false` 반환 |

**이름 규칙**: emit은 camelCase(`itemRemoved`)로 해도 부모 템플릿에서는 kebab-case(`@item-removed`)로 듣는다. 변환은 자동이며 props와 같은 컨벤션이다. v-model용 이벤트는 `update:` 접두사에 prop 이름을 붙인다(§5).

**페이로드 설계**: `emit('foo', 1, 2, 3)`처럼 인자를 여럿 넘기면 리스너가 그대로 받는다. 값이 둘 이하이고 의미가 분명하면 인자로, 셋 이상이거나 나중에 늘어날 수 있으면 **객체 하나**로 묶는다. 인자는 순서에 의존하므로 값을 추가하면 호출부가 깨지지만, 객체는 필드를 더해도 기존 리스너가 영향받지 않는다. 담는 값은 "부모가 처리하는 데 필요한 최소한"으로 하고, 자식의 내부 상태 객체를 통째로 넘기지 않는다.

**선언하지 않으면**

| **상황**                  | **결과**                                                                 |
| ------------------------- | ------------------------------------------------------------------------ |
| **emits에 선언**          | 부모 리스너는 컴포넌트가 emit한 이벤트에만 반응. `click`처럼 네이티브와 이름이 같아도 네이티브 클릭에는 반응하지 않음 |
| **선언 안 함**            | 리스너가 `$attrs`로 **fallthrough**되어 루트 요소의 네이티브 리스너로 붙음. 루트에 같은 리스너가 이미 있으면 둘 다 실행 |
| **루트가 여럿 + 선언 안 함** | 자동 fallthrough가 없고, `$attrs`를 바인딩하지 않으면 경고              |

Vue 2의 `this.$emit`과 개념은 같지만, Vue 3는 `emits` 옵션(또는 `defineEmits`)으로 이벤트를 **선언하도록 권장**한다. 선언하면 위 표처럼 컴포넌트 이벤트와 네이티브 리스너가 분리된다.

즉 `click`을 선언하지 않고 `emit('click')`까지 하면, 사용자의 실제 클릭은 루트 요소에 붙은 리스너로, `emit`은 컴포넌트 이벤트로 같은 핸들러를 따로 부를 수 있다. 선언은 문서화와 타입 검사뿐 아니라 이런 **의도치 않은 중복·누수를 막는** 장치다.

<br>

### 5. v-model — 양방향 바인딩의 실체

`v-model`은 "props로 내려 주고 emit으로 받아 갱신하는" 패턴의 **문법 설탕**이다.

```vue
<!-- 이 두 줄은 동일하다 -->
<SearchInput v-model="keyword" />
<SearchInput :modelValue="keyword" @update:modelValue="keyword = $event" />
```

| **항목**             | **Vue 2**                       | **Vue 3**                    |
| -------------------- | ------------------------------- | ---------------------------- |
| **기본 prop 이름**   | `value`                         | **`modelValue`**             |
| **기본 이벤트 이름** | `input`                         | **`update:modelValue`**      |
| **여러 개 바인딩**   | `.sync` (`:title.sync`)         | **`v-model:title`** (`.sync` 제거) |

Vue 2에서는 `value`를 다른 용도로 써야 할 때 `model: { prop, event }` 옵션으로 v-model이 쓰는 prop·이벤트 이름을 바꿨다. Vue 3에서는 `v-model:이름`으로 인자를 주는 방식으로 대체된다.

자식은 `defineProps`로 `modelValue`를, `defineEmits`로 `update:modelValue`를 직접 선언해 구현할 수 있다. `defineModel`(3.4 이상)은 이 둘을 한 번에 선언한다.

```vue
<script setup lang="ts">
const model = defineModel<string>({ default: '' })
</script>
<template>
  <input v-model="model" />   <!-- model.value 변경 시 update:modelValue 자동 emit -->
</template>
```

> 💡 `defineModel`이 반환한 ref에 값을 대입해도 **자식이 부모 상태를 직접 바꾸는 것이 아니다.** 내부적으로 `update:modelValue`를 emit하고 부모가 자기 상태를 갱신하므로 단방향 흐름이 유지된다. 단, 부모가 v-model을 넘기지 않았는데 `default`를 두면 자식의 값과 부모의 값이 어긋날 수 있다.

<br>

### 6. provide · inject — 조상에서 후손으로

중간 컴포넌트가 쓰지도 않는 props를 아래로 넘기기 위해 받는 것을 **props 드릴링**이라 한다. `provide`/`inject`는 조상이 제공한 값을 **깊이와 상관없이** 후손이 꺼내 쓰게 해 이를 해결한다.

```ts
// keys.ts — 타입 안전한 주입 키
export const ThemeKey: InjectionKey<Ref<'light' | 'dark'>> = Symbol('theme')

// 조상
const theme = ref<'light' | 'dark'>('light')
provide(ThemeKey, readonly(theme))      // 후손이 수정하지 못하도록 readonly로 제공

// 깊은 후손
const t = inject(ThemeKey)                     // Ref | undefined
const safe = inject(ThemeKey, ref('light'))    // 기본값 지정
```

| **구분**     | **내용**                                                                                      |
| ------------ | --------------------------------------------------------------------------------------------- |
| **적합**     | 테마·로케일·현재 사용자처럼 트리 전체가 공유하는 읽기 전용 컨텍스트, `<Tabs>`/`<Tab>`처럼 강하게 결합된 묶음 내부 |
| **부적합**   | 일반 부모-자식 전달. 의존성이 **암묵적**이라 컴포넌트를 단독으로 재사용·테스트하기 어려워짐     |
| **변경 필요** | 값과 함께 **변경 함수**를 제공해 변경 경로를 조상에 모음                                      |

> ⚠️ 반응형 객체를 그대로 `provide`하면 어느 후손이든 수정할 수 있어 흐름을 추적하기 어렵다. `readonly()`로 감싸고, 변경은 함께 제공한 함수로만 하게 한다.

<br>

### 7. 부모가 자식을 직접 호출 — template ref와 defineExpose

props·emit으로 표현하기 어려운 **일회성 명령**(포커스 주기, 모달 열기)은 부모가 자식 인스턴스를 잡아 메서드를 부른다. `<script setup>` 컴포넌트는 **기본이 닫혀** 있어, 자식이 `defineExpose`로 공개한 것만 부모가 접근할 수 있다.

```vue
<!-- 자식: Modal.vue -->
<script setup>
import { ref } from 'vue'
const visible = ref(false)
function open() { visible.value = true }
defineExpose({ open })            // visible은 비공개, open만 공개
</script>

<!-- 부모 -->
<script setup>
import { ref } from 'vue'
import Modal from './Modal.vue'
const modal = ref(null)           // 템플릿의 ref="modal"과 연결
</script>
<template>
  <Modal ref="modal" />
  <button @click="modal?.open()">열기</button>
</template>
```

- **null이 되는 때**: 컴포넌트가 마운트되기 전, `v-if`로 제거된 동안, 언마운트된 뒤에는 ref가 `null`이다. `?.`로 방어하고, 마운트 시점 규칙은 unit07을 참고한다. 노출한 `ref`는 자동으로 언래핑되어 `.value` 없이 접근된다
- **적합한 사례**: 입력 포커스, 모달·드롭다운 열기/닫기, 스크롤 위치 이동, 폼의 `validate()`·`reset()` 호출처럼 상태로 선언하기 어려운 동작

| **비교 항목**   | **props / emit**                      | **ref + expose**                              |
| --------------- | ------------------------------------- | --------------------------------------------- |
| **결합도**      | 자식은 부모를 모르고, 계약은 props뿐  | 부모가 자식의 **메서드 이름**에 의존          |
| **데이터 흐름** | 상태 변화가 props로 드러남            | 명령형 호출이라 어디서 상태가 바뀌는지 안 보임 |
| **테스트**      | props를 넣고 emit을 확인              | 인스턴스를 띄워 메서드를 직접 호출해야 함     |

그래서 기본은 상태를 props로 내려 선언적으로 표현(`:open="visible"`)하고, 선언적으로 풀리지 않을 때만 ref를 쓴다.

<br>

### 8. 무관한 컴포넌트 간 통신

| **방법**                | **설명**                                           | **적정 범위**                     |
| ----------------------- | -------------------------------------------------- | --------------------------------- |
| **상태 끌어올리기**     | 공통 부모로 상태를 올리고 props/emit으로 연결      | 형제 간 단순 공유                 |
| **Pinia**               | 모듈 단위 전역 스토어. 공식 권장                   | 로그인 정보·장바구니 등 앱 전역   |
| **공유 컴포저블**       | 모듈 스코프 `ref`를 내보내 여러 곳에서 사용        | 소규모 전역 상태                  |
| **이벤트 버스 (mitt)**  | 발행-구독. Vue 3에서 `$on/$off`가 제거되어 외부 라이브러리 필요 | 최소화            |

- Vuex 4는 Vue 3에서도 동작하지만 유지보수 모드(신기능 없음)이고, 공식 문서는 새 앱에 **Pinia**를 권장한다. Pinia는 mutation 개념이 없고 TypeScript 타입 추론이 좋다
- 모든 상태를 전역으로 올리고 싶은 유혹을 경계한다. 두 컴포넌트만 쓰는 상태는 끌어올리기나 provide로 충분하다

<br>

### 9. 면접·실무 체크포인트

- **props**: 읽기 전용이고 검증은 개발 빌드 경고용이다. 객체·배열 기본값은 팩토리로 준다(3.5+ 구조 분해 기본값은 제외)
- **emit**: 선언해야 타입 검사가 되고 네이티브 이벤트 중복·fallthrough를 막는다
- **v-model**: `modelValue` + `update:modelValue`의 문법 설탕이며 `defineModel`도 단방향을 유지한다
- **provide/inject**: 읽기 전용 컨텍스트 전용. **ref + expose**: 명령형 동작 전용이고 `null`을 방어한다
- 반응성 규칙은 **unit02**, 컴포저블 설계는 **unit04**, 템플릿 ref 시점은 **unit07**을 참고한다
