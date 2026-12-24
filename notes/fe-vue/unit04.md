## Composition API와 Options API

Vue 컴포넌트를 작성하는 두 가지 스타일이다. **Options API**는 `data`·`methods`·`computed` 같은 **옵션 블록**으로 코드를 나누고, **Composition API**는 `setup` 안에서 **함수 조합**으로 로직을 구성한다. 두 방식의 차이는 문법이 아니라 **로직을 어떻게 재사용하고 어디에 모으느냐**에 있다.

<br>

### 1. 두 스타일의 형태

같은 카운터 컴포넌트를 두 방식으로 작성하면 다음과 같다.

```typescript
// Options API (Vue 2 · Vue 3 모두 지원)
export default {
  data() { return { count: 0 } },
  computed: { double() { return this.count * 2 } },
  methods: { increment() { this.count++ } },
  mounted() { console.log('마운트됨', this.count) },
}
```

```vue
<!-- Composition API + <script setup> (Vue 3 권장 방식) -->
<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
const count = ref(0)
const double = computed(() => count.value * 2)
const increment = () => { count.value++ }
onMounted(() => console.log('마운트됨', count.value))
</script>
```

옵션 블록은 Composition API에서 다음 도구로 바뀐다.

| **Options API**       | **Composition API**                 | **참고**                                  |
| --------------------- | ----------------------------------- | ----------------------------------------- |
| **`data`**            | `ref()` · `reactive()`              | 값 접근은 `.value` (unit02 참고)          |
| **`computed`**        | `computed()`                        | 캐싱되는 파생 값 (unit03 참고)            |
| **`methods`**         | 일반 함수                           | 등록 없이 변수로 선언                     |
| **`watch`**           | `watch()` · `watchEffect()`         | 선택 기준은 unit03 참고                   |
| **`mounted` 등**      | `onMounted()` 등                    | 훅 동작은 unit07 참고                     |

- Options API의 `this`는 `data`·`computed`·`methods`·`props`를 한 객체로 모은 프록시다. 모든 옵션이 이름 공간 하나를 공유하므로 TypeScript는 **옵션 객체 전체를 읽어야** `this`의 타입을 만들 수 있고, 이 추론이 동작하려면 `defineComponent()`로 감싸야 한다
- Composition API의 상태는 함수 안의 **지역 변수(클로저)**다. 변수 선언 자체에 타입이 붙으므로 별도 장치 없이 추론된다. Vue 공식 문서도 Options API는 타입 추론을 고려하지 않고 설계되었으며 TypeScript와는 Composition API 조합을 권장한다
- Composition API는 **Vue 3**의 기본 스타일이며 **Vue 2.7**에 백포트되었고, 2.6 이하에서는 `@vue/composition-api` 플러그인이 필요함

<br>

### 2. 관심사가 흩어지는 문제 — Options API의 한계

Options API는 코드를 **"종류"**(데이터인가, 메서드인가)로 나눈다. 컴포넌트가 커지면 기능 하나(예: 검색)의 코드가 여러 블록에 **흩어진다**.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/fe-vue/unit04/options-vs-composition-layout.png" width="100%">

위 그림에서 위쪽 빨간 글자가 한 블록에 섞인 기능이다. 검색 로직을 고치려면 네 블록을 오가야 하고, 다른 컴포넌트로 옮기려면 블록마다 조각을 뜯어내야 한다. 이 재사용 문제의 해법으로 mixin이 나왔고, mixin은 다시 다음 문제를 낳았다.

> 💡 작은 컴포넌트에서는 Options API의 "정해진 자리에 정해진 코드"가 오히려 읽기 쉽다. Composition API의 이점은 **컴포넌트가 커지고 기능이 여러 개 섞일 때** 드러난다. Vue 공식 문서도 Options API를 저·중 복잡도 시나리오에서 여전히 좋은 선택으로 설명한다.

<br>

### 3. mixin의 문제점

**mixin**은 Vue 2에서 옵션 블록을 다른 컴포넌트에 **병합**해 로직을 재사용하는 방식이다. 문제는 병합 규칙에서 나온다.

| **옵션 종류**                     | **같은 키가 충돌하면**                         |
| --------------------------------- | ---------------------------------------------- |
| **`data`**                        | 최상위 키 단위로 **뒤에 병합된 쪽이 대체** (Vue 3는 얕은 병합, Vue 2는 깊은 병합) |
| **`methods`·`computed`**          | 한 객체로 병합, 키가 겹치면 **뒤쪽이 승리**    |
| **생명주기 훅**                   | 덮어쓰지 않고 배열로 합쳐 **모두 실행**        |

병합 순서는 `mixins` 배열 순서 → 컴포넌트 자신의 옵션이다. 컴포넌트 자신이 항상 마지막이라 mixin을 이긴다. 이 규칙을 값으로 따라가 보면 다음과 같다.

