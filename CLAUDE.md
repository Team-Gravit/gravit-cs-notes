# CLAUDE.md

This file provides guidance to Claude Code when working in this repository.
Read this file completely before creating, editing, or reviewing any unit file.

---

## 1. Repository Overview

Team-Gravit CS educational notes repository. All content is written in **Korean**
(variable names and language keywords in code blocks are the only exception).
Pure documentation repo — no build tools, linters, or test frameworks.
Measurement and bulk-improvement tooling (the harness) also lives in this repo.
Start from `.claude/skills/improve-notes/SKILL.md`: it is the single entry point
(batch improvement, editing one note, writing a new note), shows the flow and holds the code;
the four agents it runs (`.claude/agents/`) are the source of truth for their prompts, models and tools.
`eval/` holds data only (hidden questions, golden labels, work logs, results); only `objectives/` and `ontology/` are committed, the rest is git-ignored — never commit it. Diagram tools are in `tools/diagram/`; to draw or fix only a diagram, use `.claude/skills/draw-diagram/SKILL.md`.
Notes live under `notes/` (moved from the root on 2026-12-23). Note paths in this file such as
`algorithm/unit18.md` are relative to `notes/`; images live in `images/<subject>/unit{NN}/` (§7).

**Subjects and their current unit status:**

CS 기초 6과목:

| Subject             | Current Last Unit | Next Unit to Create |
| ------------------- | ----------------- | ------------------- |
| `algorithm/`        | unit23            | unit24              |
| `data-structure/`   | unit12            | unit13              |
| `database/`         | unit21            | unit22              |
| `network/`          | unit22            | unit23              |
| `operating-system/` | unit14            | unit15              |
| `web-security/`     | unit13            | unit14              |

개편안 신규 챕터 18과목 (2026-09-08 추가, JavaScript는 2026-12-31 추가, 챕터명 `카테고리 · 챕터` → 디렉터리 `<category>-<chapter>`):

| Subject             | Chapter               | Current Last Unit | Next Unit to Create |
| ------------------- | --------------------- | ----------------- | ------------------- |
| `common-server/`    | Common · Server       | unit12            | unit13              |
| `common-web/`       | Common · Web          | unit10            | unit11              |
| `common-aos/`       | Common · AOS          | unit10            | unit11              |
| `common-ios/`       | Common · iOS          | unit10            | unit11              |
| `be-spring/`        | BE · Spring           | unit11            | unit12              |
| `be-nodejs/`        | BE · Node.js          | unit09            | unit10              |
| `be-django/`        | BE · Django           | unit09            | unit10              |
| `fe-react/`         | FE · React            | unit10            | unit11              |
| `fe-vue/`           | FE · Vue.js           | unit07            | unit08              |
| `fe-nextjs/`        | FE · Next.js          | unit09            | unit10              |
| `mobile-android/`   | Mobile · Android      | unit10            | unit11              |
| `mobile-ios/`       | Mobile · iOS          | unit09            | unit10              |
| `lang-java/`        | Language · Java       | unit10            | unit11              |
| `lang-kotlin/`      | Language · Kotlin     | unit09            | unit10              |
| `lang-typescript/`  | Language · TypeScript | unit07            | unit08              |
| `lang-python/`      | Language · Python     | unit08            | unit09              |
| `lang-swift/`       | Language · Swift      | unit08            | unit09              |
| `lang-javascript/`  | Language · JavaScript | unit16            | unit17              |

> ⚠️ 기존 유닛의 번호 변경·통합·이동은 금지한다. 문제 플랫폼이 챕터-유닛-레슨 구조로
> 유닛 번호에 매핑되어 있으므로, 새로운 개념은 항상 각 과목의 마지막 유닛 번호
> 다음부터 **추가**하는 방식으로만 확장한다. (`docs/curriculum.md` 적용 방침 참고)

---

## 2. File Naming Rules

- Pattern: `unit{NN}.md` — always two-digit zero-padded number
- Location: directly inside the subject directory under `notes/` — `notes/<subject>/unit{NN}.md`
- Examples: `notes/algorithm/unit18.md`, `notes/database/unit15.md`
- Never create subdirectories for units

---

## 3. Mandatory Markdown Structure

