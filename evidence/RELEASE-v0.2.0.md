# gd1recomp v0.2.0: gameplay lifecycle and practice mode

This release candidate consolidates Milestones 10–13 since the initial
`v0.1.0` publication. gd1recomp is an unofficial **matching C++
reconstruction**, not a playable rebuild, native port, or distribution of
Geometry Dash. The optional launcher still uses a compatible Android guest
and the APK you supply.

## Changes since v0.1.0

- [Milestone 10: Player lifecycle](MILESTONE-10.md). Player creation and
  initialization, sprite and particle construction, death, delayed respawn,
  attempt/reset order, and owner constructors/destructors. Coverage reached
  13.14%, with 278 tracked matches and 280 ARM cases.
- [Milestone 11: Camera and visuals](MILESTONE-11.md). Camera follow,
  vertical constraints, ship transitions, background parallax, ground
  tiling, object visibility, entry animations and gravity effects. Coverage
  reached 15.60%, with 291 tracked matches and 330 ARM cases.
- [Milestone 12: Completion and statistics](MILESTONE-12.md). End portal,
  scripted finish, particles, camera and results UI, best-progress records,
  attempt/jump statistics, and dictionary serialization. Coverage reached
  19.68%, with 334 tracked matches and 395 ARM cases.
- [Milestone 13: Practice and checkpoints](MILESTONE-13.md). Checkpoint
  objects, capture and restoration, automatic cube/ship placement, pending
  markers, checkpoint HUD controls, and pause/resume. The original gravity
  and pending-marker behavior are preserved. Coverage reaches **21.28%**
  (74,936 / 352,222 attributed bytes), with 403 tracked exact symbols, eight
  stripped helpers verified separately, and 458 ARM differential cases.

## Verification

Use `tools/verify_release.sh` with your legally obtained hash-pinned
Android Geometry Dash 1.0 APK (version code 2) and GCC 4.4.3 from Android
NDK r8. It reproduces the tracked and stripped rosters, ARM differential
checks, progress tracker tests, static initializer verifier and generated
reports. See the [README](../README.md) for setup and [PROGRESS](../PROGRESS.md)
for the exact coverage breakdown. Attribution is unchanged: the headline
is the union of executable spans under RobTop-attributed dynamic function
symbols, not a percentage of the entire game or platform compatibility.

Test fixtures use controlled collaborators for Cocos, rendering, audio and
save interfaces. They don't verify full-game playback or the real on-disk
save or audio backend. No APKs, game assets, extracted binaries, raw
instruction dumps or bulk decompiler exports are included.
