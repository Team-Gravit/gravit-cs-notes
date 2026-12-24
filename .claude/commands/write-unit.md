새로운 CS 개념노트 unit 파일을 작성한다.

## 사용법
`/write-unit <subject> <topic>`

예시:
- `/write-unit web-security XSS공격`
- `/write-unit algorithm 위상정렬`
- `/write-unit network HTTP헤더`

## Arguments
$ARGUMENTS 형식: `<subject> <topic>` — 첫 번째 토큰은 subject 디렉토리명, 나머지는 주제명(한국어).

---

## 실행 지침

### Step 1 — 출력 경로 결정

1. `$ARGUMENTS`를 파싱해 `SUBJECT`(첫 번째 공백 구분 토큰)와 `TOPIC`(나머지 전체)을 추출한다.
2. `CLAUDE.md` 섹션 1의 "Next Unit to Create" 컬럼에서 해당 subject의 다음 번호를 확인한다.
3. 출력 경로: `notes/<SUBJECT>/unit{NN}.md`

   **web-security 예외:** `web-security/unit01/unit01.md`(빈 파일)가 존재하고
   `web-security/unit01.md`가 없는 경우, unit02가 아닌 `web-security/unit01.md`에 작성한다.

4. 경로를 확정한 뒤 Step 2로 진행한다.

### Step 2 — 자료 수집 (병렬 WebSearch)

다음 검색을 동시에 실행한다. **1차 출처(공식 문서, RFC, 표준, 교재)를 우선**하고,
블로그는 면접 출제 경향을 파악하는 용도로만 쓴다. 블로그만으로는 결과가 블로그 글의
평균(교과서 요약 수준)으로 수렴한다.

- 검색 1: "`TOPIC` official documentation" 또는 관련 RFC·명세 (영문)
- 검색 2: "`TOPIC` how it works step by step" (영문)
- 검색 3: "`TOPIC` common misconceptions" (영문)
- 검색 4: "`TOPIC` 면접 질문 꼬리질문" (한국 출제 경향 파악용)

수집한 정보를 종합해 정확하고 충분한 내용을 확보한다. 기술적 사실은 절대 임의로 만들지 않는다.
버전·기본값·수치는 출처에서 확인한 값만 쓰고, 확인하지 못했으면 "버전·설정에 따라 다를 수 있음"으로
얼버무리지 말고 그 문장을 뺀다.

### Step 3 — 개념노트 작성

`CLAUDE.md`의 모든 규칙을 따라 완성된 unit 파일을 작성한다.

**작성 전 체크리스트:**
- [ ] 파일 최상단이 `## TOPIC명` (H2) 인가
- [ ] `###` 섹션이 4개 이상인가
- [ ] `<br>` 태그가 모든 섹션 사이에 있는가
- [ ] callout 블록(`> 💡` 또는 `> ⚠️`)이 2개 이상인가
- [ ] 언어 명시 fenced code block이 1개 이상인가
- [ ] 비교 또는 요약 표가 1개 이상인가
- [ ] 전체 한국어 (코드 키워드 제외)
- [ ] 복잡도가 있는 주제면 복잡도 표 포함
- [ ] 상호작용·시간 순서·상태 변화가 있는 개념이면 **실제 그림**이 있는가 (`CLAUDE.md` §7-1, ASCII 그림 금지)
- [ ] 세부 설명보다 **구조(조건·단계·분류 표)가 먼저** 나오는가
- [ ] 200줄 이하인가. 넘는다면 늘어난 부분이 모두 예상 꼬리질문에 답하는가
- [ ] 표가 3열 이하인가 (모바일 가로 스크롤 방지)
- [ ] "버전·설정에 따라 다를 수 있음" 같은 회피성 문장이 없는가

**권장 섹션 구성** (질문 순서로 구성, 주제에 맞게 조정):
```
## TOPIC명

(개요 1–2문장: 이 개념이 없으면 어떤 문제가 생기고, 이 개념이 그걸 어떻게 푸는가)

<img src=".../SUBJECT/unit{NN}/<핵심-그림>.png" width="100%">   ← 개념 전체를 한눈에

<br>

### 1. 왜 필요한가        ← 없을 때의 문제, 대안의 한계

### 2. 어떻게 동작하나    ← 구조 먼저(표·단계), 그다음 그림으로 따라가기

### 3. 구현 예시          ← 코드블록 (코드가 있는 주제)

### 4. 어디서 깨지나      ← 함정, 흔한 오해, 성능 한계. 원리에서 도출

### 5. 무엇과 비교되나    ← 비교 표(3열 이하), 선택 기준
```

"장점 / 단점" 섹션을 따로 두지 않는다. 장단점은 동작 원리에서 도출해 2·4·5절에 녹인다.
목표 분량: 80–200줄. 기준 노트: `operating-system/unit09.md`, `common-server/unit10.md`.

### Step 3-1 — 그림 그리기

상호작용·시간 순서·상태 변화가 있는 개념이면 `tools/diagram/STYLE.md` 규격으로 그림을 그린다.

1. SVG를 `tools/diagram/src/<SUBJECT>/unit{NN}/<이름>.svg`에 작성한다 (두 주체의 시간 흐름은 `tools/diagram/seq.py`)
2. `python3 tools/diagram/render.py <파일>.svg`로 PNG를 만든다 (`images/<SUBJECT>/unit{NN}/<이름>.png`에 저장된다)
3. 생성된 PNG를 직접 열어(Read) 글자 겹침·잘림이 없는지 확인한다
4. 노트에는 `CLAUDE.md` §7의 URL로 넣고, SVG와 PNG를 노트와 같은 커밋에 담도록 결과 요약에 파일 목록을 적는다

### Step 4 — 파일 저장 및 결과 출력

결정된 경로에 파일을 Write로 저장한 뒤 아래 형식으로 요약을 출력한다:

```
✅ 파일 생성 완료
경로: notes/<SUBJECT>/unit{NN}.md
주제: TOPIC
섹션 수: N개
줄 수: N줄
```

작성 후 `CLAUDE.md` 섹션 8의 "Minimum Requirements"를 기준으로 self-check를 수행한다.
미달 항목이 있으면 즉시 수정한 뒤 파일을 저장한다.