Every unit file MUST follow this exact heading hierarchy.
Do NOT use H1 (`#`) or H4+ (`####`) anywhere in unit files.

```markdown
## UNIT 주제명

(개요 1–2문장)

<br>

### 1. 소주제명

### 2. 소주제명

### 2-1. 세부 소주제명

### 2-2. 세부 소주제명
```

- File starts at `##` (H2) — this is the top-level title
- Sub-sections use `###` (H3) with sequential numbers: `### 1.`, `### 2.`
- Sub-sub-sections: `### 2-1.`, `### 2-2.` format
- H4 and below are **forbidden** — use `**bold text**` as sub-labels instead
- Insert `<br>` between every section for visual spacing
- Use `---` horizontal rules sparingly — only for major structural divisions

---

## 4. Callout Formats

Two callout types — use exactly these formats, no variations:

```markdown
> 💡 팁이나 보충 설명 내용

> ⚠️ 주의해야 할 내용
```

- `> 💡` — tips, supplementary explanations, language-specific notes
- `> ⚠️` — warnings, exceptions, common pitfalls, performance limitations

The apps choose the box from the first character of the block quote (웹·Android 적용 예정),
so this format is a contract with the apps:

| **노트에 쓰는 글** | **앱이 그리는 상자** |
| --- | --- |
| `> 💡 내용` | 「알아두기」 상자 |
| `> ⚠️ 내용` | 「주의」 상자 |
| `> 내용` | 표시 없는 기본 상자 |

- Put exactly one marker, at the very start of the block quote, followed by a space
- Do not write the box title (`알아두기`, `주의`) — the app adds it
- One block quote is one box. Separate two boxes with a blank line
- Do not use other emoji as markers. The app shows them in the default box
- Do not use `❗️**제목**:` in new notes — write `> ⚠️` instead. When editing an existing
  note, change its `❗️` lines to `> ⚠️` as well

---

## 5. Table Format

Use tables for comparisons, classifications, and complexity summaries.

```markdown
| **항목**     | **설명**      | **예시**         |
| ------------ | ------------- | ---------------- |
| **O(1)**     | 상수 시간     | 배열 인덱스 접근 |
```

- Header cells use `**bold**`
- Key values in data cells use `**bold**`
- Align separator dashes with at least 3 dashes per cell
- Use 4 columns or fewer with short phrases in cells. 5 or more columns scroll sideways on a
  360px phone: split the table or swap rows and columns first. If the concept really needs
  more, follow §7-3
- Write `|` inside a cell as `\|`, even inside backticks — otherwise the rest of the row is cut off

---

## 6. Code Block Format

Always specify the language identifier. Use plain blocks (no language) only for
short step-by-step value traces (e.g., array state after each step).
Do NOT draw diagrams as ASCII art — use real diagram images (§7-1).

````markdown
```python
arr = [1, 2, 3]
for x in arr:
    print(x)
```

```java
int[] arr = new int[5];
```

```
[3, 1, 2] → [1, 3, 2] → [1, 2, 3]   # value trace — no language tag
```
````

---

## 7. Image Format

Images are stored in this repo under `images/` (merged from `Team-Gravit/gravit-images` on 2026-12-25).
Commit images together with the note that uses them. Do not use the old `gravit-images` URLs.
Always use absolute raw GitHub URLs. Relative paths are forbidden.

```markdown
<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/<subject>/unit{NN}/<filename>.png" alt="그림이 보여 주는 내용 한 문장" width="100%">
```

- `width="100%"` is mandatory on every image tag
- Path structure: `images/<subject>/unit{NN}/<filename>`
- Examples:
  - `images/data-structure/unit01/image.png`
  - `images/algorithm/unit11/image1.png`
  - `images/database/unit01/image2.png`
- When writing a new unit and image filenames are not yet confirmed, insert a placeholder:
  ```markdown
  <img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/<subject>/unit{NN}/image1.png" width="100%">
  ```

### 7-1. Diagrams (2026-12-11)

Blind comparisons showed ASCII diagrams hurt readability, and the pilot notes with real
diagrams were preferred in 5/5 pairs. Draw diagrams as real images following
`tools/diagram/STYLE.md` (그래빗 다이어그램 규격).

