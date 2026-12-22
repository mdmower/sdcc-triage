# Already fixed in trunk

The behavior reported in the ticket does not occur in trunk. The revision in which it was fixed is given in the entry when that revision was identified.

| Ticket | Entry | Recommended action | Evidence |
|---|---|---|---|
| [bugs #2287](https://sourceforge.net/p/sdcc/bugs/2287/) | [mcs51 --stack-auto: missing stores to a global in static inline functions that read a va_list](tickets/bugs/2287.md) | Close as fixed. The check that r17306 enabled passes with r17322 on Linux for mcs51 with --stack-auto. The revision is not identified. | tested, r17322 |
| [bugs #3288](https://sourceforge.net/p/sdcc/bugs/3288/) | [The build prints that makeinfo is missing, and configure does not check for it](tickets/bugs/3288.md) | Close with bug #3192, because on r17176 the build and the installation complete without makeinfo. The revision is not identified. | tested, r17176 |
| [bugs #3490](https://sourceforge.net/p/sdcc/bugs/3490/) | [--peep-asm: a #line directive that sdcpp writes inside an __asm block is passed to the assembler](tickets/bugs/3490.md) | Close as fixed in r13750, which also fixed bug #3493. | tested, r17322 |
| [bugs #3857](https://sourceforge.net/p/sdcc/bugs/3857/) | [Struct assignments from a conditional expression whose third operand is *f () get wrong bytes](tickets/bugs/3857.md) | Close as fixed in r17387, the fix for bug #4131. | tested, r17505 |
| [bugs #4156](https://sourceforge.net/p/sdcc/bugs/4156/) | [A read through a pointer to volatile is replaced by the value stored through it just before](tickets/bugs/4156.md) | Close as fixed in r17505, the fix for bug #4298. | tested, r17505 |
| [bugs #4163](https://sourceforge.net/p/sdcc/bugs/4163/) | [Struct initializers that are conditional expressions with operands of the form *p get wrong bytes](tickets/bugs/4163.md) | Close as fixed in r17387, the fix for bug #4131. | tested, r17505 |
| [bugs #4167](https://sourceforge.net/p/sdcc/bugs/4167/) | [_Optional: warning 355 when a pointer member is assigned conditionally, tested for null again, and then dereferenced](tickets/bugs/4167.md) | Close as fixed in r17285, the fix for bug #3957. Consider adding the ticket's sample to valdiag as a test. | tested, r17322 |
| [bugs #4287](https://sourceforge.net/p/sdcc/bugs/4287/) | [z80: Unbalanced stack error for an argument that is the xor of a 64-bit value with itself](tickets/bugs/4287.md) | Close as fixed in r17341, the fix for bug #4286. The test bug-4287.c is still disabled in r17505. | tested, r17505 |
| [bugs #4349](https://sourceforge.net/p/sdcc/bugs/4349/) | [A compound literal in the statement of an if without braces is initialized before the condition is tested](tickets/bugs/4349.md) | Close as fixed in r17567 after a fix for line 225 of bug-4349.c on mcs51. Comments 13 and 14 have patches for it. | tested, r17630 |
