# PlayLayer::init: ordered reconstruction notes

Milestone 8 reconstructs this routine in [play_init.cpp](../src/play_init.cpp), with 6,660/6,660 instruction and literal bytes matching at the original address. This document records the call sequence and evidence; partial Cocos declarations in [play_init_abi.h](../src/play_init_abi.h) are matching views, not runnable engine implementations. Use the pinned APK and the ELF virtual addresses below, not the rebased addresses in the older Ghidra text. The Thumb symbol is `_ZN9PlayLayer4initEP11GJGameLevel` at `0x193c59`, extent `[0x193c58, 0x19565c)`, 6,660 bytes. Offsets written `+0x...` are from `this` unless noted. Earlier evidence: [level call sites](../evidence/level-call-sites.tsv) and [scene loading](LEVEL-LOADING.md).

To check the key direct branches, callback relocation addend, setter vtable word and literals, run `python3 tools/check_init_trace.py /path/to/pinned.apk`. This is static evidence only, not a scene differential.

## 1. Entry and retained state

- `193c6e`: call qualified `CCLayer::init()`. If false, return false via `193c82 -> 195638` without touching game state. The branch-and-link into the shared epilogue is not an engine call.
- `193c98..193cfe`: clear the start-marker flag (`+0x214`), set active enter effect (`+0x154`) to 1, assign `CCPoint(0.0f, 105.0f)` to start position `+0x228`, zero `+0x1d0`, `+0x250`, attempts `+0x248`, jumps `+0x24c`, and audio-paused byte `+0x1e0`. The start position uses an explicit temporary, assignment, and destructor (`193cb8/193cc2/193cca`).
- Query `GameManager::sharedState()` separately for each virtual call: `setEditMode(false)` (`193d12`), `setPlayLayer(this)` (`193d26`), `setWasHigh(false)` (`193d3a`). Publishing the PlayLayer is a non-owning setter.
- Store the input level in `+0x1f0` (`193d44`), retain it (`193d50`, no null guard), and acquire a by-value window size from `CCDirector::getWinSize` (`193d68`).
- Create level-space `CCLayer` (`193d6c`, `+0x220`); attach to PlayLayer at z=1 (`193d92`). Create and explicitly retain the six arrays below, exactly in this order. The sections array is not created until after the player.

| Field | Usage identified by cross-reference | Create / retain |
|---|---|---|
| `+0x150` | checkpoints | `193d94 / 193dac` |
| `+0x18c` | hazards | `193db0 / 193dc8` |
| `+0x190` | active objects | `193dcc / 193de4` |
| `+0x19c` | master parsed object list | `193de8 / 193e00` |
| `+0x194` | objects requiring updates / triggers | `193e04 / 193e1c` |
| `+0x1a0` | state objects | `193e20 / 193e38` |

## 2. Scene graph and scenery

| Creation | Result / ordering |
|---|---|
| `193e3c..193f02` | `CCTextureCache` adds `GJ_GameSheet.png`; use it for both sprite batches (capacity 29). Normal batch `+0x218` is attached to game layer at z=1 (`193e94`); additive batch `+0x21c` uses blend factors (770, 1) and attaches at z=0 (`193f02`). |
| `193f04..193f7a` | Add three root layers, in order: ground `+0x170` at z=3, lower flight mask `+0x174` at z=4, upper flight mask `+0x178` at z=4. Initialize integer `+0x1c4` (`193fd4`) from a random draw: helper `0x19286c` calls `lrand48`; float-convert its result, divide by `2147483648.0f` (`1940b8`), add that float to itself, promote to double, use `round`, add `1.0` (`194098`), then truncate to int. Preserve the float/double boundaries. |
| `193fdc..194150` | `CCParticleSystemQuad::create("glitterEffect.plist")` → `+0x1a4`. Add to game layer at z=0 (`194030`), configure particle parameters, stop it (`194150`). |
| `19415a..19437c` | `CCSprite::create("game_bg_01_001.png")` → `+0x158`; configure texture parameters and attach to root at z=-1 (`1941bc`). Set anchor/viewport scale, blend (1, 0), initial tint and tiled texture rect; store scaled-width quantity at `+0x180` (`194338`). |
| `194384..194656` | `CCSprite::create("groundSquare_001.png")` → `+0x15c`; configure texture parameters, attach to ground layer at z=2 (`1943ee`), then anchor/scale/repeat the viewport rect and position at y=90. Store scaled-width quantity at `+0x17c` (`19457c`). |
| `194666..194a46` | Create two sprites using `createWithSpriteFrameName("whiteSquare60_001.png")` → `+0x160/+0x164`; configure and attach to lower/upper mask layers respectively at z=5. |
| `194a4e..194c8e` | Create `floorLine_001.png` lower/upper mask lines → `+0x168/+0x16c`; attach to respective mask layers at z=6 (`194a82/194b38`), blend (770, 1). Compute the initial mask position values (`+0x1ac/+0x1b0`, `194be6/194c1a`) and position both layers (`194c50/194c8e`). |