- **When required**: any concept where several actors interact, order in time matters,
  or a structure changes state step by step (deadlock, transaction anomalies, TCP
  retransmission, connection pool, hash collision, ...)
- **Time order**: never explain it in prose alone. If a diagram would be too much, a short code
  example with the time written in comments is enough (`lang-javascript/unit14.md` §6)
- **New diagrams (2026-12-31)**: use the soft style (STYLE.md v1). Write a short JSON → `python3 tools/diagram/render.py <file>.json` → PNG.
  The SVG steps below are for editing existing v0 diagrams. Do not mix the two styles in one note
- **How (v0)**: write SVG → `python3 tools/diagram/render.py <file>.svg` → PNG (1440px wide)
  - Two actors over time: use `tools/diagram/seq.py`
  - Canvas width 720, minimum font size 28 (readable on a 360px phone screen)
- **Where**:
  - Source: `tools/diagram/src/<subject>/unit{NN}/<name>.json` (v1) or `.svg` (v0) (this repo)
  - PNG: `images/<subject>/unit{NN}/<name>.png` (this repo, written by `render.py`)
- **Names**: descriptive (`deadlock-cycle.png`), not `image1.png`
- **Alt text**: new images need `alt="..."` saying in one sentence what the diagram shows
- **Body text**: do not re-explain the diagram; tell the reader what to look at in it
- Reference: `operating-system/unit09.md`, `common-server/unit01.md` §2-1, `common-server/unit10.md` §2

### 7-2. 앱 화면에서 깨지지 않게 쓰기 (2027-01-01)

노트는 웹과 Android 앱이 각자 그린다. GitHub에서 잘 보여도 앱에서는 내용이 사라질 수 있다.

**HTML 태그**는 아래 다섯 개를 기본으로 쓴다. 웹은 모르는 태그를 지운다.

| **태그** | **쓰는 곳** |
| --- | --- |
| `<img>` | 그림 (§7) |
| `<br>` | 섹션 사이(§3), 표 칸 안의 줄바꿈 |
| `<sup>`, `<sub>` | 2<sup>12</sup>, log<sub>2</sub>n |
| `<a id="이름"></a>` | 절의 이름 |

- **꺾쇠가 들어간 코드**: `List<String>`, `<button>`은 꼭 백틱으로 감싼다. 감싸지 않으면 태그로 읽혀 사라진다
- **수식**: LaTeX(`$\frac{a}{b}$`)를 쓰지 않고 `(a + b) / b`처럼 한 줄로 쓴다
- **절 이름**: 새 노트와 하네스로 개선하는 노트는 `###` 제목 바로 위에 `<a id="pass-object"></a>`를 적고 한 줄 비운다. 영어 소문자와 `-`로 짓고, 문제와 링크가 이 이름을 가리키므로 **한번 정하면 제목이나 번호가 바뀌어도 그대로 둔다**
- **설명 상자**: 짧은 글만 넣는다. 코드와 표는 상자 밖에 둔다
- **색과 위치로 가리키지 않기**: "위의 빨간 부분" 대신 이름을 적는다. 앱마다 색과 배치가 다를 수 있다

앱이 지원한 뒤부터 쓰는 것 (그 전에는 쓰지 않는다):

- **다른 노트 링크**: `[동기화와 병행성](../operating-system/unit08.md#절-이름)`. 지금은 `(operating-system unit08 참고)`로 적는다
- **그림의 실제 크기**: `width="1440" height="1284"`. 지금은 `width="100%"`로 적는다

### 7-3. 표와 태그의 기본값을 벗어나야 할 때

기본값을 지키려고 개념 설명을 망가뜨리지 않는다. 벗어나는 편이 낫다고 판단하면 AI든 사람이든 **먼저 개발자에게 알리고 확인을 받는다.** 어느 노트의 무엇을, 왜, 기본값 안에서는 왜 안 되는지를 함께 적는다.

| **벗어나는 것** | **확인받은 뒤** |
| --- | --- |
| **5열 이상의 표** | `tools/note-exceptions.txt`에 이유와 함께 적고 쓴다 |
| **목록에 없는 태그** | 웹과 Android가 **먼저 지원한 뒤** 위의 표와 `tools/check_note.py`의 `TAGS`에 더하고 쓴다 |

