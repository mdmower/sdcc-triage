# Problems without a ticket and without a patch

Problems found during this work that do not have SourceForge tickets and that the fork does not fix. The entries have reproducers. The problems without a ticket that the fork fixes are the `local` entries of the three fix categories.

| Ticket | Entry | Recommended action | Evidence |
|---|---|---|---|
| local 0015 | [Since r17205, the install rule of device/lib does not copy the mcs51 libraries for --stack-auto](tickets/local/0015.md) | Iterate over ALLPORTS in install and installdirs of device/lib/Makefile.in, or move the stack-auto names to RELPORTS. | tested, r17228 |
| local 0016 | [mcs51 --xstack: the result of a call in r0 is overwritten when one register is restored from the external stack](tickets/local/0016.md) | In unsaveRegisters(), keep r0 in the branch for one register when the result of the call is in r0. | tested, r17228 |
| local 0045 | [&, \|, and ^ of a signed int or long object and an unsigned constant of the same size have a signed type ((vi & 0xff00u) >> 8 is 0xffff)](tickets/local/0045.md) | After the patches of local 0031, let syncLitSignedness() change a literal of int size or larger only from signed to unsigned. | tested, r17228 |
