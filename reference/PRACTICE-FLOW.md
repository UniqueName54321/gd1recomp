# Practice checkpoint flow

This map describes the pinned Geometry Dash 1.0 ARM executable. Addresses are
ELF virtual addresses with the Thumb bit cleared. The practice integration
harness runs the original and rebuilt code against the same controlled Cocos
state; it does not claim Android playback, real audio timing, or on-disk writes.

| Entry | Address | Original bytes | Role |
|---|---:|---:|---|
| `PlayLayer::createCheckpoint` | `0x19a7b4` | 328 | Capture player and scene state, construct marker |
| `PlayLayer::storeCheckpoint` | `0x19a8fc` | 54 | Append checkpoint and insert marker into a section |
| `PlayLayer::markCheckpoint` | `0x19a934` | 96 | Suppress marks for a dead player; capture, store, activate |
| `PlayLayer::loadLastCheckpoint` | `0x19a994` | 300 | Restore the latest checkpoint when the array is nonempty |
| `PlayLayer::getLastCheckpoint` | `0x19aac0` | 60 | Return the tail or null |
| `PlayLayer::removeLastCheckpoint` | `0x19aafc` | 112 | Unlink and clean up marker, then drop array tail |
| `PlayLayer::togglePracticeMode` | `0x19b268` | 264 | Update HUD and music, clear checkpoints on exit |
| `CheckpointObject::create` | `0x19b978` | 122 | Allocate, initialize, and autorelease a snapshot |
| `PlayerObject::saveToCheckpoint` | `0x1b66e4` | 264 | Capture player-owned fields |
| `PlayerObject::loadFromCheckpoint` | `0x1b67ec` | 312 | Restore player-owned fields and update ship presentation |
| `PlayerObject::removePendingCheckpoint` | `0x1b6924` | 114 | Clean up the pending marker and release the draft |
| `PlayerObject::tryPlaceCheckpoint` | `0x1b6998` | 776 | Apply auto-checkpoint policy for cube and ship |

## Capture, storage, and removal

`markCheckpoint` tests the player's dead flag before allocating anything. The
checkpoint stores position, Y velocity converted from double to float, inverted
gravity, ship mode, jump availability, ghost mode, and the associated portal.
The layer adds camera position, both active colors, and the active entry effect.
The marker is a regular game object given the normal batch, object key 44, and
a by-value copy of the player's position. The checkpoint also retains the
marker, independently of its scene and section ownership.

The saved list is a LIFO stack. `storeCheckpoint` appends before adding the
marker to the spatial section; `markCheckpoint` additionally activates the
marker. Removing a checkpoint attempts section removal, removes the marker's
glow and node, then removes the array's last checkpoint with cleanup enabled.
The empty get/drop operations return null/do nothing, respectively. A direct
mark is not the same as an automatic-placement attempt and is not subject to
the automatic placement distance test.

## Restoration and mode changes

When restoring, the layer copies the saved camera position first and calls the
player loader. The player applies its saved position and float velocity, calls
`flipGravity` and `toggleFlyMode` in that order, restores its jump and ghost
settings, and reapplies the portal in immediate mode for a ship snapshot with
a portal. The player resets its streak before returning. The layer tints the
background, tints the ground, and reinstates the saved entry effect. The
`resetLevel` caller then refreshes the camera and visibility and updates
attempt counters.

A restore can change the just-loaded velocity: `flipGravity` halves it on an
actual gravity change. For example, a saved +6.0 inverted-ship snapshot resets
from upright to inverted with +3.0; the upright cube snapshot with −2.25 keeps
−2.25 when its gravity already agrees. The original does not write restored
gravity directly just to preserve the captured velocity.

An unchanged practice toggle returns immediately. Entering practice normally
pauses the song and starts the looping practice soundtrack; a start marker
suppresses that substitution. Exiting practice drops checkpoints newest first,
restarts normal music, and resets. A practice completion may save and report
100% tagged as practice, but does not call the normal completion-stat routine.
Completing practice does not pop the checkpoint stack.

## Automatic placement

Automatic placement requires an active PlayLayer in practice and the automatic
checkpoint setting. For a cube, it consumes the queued mark byte (player
`+0x355`) even if the distance test fails. The next automatic mark is allowed
when there is no saved checkpoint or when the player's X minus the preceding
marker's X is **strictly greater than 600**. Exactly 600 is rejected; the
comparison uses a signed positional difference, not absolute distance.

For a ship, the first stage captures and retains an independent draft in player
`+0x388`. This draft is not yet an element of the saved stack. After travelling
strictly more than 600 units beyond the draft's marker, the original stores the
draft and immediately calls `removePendingCheckpoint`. That cleanup removes its
marker from the spatial section and scene and releases the pending ownership.
The now-committed snapshot survives in the stack and can be restored to the
state captured at the first stage, not the later commit position. A death before
commit leaves the draft present until the subsequent reset drops it and reloads
the last committed checkpoint.

## Verification boundaries

[`tools/check_practice.py`](../tools/check_practice.py) compares ordered engine
events and state from identical fixtures. It covers consecutive marks, deletion
and previous-checkpoint restoration, ordered position/mode/portal/color
restoration, repeated deaths and delayed reset targets, practice exit and
re-entry, practice finish, the cube distance boundary, disabled automatic
checkpoints, ship draft commit, and death before ship draft commit. Its rebuilt
classification requires every designated core entry actually to execute from a
supplied linked fixture; a rebuilt helper alone does not qualify a case.

Engine doubles supply array operations, allocations, marker rendering, HUD,
audio, and downstream color/tween presentation. The level completion case
asserts persistence calls at the boundary, not files or network traffic; the
completion and stats harnesses cover those routines separately. See also
[PlayLayer reset](PLAYLAYER-RESET.md) and [completion flow](COMPLETION-FLOW.md).
