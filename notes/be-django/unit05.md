## 마이그레이션

**마이그레이션(Migration)** 은 모델 변경을 DB 스키마 변경으로 옮기는 버전 관리 체계다. 개발 환경에서는 `makemigrations`·`migrate` 두 명령으로 끝나지만, 실서비스에서는 "구버전 코드와 신버전 스키마가 동시에 살아 있는 순간"을 견디도록 **변경 순서를 설계**해야 한다. 이 유닛은 마이그레이션의 동작 원리, 의존성과 충돌, 스키마 변경 전략, 무중단 배포 순서, 데이터 마이그레이션, 되돌리기와 squash를 다룬다.

<br>

### 1. 마이그레이션의 동작 원리

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-django/unit05/migration-flow.png" width="100%">

- 마이그레이션 파일은 **모델의 이력(그래프)** 이다. Django는 파일들을 순서대로 재생해 "이력 기준 현재 모델 상태"를 계산하고, 실제 `models.py`와 비교해 차이를 새 파일로 만든다
- 적용 여부는 DB의 `django_migrations` 테이블로 추적한다. 파일은 있는데 테이블에 행이 없으면 "미적용"이다

| **명령**                     | **역할**                                                   |
| ---------------------------- | ---------------------------------------------------------- |
| **`makemigrations`**         | 모델 변경을 감지해 마이그레이션 파일 생성                   |
| **`migrate`**                | 미적용 마이그레이션 실행                                    |
| **`migrate app 0006`**       | DB를 0006 상태로 맞춤. 그 뒤까지 적용돼 있으면 **되돌리기**(역방향 실행) |
| **`sqlmigrate app 0007`**    | 실제 실행될 **SQL 출력**                                    |
| **`showmigrations`**         | 적용 상태 확인                                              |
| **`migrate --fake`**         | SQL 실행 없이 적용된 것으로만 기록 (남용하면 상태 테이블이 어긋나 수동 복구가 필요함) |

<br>

### 2. 의존성 그래프와 충돌

### 2-1. dependencies는 (앱, 파일명) 튜플이다

각 마이그레이션은 자신이 먼저 적용되어야 하는 파일을 `dependencies`에 적는다. `migrate`는 이 그래프를 위상 순서로 풀어 미적용분을 실행한다.

```python
# orders/migrations/0005_order_user.py
dependencies = [
    ("orders", "0004_order_status"),        # 같은 앱의 직전 파일
    ("accounts", "0002_user_phone"),        # 다른 앱 파일 — FK 대상 테이블이 먼저 있어야 함
]
```

- 앱 간 FK를 만들면 `makemigrations`가 대상 앱의 마이그레이션을 의존성에 자동으로 넣는다. 커스텀 User는 `migrations.swappable_dependency(settings.AUTH_USER_MODEL)`로 표현한다
- 이 의존성이 빠지거나 잘못되면 대상 테이블이 만들어지기 전에 FK를 만들려다 실패한다. 순서가 보장되지 않으니 빈 DB(신규 환경)와 기존 DB에서 결과가 갈릴 수 있다
- 두 앱이 서로 FK로 참조해 순환 의존(`CircularDependencyError`)이 생기면, Django 문서의 해법대로 **순환 고리의 FK 하나를 별도 마이그레이션으로 떼어내고 다른 앱에 대한 의존성도 함께 옮긴다**. 근본 해법은 앱 경계를 다시 나눠 한쪽이 다른 쪽을 일방향으로만 의존하게 만드는 것이다

### 2-2. 같은 번호 0005가 두 개 생겼을 때

팀원 A·B가 같은 0004에서 갈라져 각자 `makemigrations`를 하면 번호가 같은 파일 둘이 생기고, 둘 다 0004만 의존하는 **리프 노드가 2개**가 된다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-django/unit05/migration-conflict.png" width="100%">

- **감지**: `migrate`는 시작하자마자 그래프의 리프를 검사해 `Conflicting migrations detected; multiple leaf nodes in the migration graph` 오류로 멈추고 `makemigrations --merge`를 안내한다. 둘 중 무엇을 먼저 적용할지 Django가 정할 수 없기 때문이다
- **병합**: `makemigrations --merge`는 `dependencies`에 두 리프를 모두 담은 병합 마이그레이션(위 그림의 0006)을 만든다. 두 파일을 그대로 두고 그래프만 다시 하나로 잇는 방식이라, **이미 적용된 환경이 있어도 안전하다**. Django가 안전하다고 판단하면 두 파일을 자동으로 이어 주고, 아니면 직접 고치게 한다
- **한쪽 다시 만들기**: 내 브랜치를 rebase한 뒤 내 0005를 지우고 `makemigrations`를 다시 돌리면 0006으로 일직선 이력이 된다. 깔끔하지만 **내 파일이 어디에도 적용되지 않았을 때만** 가능하다. 공유 DB에 이미 적용된 파일을 지우면 `django_migrations`와 파일이 어긋난다

