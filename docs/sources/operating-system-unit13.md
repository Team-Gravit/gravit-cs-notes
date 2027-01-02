# 출처 기록: operating-system/unit13

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `67d049b86baf`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 43 · 틀림 1 · 조건 빠짐 4 · 과장 2 · 근거 못 찾음 6 · 빠진 개념 3 · 그림 오류 0 · 흐름 3 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 공식 | [Intel 64 and IA-32 Architectures Optimization Reference Manual, Volume 1](https://cdrdv2-public.intel.com/930021/248966-051-optimization-reference-manual-vol1.pdf) (248966-051) | 13행, 14행, 18행, 22행, 94행, 112행, 114행, 131행 |
| 공식 | [Intel Xeon Platinum 8176 Processor Specifications](https://www.intel.com/content/www/us/en/products/sku/120508/intel-xeon-platinum-8176-processor-38-5m-cache-2-10-ghz/specifications.html) (제품 사양 페이지) | 15행 |
| 공식 | [GCC Manual: Other Built-in Functions (__builtin_prefetch)](https://gcc.gnu.org/onlinedocs/gcc/Other-Builtins.html) (현재 온라인판) | 113행 |
| 교재 | [CMU 15-213 Lecture: Cache Memories (CS:APP 공식 강의 슬라이드)](https://www.cs.cmu.edu/~213/lectures/10-cache-memories.pdf) (현재 학기 게시본, 73쪽) | 5행, 28행, 29행, 51행, 63행, 64행, 67행, 70행, 71행, 73행, 77행, 78행, 79행, 80행, 94행, 103행, 106행 |
| 교재 | [CMU 15-213 Lecture: The Memory Hierarchy (CS:APP 3판)](https://www.cs.cmu.edu/afs/cs.cmu.edu/academic/class/15213-f15/www/lectures/11-memory-hierarchy.pdf) (Fall 2015) | 43행, 44행, 51행 |
| 교재 | [OSTEP: Multiprocessor Scheduling (Advanced)](https://pages.cs.wisc.edu/~remzi/OSTEP/cpu-sched-multi.pdf) (1.10) | 3행 |
| 교재 | [OSTEP: Beyond Physical Memory: Policies](https://pages.cs.wisc.edu/~remzi/OSTEP/vm-beyondphys-policy.pdf) (1.10) | 37행, 91행 |
| 교재 | [UC Berkeley CS252 Lecture 7: Memory Hierarchy - 3 Cs and 7 Ways to Reduce Misses (D. Patterson)](https://people.eecs.berkeley.edu/~pattrsn/252F96/Lecture07.pdf) (Fall 1996) | 22행, 53행, 65행, 90행, 92행, 102행, 104행, 108행, 124행, 125행, 126행, 129행, 137행 |
| 교재 | [Quantifying The Cost of Context Switch (Li, Ding, Shen)](https://www.cs.rochester.edu/~kshen/papers/expcs2007.pdf) (ExpCS 2007) | 137행, 139행, 141행 |
| 교재 | [Evaluating Associativity in CPU Caches (Hill, Smith)](https://pages.cs.wisc.edu/~markhill/papers/toc89_cpu_cache_associativity.pdf) (1989) | 직접 근거 아님 (열지 못함) |

## 고칠 곳

- **67행 조건 빠짐**: 그 집합 안에서는 완전 연관 매핑처럼 빈 곳 어디에나 둘 수 있다
  - 집합이 가득 차 있으면 LRU 같은 교체 정책으로 집합 안의 한 라인을 골라 내보낸다는 조건을 붙인다.
  - 원문: "One line in set is selected for eviction and replacement"
  - 출처: [CMU 15-213 Lecture: Cache Memories (CS:APP 공식 강의 슬라이드)](https://www.cs.cmu.edu/~213/lectures/10-cache-memories.pdf)
- **71행 조건 빠짐**: 그 라인에 든 블록이 요청한 블록과 같은지 확인하는 값
  - 태그가 같고 유효 비트도 켜져 있어야 히트라고 덧붙인다.
  - 원문: "Yes + line valid: hit"
  - 출처: [CMU 15-213 Lecture: Cache Memories (CS:APP 공식 강의 슬라이드)](https://www.cs.cmu.edu/~213/lectures/10-cache-memories.pdf)
- **94행 과장**: 충돌하는 블록을 번갈아 쓰는 패턴일 때만 나빠지고, 순차 접근에서는 충돌이 거의 없다
  - 충돌은 같은 위치에 대응하는 데이터가 몰리면 생기므로, 순차 접근이라도 인덱스가 겹치는 두 배열을 함께 순회하면 충돌할 수 있다고 쓰고 "한 배열을 순차 접근할 때"로 한정한다.
  - 원문: "Occurs when the cache is large enough, but too many data objects all map (by the placement policy) to the same limited set of blocks"
  - 출처: [CMU 15-213 Lecture: Cache Memories (CS:APP 공식 강의 슬라이드)](https://www.cs.cmu.edu/~213/lectures/10-cache-memories.pdf)
- **106행 조건 빠짐**: 같은 용량의 **완전 연관 캐시**에서도 미스라면 Capacity이다
  - 첫 접근은 완전 연관 캐시에서도 미스이므로, "첫 접근(Compulsory)이 아닌 미스 중"이라는 조건을 앞에 붙인다.
  - 원문: "Cold misses occur because this is the first reference to the block. (Misses with infinitely large cache with no placement restrictions)"
  - 출처: [CMU 15-213 Lecture: Cache Memories (CS:APP 공식 강의 슬라이드)](https://www.cs.cmu.edu/~213/lectures/10-cache-memories.pdf)
- **114행 과장**: 포인터를 따라가거나 해시 테이블처럼 불규칙한 접근은 예측할 수 없다
  - 하드웨어 프리페처가 예측하기 어렵다는 말로 한정하고, 다음 주소를 미리 계산할 수 있으면 소프트웨어 프리페치로 처리할 수 있다고 덧붙인다.
  - 원문: "Can handle irregular access patterns which do not trigger the hardware prefetcher."
  - 출처: [Intel 64 and IA-32 Architectures Optimization Reference Manual, Volume 1](https://cdrdv2-public.intel.com/930021/248966-051-optimization-reference-manual-vol1.pdf)
- **137행 조건 빠짐**: 다음 프로세스가 자기 데이터로 캐시를 채우며 이전 프로세스의 데이터를 쫓아낸다
  - 두 프로세스의 데이터가 캐시에 함께 들어가면 거의 쫓겨나지 않으므로, "캐시에 함께 들어가지 못하면" 또는 "쫓아낼 수 있다"로 조건을 붙인다.
  - 원문: "This is because the entire dataset of our benchmark (including the two communicating processes and the simulation process) can fit into the L2 cache, and the context switch does not cause any visible cache interference."
  - 출처: [Quantifying The Cost of Context Switch (Li, Ding, Shen)](https://www.cs.rochester.edu/~kshen/papers/expcs2007.pdf)
- **137행 틀림**: Compulsory 미스와 같은 **콜드 미스**가 다시 난다
  - Compulsory는 첫 접근에서만 나는 미스이므로, 쫓겨난 데이터를 다시 읽는 이 미스는 "캐시를 다시 채우는(워밍업) 미스"로 부르고 Compulsory와 구분한다.
  - 원문: "Compulsory—The first access to a block is not in the cache, so the block must be brought into the cache. These are also called cold start misses or first reference misses."
  - 출처: [UC Berkeley CS252 Lecture 7: Memory Hierarchy - 3 Cs and 7 Ways to Reduce Misses (D. Patterson)](https://people.eecs.berkeley.edu/~pattrsn/252F96/Lecture07.pdf)

## 빠진 개념

- **쓰기 정책: write-through와 write-back, dirty 비트**: 노트는 읽기만 설명한다. 캐시에 쓴 값이 메모리에 언제 반영되는지가 바로 이어지는 질문인데 답이 없다.
  - 원문: "Write-through (write immediately to memory)"
  - 출처: [CMU 15-213 Lecture: Cache Memories (CS:APP 공식 강의 슬라이드)](https://www.cs.cmu.edu/~213/lectures/10-cache-memories.pdf)
- **캐시 일관성(cache coherence)**: L1·L2가 코어 전용이라고 했으므로, 한 코어가 고친 값을 다른 코어가 옛 값으로 읽는 문제와 하드웨어가 이를 무효화·갱신으로 막는다는 설명이 필요하다.
  - 원문: "This general problem is called the problem of cache coherence"
  - 출처: [OSTEP: Multiprocessor Scheduling (Advanced)](https://pages.cs.wisc.edu/~remzi/OSTEP/cpu-sched-multi.pdf)
- **유효 비트(valid bit)**: 따라가 보기의 첫 접근이 왜 미스인지 태그 비교만으로는 설명되지 않는다. 빈 라인과 데이터가 든 라인을 구분하는 수단이 필요하다.
  - 원문: "Yes + line valid: hit"
  - 출처: [CMU 15-213 Lecture: Cache Memories (CS:APP 공식 강의 슬라이드)](https://www.cs.cmu.edu/~213/lectures/10-cache-memories.pdf)

## 근거를 찾지 못한 곳

- 18행: 지연은 Skylake 서버(Xeon Platinum 8176)에서 측정한 값이며
- 28행: 명령어 인출과 데이터 읽기·쓰기가 같은 시점에 일어나 한 캐시를 쓰면 접근이 겹친다
- 29행: 접근 빈도가 낮아 겹침이 문제 되지 않는다
- 126행: 용량이 고정이면 블록이 줄어 Conflict 미스가 는다
- 129행: 블록을 키울수록 미스율은 어느 지점까지 줄다가 다시 오르고
- 139행: 캐시에 남는 부분이 있어 프로세스 전환보다 비용이 작은 편이다

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [overstated] 서버용 사이클 수(L1 4, L2 14, L3 50~70)를 2.1GHz로 환산한 대략의 값(약 2·7·26ns)이며, 메모리 90ns는 예시 값 (https://en.wikichip.org/wiki/intel/microarchitectures/skylake_(server) (검색 결과 요약으로 확인, 페이지 직접 열람은 안 함))
  - 원문: "Table 2-11, Skylake Server: L1 Latency [cycles] 4-6 / L2 14 / L3 50-70" (문서에서 글자로 확인하지 못함)
- [supported] 집합 안 어느 라인에나 둘 수 있고, 가득 차 있으면 LRU 같은 교체 정책으로 한 라인을 내보낸다 (https://people.eecs.berkeley.edu/~pattrsn/252F96/Lecture07.pdf)
  - 원문: "No match or not valid (= miss): One line in set is selected for eviction and replacement. Replacement policies: random, least recently used (LRU), …" (문서에서 글자로 확인하지 못함)
- [supported] 첫 접근(Compulsory)이 아닌 미스 중에서 완전 연관 캐시에서도 미스라면 Capacity (https://people.eecs.berkeley.edu/~pattrsn/252F96/Lecture07.pdf)
  - 원문: "Capacity—If the cache cannot contain all the blocks needed during execution of a program, capacity misses will occur due to blocks being discarded and later retrieved. (Misses in Fully Associative Size X Cache)"
- [supported] 하드웨어 프리페처가 예측하기 어렵고, 다음 주소를 미리 계산할 수 있으면 소프트웨어 프리페치로 처리할 수 있다 (https://cdrdv2-public.intel.com/930021/248966-051-optimization-reference-manual-vol1.pdf (처방의 인용에 의존, 직접 열람 안 함))
  - 원문: "Can handle irregular access patterns which do not trigger the hardware prefetcher."
- [supported] 두 프로세스의 데이터가 캐시에 함께 들어가지 못하면 쫓겨난다 (https://www.cs.rochester.edu/~kshen/papers/expcs2007.pdf (처방의 인용에 의존, 직접 열람 안 함))
  - 원문: "Because the dataset of the simulation process fits in L2 cache but the combined dataset of the two communicating processes does not, the cost of context switch increases dramatically"
- [supported] 캐시를 다시 채우는(워밍업) 미스가 나며, 첫 접근에서만 나는 Compulsory 미스와 다르다 (https://people.eecs.berkeley.edu/~pattrsn/252F96/Lecture07.pdf)
  - 원문: "Compulsory—The first access to a block is not in the cache, so the block must be brought into the cache."
- [supported] 태그가 같고 유효 비트도 켜져 있어야 히트 (https://people.eecs.berkeley.edu/~pattrsn/252F96/Lecture07.pdf)
  - 원문: "Check if any line in set has matching tag • Yes + line valid: hit" (문서에서 글자로 확인하지 못함)
- [overstated] 한 배열을 순차 접근할 때는 거의 없지만, 인덱스가 겹치는 두 배열을 함께 순회하면 충돌할 수 있다 (https://www.cs.cmu.edu/~213/lectures/10-cache-memories.pdf (처방의 인용에 의존, 텍스트 추출 실패))
  - 원문: "Merging Arrays Example: int val[SIZE]; int key[SIZE]; … Reducing conflicts between val & key" (문서에서 글자로 확인하지 못함)
- [supported] write-through는 쓸 때마다 아래 단계에 반영하고, write-back은 라인이 쫓겨날 때 반영하며 dirty 비트가 켜진 라인만 써 준다 (https://people.eecs.berkeley.edu/~pattrsn/252F96/Lecture07.pdf (슬라이드 5, 33: 정책 이름과 dirty 블록의 메모리 기록))
  - 원문: "Write-through (write immediately to memory) / Write-back (defer write to memory until replacement of line) / Each cache line needs a dirty bit (set if data has been written to)" (문서에서 글자로 확인하지 못함)
- [supported] 캐시 일관성 문제와 하드웨어의 무효화·갱신 해결, 그래도 공유 데이터에는 락이 필요함 (https://pages.cs.wisc.edu/~remzi/OSTEP/cpu-sched-multi.pdf)
  - 원문: "it will notice the change and either invalidate its copy (i.e., remove it from its own cache) or update it (i.e., put the new value into its cache too)."
- [supported] 유효 비트는 라인에 실제 데이터가 있는지 표시한다 (https://people.eecs.berkeley.edu/~pattrsn/252F96/Lecture07.pdf)
  - 원문: "we've included an additional valid bit which is 1 when the tag and data fields hold valid information." (문서에서 글자로 확인하지 못함)
- [supported] 블록 크기를 키우면 미스율이 줄다가 다시 오르고, 평균 접근 시간의 최소점은 중간에 있다(기존 사실의 근거 확인) (https://people.eecs.berkeley.edu/~pattrsn/252F96/Lecture07.pdf (슬라이드 14, 41))
  - 원문: "Larger block also increases read miss rate, because too few cache blocks" (문서에서 글자로 확인하지 못함)
