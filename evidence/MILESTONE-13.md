# Milestone 13: practice mode and checkpoint restoration

This pass reconstructs practice-mode behavior in the pinned Android 1.0
binary. The original scene, action and audio engines are still dependencies.

- [Checkpoint objects](../reference/CHECKPOINTS.md): creation and failure
  behavior, accessors, destructor variants, retaining the marker and saving
  the selected player and scene fields.
- [Practice flow](../reference/PRACTICE-FLOW.md): mark, store and delete
  checkpoints; restore the latest checkpoint after reset; handle gravity,
  ship mode, portal handoff and scene state; enter/exit practice and finish.
- [Restore and pause](../reference/PRACTICE-RESTORE.md): define captured
  fields vs. recomputed state, preserve tint and camera order, restore
  object trigger behavior through reset, and match the practice HUD and
  pause/resume boundaries.
- [Pause overlay](../reference/PRACTICE-UI.md) and [automatic gates](../reference/PRACTICE-STATE.md): original callbacks and update policy. The visual layout and progress-bar builders remain imports.

Checkpoint creation narrows vertical velocity to float; restoration widens
it and invokes the usual gravity routine, which can halve it. The original
strict signed gap of greater than 600 units is preserved. A ship's draft is
captured at the earlier position, not at commit. On commit, pending cleanup
can remove its visual marker while leaving the new snapshot in the stack.
Rotation, raw input, horizontal velocity, timer and object activation
history are not checkpoint snapshots. The portal is a borrowed pointer.

The matcher locks the identities and spans of all 334 Milestone 12 exact
symbols. All eight stripped helpers remain independently verified and
excluded from tracked coverage. This milestone adds 69 exact RobTop entries and 5,604 attributed bytes,
for 403 tracked exact matches overall. **74,936 / 352,222 RobTop-attributed
executable bytes match (21.28%)**. The denominator and attribution rules
are unchanged. Details are in [the generated report](../PROGRESS.md) and
[its JSON counterpart](progress.json).

## Verification and publication boundary

The full clean-checkout gate preserves all 395 previous ARM cases, the
nine progress tracker tests and the static initializer verifier. It also
rechecks both progress snapshots and the exact and stripped rosters.
There are 458 total ARM differential cases: 395 baseline, 21 direct
checkpoint, 8 integrated practice, 8 automatic policy/tick, 13 HUD and
pause/resume, 7 object-state, and 6 pause overlay control cases. New ARM cases compare the original and compiled ARM on equivalent state.
Cocos scene services, dictionaries and audio are controlled test
collaborators, not replacement production implementations.

A negative control swapped mark and pending cleanup in the HUD callback.
Both the byte matcher and the ordered-event differential rejected it. No
mutant implementation is distributed.

The next open boundary is an end-to-end Android gameplay build and the
engine/persistence dependencies that isolated verification doesn't replace.
See [v0.2.0 notes](RELEASE-v0.2.0.md) for the changes from the public v0.1.0
baseline. The initial publication and its tag remain untouched.
