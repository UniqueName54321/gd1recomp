# Milestone 14: GameObject initialization and specialized construction

This milestone follows a Geometry Dash 1.0 object from its numeric record
and sprite-frame selection through allocation, classification, collision
setup and presentation. It also verifies standalone frame-driven setup,
which is not equivalent to the serialized numeric path.

- [Initialization and ownership](../reference/OBJECT-INIT.md): GameObject
  base and complete construction, destructor variants, retained glow and
  particle cleanup, definition bypass, randomized pit art and frame
  rejection.
- [Numeric and frame setup](../reference/OBJECT-SETUP.md): distinct type
  and flag rules for solids, spikes, pits, decorations, pads, rings, and
  portals; editor-mode effect suppression.
- [Transforms and hitboxes](../reference/OBJECT-TRANSFORMS.md): ordered
  collision multipliers, forced dimensions, sprite flips and rotation,
  particle-space offsets, and retained glow sprites.
- [Specialized construction](../reference/OBJECT-SPECIAL.md): RingObject
  factory, lifetime, activation and ring pulses, plus the directly
  invoked circle-wave lifecycle and setup. EndPortal methods matched
  earlier are retained unchanged.
- [Object flow](../reference/OBJECT-FLOW.md): case-sensitive ring factory
  selection, round-tripping numeric keys and frame names, parsed
  transforms, collision and reset behavior, and the original parser's
  unchecked factory-failure boundary. A missing frame that the sprite
  loader rejects can lead to an attempted null object read. The matching
  source does not silently substitute a default or add a guard.

All 403 exact v0.2.0 symbol rows and eight independently verified stripped
helpers are preserved. There are **437 tracked exact rows**. RobTop
coverage is **81,550 / 352,222 attributed executable bytes (23.15%)**,
up by 6,614 bytes, at 419 exact game entries. The other seven new
matches are circle-wave routines (1,056 bytes) which remain unattributed
under the unchanged ownership rules. Switch tables are checked as
non-executable data; no copied instructions or assembly patches earn
coverage.

## Verification

The clean-checkout gate runs **669 ARM differential cases**: all 458
from v0.2.0 plus 211 in this milestone. The new cases include six
initialization/lifetime, 134 setup, 31 transform/glow, 14 ring
presentation, seven wave, and 19 integrated object-flow cases. It also
runs the nine tracker tests and static initializer verifier and
reproduces both progress reports and all tracked/stripped match rosters.

The tests compare the original and independently compiled ARM code
with controlled Cocos, allocator, and graphics dependencies. They
don't claim on-device playback or use actual sprite art. No game APK,
assets, extracted executable, raw instruction dumps or bulk decompiler
exports have been added to the repository. Both existing release tags
remain unchanged.
