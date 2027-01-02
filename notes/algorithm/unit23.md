## 문자열 탐색 — KMP

**KMP(Knuth-Morris-Pratt) 알고리즘**은 텍스트에서 패턴 문자열을 찾을 때, 패턴 안의 반복 구조를 **실패 함수(부분 일치 테이블)** 로 미리 계산해 두고 불일치가 나도 텍스트를 되돌아가지 않는 알고리즘이다. 브루트 포스의 중복 비교를 없애 **O(n+m)** 에 탐색을 끝낸다.

<br>

<a id="brute-force-cost"></a>

### 1. 브루트 포스 문자열 탐색의 비효율

텍스트의 모든 시작 위치에서 패턴을 처음부터 비교한다. 텍스트 길이 `n`, 패턴 길이 `m`일 때 최악 **O(nm)** 이다 (브루트 포스는 unit03 참고).

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/algorithm/unit23/brute-force-realign.png" alt="텍스트 AAAAAB에서 AAAB를 찾는 브루트 포스가 시작 위치를 한 칸씩 밀며 맞췄던 A를 다시 비교해 12번 만에 일치한다" width="100%">

①과 ②는 같은 `AAA`를 두 번 읽는다. 시작 위치를 한 칸 밀 때마다 **이미 맞춘 글자를 버리고** 처음부터 다시 비교하기 때문이다. 반복 패턴이 많은 문자열일수록 부분 일치 뒤에 어긋나는 경우가 잦아 이 낭비가 커진다.

> ⚠️ 최악 사례는 `"AAAA...A"`에서 `"AA...AB"`를 찾는 것처럼 **거의 일치하다가 마지막에 어긋나는** 입력이다. 매 시작 위치마다 m번 가까이 비교해 정확히 O(nm)이 된다.

<br>

<a id="prefix-and-suffix"></a>

### 2. 접두사와 접미사

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/algorithm/unit23/prefix-suffix.png" alt="문자열 ABAB의 앞 두 글자 AB와 뒤 두 글자 AB가 같아 접두사이면서 접미사인 최대 길이가 2다" width="100%">

| **구분** | **`"ABAB"`에서 (전체 제외)** |
| --- | --- |
| **진접두사** | `A`, `AB`, `ABA` |
| **진접미사** | `B`, `AB`, `BAB` |

KMP는 **접두사이면서 동시에 접미사인 부분**(border)의 최대 길이를 쓴다. 위 그림에서는 `AB`가 그 부분이다.

<br>

<a id="failure-function"></a>

### 3. 실패 함수(부분 일치 테이블)

**실패 함수** `failure[i]`는 패턴의 `0 ~ i`번째 글자까지의 부분 문자열에서 **접두사와 접미사가 일치하는 최대 길이**(전체 제외)다. 패턴 `"ABABC"`의 값은 다음과 같다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/algorithm/unit23/failure-array.png" alt="패턴 ABABC의 실패 함수 값은 0, 0, 1, 2, 0이며 네 번째 글자까지의 ABAB는 앞 AB와 뒤 AB가 같다" width="100%">

| **부분 문자열** | **같은 접두사·접미사** | **failure[i]** |
| --- | --- | --- |
| `A` | 없음 (길이 1은 전체뿐) | **0** |
| `AB` | `A` ≠ `B` | **0** |
| `ABA` | `A` = `A` | **1** |
| `ABAB` | `AB` = `AB` | **2** |
| `ABABC` | `C`로 끝나 일치 없음 | **0** |

**쓰임**: 패턴 앞 `i+1`글자가 텍스트와 일치한 상태에서 다음 글자가 어긋나면, 앞 `failure[i]`글자는 이미 맞아 있다. 그래서 패턴의 `failure[i]`번째 글자부터 비교를 이어 간다.

건너뛴 시작 위치에는 답이 없다. 그 위치에서 일치하려면 겹치는 부분이 `failure[i]`글자보다 긴 border여야 해서, **최대 길이**라는 정의에 어긋난다. 더 짧은 border를 고르면 패턴을 더 많이 밀어 일치를 놓칠 수 있다.

