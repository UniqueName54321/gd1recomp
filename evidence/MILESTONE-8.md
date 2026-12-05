# Milestone 8: PlayLayer initialization

All 6,660 bytes of `PlayLayer::init(GJGameLevel*)` match the pinned APK at
`0x193c58` (Thumb entry `0x193c59`). The initializer covers base failure,
the retained level/arrays/effects/settings, scene graph order, texture
scaling and tiling, the player colors and spawn point, real level parser
dispatch, audio stop/preload, and a deferred action calling `startGame`.
The original background sits at root z=-1. `startGame` and
`PlayLayer::create` already matched; both were preserved and are exercised
in startup tests. Full call and slot notes are in
[PLAYLAYER-INIT.md](../reference/PLAYLAYER-INIT.md).

## Verified additions

| Reconstructed symbol(s) | Added exact bytes |
| --- | ---: |
| `PlayLayer::init` | 6,660 |
| `PlayLayer::scene` | 86 |
| `PlayLayer::tintBackground`, `tintGround`, `animateOutGround` | 1,164 |
| `LevelTools::getAudioFileName`, `getAudioString` | 624 |
| `UILayer::create`, `GameEffectsManager::create/init`, `AudioEffectsLayer::create` | 448 |
| `PlayerObject::flipGravity`, `LevelSettingsObject::objectFromString` | 1,976 |
| **13 matched dynamic symbols** | **10,958** |

Three stripped initialization utilities match separately: random wrapper
(12 bytes), packed RGB constructor (120), and RGB-to-float-RGBA conversion
(128). Four earlier stripped functions are unchanged and exact (760 bytes).
None is included in the dynamic inventory. The two audio switch tables
(40 bytes each) match separately and do not count toward executable
coverage. Music-effect strings are referenced using addresses from the
pinned binary; no charts, APK, engine code, or generated binaries ship in
this archive.

Using `-mtune=xscale` with the pinned GCC 4.4.3 and unchanged ARMv5TE target
allows the compiler to lower the packed copies and blend arguments correctly.
Source expressions use direct RGB temporaries. In init, the two inherited
node position calls and typed callback cast preserve the base receiver
and member adjustment. No instruction, literal pool, or jump table is
patched by hand. See [aggregate experiment details](aggregate-copy-milestone-8.md)
and [scenery helper matching](init-helpers-matching.md).

## Verification and coverage

- All 246 Milestone 7 tracked entries were preserved, checked by identity,
  address and extent, not just count. The new total is **259 exact tracked
  functions**, 38,986 executable-span bytes across all domains.
- RobTop game code contributes **38,216 / 352,222 bytes (10.85%)** across
  251 distinct dynamic-symbol entries. That passes the 10% goal without
  changing ownership rules or the denominator.
- All **207** previous ARM cases passed. New cases: **5** on initializer
  failure/success, factory cleanup, scene ownership and deferred startup;
  **10** on tint/ground actions; **28** on audio disposal and dispatch.
  Also passed the static init verifier and **9** progress tracker tests.
- The full init oracle compares actual rebuilt ARM against original ARM,
  with Cocos, parser and audio collaborators represented by controlled
  doubles. It exercises 20 ordered scene edges and checks original
  destructor releases afterward; it does not claim the destructor was
  rebuilt. The parser has its own ARM differential suite.
- In a scratch build, changing the background z-order from -1 to 0 failed
  both the byte and graph checks. No negative-control code is in production.

Still outside the current scope: linked native game/engine, full gameplay
rendering, original scene teardown reconstructed in source, and the
complete end-portal initializer. A next matching slice can follow the
already mapped loader into end-portal effect setup or scene teardown.
