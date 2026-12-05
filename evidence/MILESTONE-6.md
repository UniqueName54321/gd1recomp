# Milestone 6: final gameplay cleanup and first level-loading slice

## Results

**238 exact symbol matches**, including all 229 from Milestone 5 with no
regressions. Nine new exact functions add **2,426 bytes** of verified
executable symbol spans. They are RobTop game code.

| New exact function | Original ARM bytes |
| --- | ---: |
| `GameObject::stringSetupToDict(std::string)` | 188 |
| `GameObject::objectFromString(std::string)` | 1516 |
| `GameObject::createObject(const char*)` | 144 |
| `GameObject::create(const char*)` | 128 |
| `GameObject::getBallFrame(int)` | 64 |
| `LevelSettingsObject::init()` | 104 |
| `LevelSettingsObject::create()` | 122 |
| `GJGameLevel::getLevelString() const` | 32 |
| `PlayLayer::create(GJGameLevel*)` | 128 |

Two behavioral translations are not counted as exact.

- `PlayerObject::flipGravity(bool)` is unchanged. After checking
  declaration order, scope and lifetime, the remaining 14 stack-byte
  differences could not be removed without degrading the match. See
  [gravity compiler notes](flip-gravity-milestone-6.md).
- `LevelSettingsObject::objectFromString(std::string)` is recovered
  and passes original-vs-rebuilt tests for both header paths. GCC 4.4.3
  lowers the second palette copy to `memcpy` rather than the original
  halfword-plus-byte sequence. Its fixture is linked away from the next
  original method because the C++ body is 840 bytes instead of 832.

## Toolchain and scope

The level slice uses a separate linking fixture (`build/level/gameplay.elf`)
so its partial class definitions are not linked as if they were production
engine headers. The matcher uses the original addresses of stripped C++
runtime functions and internal game helpers to resolve their calls, and
checks separately placed string data against the original. Compiler-emitted
constructors from skeletal views are discarded as whole functions; the exact
factories call the pinned original constructors as dependencies. No
instructions were manually patched or copied from the APK.

See the [level-loading map](../reference/LEVEL-LOADING.md) and
[coverage tracker](../PROGRESS.md). The scene factory and individual
object-record parser are exact. `PlayLayer::init` and
`PlayLayer::createObjectsFromSetup` are traced but not reconstructed as
complete routines. The frame dictionary, tokenizer internals, and Cocos
engine still depend on the original game. This is not a runnable rebuild.

## Verification

The complete match report is in [arm-byte-matches.tsv](arm-byte-matches.tsv),
the original 229-match roster in
[the Milestone 5 snapshot](arm-byte-matches-milestone-5.tsv).
The matcher still requires every original collision dispatch-table byte to
match independently.

- All **59 existing differential cases** still pass: 32 collision and 27
  motion.
- **19 new level-entry differential cases** pass. The emulator uses original
  ARM code versus rebuilt functions with intentionally synthetic string,
  dictionary, factory and engine collaborators.
- The progress tracker has **9 unit tests** and treats executable symbol
  spans, including any in-symbol literal pools, separately from external
  data tables. It does not assign stripped/unattributed code to RobTop.
