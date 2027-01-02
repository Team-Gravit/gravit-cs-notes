# 출처 기록: data-structure/unit04

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `77e9a1acbf64`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 48 · 조건 빠짐 5 · 과장 2 · 근거 못 찾음 3 · 빠진 개념 4 · 그림 오류 1 · 흐름 4 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 표준 | [DOM Standard, 1.1 Trees](https://dom.spec.whatwg.org/#trees) (Living Standard) | 11행, 26행 |
| 공식 | [NIST DADS: tree](https://xlinux.nist.gov/dads/HTML/tree.html) (2017-12-15) | 직접 근거 아님 |
| 공식 | [NIST DADS: height](https://xlinux.nist.gov/dads/HTML/height.html) | 35행 |
| 공식 | [NIST DADS: free tree](https://xlinux.nist.gov/dads/HTML/freetree.html) | 66행 |
| 공식 | [NIST DADS: preorder traversal](https://xlinux.nist.gov/dads/HTML/preorderTraversal.html) | 92행 |
| 공식 | [NIST DADS: postorder traversal](https://xlinux.nist.gov/dads/HTML/postorderTraversal.html) | 93행 |
| 교재 | [Data Structures and Algorithm Analysis, Edition 3.2 (Java) — Clifford A. Shaffer](https://people.cs.vt.edu/~shaffer/Book/JAVA3e20130328.pdf) (2013-03-28) | 3행, 11행, 23행, 24행, 25행, 27행, 29행, 30행, 31행, 32행, 49행, 51행, 67행, 69행, 75행, 81행, 82행, 83행, 86행, 92행, 93행, 94행, 97행, 105행, 114행, 141행 |
| 교재 | [Open Data Structures (pseudocode edition) — Pat Morin](https://opendatastructures.org/ods-python.pdf) (현재 배포판) | 11행, 13행, 28행, 33행, 35행, 37행, 84행, 95행, 119행, 125행, 130행, 137행, 139행 |
| 교재 | [Algorithms, Chapter 5 Basic Graph Algorithms — Jeff Erickson](https://jeffe.cs.illinois.edu/teaching/algorithms/book/05-graphs.pdf) (현재 배포판) | 43행, 47행, 48행, 53행, 55행, 61행, 67행 |
| 교재 | [Algorithms, 4th Edition: Undirected Graphs](https://algs4.cs.princeton.edu/41graph/) | 직접 근거 아님 (열지 못함) |

## 고칠 곳

- **11행 과장**: 이 관계를 담으려면 항목마다 부모 번호를 따로 들고 다녀야 하고
  - '부모 번호를 들고 다녀야 한다'를 '예를 들어 부모 번호를 함께 저장하는 방법이 있는데, 그러면 하위 항목을 찾을 때 전체를 훑어야 한다'처럼 한 가지 방법으로 낮춘다(완전 이진 트리는 인덱스 계산만으로 배열에 담긴다).
  - 원문: "Eytzinger’s method allows us to represent a complete binary tree as an array by laying out the nodes of the tree in breadth-first order"
  - 출처: [Open Data Structures (pseudocode edition) — Pat Morin](https://opendatastructures.org/ods-python.pdf)
- **33행 조건 빠짐**: 그 노드에서 가장 먼 리프까지의 간선 수
  - '그 노드에서 아래로 내려가 닿는 가장 먼 리프까지의 간선 수'로 적어 자기 하위의 리프만 대상임을 밝힌다(그렇지 않으면 D에서 F까지 4로 읽을 수 있다).
  - 원문: "The height of a node, u, is the length of the longest path from u to one of its descendants."
  - 출처: [Open Data Structures (pseudocode edition) — Pat Morin](https://opendatastructures.org/ods-python.pdf)
- **48행 조건 빠짐**: 한 노드에서 출발해 같은 노드로 돌아올 수 없다
  - '지나온 간선을 다시 쓰지 않고는 출발한 노드로 돌아올 수 없다'로 조건을 붙인다(A-B-A처럼 같은 간선을 되짚으면 트리에서도 돌아온다).
  - 원문: "a cycle is a closed walk that enters and leaves each vertex at most once"
  - 출처: [Algorithms, Chapter 5 Basic Graph Algorithms — Jeff Erickson](https://jeffe.cs.illinois.edu/teaching/algorithms/book/05-graphs.pdf)
- **53행 조건 빠짐**: **두 노드 사이의 경로가 하나뿐**인 것도 사이클이 없어서다
  - 경로가 적어도 하나 있는 것은 연결되어 있기 때문이고, 둘 이상이 아닌 것은 사이클이 없기 때문이라고 두 이유를 나눠 적는다.
  - 원문: "A tree is a graph that contains a unique path between each pair of vertices."
  - 출처: [Algorithms, Chapter 5 Basic Graph Algorithms — Jeff Erickson](https://jeffe.cs.illinois.edu/teaching/algorithms/book/05-graphs.pdf)
- **66행 조건 빠짐**: 루트 노드 1개를 정해 둠
  - 3절의 '연결 + 사이클 없음' 정의에는 루트가 없고, 거기서 루트 하나를 고른 것이 이 노트가 다루는 루트 있는 트리(rooted tree)라고 한 문장으로 구분한다.
  - 원문: "This differs from the usual notion of a tree in that it does not have a root."
  - 출처: [NIST DADS: free tree](https://xlinux.nist.gov/dads/HTML/freetree.html)
- **69행 과장**: 중위 순회는 왼쪽/오른쪽 구분이 있는 이진 트리에서만 정의된다
  - '일반 트리는 자식 수가 정해져 있지 않아 부모를 어느 자식 사이에 둘지 자연스럽게 정할 수 없으므로, 중위 순회는 보통 이진 트리에서 쓴다'로 낮추고 5절의 '이진 트리 전용'도 맞춘다.
  - 원문: "An arbitrary definition — such as visit the leftmost subtree in inorder, then the root, then visit the remaining sub- trees in inorder — can be invented. However, inorder traversals are generally not useful with general trees."
  - 출처: [Data Structures and Algorithm Analysis, Edition 3.2 (Java) — Clifford A. Shaffer](https://people.cs.vt.edu/~shaffer/Book/JAVA3e20130328.pdf)
- **125행 조건 빠짐**: 이 점화식 하나로 빈 트리와 단일 노드 같은 경계도 처리된다
  - 점화식만으로는 빈 트리가 처리되지 않으므로 '빈 트리를 -1로 정한 종료 조건과 이 점화식을 함께 쓰면'으로 고친다.
  - 원문: "if u = nilthen return 0 return 1 + max(height(u.left),height(u.right))"
  - 출처: [Open Data Structures (pseudocode edition) — Pat Morin](https://opendatastructures.org/ods-python.pdf)
- **그림 data-structure/unit04/tree-terms.png**: 그림의 수치는 맞지만 높이를 세는 방향이 본문과 반대로 적혀 있다. 그림 설명을 '높이는 가장 먼 리프에서 그 노드까지 올라오며 센다'로 바꾸거나, 본문을 '높이는 그 노드에서 가장 먼 리프까지 내려가며 센다'로 바꿔 하나로 통일해야 한다.

## 빠진 개념

- **서브트리와 조상·자손**: 재귀 순회와 높이 계산은 '왼쪽 서브트리 전체를 처리한 뒤 다음으로 간다'는 개념 위에 서 있는데 용어가 없다. 지금 표의 '부모 → 왼쪽 → 오른쪽'은 자식 노드 하나만 방문하는 것으로 읽힐 수 있다.
  - 원문: "The subtree of a node, u, is the binary tree that is rooted at u and contains all of u’s descendants."
  - 출처: [Open Data Structures (pseudocode edition) — Pat Morin](https://opendatastructures.org/ods-python.pdf)
- **레벨 순회의 큐 동작 순서**: 레벨 순회에 큐를 쓴다고만 하고, 꺼낸 노드의 자식을 뒤에 넣으면 왜 레벨 순서가 되는지가 없다. 나머지 세 순회는 코드나 코드 힌트가 있다.
  - 원문: "At each step, we extract the next node, u, from q, process u and add u.left and u.right (if they are non-nil) to q:"
  - 출처: [Open Data Structures (pseudocode edition) — Pat Morin](https://opendatastructures.org/ods-python.pdf)
- **자식 수가 정해지지 않은 일반 트리의 표현**: 일반 트리는 자식 수에 제한이 없다고 설명하지만 코드는 left/right만 있는 이진 노드뿐이다. 일반 트리의 노드를 어떻게 저장하는지가 바로 이어지는 질문이다.
  - 원문: "Another approach that is more flexible, but which requires more space, is to store a linked list of child pointers with each node"
  - 출처: [Data Structures and Algorithm Analysis, Edition 3.2 (Java) — Clifford A. Shaffer](https://people.cs.vt.edu/~shaffer/Book/JAVA3e20130328.pdf)
- **재귀 깊이와 트리 높이, 콜 스택 한계**: 재귀 순회와 높이의 시간만 있고 공간과 한계가 없다. 재귀 깊이는 트리 높이에 비례하므로 한쪽으로 길게 늘어진 트리에서는 스택이 넘칠 수 있다. 높이를 배우는 이유와도 이어진다.
  - 원문: "If the height of the tree is very large, then this recursion could very well use more stack space than is available, causing a crash."
  - 출처: [Open Data Structures (pseudocode edition) — Pat Morin](https://opendatastructures.org/ods-python.pdf)

## 근거를 찾지 못한 곳

- 35행: 빈 트리는 -1로 둔다
- 92행: 부모 노드를 먼저 만들어야 그 아래에 자식을 붙일 수 있다
- 93행: 수식 트리의 후위 순회 결과는 후위 표기법(연산자가 피연산자 뒤)이다

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] 지나온 간선을 다시 쓰지 않고는 출발한 노드로 돌아올 수 없다 (https://jeffe.cs.illinois.edu/teaching/algorithms/book/05-graphs.pdf (감사관 제시, 직접 읽지 못함))
  - 원문: "a cycle is a closed walk that enters and leaves each vertex at most once. An undirected graph is acyclic if no subgraph is a cycle"
- [supported] '연결 + 사이클 없음' 정의에는 루트가 없고, 루트를 고른 루트 있는 트리를 이 노트가 다룬다 (https://xlinux.nist.gov/dads/HTML/freetree.html (감사관 제시, 직접 열지 않음))
  - 원문: "A connected, acyclic, undirected graph. / This differs from the usual notion of a tree in that it does not have a root."
- [overstated] 부모 번호를 함께 저장하는 것은 한 가지 방법이며, 그러면 하위 항목을 찾을 때 전체를 훑어야 한다 (https://opendatastructures.org/ods-python.pdf (감사관 제시, PDF는 읽지 못함))
  - 원문: "it is inadequate for such important operations as finding the leftmost child or the right sibling for a node" (문서에서 글자로 확인하지 못함)
- [supported] 그 노드에서 아래로 가장 먼 리프까지의 간선 수 (https://opendatastructures.org/ods-python/6_Binary_Trees.html)
  - 원문: "The height of a node, u, is the length of the longest path from u to one of its descendants." (문서에서 글자로 확인하지 못함)
- [supported] 연결되어 있어 적어도 하나 있고, 사이클이 없어 둘 이상일 수 없다 (https://jeffe.cs.illinois.edu/teaching/algorithms/book/05-graphs.pdf (감사관 제시, 직접 읽지 못함))
  - 원문: "A tree is a graph that contains a unique path between each pair of vertices."
- [supported] 일반 트리는 부모를 어느 자식 사이에 둘지 자연스럽게 정할 수 없어 중위는 보통 이진 트리에서 쓴다 (https://people.cs.vt.edu/~shaffer/Book/JAVA3e20130328.pdf (감사관 제시, 직접 읽지 못함))
  - 원문: "Inorder traversal does not have a natural definition for the general tree, because there is no particular number of children for an internal node." (문서에서 글자로 확인하지 못함)
- [supported] 빈 트리를 -1로 정한 종료 조건과 점화식을 함께 쓰면 경계가 처리된다 (https://opendatastructures.org/ods-python.pdf (감사관 제시, PDF는 읽지 못함))
  - 원문: "the height of an empty tree is -1" (문서에서 글자로 확인하지 못함)
- [supported] 조상은 루트까지 올라가는 경로의 노드, 자손은 그 반대이며, 서브트리는 한 노드와 그 자손 전체로 된 트리다 (https://opendatastructures.org/ods-python/6_Binary_Trees.html)
  - 원문: "If a node, w, is on the path from u to r, then w is called an ancestor of u and u a descendant of w. The subtree of a node, u, is the binary tree that is rooted at u and contains all of u's descendants." (문서에서 글자로 확인하지 못함)
- [supported] 레벨 순회는 큐에 루트를 넣고, 꺼낸 노드를 방문한 뒤 자식을 뒤에 넣는다 (https://opendatastructures.org/ods-python/6_1_BinaryTree_Basic_Binary.html)
  - 원문: "Breadth-first traversal is implemented using a queue, q, that initially contains only the root, r. At each step, we extract the next node, u, from q, process u and add u.left and u.right (if they are non-nil) to q" (문서에서 글자로 확인하지 못함)
- [supported] 재귀 깊이는 트리 높이에 비례하므로 한쪽으로 긴 트리에서는 콜 스택이 넘칠 수 있다 (https://opendatastructures.org/ods-python/6_1_BinaryTree_Basic_Binary.html)
  - 원문: "The maximum depth of the recursion is given by the maximum depth of a node in the binary tree, i.e., the tree's height. If the height of the tree is very large, then this recursion could very well use more stack space than is available, causing a crash."
- [supported] 일반 트리는 노드마다 자식 목록을 두어 표현할 수 있다 (https://people.cs.vt.edu/~shaffer/Book/JAVA3e20130328.pdf (목차의 '6.3.1 List of Children'만 확인, 본문은 읽지 못함))
  - 원문: "It simply stores with each internal node a linked list of its children."