> ⚠️ `failure` 값은 건너뛸 칸 수가 아니라 **남겨 둘 글자 수**다. 패턴이 실제로 밀리는 칸 수는 `j - failure[j-1]`이다 (`j`는 지금까지 일치한 길이).

<br>

<a id="search-process"></a>

### 4. KMP 탐색 과정

텍스트 `"ABABABC"`에서 패턴 `"ABABC"`(failure: 0 0 1 2 0)를 찾는다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/algorithm/unit23/kmp-search-trace.png" alt="텍스트 ABABABC에서 ABABC를 찾다가 네 글자 일치 뒤 어긋나면 텍스트 위치는 그대로 두고 패턴만 두 칸 밀어 세 번째 글자부터 비교한다" width="100%">

①에서 어긋나도 텍스트 위치는 그대로이고 패턴만 `failure[3]=2`로 물러난다. ②의 점선 칸(`AB`)은 다시 읽지 않는다. 문자 비교는 KMP가 8번, 한 칸씩 밀던 브루트 포스가 11번이다.

탐색 규칙은 네 가지다.

1. 글자가 같으면 텍스트 포인터 `i`와 패턴 포인터 `j`를 함께 전진한다
2. 다르면 `j > 0`인 동안 `j = failure[j-1]`로 물러난다 (`i`는 고정)
3. `j = 0`에서도 다르면 `j`는 0으로 두고 `i`만 한 칸 전진한다 (패턴이 한 칸 밀린다)
4. `j == m`이 되면 패턴을 찾은 것이다

<br>

<a id="python-implementation"></a>

### 5. Python 구현

`build_failure`에서 가장 까다로운 줄은 `k = failure[k - 1]`이다. 길이 `k`인 border 다음으로 긴 후보는 **그 border의 border**, 즉 `failure[k-1]`이다. 더 짧은 border는 길이 `k`인 border의 앞과 뒤에도 똑같이 나타나기 때문이다. `"AAAB"`의 `i=3`에서는 `B`가 맞지 않아 `k`가 2 → 1 → 0으로 줄고 값은 0이 된다.

```python
def build_failure(pattern):
    m = len(pattern)
    failure = [0] * m
    k = 0                                # 현재까지 일치한 접두사 길이
    for i in range(1, m):
        while k > 0 and pattern[i] != pattern[k]:
            k = failure[k - 1]           # 일치가 깨지면 더 짧은 접두사로 후퇴
        if pattern[i] == pattern[k]:
            k += 1
        failure[i] = k
    return failure


def kmp_search(text, pattern):
    n, m = len(text), len(pattern)
    if m == 0:                           # 빈 패턴 처리 (§9)
        return []
    failure = build_failure(pattern)
    result = []
    j = 0                                # 패턴 포인터
    for i in range(n):                   # 텍스트 포인터는 전진만 함
        while j > 0 and text[i] != pattern[j]:
            j = failure[j - 1]           # 불일치 → 실패 함수로 점프
        if text[i] == pattern[j]:
            j += 1
            if j == m:                   # 패턴 전체 일치
                result.append(i - m + 1)
                j = failure[j - 1]       # 겹치는 다음 일치도 탐색
    return result


print(kmp_search("ABABABC", "ABABC"))    # [2]
```

> ⚠️ **실패 함수 계산의 핵심**: `build_failure`는 패턴을 자기 자신에 맞춰 보는 KMP 탐색과 같은 구조다. 두 함수 모두 후퇴하는 `while`을 `if`로 바꾸면 한 번만 물러나서 틀린다. `build_failure`에서는 `"AAAB"`의 값이 `0 1 2 0`이 아니라 `0 1 2 1`이 된다. `kmp_search`에서는 텍스트 `"BBBABBABA"`에서 `"BBBB"`를 찾으면 `[2]`가 나오지만 정답은 `[]`다.