The matching source preserves the exact scaling/tiling arithmetic and only the virtual slots used in this slice. Preserve the Cocos ABI for `CCPoint`, `CCSize` and `CCRect`: the call sequence includes constructors, copies and destructors, not just writes of scalar coordinates.

## 3. Effects, player, parser

1. `194c9c`: `GameEffectsManager::create(this)` → `+0x1e4`, retained explicitly (`194cb4`). `194cb8`: `UILayer::create()` → `+0x1e8`, root child z=10 (`194cde`).
2. `194cf0`: read GameManager's selected player frame; `194cf8`: `PlayerObject::create(frame, NULL)` → `+0x1ec`. At `194d34/194d3c/194dc6`, obtain primary color index, convert with `GameManager::colorForIdx`, and apply to player. Repeat with secondary index and `setSecondColor` at `194de6/194dee/194e44`. Attach player to normal batch at z=10 (`194e6c`), then take a color from the player and configure glitter colors (`194ea4..194f04`).
3. `194f06/194f1e`: create and retain sections array `+0x188`. Obtain level text via virtual `GJGameLevel::getLevelString() const` (`194f40`, hidden return pointer in r0 and level in r1). Pass temporary string into `createObjectsFromSetup` (`194f4a`) and destroy it (`194f52`). It is not a pointer into the level object.
4. If the parser has not set settings `+0x148`, call `LevelSettingsObject::create()` (`194f62`) and retain (`194f7a`); do **not** perform a second retain if settings are already present. Set player position from `+0x228` (`194fa2`).
5. The parser appends normal objects to sections (`196af0`) and the master array `+0x19c` (`196b02`), and conditionally to `+0x194` (`196b2c`). Its end portal is stored separately at `+0x14c`, with an update-array insertion at `197222`. Do not allocate `+0x198` as another init array: this function never stores to it, though the destructor knows about it.

## 4. Audio, attempt label and deferred gameplay

- `194faa..195034`: create another `floorLine_001.png` for the main ground; attach at z=3, y=90, with blend (770, 1).
- `195036..195074`: separately acquire the SimpleAudioEngine singleton for `stopBackgroundMusic(false)` and `preloadBackgroundMusic(LevelTools::getAudioFileName(level->getAudioTrack()))`. Track lookup is on the retained level. No background music playback call occurs in this function.
- `195092..1950de`: query track again, obtain the by-value `LevelTools::getAudioString(track)` at `19509c` and pass its stack object to `AudioEffectsLayer::create(std::string)` at `1950a4`. Store `+0x1a8`, destroy the string, then attach audio effects to **the background sprite**, z=1, not to the root or level layer.
- `1950e6..19531a`: create left/right `groundSquareShadow_001.png` sprites, each on ground layer at z=3; use corresponding anchors, position at y=90, scale X by setting 0.7 and use blend (774, 771); right sprite is flipped on X. These sprites are not stored in persistent PlayLayer fields.
- `195324..19538a`: reset attempts to zero again. Create `CCLabelBMFont::create("Attempt 1", "bigFont.fnt", -1.0f, alignment 0, default image offset)` (`19534e`) → `+0x1d4`; attach to game layer z=3 (`19538a`).
- `195392..1953ca`: run a root-layer sequence of `CCDelayTime::create(1.0f)` followed by `CCCallFunc::create(this, &PlayLayer::startGame)` and a null sequence sentinel. The two-word member pointer was confirmed via GOT slot `0x547f74`: relocated Thumb pointer `0x195661` and a zero adjustment emitted at `1953aa`. Do not directly schedule gameplay or call `resetLevel()` inside init: `startGame` does it later.
- `1953d4..19547e`: set the two byte flags at `+0x227` and `+0x1b5` to true, then `updateCamera(0.0f)`, `updateVisibility()`, and set attempt-label position to `(cameraX + winWidth/2, cameraY + winHeight/2 + 125)`.
- `195482..19550a`: set player visibility to the start-marker flag `+0x214` (true/false branches each invoke the virtual setter). `195526..1955f0`: obtain starting background/ground colors from the selected settings and pass by value to `tintBackground` and `tintGround` with duration 0. The original packed color copies and lexical lifetimes are part of the compiler match.
- `1955fa..19561a`: `toggleAudioRain(false)`, `toggleGlitter(false)`, `animateOutGround(true)`, then `GameManager::sharedState()->resetMusic()`. Return true after late destruction of the two `CCRect` locals and the `CCSize` local (`195624/19562c/195634`).

