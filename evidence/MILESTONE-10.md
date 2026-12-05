# Milestone 10: player and gameplay lifecycle

The first matching milestone after publication was developed from the
public `v0.1.0` tag. That tag and its release contents are unchanged.

## Matching delta

| Scope | New verified symbols | New exact executable-span bytes |
| --- | ---: | ---: |
| `PlayerObject::create`, `PlayerObject::init` | 2 | 2,700 |
| Player reset/death and `PlayLayer::destroyPlayer` | 3 | 1,924 |
| Level/full reset, attempt and practice helpers, and spawn comparator | 5 | 2,144 |
| Exported player and play-layer constructors, destructors and adjustment thunks | 9 | 1,400 |
| **Total** | **19** | **8,168** |

`PlayerObject::init` matches all 2,564 bytes. Its factory, sprite layering,
cube/ship state, mode-specific particles, motion trail and initial physics
were reconstructed. Death handling and the deferred level reset match,
including the guards and the separate practice behavior. Reset restores
the attempt state and trigger order. The destructor slice preserves
explicit release order and the distinction between retained state and
scene-graph ownership.

The tracker now has **278 exact tracked symbols** and **46,292 /
352,222 RobTop-attributed executable-span bytes (13.14%)**. This is an
8,076-byte increase in the game owner domain without changing attribution
rules or the denominator. The other 92 bytes belong to the exact
`xComp` comparator and remain unattributed by the existing tracker.
All 259 exact symbols from the public baseline were preserved by name,
address and extent. The seven earlier stripped helpers still match;
no stripped helper or reference data is added to the executable totals.

## Source and verification boundaries

Matching uses GCC 4.4.3 from Android NDK r8, the existing Thumb/ARMv5TE
profile, and selected XScale tuning/deferred stack layout. The constructor
and destructor fixture uses C++ inheritance only for the compiler's layout
and adjustment thunks, with generated placeholder vtable data discarded.
Ordinary relocations refer to the original vtable addresses. No raw
vtable arrays or original executable bytes are shipped.

Notes: [player initialization](../reference/PLAYER-INIT.md),
[death dispatch](../reference/PLAYER-DEATH.md),
[level resets](../reference/PLAYLAYER-RESET.md), and
[ownership](../reference/LIFECYCLE-OWNERSHIP.md). Baselines: [v0.1.0](arm-byte-matches-v0.1.0.tsv),
[current](arm-byte-matches.tsv), and [JSON coverage](progress.json).

All 250 prior ARM cases, nine progress tracker tests and the static
initializer verifier remain in the regression gate. The 30 new ARM cases (7 startup, 14 gameplay lifecycle and 9 ownership)
cover factory and initialization failure, player setup, cube
and ship deaths, deferred and repeated attempts, checkpoint gravity and
level reset, and scene teardown. Cocos services, audio and unlinked game
collaborators are controlled doubles or original code where documented.
None of these tests claims a playable or standalone build.

A negative control swapped the hazard-array and active-array releases in a
scratch copy. Both exact byte comparison and the ARM release-order check
rejected it; the published sources keep the original order.