<br>

### 3. 마이그레이션과 트랜잭션

- PostgreSQL·SQLite는 DDL이 트랜잭션에 포함되어 마이그레이션 하나가 **원자적으로** 실행된다(중간 실패 시 전체 롤백)
- **MySQL·Oracle은 DDL이 트랜잭션 밖**이라 중간에 실패하면 절반만 적용된 상태가 남고, 직접 되돌려야 한다. 한 파일에 스키마 변경을 여러 개 넣지 않고 작게 나눈다
- 클래스에 `atomic = False`를 지정하면 트랜잭션 없이 실행된다. PostgreSQL의 `CREATE INDEX CONCURRENTLY`처럼 **트랜잭션 안에서 실행할 수 없는 작업**에 필요하다

```python
from django.contrib.postgres.operations import AddIndexConcurrently
from django.db import migrations, models


class Migration(migrations.Migration):
    atomic = False                      # CONCURRENTLY는 트랜잭션 밖에서만 가능
    dependencies = [("orders", "0011_previous")]
    operations = [
        AddIndexConcurrently(
            model_name="order",
            index=models.Index(fields=["created_at"], name="order_created_idx"),
        ),
    ]
```

> ⚠️ 일반 `AddIndex`는 PostgreSQL에서 테이블에 쓰기 잠금을 걸고 인덱스를 만든다. 큰 테이블이면 그동안 INSERT·UPDATE가 대기하므로, 운영 DB에서는 **`AddIndexConcurrently` + `atomic = False`** 조합을 쓴다.

<br>

### 4. 스키마 변경별 위험도

같은 "컬럼 하나"라도 변경 종류에 따라 락 시간과 호환성 위험이 다르다.

| **변경**                         | **DB 락·비용**                                              | **구코드 호환과 권장 전략**                                   |
| -------------------------------- | ----------------------------------------------------------- | ------------------------------------------------------------- |
| **nullable 컬럼 추가**           | 낮음 (메타데이터 변경)                                       | **호환**. 그대로 진행                                          |
| **NOT NULL + default 추가**      | PostgreSQL 11+는 상수 default면, MySQL 8.0.12+는 INSTANT가 적용되면(COMPRESSED·FULLTEXT 테이블, 행 크기·row version 한도 등은 예외) 테이블 재작성 없이 빠르다. **그 밖의 경우나 구버전에서는 재작성될 수 있다** | 호환. 대형 테이블이면 DB 버전과 조건 확인. 재작성될 수 있으면 **nullable로 추가 → 백필 → NOT NULL로 변환** |
| **컬럼 삭제**                    | 낮음                                                        | **비호환** (구코드가 SELECT). 코드 참조 제거 배포 **후** 삭제   |
| **컬럼 이름 변경**               | 낮음                                                        | **비호환**. 추가 → 이중 쓰기 → 백필 → 전환 → 삭제               |
| **타입 변경**                    | 기본은 테이블 재작성, 예외 있음                              | 변경에 따라 다름. 새 컬럼 추가 후 이전                          |
| **인덱스 추가**                  | PostgreSQL 일반 방식은 **쓰기 잠금**                         | 호환. `AddIndexConcurrently`                                   |
| **유니크·FK·CHECK 제약 추가**    | 기존 데이터 전체 검증                                        | 위반 데이터가 있으면 실패. 사전 정리 후 추가                    |

