# 출처 기록: data-structure/unit07

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `bc6f726f5ff2`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 39 · 틀림 1 · 조건 빠짐 4 · 과장 1 · 근거 못 찾음 8 · 빠진 개념 1 · 그림 오류 0 · 흐름 5 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 공식 | [NIST DADS — trie](https://xlinux.nist.gov/dads/HTML/trie.html) (현재 웹판) | 11행, 61행 |
| 공식 | [NIST DADS — Patricia tree](https://xlinux.nist.gov/dads/HTML/patriciatree.html) (현재 웹판) | 직접 근거 아님 |
| 공식 | [NIST DADS — digital tree](https://xlinux.nist.gov/dads/HTML/digitaltree.html) (현재 웹판) | 3행 |
| 공식 | [rax.c (antirez/rax, radix tree 구현)](https://raw.githubusercontent.com/antirez/rax/master/rax.c) (master) | 148행, 149행, 151행 |
| 공식 | [rax README](https://raw.githubusercontent.com/antirez/rax/master/README.md) (master) | 133행, 140행 |
| 공식 | [The Python Tutorial — 5. Data Structures](https://docs.python.org/3/tutorial/datastructures.html) (Python 3 현재판) | 101행, 188행 |
| 공식 | [Python Standard Library — Built-in Types](https://docs.python.org/3/library/stdtypes.html) (Python 3 현재판) | 34행 |
| 공식 | [Apache Lucene 10.3 — lucene103 codec package](https://lucene.apache.org/core/10_3_0/core/org/apache/lucene/codecs/lucene103/package-summary.html) (10.3.0) | 153행 |
| 공식 | [PostgreSQL — SP-GiST Indexes](https://www.postgresql.org/docs/current/spgist.html) (current) | 직접 근거 아님 |
| 공식 | [Linux kernel — LC-trie implementation notes](https://docs.kernel.org/networking/fib_trie.html) (latest) | 직접 근거 아님 |
| 교재 | [Algorithms 4/e — 5.2 Tries 강의 슬라이드 (Sedgewick, Wayne)](https://www.cs.princeton.edu/courses/archive/spring21/cos226/lectures/52Tries.pdf) (COS 226 Spring 2021) | 3행, 15행, 16행, 17행, 19행, 47행, 57행, 61행, 71행, 72행, 74행, 76행, 92행, 96행, 98행, 99행, 105행, 106행, 108행, 110행, 122행, 123행, 125행, 141행, 153행, 165행, 166행 |
| 교재 | [Algorithms 4/e — 5.2 Tries 강의 슬라이드 (삭제 포함 판)](https://www.cs.princeton.edu/courses/archive/fall13/cos226/lectures/52Tries.pdf) (COS 226 Fall 2013) | 82행, 83행, 84행, 86행, 97행, 101행, 116행, 118행, 189행 |
| 교재 | [Algorithms 4/e booksite — 5.2 Tries](https://algs4.cs.princeton.edu/52trie/) | 직접 근거 아님 (열지 못함) |

## 고칠 곳

- **92행 조건 빠짐**: 문자열 길이가 **M**일 때 탐색, 삽입, 삭제는 모두 **O(M)** 이다
  - O(M)은 알파벳 크기 σ를 상수로 보고 자식을 O(1)에 찾을 때라는 조건을 붙이고, 배열 자식은 새 노드의 σ칸 초기화, 연결 리스트 자식은 자식 찾기 비용이 더 든다고 적는다.
  - 원문: "R-way trie L logR n R + L (R+1) n 1.12 out of"
  - 출처: [Algorithms 4/e — 5.2 Tries 강의 슬라이드 (Sedgewick, Wayne)](https://www.cs.princeton.edu/courses/archive/spring21/cos226/lectures/52Tries.pdf)
- **101행 조건 빠짐**: 키를 사전순으로 순회할 수도 있다
  - 자식을 문자 순서로 방문해야 사전순이 되며, 배열 자식은 그대로 되지만 이 노트의 dict 자식은 노드마다 자식 키를 정렬해야 한다고 적는다.
  - 원문: "returns a list of all the keys used in the dictionary, in insertion order (if you want it sorted, just use"
  - 출처: [The Python Tutorial — 5. Data Structures](https://docs.python.org/3/tutorial/datastructures.html)
- **106행 과장**: | 트라이 | 질의 길이 M에만 비례 |
  - M에만 비례하는 것은 접두사 노드까지 내려가는 비용이고, 자동완성과 사전순 순회는 그 아래 서브트리를 도는 비용이 더해진다고 고친다.
  - 원문: "collect keys in that subtrie"
  - 출처: [Algorithms 4/e — 5.2 Tries 강의 슬라이드 (Sedgewick, Wayne)](https://www.cs.princeton.edu/courses/archive/spring21/cos226/lectures/52Tries.pdf)
- **133행 조건 빠짐**: **자식이 하나뿐인 노드를 부모와 합쳐서**, 간선에 한 글자가 아니라 **문자열**을 붙인
  - 단어가 끝나는 노드는 자식이 하나여도 합치지 않는다는 조건(예: test와 tests)을 정의에 넣는다.
  - 원문: "Compressed nodes represent chains of nodes that are not keys and have exactly a single child."
  - 출처: [rax README](https://raw.githubusercontent.com/antirez/rax/master/README.md)
- **151행 조건 빠짐**: **부모에 자식이 하나만 남으면 그 자식 간선을 부모와 합친다**
  - 먼저 플래그를 끄고 자식이 없을 때만 노드를 지우며, 자식이 하나 남은 노드는 단어 끝이 아닐 때만(루트 제외) 자식과 합친다고 고친다.
  - 원문: "If after the removal the node has just a single child and is not a key, we need to try to compress it."
  - 출처: [rax.c (antirez/rax, radix tree 구현)](https://raw.githubusercontent.com/antirez/rax/master/rax.c)
- **188행 틀림**: 사전순에서는 접두어가 **바로 다음 번호**로 온다
  - 접두어인 짧은 번호가 앞에 오므로, '어떤 번호가 다른 번호의 접두어라면 바로 다음 번호도 그 번호로 시작하므로 이웃끼리만 비교하면 된다'로 고친다.
  - 원문: "If one sequence is an initial sub-sequence of the other, the shorter sequence is the smaller (lesser) one."
  - 출처: [The Python Tutorial — 5. Data Structures](https://docs.python.org/3/tutorial/datastructures.html)

## 빠진 개념

- **최장 접두사 일치(longest prefix match)**: 7절이 IP 라우팅 테이블을 용도로 들지만 트라이로 무엇을 찾는지 설명이 없다. 질의를 따라 내려가며 마지막으로 만난 종료 노드를 기억하는 연산이고, 3절의 접두사 검색과 방향이 반대라 헷갈리기 쉽다.
  - 원문: "Longest prefix match. Find longest key in symbol table that is a prefix of query string."
  - 출처: [Algorithms 4/e — 5.2 Tries 강의 슬라이드 (Sedgewick, Wayne)](https://www.cs.princeton.edu/courses/archive/spring21/cos226/lectures/52Tries.pdf)

## 근거를 찾지 못한 곳

- 3행: **디지털 트리**(Digital Tree)라고도 하며
- 98행: O(M log N) (비교 한 번이 최대 M글자)
- 99행: | **균형 BST** | O(M log N) | 가능, O(M log N) |
- 122행: | **해시맵 자식** | 실제 있는 문자만 저장 |
- 123행: | **연결 리스트 자식** | 자식을 리스트로 저장 | 자식 찾기가 느려짐 |
- 141행: | **조회** | O(M) | O(M), 같음 |
- 153행: 문서 검색의 역색인에 쓰인다
- 189행: 번호마다 모든 접두사를 만들어 셋에 있는지 확인

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] 자식을 문자 순서로 방문해야 사전순이 된다. dict 자식은 삽입 순서를 유지하므로 노드마다 키를 정렬해야 한다 (https://docs.python.org/3/tutorial/datastructures.html)
  - 원문: "Performing list(d) on a dictionary returns a list of all the keys used in the dictionary, in insertion order (if you want it sorted, just use sorted(d) instead)."
- [supported] 접두사 노드까지 O(M), 이후 서브트리 순회. 비교 표의 접두사 검색 세 행에 '결과 순회'를 맞춰 적음 (https://www.cs.princeton.edu/courses/archive/spring21/cos226/lectures/52Tries.pdf)
  - 원문: "Prefix matches. Find all keys in symbol table that start with a given prefix. / find subtrie for all keys beginning with "sh" / collect keys in that subtrie"
- [supported] 자식이 하나뿐이면서 단어의 끝이 아닌 노드만 합친다(루트 제외). test와 tests에서 test 끝 노드는 남는다 (https://raw.githubusercontent.com/antirez/rax/master/README.md)
  - 원문: "Compressed nodes represent chains of nodes that are not keys and have exactly a single child"
- [supported] 플래그를 끄고 자식이 없을 때만 노드를 지운다. 단어 끝이 아닌데 자식이 하나 남은 노드(루트 제외)는 자식과 합친다 (https://raw.githubusercontent.com/antirez/rax/master/rax.c)
  - 원문: "If this node has no children, the deletion needs to reclaim the no longer used nodes. / If after the removal the node has just a single child and is not a key, we need to try to compress it."
- [not_supported] 접두어인 짧은 번호가 앞에 온다. 접두어 관계가 있으면 바로 다음 번호도 그 번호로 시작하므로 이웃끼리만 비교하면 된다 (https://docs.python.org/3/tutorial/datastructures.html)
  - 원문: "If one sequence is an initial sub-sequence of the other, the shorter sequence is the smaller (lesser) one."
- [supported] σ를 상수로 보고 자식을 O(1)에 찾을 때 O(M). 배열 자식은 새 노드의 σ칸 초기화, 연결 리스트 자식은 자식 찾기 비용이 더 든다 (https://www.cs.princeton.edu/courses/archive/spring21/cos226/lectures/52Tries.pdf)
  - 원문: "Search hit. Θ(L). Search miss (worst case). Θ(L)."
- [not_supported] 비교하는 글자 수는 같은 O(M)이고, 거쳐 가는 노드와 포인터 이동이 줄어든다 (노트 내부의 모순 정리(처방 4). 압축 트라이 구조는 https://raw.githubusercontent.com/antirez/rax/master/README.md)
  - 원문: "Compressed nodes represent chains of nodes that are not keys and have exactly a single child"
- [supported] 최장 접두사 일치: 저장된 항목 중 질의의 접두사이면서 가장 긴 것을, 따라 내려가며 마지막으로 만난 종료 노드를 기억해 찾는다 (https://algs4.cs.princeton.edu/52trie/TrieST.java.html (검색 결과 요약으로 확인, 파일은 직접 열지 않음))
  - 원문: "Longest prefix match. Find longest key in symbol table that is a prefix of query string. / Search for query string. Keep track of longest key encountered." (문서에서 글자로 확인하지 못함)
- [supported] Python dict는 삽입 순서를 유지한다 (https://docs.python.org/3/tutorial/datastructures.html)
  - 원문: "Performing list(d) on a dictionary returns a list of all the keys used in the dictionary, in insertion order"
- [supported] 간선 분할 절차 보완: 첫 글자가 같은 간선이 없으면 새 간선을 만들고, 라벨이 모두 일치하며 단어가 끝나면 플래그를 켜고, 분할 후 글자가 남으면 새 간선을 만든다 (처방 4의 흐름 지적에 따른 알고리즘 절차 보완(외부 문서 확인 없음))
  - 원문: "Set the split node as the current node, set current index at child[1] and continue insertion algorithm as usually. / Otherwise set the node as a key." (문서에서 글자로 확인하지 못함)
