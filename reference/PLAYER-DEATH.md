# Player death and restart boundary

The three matched entry points have distinct jobs. Each ABI field offset below
is relative to the receiver; names for fields are provisional.

| Function | Original instruction/literal span | Verified |
| --- | --- | --- |
| `PlayerObject::playerDestroyed()` | `0x1b516c..0x1b53c0` | 596/596 bytes |
| `PlayerObject::resetObject()` | `0x1b4d98..0x1b4ff8` | 608/608 bytes |
| `PlayLayer::destroyPlayer()` | `0x19a304..0x19a5d4` | 720/720 bytes |

- **Layer death:** Return early if the player is locked or layer death is
  already in progress. Before setting the death latch at `+0x1b4`, level IDs
  1 and 3 can show their respective tutorial hints after more than one
  attempt if enabled and the corresponding jump was not made. Call
  `playerDestroyed`, stop background music only outside practice mode,
  play the death effect, and queue `resetLevel` after one second. A start
  marker suppresses progress saving. Otherwise truncate
  `playerX / endPortalX * 100.0f` to an integer, save it with the practice
  flag, and report it only for level type 1.
- **Player death:** If the checkpoint timer at `+0x35c` is nonzero, call the
  current layer's `removeLastCheckpoint` and clear the timer. Set the dead
  flag at `+0x3ce`, stop rotation/trailing particles, clear the touched
  object, and turn off the ghost effect. Fade out via action tag 2.
  Attach an auto-removing grouped explosion at the player's current
  position and color, plus a circle wave at the same position.
- **Object reset:** Set the reset-in-progress flag at `+0x350` while
  resetting state. This includes the checkpoint timer, saved position,
  last portal, lock, collision/input state, vertical velocity, gravity,
  flight, rotation and dead flag. Reset position from the active layer's
  start point. Cancel the death fade and restore full opacity. When the
  layer exists and does not request a clean reset, blink then show, and
  queue four `spawnCircle` callbacks spaced 0.1 seconds apart, starting
  at zero. Reset the streak and touched object before dropping the
  reset-in-progress flag.

The normal pinned GCC 4.4.3 Thumb ARMv5TE PIC/O0 profile with the
deferred-stack-layout flag matches these three routines; `-mtune=xscale`
also preserves the matches. The source's callback casts preserve zero
receiver adjustment. The placer resolves the original member-function
GOT references, two short asset-name literals, the stripped RGB-to-float
conversion call, and the address of the original default point. These
fixtures neither include the original assets nor implement their renderer.