- **대형 테이블의 NOT NULL 컬럼 추가**: 한 번에 `NOT NULL + default`로 추가하면 DB 버전에 따라 테이블 전체를 다시 쓸 수 있다. 그래서 ① nullable로 추가(마이그레이션) → ② 코드가 새 컬럼에 값을 쓰도록 배포 → ③ 기존 행 백필(6절) → ④ `AlterField`로 NOT NULL 변환의 순서로 쪼갠다. ④는 값을 쓰지 않는 구코드가 모두 내려간 뒤에 실행해야 한다(남아 있으면 NULL 삽입으로 실패). 5절의 확장·수축 흐름과 같다
- **타입 변경의 예외**: PostgreSQL은 `USING`이 값을 바꾸지 않고 두 타입이 binary coercible이면 재작성하지 않고, 그 외에는 테이블과 인덱스를 다시 쓴다. MySQL은 타입 변경이 `ALGORITHM=COPY`뿐이고, `VARCHAR` 확장만 길이 바이트 수가 그대로일 때(255바이트 이하끼리, 또는 256바이트 이상끼리) 제자리(INPLACE)로 처리된다
- **제약 추가**: PostgreSQL은 `NOT VALID`로 먼저 제약을 걸고(스캔 없음) 나중에 `VALIDATE CONSTRAINT`로 기존 행을 검증한다. 검증은 `SHARE UPDATE EXCLUSIVE` 락만 잡아 동시 쓰기를 막지 않는다. Django는 `django.contrib.postgres.operations`의 `AddConstraintNotValid`·`ValidateConstraint`를 제공하며, **둘을 반드시 별도 마이그레이션에 넣는다**(한 원자적 마이그레이션에 같이 넣으면 일반 `AddConstraint`와 같아진다)
- **default의 의미**: Django는 `default=`를 파이썬 수준 기본값으로 다룬다. 컬럼 추가 시 SQL에 `DEFAULT`를 잠깐 붙여 기존 행을 채운 뒤 **곧바로 제거**하므로 DB 컬럼에는 남지 않는다. DB에 기본값을 남기려면 `db_default`(Django 5.0)를 쓴다

<br>

### 5. 무중단 배포 시 순서

롤링 배포 중에는 **구버전 코드와 신버전 코드가 같은 DB를 동시에 사용**한다. 그래서 마이그레이션은 "양쪽 코드 모두와 호환되는 상태"만 만들어야 한다. 이를 **확장·수축(Expand & Contract)** 패턴이라 한다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-django/unit05/expand-contract-states.png" width="100%">

그림에서 볼 곳은 단계마다 **DB에 있는 컬럼**과 **그 순간 살아 있는 코드**가 서로 맞는지다. ①·②는 컬럼이 늘기만 해서 v1도 v2도 정상이지만, ③처럼 v1이 남은 채 `name`을 지우면 v1이 `name`을 SELECT하다 실패한다.

| **변경**        | **마이그레이션과 배포 순서**                                   |
| --------------- | -------------------------------------------------------------- |
| **컬럼 추가**   | 마이그레이션 먼저(nullable 또는 `db_default`) → 코드 배포       |
| **컬럼 삭제**   | (NOT NULL이고 DB 기본값이 없으면 먼저 NULL 허용으로 변경) → 코드에서 참조 제거 후 배포 → `RemoveField` 마이그레이션 |
| **컬럼 이름 변경** | 아래 5단계 (마이그레이션 3번, 배포 2번)                       |

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-django/unit05/rename-five-steps.png" width="100%">

④를 롤링으로 배포하면 아직 `name`을 읽는 구버전이 신버전이 쓴 값을 보지 못한다. 이 불일치까지 막으려면 ④를 **읽기 전환 배포 → `name` 쓰기 중단 배포**로 나눈다(배포 3번).

> ⚠️ **`RenameField`를 운영에서 바로 쓰지 말 것**: SQL 한 줄(`ALTER ... RENAME`)이라 편해 보이지만, 실행 순간 구버전은 옛 이름을, 신버전은 새 이름을 찾는다. 롤링 중에는 둘 다 살아 있어 실행 전에는 신버전이, 실행 후에는 구버전이 실패한다.

```
t0  DB: name         v1 Pod: SELECT name       → 정상
t1  RenameField 실행 → DB: full_name
t2  v1 Pod(아직 살아 있음): SELECT name → ProgrammingError (컬럼 없음)
t3  v2 Pod: SELECT full_name → 정상
```

> 💡 "마이그레이션을 코드보다 먼저 실행할지, 나중에 실행할지"의 답은 **변경 종류에 따라 다르다** — 추가는 먼저, 삭제는 나중, 이름 변경은 양쪽으로 쪼갠다.

<br>

### 6. 데이터 마이그레이션

스키마가 아니라 **데이터 자체를 변환**해야 할 때(백필, 코드값 변환, 기본 행 삽입) `RunPython`을 사용한다.

