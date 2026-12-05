# Milestone 12: level completion, progress and statistics

The original level completion chain now matches from the end portal's
player path and camera handoff through the result screen. The matching
set also covers percentage records, aggregate statistics and per-level
dictionary serialization. This remains a matching reconstruction, not
a playable build.

## Exact changes

- [End portal](../reference/END-PORTAL.md): initialization and lifetime,
  position and section visibility, activation, generic particle creation,
  player finish motion and camera actions.
- [Completion flow](../reference/COMPLETION-FLOW.md): level completion,
  timed circle and firework effects, the banner and the deferred results
  handoff. Normal, practice and start-marker test runs differ in what
  they record and which effects they schedule.
- [Results UI](../reference/COMPLETION-SCREEN.md): setup, summary and
  announcement selection, button callbacks and node/show lifecycle.
- [Progress and statistics](../reference/PROGRESS-STATS.md): mode-specific
  bests, built-in achievement dispatch, counters, completion deduplication
  and both global and per-level dictionary archive routines.

The matcher preserves all 291 previous dynamic-symbol exact rows and
adds 43, for **334**, with no approximate production routines added.
RobTop accounts for 323 matched entries and **69,332 / 352,222 bytes
(19.68%)**, up 14,396 bytes from Milestone 11. Two additional Cocos
Bézier configuration lifetime routines are attributed to dependencies.
The previous seven stripped helpers still match, and the portal's
point-add helper makes eight. The latter and all separately verified
non-executable tables are excluded from the headline.

## Regression gate

The clean-checkout verification covers **395 ARM differential cases**:
330 preserved, plus 6 finish-flow, 14 end portal, 15 results UI, 27
statistics/record/persistence, and 3 per-level archive cases. These
compare real original and compiled ARM bodies under the same inputs.
The controlled collaborators include Cocos actions, the audio and
achievement services, and synthetic dictionaries. The scripted empty
level case supplies the original empty scene's portal position. The
repeat case distinguishes repeat scheduling at a direct callback
entry from deduplication of saved normal completions; it does not
claim that normal portal traversal runs twice.

The gate also checks the nine tracker tests, the static initialization
trace, tracked and stripped match rosters, and both coverage snapshots.
It uses the same GCC 4.4.3 Android NDK r8 baseline and unmasked byte
comparisons. No APK, assets, binary dumps or decompiler exports are
distributed. The original `v0.1.0` tag remains the initial release.

A useful follow-up is to trace the manager-level save/load orchestration
and actual disk-write triggers. This milestone verifies the dictionary
codecs, not full-game save files or real platform achievements.