```javascript
const mixinA = { data: () => ({ page: 1, user: { name: 'Kim', id: 1 } }) }
const mixinB = { data: () => ({ page: 10 }), methods: { reset() { this.page = 0 } } }
const mixinC = { methods: { reset() { this.page = -1 } } }
const Comp = { mixins: [mixinA, mixinB, mixinC], data: () => ({ user: { id: 2 } }) }

// this.page    → 10          (B가 A를 대체)
// this.user    → { id: 2 }   (Vue 3: user가 통째로 대체되어 name 소실 / Vue 2: { name: 'Kim', id: 2 })
// this.reset() → C의 reset   (B의 reset은 호출할 방법이 사라짐)
```

덮어쓰기는 런타임 병합 규칙이라 빌드 시점에는 걸러지지 않고, 값이 바뀐 결과로만 드러난다. 이름 충돌 외에도 세 가지가 더 있다.

| **문제**           | **설명**                                                                       |
| ------------------ | ------------------------------------------------------------------------------ |
| **출처 불명확**    | `this.page`가 어느 mixin에서 왔는지 컴포넌트 코드만 봐서는 알 수 없음. mixin이 많을수록 추적 비용이 증가함 |
| **암묵적 결합**    | 여러 mixin이 서로 협력하려면 공유 속성 키에 의존해야 해서 **암묵적으로 결합**됨 |
| **타입 추론 어려움** | 여러 mixin이 병합된 `this`의 타입을 TypeScript가 정확히 따라가기 어려움      |

> ⚠️ Vue 3에서도 `mixins` 옵션은 남아 있지만 공식 문서는 마이그레이션과 익숙함을 위해서만 유지한다고 밝히며 신규 코드에서는 컴포저블을 권장한다.

<br>

### 4. 컴포저블 — Composition API의 로직 재사용

**컴포저블(Composable)**은 반응형 상태와 로직을 캡슐화한 **일반 함수**다. 관례상 `use`로 시작하며, 인자를 명시적으로 받고 값을 명시적으로 반환한다.

```typescript
// composables/usePagination.ts
import { ref, computed } from 'vue'
export function usePagination(size = 20) {
  const page = ref(1)
  const offset = computed(() => (page.value - 1) * size)
  const next = () => { page.value++ }
  const prev = () => { if (page.value > 1) page.value-- }
  return { page, offset, next, prev }    // 무엇을 제공하는지 시그니처로 드러남
}
```

```vue
<script setup lang="ts">
import { usePagination } from '@/composables/usePagination'
import { useSearch } from '@/composables/useSearch'
const { page, offset, next } = usePagination(10)                // 출처가 import로 명확
const { page: resultPage } = usePagination(5)                   // 이름을 바꿔 구조 분해 → 이름 충돌 회피
const { keyword, results } = useSearch({ offset })              // 의존성을 인자로 명시
</script>
```

| **mixin의 문제** | **mixin**                                      | **컴포저블**                                    |
| ---------------- | ---------------------------------------------- | ----------------------------------------------- |
| **출처**         | 컴포넌트 안에 이름이 섞임                      | `import`와 구조 분해 이름으로 추적              |
| **이름 충돌**    | 같은 키는 한 객체에 병합되어 덮어씀            | 구조 분해 때 `page: resultPage`처럼 이름 변경   |
| **의존성**       | `this.xxx`가 있다고 가정                       | **인자**로 받아 시그니처에 드러남               |
| **독립 상태**    | 같은 키는 한 객체로 병합됨                     | 호출한 컴포넌트 인스턴스마다 자기 상태 사본을 가짐 (함수 안에서 `ref`를 새로 만들기 때문) |

> 💡 컴포저블이 `reactive` 객체를 반환하면 호출부에서 구조 분해할 때 반응성이 끊긴다(unit02 참고). 그래서 컴포저블은 **`ref`들을 담은 일반 객체**를 반환하거나, `reactive`를 쓸 경우 `toRefs()`로 감싸 반환하는 것이 관례다.

<br>

### 5. 활성 인스턴스와 컴포저블 작성 규칙

`this`가 없으므로 컴포넌트에 걸려 있던 기능은 `use` 함수로 꺼낸다. 라우터나 스토어도 `this.$router` 대신 `useRouter()` 같은 `useXxx()` 함수를 `setup`에서 호출해 얻는다.

이런 함수가 "어느 컴포넌트의 것인지" 아는 방법은 Vue가 `setup` 실행 동안 **현재 활성 인스턴스**를 기억해 두는 것이다. 훅 등록과 `watch` 연결은 이 인스턴스에 붙고, 언마운트 때 함께 정리된다. 그래서 컴포저블은 `<script setup>`이나 `setup()`에서 **동기적으로** 호출해야 한다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/fe-vue/unit04/active-instance-context.png" width="100%">

