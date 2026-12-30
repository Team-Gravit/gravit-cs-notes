## ref와 reactive

unit01에서 본 Proxy 기반 반응성을 실제로 사용하는 두 API가 **`ref`**와 **`reactive`**다. 둘은 감싸는 대상과 접근 방식이 다르며, 특히 `.value` **언박싱(unwrapping) 규칙**과 **구조 분해 시 반응성이 끊기는 이유**는 Vue 3 면접의 단골 질문이다.

<br>

### 1. 두 API가 존재하는 이유

Proxy는 **객체만** 감쌀 수 있다. `new Proxy(1, {})`는 에러다. 그래서 숫자·문자열·불리언 같은 원시값을 반응형으로 만들려면 객체로 한 번 감싸야 하고, 그 역할을 하는 것이 `ref`다.

```typescript
import { ref, reactive } from 'vue'

const count = ref(0)                        // { value: 0 } 형태의 반응형 객체
const user = reactive({ name: '김철수', age: 20 })  // 객체를 Proxy로 감쌈

count.value++            // ref는 .value로 접근
user.age++               // reactive는 일반 객체처럼 접근
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/fe-vue/unit02/ref-vs-reactive.png" width="100%">

- **`reactive(obj)`**: 객체를 Proxy로 감싸 반환한다. 원시값은 감쌀 수 없다
- **`ref(value)`**: `{ value }` 형태의 **RefImpl 객체**를 만들고, `value` 속성의 getter/setter에서 추적·트리거한다. 객체를 넣으면 내부적으로 `reactive()`로 변환해 보관한다

> 💡 `ref`가 `.value`를 요구하는 것은 불편함이 아니라 **필연**이다. 원시값은 참조가 아니라 값으로 복사되기 때문에, "이 값을 가리키는 상자"를 만들어 상자를 주고받아야 변경을 추적할 수 있다.

<br>

### 2. 언박싱(unwrapping) 규칙

`ref`는 상황에 따라 `.value` 없이 접근된다. 정확히 언제 풀리는지 정리한다.

| **상황**                              | **`.value` 필요?**   | **예시**                         |
| ------------------------------------- | -------------------- | -------------------------------- |
| `<script>` 안에서 접근                | **필요**             | `count.value++`                  |
| `computed`·`watch` 콜백 안            | **필요**             | `computed(() => count.value * 2)` |
| `watch`의 소스 자리                   | 불필요 (ref 자체를 전달) | `watch(count, v => ...)`         |
| 템플릿의 **최상위** ref               | 불필요 (자동 언박싱) | `{{ count }}`                    |
| 템플릿의 **중첩** ref (일반 객체 속성) | 표현식 안에서 연산할 때 **필요**. 보간의 최종 값이면 자동으로 풀림 | `{{ obj.count + 1 }}` 은 필요, `{{ obj.count }}` 는 불필요 |
| `reactive` 객체의 속성으로 담긴 ref   | 불필요 (자동 언박싱). 단 `shallowReactive`에서는 풀리지 않음 | `state.count`                    |
| `reactive` **배열·Map** 안의 ref      | **필요**             | `list[0].value`                  |

```typescript
import { ref, reactive } from 'vue'

const count = ref(0)
const state = reactive({ count })    // reactive 안에 ref를 넣음
state.count++                        // 자동 언박싱 → count.value도 1
console.log(count.value === state.count)  // true — 같은 ref를 공유

const list = reactive([ref(1)])
console.log(list[0].value)           // 배열 안에서는 언박싱되지 않음
```

> ⚠️ 템플릿에서 `{{ obj.count + 1 }}`처럼 **일반 객체(`reactive`가 아닌) 안의 ref**를 연산하면 `[object Object]1`이 된다. 표현식 안에서는 최상위 ref만 언박싱되기 때문이다. `const { count } = obj`로 ref 자체를 최상위로 꺼내면 해결된다.

<br>

### 3. 구조 분해 시 반응성이 끊기는 이유

가장 흔한 실수다. 반응성은 **"Proxy를 통해 속성에 접근하는 행위"**를 가로채서 동작하는데, 구조 분해는 그 접근을 **딱 한 번** 실행하고 결과를 **일반 변수에 복사**한다. 꺼낸 값이 원시값이면 그 이후로는 Proxy를 거치지 않으므로 추적도 트리거도 일어나지 않는다. 중첩 객체를 꺼냈다면 그것도 Proxy라 내부 변경은 추적되지만, 원본 속성이 새 객체로 교체되면 따라가지 못한다.

```typescript
import { reactive } from 'vue'

const state = reactive({ count: 0 })

// 안티패턴: 구조 분해 → count는 그냥 숫자 0의 복사본
let { count } = state
count++                 // 일반 변수 증가. state.count는 여전히 0, 화면 갱신 없음

// 함수 인자로 넘길 때도 동일
function useCount(n: number) { /* n은 값 복사본 */ }
useCount(state.count)   // 이 시점의 0만 전달됨
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/fe-vue/unit02/destructure-break.png" width="100%">

