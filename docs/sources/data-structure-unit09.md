# 출처 기록: data-structure/unit09

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `7f903a1ffc86`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 48 · 조건 빠짐 3 · 과장 2 · 근거 못 찾음 3 · 빠진 개념 2 · 그림 오류 0 · 흐름 3 · 인용 불일치 1

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 공식 | [HashMap (Java SE 21)](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/HashMap.html) (Java SE 21) | 18행, 129행, 137행, 184행 |
| 공식 | [Map (Java SE 21)](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/Map.html) (Java SE 21) | 55행 |
| 공식 | [OpenJDK HashMap.java](https://raw.githubusercontent.com/openjdk/jdk/jdk-21%2B35/src/java.base/share/classes/java/util/HashMap.java) (jdk-21+35) | 47행, 86행, 129행 |
| 공식 | [Python Glossary: hashable](https://docs.python.org/3/glossary.html) (Python 3 현재판) | 38행, 42행, 43행, 44행, 57행 |
| 공식 | [Python Built-in Types: dict, set](https://docs.python.org/3/library/stdtypes.html) (Python 3 현재판) | 32행, 146행 |
| 공식 | [Python Data model: object.__hash__](https://docs.python.org/3/reference/datamodel.html) (Python 3 현재판) | 45행, 49행 |
| 공식 | [Abseil Containers guide](https://abseil.io/docs/cpp/guides/container) (현재판) | 127행 |
| 공식 | [Abseil Swiss Tables Design Notes](https://abseil.io/about/design/swisstables) (현재판) | 114행 |
| 교재 | [OpenDSA: Improved Collision Resolution](https://opendsa-server.cs.vt.edu/ODSA/Books/CS3/html/HashCImproved.html) (CS3) | 96행, 97행, 102행, 104행 |
| 교재 | [OpenDSA: Deletion (Hashing)](https://opendsa-server.cs.vt.edu/ODSA/Books/CS3/html/HashDel.html) (CS3) | 116행 |
| 교재 | [OpenDSA: Hashing Introduction](https://opendsa-server.cs.vt.edu/ODSA/Books/CS3/html/HashIntro.html) (CS3) | 3행, 24행, 25행, 30행, 47행, 63행, 176행 |
| 교재 | [OpenDSA: Analysis of Closed Hashing](https://opendsa-server.cs.vt.edu/ODSA/Books/CS3/html/HashAnal.html) (CS3) | 122행 |
| 교재 | [OpenDSA: Open Hashing](https://opendsa-server.cs.vt.edu/ODSA/Books/CS3/html/OpenHash.html) (CS3) | 67행, 83행, 133행 |
| 교재 | [Open Data Structures 5.1 ChainedHashTable](https://opendatastructures.org/ods-java/5_1_ChainedHashTable_Hashin.html) (Java edition) | 84행, 122행, 129행 |
| 교재 | [Open Data Structures 5.2 LinearHashTable](https://opendatastructures.org/ods-java/5_2_LinearHashTable_Linear_.html) (Java edition) | 68행, 72행, 110행 |
| 교재 | [Open Data Structures 6.2 BinarySearchTree](https://opendatastructures.org/ods-java/6_2_BinarySearchTree_Unbala.html) (Java edition) | 17행 |
| 교재 | [OpenDSA: Calculating Program Running Time](https://opendsa-server.cs.vt.edu/ODSA/Books/CS3/html/AnalProgram.html) (CS3) | 15행, 16행 |
| 교재 | [Algorithms 4e: Hash Tables](https://algs4.cs.princeton.edu/34hash/) (4판) | 직접 근거 아님 (열지 못함) |

## 고칠 곳

- **32행 조건 빠짐**: 그래서 저장 순서가 유지되지 않고, "다음으로 큰 키" 같은 순서 기반 질문에는
  - 기본 해시 테이블은 삽입 순서를 보장하지 않지만 §7에서 예로 드는 Python dict는 3.7부터 삽입 순서를 보장하며, 그래도 키의 크기 순서는 알 수 없다고 구분한다.
  - 원문: "Changed in version 3.7: Dictionary order is guaranteed to be insertion order."
  - 출처: [Python Built-in Types: dict, set](https://docs.python.org/3/library/stdtypes.html)
- **57행 과장**: Python은 반대로 막는다. 해시 가능한 객체는
  - Python이 막는 것은 리스트·딕셔너리 같은 내장 가변 컨테이너이고, 사용자 정의 클래스의 객체는 내용이 바뀔 수 있어도 기본적으로 키가 될 수 있다고 범위를 좁힌다.
  - 원문: "Objects which are instances of user-defined classes are hashable by default."
  - 출처: [Python Glossary: hashable](https://docs.python.org/3/glossary.html)
- **68행 조건 빠짐**: 빈 칸을 만날 때까지 탐사한다
  - 키를 찾으면 바로 멈추고, 빈 칸(체이닝은 체인 끝)까지 가는 것은 키가 없을 때라고 적는다.
  - 원문: "In the latter case, we conclude that x is not contained in the hash table and return null." (문서에서 글자로 확인하지 못함)
  - 출처: [Open Data Structures 5.2 LinearHashTable](https://opendatastructures.org/ods-java/5_2_LinearHashTable_Linear_.html)
- **116행 조건 빠짐**: 새 키를 넣을 때 그 칸을 재사용할 수 있지만
  - 삭제 표시 칸을 만나도 바로 넣지 말고, 빈 칸까지 탐사해 같은 키가 없음을 확인한 뒤 재사용해야 한다는 조건을 붙인다.
  - 원문: "to avoid inserting duplicate keys, it will still be necessary for the search procedure to follow the probe sequence"
  - 출처: [OpenDSA: Deletion (Hashing)](https://opendsa-server.cs.vt.edu/ODSA/Books/CS3/html/HashDel.html)
- **127행 과장**: 보통 50%, 최대 80% 안팎으로 제한한다
  - 80%를 상한처럼 적지 말고, 교재의 경험칙은 절반 안팎이며 실제 한계는 구현마다 다르다(예: Abseil Swiss table은 87.5%)고 적는다.
  - 원문: "The max load factor is 87.5%, after which the table doubles in size (making load factor go down by 2x)."
  - 출처: [Abseil Containers guide](https://abseil.io/docs/cpp/guides/container)

## 빠진 개념

- **이차 탐사가 빈 칸을 찾는다고 보장되는 조건**: 삽입이 실패할 수 있다고만 하고 끝나서, 그러면 어떻게 쓰느냐는 질문에 답이 없다. 테이블 크기가 소수이고 절반 미만으로 차 있으면 빈 칸을 반드시 찾는다.
  - 원문: "Thus, if the table is less than half full, we can be certain that a free slot will be found."
  - 출처: [OpenDSA: Improved Collision Resolution](https://opendsa-server.cs.vt.edu/ODSA/Books/CS3/html/HashCImproved.html)
- **키와 값을 함께 저장하고, 같은 키를 다시 넣으면 값을 덮어쓴다**: §2는 버킷에 값을 저장한다고만 하고 다른 키가 있는 경우만 다룬다. 키도 저장해야 §3의 동등성 비교가 가능하고, 같은 키가 이미 있을 때의 동작도 이어지는 질문이다.
  - 원문: "If the map previously contained a mapping for the key, the old value is replaced."
  - 출처: [HashMap (Java SE 21)](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/HashMap.html)

## 근거를 찾지 못한 곳

- 164행: | 정렬 + 투 포인터       | O(n log n)   | O(1) (제자리 정렬 시) |
- 175행: 해시 계산과 추가 메모리가 이득을 못 준다
- 184행: 리사이징 중에 접근하면 노드가 유실되거나 키를 찾지 못할 수 있다.

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] 기본적인 해시 테이블은 유지되지 않지만 Python dict는 3.7부터 삽입 순서를 보장한다. 키의 크기 순서는 여전히 알 수 없다 (https://docs.python.org/3/library/stdtypes.html (처방에 인용된 문장을 근거로 함. 직접 조회는 해당 부분 앞에서 잘려 확인하지 못함))
  - 원문: "Changed in version 3.7: Dictionary order is guaranteed to be insertion order."
- [supported] 재사용하기 전에 빈 칸까지 탐사해 같은 키가 없음을 확인한다 (https://opendsa-server.cs.vt.edu/ODSA/Books/CS3/html/HashDel.html)
  - 원문: "to avoid inserting duplicate keys, it will still be necessary for the search procedure"
- [supported] 내장 가변 컨테이너만 막고, 사용자 정의 클래스의 객체는 기본적으로 키가 된다 (https://docs.python.org/3/glossary.html)
  - 원문: "mutable containers (such as lists or dictionaries) are not; ... Objects which are instances of user-defined classes are hashable by default."
- [supported] 키를 찾으면 바로 멈추고, 체인 끝이나 빈 칸까지 가는 것은 키가 없을 때다 (https://opendatastructures.org/ods-java/5_2_LinearHashTable_Linear_.html (직접 열어 확인))
  - 원문: "In the latter case, we conclude that x is not contained in the hash table and return null." (문서에서 글자로 확인하지 못함)
- [supported] 교재의 경험칙은 절반 안팎이고 실제 한계는 구현마다 다르다 (Abseil Swiss table은 최대 87.5%) (https://opendsa-server.cs.vt.edu/ODSA/Books/CS3/html/HashAnal.html , https://abseil.io/docs/cpp/guides/container)
  - 원문: "the rule of thumb is to design a hashing system so that the hash table never gets above about half full"
- [supported] 이차 탐사는 테이블 크기가 소수이고 절반 미만으로 차 있으면 빈 칸을 반드시 찾는다 (https://opendsa-server.cs.vt.edu/ODSA/Books/CS3/html/HashCImproved.html)
  - 원문: "Thus, if the table is less than half full, we can be certain that a free slot will be found."
- [supported] 버킷에 키와 값을 함께 저장하고, 같은 키를 다시 넣으면 값을 덮어쓴다 (https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/HashMap.html)
  - 원문: "If the map previously contained a mapping for the key, the old value is replaced."
- [supported] Python 사용자 정의 클래스 객체의 기본 해시 값은 id()에서 나온다 (https://docs.python.org/3/glossary.html)
  - 원문: "They all compare unequal (except with themselves), and their hash value is derived from their id()."
- [supported] Python dict는 3.7부터 삽입 순서를 보장한다 (https://docs.python.org/3/library/stdtypes.html (처방 인용 기준, 직접 조회로는 확인하지 못함))
  - 원문: "Changed in version 3.7: Dictionary order is guaranteed to be insertion order. This behavior was an implementation detail of CPython from 3.6."