**일치 직후 `j`를 어떻게 하느냐**로 찾는 범위가 달라진다. 텍스트 `"AAAA"`, 패턴 `"AA"`(failure: 0 1)로 비교한다.

| **목표** | **일치 직후 처리** | **결과** |
| --- | --- | --- |
| **첫 위치만** | 바로 `return` | `[0]` |
| **겹침 포함 전부** | `j = failure[j-1]` | `[0, 1, 2]` |
| **겹침 없이 전부** | `j = 0` | `[0, 2]` |

```
i=0  j: 0→1
i=1  j: 1→2  일치(위치 0)  j = failure[1] = 1   ← 마지막 A를 다음 매칭의 첫 글자로 남김
i=2  j: 1→2  일치(위치 1)  j = 1
i=3  j: 1→2  일치(위치 2)  j = 1
```

방금 찾은 패턴의 끝부분 중 패턴 앞부분과 같은 `failure[m-1]`글자는 다음 매칭의 앞부분으로 이미 맞아 있다. `j = 0`으로 비우면 이 글자를 버려서 위치 1을 놓친다. 이 입력에서 KMP는 비교 4번, 브루트 포스는 시작 위치 3곳 × 2글자 = 6번이다.

<br>

<a id="time-space-complexity"></a>

### 6. 시간·공간 복잡도

| **단계** | **시간 복잡도** | **공간 복잡도** |
| --- | --- | --- |
| **실패 함수 계산** | O(m) | O(m) |
| **텍스트 탐색** | O(n) | O(1) |
| **전체** | **O(n+m)** | **O(m)** |

`while`이 중첩돼 있어도 선형인 이유는 `j`의 증감을 합산하면 보인다.

1. `i`가 한 칸 갈 때 `j`는 최대 1 늘어난다 → `j`의 증가 총합은 최대 `n`
2. `j`는 0 아래로 내려가지 않는다 → `while`에서의 후퇴 총합도 최대 `n`
3. 따라서 반복 전체가 O(n)이다. `build_failure`도 `k`로 같은 논리라 O(m)이다

<br>

<a id="compare-with-stdlib"></a>

### 7. 브루트 포스 vs KMP, 그리고 표준 라이브러리

| **항목** | **브루트 포스** | **KMP** |
| --- | --- | --- |
| **불일치 시** | 시작 위치를 **한 칸** 밀고 재비교 | `failure` 값만큼 **남기고** 이어서 비교 |
| **텍스트 포인터** | 뒤로 되돌아감 | **전진만** 함 |
| **준비 비용** | 전처리 없음, 추가 공간 O(1) | 실패 함수 계산, 추가 공간 O(m) |

대표적인 표준 라이브러리 구현인 CPython과 OpenJDK는 KMP가 아닌 방식을 쓴다.

Boyer-Moore 계열은 패턴을 **오른쪽 끝부터** 비교해, 패턴에 없는 글자를 만나면 최대 `m`칸을 건너뛴다. 실무에서는 표준 라이브러리를 쓴다. KMP를 직접 짜는 경우는 코딩 테스트, 실패 함수 자체가 필요한 문제(§8), 텍스트를 한 글자씩 흘려받아 되돌아갈 수 없는 경우다.

> 💡 글자가 균등하고 독립이라면 알파벳 크기 σ(≥2)에서 시작 위치당 평균 비교는 1 + 1/σ + 1/σ² + … ≤ 2번이다. 무작위 텍스트에서는 브루트 포스도 평균 O(n)에 가깝다. KMP의 가치는 **반복이 많은 최악 입력에서도 O(n+m)을 보장**한다는 점이다.

<br>

<a id="failure-function-uses"></a>

### 8. 실패 함수 응용 — 주기, 접두사=접미사, 회전

**최소 반복 단위(주기)**: 길이 `N`인 문자열의 `failure[N-1] = k`는 앞 `k`글자 = 뒤 `k`글자라는 뜻이다. 문자열을 `p = N - k`칸 밀어도 겹친 부분이 같으므로 `s[i] = s[i+p]`, 즉 `p`가 주기다. 가장 긴 `k`가 가장 짧은 `p`를 준다.

