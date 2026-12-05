# PlayLayer tint and mask-animation functions

Three original-address relinked functions match the complete original symbol
spans, including the conditional jumps and in-symbol literal pools:

| Function | Original start (Thumb bit cleared) | Matched bytes |
| --- | ---: | ---: |
| `PlayLayer::tintBackground(cocos2d::_ccColor3B, float)` | `0x198a78` | 160/160 |
| `PlayLayer::tintGround(cocos2d::_ccColor3B, float)` | `0x198b18` | 360/360 |
| `PlayLayer::animateOutGround(bool)` | `0x199fc8` | 644/644 |

The unchanged GCC 4.4.3 Thumb ARMv5TE PIC/O0 scene profile emits an extra
base-plus-index address computation before the two-byte component of both
three-byte RGB stores. This changes six bytes in each tint method, with the
remaining span unchanged. Using the same typed assignment and adding only
`-mtune=xscale` for the helper compilation unit gives the original indexed
halfword store followed by the remaining address computation and byte store.
`-march=armv5te` and soft-float ABI are unchanged. The unmodified default
profile also matches the mask-animation function, and the XScale tuning
preserves that match. No raw bytes, hand patching or byte masks are used. The
callback member pointer uses the existing fixture's original-address GOT
relocation and zero this-adjustment.

The harness compares two ARM runs with controlled Cocos doubles. It checks
three-byte color updates without overwriting the next byte, immediate setter
vs. timed action selection (including nonpositive and NaN durations), tag
handling, mask geometry, sequence order and callback binding. It does not
start or link a production Cocos renderer. See
[the differential run and negative control](init-helpers-arm-cases.txt).
