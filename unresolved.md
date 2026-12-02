# Analyzed, not fixed

The problem is reproduced or located, and the fork does not have a patch for it. What is known, and what a fix would involve, is stated in the entry.

| Ticket | Entry | Recommended action | Evidence |
|---|---|---|---|
| [bugs #3481](https://sourceforge.net/p/sdcc/bugs/3481/) | [Internal error for a call with arguments to a function declared without a prototype](tickets/bugs/3481.md) | Keep open. Choose between full support, together with feature request #450, and an ordinary error message. | tested, r17158 |
| [bugs #3744](https://sourceforge.net/p/sdcc/bugs/3744/) | [The assemblers of the official Win64 builds crash on source lines that give a q error](tickets/bugs/3744.md) | Keep open. Run the ticket's file with a current official Win64 build, and compare its toolchain with one that builds a working binary. | tested, r17176 |
| [bugs #3920](https://sourceforge.net/p/sdcc/bugs/3920/) | [Ascon tests: four implementations still fail on stm8, and two guards disable cases that pass](tickets/bugs/3920.md) | Keep open. Four implementations still fail on stm8. Recheck the guards for opt32_lowsize on stm8 and for AEAD bi8 on z80. | tested, r17176 |
| [bugs #4034](https://sourceforge.net/p/sdcc/bugs/4034/) | [stm8: SIGSEGV in the DWARF writer for --c1mode with --debug and --out-fmt-elf](tickets/bugs/4034.md) | Keep open. Decide what --debug does in --c1mode, then open the debug file there or add a test to the DWARF writer. | tested, r17158 |
| [bugs #4261](https://sourceforge.net/p/sdcc/bugs/4261/) | [mcs51 --stack-auto: a bool cast result is allocated to a general-purpose register that other values use, and a call gets a wrong argument](tickets/bugs/4261.md) | Keep open. Test the ticket's patch to the CAST case of serialRegAssign. It was not applied or tested for this report. | tested, r17322 |
| [bugs #4272](https://sourceforge.net/p/sdcc/bugs/4272/) | [sdld: lklibr.c does not compile without INDEXLIB, because fndsym is declared with char * and defined with const char *](tickets/bugs/4272.md) | Review the ticket's patch, which was not compiled for this report. Upstream's makefile and project file always define INDEXLIB. | tested, r17322 |
| [bugs #4273](https://sourceforge.net/p/sdcc/bugs/4273/) | [Assertion in optimizeNarrowOpNet of SDCCgenconstprop.cc for a signed char member that is changed through a pointer, for z80 and stm8](tickets/bugs/4273.md) | Keep open. Find the pass that leaves the key of a removed iCode in OP_USES of an iTemp. | tested, r17322 |