```python
from django.db import migrations


def backfill_display_name(apps, schema_editor):
    User = apps.get_model("accounts", "User")      # 이 시점의 모델 상태를 사용
    batch = []
    for user in User.objects.filter(display_name="").iterator(chunk_size=1000):
        user.display_name = user.username
        batch.append(user)
        if len(batch) >= 1000:
            User.objects.bulk_update(batch, ["display_name"])
            batch.clear()
    if batch:
        User.objects.bulk_update(batch, ["display_name"])


class Migration(migrations.Migration):
    dependencies = [("accounts", "0012_user_display_name")]
    operations = [
        migrations.RunPython(backfill_display_name, migrations.RunPython.noop),
    ]
```

- **`apps.get_model()`을 반드시 사용**한다. `from accounts.models import User`로 직접 임포트하면 "현재 코드의 모델"이 실행되어, 나중에 추가된 필드를 참조하다 실패한다
- 이력 모델(historical model)에는 사용자 정의 메서드·`save()` 오버라이드가 **없고**, `sender`를 실제 모델로 지정한 시그널 수신자도 호출되지 않는다. 순수 필드 조작만 가능하다
- 역방향 함수(`reverse_code`)를 주지 않으면 되돌릴 수 없는 연산이 된다. 되돌릴 게 없으면 `RunPython.noop`을 명시한다
- 스키마 마이그레이션과 데이터 마이그레이션은 **파일을 분리**한다. PostgreSQL에서 한 마이그레이션에 섞으면 `cannot ALTER TABLE "mytable" because it has pending trigger events` 같은 오류가 날 수 있다(Django 문서가 경고하는 사례)

> ⚠️ 수백만 행의 백필을 마이그레이션 안에서 돌리면 배포 파이프라인이 백필이 끝날 때까지 멈춘다. PostgreSQL에서는 마이그레이션 하나가 트랜잭션 하나라 갱신한 행의 락도 끝까지 유지된다. 대형 백필은 **관리 명령(management command)으로 분리해 배치·재시도 가능하게** 만들고, 마이그레이션은 스키마만 담당하게 한다.

<br>

### 7. 되돌리기와 squash

### 7-1. 되돌리기는 구조만 되돌린다

`migrate orders 0003`은 0003 이후 파일의 역방향 연산을 최신 것부터 실행한다. 역방향이 없는 연산(`reverse_code`가 없는 `RunPython`, `reverse_sql`이 없는 `RunSQL`)이 있으면 `IrreversibleError`로 멈춘다.

- **데이터는 복구되지 않는다**: `RemoveField`를 되돌리면 컬럼이 다시 생길 뿐 지워진 값은 돌아오지 않는다. NOT NULL이고 default가 없으면 기존 행 때문에 복원 자체가 실패할 수도 있다
- **운영 롤백이 어려운 이유**: ① 되돌리는 순간 그 스키마로 쌓인 데이터가 사라지고 ② 구코드와 스키마 호환을 다시 맞춰야 하며 ③ 되돌릴 수 없는 연산이 섞여 있을 수 있다. 그래서 운영에서는 스키마를 되돌리기보다, **확장 단계에서 멈춘 스키마는 구코드도 그대로 돌아가므로 코드만 이전 버전으로 되돌린다**

### 7-2. squash로 이력 줄이기

`squashmigrations app 0010`은 0010까지의 파일을 하나로 압축한 새 파일을 만든다. 새 파일에는 `replaces` 속성이 있어 원본과 **공존**할 수 있다.

| **환경**                       | **Django의 동작**                                              |
| ------------------------------ | -------------------------------------------------------------- |
| **원본이 모두 적용된 DB**      | squash 파일을 적용된 것으로 취급                                |
| **원본 중간까지만 적용된 DB**  | 끝까지는 원본을 계속 쓰고, 그 뒤에 squash 이력으로 전환         |
| **신규 DB**                    | squash 파일만 실행하고 원본은 건너뜀                            |

안전한 절차는 문서가 권하는 두 번의 릴리스다.

1. squash 파일을 만들고 **원본을 남긴 채** 커밋·배포한다
2. 모든 환경이 새 릴리스로 올라와 원본이 전부 적용된 뒤, 원본 파일을 지우고 이를 의존하던 파일을 squash 파일 의존으로 고친다
3. squash 파일에서 `replaces`를 제거해 일반 마이그레이션으로 바꾼다. 지운 이름을 다시 쓸 가능성이 있으면 `migrate --prune`으로 `django_migrations`의 옛 행도 정리한다

