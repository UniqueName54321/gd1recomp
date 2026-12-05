# Best progress, counters, and persistence

This is the version-code-2 Android implementation. The matching C++ is in
[completion_stats.cpp](../src/completion_stats.cpp) and
[level_archive.cpp](../src/level_archive.cpp). The DS dictionary, Cocos
objects and GameManager achievement backend remain dependencies.

## Percentage and mode

- On death, the already-matched `PlayLayer::destroyPlayer` computes
  `player.x / endPortal.x * 100.0f` in that single-precision order and
  truncates to an integer. The two best records are not a single shared
  percentage. `GJGameLevel::savePercentage` clamps the candidate to
  `[0,100]` and updates only if strictly better than that mode's previous
  value. It logs before writing the relevant member (`+0x168` normal,
  `+0x16c` practice).
- `GameManager::reportPercentageForLevel` dispatches only for built-in
  IDs 1–7, with separate IDs ending in `b` (normal) and `a` (practice).
  This routine forwards its incoming integer unchanged. The 32-byte
  lookup tables for the two modes are independently verified as data.
- The [finish flow](COMPLETION-FLOW.md) submits 100 for the active mode
  unless in start-marker test mode. Practice can earn its own best and
  built-in achievement, but does not add a normal completion.

## Counters and ownership

- The previously matched reset and player-button code call
  `incrementStat` with stat `2` for attempts and `1` for jumps,
  respectively, at their existing gameplay conditions. Reset also updates
  the displayed session attempt and increments the level attempt count. The stats manager
  reads a dictionary string value, increments it, stores the new string,
  then checks achievements. Jump tiers are 1,000 and 10,000; attempt
  tiers are 100 and 500. Those percentages cap at 100. The second custom
  completion tier scales by 10 without the same clamp here.
- `completedLevel` distinguishes official IDs (`n_%i`) and custom IDs
  (`c_%i`); the bool here is not the practice flag. The first completion
  in that domain stores `"1"` and increments stat `3` (official) or
  `4` (custom). Repeat calls for the same domain and ID do not increment.
- `firstSetup` allocates and retains two dictionaries.
  `encodeDataTo` stores them under `GS_value` and `GS_completed`;
  `dataLoaded` fetches and retains each. These routines operate on the
  dictionaries, not on save files directly.

## Per-level archive

`encodeWithCoder` writes typed fields in original order, starting with
`kCEK=4`. Attempts use `k18`, normal best `k19`, and practice best
`k20`. `createWithCoder` calls the original factory followed by the
original virtual setters and destroys each temporary returned string
after its setter. The codec does not clamp or migrate loaded percentages
itself. The synthetic dictionary covers distinct normal/practice records,
empty archive defaults and virtual setter order; it does not stand in
for a reconstructed real on-disk save implementation.
