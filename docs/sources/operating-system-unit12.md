# 출처 기록: operating-system/unit12

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `0a2726de56b3`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 56 · 틀림 2 · 조건 빠짐 2 · 과장 1 · 근거 못 찾음 3 · 빠진 개념 3 · 그림 오류 1 · 흐름 3 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 공식 | [fork(2) - Linux manual page](https://man7.org/linux/man-pages/man2/fork.2.html) (man-pages 6.20) | 183행 |
| 공식 | [Linux kernel source mm/memory.c](https://raw.githubusercontent.com/torvalds/linux/master/mm/memory.c) (master (2027-01-02 열람)) | 9행, 176행, 177행, 178행, 위치 못 찾음·그림 |
| 공식 | [HugeTLB Pages - The Linux Kernel documentation](https://docs.kernel.org/admin-guide/mm/hugetlbpage.html) (latest) | 195행 |
| 교재 | [OSTEP Ch.22 Beyond Physical Memory: Policies](https://pages.cs.wisc.edu/~remzi/OSTEP/vm-beyondphys-policy.pdf) (1.10 (2008-25)) | 13행, 14행, 15행, 16행, 17행, 25행, 35행, 49행, 50행, 52행, 54행, 62행, 66행, 67행, 69행, 73행, 75행, 83행, 84행, 135행 |
| 교재 | [OSTEP Ch.20 Paging: Smaller Tables](https://pages.cs.wisc.edu/~remzi/OSTEP/vm-smalltables.pdf) (1.10 (2008-23)) | 147행, 151행, 155행, 159행, 164행, 168행, 191행, 192행, 195행 |
| 교재 | [OSTEP Ch.21 Beyond Physical Memory: Mechanisms](https://pages.cs.wisc.edu/~remzi/OSTEP/vm-beyondphys.pdf) (2008-23) | 직접 근거 아님 |
| 교재 | [Operating System Concepts 10e Practice Exercises Ch.10 Virtual Memory (해답)](https://codex.cs.yale.edu/avi/os-book/OS10/practice-exercises/PDF-practice-solu-dir/10.pdf) (10판) | 56행, 123행 |
| 교재 | [Study Guide to Accompany Operating System Concepts](https://www.os-book.com/OS10/study-guide/Study-Guide.pdf) (os-book.com OS10 게시본) | 86행, 97행, 100행, 110행, 111행, 112행, 179행 |
| 교재 | [Operating System Concepts 슬라이드 Ch.9 Virtual Memory](https://newport.eecs.uci.edu/~doemer/eee_uci_edu/09w/18410/Lecture8_ch09.pdf) (8판 (2009)) | 96행, 98행, 118행, 124행, 133행, 134행, 137행, 193행 |
| 교재 | [Operating System Concepts 10e Slides Ch.10](https://www.os-book.com/OS10/slide-dir/PPTX-dir/ch10.pptx) (10판) | 직접 근거 아님 (열지 못함) |

## 고칠 곳

- **9행 조건 빠짐**: 폴트는 디스크 I/O를 부르는 비싼 사건이므로
  - 6절의 COW 폴트는 메모리 복사로 처리되어 디스크 I/O가 없으므로 '디스크에서 페이지를 읽어야 하는 폴트는'처럼 범위를 좁힌다.
  - 원문: "Allocate a page, copy the content of the old page to the new one."
  - 출처: [Linux kernel source mm/memory.c](https://raw.githubusercontent.com/torvalds/linux/master/mm/memory.c)
- **52행 틀림**: 1은 바로 직전에 참조된 페이지라 곧바로 다시 폴트가 난다
  - 5 바로 앞에 참조된 페이지는 2이고 1은 그 앞이므로 '1은 두 번 전에 참조됐고 바로 다음에 또 참조되므로 곧바로 폴트가 난다'로 고친다.
  - 원문: "reference stream: 1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5."
  - 출처: [OSTEP Ch.22 Beyond Physical Memory: Policies](https://pages.cs.wisc.edu/~remzi/OSTEP/vm-beyondphys-policy.pdf)
- **111행 과장**: 다른 프로세스의 영향이 없어 **성능이 일정**하다
  - 자료는 '더 일정하다'까지만 말하므로 '다른 프로세스에게 프레임을 뺏기지 않아 성능이 더 일정하다'로 낮춘다.
  - 원문: "More consistent performance"
  - 출처: [Study Guide to Accompany Operating System Concepts](https://www.os-book.com/OS10/study-guide/Study-Guide.pdf)
- **176행 조건 빠짐**: 둘 다 **보호 비트를 읽기 전용**으로 바꾼다
  - 쓰기 가능한 사적(private) 페이지에만 해당하고 공유 메모리로 매핑한 페이지는 COW 없이 계속 함께 쓴다는 조건을 짧게 붙인다.
  - 원문: "We should not cow pages in a shared writeable mapping."
  - 출처: [Linux kernel source mm/memory.c](https://raw.githubusercontent.com/torvalds/linux/master/mm/memory.c)
- **위치 못 찾음·그림 틀림**: ③ 복사 후 — 각자 쓰기 가능
  - 복사 직후 쓰기 가능이 되는 것은 쓴 쪽(자식) PTE뿐이므로 부모 PTE는 '읽기 전용'으로 두고, 부모가 나중에 쓸 때 폴트가 나면 혼자 남은 참조라 복사 없이 쓰기 가능으로 바뀐다고 고친다.
  - 원문: "or due to us being the last reference standing to the page."
  - 출처: [Linux kernel source mm/memory.c](https://raw.githubusercontent.com/torvalds/linux/master/mm/memory.c)
- **그림 operating-system/unit12/cow-states.png**: ③의 부모 PTE를 '읽기 전용'으로, 제목 '각자 쓰기 가능'을 '쓴 쪽만 쓰기 가능'으로 바꿔야 한다. 부모는 나중에 직접 쓸 때 폴트가 나고, 그때 X의 마지막 참조이면 복사 없이 쓰기 가능으로 바뀐다(S8 wp_page_reuse).

## 빠진 개념

- **수정 비트를 희생자 선택에 쓰는 방법(개선된 Clock)**: 노트는 더티 페이지를 내보내는 비용이 더 크다고 설명하지만, 그래서 누구를 먼저 내보내는지가 빠져 있다. 참조 비트와 수정 비트를 함께 보는 순서가 바로 이어지는 질문이다.
  - 원문: "could be changed to scan for pages that are both unused and clean to evict first; failing to find those, then for unused pages that are dirty, and so forth."
  - 출처: [OSTEP Ch.22 Beyond Physical Memory: Policies](https://pages.cs.wisc.edu/~remzi/OSTEP/vm-beyondphys-policy.pdf)
- **실제 교체 시점: 여유 프레임 하한·상한과 페이지 데몬**: 노트는 메모리가 가득 찬 상태에서 폴트가 나야 교체한다고만 설명한다. 실제 OS는 대개 가득 차기 전에 백그라운드에서 미리 비운다.
  - 원문: "when the OS notices that there are fewer than LW pages avail- able, a background thread that is responsible for freeing memory runs. The thread evicts pages until there are HW pages available."
  - 출처: [OSTEP Ch.21 Beyond Physical Memory: Mechanisms](https://pages.cs.wisc.edu/~remzi/OSTEP/vm-beyondphys.pdf)
- **Clock(Second Chance)도 Belady's Anomaly가 생길 수 있음**: 노트는 FIFO와 LRU·OPT만 구분하고 Clock은 LRU 근사라고 설명한다. 그래서 Clock도 LRU처럼 안전하다고 오해하기 쉽다.
  - 원문: "3 Second-chance yes"
  - 출처: [Operating System Concepts 10e Practice Exercises Ch.10 Virtual Memory (해답)](https://codex.cs.yale.edu/avi/os-book/OS10/practice-exercises/PDF-practice-solu-dir/10.pdf)

## 근거를 찾지 못한 곳

- 16행: 횟수는 줄지 않아서, 초반에 몰아 쓴 페이지가 오래 남는다
- 137행: PFF는 폴트율이 이미 오른 뒤에 반응하므로
- 193행: 한 번에 많이 읽어 효율 증가

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] 쓴 쪽만 쓰기 가능하다. 남은 쪽 PTE는 읽기 전용으로 남고, 나중에 쓸 때 프레임을 혼자 쓰고 있으면 복사 없이 쓰기 가능으로 바뀐다. (https://raw.githubusercontent.com/torvalds/linux/master/mm/memory.c (처방이 제시한 원문, 직접 다시 열지는 않음))
  - 원문: "If it's a COW mapping, write protect it both processes. / Private mapping: create an exclusive anonymous page copy if reuse is impossible. / all we need to do here is to mark the page as writable"
- [supported] 디스크에서 페이지를 읽어야 하는 폴트는 디스크 I/O를 부르는 비싼 사건이다 (https://raw.githubusercontent.com/torvalds/linux/master/mm/memory.c (처방 근거))
  - 원문: "the cost of disk access is so high in modern systems that even a tiny miss rate will quickly dominate the overall AMAT of running programs." (문서에서 글자로 확인하지 못함)
- [supported] 1은 두 번 전에 참조됐고 바로 다음에 또 참조되므로 곧바로 폴트가 난다 (https://pages.cs.wisc.edu/~remzi/OSTEP/vm-beyondphys-policy.pdf (처방 근거. 참조열 1 2 3 4 1 2 5 1로도 바로 확인됨))
  - 원문: "The memory-reference stream: 1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5. The replacement policy they were studying was FIFO."
- [supported] 지역 교체는 다른 프로세스에게 프레임을 뺏기지 않아 성능이 더 일정하다 (https://www.os-book.com/OS10/study-guide/Study-Guide.pdf (처방 근거))
  - 원문: "Local replacement: each process selects from only its own set of allocated frames ◦ More consistent performance"
- [supported] 쓰기 가능한 사적(private) 페이지만 둘 다 읽기 전용으로 바꾸고, 공유 메모리로 매핑한 페이지는 COW 없이 함께 쓴다 (https://raw.githubusercontent.com/torvalds/linux/master/mm/memory.c (처방 근거))
  - 원문: "if (vma_is_cow_mapping(src_vma) && writable) { wrprotect_ptes(src_mm, addr, src_pte, nr); pte = pte_wrprotect(pte); } / We should not cow pages in a shared writeable mapping."
- [supported] 여유 프레임이 하한(low watermark) 밑으로 내려가면 백그라운드 페이지 데몬이 상한(high watermark)까지 미리 비운다. (https://pages.cs.wisc.edu/~remzi/OSTEP/vm-beyondphys.pdf (처방 출처. 본문 텍스트는 못 뽑았고, OSTEP 기반 강의 슬라이드의 검색 요약으로 확인: https://www.cs.unc.edu/~porter/courses/comp530/f24/slides/swapping.pdf 등))
  - 원문: "when the OS notices that there are fewer than LW pages available, a background thread that is responsible for freeing memory runs. The thread evicts pages until there are HW pages available."
- [supported] 개선된 Clock은 (참조 0, 수정 0) 페이지를 먼저 내보내고, 없으면 (참조 0, 수정 1)을 고른다. (https://courses.cs.washington.edu/courses/cse451/22au/lectures/notes/eviction.html 및 강의 슬라이드 검색 요약. 처방 출처 https://pages.cs.wisc.edu/~remzi/OSTEP/vm-beyondphys-policy.pdf 의 본문은 직접 읽지 못함)
  - 원문: "The clock algorithm, for example, could be changed to scan for pages that are both unused and clean to evict first; failing to find those, then for unused pages that are dirty, and so forth."
- [supported] Clock도 Belady's Anomaly가 생길 수 있으며, 같은 참조열에서 3프레임 9번, 4프레임 10번이다. (손으로 직접 추적 (적재 시 참조 비트 1, 포인터는 첫 프레임에서 시작). 처방 출처 https://codex.cs.yale.edu/avi/os-book/OS10/practice-exercises/PDF-practice-solu-dir/10.pdf 는 인증서 오류로 열지 못함)
  - 원문: "3 Second-chance yes (표 제목: Suffer from Belady's anomaly)" (문서에서 글자로 확인하지 못함)