표는 열이 많아도 옆으로 밀어서 볼 수 있지만, 태그는 앱이 지원하기 전에는 확인을 받아도 사라진다.

---

## 8. Quality Standards

### Minimum Requirements (a file failing any of these needs improvement)

| Check                    | Minimum                               |
| ------------------------ | ------------------------------------- |
| Line count               | ≥ 60 lines                            |
| Sections (`###`)         | ≥ 4 distinct `###` sections           |
| Callouts                 | ≥ 2 callout blocks (`> 💡` or `> ⚠️`) |
| Code example or diagram  | ≥ 1 fenced code block if the topic has code/config/queries; otherwise ≥ 1 diagram image |
| `<br>` spacing           | Present between every section         |
| Language                 | 100% Korean (code keywords excepted)  |

### Target Quality (reference: `operating-system/unit09.md`, `common-server/unit10.md`)

- 80–200 lines. Go past 200 only when each extra part answers a likely follow-up question
- 4–10 sections
- **Structure first**: show the frame (conditions, steps, categories) as a short table or
  numbered list before details and examples. Avoid long bullet lists of unrelated facts
- **Real diagram images** for interaction, time order, or state change (§7-1). No ASCII art
- At least one comparison table (4 columns or fewer, §5)
- At least one code block showing implementation or usage, where the topic has code
- 2–4 callout blocks distributed throughout
- Complexity analysis table where applicable
- Short paragraphs: one idea per paragraph

### 8-1. 말투와 용어 (2026-12-31)

- 새 노트는 **담백한 해요체**로 쓴다. 규칙은 `docs/writing-guide.md`, 과목별 용어는 `docs/glossary/README.md`에서 찾는다
- 기존 노트는 "~다" 말투를 유지한다. 한 노트 안에서 두 말투를 섞지 않는다
- 해요체 노트를 쓰거나 고치면 `python3 tools/check_note.py <노트>`를 돌린다
- **모든 과목의 노트**를 쓰거나 고친 뒤에는 `python3 tools/check_note.py --render <노트>`로 앱에서 깨지는 곳이 없는지 확인한다 (§7-2)
- **모든 과목의 노트**를 쓰거나 고친 뒤에는 말투와 관계없이 `docs/writing-guide.md`의 "다 쓴 뒤 다시 읽으며 묻는 질문"으로 확인한다

---

## 9. Content Inclusion Criteria

Include a topic only if it meets at least one criterion:

- Frequently tested in Korean coding interviews (e.g., backtracking, Dijkstra, DP)
- Fundamental CS concept required by Korean CS curricula
- Essential prerequisite for understanding other units in this repo

Exclude topics outside CS fundamentals scope:
- Advanced ML/AI topics (e.g., reinforcement learning algorithms)
- Framework-specific APIs
- Topics not relevant to the core five subjects


### 9-1. 유닛 간 중복과 참조 (2026-12-12)

학습자는 앱에서 모든 챕터의 노트를 오가며 볼 수 있다. 그래서 한 개념은 **담당 유닛 한 곳**에서만 설명하고, 다른 노트는 참조로 넘긴다.

- 담당 유닛: §10·§11 주제표에서 그 개념이 주제인 유닛. 같은 챕터든 다른 챕터든 같다
- 다른 유닛의 개념이 이 노트의 흐름에 필요하면 **한두 문장 + 참조**로 끝낸다: 같은 과목은 `(unit05 참고)`, 다른 과목은 `(operating-system unit08 참고)`
- 그 개념만을 위한 문단·표·코드·그림·절은 만들지 않는다
- 담당 유닛에 아직 그 내용이 없으면 지우지 말고 짧게 두고, 담당 유닛을 개선할 때 옮긴다

---

## 10. Subject Unit Topic Map

### algorithm (unit01–23)

