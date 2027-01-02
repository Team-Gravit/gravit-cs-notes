# 출처 기록: operating-system/unit01

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `cd6ab3473ce9`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 34 · 틀림 1 · 조건 빠짐 3 · 과장 1 · 근거 못 찾음 9 · 빠진 개념 1 · 그림 오류 1 · 흐름 4 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 표준 | [UEFI Specification — Protocols: Media Access / Boot Manager](https://uefi.org/specs/UEFI/2.11/13_Protocols_Media_Access.html) (2.11) | 직접 근거 아님 (열지 못함) |
| 공식 | [MS Windows NT Kernel-mode User and GDI White Paper](https://learn.microsoft.com/en-us/previous-versions/cc750820(v=technet.10)) (Windows NT 4.0 (보관 문서)) | 78행, 80행, 95행, 98행, 115행, 122행, 126행, 142행, 152행 |
| 공식 | [User Mode and Kernel Mode - Windows drivers](https://learn.microsoft.com/en-us/windows-hardware/drivers/gettingstarted/user-mode-and-kernel-mode) (2025-10-29 갱신) | 41행, 100행 |
| 공식 | [UEFI/GPT-based hard drive partitions](https://learn.microsoft.com/en-us/windows-hardware/manufacture/desktop/configure-uefigpt-based-hard-drive-partitions) (2026-09-09 갱신) | 198행 |
| 공식 | [Kernel Programming Guide — Mach Overview](https://developer.apple.com/library/archive/documentation/Darwin/Conceptual/KernelProgramming/Mach/Mach.html) (2013 (보관 문서)) | 79행, 84행, 100행 |
| 공식 | [Kernel Programming Guide — Kernel Architecture Overview](https://developer.apple.com/library/archive/documentation/Darwin/Conceptual/KernelProgramming/Architecture/Architecture.html) (보관 문서) | 직접 근거 아님 |
| 공식 | [apple-oss-distributions/xnu README](https://github.com/apple-oss-distributions/xnu) (main) | 116행 |
| 공식 | [Unreliable Guide To Hacking The Linux Kernel](https://docs.kernel.org/kernel-hacking/hacking.html) (latest) | 96행 |
| 공식 | [The EFI Boot Stub](https://docs.kernel.org/admin-guide/efi-stub.html) (latest) | 207행 |
| 공식 | [init_module(2)](https://man7.org/linux/man-pages/man2/init_module.2.html) (man-pages 현재판) | 106행, 108행 |
| 공식 | [boot(7)](https://man7.org/linux/man-pages/man7/boot.7.html) (man-pages 현재판) | 190행, 198행, 205행 |
| 공식 | [Android kernel overview](https://source.android.com/docs/core/architecture/kernel) (현재판) | 114행 |
| 공식 | [QNX OS System Architecture](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.sys_arch/topic/intro.html) (8.0) | 82행 |
| 공식 | [What is Real Time and Why Do I Need It?](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.sys_arch/topic/what_is_realtime.html) (8.0) | 172행, 184행 |
| 공식 | [What Is a Real-Time Operating System (RTOS)?](https://www.windriver.com/solutions/learning/rtos) (현재판) | 179행, 183행 |
| 공식 | [GNU GRUB Manual — BIOS installation](https://www.gnu.org/software/grub/manual/grub/html_node/BIOS-installation.html) (현재판) | 직접 근거 아님 (열지 못함) |
| 교재 | [Operating Systems: Three Easy Pieces — Introduction to Operating Systems](https://pages.cs.wisc.edu/~remzi/OSTEP/intro.pdf) (1.10) | 3행, 13행, 14행, 15행, 36행, 37행, 38행, 41행, 47행, 150행, 151행, 158행 |
| 교재 | [Operating Systems: Three Easy Pieces — Mechanism: Limited Direct Execution](https://pages.cs.wisc.edu/~remzi/OSTEP/cpu-mechanisms.pdf) (1.10) | 60행, 94행, 129행, 137행, 142행 |
| 교재 | [Operating System Concepts 10판 공식 슬라이드 1장, 5장](https://www.os-book.com/OS10/slide-dir/PPTX-dir/ch1.pptx) (10판) | 직접 근거 아님 (열지 못함) |

## 고칠 곳

- **96행 과장**: 같은 주소 공간이라 그대로 접근
  - 커널 서비스끼리는 같은 주소 공간이라 바로 접근하지만 앱과 커널 사이 데이터는 검사하며 복사한다고 구분해 적는다.
  - 원문: "A pointer into userspace should never be simply dereferenced: data should be copied using these routines."
  - 출처: [Unreliable Guide To Hacking The Linux Kernel](https://docs.kernel.org/kernel-hacking/hacking.html)
- **98행 조건 빠짐**: 서브시스템 접근마다 커널·사용자 모드 전환이 여러 번 생겨 느려지자
  - 느려진 원인을 모드 전환만이 아니라 별도 서버 프로세스와의 스레드·프로세스 전환과 공유 메모리 버퍼 비용으로 적는다.
  - 원문: "The design also requires multiple thread and process context switches,"
  - 출처: [MS Windows NT Kernel-mode User and GDI White Paper](https://learn.microsoft.com/en-us/previous-versions/cc750820(v=technet.10))
- **116행 틀림**: | **macOS** | 하이브리드 (XNU) | BSD 기반, Darwin 커널 |
  - Darwin은 커널이 아니라 XNU 커널을 포함하는 운영체제이므로 'Mach·BSD 기반, Darwin의 커널이 XNU'로 고친다.
  - 원문: "XNU kernel is part of the Darwin operating system for use in macOS and iOS operating systems."
  - 출처: [apple-oss-distributions/xnu README](https://github.com/apple-oss-distributions/xnu)
- **122행 조건 빠짐**: CPU는 두 모드로 동작한다. 현재 모드는 **모드 비트**에 기록된다.
  - OS는 기본적으로 두 모드를 쓰며, 실제 CPU는 권한 단계를 더 둘 수 있다(x86은 링 4개)고 한 구절 덧붙인다.
  - 원문: "Intel processors, since the 80386, provide four privilege levels or rings."
  - 출처: [MS Windows NT Kernel-mode User and GDI White Paper](https://learn.microsoft.com/en-us/previous-versions/cc750820(v=technet.10))
- **179행 조건 빠짐**: 실시간 OS는 평균이 느려도 모든 응답이 데드라인 안에 든다
  - 모든 응답이 데드라인 안에 드는 것은 경성 실시간의 요구이고, 연성은 가끔 놓치는 것을 허용한다고 조건을 붙인다.
  - 원문: "Soft real time systems prioritize timely execution, but missing a deadline does not have critical consequences."
  - 출처: [What Is a Real-Time Operating System (RTOS)?](https://www.windriver.com/solutions/learning/rtos)
- **그림 operating-system/unit01/deadline-latency.png**: '실시간 OS' 행의 '평균은 느려도 최악이 상한 안'은 경성 실시간에만 맞고, 바로 아래 표의 연성 실시간(데드라인을 놓칠 수 있음)과 어긋난다. 행 이름을 '실시간 OS(경성)'로 바꿔야 한다.

## 빠진 개념

- **프로세스 사이의 메모리 격리**: 1절은 오류 전파의 해법을 하드웨어 직접 접근 차단으로만 설명한다. 한 앱의 잘못된 메모리 쓰기가 다른 앱에 번지지 않는 이유는 프로세스마다 주소 공간이 분리되기 때문인데 이 답이 없다.
  - 원문: "Since each application's virtual address space is private, one application can't modify another application's data."
  - 출처: [User Mode and Kernel Mode - Windows drivers](https://learn.microsoft.com/en-us/windows-hardware/drivers/gettingstarted/user-mode-and-kernel-mode)

## 근거를 찾지 못한 곳

- 37행: 시스템을 오래 안정적으로 사용
- 38행: 주어진 문제를 정확하게 해결
- 47행: 자원의 성격에 따라 OS는 네 관리자로 나뉜다
- 60행: 커널은 항상 메모리에 상주하며
- 142행: 모드 비트는 교재에서 보통 0이 커널 모드, 1이 사용자 모드다
- 151행: CPU 시간을 작게 쪼개 여러 사용자에게 번갈아 할당
- 152행: 여러 프로세서로 병렬 처리 (SMP는 모든 프로세서가 동등)
- 158행: 병렬로 나눌 수 없는 직렬 부분과 버스·락 경쟁 때문이다(암달의 법칙)
- 198행: 부팅 디스크의 첫 섹터(512바이트)

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [overstated] 커널 서비스끼리는 같은 주소 공간이라 바로 접근하지만, 앱이 넘긴 포인터는 바로 따라가지 않고 전용 함수로 검사하며 복사한다 (https://docs.kernel.org/kernel-hacking/hacking.html)
  - 원문: "A pointer into userspace should never be simply dereferenced: data should be copied using these routines."
- [supported] 별도 서버 프로세스와의 스레드·프로세스 전환과 공유 메모리 버퍼 비용 때문에 USER·GDI를 커널 쪽(Executive)으로 옮겼다 (https://learn.microsoft.com/en-us/previous-versions/cc750820(v=technet.10))
  - 원문: "In this way, the functions can be performed without shared memory buffers or paired threads, and with fewer thread and process context switches." (문서에서 글자로 확인하지 못함)
- [supported] Mach·BSD 기반, Darwin의 커널이 XNU (https://github.com/apple-oss-distributions/xnu)
  - 원문: "XNU kernel is part of the Darwin operating system for use in macOS and iOS operating systems. XNU is a hybrid kernel combining the Mach kernel developed at Carnegie Mellon University with components from FreeBSD" (문서에서 글자로 확인하지 못함)
- [supported] 경성 실시간은 모든 응답이 데드라인 안에 들어야 하고, 연성 실시간은 가끔 놓치는 것을 허용한다 (https://www.windriver.com/solutions/learning/rtos)
  - 원문: "Hard real time systems must meet every deadline without exception. / Soft RTOS: missing a deadline degrades performance, but the system continues to function."
- [supported] 운영체제는 기본적으로 두 모드를 쓰며, x86처럼 권한 링이 4개인 CPU도 있다 (https://learn.microsoft.com/en-us/previous-versions/cc750820(v=technet.10))
  - 원문: "Intel processors, since the 80386, provide four privilege levels or rings. Windows NT uses two of these rings, PL=0 (referred to in this paper as kernel mode) and PL=3 (user mode) ... since all mainstream RISC-based processors have only two privilege levels." (문서에서 글자로 확인하지 못함)
- [supported] 암달의 법칙은 직렬 부분의 한계만 나타내고, 버스·락 경쟁은 식에 없는 별도 요인이다 (처방의 흐름 지적(노트의 식에 직렬 비율 s만 있음). 외부 문서는 따로 확인하지 않음)
  - 원문: "Limitations of Amdahl's Law: Ignores k(n,p) ... therefore overestimates speedup achievable" (문서에서 글자로 확인하지 못함)
- [unverifiable] 프로세스 관리자는 unit02·unit05·unit07, 시분할은 unit07 (메시지의 과목 유닛 범위 지도)
- [supported] x86처럼 권한 단계를 링 4개로 나눈 CPU가 있다 (https://learn.microsoft.com/en-us/previous-versions/cc750820(v=technet.10))
  - 원문: "Intel processors, since the 80386, provide four privilege levels or rings." (문서에서 글자로 확인하지 못함)
- [supported] 프로세스마다 가상 주소 공간이 분리되어 한 앱이 다른 앱의 데이터를 바꾸지 못한다 (https://learn.microsoft.com/en-us/windows-hardware/drivers/gettingstarted/user-mode-and-kernel-mode)
  - 원문: "Since each application's virtual address space is private, one application can't modify another application's data."
- [supported] 커널은 앱이 넘긴 포인터를 바로 역참조하지 않고 전용 함수로 복사한다 (https://docs.kernel.org/kernel-hacking/hacking.html)
  - 원문: "A pointer into userspace should never be simply dereferenced: data should be copied using these routines."
- [supported] NT 4.0 이전에는 USER와 GDI가 별도의 Win32 서브시스템 서버 프로세스에 있었다 (https://learn.microsoft.com/en-us/previous-versions/cc750820(v=technet.10))
  - 원문: "have been implemented in Windows NT 3.51 and previous releases as a separate user-mode process called the Client-Server SubSystem (identifiable with process monitoring tools as "CSRSS.EXE")." (문서에서 글자로 확인하지 못함)
- [supported] 다중 프로그래밍은 한 작업이 I/O를 기다리는 동안 다른 작업을 실행한다 (unit02 참조 한 구절) (https://pages.cs.wisc.edu/~remzi/OSTEP/intro.pdf (처방이 제시한 출처, 직접 열어 확인하지는 않음))
  - 원문: "having a program wait on the CPU while its I/O was being serviced was a waste of CPU time. Instead, why not switch to another job and run it for a while?"
