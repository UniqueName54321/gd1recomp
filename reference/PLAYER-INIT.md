# PlayerObject creation and initial scene wiring

The player fixture recovers two RobTop functions and verifies their complete
original executable spans, with the in-symbol literal pools included:

| Function | Original Thumb entry (code address) | Exact bytes |
| --- | ---: | ---: |
| `PlayerObject::create(int, cocos2d::CCLayer*)` | `0x1b28b8` | 136 |
| `PlayerObject::init(int, cocos2d::CCLayer*)` | `0x1b2940` | 2,564 |

## Control flow and ownership

- The factory value-initializes a `0x448`-byte object. GCC emits a zero fill
  over the first `0x442` bytes before calling the constructor; the six bytes
  of tail padding are not included. Successful init enters the Cocos
  autorelease pool. Failure calls the deleting destructor, then returns null.
- Init clamps the icon number to 1–13 and computes the names for both
  sprite frames before calling the base initializer. If `GameObject::init`
  rejects the primary frame, init returns false before touching either
  layer, creating sprites or creating effects.
- A supplied layer is used for effects and clears the jump-count flag at
  `+0x356`. A null argument obtains `GameManager::getPlayLayer()` and then
  `PlayLayer::getGameLayer()` (without an extra null guard), and sets that flag.
  The chosen pointer is stored at `+0x410`; this method does not retain it.
- The primary cube sprite is added to the player at z=1 and the secondary
  sprite to that cube at z=-1, with its position converted into the primary
  sprite's coordinate system. The ship sprite is added at z=2 and initially
  hidden. The player itself uses the shared zero texture rectangle.
- Motion and jump/death flags are initialized before the effects. Six
  particle systems are created and attached to the chosen layer: three
  free-position drag systems at z=-1, a grouped ship trail and two grouped
  landing bursts at z=1. All six are stopped initially. The two ship systems
  receive distinct speed, size, position variance and start/end colour
  settings. The motion streak is added at z=0, uses additive blending, and
  is deactivated after creation.
- The source layout is partial. Unidentified fields at `+0x31c` and
  `+0x388` are only named by their offsets; the init writes zero to both.

## Matching and checks

This unit uses the pinned GCC 4.4.3 Thumb/ARMv5TE deferred-stack and XScale
tuning profile. The XScale tuning reproduces the original halfword+byte
copies for the by-value RGB arguments; it does not require a different
instruction set. The compiler-only synthetic factory ABI constructor is
discarded as a whole section. The constructor reference resolves to its
original address for the isolated byte comparison.

Verification links the original addresses of stripped zero-point and
zero-rectangle objects as address-only references, checks the source
strings and RGB constant against their original read-only bytes, and
does not bundle engine/assets. The differential harness itself mocks
Cocos object allocation, base init, sprite/particle creation and node
operations; both player methods execute as ARM code, as do the RGB and
float helpers the init calls. Seven cases exercise explicit/fallback
layer, both frame clamps, base failure, factory autorelease and factory
deletion. This validates the calling sequence, graph, sentinel object
writes, and checked engine arguments, not an independently rendered game.
