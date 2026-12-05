# Data-only recovery of Stereo Madness

`gd::levels::stereo_madness(apk)` returns the original semicolon-delimited
scene settings and object records from the fingerprinted user-local APK
as an owned string. Link `gd_native_levels` and include `gd_levels.hpp`
after adding `native/resources` and `native/levels` to the build. No game
content is bundled or written to disk. `gd_level_probe APK` reports only
metadata, not the recovered record values.

## Trace for the pinned APK

- `GameLevelManager::getMainLevel(int)` (Thumb 0x218554) uses the level ID
  to check its built-in level cache and calls `LevelTools::getLevel(int)`
  (0x1a95b8). Cached results receive the current original level string.
- The jump table at 0x497b00 maps index 0 to the fallback, which calls
  `getLevel(1)`. Case 1 (0x1a95e2) calls the level-string setter with
  a C-string constructed from the literal addressed by the PC-relative
  load/add at 0x1a95f6/0x1a95f8. It sets the name from
  `getAudioTitle(0)`, audio track 0, and difficulty 1. The shared
  return path sets level ID 1 and level type 1.
- The PC-relative reference resolves to 0x45bee8, in the ELF's `.rodata`
  section. The section's virtual address equals its file offset for this
  build. The 35,007 literal bytes (excluding their NUL terminator) hash to
  SHA-256 `a5761d141253ab4b01d569c24ec44c4ca08bc8b0eff2edcd388dacf88582859b`.
- The string already contains plain comma pairs separated by semicolons.
  It has one settings record, 1,958 object records, and a trailing
  separator. Placed object centres span X 135–26,384 and Y 2–405.
  The runtime-created end portal is not supplied in this string.

The resource reader verifies the complete APK SHA-256 before inspecting
its ZIP directory. A single private entry describes the contained ARM
ELF. Recovery decodes that ZIP member in bounded in-memory storage,
validates its CRC and the exact level slice digest, and returns only the
level string. It does not load the ELF, map executable memory, resolve
symbols at runtime, or expose the contained executable through the asset
API. The offset and checks are deliberately specific to this reference
build. No additional decompression of level records is needed.

`python3 native/levels/check_level.py build/native/gd_level_probe APK`
verifies the recovered record count and the rejection of an altered APK.
This test does not establish that the level is playable.
