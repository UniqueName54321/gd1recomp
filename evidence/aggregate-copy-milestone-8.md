# Closing the two aggregate-copy holdouts

The pinned Android NDK GCC 4.4.3 reaches exact matches for
`PlayerObject::flipGravity(bool)` (1,144 bytes) and
`LevelSettingsObject::objectFromString(std::string)` (832 bytes) when
retaining the deferred-stack profile, selecting `-mtune=xscale`, and
passing the RGB factory result directly to each by-value receiver.
Keep `-march=armv5te`, soft float, Thumb, and `-O0` unchanged.
No instruction was patched or imported.

| Function | Source/profile | Original/rebuilt span | Result |
| --- | --- | ---: | --- |
| `flipGravity` | Named branch-local colors, old tune | 1144/1144 | 14 differing stack-displacement bytes |
| `flipGravity` | Named branch-local colors, XScale tune | 1144/1144 | Same 14 differences |
| `flipGravity` | Direct RGB expressions, old tune | 1144/1152 | Separate slots, but one copy becomes `memcpy` |
| `flipGravity` | Direct RGB expressions, XScale tune | 1144/1144 | Exact |
| `LevelSettingsObject::objectFromString` | Named ground color, old tune | 832/840 | Ground copy becomes `memcpy`; virtual dispatch is loaded after evaluating the RGB factory |
| `LevelSettingsObject::objectFromString` | Direct ground expression, old tune | 832/840 | Dispatch order matches, but ground copy still becomes `memcpy` |
| `LevelSettingsObject::objectFromString` | Named ground color, XScale tune | 832/832 | Copy lowering matches; dispatch order does not |
| `LevelSettingsObject::objectFromString` | Direct ground expression, XScale tune | 832/832 | Exact |

For gravity, the direct expressions produce separate compiler-generated
argument slots at SP+148 and SP+144 without introducing named locals
that GCC can merge across sibling branches. For level settings, the direct
by-value virtual call also puts the dispatch lookup before the factory call
and preserves the distinct SP+92 and SP+88 argument slots. The XScale
tuning profile emits the original halfword-and-byte copies in both cases,
rather than lowering the second three-byte copy to a library call.
The difference is observed in generated code; it does not imply an
XScale-only instruction was required.

Tuning the whole level translation unit preserved every other existing
function match in that unit. Tuning the whole gameplay unit did not:
`PlayerObject::updateJump`, `PlayLayer::update`, `PlayLayer::addToSection`,
`PlayerObject::updateShipRotation`, and `PlayLayer::removeLastCheckpoint`
must keep their existing compiler profile. Select only the complete
compiler-emitted `flipGravity` function from the tuned gameplay assembly,
including its own literal pools, for the matching fixture.

Earlier unsuccessful probes included local and typedef alignment
qualifiers, temporary reference/cast binding, wrapper aggregates, and
changes to GCC stack/allocation and aliasing flags. They are not production
code. The historical [Milestone 6 investigation](flip-gravity-milestone-6.md)
records the old 14-offset baseline.