위 그림의 아래 줄이 해결책이다. **`toRefs` / `toRef`로 "연결된 상자"를 꺼낸다.**

```typescript
import { reactive, toRefs, toRef } from 'vue'

const state = reactive({ count: 0, name: '홍길동' })

const { count, name } = toRefs(state)   // 각 속성을 ref로 변환 (원본과 양방향 연결)
count.value++                           // state.count도 1로 바뀜

const title = toRef(state, 'name')      // 특정 속성 하나만 연결
```

`toRefs`가 만든 ref는 내부적으로 `get value() { return state.count }`처럼 **원본 Proxy를 다시 읽는** 구조이므로 연결이 유지된다. 이것이 컴포저블(unit04 참고)에서 `reactive` 객체를 반환할 때 `toRefs`로 감싸는 이유다.

> 💡 같은 이유로 `reactive` 객체 **전체를 재할당**하는 것도 불가능하다. `state = reactive({...})`는 변수가 새 Proxy를 가리킬 뿐, 템플릿이 붙잡고 있던 옛 Proxy는 그대로다. 교체가 필요하면 `Object.assign(state, newObj)`을 쓰거나 처음부터 `ref`로 감싼다.

<br>

### 4. watch에 넘기는 소스 — 같은 원리

`watch(state.count, ...)`가 동작하지 않는 이유는 구조 분해와 같다. `state.count`는 호출 시점에 평가되어 숫자 `0`이 넘어가므로 추적할 통로가 없다. getter `() => state.count`로 감싸면 `watch`가 그 함수를 **직접 실행하면서** 안의 Proxy 접근을 의존성으로 기록하므로, 통로가 함수 안에 남는다. `watch`가 받는 소스의 종류와 `deep` 옵션은 unit03을 참고한다.

<br>

### 5. ref vs reactive 비교와 선택 기준

| **항목**              | **`ref`**                                   | **`reactive`**                               |
| --------------------- | ------------------------------------------- | -------------------------------------------- |
| **감쌀 수 있는 값**   | **모든 값** (원시값·객체·배열)              | 객체·배열·Map·Set만                          |
| **접근 방식**         | `.value` (템플릿 최상위는 자동 언박싱)      | 일반 객체처럼                                |
| **전체 재할당**       | **가능** (`x.value = newObj`)               | 불가능 (연결 끊김)                           |
| **구조 분해**         | ref 자체를 꺼내면 안전                      | 반응성 끊김 → `toRefs` 필요                  |
| **타입 추론**         | `Ref<T>`로 명확                             | 원본 타입 그대로                             |
| **적합한 용도**       | 단일 값, 교체되는 데이터(API 응답 등)       | 서로 묶여 다니는 필드 집합(폼 상태 등)       |

**선택 기준**

- 공식 문서는 `reactive`의 한계(원시값 불가, 객체 교체 불가, 구조 분해 불가) 때문에 **`ref()`를 기본 API로 권장**한다. 원시값·객체 모두 처리하고, 재할당·구조 분해에서 안전하며, 컴포저블의 반환값 형태도 일관된다
- `reactive`는 **여러 필드를 한 덩어리로 다루는 로컬 상태**(폼 입력, 좌표 등)에서 `.value`를 줄여 가독성을 높이고 싶을 때 사용한다
- 팀 내에서 둘을 섞어 쓸 때는 "언제 `.value`가 필요한가"를 매번 판단해야 하므로, **하나로 통일**하는 것이 실수를 줄인다

<br>

### 6. 객체·배열을 바꾸는 세 가지 방식

기본 `ref`는 deep이라 담긴 객체·배열의 내부 변경도 감지한다. 같은 결과를 내는 갱신 방식이 셋 있고, 차이는 **기존 객체의 참조가 유지되는가**다.

| **방식**         | **예**                                                         | **특징**                                              |
| ---------------- | -------------------------------------------------------------- | ----------------------------------------------------- |
| **내부 변경**    | `items.value.push(x)` · `user.value.age = 21`                  | 같은 객체 유지. 변경한 부분만 추적에 걸림             |
| **통째 교체**    | `items.value = data`                                           | `.value` 대입을 감지. 옛 객체를 쥔 변수는 낡은 값     |
| **제자리 덮어쓰기** | `Object.assign(state, data)` · `list.splice(0, list.length, ...data)` | 객체 유지. 속성별 대입이며 `Object.assign`은 사라진 키를 지우지 않음 |

| **상황**                                 | **선택과 이유**                                                                 |
| ---------------------------------------- | ------------------------------------------------------------------------------- |
| **서버 응답으로 목록·객체 전체 갱신**    | 통째 교체. 한 줄이고, 응답에서 빠진 항목이 남는 실수가 없으며, `shallowRef`에도 그대로 통한다 |
| **한 항목만 바꾸는 사용자 조작**         | 내부 변경. 전체를 다시 만들 필요가 없다                                         |
| **`reactive` 객체 또는 참조를 공유 중**  | 제자리 덮어쓰기. `reactive`는 재할당이 안 되고, 다른 곳이 쥔 참조도 유지된다    |

