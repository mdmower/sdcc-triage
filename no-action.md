# No action recommended

The behavior reported in the ticket is correct, or the request conflicts with the C standard or with the behavior described in SDCC's documentation. The reason is given in the entry.

| Ticket | Entry | Recommended action | Evidence |
|---|---|---|---|
| [bugs #2536](https://sourceforge.net/p/sdcc/bugs/2536/) | [Error 66 for an array whose size expression (0x1P2 > 10) is zero](tickets/bugs/2536.md) | Close. Keep SKIP_HEXDOUBLE in p99-conformance.c, or change the comparison there to (0x1P2 > 3). | tested, r17176 |
| [bugs #3435](https://sourceforge.net/p/sdcc/bugs/3435/) | [mcs51: a write through a __data pointer with the constant value 0xB0 does not reach P3](tickets/bugs/3435.md) | Close, as the reporter asks in the last comment. Consider a warning for constants above 0x7F cast to __data pointers. | tested, r17176 |
| [bugs #4064](https://sourceforge.net/p/sdcc/bugs/4064/) | [Arguments of an inline function are not in the parameter registers when its body reads them only in assembler code](tickets/bugs/4064.md) | Close as not a bug, as comment 1 explains. Consider a warning or a manual sentence for assembler code in inline functions. | tested, r17322 |
