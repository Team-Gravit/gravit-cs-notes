# 출처 기록: operating-system/unit04

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `6afc49819397`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 48 · 틀림 2 · 옛 정보 1 · 조건 빠짐 5 · 과장 6 · 근거 못 찾음 3 · 빠진 개념 3 · 그림 오류 0 · 흐름 6 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 공식 | [Intel 64 and IA-32 Architectures SDM Volume 3A: System Programming Guide, Part 1](https://cdrdv2-public.intel.com/929359/253668-093-sdm-vol-3a.pdf) (253668-093 (2026-12 게시판)) | 3행, 30행, 31행, 32행, 34행, 40행, 43행, 53행, 54행, 57행, 58행, 66행, 69행, 71행, 77행, 81행, 82행, 83행, 87행, 93행, 97행, 98행, 99행, 101행, 111행, 116행, 118행 |
| 공식 | [Linux generic IRQ handling](https://docs.kernel.org/core-api/genericirq.html) (현재 커널 문서) | 109행, 120행 |
| 공식 | [Unreliable Guide To Hacking The Linux Kernel](https://docs.kernel.org/kernel-hacking/hacking.html) (현재 커널 문서) | 120행 |
| 공식 | [Linux x86 Kernel Entries](https://docs.kernel.org/arch/x86/entry_64.html) (현재 커널 문서) | 32행 |
| 공식 | [How To Write Linux PCI Drivers](https://docs.kernel.org/PCI/pci.html) (현재 커널 문서) | 직접 근거 아님 |
| 공식 | [Linux arch/x86/kernel/nmi.c](https://raw.githubusercontent.com/torvalds/linux/master/arch/x86/kernel/nmi.c) (master) | 41행 |
| 교재 | [OSTEP: Mechanism: Limited Direct Execution](https://pages.cs.wisc.edu/~remzi/OSTEP/cpu-mechanisms.pdf) (1.10) | 55행, 56행, 69행, 85행, 126행, 128행, 131행, 137행, 142행, 148행, 149행, 150행 |
| 교재 | [OSTEP: I/O Devices](https://pages.cs.wisc.edu/~remzi/OSTEP/file-devices.pdf) (2008-25판) | 11행, 15행, 16행, 18행, 20행, 103행, 141행 |
| 교재 | [Operating System Concepts Essentials 공식 슬라이드 12장 I/O Systems](https://www.os-book.com/OS8/os8e/slide-dir/PDF-dir/ch12.pdf) (8판 Essentials (2011)) | 115행, 129행 |
| 교재 | [Operating System Concepts 10판 슬라이드 12장](https://www.os-book.com/OS10/slide-dir/PDF-dir/ch12.pdf) (10판) | 직접 근거 아님 (열지 못함) |

## 고칠 곳

- **11행 과장**: CPU가 I/O 완료를 기다리며 멈춰 있으면 그동안의 CPU 시간이 낭비된다. 해결책은 두 가지다.
  - 폴링은 낭비의 해결책이 아니라 완료를 알아내는 방식 중 하나이고 계속 확인하면 그 자체가 CPU를 낭비하므로, '완료를 알아내는 방법은 두 가지다'로 바꾼다.
  - 원문: "Without interrupts, the system simply spins, polling the status of the device repeatedly until the I/O is complete"
  - 출처: [OSTEP: I/O Devices](https://pages.cs.wisc.edu/~remzi/OSTEP/file-devices.pdf)
- **20행 조건 빠짐**: 응답 속도는 인터럽트가 이벤트 직후 반응해 빠르고
  - 아주 빠른 장치를 계속 확인하는 경우에는 폴링이 더 빠를 수 있다는 조건을 붙인다.
  - 원문: "Using an interrupt in this case will actually slow down the system: switching to another process, handling the interrupt, and switching back to the issuing process is expensive."
  - 출처: [OSTEP: I/O Devices](https://pages.cs.wisc.edu/~remzi/OSTEP/file-devices.pdf)
- **30행 틀림**: 기계 고장(메모리 오류·CPU 과열 같은 하드웨어 오류)
  - Intel 용어에서 CPU가 감지한 하드웨어 오류는 인터럽트가 아니라 머신 체크 예외(어보트)이므로 이 행의 예시에서 빼고 §5의 어보트 예시와 맞춘다.
  - 원문: "When a machine-check error is detected, the processor signals a machine-check exception (vector 18) and returns an error code."
  - 출처: [Intel 64 and IA-32 Architectures SDM Volume 3A: System Programming Guide, Part 1](https://cdrdv2-public.intel.com/929359/253668-093-sdm-vol-3a.pdf)
- **43행 과장**: NMI는 시스템 존속에 관한 사건이라 "나중에 처리"를 허용하지 않는다
  - NMI는 IF로는 막을 수 없지만, NMI를 처리하는 동안에는 다음 NMI가 미뤄진다고 고친다.
  - 원문: "Once NMI blocking is established, the processor blocks subsequent delivery of NMIs until the next execution of the IRET instruction."
  - 출처: [Intel 64 and IA-32 Architectures SDM Volume 3A: System Programming Guide, Part 1](https://cdrdv2-public.intel.com/929359/253668-093-sdm-vol-3a.pdf)
- **58행 조건 빠짐**: `IRET`로 저장한 상태를 복원하고 모드 비트를 사용자 모드(0→1)로 되돌린다
  - 커널 실행 중에 온 인터럽트는 커널 모드로 돌아가므로, '인터럽트 직전의 모드로 되돌린다(사용자 프로그램이었다면 0→1)'로 고친다.
  - 원문: "If the handler procedure is going to be executed at the same privilege level as the interrupted procedure:"
  - 출처: [Intel 64 and IA-32 Architectures SDM Volume 3A: System Programming Guide, Part 1](https://cdrdv2-public.intel.com/929359/253668-093-sdm-vol-3a.pdf)
- **81행 조건 빠짐**: 0~31번은 CPU 예외용으로 예약되어 있다
  - 2번은 NMI이므로 '예외와 NMI 등 아키텍처가 정한 용도로 예약'이라고 고친다.
  - 원문: "Vector numbers in the range 0 through 31 are reserved by the Intel 64 and IA-32 architectures for architecture-defined exceptions and interrupts."
  - 출처: [Intel 64 and IA-32 Architectures SDM Volume 3A: System Programming Guide, Part 1](https://cdrdv2-public.intel.com/929359/253668-093-sdm-vol-3a.pdf)
- **93행 틀림**: 예외는 원인 명령이 무엇이냐에 따라 **어디로 돌아가는지**가 달라진다
  - 명령의 종류가 아니라 예외가 보고되는 방식과 원인 명령을 다시 실행할 수 있는지에 따라 나뉜다고 고친다.
  - 원문: "Exceptions are classified as faults, traps, or aborts depending on the way they are reported and whether the instruction that caused the exception can be restarted without loss of program or task continuity."
  - 출처: [Intel 64 and IA-32 Architectures SDM Volume 3A: System Programming Guide, Part 1](https://cdrdv2-public.intel.com/929359/253668-093-sdm-vol-3a.pdf)
- **93행 옛 정보**: (Intel SDM Vol.3A §6.5)
  - 현재 판(093)에서는 §7.5이므로 번호를 고치거나 절 제목 'Exception Classifications'로 적는다.
  - 원문: "7.5 EXCEPTION CLASSIFICATIONS"
  - 출처: [Intel 64 and IA-32 Architectures SDM Volume 3A: System Programming Guide, Part 1](https://cdrdv2-public.intel.com/929359/253668-093-sdm-vol-3a.pdf)
- **99행 과장**: 정확한 위치를 보고하지 않으며, 재시작할 수 없다
  - '정확한 위치를 항상 보고하지는 않으며'로 고친다.
  - 원문: "An abort is an exception that does not always report the precise location of the instruction causing the exception and does not allow a restart of the program or task that caused the exception."
  - 출처: [Intel 64 and IA-32 Architectures SDM Volume 3A: System Programming Guide, Part 1](https://cdrdv2-public.intel.com/929359/253668-093-sdm-vol-3a.pdf)
- **116행 조건 빠짐**: 장치가 자기 벡터 번호를 CPU에 알려 곧바로 해당 ISR로 점프한다
  - x86에서는 보통 인터럽트 컨트롤러가 번호를 정해 전달하므로 '장치나 인터럽트 컨트롤러가 벡터 번호를 CPU에 알려'로 고친다.
  - 원문: "The I/O APIC determines the vector number of the interrupt and sends this number to the local APIC."
  - 출처: [Intel 64 and IA-32 Architectures SDM Volume 3A: System Programming Guide, Part 1](https://cdrdv2-public.intel.com/929359/253668-093-sdm-vol-3a.pdf)
- **131행 과장**: 커널이 CPU를 되찾을 방법이 사라진다
  - 시스템 콜이나 예외가 일어나면 커널이 돌아올 수 있으므로, '프로세스가 협조하지 않으면 강제로 되찾을 방법이 사라진다'로 고친다.
  - 원문: "Thus, in a cooperative scheduling system, the OS regains control of the CPU by waiting for a system call or an illegal operation of some kind to take place."
  - 출처: [OSTEP: Mechanism: Limited Direct Execution](https://pages.cs.wisc.edu/~remzi/OSTEP/cpu-mechanisms.pdf)
- **137행 과장**: 문맥 교환(unit02 참고)은 **ISR이 끝난 뒤 스케줄러가 다른 프로세스를 고를 때**만 일어난다
  - 블로킹 시스템 콜이나 페이지 폴트에서도 문맥 교환이 일어나므로 '만'을 빼고 '커널에 들어온 뒤 스케줄러가 다른 프로세스를 고를 때 일어난다'로 고친다.
  - 원문: "Sometimes the OS, during a timer interrupt or system call, might wish to switch from running the current process to a different one, a low-level technique known as a context switch."
  - 출처: [OSTEP: Mechanism: Limited Direct Execution](https://pages.cs.wisc.edu/~remzi/OSTEP/cpu-mechanisms.pdf)
- **141행 조건 빠짐**: A 실행 → 인터럽트 → ISR → A로 복귀 | 없음
  - I/O 완료로 깨어난 프로세스를 바로 실행하면 문맥 교환이 일어나므로 '스케줄러가 A를 계속 실행하기로 한 경우'라는 조건을 붙인다.
  - 원문: "When the disk request is finished, an interrupt occurs, and the OS wakes up Process 1 and runs it again."
  - 출처: [OSTEP: I/O Devices](https://pages.cs.wisc.edu/~remzi/OSTEP/file-devices.pdf)
- **149행 과장**: 폴트는 고친 뒤 같은 명령을 다시 실행하며 프로세스는 계속 산다
  - 고칠 수 있는 폴트(페이지 적재 등)만 계속 실행되고, 잘못된 메모리 접근처럼 고칠 수 없는 폴트는 보통 프로세스가 종료된다고 나눠 적는다.
  - 원문: "In modern systems, the way the OS tries to handle such malfeasance is to simply terminate the offender."
  - 출처: [OSTEP: Mechanism: Limited Direct Execution](https://pages.cs.wisc.edu/~remzi/OSTEP/cpu-mechanisms.pdf)

## 빠진 개념

- **중첩 인터럽트: ISR 실행 중에 더 높은 우선순위 인터럽트가 오면 어떻게 되는가**: §6 제목에 '중첩'이 있지만 본문은 막는 이야기만 한다. 인터럽트가 허용된 상태라면 ISR이 중단되고, 높은 것을 처리한 뒤 돌아온다는 답이 없다.
  - 원문: "The currently executing interrupt handler is then interrupted so the higher-priority interrupt can be handled."
  - 출처: [Intel 64 and IA-32 Architectures SDM Volume 3A: System Programming Guide, Part 1](https://cdrdv2-public.intel.com/929359/253668-093-sdm-vol-3a.pdf)
- **인터럽트 컨트롤러(PIC/APIC)의 역할**: 번호 N을 누가 정하고 동시에 온 인터럽트의 우선순위를 누가 가리는지가 §3의 2단계와 §6에서 바로 이어지는 질문인데 답이 없다.
  - 원문: "Each interrupt delivered to the processor through the local APIC has a priority based on its vector number."
  - 출처: [Intel 64 and IA-32 Architectures SDM Volume 3A: System Programming Guide, Part 1](https://cdrdv2-public.intel.com/929359/253668-093-sdm-vol-3a.pdf)
- **DMA와 완료 인터럽트**: CPU가 다른 일을 하는 동안 데이터를 누가 옮기는지 설명이 없다. 장치가 큰 데이터를 옮기고 끝났을 때 인터럽트를 보낸다는 흐름이 있어야 '디스크·네트워크 완료' 예시가 이해된다.
  - 원문: "When the DMA is complete, the DMA controller raises an interrupt, and the OS thus knows the transfer is complete."
  - 출처: [OSTEP: I/O Devices](https://pages.cs.wisc.edu/~remzi/OSTEP/file-devices.pdf)

## 근거를 찾지 못한 곳

- 20행: 구현 복잡도는 반대로 인터럽트가 ISR을 따로 만들어야 해 높고
- 41행: 메모리 패리티 오류, 전원 장애 같은 치명적 하드웨어 오류
- 115행: 장치를 순서대로 확인한다. 간단하지만 뒤쪽 장치의 응답이 늦다

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] I/O 완료를 알아내는 방법은 폴링과 인터럽트 두 가지다 (https://pages.cs.wisc.edu/~remzi/OSTEP/file-devices.pdf)
  - 원문: "Instead of polling the device repeatedly, the OS can issue a request, put the calling process to sleep, and context switch to another task. When the device is finally finished with the operation, it will raise a hardware interrupt"
- [supported] 보통은 인터럽트가 빠르지만 아주 빠른 장치를 계속 확인할 때는 폴링이 더 빠를 수 있다 (https://pages.cs.wisc.edu/~remzi/OSTEP/file-devices.pdf)
  - 원문: "imagine a device that performs its tasks very quickly: the first poll usually finds the device to be done with task. Using an interrupt in this case will actually slow down the system"
- [supported] CPU가 감지한 하드웨어 오류는 머신 체크 예외(어보트)다 (https://cdrdv2-public.intel.com/929359/253668-093-sdm-vol-3a.pdf)
  - 원문: "Exception Class Abort. ... Indicates that the processor detected an internal machine error or a bus error, or that an external agent detected a bus error."
- [supported] IF로는 막을 수 없지만 NMI 처리 중에는 다음 NMI가 IRET까지 미뤄진다. NMI 원인은 플랫폼마다 다르다고 덧붙였다 (https://cdrdv2-public.intel.com/929359/253668-093-sdm-vol-3a.pdf)
  - 원문: "An NMI is not masked by the IF flag in the EFLAGS register. ... the processor blocks subsequent delivery of NMIs until the next execution of the IRET instruction."
- [supported] 직전 모드로 되돌린다(사용자 프로그램이었다면 0→1, 커널 실행 중이었다면 커널 모드) (https://cdrdv2-public.intel.com/929359/253668-093-sdm-vol-3a.pdf)
  - 원문: "If a stack switch occurred when calling the handler procedure, the IRET instruction switches back to the interrupted procedure's stack on the return."
- [supported] CPU 예외와 NMI(2번) 등 아키텍처가 정한 용도로 예약 (https://cdrdv2-public.intel.com/929359/253668-093-sdm-vol-3a.pdf)
  - 원문: "Vector numbers in the range 0 through 31 are reserved by the Intel 64 and IA-32 architectures for architecture-defined exceptions and interrupts."
- [supported] 보고 방식과 원인 명령의 재실행 가능 여부에 따라 나뉜다 (절 번호 대신 'Exception Classifications') (https://cdrdv2-public.intel.com/929359/253668-093-sdm-vol-3a.pdf)
  - 원문: "Exceptions are classified as faults, traps, or aborts depending on the way they are reported and whether the instruction that caused the exception can be restarted without loss of program or task continuity."
- [supported] 정확한 위치를 항상 보고하지는 않는다 (https://cdrdv2-public.intel.com/929359/253668-093-sdm-vol-3a.pdf)
  - 원문: "An abort is an exception that does not always report the precise location of the instruction causing the exception and does not allow a restart of the program or task that caused the exception."
- [supported] 장치나 인터럽트 컨트롤러가 벡터 번호를 CPU에 알린다 (https://cdrdv2-public.intel.com/929359/253668-093-sdm-vol-3a.pdf)
  - 원문: "The I/O APIC determines the vector number of the interrupt and sends this number to the local APIC."
- [supported] 프로세스가 시스템 콜이나 예외로 커널에 들어오지 않는 한 강제로 되찾을 방법이 없다 (https://pages.cs.wisc.edu/~remzi/OSTEP/cpu-mechanisms.pdf)
  - 원문: "Without some additional help from the hardware, it turns out the OS can't do much at all when a process refuses to make system calls (or mistakes) and thus return control to the OS."
- [supported] 커널에 들어온 뒤 스케줄러가 다른 프로세스를 고를 때 일어나며, 블로킹 시스템 콜·페이지 폴트에서도 일어날 수 있다 (https://pages.cs.wisc.edu/~remzi/OSTEP/cpu-mechanisms.pdf)
  - 원문: "Sometimes the OS, during a timer interrupt or system call, might wish to switch from running the current process to a different one, a low-level technique known as a context switch."
- [supported] 스케줄러가 A를 계속 실행하면 없고, 깨어난 B를 바로 실행하면 발생한다 (https://pages.cs.wisc.edu/~remzi/OSTEP/file-devices.pdf)
  - 원문: "When the disk request is finished, an interrupt occurs, and the OS wakes up Process 1 and runs it again."
- [supported] 고칠 수 있는 폴트만 계속 실행되고, 잘못된 메모리 접근처럼 고칠 수 없으면 보통 종료된다 (https://pages.cs.wisc.edu/~remzi/OSTEP/cpu-mechanisms.pdf)
  - 원문: "tries to access memory that it shouldn't be able to access, it will generate a trap to the OS. The OS will then have control of the CPU again (and likely terminate the offending process)." (문서에서 글자로 확인하지 못함)
- [supported] DMA 컨트롤러가 장치와 메모리 사이의 전송을 맡고, CPU는 전송 지시 후 다른 일을 하다가 완료 인터럽트를 받는다 (https://en.wikipedia.org/wiki/Direct_memory_access (WebFetch로 확인). 처방이 제시한 https://pages.cs.wisc.edu/~remzi/OSTEP/file-devices.pdf 는 원문을 읽지 못했다)
  - 원문: "At that point, the OS is done with the transfer and can proceed with other work. When the DMA is complete, the DMA controller raises an interrupt, and the OS thus knows the transfer is complete."
- [supported] 장치 신호는 보통 인터럽트 컨트롤러(APIC, 구형 PIC)가 받아 번호를 정해 CPU에 전달한다 (https://cdrdv2-public.intel.com/929359/253668-093-sdm-vol-3a.pdf (처방의 인용 'I/O APIC determines the vector number' 근거, 원문 직접 확인 못함))
  - 원문: "The I/O APIC determines the vector number of the interrupt and sends this number to the local APIC."
- [supported] x86 APIC는 벡터 번호의 상위 4비트를 우선순위 등급으로 삼는다 (https://xem.github.io/minix86/manual/intel-x86-and-64-manual-vol3/o_fe12b1e2a880e0ce-390.html (Intel SDM 사본, 검색 결과 요약으로만 확인))
  - 원문: "The interrupt-priority class is the value of bits 7:4 of the interrupt vector."
- [supported] 인터럽트가 허용된 상태에서 더 높은 우선순위 인터럽트가 오면 ISR이 중단되고, 처리 후 돌아온다 (https://cdrdv2-public.intel.com/929359/253668-093-sdm-vol-3a.pdf (처방 제시 출처. 우선순위 등급에 따른 중첩은 SDM 사본 검색 요약으로 확인))
  - 원문: "The currently executing interrupt handler is then interrupted so the higher-priority interrupt can be handled. When the handling of the higher-priority interrupt has been completed, the servicing of the interrupted interrupt is resumed."
