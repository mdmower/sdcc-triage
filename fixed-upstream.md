# Already fixed in trunk

The behavior reported in the ticket does not occur in trunk. The revision in which it was fixed is given in the entry when that revision was identified.

| Ticket | Entry | Recommended action | Evidence |
|---|---|---|---|
| [bugs #2287](https://sourceforge.net/p/sdcc/bugs/2287/) | [mcs51 --stack-auto: missing stores to a global in static inline functions that read a va_list](tickets/bugs/2287.md) | Close as fixed. The check that r17306 enabled passes with r17322 on Linux for mcs51 with --stack-auto. The revision is not identified. | tested, r17322 |
| [bugs #3288](https://sourceforge.net/p/sdcc/bugs/3288/) | [The build prints that makeinfo is missing, and configure does not check for it](tickets/bugs/3288.md) | Close with bug #3192, because on r17176 the build and the installation complete without makeinfo. The revision is not identified. | tested, r17176 |
| [bugs #3337](https://sourceforge.net/p/sdcc/bugs/3337/) | [sdcdb ends with a segmentation fault at break main for a z80 program](tickets/bugs/3337.md) | Close as fixed in r14664, the fix for bug #3529. Upstream closed bug #3270, the same crash for mcs51, as a duplicate of #3529. | tested, r17176 |
| [bugs #3490](https://sourceforge.net/p/sdcc/bugs/3490/) | [--peep-asm: a #line directive that sdcpp writes inside an __asm block is passed to the assembler](tickets/bugs/3490.md) | Close as fixed in r13750, which also fixed bug #3493. | tested, r17322 |
| [bugs #3674](https://sourceforge.net/p/sdcc/bugs/3674/) | [--std-sdccXX: explicit cast on a variable argument is ignored unless its operand is a variable](tickets/bugs/3674.md) | Close as fixed in r17313, which applied a variant of the patch. | tested, r17322 |
| [bugs #3957](https://sourceforge.net/p/sdcc/bugs/3957/) | [_Optional: warning 355 for a dereference after a null test when a non-null pointer is stored through a possible alias in between](tickets/bugs/3957.md) | Close as fixed in r17285. Comments 5 to 8 explain the warning that remains for the ticket's rachel. | tested, r17322 |
| [bugs #4167](https://sourceforge.net/p/sdcc/bugs/4167/) | [_Optional: warning 355 when a pointer member is assigned conditionally, tested for null again, and then dereferenced](tickets/bugs/4167.md) | Close as fixed in r17285, the fix for bug #3957. Consider adding the ticket's sample to valdiag as a test. | tested, r17322 |
| [feature-requests #300](https://sourceforge.net/p/sdcc/feature-requests/300/) | [Warning 178 for an integer that is added to a pointer to void](tickets/feature-requests/300.md) | Close as fixed in r16829, the fix for bug #4056. | tested, r17228 |