## 5. Ownership and independently testable pieces

The retain obligations for the level, effects manager, settings, and arrays are distinct from scene-graph ownership. The PlayLayer destructor at `0x193914` releases non-null effects manager, sections, level, the owned arrays (including the separate optional `+0x198`), and settings; it clears the GameManager's current-layer slot. For nodes just attached as children, init does no extra explicit retain. Never add a fixture-only retain/release implementation to game sources to make a body link or match.

Related routines also recovered and matched in Milestone 8:

- `PlayLayer::toggleAudioRain(bool)`, `0x19a2cc`, 54 bytes: exactly the operation `audioEffectsLayer->setRainActive(active)`. One virtual call (no guard); slot `+0x18c` from the AudioEffectsLayer vptr resolves via `0x5346e4` to `AudioEffectsLayer::setRainActive(bool)`.
- `PlayLayer::startGame()`, `0x195660`, 68 bytes: `scheduleUpdate()` (`19566a`), set `+0x227` true (`195674`), make `+0x1ec` player visible via virtual slot `+0x74` (`195690`), then `resetLevel()` (`195696`).
- `GameManager::resetMusic()`, `0x1a5928`, 36 bytes: assigns the empty C string (literal `0x45b038`) to the member at GameManager `+0x140` through the compiler's string call. It is not an additional SimpleAudioEngine stop. The callee at `0x419764` computes `strlen`, then tail-calls the three-argument operation `(this, source, length)` at `0x419610`.

## 6. Compiler match and differential verification

- The init translation unit uses GCC 4.4.3 with `-march=armv5te -mtune=xscale` and the existing Thumb/O0 profile. XScale tuning leaves the target ISA unchanged but selects the original inline Cocos RGB copies and blend-aggregate member stores; the default ARM tuning lowered some of those to `memcpy` or load/store of out-of-line constants.
- Keep the member callback as an actual derived-to-base member-pointer conversion through the `CCLayer -> CCNode -> CCObject` view. The reinterpret form behaved the same with this zero-adjustment pointer, but generated different literal-load and temporary-store instructions.
- Express the player start-position and attempt-label position assignments through the `CCNode` ABI view while retaining virtual dispatch. Naming the derived receiver for either expression changes temporary register selection in GCC 4.4.3. The source retains Cocos geometry temporaries, separate singleton calls, and the level/audio string return-value lifetimes directly.
- Link-time data/GOT placement resolves only original addresses for candidate literals and symbols. Neither the matching build nor these source changes insert original instructions.
- `python3 tools/check_init.py /path/to/pinned.apk /path/to/play_init/gameplay.elf` compares the reconstructed body with the original under the same isolated engine doubles. The five cases cover base-init failure, default and parsed settings, wide viewport and optional ownership, create-failure cleanup, and full create/scene handoff. The fixture records graph order, retained references, render/audio inputs, and deferred startup; it does not implement a production renderer or audio backend.