| Unit   | Topic                                   |
| ------ | --------------------------------------- |
| unit01 | 시간 복잡도와 Big-O 표기법              |
| unit02 | 공간 복잡도                             |
| unit03 | 브루트 포스                             |
| unit04 | 백트래킹                                |
| unit05 | 버블 정렬                               |
| unit06 | 선택 정렬                               |
| unit07 | 삽입 정렬                               |
| unit08 | 합병 정렬                               |
| unit09 | 퀵 정렬                                 |
| unit10 | 힙 정렬                                 |
| unit11 | 기수 정렬                               |
| unit12 | 위상 정렬                               |
| unit13 | DFS·BFS                                 |
| unit14 | 그리디 알고리즘                         |
| unit15 | 다이내믹 프로그래밍                     |
| unit16 | 최소 신장 트리(MST)                     |
| unit17 | 최단 경로 알고리즘                      |
| unit18 | 재귀와 분할 정복                        |
| unit19 | 이진 탐색                               |
| unit20 | 파라메트릭 서치와 lower/upper bound     |
| unit21 | 투 포인터와 슬라이딩 윈도우             |
| unit22 | 동적 프로그래밍 활용                    |
| unit23 | 문자열 탐색 — KMP                       |

### data-structure (unit01–12)

| Unit   | Topic                             |
| ------ | --------------------------------- |
| unit01 | 배열(Array)                       |
| unit02 | 연결리스트(Linked List)           |
| unit03 | 스택과 큐(Stack & Queue)          |
| unit04 | 트리(Tree)                        |
| unit05 | 이진 트리와 이진 탐색 트리(BST)   |
| unit06 | 힙(Heap)                          |
| unit07 | 트라이(Trie)                      |
| unit08 | 균형 이진 탐색 트리               |
| unit09 | 해시테이블(Hash Table)            |
| unit10 | 그래프(Graph)                     |
| unit11 | 덱(Deque)과 우선순위 큐           |
| unit12 | 유니온-파인드(Union-Find)         |

### database (unit01–21)

| Unit   | Topic                                     |
| ------ | ----------------------------------------- |
| unit01 | 데이터 모델링 기본                        |
| unit02 | 식별 관계와 비식별 관계                   |
| unit03 | 관계형 모델 개념                          |
| unit04 | 키(Key)                                   |
| unit05 | 외래키와 제약 조건                        |
| unit06 | DDL                                       |
| unit07 | DML                                       |
| unit08 | 서브쿼리 기초                             |
| unit09 | 조인(JOIN)                                |
| unit10 | 페이징(Pagination)                        |
| unit11 | 뷰(View)                                  |
| unit12 | 정규화(Normalization)                     |
| unit13 | 트랜잭션(Transaction)                     |
| unit14 | 인덱스(Index)                             |
| unit15 | SQL 개요와 명령어 분류                    |
| unit16 | 집계 함수와 GROUP BY·HAVING               |
| unit17 | 동시성 제어 — 격리 수준·락·MVCC           |
| unit18 | SQL 튜닝과 실행 계획                      |
| unit19 | 커넥션과 커넥션 풀                        |
| unit20 | 확장 전략 — 파티셔닝·샤딩·레플리케이션    |
| unit21 | NoSQL과 CAP 이론                          |

### network (unit01–22)

| Unit   | Topic                                |
| ------ | ------------------------------------ |
| unit01 | 네트워크 기초                        |
| unit02 | 네트워크 토폴로지                    |
| unit03 | 프로토콜과 계층 구조                 |
| unit04 | 데이터 단위와 캡슐화                 |
| unit05 | 물리 계층                            |
| unit06 | 데이터 링크 계층                     |
| unit07 | 네트워크 계층                        |
| unit08 | 서브넷과 라우팅                      |
| unit09 | TCP                                  |
| unit10 | 포트(Port)                           |
| unit11 | 응용 계층                            |
| unit12 | 웹 접속 과정과 데이터 흐름           |
| unit13 | 무선 네트워크                        |
| unit14 | 네트워크 보안                        |
| unit15 | ARP와 DHCP                           |
| unit16 | TCP 신뢰성 — 흐름·혼잡·오류 제어     |
| unit17 | DNS                                  |
| unit18 | HTTP 심화 — 버전과 캐시              |
| unit19 | HTTPS와 TLS                          |
| unit20 | 쿠키·세션·토큰                       |
| unit21 | REST API                             |
| unit22 | 로드밸런싱·프록시·CDN                |

### operating-system (unit01–14)

