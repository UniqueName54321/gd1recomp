# Final gameplay cleanup: gravity-flip compiler experiments

The shipping C++ for `PlayerObject::flipGravity(bool)` is unchanged from
Milestone 5. Its rebuilt span is 1,144 bytes and the same 14 bytes still
differ. The mismatching offsets in the original analysis are relative to
the symbol at `0x1b55c8`; each mismatch is a stack displacement, not a
different operation or branch. All five ARM flip cases still pass.

The reference gives the four point temporaries SP offsets 112, 80, 48, and
16. Named RGB locals in mutually exclusive branches give GCC 4.4.3
permission to share a color slot: the point temporaries wind up four bytes
higher and the two color objects share the warm color's SP+148 slot. The
reference uses SP+148 and SP+144 separately.

| Source shape under the deferred-allocation compiler profile | Linked span | Byte positions differing across common span |
| --- | ---: | ---: |
| Existing named locals in sibling branches | 1144 | 14 |
| Replace both named RGB locals with returned temporaries | 1152 | 330 |
| Declare both locals together and assign in branches | 1152 | 395 |
| Reverse the declaration order of the two parent-scope locals | 1152 | 330 |
| Store both colors in a nested aggregate | 1144 | 232 |
| Bind both results to const references | 1208 | 389 |
| Separate named scopes with labels and explicit jumps | 1152 | 436 |
| Return a color via scoped expression temporaries | 1184 | 411 |

GCC's separate-slot variants tend to lower one 3-byte aggregate copy to
`memcpy` rather than the reference's halfword-plus-byte copy. Distinct
ABI-compatible tagged colors were also tried, including packed and
`may_alias` forms, and did not improve the span. The same copy-lowering
difference appears in the new level-settings decoder. No generated
instruction was edited or replaced. Keeping the best verified C++ and
moving to level reconstruction was preferable to forcing a code match.
