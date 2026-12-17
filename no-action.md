# No action recommended

The behavior reported in the ticket is correct, or the request conflicts with the C standard or with the behavior described in SDCC's documentation. The reason is given in the entry.

| Ticket | Entry | Recommended action | Evidence |
|---|---|---|---|
| [bugs #2536](https://sourceforge.net/p/sdcc/bugs/2536/) | [Error 66 for an array whose size expression (0x1P2 > 10) is zero](tickets/bugs/2536.md) | Close. Keep SKIP_HEXDOUBLE in p99-conformance.c, or change the comparison there to (0x1P2 > 3). | tested, r17176 |
| [bugs #3435](https://sourceforge.net/p/sdcc/bugs/3435/) | [mcs51: a write through a __data pointer with the constant value 0xB0 does not reach P3](tickets/bugs/3435.md) | Close, as the reporter asks in the last comment. Consider a warning for constants above 0x7F cast to __data pointers. | tested, r17176 |
| [bugs #4341](https://sourceforge.net/p/sdcc/bugs/4341/) | [mcs51: wrong products and quotients with --int-long-reent and a library that was not compiled with --stack-auto](tickets/bugs/4341.md) | Close as documented behavior. --int-long-reent needs support routines that were compiled with --stack-auto. | tested, r17505 |
