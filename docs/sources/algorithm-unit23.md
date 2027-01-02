# 출처 기록: algorithm/unit23

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `65254a3fa96d`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 49 · 조건 빠짐 3 · 과장 1 · 근거 못 찾음 1 · 빠진 개념 2 · 그림 오류 0 · 흐름 2 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 표준 | [Python Language Reference - Expressions](https://docs.python.org/3/reference/expressions.html) (3 (현재판)) | 201행 |
| 공식 | [CPython Objects/stringlib/fastsearch.h](https://raw.githubusercontent.com/python/cpython/main/Objects/stringlib/fastsearch.h) (main) | 154행 |
| 공식 | [OpenJDK java.lang.StringUTF16 (indexOf)](https://raw.githubusercontent.com/openjdk/jdk/master/src/java.base/share/classes/java/lang/StringUTF16.java) (master) | 직접 근거 아님 |
| 공식 | [Python Built-in Types (str, 공통 시퀀스 연산)](https://docs.python.org/3/library/stdtypes.html) (3 (현재판)) | 86행, 113행, 124행, 196행, 203행 |
| 교재 | [Knuth, Morris, Pratt - Fast Pattern Matching in Strings, SIAM J. Comput. 6(2)](https://cs.brown.edu/courses/csci1810/fall-2023/resources/ch2_readings/kmp_strings.pdf) (1977) | 3행, 25행, 26행, 28행, 34행, 40행, 41행, 42행, 43행, 44행, 46행, 48행, 58행, 62행, 63행, 105행, 112행, 132행, 133행, 134행, 139행, 149행, 154행, 156행, 162행, 164행, 168행, 169행, 170행, 180행 |
| 교재 | [Sedgewick & Wayne, Algorithms 4th ed. 5.3 Substring Search 슬라이드](https://www.cs.princeton.edu/courses/archive/spring24/cos226/lectures/53SubstringSearch.pdf) (Spring 2024) | 9행, 13행, 15행, 58행, 64행, 122행, 151행, 156행, 182행, 186행, 197행 |
| 교재 | [Algorithms 4th ed. 5.3 Substring Search 웹 페이지](https://algs4.cs.princeton.edu/53substring/) | 직접 근거 아님 (열지 못함) |

## 고칠 곳

- **63행 조건 빠짐**: 다르면 `j > 0`인 동안 `j = failure[j-1]`로 물러난다 (`i`는 고정)
  - `j = 0`에서도 다르면 패턴은 그대로 두고 텍스트 포인터 `i`만 한 칸 전진한다는 경우를 규칙에 넣는다.
  - 원문: "means that we are to slide the pattern all the waypast the current text character"
  - 출처: [Knuth, Morris, Pratt - Fast Pattern Matching in Strings, SIAM J. Comput. 6(2)](https://cs.brown.edu/courses/csci1810/fall-2023/resources/ch2_readings/kmp_strings.pdf)
- **154행 과장**: 대표적인 표준 라이브러리 구현은 KMP만 쓰지 않고 Boyer-Moore 계열이나 단순 탐색 등 다른 방식을 쓴다
  - 'KMP만 쓰지 않고'는 KMP도 함께 쓴다는 뜻으로 읽히므로 'KMP 대신'으로 바꾸고, CPython은 Boyer-Moore·Horspool 혼합과 Two-Way, OpenJDK의 자바 코드는 단순 탐색이라고 예를 든다.
  - 원문: "If the strings are long enough, use Crochemore and Perrin's Two-Way algorithm"
  - 출처: [CPython Objects/stringlib/fastsearch.h](https://raw.githubusercontent.com/python/cpython/main/Objects/stringlib/fastsearch.h)
- **186행 조건 빠짐**: return len(a) == len(b) and len(kmp_search(a + a, b)) > 0
  - 이 노트의 `kmp_search`는 빈 패턴에 `[]`를 돌려주므로 `is_rotation("", "")`가 정의와 달리 False가 된다. 빈 문자열을 따로 처리하거나 비어 있지 않은 입력이라고 적는다.
  - 원문: "A string s is a cyclic rotation of t if s and t have the same length and s is a suffix of t followed by a prefix of t."
  - 출처: [Sedgewick & Wayne, Algorithms 4th ed. 5.3 Substring Search 슬라이드](https://www.cs.princeton.edu/courses/archive/spring24/cos226/lectures/53SubstringSearch.pdf)
- **203행 조건 빠짐**: 0이 아니면 **조용히 틀린 결과**가 나올 수 있다
  - 마지막 값이 0이 아니어도 무한 루프가 날 수 있다(패턴 `AA`, 텍스트 글자 `B`이면 j가 0→1→0을 반복). '0이 아니면 무한 루프나 틀린 결과가 나올 수 있다'로 고친다.

## 빠진 개념

- **가장 긴 border를 써야 일치를 놓치지 않는 이유**: 노트는 남긴 글자가 이미 맞아 있다는 점만 설명한다. 건너뛴 시작 위치에 답이 없다는 근거가 없어 '왜 최대 길이인가', '건너뛰어도 되는가'에 답하지 못한다. 그 사이 위치에서 일치하려면 더 긴 border가 있어야 하므로 모순이라고 설명하면 된다.
  - 원문: "one, two, orthree shifts couldn’tpossiblylead to amatch."
  - 출처: [Knuth, Morris, Pratt - Fast Pattern Matching in Strings, SIAM J. Comput. 6(2)](https://cs.brown.edu/courses/csci1810/fall-2023/resources/ch2_readings/kmp_strings.pdf)
- **가장 짧은 주기 p가 N을 나누지 못하면 더 긴 주기로도 정수 번 반복이 될 수 없는 이유**: `smallest_unit`은 가장 짧은 p 하나만 검사하고 s를 돌려준다. 노트의 '마지막 단위가 잘린다'는 설명은 p에만 해당해, N을 나누는 더 긴 주기 q가 있을 가능성을 배제하지 못한다. q가 N의 진약수면 p+q ≤ N이라 gcd(p, q)도 주기가 되고, p가 가장 짧으므로 p가 q와 N을 나누게 된다.
  - 원문: "Lemma 1 implies that all periods q which are not multiples of P(a) must be greater than lal-P(a)+ gcd(q, P(a))."
  - 출처: [Knuth, Morris, Pratt - Fast Pattern Matching in Strings, SIAM J. Comput. 6(2)](https://cs.brown.edu/courses/csci1810/fall-2023/resources/ch2_readings/kmp_strings.pdf)

## 근거를 찾지 못한 곳

- 156행: 시작 위치당 평균 비교는 1 + 1/σ + 1/σ² + … ≤ 2번이다

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [overstated] 같은 규칙에 'j = 0에서도 다르면 패턴은 그대로 두고 i만 한 칸 전진한다'를 추가 (https://cs.brown.edu/courses/csci1810/fall-2023/resources/ch2_readings/kmp_strings.pdf (처방이 제시한 출처. 스캔본이라 직접 읽지는 못했고 노트의 코드 동작과 일치함을 확인))
  - 원문: "since it points to b, which doesn't match that a, we shift the pattern one space right and move to the next input character"
- [supported] KMP 대신 다른 방식을 쓴다. CPython은 Boyer-Moore·Horspool 혼합이 바탕이고 문자열이 충분히 길면 Two-Way, OpenJDK String.indexOf의 자바 코드는 단순 탐색 (https://raw.githubusercontent.com/python/cpython/main/Objects/stringlib/fastsearch.h , https://raw.githubusercontent.com/openjdk/jdk/master/src/java.base/share/classes/java/lang/StringLatin1.java)
  - 원문: "based on a mix between boyer-moore and horspool / If the strings are long enough, use Crochemore and Perrin's Two-Way algorithm / (OpenJDK) Look for first character. ... Found first character, now look at the rest of value" (문서에서 글자로 확인하지 못함)
- [supported] 길이를 먼저 확인하고, 빈 문자열끼리는 True를 돌려준 뒤 KMP로 탐색 (https://www.cs.princeton.edu/courses/archive/spring24/cos226/lectures/53SubstringSearch.pdf (처방이 제시한 출처. PDF 본문은 읽지 못함))
  - 원문: "Check that s and t are the same length. Search for s in t + t using Knuth–Morris–Pratt."
- [supported] 0이 아니어도 무한 루프나 틀린 결과가 나올 수 있다 (패턴 AA, 텍스트 글자 B면 j가 0→1→0 반복) (https://docs.python.org/3/library/stdtypes.html (음수 인덱스. 따로 열지 않았고 반복 과정은 코드를 손으로 추적))
  - 원문: "If i or j is negative, the index is relative to the end of sequence s: len(s) + i or len(s) + j is substituted."
- [supported] 건너뛴 시작 위치에 답이 있으려면 failure[i]보다 긴 border가 있어야 하므로 답이 없고, 더 짧은 border를 고르면 일치를 놓칠 수 있다 (https://cs.brown.edu/courses/csci1810/fall-2023/resources/ch2_readings/kmp_strings.pdf (처방 제시, 직접 읽지 못함. 최대 길이 정의에서 추론))
  - 원문: "Let f[j] be the largest i less than j such that pattern[1]...pattern[i-1] = pattern[j-i+1]...pattern[j-1] / What we want is to find the least amount of shift for which these characters can possibly match the shifted pattern / one, two, or three shifts couldn't possibly lead to a match" (문서에서 글자로 확인하지 못함)
- [supported] 길이 k인 border 다음 후보는 failure[k-1]이며, AAAB의 i=3에서 k가 2→1→0으로 줄어든다 (노트의 build_failure 코드를 손으로 추적)
  - 원문: "we can use essentially the same pattern-matching algorithm as above to compute f[j+1], with text = pattern / The algorithm of §2 would run correctly in linear time even if f[j] were used instead of next[j]" (문서에서 글자로 확인하지 못함)
- [supported] p가 N을 나누지 못하면 N을 나누는 더 긴 주기 q < N도 없다 (p+q ≤ N이면 gcd(p, q)도 주기) (https://cs.uwaterloo.ca/twiki/view/CoWiki/PeriodicityLemma (검색 결과로 보조정리 조건 확인))
  - 원문: "LEMMA 1. If p and q are periods of α, and p+q ≤ |α| + gcd(p, q), then gcd(p, q) is a period of α." (문서에서 글자로 확인하지 못함)
- [supported] CPython은 Boyer-Moore·Horspool 혼합이 바탕이고 문자열이 충분히 길면 Two-Way를 쓴다 (https://raw.githubusercontent.com/python/cpython/main/Objects/stringlib/fastsearch.h)
  - 원문: "fast search/count implementation, based on a mix between boyer-moore and horspool / If the strings are long enough, use Crochemore and Perrin's Two-Way algorithm, which has worst-case O(n) runtime"
- [supported] OpenJDK String.indexOf의 자바 코드는 첫 글자를 찾고 나머지를 차례로 비교한다 (https://raw.githubusercontent.com/openjdk/jdk/master/src/java.base/share/classes/java/lang/StringLatin1.java)
  - 원문: "// Look for first character. ... // Found first character, now look at the rest of value" (문서에서 글자로 확인하지 못함)
- [supported] Boyer-Moore 계열은 패턴을 오른쪽 끝부터 비교해, 패턴에 없는 글자를 만나면 최대 m칸을 건너뛴다 (https://algs4.cs.princeton.edu/53substring/BoyerMoore.java (검색 결과 요약으로 불일치 글자 건너뛰기 규칙 확인))
  - 원문: "Scan characters in pattern from right to left. Can skip as many as m text chars when finding one not in the pattern." (문서에서 글자로 확인하지 못함)
