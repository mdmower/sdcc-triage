# Problems without a ticket and without a patch

Problems found during this work that do not have SourceForge tickets and that the fork does not fix. The entries have reproducers. The problems without a ticket that the fork fixes are the `local` entries of the three fix categories.

| Ticket | Entry | Recommended action | Evidence |
|---|---|---|---|
| local 0015 | [Since r17205, the install rule of device/lib does not copy the mcs51 libraries for --stack-auto](tickets/local/0015.md) | Iterate over ALLPORTS in install and installdirs of device/lib/Makefile.in, or move the stack-auto names to RELPORTS. | tested, r17228 |
| local 0016 | [mcs51 --xstack: the result of a call in r0 is overwritten when one register is restored from the external stack](tickets/local/0016.md) | In unsaveRegisters(), keep r0 in the branch for one register when the result of the call is in r0. | tested, r17228 |
| local 0053 | [stm8: genCopyStack() reads padding bytes that init_stackop() does not write, and the code for a stack copy depends on them](tickets/local/0053.md) | Make the overlap test at line 1780 of src/stm8/gen.c read stack offsets from aopu.bytes[] and not aopu.stk_off. | tested, r17505 |
| local 0054 | [ucsim for Windows: while the simulation is stopped, commands on a socket or on the Windows console are read up to 100 ms late](tickets/local/0054.md) | In fwio.cc, replace the 100 ms sleep with one wait on the console handle and the sockets that ends when input arrives. | read, r17505 |
| local 0055 | [ucsim: cl_f::write() writes sockets one byte per call without TCP_NODELAY, and a command on a socket console takes more than 40 ms](tickets/local/0055.md) | Make cl_f::write() pass the text for a socket to one write() call, or set TCP_NODELAY on the sockets that srv_accept() accepts. | tested, r17322 |