| Unit   | Topic                     |
| ------ | ------------------------- |
| unit01 | 운영체제 개요             |
| unit02 | 프로세스 기초             |
| unit03 | 시스템 콜                 |
| unit04 | 인터럽트                  |
| unit05 | 프로세스 관리             |
| unit06 | 스레드와 멀티스레딩       |
| unit07 | CPU 스케줄링              |
| unit08 | 동기화와 병행성           |
| unit09 | 데드락                    |
| unit10 | 메모리 관리 기초          |
| unit11 | 가상 메모리               |
| unit12 | 페이지 관리               |
| unit13 | 캐시 메모리               |
| unit14 | 파일 시스템과 디스크 관리 |

### web-security (unit01–13)

| Unit   | Topic                             |
| ------ | --------------------------------- |
| unit01 | 웹 보안 기초와 OWASP Top 10       |
| unit02 | SQL 인젝션                        |
| unit03 | XSS                               |
| unit04 | CSRF                              |
| unit05 | SOP와 CORS                        |
| unit06 | 인증과 인가 — 세션 vs JWT         |
| unit07 | 세션 공격 — 하이재킹·고정         |
| unit08 | 암호학 기초                       |
| unit09 | 비밀번호의 안전한 저장            |
| unit10 | HTTPS 인증서와 CA 체인            |
| unit11 | 파일 업로드 취약점                |
| unit12 | SSRF·오픈 리다이렉트·클릭재킹     |
| unit13 | 접근 통제와 시큐어 코딩           |

---

## 11. New Chapter Unit Topic Map (2026-09-08)

개편안 문서(`docs/curriculum.md` 및 신규 챕터-유닛 표) 기반으로 추가된 챕터. 그림은 §7-1 규격의 실제 이미지를 사용한다. (2026-12-11 변경: 이전에는 ASCII 다이어그램을 썼으며, 기존 노트의 ASCII 다이어그램은 순차적으로 교체한다.)

### common-server (unit01–12) — Common · Server

| Unit   | Topic |
| ------ | ----- |
| unit01 | 트랜잭션과 격리 수준 |
| unit02 | 인덱스와 실행 계획 |
| unit03 | 동시성 제어와 락 |
| unit04 | 분산 환경의 정합성 |
| unit05 | 캐시 전략 |
| unit06 | 비동기 메시징 |
| unit07 | 데이터베이스 확장 |
| unit08 | HTTP와 REST API 설계 |
| unit09 | 인증과 인가 |
| unit10 | 트래픽 처리와 자원 관리 |
| unit11 | 배포와 무중단 전환 |
| unit12 | 관측성 |

### common-web (unit01–10) — Common · Web

| Unit   | Topic |
| ------ | ----- |
| unit01 | 브라우저 렌더링 파이프라인 |
| unit02 | Reflow와 Repaint |
| unit03 | 이벤트 루프와 실행 순서 |
| unit04 | 리소스 로딩과 파서 차단 |
| unit05 | 렌더링 전략 |
| unit06 | 브라우저 저장소와 세션 유지 |
| unit07 | 동일 출처 정책과 CORS |
| unit08 | 웹 보안 |
| unit09 | HTTP 캐싱 |
| unit10 | 웹 성능 지표와 측정 |

### common-aos (unit01–10) — Common · AOS

| Unit   | Topic |
| ------ | ----- |
| unit01 | 4대 컴포넌트와 인텐트 |
| unit02 | 액티비티와 프래그먼트 생명주기 |
| unit03 | 구성 변경과 상태 보존 |
| unit04 | 프로세스 수명과 메모리 압력 |
| unit05 | 메모리 누수 패턴 |
| unit06 | 백그라운드 작업 |
| unit07 | 데이터 저장소 선택 |
| unit08 | 네트워크 계층 |
| unit09 | 앱 아키텍처 |
| unit10 | 권한과 보안 |

### common-ios (unit01–10) — Common · iOS

| Unit   | Topic |
| ------ | ----- |
| unit01 | 앱 생명주기와 상태 전이 |
| unit02 | 뷰 컨트롤러 생명주기 |
| unit03 | 메모리 압력과 백그라운드 종료 |
| unit04 | 셀 재사용과 리스트 성능 |
| unit05 | 데이터 영속화 선택 |
| unit06 | 네트워크 계층 |
| unit07 | 샌드박스와 앱 간 공유 |
| unit08 | 앱 아키텍처 |
| unit09 | 푸시 알림 |
| unit10 | 권한과 프라이버시 |

