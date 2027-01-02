# 출처 기록: data-structure/unit05

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `4e1ddb9a1e16`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 41 · 조건 빠짐 2 · 과장 3 · 근거 못 찾음 4 · 빠진 개념 2 · 그림 오류 0 · 흐름 2 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 교재 | [Shaffer, Data Structures and Algorithm Analysis, Edition 3.2 (Java) - 5장 Binary Trees](https://people.cs.vt.edu/~shaffer/Book/JAVA3e20130328.pdf) (2013-03-28 판) | 3행, 7행, 13행, 20행, 22행, 24행, 34행, 39행, 41행, 47행, 57행, 97행, 112행, 117행, 122행, 124행, 162행, 163행, 168행, 169행, 171행, 207행, 211행 |
| 교재 | [Sedgewick & Wayne, Algorithms 4th ed. - 3.2 Binary Search Trees 슬라이드](https://www.cs.princeton.edu/courses/archive/spr18/cos226/lectures/32BinarySearchTrees.pdf) (4판, 2018 봄 학기) | 114행, 121행, 175행, 181행, 197행, 199행 |
| 교재 | [NIST DADS - perfect binary tree](https://xlinux.nist.gov/dads/HTML/perfectBinaryTree.html) (표시 없음) | 23행, 24행, 25행, 35행, 39행 |
| 교재 | [NIST DADS - full binary tree](https://xlinux.nist.gov/dads/HTML/fullBinaryTree.html) (표시 없음) | 33행 |
| 교재 | [Morin, Open Data Structures (Java) - 6.2 BinarySearchTree](https://opendatastructures.org/ods-java/6_2_BinarySearchTree_Unbala.html) (표시 없음) | 131행, 139행, 148행, 164행 |
| 교재 | [Horowitz, Sahni, Mehta, Fundamentals of Data Structures in C++ 2판 - 5장 연습문제 3 해설](https://www.cise.ufl.edu/~sahni/fdsc2ed/exerciseSolutions/2edfds1_8_8/chp5/p264e3.html) (2판) | 75행, 79행 |
| 교재 | [Horowitz, Sahni, Mehta, Fundamentals of Data Structures in C++ 2판 - 5장 연습문제 2 해설](https://www.cise.ufl.edu/~sahni/fdsc2ed/exerciseSolutions/2edfds1_8_8/chp5/p264e2.html) (2판) | 58행, 104행 |
| 교재 | [OpenDSA CS3 - Binary Search Trees](https://opendsa-server.cs.vt.edu/ODSA/Books/CS3/html/BST.html) (표시 없음) | 115행 |
| 교재 | [Algorithms 4th ed. booksite - 3.2 Binary Search Trees](https://algs4.cs.princeton.edu/32bst/) | 직접 근거 아님 (열지 못함) |

## 고칠 곳

- **41행 조건 빠짐**: 한국어 번역은 교재마다 달라서 정 이진 트리를 포화 이진 트리로 부르기도 한다
  - 번역뿐 아니라 영어 용어 full·complete의 뜻도 교재마다 다르므로, 용어보다 조건을 말하는 것이 기준이라고 고친다.
  - 원문: "While these definitions for full and complete binary tree are the ones most commonly used, they are not universal."
  - 출처: [Shaffer, Data Structures and Algorithm Analysis, Edition 3.2 (Java) - 5장 Binary Trees](https://people.cs.vt.edu/~shaffer/Book/JAVA3e20130328.pdf)
- **75행 과장**: 전위와 후위만 있으면 루트는 알아도 나머지 노드가 왼쪽인지 오른쪽인지 알 수 없다
  - 방향을 알 수 없는 것은 자식이 1개인 노드뿐이며, 모든 내부 노드의 자식이 2개인 정 이진 트리라면 전위+후위로도 유일하게 복원된다고 고친다.
  - 원문: "If a non-terminal node has one child, it is impossible to determine if this child is a left or right child." (문서에서 글자로 확인하지 못함)
  - 출처: [Horowitz, Sahni, Mehta, Fundamentals of Data Structures in C++ 2판 - 5장 연습문제 3 해설](https://www.cise.ufl.edu/~sahni/fdsc2ed/exerciseSolutions/2edfds1_8_8/chp5/p264e3.html)
- **112행 조건 빠짐**: 에는 부모보다 **작은 값**이, **오른쪽 서브 트리**에는 부모보다 **큰 값**이 위치
  - 비교 기준을 '부모'가 아니라 '그 노드'로 바꾸고, 바로 아래 자식만이 아니라 서브 트리의 모든 노드에 적용된다고 적는다.
  - 원문: "All nodes stored in the left subtree of a node whose key value is K have key values less than K."
  - 출처: [Shaffer, Data Structures and Algorithm Analysis, Edition 3.2 (Java) - 5장 Binary Trees](https://people.cs.vt.edu/~shaffer/Book/JAVA3e20130328.pdf)
- **121행 과장**: 약 log n   | **O(log n)**
  - O(log n) 평균은 무작위 순서로 삽입만 한 트리의 값이며, 늘 후속자로 대체하는 삭제를 많이 섞으면 무작위성이 깨져 연산당 약 √n까지 나빠질 수 있다고 덧붙인다.
  - 원문: "Surprising consequence. Trees not random (!) ⇒ sqrt (N) per op."
  - 출처: [Sedgewick & Wayne, Algorithms 4th ed. - 3.2 Binary Search Trees 슬라이드](https://www.cs.princeton.edu/courses/archive/spr18/cos226/lectures/32BinarySearchTrees.pdf)
- **121행 과장**: **균형** (무작위 순서로 넣은 평균)
  - 무작위 삽입 트리는 균형 트리와 같지 않고 평균 높이도 log₂n의 약 3배이므로, 높이 칸을 '약 log n' 대신 'O(log n)'으로 쓰고 균형과 무작위 평균을 구분한다.
  - 원문: "If N distinct keys are inserted in random order, expected height of tree is ~ 4.311 ln N."
  - 출처: [Sedgewick & Wayne, Algorithms 4th ed. - 3.2 Binary Search Trees 슬라이드](https://www.cs.princeton.edu/courses/archive/spr18/cos226/lectures/32BinarySearchTrees.pdf)

## 빠진 개념

- **BST인지 검사하는 방법: 부모와 자식만 비교하면 틀리고, 조상에서 내려온 범위(또는 중위 순회의 오름차순)로 확인해야 한다**: 규칙이 서브 트리 전체에 걸린다는 점을 이해했는지 가르는 바로 다음 질문이다. 지금 §6의 '부모보다'라는 표현은 직접 자식만 비교하면 된다는 오해를 부른다.
  - 원문: "All nodes stored in the left subtree of a node whose key value is K have key values less than K."
  - 출처: [Shaffer, Data Structures and Algorithm Analysis, Edition 3.2 (Java) - 5장 Binary Trees](https://people.cs.vt.edu/~shaffer/Book/JAVA3e20130328.pdf)
- **중복 값을 허용할 때의 후계자 선택: 같은 값을 오른쪽에 두는 규칙이면 오른쪽 서브 트리의 최솟값을 써야 한다**: §6은 중복 규칙을 정해야 삭제가 일관된다고 하고 §9는 값이 모두 다른 경우만 설명해, 왜 삭제에 영향이 있는지 답이 없다. 왼쪽 최댓값이 여러 개면 대체한 뒤 같은 값이 왼쪽에 남는다.
  - 원문: "When duplicate node values do not appear in the tree, it makes no difference whether the replacement is the greatest value from the left subtree or the least value from the right subtree."
  - 출처: [Shaffer, Data Structures and Algorithm Analysis, Edition 3.2 (Java) - 5장 Binary Trees](https://people.cs.vt.edu/~shaffer/Book/JAVA3e20130328.pdf)

## 근거를 찾지 못한 곳

- 22행: 개의 노드를 갖고 있다면, 간선은 **n-1**개
- 104행: 루트 위치를 중위에서 매번 선형 탐색하면 편향 트리에서 **O(n²)** 이다
- 197행: 이후 k개를 꺼내는 데 **O(k)**이므로 전체 **O(h + k)** 이다
- 199행: 이렇게 크기 정보를 덧붙인 트리를 순서 통계 트리라 하며

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] 일반적으로 유일하지 않다. 방향이 모호한 것은 자식이 1개인 노드뿐이며, 모든 내부 노드의 자식이 2개인 정 이진 트리는 유일하게 복원된다 (F32, F37) (https://www.cise.ufl.edu/~sahni/fdsc2ed/exerciseSolutions/2edfds1_8_8/chp5/p264e3.html)
  - 원문: ""If a non-terminal node has one child, it is impossible to determine if this child is a left or right child." / 유일 조건: "all non-terminal nodes in the original tree have two children"" (문서에서 글자로 확인하지 못함)
- [supported] 각 노드의 왼쪽 서브 트리의 모든 값은 그 노드보다 작고, 오른쪽 서브 트리의 모든 값은 크다 (F43) (https://people.cs.vt.edu/~shaffer/Book/JAVA3e20130328.pdf (처방 인용, 이번에 PDF를 읽지 못함))
  - 원문: ""are all nodes in A's left subtree less than the value of A, and are all nodes in A's right subtree greater than the value of A? (This happens to be the definition for a binary search tree...)" (Shaffer PDF p172)"
- [supported] 균형 트리와 무작위 삽입 트리를 나누고 높이를 O(log n)으로 적음. 무작위 삽입 트리의 평균 높이는 log₂n의 약 3배(n이 클 때, 4.311 ln n 환산). 후속자 대체 삭제를 삽입과 많이 섞으면 연산당 약 √n까지 나빠질 수 있음 (F48) (https://www.cs.princeton.edu/courses/archive/spr18/cos226/lectures/32BinarySearchTrees.pdf (PDF는 읽지 못했고, 검색 결과에 인용된 같은 문구로 확인))
  - 원문: ""If N distinct keys are inserted in random order, expected height of tree is ~ 4.311 ln N." (p14) / "Trees not random (!) ⇒ sqrt (N) per op." (p36)"
- [supported] 번역뿐 아니라 영어 full·complete의 뜻도 교재마다 다를 수 있으므로 조건을 말하는 것이 기준 (https://people.cs.vt.edu/~shaffer/Book/JAVA3e20130328.pdf (처방 인용, 이번에 PDF를 읽지 못함))
  - 원문: ""While these definitions for full and complete binary tree are the ones most commonly used, they are not universal." (Shaffer PDF p165 각주 1)"
- [supported] n ≥ 1 조건을 붙임. 공집합도 이진 트리로 정의하기 때문 (노트 §1의 정의와의 일관성)
  - 원문: ""This set either is empty or consists of a node called the root together with two binary trees" (Shaffer PDF p164) / "Every node except the root node has one parent, for a total of n−1 nodes with parents." (p168)" (문서에서 글자로 확인하지 못함)
- [supported] BST 검사는 부모·자식 비교로는 부족하며 조상에서 내려온 범위나 중위 순회의 오름차순으로 확인한다. 반례: 루트 5, 왼쪽 자식 3, 3의 오른쪽 자식 7 (https://people.cs.vt.edu/~shaffer/Book/JAVA3e20130328.pdf (처방 인용, 이번에 읽지 못함. 반례는 BST 정의에서 직접 따짐))
  - 원문: ""it is not enough to verify that A's left child has a value less than that of A, and that A's right child has a greater value." / "relevant range information must be passed down the tree." (Shaffer PDF p172)"
- [supported] 같은 값을 오른쪽에 두는 규칙이면 삭제할 때 중위 후속자를 써야 한다 (https://people.cs.vt.edu/~shaffer/Book/JAVA3e20130328.pdf (처방 인용, 읽지 못함), https://cse.tkk.fi/en/research/TRAKLA2/exercises/BST_Delete_DuplicatesRight.html (검색 결과 설명으로 확인))
  - 원문: ""If multiple nodes in the left subtree have value G, selecting G as the replacement value for the root of the subtree will result in a tree with equal values to the left of the node now containing G." (Shaffer PDF p188)"
- [supported] 무작위 삽입 BST의 평균 높이는 log₂n의 약 3배, 삭제를 섞으면 연산당 약 √n (https://www.cs.princeton.edu/courses/archive/spr18/cos226/lectures/32BinarySearchTrees.pdf (검색 결과 인용 문구로 확인))
  - 원문: ""expected height of tree is ~ 4.311 ln N" (p14) / "Trees not random (!) ⇒ sqrt (N) per op." (p36)"
