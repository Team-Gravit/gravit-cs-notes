# 출처 기록: operating-system/unit11

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `8d23aea5ae05`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 58 · 조건 빠짐 2 · 과장 2 · 근거 못 찾음 2 · 빠진 개념 3 · 그림 오류 1 · 흐름 4 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 공식 | [Linux kernel: Memory management concepts overview](https://docs.kernel.org/admin-guide/mm/concepts.html) (latest) | 122행 |
| 공식 | [Linux kernel: Page Tables](https://docs.kernel.org/mm/page_tables.html) (latest) | 73행, 135행 |
| 공식 | [Linux kernel: Page Table Isolation (PTI)](https://docs.kernel.org/arch/x86/pti.html) (latest) | 107행 |
| 공식 | [Linux kernel: HugeTLB Pages](https://docs.kernel.org/admin-guide/mm/hugetlbpage.html) (latest) | 101행 |
| 공식 | [Linux kernel: Transparent Hugepage Support](https://docs.kernel.org/admin-guide/mm/transhuge.html) (latest) | 101행 |
| 공식 | [ps(1)](https://man7.org/linux/man-pages/man1/ps.1.html) (latest) | 126행, 127행 |
| 공식 | [mmap(2)](https://man7.org/linux/man-pages/man2/mmap.2.html) (latest) | 129행 |
| 공식 | [getrusage(2)](https://man7.org/linux/man-pages/man2/getrusage.2.html) (latest) | 145행 |
| 공식 | [fork(2)](https://man7.org/linux/man-pages/man2/fork.2.html) (latest) | 147행 |
| 교재 | [OSTEP Ch.15 Mechanism: Address Translation](https://pages.cs.wisc.edu/~remzi/OSTEP/vm-mechanism.pdf) (1.10 (2008–23)) | 19행, 24행 |
| 교재 | [OSTEP Ch.16 Segmentation](https://pages.cs.wisc.edu/~remzi/OSTEP/vm-segmentation.pdf) (1.10 (2008–25)) | 22행, 24행, 153행, 158행, 159행, 160행, 164행 |
| 교재 | [OSTEP Ch.18 Paging: Introduction](https://pages.cs.wisc.edu/~remzi/OSTEP/vm-paging.pdf) (1.10 (2008–25)) | 10행, 11행, 37행, 43행, 45행, 48행, 59행, 61행, 68행, 69행, 70행, 73행, 75행 |
| 교재 | [OSTEP Ch.19 Paging: Faster Translations (TLBs)](https://pages.cs.wisc.edu/~remzi/OSTEP/vm-tlbs.pdf) (1.10 (2008–23)) | 25행, 81행, 93행, 99행, 107행, 111행, 112행 |
| 교재 | [OSTEP Ch.20 Paging: Smaller Tables](https://pages.cs.wisc.edu/~remzi/OSTEP/vm-smalltables.pdf) (2008–23) | 75행, 81행 |
| 교재 | [OSTEP Ch.21 Beyond Physical Memory: Mechanisms](https://pages.cs.wisc.edu/~remzi/OSTEP/vm-beyondphys.pdf) (1.10 (2008–23)) | 27행, 84행, 139행 |
| 교재 | [OSTEP Ch.22 Beyond Physical Memory: Policies](https://pages.cs.wisc.edu/~remzi/OSTEP/vm-beyondphys-policy.pdf) (1.10 (2008–25)) | 71행, 120행, 141행 |
| 교재 | [Study Guide to Accompany Operating System Concepts 10th Ed](https://www.os-book.com/OS10/study-guide/Study-Guide.pdf) (10th edition) | 3행, 9행, 22행, 36행, 90행, 91행, 93행, 120행, 145행 |

## 고칠 곳

- **22행 과장**: 변환 방식은 메모리 할당 방식에 따라 둘로 나뉜다
  - "둘로 나뉜다" 대신 대표적인 두 방식이라고 쓰고, 세그먼트마다 시작 주소와 크기로 변환하는 세그먼테이션(6절)도 있다고 밝힌다.
  - 원문: "instead of having just one base and bounds pair in our MMU, why not have a base and bounds pair per logical segment of the address space?"
  - 출처: [OSTEP Ch.16 Segmentation](https://pages.cs.wisc.edu/~remzi/OSTEP/vm-segmentation.pdf)
- **81행 조건 빠짐**: **페이지 테이블 읽기 + 실제 데이터 읽기, 메모리를 두 번** 접근한다
  - "1단계 페이지 테이블이라면" 두 번이고, 계층적 페이지 테이블(unit12)에서는 단계 수만큼 더 읽는다는 조건을 붙인다.
  - 원문: "on a TLB miss, two loads from memory will be required to get the right translation information from the page table (one for the page directory, and one for the PTE itself), in contrast to just one load with a linear page table."
  - 출처: [OSTEP Ch.20 Paging: Smaller Tables](https://pages.cs.wisc.edu/~remzi/OSTEP/vm-smalltables.pdf)
- **93행 과장**: 적중률이 높을수록 이상적인 100ns에 가까워진다
  - 이 식은 적중률이 100%여도 TLB 검색 시간이 남으므로, 100ns가 아니라 110ns(검색 10 + 접근 100)에 가까워진다고 고친다.
  - 원문: "Effective Access Time: EAT = (1 + ε) α + (2 + ε)(1 – α)"
  - 출처: [Study Guide to Accompany Operating System Concepts 10th Ed](https://www.os-book.com/OS10/study-guide/Study-Guide.pdf)
- **145행 조건 빠짐**: 폴트가 1,000번에 한 번만 나도 접근 시간이 **약 40배** 늘어난다
  - 이 계산은 디스크를 읽는 폴트(major)에만 해당하고, malloc 영역의 첫 접근처럼 I/O 없이 처리되는 폴트(minor)는 훨씬 싸다는 조건을 붙인다.
  - 원문: "The number of page faults serviced without any I/O activity;"
  - 출처: [getrusage(2)](https://man7.org/linux/man-pages/man2/getrusage.2.html)
- **그림 operating-system/unit11/page-fault-flow.png**: ③이 "디스크에서 읽어"로만 되어 있고 아래 글도 "느린 구간은 ③ 디스크 읽기 하나다"라서, 처음 접근하는 페이지는 디스크를 읽지 않는다는 본문(PTE 설명의 ①, malloc)과 어긋난다. ③에 "디스크에 있으면 읽고, 처음 접근이면 0으로 채운다"를 넣거나 그림이 디스크에 있는 페이지의 경우라고 밝힌다. ②에서 불법 주소일 때 SIGSEGV로 끝나는 갈래도 표시되어 있지 않다.

## 빠진 개념

- **Minor 폴트와 Major 폴트**: 노트는 처음 접근하는 페이지도 폴트로 적재된다고 하면서 폴트 비용은 디스크 읽기로만 계산한다. 모든 폴트가 디스크를 읽는지라는 질문이 바로 이어지는데 답이 없다.
  - 원문: "The number of page faults serviced that required I/O activity."
  - 출처: [getrusage(2)](https://man7.org/linux/man-pages/man2/getrusage.2.html)
- **폴트 처리 중 프로세스는 대기 상태가 되고 다른 프로세스가 실행된다**: 디스크 읽기가 수 ms 걸린다고 설명했으니 그동안 CPU가 무엇을 하는지가 바로 이어지는 질문이다. 스레싱에서 CPU가 노는 이유를 이해하는 바탕도 된다.
  - 원문: "Note that while the I/O is in flight, the process will be in the blocked state. Thus, the OS will be free to run other ready processes while the page fault is being serviced."
  - 출처: [OSTEP Ch.21 Beyond Physical Memory: Mechanisms](https://pages.cs.wisc.edu/~remzi/OSTEP/vm-beyondphys.pdf)
- **페이지 테이블 베이스 레지스터**: 주소 변환 2단계에서 MMU가 페이지 테이블을 찾는다고만 하고 테이블 위치를 어떻게 아는지는 말하지 않는다. CR3는 3-2절에서 설명 없이 처음 나온다.
  - 원문: "locates the page table in memory (using the page table base register)"
  - 출처: [OSTEP Ch.21 Beyond Physical Memory: Mechanisms](https://pages.cs.wisc.edu/~remzi/OSTEP/vm-beyondphys.pdf)

## 근거를 찾지 못한 곳

- 75행: **내부 단편화**가 프로세스당 최대 한 페이지 미만으로 생긴다
- 141행: SSD도 수십~수백 µs라 수백 배 이상 차이가 난다

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] 대표적인 두 방식이라고 쓰고, 6절의 세그먼테이션(세그먼트별 시작 주소·크기)을 함께 밝힘 (https://pages.cs.wisc.edu/~remzi/OSTEP/vm-segmentation.pdf)
  - 원문: "why not have a base and bounds pair per logical segment of the address space? ... each bounds register holds the size of a segment."
- [supported] 디스크를 읽는 폴트(Major)에 한정. I/O 없는 Minor 폴트는 훨씬 싸다 (https://man7.org/linux/man-pages/man2/getrusage.2.html)
  - 원문: "ru_majflt: The number of page faults serviced that required I/O activity. / ru_minflt: The number of page faults serviced without any I/O activity"
- [supported] 1단계 페이지 테이블이라면 두 번, 계층적 페이지 테이블은 단계 수만큼 더 읽는다 (EAT 가정에도 1단계 명시) (https://pages.cs.wisc.edu/~remzi/OSTEP/vm-smalltables.pdf)
  - 원문: "on a TLB miss, two loads from memory will be required to get the right translation information from the page table (one for the page directory, and one for the PTE itself), in contrast to just one load with a linear page table."
- [supported] 히트율이 높을수록 110ns(검색 10 + 접근 100)에 가까워진다 (https://www.os-book.com/OS10/study-guide/Study-Guide.pdf)
  - 원문: "Effective Access Time: EAT = (1 + ε) α + (2 + ε)(1 – α) ◦ ε = time unit, α = hit ratio"
- [supported] 코드·힙·스택처럼 따로 할당한 영역마다 마지막 페이지가 덜 차 내부 단편화가 생길 수 있다 (처방 2항: 연 자료에 프로세스당 상한의 근거가 없음 (별도 URL 없음))
  - 원문: "In this case the last page of each segment is partially valid (internal fragmentation)." (문서에서 글자로 확인하지 못함)
- [overstated] SSD도 대략 수십~수백 µs라고 대략값임을 밝힘 (처방 2항: 공식 수치를 확인하지 못함 (별도 URL 없음))
  - 원문: "read latencies are quite good, taking just 10s of microseconds to complete." (문서에서 글자로 확인하지 못함)
- [supported] Minor 폴트는 I/O 없이, Major 폴트는 I/O가 필요하게 처리된다 (https://man7.org/linux/man-pages/man2/getrusage.2.html)
  - 원문: "The number of page faults serviced without any I/O activity / The number of page faults serviced that required I/O activity."
- [supported] MMU는 페이지 테이블 베이스 레지스터(x86은 CR3)로 테이블 위치를 안다 (https://www.cs.virginia.edu/~cr4bd/3130/F2024/readings/vm.html (PTBR 문장 확인). 처방 출처: https://pages.cs.wisc.edu/~remzi/OSTEP/vm-beyondphys.pdf (본문 직접 확인 못 함). CR3는 원래 노트의 사실)
  - 원문: "a single page-table base register contains the physical address of the starting location of the page table." (문서에서 글자로 확인하지 못함)
- [supported] 디스크를 읽어야 하는 폴트 동안 프로세스는 대기 상태가 되고 CPU는 다른 프로세스를 실행한다 (https://pages.cs.wisc.edu/~remzi/OSTEP/vm-beyondphys.pdf (PDF 본문은 못 읽었고 검색 결과의 2차 인용으로 확인))
  - 원문: "Note that while the I/O is in flight, the process will be in the blocked state. Thus, the OS will be free to run other ready processes while the page fault is being serviced."