③ 구간(`setTimeout`·`.then` 콜백, 일반 `setup()`의 `await` 뒤)에서는 인스턴스가 비어 있어 훅이 어디에도 붙지 않고 `inject()`도 조상의 제공값을 찾지 못한다. 예외는 `<script setup>`의 최상위 `await`다. 컴파일러가 `await` 뒤에 활성 인스턴스를 복원해 주므로 그 뒤에서도 컴포저블을 호출할 수 있다.

컴포저블은 `useXxx`로 이름 짓고 `composables/`에 둔다. 입력이 `ref`·getter일 수 있으면 `toValue()`(3.3 이상)로 정규화하고, `onMounted`에서 등록한 리스너·타이머는 같은 컴포저블의 `onUnmounted`에서 정리한다. 정리 책임이 컴포저블 안에 있어야 호출하는 컴포넌트가 신경 쓰지 않는다.

<br>

### 6. `<script setup>`과 `setup()`의 차이

`<script setup>`은 Composition API를 SFC에서 쓰기 위한 **컴파일 타임 문법 설탕**이다. 공식 문서가 SFC와 Composition API를 함께 쓸 때 권장하는 문법이며, 일반 `setup()`과 다음이 다르다.

| **항목**              | **`setup()`**                          | **`<script setup>`**                           |
| --------------------- | -------------------------------------- | ---------------------------------------------- |
| **템플릿에 노출**     | 객체를 `return`해야 함                 | 최상위 선언이 자동 노출                        |
| **props·emits**       | `props`·`emits` 옵션으로 선언          | `defineProps`·`defineEmits` (unit05 참고)       |
| **렌더링**            | 템플릿이 인스턴스 프록시를 거침        | 템플릿이 같은 스코프의 렌더 함수로 컴파일됨    |
| **부모의 접근**       | 반환한 값이 공개 인스턴스에 노출       | **닫혀 있음** (unit07 참고)                    |

`<script setup>`이 표준처럼 쓰이는 이유는 세 가지다. 공식 문서가 장점으로 드는 **적은 보일러플레이트**와 **더 나은 런타임 성능**(템플릿이 같은 스코프의 함수로 컴파일되어 인스턴스 프록시 없이 변수를 직접 읽고, 변수명을 안전하게 줄일 수 있음), 그리고 타입만으로 props·이벤트를 선언할 수 있다는 점이다. `defineProps`·`defineEmits`는 import 없이 쓰는 컴파일러 매크로다. 런타임 선언과 타입 선언은 하나만 골라야 한다. props·emit 사용 규칙은 unit05, 템플릿 ref와 `defineExpose`는 unit07을 참고한다.

<br>

### 7. 두 API 비교와 선택 기준

| **항목**              | **Options API**                            | **Composition API**                                |
| --------------------- | ------------------------------------------ | -------------------------------------------------- |
| **구성 단위·재사용**  | 옵션 종류 · mixin                          | **기능(관심사)** · **컴포저블**                    |
| **TypeScript**        | `defineComponent()`로 감싸야 추론됨        | 일반 변수·함수라 **자연스럽게 추론됨**             |
| **번들 크기**         | Options API 지원 코드가 기본 포함됨        | Composition API만 쓴다면 빌드 설정으로 Options API 코드를 뺄 수 있음 |
| **학습 곡선**         | 낮음 (자리가 정해져 있음)                  | 반응성 원리(`ref`·`.value`) 이해 필요              |

- 신규 Vue 3 프로젝트라면 **Composition API + `<script setup>` + TypeScript**가 사실상 표준임.- Vue 2 레거시를 유지보수하거나 컴포넌트가 작고 팀이 Options API에 익숙하다면 Options API도 충분함
- 두 스타일을 섞으면 리뷰·온보딩 비용이 커지므로 하나로 통일하고, 점진적 이전 시에는 새 컴포넌트부터 Composition API로 작성함. Options API 컴포넌트 안의 `setup()` 옵션은 Composition API 기반 라이브러리를 붙일 때의 용도임

<br>

### 8. 면접·실무 체크포인트

| **질문**                                      | **핵심 답변**                                                                                         |
| --------------------------------------------- | ----------------------------------------------------------------------------------------------------- |
| **Composition API를 도입한 이유는?**          | **관심사 분산**과 **mixin의 이름 충돌·출처 불명확·암묵적 결합** 해결                                  |
| **`<script setup>`과 `setup()`의 차이는?**   | 컴파일 타임 문법 설탕. `return` 불필요, 타입 기반 props·emits, 프록시 없는 렌더, 기본적으로 닫힌 컴포넌트 |
| **자식 인스턴스에 접근하려면?**               | 템플릿 ref + 자식의 `defineExpose` (unit07 참고)                                                      |
| **`await` 뒤에 훅·`inject`를 쓰면?**          | 활성 인스턴스가 없어 동작하지 않음. 단 `<script setup>` 최상위 `await`는 컴파일러가 복원               |
