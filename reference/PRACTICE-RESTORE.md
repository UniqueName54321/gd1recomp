# Checkpoint restore and pause/resume boundaries

A checkpoint captures selected state, not a full save state.

| Category | Captured | Reconstructed or not restored |
| --- | --- | --- |
| Player | Position, vertical velocity narrowed to float, gravity, cube/ship mode, can-jump flag, ghost effect | Horizontal velocity and input state come from the normal reset path; there is no saved rotation or animation frame. Gravity and ship changes go through their ordinary routines and the streak is reset. |
| Scene | Camera position, active background and ground colors, current entry effect | Camera follow, ground and visibility run again after the restore. In-flight camera and color actions are not serialized. |
| Portal | The associated portal pointer for a flying player if present | The immediate ship transition reuses the live portal to reestablish flight presentation. The checkpoint does not save a general object activation map. The main reset invokes each level object’s reset and rebuilds the sorted spawn queue before restoring. |
| Attempt | No attempt-local timer or counter is in the checkpoint | The enclosing reset updates the attempt display, global attempt stat and per-level attempts. |

The layer skips restoration for an empty checkpoint array. Otherwise it
takes the last saved object, copies the camera point, calls the player
loader, then applies background color, ground color and entry effect.
The player loader sets position, widens the saved Y float, applies gravity
and ship mode, restores the jump and ghost flags, and conditionally calls
the immediate portal transition. It resets the streak last. In particular,
flipping gravity in this path can halve the newly restored velocity. The
match intentionally preserves that behavior.

The in-game checkpoint menu changes visibility separately from the pause
menu's enabled state. A manual mark invokes the layer's mark callback first
and then clears any pending automatic checkpoint. Delete drops the newest
committed checkpoint. Back in the gameplay HUD invokes pause; the pause
overlay handles its own controls.

Pause ignores completed levels and an already paused app. Otherwise it pauses
effects and background music, creates the pause layer, adds it to the
gameplay parent at z=10, and runs the gameplay node's exit callback. Resume
first checks and clears the app pause flag, enters the node and resumes
effects. In practice without a start marker, it resumes the current track
without seeking. In normal play (or practice with a start marker), it only
restarts/seeks the level track if the player's X is positive, using the
original float division. At X=0 that path does not resume the background
track. These paths are exercised with controlled audio and Cocos services;
no audio playback or rendering is claimed.

See [the full checkpoint flow](PRACTICE-FLOW.md) for ownership, the automatic
placement gates and the pending ship-marker quirk.

## Object activation and trigger consumption

Object presentation activation and the trigger-consumed flag are distinct.
Existing exact activation clears the pending-deactivate flag, sets active
once, and may show, register, and attach the object and its glow.
Deactivation is two-stage: the first call sets pending, and a second call
for an active object hides and unregisters it, then removes node and glow
without cleanup. They don't alter the trigger-consumed bit. The level
reset calls each object's reset; a generic object clears consumption, and
a ring also invokes its power-off callback. The object differential
harness exercises these existing compiled activation/trigger routines
alongside the new exact ring reset.