### be-spring (unit01–11) — BE · Spring

| Unit   | Topic |
| ------ | ----- |
| unit01 | IoC/DI와 빈 생명주기 |
| unit02 | AOP와 프록시 동작 |
| unit03 | 요청 처리 흐름 |
| unit04 | 요청 전후 처리 계층 |
| unit05 | 트랜잭션 추상화 |
| unit06 | 영속성 컨텍스트 |
| unit07 | 연관관계와 N+1 |
| unit08 | JPA 쓰기와 식별자 전략 |
| unit09 | 예외 처리와 응답 규약 |
| unit10 | 인증·인가 필터 체인 |
| unit11 | 스레드와 커넥션 자원 관리 |

### be-nodejs (unit01–09) — BE · Node.js

| Unit   | Topic |
| ------ | ----- |
| unit01 | 이벤트 루프와 논블로킹 I/O |
| unit02 | 마이크로태스크와 매크로태스크 |
| unit03 | CPU 바운드 작업 처리 |
| unit04 | 모듈 시스템 |
| unit05 | 스트림과 백프레셔 |
| unit06 | 모듈과 프로바이더 스코프 (NestJS) |
| unit07 | 요청 처리 파이프라인 (NestJS) |
| unit08 | 에러 핸들링과 프로세스 안정성 |
| unit09 | 메모리 누수 진단 |

### be-django (unit01–09) — BE · Django

| Unit   | Topic |
| ------ | ----- |
| unit01 | 요청·응답 사이클과 미들웨어 |
| unit02 | QuerySet 지연 평가 |
| unit03 | 조회 최적화와 N+1 |
| unit04 | 트랜잭션 관리 |
| unit05 | 마이그레이션 |
| unit06 | 인증과 권한 |
| unit07 | DRF 직렬화와 검증 |
| unit08 | 시그널과 암묵적 결합 |
| unit09 | 동기와 비동기 혼용 |

### fe-react (unit01–10) — FE · React

| Unit   | Topic |
| ------ | ----- |
| unit01 | 렌더링과 재조정 |
| unit02 | 훅의 동작 원리 |
| unit03 | 상태 설계 |
| unit04 | 상태 관리 전략 |
| unit05 | useEffect의 정의와 오용 |
| unit06 | 렌더링 최적화 판단 |
| unit07 | ref와 DOM 접근 |
| unit08 | 동시성 렌더링 |
| unit09 | 에러 경계와 예외 처리 |
| unit10 | 컴포넌트 설계 |

### fe-vue (unit01–07) — FE · Vue.js

| Unit   | Topic |
| ------ | ----- |
| unit01 | 반응성 시스템 원리 |
| unit02 | ref와 reactive |
| unit03 | computed와 watch |
| unit04 | Composition API와 Options API |
| unit05 | 컴포넌트 통신 |
| unit06 | 렌더링 제어 |
| unit07 | 생명주기와 DOM 접근 시점 |

### fe-nextjs (unit01–09) — FE · Next.js

| Unit   | Topic |
| ------ | ----- |
| unit01 | 렌더링 전략 선택 |
| unit02 | 서버·클라이언트 컴포넌트 경계 |
| unit03 | 데이터 페칭과 폭포수 |
| unit04 | 캐싱 레이어 |
| unit05 | 재검증 전략 |
| unit06 | 서버 액션 |
| unit07 | 하이드레이션 |
| unit08 | 라우팅·레이아웃과 미들웨어 |
| unit09 | 자산과 번들 최적화 |

### mobile-android (unit01–10) — Mobile · Android

| Unit   | Topic |
| ------ | ----- |
| unit01 | ViewModel과 상태 보존 |
| unit02 | 선언형 UI와 Recomposition |
| unit03 | Compose 상태 관리 |
| unit04 | Compose 안정성과 최적화 |
| unit05 | Compose 부수효과 API |
| unit06 | 생명주기 인식 데이터 수집 |
| unit07 | 의존성 주입 |
| unit08 | Navigation과 화면 전환 |
| unit09 | 리스트 성능 |
| unit10 | 테스트 가능한 구조 |

