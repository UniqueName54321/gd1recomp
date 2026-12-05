# PlayLayer reset and practice transitions

The pinned ARM/Thumb binary distinguishes starting an attempt, resetting the
whole run, and switching practice mode. [The reset matching TU](../src/play_reset.cpp)
contains five new byte-exact C++ functions; it calls the previously matched `stopCameraShake` from the accessor bundle. Its [ABI views](../src/play_reset_abi.h)
are deliberately partial and must not be linked as substitutes for a real
Cocos engine. Addresses below are original ELF virtual addresses with the Thumb
bit cleared.

| Function | Address | Matched bytes |
|---|---:|---:|
| `xComp(const void*, const void*)` | `0x1936e8` | 92 |
| `PlayLayer::stopCameraShake()` | `0x1963f0` | 18 |
| `PlayLayer::fullReset()` | `0x19ab6c` | 252 |
| `PlayLayer::resetLevel()` | `0x19ac68` | 1,252 |
| `PlayLayer::updateAttempts()` | `0x19b14c` | 284 |
| `PlayLayer::togglePracticeMode(bool)` | `0x19b268` | 264 |

## Whole-run reset and attempt text

`fullReset` first captures the window size (`19ab7e`). It clears elapsed time,
attempts and jumps (fields `+0x250/+0x248/+0x24c`), and sets the one-shot
start/reset flag at `+0x227`. If practice is enabled (`+0x215`), it disables
practice and lets that path reset the level; otherwise it calls `resetLevel`
directly (`19abb8/19abc2`). Afterwards it positions the attempt label at
`(cameraX+width/2, cameraY+height/2+125)` using the now-current camera fields and
the window size captured before resetting. The label belongs to the scene graph;
the reset does not replace or retain it.

`updateAttempts` increments the run's attempt counter, formats
`"Attempt %i"`, and passes the temporary string's C text to the label's
virtual setter (`19b174..19b1a2`). It always acquires window size; after attempt
1 it moves the label to the same position as `fullReset` but 50 units farther
right (`19b1be..19b240`). This counter is distinct from the saved level attempt
count and the aggregate stats counter.

## Per-attempt reset

1. Clear audio-paused state; re-enable menu input, stop the camera shake
   (`+0x1d8`), set active enter effect 1, and stop root actions tagged 0 and 1.
   Clear both camera tween flags, disable glitter, copy `+0x227` to the movement
   flag `+0x1b5`, and clear movement freeze `+0x1b4`
   (`19ac7a..19ace0`).
2. Iterate the parsed-object list `+0x19c`; invoke each object's virtual
   reset (slot `+0x1b8`) and enter-effect setter (slot `+0x25c`, value 1).
   Reset the audio-effect state and the player object, then hide the flight
   ground immediately (`19acf6..19ad78`).
3. Release and null the prior working spawn queue `+0x198` if present. Create
   and retain a replacement, append the elements of baseline trigger list
   `+0x194`, and sort the replacement's underlying pointer storage via
   `qsort` (`19ad92..19ae44`). The baseline trigger list is not reordered.
   The `xComp` comparator reads virtual spawn X (slot `+0x250`), truncates
   each position individually to `int`, then subtracts second from first.
   Fractional spawn positions can therefore compare equal. Preserve the
   actual comparator/call, not a floating-point stable-sort substitute.
4. Derive initial camera Y from player Y minus window height plus 90.
   Refresh camera and visibility, clear the one-shot `+0x227` flag, apply the
   settings' initial background/ground colors immediately, then restore the
   last checkpoint and refresh camera and visibility a second time
   (`19ae54..19af70`).
5. Update the attempt label, increment aggregate stat key `"2"`, then
   increment the persistent level attempt count through virtual getters and
   setters (`19af78..19afca`).
6. Keep practice music undisturbed when practice mode is enabled **and** there
   is no start marker. Otherwise read current player X. For X > 0, start the
   level track if needed, seek to `X/311.580108642578125f`, and resume. For
   X <= 0, start the level track if it is silent or rewind the playing track
   (`19afce..19b120`). The positive-X path intentionally reads the player's
   position again before the seek.

## Practice mode switch

Calling `togglePracticeMode` with the existing value returns immediately.
Otherwise it saves the new mode and toggles the checkpoint menu. When disabling
practice, it removes checkpoints until the array is empty, starts the level's
normal track, sets the one-shot reset flag, and resets the level. When enabling
practice without a start marker, it pauses music and plays
`StayInsideMe.mp3` on a loop. A start marker suppresses that switch, not the menu
update. The disabling path restarts the normal song and resets even when there
were no checkpoints to remove.

## Matching and verification

The reset TU uses GCC 4.4.3 targeting ARMv5TE/Thumb with `-mtune=xscale` and
`-fstack-protector --param ssp-buffer-size=4096`. XScale tuning recovers inline
RGB aggregate copies; the stack-protector allocation mode reproduces local and
temporary stack order without inserting stack guards in these functions. Without
that mode, the two Cocos geometry temporary slots swap in `fullReset` and
`updateAttempts`, and eight local/aggregate slots differ in `resetLevel`.
An explicit unchanged-practice early return reproduces the exact branch and
epilogue layout. Constants and the external libc sort call are linked at their
APK addresses; no instruction bytes are inserted manually.
