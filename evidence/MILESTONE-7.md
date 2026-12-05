# Milestone 7: original scene parser and frame dependencies

The source verifier reports **246 exact dynamic functions**, up from 238.
All 238 Milestone 6 exact rows are preserved. The eight new functions add
**8,218 executable-symbol bytes**.

| New exact function | Original bytes |
| --- | ---: |
| `PlayLayer::createObjectsFromSetup(std::string)` | 2,680 |
| `GameObject::keyToFrame(const char*)` | 464 |
| `GameObject::frameToKey(const char*)` | 4,668 |
| `EndPortalObject::create()` | 130 |
| `EndPortalObject::calculateSpawnXPos()` | 44 |
| `EndPortalObject::updateColors(cocos2d::_ccColor3B)` | 142 |
| `PlayLayer::toggleAudioRain(bool)` | 54 |
| `GameManager::resetMusic()` | 36 |

Two stripped 344-byte tokenizer copies and two stripped 36-byte equality
helpers also match their entire original spans. These 760 bytes are
verified separately, outside the dynamic-symbol-based coverage denominator.
The key-to-frame function's 176-byte jump table matches independently and
is also outside the executable-code totals. See
[FRAMES.md](../reference/FRAMES.md) and
[private match report](frames-private-matches.tsv).

## What is reconstructed

The scene parser includes its blank-input guards, semicolon record loop,
settings ownership, object and spawn arrays, section assignment, both sprite
batches, rod balls, the four portal companion branches, the key-31 start
marker, and end-portal placement, coloring, and spawn position. The compiled
routine compares byte for byte at `0x1967e8`. A base-pointer receiver
conversion for the sprite batch, ordinary C++ string temporary scope, and a
single-case switch for the start marker reproduce the original GCC 4.4.3
code generation without editing instructions.

The original frame conversion paths **do not initialize a runtime frame
dictionary**. Forward lookup uses the compiled numeric switch; reverse
lookup uses string comparisons. Unknowns preserve the original input
pointer. The parser itself does build a per-record key/value dictionary,
as already established in Milestone 6; it is unrelated to frame lookup.

`PlayLayer::init(GJGameLevel*)` is **not yet matched or implemented as a
whole**. The [ordered reconstruction plan](../reference/PLAYLAYER-INIT.md)
documents the initial Cocos layer gate, array ownership, scene graph,
player setup, parser handoff, audio and final startup. It has a static
anchor verifier. The rain transition and the music-cache reset are now
exact source. Scene-level and frame-level fixtures remain separate from
each other and from all production engine code.

The previous aggregate-copy holdouts remain unchanged: `flipGravity`
differs at 14 stack-displacement bytes and the settings decoder is
behavior-checked but not exact. Neither was relabeled as matching.

## Verification

- All 78 existing ARM cases still pass: 32 collision, 27 motion, 19 level entry.
- 11 scene cases exercise real rebuilt scene, frame tokenizer, existing
  section insertion, and end-portal code with controlled engine doubles.
  These cover blank and header-only input, batch routing, the spawn queue,
  farthest-object and viewport finish bounds, rod placement, all four portal
  companions, start-marker selection, end-factory failure, and the audio
  helpers.
- 118 frame, tokenizer, and equality ARM cases pass. The nine coverage
  tracker tests and the static init trace verifier pass.

See [PROGRESS.md](../PROGRESS.md) for the reconciled function/byte counts.
No APK, original library, generated fixtures, or assets are included.

A negative control changed the content-bound finish margin from 340 to 341
in a temporary copy. The byte verifier rejected the scene parser as
`different`. See [scene negative control](scene-negative-control.txt).
