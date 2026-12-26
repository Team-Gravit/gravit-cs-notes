# gravit-cs-notes

그래빗 앱의 CS 개념노트(23과목 263유닛)와, 노트를 고치고 검사하는 하네스를 함께 두는 레포다.
노트는 한국어로 쓰고, 작성 규칙은 [CLAUDE.md](CLAUDE.md)에 있다.

## 하네스 아키텍처

![개념노트 하네스 아키텍처](docs/architecture/harness.drawio.png)

- **1단계 노트 개선**: 로봇 4명이 진단 → 개선 → 자동 검사 → 출처 확인 → 마무리 순으로 노트 한 장씩 고친다. 고친 쪽(note-editor)과 채점하는 쪽(reviewer·source-verifier)을 나눠, 자기 결과를 자기가 채점하지 않게 했다
- **2단계 사람 확인**: 노트를 전부 읽지 않는다. 블라인드 비교 표본과, 문제 점검이 노트 문장을 가리킨 곳만 사람이 본다
- **3단계 문제 점검 연동**: 노트에서 학습 목표·사실을 뽑아 번호를 고정하고, 문제 레포(gravit-learning-contents-generator)가 이 번호로 기존 문제를 점검한다. 결과는 `eval/audit-intake/`로 받아 사람 확인 대상과 목표 수정에 쓴다

### 노트–문제 공유 온톨로지

![노트–문제 공유 온톨로지](docs/architecture/ontology.drawio.png)

- **층**: 유닛 → 학습 목표(O1, O2 …) → 사실(F1, F2 …). 목표에 걸린 사실이 핵심, 안 걸린 사실은 심화다
- **나눠 가짐**: 노트 레포는 목표·사실과 그 번호를 정하고(`eval/objectives/`), 문제 레포는 문제마다 어느 번호에 걸리는지만 정한다(`links.jsonl`)
- **번호는 고정**: 폐기한 목표는 `retired`, 노트에서 사라진 사실은 `gone`으로 남기고 번호를 다시 쓰지 않는다. 문제 쪽 연결 6,646개가 이 번호를 인용하기 때문이다
- **주고받기** (두 레포는 서로의 파일을 고치지 않는다)
  1. 노트 → 문제: 문제 레포의 `audit-problems/scripts/audit.py`가 `git show notes-vN:notes/<과목>/unitNN.md`, `git show notes-vN:eval/objectives/<과목>-unitNN.json`으로 태그 시점을 읽는다 (노트 레포 위치는 기본 `../gravit-cs-notes`, 환경변수 `NOTES_REPO`)
  2. 문제 → 노트: 점검 결과는 문제 레포 `problem-improvement/audit/<run>/`에 쌓인다. 노트 레포가 `ontology.py intake <문제 레포>/problem-improvement/audit/<run> --write`로 `note-suspects`·`missing-facts`·`objective-feedback`·`uncovered-objectives`(.json)를 `eval/audit-intake/<run>/`에 복사하고, `links.jsonl`은 복사하지 않고 그 자리에서 읽어 번호 확인·문제 수 집계(`problem-counts.json`)·`unit_id` 채우기에 쓴다
  3. 목표를 고치면 새 태그와 `eval/audit-intake/<run>/revised-objectives.json`을 넘겨, 바뀐 목표에 걸린 문제만 다시 판정한다
  - 넘기지 않는 것: 노트 쪽 `eval/questions/`·`eval/pipeline/`·`eval/golden/`, 문제 쪽 `problems/`(운영 문제 원본)·`results/`·`actions.json`·`problem-improvement/review/`·`improve/`

그림 원본은 `docs/architecture/harness.drawio` 한 파일에 두 쪽(하네스, 공유 온톨로지)으로 들어 있다. PNG에도 원본이 들어 있어 draw.io에서 바로 열어 고칠 수 있다. 처음 만든 생성 스크립트는 같은 폴더의 `gen_arch.py`(1쪽)·`gen_onto.py`(2쪽)이다 (`python3 gen_arch.py harness.drawio && python3 gen_onto.py harness.drawio`).

## 폴더

| **위치** | **내용** |
| --- | --- |
| `notes/<과목>/unitNN.md` | 개념노트. 과목·유닛 목록은 CLAUDE.md §10·§11 |
| `.claude/skills/improve-notes/` | 노트 작업의 입구(`/improve-notes`): 일괄 개선, 한 장 직접 수정, 새 노트 작성. 하네스 코드와 설명서 ([SKILL.md](.claude/skills/improve-notes/SKILL.md)) |
| `.claude/agents/` | 로봇 4명의 지시문·모델·도구 |
| `eval/` | 데이터만. **`objectives/`(학습 목표·사실)·`ontology/`(개념 정규화)만 커밋**한다 — 문제 레포가 `notes-vN` 태그로 읽는 공유 약속이다. 숨긴 질문, 사람 판단, 작업 기록, 문제 점검 결과는 로컬 전용(git 제외) |
| `tools/diagram/` | 노트 그림 규격과 SVG → PNG 변환기 |
| `images/<과목>/unitNN/` | 노트 그림 PNG. 노트는 이 레포의 `main` raw URL로 참조한다 (2026-12-25 `gravit-images` 레포에서 합침) |
| `docs/` | 커리큘럼, 계획 문서, 아키텍처 그림 |

## 자주 쓰는 명령

```bash
H=.claude/skills/improve-notes/scripts
python3 $H/pipeline.py batch --subject network        # 과목 단위 일괄 개선 (①~⑤)
python3 $H/pipeline.py status                         # 상태별 노트 수와 비용
python3 $H/objectives.py --sync                       # 노트가 바뀐 유닛만 학습 목표·사실을 다시 맞춤
python3 $H/ontology.py intake <문제 점검 결과 폴더> --write   # 문제 점검 결과 받아들이기
python3 $H/ontology.py review eval/audit-intake/<run> --write  # 사람 확인 대상 정하기
```

## 서버와의 관계

Gravit-Server는 이 레포를 서브모듈(`src/main/resources/static/notes`)로 붙여 노트를 제공한다.
2026-12-23에 노트를 루트에서 `notes/`로 옮겼으므로, 서버에서 서브모듈을 이 시점 이후로 올릴 때는
`CSNoteService`의 `BASE_PATH`를 `static/notes/notes`로 함께 바꿔야 한다. 그대로 두면 노트 조회가 실패한다.

이 레포에는 그림(`images/`, 약 100MB)과 하네스 데이터도 있다. 서버 jar에 들어가지 않도록 Gradle `processResources`에서
`static/notes/` 아래는 `notes/**/*.md`만 포함해야 한다. 그림은 GitHub raw URL로 내려가므로 jar에 필요 없다.
