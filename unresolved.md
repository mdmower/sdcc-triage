# Analyzed, not fixed

The problem is reproduced or located, and the fork does not have a patch for it. What is known, and what a fix would involve, is stated in the entry.

| Ticket | Entry | Recommended action | Evidence |
|---|---|---|---|
| [bugs #2943](https://sourceforge.net/p/sdcc/bugs/2943/) | [stm8: .area has arbitrary bytes as its name after #pragma save, codeseg, and restore (use after free)](tickets/bugs/2943.md) | Keep open. Stop freeing the old name in the ports' pragma handlers, or duplicate both names in cloneOptions. | tested, r17322 |
| [bugs #3107](https://sourceforge.net/p/sdcc/bugs/3107/) | [--debug with lospre: the line symbol of a statement is defined again at another statement with the same expression](tickets/bugs/3107.md) | Keep open. In split_edge (src/SDCClospre.hpp), set the location of the new iCode from the place where it is inserted. | tested, r17322 |
| [bugs #3481](https://sourceforge.net/p/sdcc/bugs/3481/) | [Internal error for a call with arguments to a function declared without a prototype](tickets/bugs/3481.md) | Keep open. Choose between full support, together with feature request #450, and an ordinary error message. | tested, r17158 |
| [bugs #3744](https://sourceforge.net/p/sdcc/bugs/3744/) | [The assemblers of the official Win64 builds crash on source lines that give a q error](tickets/bugs/3744.md) | Keep open. Run the ticket's file with a current official Win64 build, and compare its toolchain with one that builds a working binary. | tested, r17176 |
| [bugs #3920](https://sourceforge.net/p/sdcc/bugs/3920/) | [Ascon tests: four implementations still fail on stm8, and two guards disable cases that pass](tickets/bugs/3920.md) | Keep open. Four implementations still fail on stm8. Recheck the guards for opt32_lowsize on stm8 and for AEAD bi8 on z80. | tested, r17176 |
| [bugs #4034](https://sourceforge.net/p/sdcc/bugs/4034/) | [stm8: SIGSEGV in the DWARF writer for --c1mode with --debug and --out-fmt-elf](tickets/bugs/4034.md) | Keep open. Decide what --debug does in --c1mode, then open the debug file there or add a test to the DWARF writer. | tested, r17158 |
| [bugs #4272](https://sourceforge.net/p/sdcc/bugs/4272/) | [sdld: lklibr.c does not compile without INDEXLIB, because fndsym is declared with char * and defined with const char *](tickets/bugs/4272.md) | Review the ticket's patch, which was not compiled for this report. Upstream's makefile and project file always define INDEXLIB. | tested, r17322 |
