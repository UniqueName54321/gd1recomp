# Completion flow and deferred results

Five routines in [the completion-flow translation unit](../src/complete_flow.cpp)
match their pinned Android ARM/Thumb bodies byte for byte:

| Function | ELF code address | Matched bytes |
|---|---:|---:|
| `PlayLayer::levelComplete()` | `0x1956a4` | 860 |
| `PlayLayer::showCompleteText()` | `0x195a00` | 1,688 |
| `PlayLayer::spawnCircle()` | `0x196404` | 276 |
| `PlayLayer::spawnFirework()` | `0x196518` | 648 |
| `PlayLayer::showEndLayer()` | `0x1967a0` | 72 |

The portal sends the player along an action path and calls
`levelComplete` from its sequence, rather than setting results directly.
The banner and results callbacks take place after that handoff. This note
records the PlayLayer side, not a standalone renderer or audio implementation.

## Finish state and persistent records

- `1956ae..1956fc`: set the byte at PlayLayer `+0x1e0` immediately. If
  test/start-marker mode (`+0x214`) is active, log that the run is not
  verified; otherwise set the level's verified bit through its virtual
  setter.
- `195700..195822`: test mode skips all three persistent operations.
  Other runs save 100 percent, passing the practice flag (`+0x215`).
  Type 1 levels also report that percentage via GameManager. Aggregate
  completion statistics are recorded only when not practicing and type
  is not 2. The stats call receives the level ID and `type != 1`;
  the initializer does not cache the level type across these checks.

## Celebration and results timing

1. `195826..19589a`: schedule five root-node callbacks to `spawnCircle`,
   at `i * 0.05f` seconds. The first has zero delay. These are separate
   Cocos sequences, not one repeating scheduler event.
2. `19589c..195970`: create a wave of inner/outer radii 10/250, duration
   0.5 seconds, with width 4 and current player color. Copy the end
   portal's position into the wave and attach it to the game layer at
   z=0. Practice and test mode still reach this step.
3. `195972..1959cc`: normal play calls `showCompleteEffect` directly;
   practice play instead schedules `showCompleteText` after 0.1
   seconds. Normal play reaches the banner through the effect sequence.
4. `195a0a..195b86`: place the completion banner at viewport center plus
   35 Y, attached to the root at z=15. Its sprite is
   `GJ_practiceComplete_001.png` in practice (target scale 1.0) and
   `GJ_levelComplete_001.png` otherwise (target scale 1.1). From scale
   0.01 it grows with elastic-out easing, waits, shrinks with ease-in,
   hides, then removes itself. The scale-in, wait, and scale-out
   durations use separate multiplications of the 1.1 duration local.
5. `195b88..195cf0`: create two auto-removing
   `levelComplete01.plist` emitters and attach both to the root at z=13.
   The first takes the banner position and player-derived start/end
   colors, each obtained independently; the second follows the first's
   position and retains its default colors.
6. `195cf2..196012`: only non-practice play adds a game-layer wave at the
   portal (outer radius from screen right) and a root wave at the banner,
   then schedules five more circle callbacks and ten fireworks at
   `i*0.15f + randomSigned*0.08f`. The random term is formed with the
   original float conversions from the shared `lrand48` wrapper; no
   explicit delay clamping is done in this function.
7. `196014..196052`: both modes schedule `showEndLayer` for 1.5 seconds
   after the banner callback. `showEndLayer` creates the results layer,
   attaches it to PlayLayer at z=100, then calls its virtual
   `showLayer(false)` at vtable offset `+0x190`
   (`1967b0..1967dc`).

## Deferred effect callbacks

- `spawnCircle` creates a half-second wave from radius 10 to the current
  screen-right value. It sets width 4 and player color, copies the end
  portal position, attaches to the game layer at z=0, then selects circle
  mode 1 (`19640a..196508`). The order of attaching and setting the mode
  is observable.
- `spawnFirework` resolves the player's second color for the circle and
  the first color for the emitter. It uses separate random draws for X,
  Y, and radius. The position is `50 + (dimension - 50)*random01` for
  each axis, and the outer radius is `35 + random01*15`
  (`19651e..196692`).
- The firework wave uses width 4, radius 10 to the random outer radius,
  duration 0.5 seconds, and z=10 on the root. A `firework.plist` emitter
  at the same point is set to auto-remove, added to the root at z=13,
  then given the same player-derived start and end colors
  (`196698..19676e`).

## Matching notes

The C++ uses GCC 4.4.3 ARMv5TE/Thumb with XScale instruction selection and
the deferred-stack profile. Keep the original virtual receivers and
member-pointer conversions: in particular, color/auto-removal are methods
of the particle-system base, while the factory returns the quad subclass.
GCC 4.4.3's receiver evaluation order for inherited color calls is
observable in the match. Relative literals and callback GOT references
are linked at original addresses; no original instructions are inserted.