`N`이 `p`로 나누어떨어지면 길이 `p`인 단위가 `N/p`번 반복된다. 나누어떨어지지 않으면 마지막 단위가 잘린 채 끝나므로 정수 번 반복이 아니다.

이때는 더 긴 주기로도 정수 번 반복이 되지 않는다. `N`을 나누는 주기 `q < N`이 있다면 `p + q ≤ N`이라 `gcd(p, q)`도 주기다(주기성 보조정리). `p`가 가장 짧으므로 `gcd(p, q) = p`이고, `p`가 `q`를 나눠 `N`도 나누게 되어 모순이다.

| **문자열** | **N − failure[N−1]** | **해석** |
| --- | --- | --- |
| `ABCABCABC` | 9 − 6 = **3** | 9 % 3 = 0 → `ABC` 3번 |
| `ABABA` | 5 − 3 = **2** | 5 % 2 ≠ 0 → 주기는 2지만 반복 아님 |
| `ABCD` | 4 − 0 = **4** | p = N → 반복 없음 |

```python
def smallest_unit(s):
    if not s:
        return s
    p = len(s) - build_failure(s)[-1]
    return s[:p] if len(s) % p == 0 else s
```

**접두사이면서 접미사인 문자열 전부**: `failure[N-1]`이 가장 긴 것이고, `failure[failure[N-1]-1]`, … 를 0이 될 때까지 따라가면 짧아지는 순서로 모두 나온다. `"ABABAB"`(failure: 0 0 1 2 3 4)는 4 → 2 → 0이라 `ABAB`, `AB`다. 모든 길이를 잘라 비교하는 방법은 O(N²)이고, 이 방법은 O(N)이다.

**문자열 회전 판별**: `b`가 `a`를 돌린 것이면 `b`는 `a + a`의 부분 문자열이다. 모든 회전을 만들어 비교하면 O(N²), `a + a`에서 KMP로 찾으면 O(N)이다. 길이가 같은지 먼저 확인해야 한다 (`"ABAB"`에 `"AB"`가 들어 있어도 회전은 아니다).

```python
def is_rotation(a, b):
    if len(a) != len(b):
        return False
    if not a:                            # 빈 문자열끼리는 회전으로 본다
        return True
    return len(kmp_search(a + a, b)) > 0
```

<br>

<a id="pitfalls-and-tests"></a>

### 9. 구현 함정과 테스트

| **입력 (텍스트, 패턴)** | **기대 결과** | **잡아내는 버그** |
| --- | --- | --- |
| `("abc", "")` | 약속한 값 (여기서는 `[]`) | 가드가 없으면 `pattern[0]`에서 IndexError |
| `("AAA", "A")` | `[0, 1, 2]` | 일치 뒤 `j` 이동 누락 (`pattern[m]`을 읽어 IndexError) |
| `("AB", "ABC")` | `[]` | 패턴이 더 길 때 나오는 거짓 일치 |

§5의 두 입력도 함께 넣는다. `("AAAA", "AA")`는 겹침 누락을, `("BBBABBABA", "BBBB")`는 `while`을 `if`로 바꾼 오류를 잡는다.

빈 패턴의 결과는 약속하기 나름이다. 실행해 보면 `"abc".find("")`는 `0`이다. 이 구현은 `[]`로 막아 두었다.

> ⚠️ `while j > 0` 조건을 빼면 `j = 0`에서 `failure[-1]`을 읽는다. Python은 오류 없이 마지막 값을 돌려준다. 그 값이 0이면 `j`가 0에 머물러 **무한 루프**에 빠진다. 0이 아니어도 무한 루프나 **조용히 틀린 결과**가 나올 수 있다. 예를 들어 패턴 `"AA"`는 텍스트 글자 `B`를 만나면 `j`가 0 → 1 → 0을 반복한다.