한 틱 안의 여러 변경은 한 번의 렌더로 합쳐지고(unit01 참고), 실제 DOM 비용은 갱신 방식이 아니라 `key`와 diff가 좌우한다(unit06 참고). 그래서 방식은 참조 유지 여부와 코드 단순함으로 고른다.

<br>

### 7. 얕은 반응성 — shallowRef와 shallowReactive

기본 `ref`·`reactive`는 **깊은(deep)** 반응성이다. 중첩된 객체까지 모두 Proxy로 감싸므로 데이터가 크면 비용이 든다. 최상위 변경만 추적하면 충분할 때는 얕은 버전을 쓴다.

```typescript
import { shallowRef, triggerRef } from 'vue'

// 수만 개의 행을 가진 대용량 데이터 — 내부 필드는 추적할 필요 없음
const rows = shallowRef<Row[]>([])

rows.value = await fetchRows()   // .value 교체만 추적됨 → 렌더 1회
rows.value.push(row)             // 내부 변경은 추적 안 됨 (화면 갱신 없음)
rows.value = [...rows.value, row] // 새 배열로 교체하면 추적됨
triggerRef(rows)                 // 내부를 바꾼 뒤 수동으로 트리거할 수도 있음
```

- **`shallowRef`**: `.value` 교체만 추적한다. 대용량 리스트, 외부 라이브러리 인스턴스 보관에 적합하다
- **`shallowReactive`**: 최상위 속성 변경만 추적한다
- **`markRaw`**: 객체에 "절대 반응형으로 만들지 말 것"을 표시한다. 차트·지도 인스턴스처럼 내부 상태가 방대한 객체에 사용한다 (unit01 참고)

> ⚠️ 얕은 반응성은 성능 최적화 수단이지 기본값이 아니다. "왜 화면이 안 바뀌지?"의 원인이 `shallowRef` 때문인 경우가 종종 있으므로, 사용 시 변수명이나 주석으로 의도를 드러내는 것이 좋다.

<br>

### 8. Vue 2와의 차이

- Vue 2에는 `ref`·`reactive`가 없고, `data()`가 반환한 객체 전체가 자동으로 반응형이 됨. 원시값도 `data`의 속성으로만 존재하므로 언박싱 개념 자체가 없었음
- Vue 2.7에서 Composition API가 백포트되어 `ref`·`reactive`를 쓸 수 있지만, 내부 구현은 여전히 `Object.defineProperty`이므로 unit01의 감지 한계가 그대로 적용됨
- Vue 3의 `reactive`가 반환하는 것은 **원본과 다른 Proxy**이지만, Vue 2의 `data`는 원본 객체 자체를 변환하므로 `state === raw` 비교 결과가 다름

<br>

### 9. 면접·실무 체크포인트

| **질문**                                              | **핵심 답변**                                                                                         |
| ----------------------------------------------------- | ----------------------------------------------------------------------------------------------------- |
| **`ref`는 왜 `.value`가 필요한가?**                   | Proxy는 객체만 감쌀 수 있어 원시값을 `{ value }` **상자**에 넣기 때문. 상자를 통해야 추적·트리거가 가능 |
| **템플릿에서 `.value`가 필요 없는 이유는?**           | 컴파일러가 **최상위 ref를 자동 언박싱**함. 중첩된 ref는 `{{ obj.count }}`처럼 보간의 최종 값일 때만 풀림                                   |
| **`reactive` 객체를 구조 분해하면 왜 반응성이 끊기나?** | 구조 분해는 Proxy를 **한 번만 거쳐 값을 복사**하므로 이후 접근이 추적되지 않음. `toRefs`로 해결       |
| **`reactive`의 속성 하나를 watch하려면?**             | getter로 감싼다: `watch(() => state.count, cb)`. 값을 넘기면 숫자라서 추적할 통로가 없음              |
| **`ref`와 `reactive` 중 무엇을 기본으로 쓰나?**       | **`ref`**. 모든 값을 감쌀 수 있고 재할당·구조 분해에 안전함                                           |
| **`reactive`에 새 객체를 대입하면?**                  | 변수만 새 Proxy를 가리키고 기존 구독은 옛 Proxy에 남아 **연결이 끊김**                                |
| **서버 목록은 교체와 제자리 변경 중 무엇을 쓰나?**    | 기본은 `.value` 통째 교체. 참조를 유지해야 하거나 `reactive`일 때만 `Object.assign`·`splice`          |
| **대용량 데이터의 반응성 비용을 줄이려면?**           | `shallowRef`·`shallowReactive`·`markRaw`로 **깊은 변환을 회피**                                       |

반응형 값을 소비하는 `computed`·`watch`의 동작은 **unit03**을 참고한다.