> 💡 `RunPython`·`RunSQL`은 squash 때 잘 합쳐지지 않는다. 시작 파일을 지정해(`squashmigrations app 0005 0010`) 그 구간을 제외하거나, 불필요한 연산에 `elidable=True`를 줘 squash 때 제거되게 한다.

<br>

### 8. 운영 검증: CI/CD와 체크리스트

| **명령**                              | **쓰는 곳**   | **보는 것**                                                    |
| ------------------------------------- | ------------- | -------------------------------------------------------------- |
| **`makemigrations --check`**          | CI            | 모델은 바뀌었는데 파일이 빠졌으면 **비정상 종료** (`--dry-run` 포함) |
| **`migrate --plan`**                  | 배포 전 리뷰  | 이번 `migrate`가 실행할 연산 목록                               |
| **`showmigrations --plan`**           | 배포 전 확인  | 적용 순서와 적용 여부(`[X]`)                                    |
| **`migrate --check`**                 | 배포 후 검증  | 미적용 마이그레이션이 남았으면 비정상 종료                      |
| **`sqlmigrate app 0007`**             | 배포 전 리뷰  | 실제 SQL (재작성·락 여부)                                       |

- `makemigrations --check`는 "모델만 바꾸고 마이그레이션을 커밋하지 않은" 사고를 CI에서 막는 가성비 높은 안전장치다
- **개발은 SQLite, 운영은 PostgreSQL이면 SQL이 달라진다.** `sqlmigrate`는 연결된 DB로 제약 이름 등을 풀어 SQL을 만들고, 백엔드마다 DDL 지원이 다르기 때문이다(예: `CONCURRENTLY`는 PostgreSQL 전용, MySQL은 DDL 트랜잭션 없음). 문서도 "나중에 적용할 DB의 복사본"에 대해 생성하라고 한다. 그래서 CI의 `migrate`와 `sqlmigrate --database`는 **운영과 같은 엔진·버전**으로 돌린다
- 마이그레이션 실행 주체를 하나로 고정한다(배포 잡 또는 특정 인스턴스). 여러 인스턴스가 동시에 `migrate`를 실행하면 같은 연산이 겹칠 수 있다
- 자동 생성된 파일도 리뷰한다. 특히 `AlterField`가 예상치 못한 타입 변경(테이블 재작성)을 만들 수 있다
- 테스트 DB 생성 시간이 길어지면 마이그레이션 수를 의심한다. 테스트는 마이그레이션을 처음부터 전부 재생하기 때문이다

<br>

### 9. 면접·실무 체크포인트

| **질문**                                          | **핵심 답변**                                                                         |
| ------------------------------------------------- | ------------------------------------------------------------------------------------- |
| **0005가 두 개 생기면?**                          | 리프 2개라 `migrate`가 거부 → `makemigrations --merge`로 두 리프를 잇는 병합 파일 생성   |
| **병합과 한쪽 재생성의 차이?**                    | 병합은 적용된 환경에도 안전. 재생성은 내 파일이 미적용일 때만 가능                      |
| **컬럼 추가와 삭제, 배포 순서가 다른 이유는?**     | 구코드는 새 컬럼을 몰라도 되지만 **삭제된 컬럼은 계속 SELECT**하므로 삭제는 코드 배포 후  |
| **컬럼 이름 변경을 무중단으로 하려면?**            | `RenameField` 대신 **추가 → 이중 쓰기 → 백필 → 읽기 전환 → 삭제** 5단계                |
| **RunPython에서 모델을 직접 import하면 안 되는 이유?** | 현재 코드의 모델이 실행되어 **그 시점에 없는 필드**를 참조한다                         |
| **인덱스 추가가 서비스를 멈추게 하는 경우?**       | PostgreSQL 일반 `CREATE INDEX`는 쓰기 잠금 → `AddIndexConcurrently` + `atomic=False`   |
| **MySQL에서 마이그레이션이 절반만 적용된 이유?**   | DDL이 트랜잭션 밖이라 롤백 불가 → 파일을 작게 나눔                                     |
| **되돌리면 지운 컬럼의 데이터가 돌아오나?**        | 아니오. 컬럼 구조만 복원된다. 그래서 운영은 스키마 롤백 대신 코드 롤백                  |
| **squash한 원본은 언제 지우나?**                   | 모든 환경에 원본이 적용된 뒤, 두 번째 릴리스에서                                        |
