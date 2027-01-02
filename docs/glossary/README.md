# 용어집 안내

노트에서 같은 개념을 늘 같은 말로 부르기 위한 용어집이다. 언어와 프레임워크마다 공식 번역이 달라서 **기술별로 파일을 나눈다.** 예를 들어 argument는 MDN에서 주로 인수, Python 공식 문서에서 인자라고 쓴다.

## 과목별로 읽는 파일

새 노트를 쓸 때 자기 과목의 파일을 모두 읽는다. 기존 노트의 말은 그 노트를 고칠 때 맞춘다. 표에 없는 과목은 아직 정한 용어가 없다.

| **과목** | **읽는 파일** |
| --- | --- |
| **lang-javascript** | [javascript](javascript.md) |
| **lang-typescript** | [javascript](javascript.md) |
| **fe-react** | [javascript](javascript.md) |
| **fe-nextjs** | [javascript](javascript.md) |
| **fe-vue** | [javascript](javascript.md) |
| **be-nodejs** | [javascript](javascript.md) |
| **common-web** | [javascript](javascript.md) |
| **algorithm** | [cs](cs.md), [algorithm](algorithm.md) |
| **data-structure** | [cs](cs.md), [algorithm](algorithm.md) |
| **database** | [cs](cs.md), [database](database.md) |
| **network** | [cs](cs.md), [network](network.md) |
| **operating-system** | [cs](cs.md), [operating-system](operating-system.md) |
| **web-security** | [cs](cs.md), [web-security](web-security.md) |

`tools/check_note.py`가 이 표를 읽어 과목에 맞는 용어를 검사한다.

## 정하는 기준

**그 기술의 공식 문서 한국어판을 따른다.** 기존 노트에서 많이 쓴다는 것은 이유가 되지 않는다.

1. 공식 문서에 용어 사전이나 번역 용어집이 있으면 그 말을 먼저 본다
2. 문서 안에서도 여러 말을 쓰면 본문에서 더 많이 쓰는 말을 함께 본다
3. 그래도 하나로 정해지지 않으면 뜻이 더 분명한 말을 고르고, 파일의 "공식 문서만으로 정하기 어려웠던 말"에 이유를 적는다

한국어 공식 문서가 없는 기술은 파일을 만들 때 기준으로 삼을 자료를 정해 파일 첫머리에 적는다.

## 적는 법

- 필요한 말이 생길 때마다 추가한다
- 노트에서는 처음 나올 때만 영어를 함께 적는다. 예: **클로저**(Closure)
- 유닛 제목(`##`)은 앱과 문제에 연결되어 있어 용어집과 달라도 바꾸지 않는다. 그때는 처음 나올 때 두 말을 함께 적는다
- 널리 쓰는 다른 이름은 처음 한 번 괄호 안에 함께 적을 수 있다. 예: **교착 상태**(Deadlock, 데드락). 검사 도구는 쓰는 말 바로 뒤의 괄호 안을 보지 않는다
- 다른 뜻으로도 쓰는 말은 "쓰지 않는 말"에 넣지 않는다. 검사 도구가 뜻을 구분하지 못하기 때문이다

## 파일을 추가할 때

1. 파일 이름은 `react.md`처럼 **기술 이름**으로 짓는다. 참고한 문서는 파일 첫머리에 적는다
2. [javascript.md](javascript.md)와 같은 제목과 표를 쓴다. 검사 도구가 "쓰는 말과 쓰지 않는 말" 표를 읽는다
3. 위의 표에 쉼표로 이어 적는다. 공통 용어를 먼저, 그 과목의 용어를 나중에 적는다
4. 앞의 파일에 있는 말은 다시 적지 않는다. 다르게 써야 할 때만 적고, 그때는 **뒤에 적은 파일을 따른다**