### mobile-ios (unit01–09) — Mobile · iOS

| Unit   | Topic |
| ------ | ----- |
| unit01 | SwiftUI 뷰 정체성과 업데이트 |
| unit02 | 상태 프로퍼티 래퍼 |
| unit03 | Observation 프레임워크 |
| unit04 | 뷰 모디파이어와 재사용 설계 |
| unit05 | UIKit과 SwiftUI 상호운용 |
| unit06 | 레이아웃 시스템 |
| unit07 | 리스트 성능 |
| unit08 | 화면 전환과 흐름 제어 |
| unit09 | Combine과 데이터 바인딩 |

### lang-java (unit01–10) — Language · Java

| Unit   | Topic |
| ------ | ----- |
| unit01 | JVM 메모리 구조 |
| unit02 | 가비지 컬렉션 |
| unit03 | equals와 hashCode 계약 |
| unit04 | 컬렉션 내부 구조 |
| unit05 | 예외 체계와 설계 |
| unit06 | 제네릭과 타입 소거 |
| unit07 | 스트림과 함수형 인터페이스 |
| unit08 | 동시성 기본 |
| unit09 | 고수준 동시성 API |
| unit10 | 불변 객체와 값 설계 |

### lang-kotlin (unit01–09) — Language · Kotlin

| Unit   | Topic |
| ------ | ----- |
| unit01 | Null Safety 설계 |
| unit02 | 코루틴 구조화된 동시성 |
| unit03 | 코루틴 예외 처리 |
| unit04 | Flow |
| unit05 | 확장 함수와 스코프 함수 |
| unit06 | data·sealed·object |
| unit07 | 위임과 프로퍼티 |
| unit08 | 가시성과 불변성 |
| unit09 | 자바 상호운용 |

### lang-typescript (unit01–07) — Language · TypeScript

| Unit   | Topic |
| ------ | ----- |
| unit01 | 구조적 타이핑 |
| unit02 | 제네릭과 제약 |
| unit03 | 타입 좁히기 |
| unit04 | any·unknown·never |
| unit05 | 인터페이스와 타입 별칭 |
| unit06 | 유틸리티 타입과 매핑 타입 |
| unit07 | 컴파일과 런타임 경계 |

### lang-python (unit01–08) — Language · Python

| Unit   | Topic |
| ------ | ----- |
| unit01 | GIL과 동시성 모델 |
| unit02 | 메모리 관리 |
| unit03 | 가변·불변 객체와 함정 |
| unit04 | 이터레이터와 제너레이터 |
| unit05 | 데코레이터 동작 원리 |
| unit06 | 클래스와 MRO |
| unit07 | 타입 힌트 |
| unit08 | 예외와 컨텍스트 매니저 |

### lang-swift (unit01–08) — Language · Swift

| Unit   | Topic |
| ------ | ----- |
| unit01 | 값 타입 vs 참조 타입 |
| unit02 | ARC와 순환 참조 |
| unit03 | 옵셔널 처리 전략 |
| unit04 | 프로토콜 지향 프로그래밍 |
| unit05 | 제네릭과 associatedtype |
| unit06 | Swift Concurrency |
| unit07 | actor와 데이터 격리 |
| unit08 | 에러 처리 |

### lang-javascript (unit01–16) — Language · JavaScript

2026-12-31 추가.

| Unit   | Topic |
| ------ | ----- |
| unit01 | 자료형과 원시 값 |
| unit02 | 타입 변환과 비교 |
| unit03 | 변수 선언과 호이스팅 |
| unit04 | 함수와 콜백 |
| unit05 | 참조와 복사 |
| unit06 | 구조 분해와 전개 구문 |
| unit07 | 배열 메서드와 고차 함수 |
| unit08 | 객체·Map·Set 선택 |
| unit09 | 스코프와 클로저 |
| unit10 | this 바인딩 |
| unit11 | 프로토타입과 클래스 |
| unit12 | 오류 처리 |
| unit13 | Promise |
| unit14 | async/await |
| unit15 | 모듈 |
| unit16 | 이터러블과 제너레이터 |
