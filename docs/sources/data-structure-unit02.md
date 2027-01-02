# 출처 기록: data-structure/unit02

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `094af9a302f3`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 33 · 조건 빠짐 3 · 과장 4 · 근거 못 찾음 2 · 빠진 개념 3 · 그림 오류 0 · 흐름 3 · 인용 불일치 2

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 공식 | [Linux kernel: Linked Lists in Linux](https://www.kernel.org/doc/html/latest/core-api/list.html) (latest) | 28행, 73행, 86행 |
| 공식 | [Linux lib/list_sort.c](https://raw.githubusercontent.com/torvalds/linux/master/lib/list_sort.c) (master) | 171행 |
| 공식 | [Java SE 21 LinkedList](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/LinkedList.html) (Java SE 21) | 직접 근거 아님 |
| 교재 | [OpenDSA CS3 5.4 Linked Lists](https://opendsa-server.cs.vt.edu/ODSA/Books/CS3/html/ListLinked.html) (현재 게시판) | 13행, 40행, 46행, 56행, 94행 |
| 교재 | [OpenDSA Comparison of List Implementations (원본 rst)](https://opendsa-server.cs.vt.edu/ODSA/RST/en/List/ListAnalysis.rst) (현재 게시판) | 20행, 26행, 65행 |
| 교재 | [OpenDSA Doubly Linked Lists (원본 rst)](https://opendsa-server.cs.vt.edu/ODSA/RST/en/List/ListDouble.rst) (현재 게시판) | 84행 |
| 교재 | [Open Data Structures (Java) 3. Linked Lists](https://opendatastructures.org/ods-java/3_Linked_Lists.html) (Java판) | 3행, 19행, 45행, 68행 |
| 교재 | [Open Data Structures 3.1 SLList](https://opendatastructures.org/ods-java/3_1_SLList_Singly_Linked_Li.html) (Java판) | 3행, 67행, 88행 |
| 교재 | [Open Data Structures 3.2 DLList](https://opendatastructures.org/ods-java/3_2_DLList_Doubly_Linked_Li.html) (Java판) | 57행, 69행, 85행 |
| 교재 | [Open Data Structures 3.4 Discussion and Exercises](https://opendatastructures.org/ods-java/3_4_Discussion_Exercises.html) (Java판) | 146행 |
| 교재 | [Open Data Structures 2.1 ArrayStack](https://opendatastructures.org/ods-java/2_1_ArrayStack_Fast_Stack_O.html) (Java판) | 3행, 13행, 19행, 71행 |
| 교재 | [Princeton COS 226 Lecture 4: Mergesort](https://www.cs.princeton.edu/courses/archive/spring02/cs226/lectures/merge.4up.pdf) (2002 봄) | 122행, 127행, 154행, 166행, 170행, 172행 |
| 교재 | [Princeton COS 226 1.3 Stacks and Queues (Sedgewick·Wayne 교재 슬라이드)](https://www.cs.princeton.edu/courses/archive/spring15/cos226/lectures/13StacksAndQueues.pdf) (2015 봄) | 11행, 27행, 88행 |
| 교재 | [Brent, An Improved Monte Carlo Factorization Algorithm](https://maths-people.anu.edu.au/~brent/pd/rpb051i.pdf) (BIT 20 (1980)) | 145행 |
| 교재 | [Algorithms 4판 1.3 Bags, Queues, and Stacks](https://algs4.cs.princeton.edu/13stacks/) (4판) | 직접 근거 아님 (열지 못함) |
| 교재 | [Open Data Structures 11.1 Comparison-Based Sorting](https://opendatastructures.org/ods-java/11_1_Comparison_Based_Sorti.html) (Java판) | 172행 |

## 고칠 곳

- **20행 과장**: 연속된 빈 공간이 필요 없어 크기 제약이 없다
  - "크기 제약이 없다"를 "메모리가 남아 있는 한 미리 정한 크기 제약이 없다"로 바꾼다.
  - 원문: "There is no limit to the number of elements on a linked list, as long as there is free store memory available." (문서에서 글자로 확인하지 못함)
  - 출처: [OpenDSA Comparison of List Implementations (원본 rst)](https://opendsa-server.cs.vt.edu/ODSA/RST/en/List/ListAnalysis.rst)
- **46행 과장**: 단일 연결리스트에서 노드 **앞**에 넣으려면 앞 노드가 필요하다
  - 포인터만 바꾸는 방식에서는 앞 노드가 필요하다고 한정한다(값을 새 노드로 옮기면 앞 노드 없이도 O(1)로 같은 결과를 낸다).
  - 원문: "curr.setNext(new Link(curr.element(), curr.next()));"
  - 출처: [OpenDSA CS3 5.4 Linked Lists](https://opendsa-server.cs.vt.edu/ODSA/Books/CS3/html/ListLinked.html)
- **56행 과장**: 단일 연결리스트는 삭제할 노드만 알면 앞 노드를 찾으러 head부터 순회해야 한다(O(n))
  - 노드 자체를 떼어 내려면 앞 노드가 필요하다고 한정하고, 다음 노드의 값을 복사한 뒤 다음 노드를 건너뛰면 O(1)이지만 마지막 노드에는 쓸 수 없다는 예외를 한 줄 덧붙인다.
  - 원문: "curr.setElement(curr.next().element()); // Pull forward the next element"
  - 출처: [OpenDSA CS3 5.4 Linked Lists](https://opendsa-server.cs.vt.edu/ODSA/Books/CS3/html/ListLinked.html)
- **86행 조건 빠짐**: | **원형**       | 마지막 노드의 `next`가 head | 끝이 없는 순환 구조                   |
  - 원형은 단일·이중과 나란한 세 번째 종류가 아니라 둘 모두에 적용할 수 있는 연결 방식이며, 이중 원형이면 head의 prev도 마지막 노드를 가리킨다고 적는다.
  - 원문: "The Linux kernel's doubly-linked list is circular in nature."
  - 출처: [Linux kernel: Linked Lists in Linux](https://www.kernel.org/doc/html/latest/core-api/list.html)
- **94행 과장**: 첫 노드도 "앞 노드가 있는 노드"가 되어 경계 처리가 사라진다
  - 사라지는 것은 맨 앞과 빈 리스트의 경계 처리이고, 끝을 확인하는 조건(예: `while prev.next`)은 그대로 남는다고 한정한다.
  - 원문: "We get rid of the remaining special cases related to being at the end of the list by adding a "trailer" node that also never stores a value."
  - 출처: [OpenDSA CS3 5.4 Linked Lists](https://opendsa-server.cs.vt.edu/ODSA/Books/CS3/html/ListLinked.html)
- **127행 조건 빠짐**: 어느 쪽이든 정하고 쓰면 된다
  - 중간 뒤에서 끊어 반으로 나눌 때는 앞쪽 중간을 써야 한다고 적는다. 뒤쪽 중간이면 노드 2개에서 뒤가 비어 더 이상 나뉘지 않는다.
  - 원문: "a = c; b = c->next;"
  - 출처: [Princeton COS 226 Lecture 4: Mergesort](https://www.cs.princeton.edu/courses/archive/spring02/cs226/lectures/merge.4up.pdf)
- **172행 조건 빠짐**: 반으로 나눌 때 7-2의 중간 노드 찾기를 쓰면 된다
  - 7-2의 `middle` 코드는 뒤쪽 중간을 돌려주므로, 앞쪽 중간 조건으로 찾은 뒤 그 노드의 next를 끊어 두 리스트로 나눈다고 적는다.
  - 원문: "b = c->next; c->next = NULL;"
  - 출처: [Princeton COS 226 Lecture 4: Mergesort](https://www.cs.princeton.edu/courses/archive/spring02/cs226/lectures/merge.4up.pdf)

## 빠진 개념

- **연결리스트 뒤집기(reverse)**: 포인터를 바꾸는 순서가 중요하다는 3절의 원리를 그대로 쓰는 대표 연산인데 빠져 있다. 다음 노드를 먼저 저장하지 않으면 뒤를 잃는다는 점이 이어진다.
  - 원문: "Design and implement an SLList method, reverse() that reverses the order of elements in an SLList." (문서에서 글자로 확인하지 못함)
  - 출처: [Open Data Structures 3.4 Discussion and Exercises](https://opendatastructures.org/ods-java/3_4_Discussion_Exercises.html)
- **이중 연결리스트의 비용(추가 공간, 고칠 포인터 증가)**: 6절이 이중의 장점만 적어 왜 항상 이중을 쓰지 않는지 답이 없다.
  - 원문: "The only disadvantage of the doubly linked list as compared to the singly linked list is the additional space used."
  - 출처: [OpenDSA Doubly Linked Lists (원본 rst)](https://opendsa-server.cs.vt.edu/ODSA/RST/en/List/ListDouble.rst)
- **마지막 노드의 next는 비어 있다(None/NULL)**: 첫 그림에 NULL이 있고 7-3에서 끝(None)을 쓰지만 본문은 리스트의 끝을 어떻게 아는지 설명하지 않는다. 원형과 구분하는 기준이기도 하다.
  - 원문: "Notice that the rightmost node has a diagonal slash through its link box, signifying that there is no link coming out of this box."
  - 출처: [OpenDSA CS3 5.4 Linked Lists](https://opendsa-server.cs.vt.edu/ODSA/Books/CS3/html/ListLinked.html)

## 근거를 찾지 못한 곳

- 146행: fast를 k칸 먼저 보낸 뒤 같이 이동. fast가 끝(`None`)에 닿으면 slow가 끝에서 k번째
- 172행: 힙 정렬과 양 끝에서 좁혀 오는 퀵 정렬은 임의 접근에 맞춘 방식이라 연결리스트에서 불리하다

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] 노드 자체를 떼어 낼 때는 앞 노드가 필요해 O(n)이다. 다음 노드의 값을 복사하고 다음 노드를 건너뛰면 O(1)이지만 마지막 노드에는 쓸 수 없다 (https://opendsa-server.cs.vt.edu/ODSA/Books/CS3/html/ListLinked.html)
  - 원문: "curr.setElement(curr.next().element()); // Pull forward the next element / curr.setNext(curr.next().next()); // Point around unneeded link / "Adding the trailer node also solves our problem with deleting the last node on the list""
- [supported] 어느 쪽이 필요한지는 쓰임에 따라 다르며, 반으로 나눌 때는 앞쪽 중간을 쓴다 (https://www.cs.princeton.edu/courses/archive/spring02/cs226/lectures/merge.4up.pdf (처방이 제시한 출처. 본문은 읽지 못했고 노드 2개인 경우를 직접 따져 확인))
  - 원문: "a = c; b = c->next; while ((b != NULL) && (b->next != NULL)) { c = c->next; b = b->next->next; } b = c->next; c->next = NULL;"
- [supported] 앞쪽 중간 조건으로 찾은 뒤 next를 끊는다. 7-2의 middle은 뒤쪽 중간을 돌려준다 (https://www.cs.princeton.edu/courses/archive/spring02/cs226/lectures/merge.4up.pdf (처방이 제시한 출처. 본문은 읽지 못했고 직접 따져 확인))
  - 원문: "b = c->next; c->next = NULL; return merge(mergesort(a), mergesort(b));"
- [supported] 메모리가 남아 있는 한 미리 정한 크기 제약이 없다 (https://opendsa-server.cs.vt.edu/ODSA/RST/en/List/ListAnalysis.rst)
  - 원문: "There is no limit to the number of elements on a linked list, as long as there is free store memory available." (문서에서 글자로 확인하지 못함)
- [supported] 포인터만 바꾸는 방식에서는 앞 노드가 필요하다. 값을 새 노드로 옮기면 앞 노드 없이 O(1)에 같은 결과를 낸다 (https://opendsa-server.cs.vt.edu/ODSA/Books/CS3/html/ListLinked.html)
  - 원문: "curr.setNext(new Link(curr.element(), curr.next())); curr.setElement(it);"
- [overstated] 원형은 단일·이중 모두에 적용하는 연결 방식이다. 이중 원형이면 head의 prev도 마지막 노드를 가리킨다 (https://www.kernel.org/doc/html/latest/core-api/list.html)
  - 원문: "The Linux kernel's doubly-linked list is circular in nature. / This means that to get from the head node to the tail, we can just travel one edge backwards."
- [supported] 맨 앞과 빈 리스트의 경계 처리가 사라지고, 끝을 확인하는 조건은 남는다 (https://opendsa-server.cs.vt.edu/ODSA/Books/CS3/html/ListLinked.html)
  - 원문: "The header node saves coding effort because we no longer need to consider special cases for empty lists / We get rid of the remaining special cases related to being at the end of the list by adding a "trailer" node"
- [supported] 마지막 노드의 next는 비어 있다(None/NULL) (https://opendsa-server.cs.vt.edu/ODSA/Books/CS3/html/ListLinked.html)
  - 원문: "For the last node ... in the sequence, ... (이어지는 식: w.next = null)" (문서에서 글자로 확인하지 못함)
- [supported] 이중 연결 리스트는 포인터 공간이 더 들고 고칠 포인터가 늘어난다 (https://opendsa-server.cs.vt.edu/ODSA/RST/en/List/ListDouble.rst (추가 공간은 문서에서 확인, 고칠 포인터 증가는 구조에서 따라 나오는 설명))
  - 원문: "The only disadvantage of the doubly linked list as compared to the singly linked list is the additional space used. / since there is an extra pointer in each node to deal with"
- [supported] 단일 연결 리스트 뒤집기: 다음 노드를 먼저 저장하며 한 번 순회, 시간 O(n), 추가 공간 O(1) (https://opendatastructures.org/ods-java/3_4_Discussion_Exercises.html (Exercise 3.4가 reverse() 구현을 과제로 제시함을 확인. 코드와 복잡도는 직접 작성))
  - 원문: "This method should run in O(n) time, should not use recursion, should not use any secondary data structures, and should not create any new nodes." (문서에서 글자로 확인하지 못함)
- [supported] 원형 리스트 순회는 시작 노드로 돌아오면 멈춘다. 사이클에 두 포인터가 들어가면 간격이 1칸씩 줄어 만나고, 사이클이 없으면 fast가 None에 닿는다 (외부 문서를 확인하지 않음. 알고리즘의 동작에서 직접 따라 나오는 설명)
  - 원문: "If we start from the head, we should stop looping once we reach the head again / inside the loop, every step shrinks the gap from `fast` to `slow` by exactly 1. / If `fast` reaches `null`, there is no cycle." (문서에서 글자로 확인하지 못함)
