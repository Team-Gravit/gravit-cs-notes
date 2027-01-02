# 출처 기록: operating-system/unit14

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `7661227afca9`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 53 · 틀림 1 · 조건 빠짐 3 · 과장 2 · 근거 못 찾음 1 · 빠진 개념 4 · 그림 오류 0 · 흐름 3 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 공식 | [fsync(2) - Linux manual page](https://man7.org/linux/man-pages/man2/fsync.2.html) (현재 게시본) | 135행 |
| 공식 | [Linux kernel: Documentation for /proc/sys/vm/](https://docs.kernel.org/admin-guide/sysctl/vm.html) (현재 게시본) | 131행 |
| 공식 | [Linux kernel: Memory Management Concepts overview](https://docs.kernel.org/admin-guide/mm/concepts.html) (현재 게시본) | 129행, 137행 |
| 공식 | [Apple fsync(2) manual page](https://developer.apple.com/library/archive/documentation/System/Conceptual/ManPages_iPhoneOS/man2/fsync.2.html) (문서 보관소(archive)) | 135행 |
| 공식 | [Linux kernel: Multi-Queue Block IO Queueing Mechanism (blk-mq)](https://docs.kernel.org/block/blk-mq.html) (현재 게시본) | 143행 |
| 교재 | [OSTEP ch.37 Hard Disk Drives](https://pages.cs.wisc.edu/~remzi/OSTEP/file-disks.pdf) (1.10) | 72행, 77행, 82행, 85행, 123행 |
| 교재 | [OSTEP ch.44 Flash-based SSDs](https://pages.cs.wisc.edu/~remzi/OSTEP/file-ssd.pdf) (1.10) | 143행, 148행, 151행, 155행, 159행, 160행 |
| 교재 | [OSTEP ch.40 File System Implementation](https://pages.cs.wisc.edu/~remzi/OSTEP/file-implementation.pdf) (1.10) | 23행, 61행, 62행 |
| 교재 | [Operating System Concepts 공식 슬라이드 ch.10 File-System Interface](https://codex.cs.yale.edu/avi/os-book/OS8/os8c/slide-dir/PDF-dir/ch10.pdf) (8판 (2009)) | 13행, 14행, 15행, 16행, 27행, 28행, 33행, 30행, 31행 |
| 교재 | [Operating System Concepts 공식 슬라이드 ch.11 File System Implementation](https://codex.cs.yale.edu/avi/os-book/OS8/os8c/slide-dir/PDF-dir/ch11.pdf) (8판 (2009)) | 55행, 56행, 57행, 129행 |
| 교재 | [Operating System Concepts 공식 슬라이드 ch.12 Mass-Storage Systems](https://codex.cs.yale.edu/avi/os-book/OS8/os8c/slide-dir/PDF-dir/ch12.pdf) (8판 (2009)) | 3행, 73행, 91행, 96행, 97행, 98행, 99행, 100행, 108행, 109행, 110행, 111행, 112행, 113행, 115행, 123행 |
| 교재 | [Operating System Concepts 10판 슬라이드 ch.11](https://www.os-book.com/OS10/slide-dir/PPTX-dir/ch11.pptx) (10판) | 직접 근거 아님 (열지 못함) |

## 고칠 곳

- **31행 틀림**: 서로 가리키는 파일은 참조가 0이 되지 않아 회수할 수 없다
  - 순환은 디렉터리를 가리키는 링크에서 생기므로 '서로 가리키는 파일'을 '서로 가리키는 디렉터리(와 그 안의 파일)'로 바꾼다.
  - 원문: "Allow only links to file not subdirectories"
  - 출처: [Operating System Concepts 공식 슬라이드 ch.10 File-System Interface](https://codex.cs.yale.edu/avi/os-book/OS8/os8c/slide-dir/PDF-dir/ch10.pdf)
- **56행 과장**: 앞 블록들의 포인터를 차례로 따라가야 해서 **직접 접근이 불가능**하다
  - '직접 접근이 불가능'을 '직접 접근이 매우 느리다(n번째 블록까지 디스크를 여러 번 읽어야 한다)'로 낮추고, FAT를 메모리에 두면 이 비용이 크게 준다고 잇는다.
  - 원문: "Locating a block can take many I/Os and disk seeks"
  - 출처: [Operating System Concepts 공식 슬라이드 ch.11 File System Implementation](https://codex.cs.yale.edu/avi/os-book/OS8/os8c/slide-dir/PDF-dir/ch11.pdf)
- **123행 조건 빠짐**: 새 요청이 헤드 뒤에 도착해도 돌아올 때 처리된다
  - 앞 문장의 주어가 'SCAN 계열'이므로, SCAN·LOOK은 돌아올 때 처리하고 C-SCAN·C-LOOK은 복귀한 뒤 다음 훑기에서 처리한다고 나눠 적는다.
  - 원문: "servicing any requests on the return trip"
  - 출처: [Operating System Concepts 공식 슬라이드 ch.12 Mass-Storage Systems](https://codex.cs.yale.edu/avi/os-book/OS8/os8c/slide-dir/PDF-dir/ch12.pdf)
- **129행 과장**: 이 영역이 **페이지 캐시**(버퍼 캐시)다
  - 둘은 원래 페이지 단위와 블록 단위로 구분되던 캐시이고 현대 운영체제는 이를 하나로 통합해 쓴다고 짧게 밝힌다.
  - 원문: "A page cache caches pages rather than disk blocks using virtual memory techniques and addresses"
  - 출처: [Operating System Concepts 공식 슬라이드 ch.11 File System Implementation](https://codex.cs.yale.edu/avi/os-book/OS8/os8c/slide-dir/PDF-dir/ch11.pdf)
- **131행 조건 빠짐**: 커널의 flusher 스레드가 일정 시간이 지난 dirty 데이터를 나중에 디스크에 쓴다
  - 시간뿐 아니라 dirty 데이터의 양이 기준을 넘어도 쓰기가 시작된다고 덧붙인다(Linux 기준).
  - 원문: "the number of pages at which the background kernel flusher threads will start writing out dirty data."
  - 출처: [Linux kernel: Documentation for /proc/sys/vm/](https://docs.kernel.org/admin-guide/sysctl/vm.html)
- **135행 조건 빠짐**: 디스크의 휘발성 쓰기 캐시까지 비우는 것도 fsync의 일부다
  - 'Linux에서는'이라는 조건을 붙이고, macOS의 fsync는 드라이브까지만 보내므로 드라이브 캐시를 비우려면 F_FULLFSYNC가 필요하다고 적는다.
  - 원문: "The F_FULLFSYNC fcntl asks the drive to flush all buffered data to permanent storage."
  - 출처: [Apple fsync(2) manual page](https://developer.apple.com/library/archive/documentation/System/Conceptual/ManPages_iPhoneOS/man2/fsync.2.html)

## 빠진 개념

- **inode와 디렉터리 항목(이름 → inode 번호)**: 3절에서 '유닉스 inode'가 설명 없이 나온다. 파일 이름이 어떻게 메타데이터와 데이터 블록으로 이어지는지 알아야 디렉터리, 링크 개수, 인덱스 할당, 디렉터리 fsync가 하나로 연결된다.
  - 원문: "a directory basically just contains a list of (entry name, inode num-"
  - 출처: [OSTEP ch.40 File System Implementation](https://pages.cs.wisc.edu/~remzi/OSTEP/file-implementation.pdf)
- **저널링(충돌 후 일관성 복구)**: 6절이 전원이 꺼지면 dirty 데이터가 사라진다고 설명하므로, 여러 블록을 고치던 중에 꺼지면 파일 시스템 구조는 어떻게 되는지가 바로 이어지는 질문이다.
  - 원문: "Faster recovery from crash, removes chance of inconsistency of metadata"
  - 출처: [Operating System Concepts 공식 슬라이드 ch.11 File System Implementation](https://codex.cs.yale.edu/avi/os-book/OS8/os8c/slide-dir/PDF-dir/ch11.pdf)
- **빈 공간 관리(비트맵, 연결 리스트)**: 파일 할당은 어느 블록이 비었는지 알아야 할 수 있는데 그 방법이 노트에 없다.
  - 원문: "A file system must track which inodes and data blocks are free, and"
  - 출처: [OSTEP ch.40 File System Implementation](https://pages.cs.wisc.edu/~remzi/OSTEP/file-implementation.pdf)
- **하드 링크와 심볼릭 링크**: 2절이 공유와 참조(링크) 개수를 설명하지만 실제로 무엇이 그 개수를 늘리는지가 빠져 있다. 디렉터리 링크를 막으면 순환을 피할 수 있다는 점도 여기서 이어진다.
  - 원문: "Link – another name (pointer) to an existing file"
  - 출처: [Operating System Concepts 공식 슬라이드 ch.10 File-System Interface](https://codex.cs.yale.edu/avi/os-book/OS8/os8c/slide-dir/PDF-dir/ch10.pdf)

## 근거를 찾지 못한 곳

- 33행: MFD는 각 사용자의 이름, 계정 번호, UFD를 가리키는 포인터를 가지고

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] 디스크를 여러 번 읽어야 해서 직접 접근이 매우 느리다. FAT를 메모리에 두면 목표 블록만 읽으면 되어 실용적이 된다 (https://codex.cs.yale.edu/avi/os-book/OS8/os8c/slide-dir/PDF-dir/ch11.pdf (감사관 인용, 직접 열람은 실패))
  - 원문: "Locating a block can take many I/Os and disk seeks / first scanning through the (in memory) table to find the desired block, and then accessing (on disk) it directly" (문서에서 글자로 확인하지 못함)
- [supported] Linux에서는 포함한다. macOS의 fsync는 드라이브까지만 보내며 드라이브 캐시를 비우려면 F_FULLFSYNC가 필요하다 (write-path 그림 캡션에도 Linux 조건을 붙임) (https://developer.apple.com/library/archive/documentation/System/Conceptual/ManPages_iPhoneOS/man2/fsync.2.html , https://man7.org/linux/man-pages/man2/fsync.2.html)
  - 원문: "This includes writing through or flushing a disk cache if present. / while fsync() will flush all data from the host to the drive ... the drive itself may not physically write the data to the platters for quite some time / The F_FULLFSYNC fcntl asks the drive to flush all buffered data to permanent storage." (문서에서 글자로 확인하지 못함)
- [not_supported] 서로 가리키는 디렉터리(와 그 안의 파일)는 회수할 수 없다 (https://codex.cs.yale.edu/avi/os-book/OS8/os8c/slide-dir/PDF-dir/ch10.pdf (감사관 인용, 직접 열람은 실패))
  - 원문: "Garbage collection (ch10.pdf p30) / How to release orphan cycles (garbage collection)." (문서에서 글자로 확인하지 못함)
- [supported] SCAN·LOOK은 돌아올 때, C-SCAN·C-LOOK은 복귀한 뒤 다음 훑기에서 처리한다 (https://codex.cs.yale.edu/avi/os-book/OS8/os8c/slide-dir/PDF-dir/ch12.pdf (감사관 인용, 열람하지 않음))
  - 원문: "the head movement is reversed and servicing continues / it immediately returns to the beginning of the disk, without servicing any requests on the return trip / LOOK a version of SCAN, C-LOOK a version of C-SCAN"
- [overstated] 원래 페이지 단위와 블록 단위로 구분되던 캐시이며 현대 운영체제는 통합해 쓴다고 덧붙임 (https://codex.cs.yale.edu/avi/os-book/OS8/os8c/slide-dir/PDF-dir/ch11.pdf (감사관 인용, 직접 열람은 실패))
  - 원문: "A page cache caches pages rather than disk blocks / many modern operating systems integrate virtual memory pages and file system pages into a unified page cache" (문서에서 글자로 확인하지 못함)
- [supported] Linux에서는 일정 시간이 지났거나 dirty 데이터의 양이 기준을 넘으면 쓰기를 시작한다 (https://docs.kernel.org/admin-guide/sysctl/vm.html)
  - 원문: "Contains the amount of dirty memory at which the background kernel flusher threads will start writeback. / Data which has been dirty in-memory for longer than this interval will be written out next time a flusher thread wakes up."
- [supported] inode는 메타데이터와 데이터 블록 위치를 담고 이름은 담지 않으며, 디렉터리 항목이 이름을 inode 번호에 잇는다 (https://pages.cs.wisc.edu/~remzi/OSTEP/file-implementation.pdf (처방의 출처, PDF 본문은 읽지 못함))
  - 원문: "the structure that holds the metadata for a given file, such as its length, permissions, and the location of its constituent blocks / a directory basically just contains a list of (entry name, inode number) pairs"
- [supported] 하드 링크는 링크 개수를 늘리고 심볼릭 링크는 늘리지 않으며 대상이 지워지면 끊어진다. 디렉터리 하드 링크를 막으면 하드 링크로 생기는 순환을 막는다 (https://codex.cs.yale.edu/avi/os-book/OS8/os8c/slide-dir/PDF-dir/ch10.pdf (직접 열람 실패, 웹 검색의 강의 자료 요약으로 확인: https://cs.nyu.edu/~gottlieb/courses/2000s/2007-08-spring/os/lectures/lecture-11.html))
  - 원문: "you can't create one to a directory (for fear that you will create a cycle in the directory tree) / holding the pathname of the linked-to file as the data of the link file / removing the original file named file causes the link to point to a pathname that no longer exists" (문서에서 글자로 확인하지 못함)
- [supported] 빈 블록은 비트맵이나 연결 리스트로 관리한다 (https://pages.cs.wisc.edu/~remzi/OSTEP/file-implementation.pdf (처방의 출처, PDF 본문은 읽지 못함))
  - 원문: "each bit is used to indicate whether the corresponding object/block is free (0) or in-use (1) / inside that block the next free pointer was kept, thus forming a list through the free blocks of the system"
- [supported] 저널링은 저널에 먼저 기록해 커밋한 뒤 제자리에 쓰고 재부팅 때 커밋된 것을 재적용한다. ext4 기본(data=ordered)은 메타데이터만 저널에 기록한다 (https://docs.kernel.org/filesystems/ext4/journal.html)
  - 원문: "the journal code writes the transactions to their final locations on disk / the journal can be replayed all the way to the latest commit record / ext4 by default only writes filesystem metadata through the journal"
- [supported] Linux에서 새 파일의 디렉터리 항목은 디렉터리에도 fsync해야 보장된다 (https://man7.org/linux/man-pages/man2/fsync.2.html)
  - 원문: "Calling fsync() does not necessarily ensure that the entry in the directory containing the file has also reached disk. For that an explicit fsync() on a file descriptor for the directory is also needed."
