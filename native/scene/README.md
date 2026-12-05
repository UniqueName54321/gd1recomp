# Native level setup reader (N2)

`gd10_native_scene` produces an owning, typed `ScenePlan` from a decoded 1.0
setup string. It is a static placement reader, not an engine or a playable
scene. The caller supplies the setup data. This module does not load or run
ARM code, decode an APK, or include any original level data.

The build selector copies unchanged reconstructed source definitions from
the same `src/` tree used for the ARM matcher:

- The scene and object tokenizers, key-to-frame conversion, and object-field
  dictionary parser.
- `LevelSettingsObject::create`, `init` and `objectFromString`, including the
  original `kS1` presence gate and RGB byte conversion.
- `GameObject::createObject`, `create`, `objectFromString`, and its C++ constructor
  and destructor bodies, applied to native **placement records**, not Cocos
  sprites. The ring factory boundary records that dispatch; the actual ring
  sprite initializer is not run.
- `GameObject::customSetup` numeric classification and explicit z overrides
  through typed fields. Its edit-mode gate suppresses particle allocation.
  The renderer receives the parsed object type, invisibility/editor/spawn flags,
  additive and player-color flags, and an optional explicit z override.
- `PlayLayer::sectionForPos` on each captured position.

Separately written, typed native adapters provide strings, the transient
object pool and field/setter interfaces. Empty input returns original default
settings. Malformed pairs, out-of-range numeric values and embedded NULs are
rejected instead of inheriting undefined behavior. We do not synthesize
sprites, hitboxes, glow, particle output, refcount/event semantics, generated
portal backs, rod balls or the end portal. A parser frame is the requested
frame, not a randomized pit sprite or a verified resource lookup.

## Attempted engine-facing integration

A direct GNU C++17 x86-64 compilation of `src/scene.cpp`, `src/play_init.cpp`
and `src/object_init.cpp` emitted object files but not compatible runtime
implementations. The old handwritten ARM interfaces reference a
`std::string::find(char const*, unsigned int)` symbol (the host uses
`size_t`), their fake vtable slot functions, pinned helper addresses, and
many not-yet-connected engine services. `src/player_init.cpp` failed at
compile time on the original `sizeof(PlayerObject) == 0x448` assertion.
Neither result is repaired by silencing a size assertion or patching output.

`PlayLayer::createObjectsFromSetup` was not used as a native whole: its original
body requires valid player color, batch parents and world/node transforms;
rod ball positions and companion object insertion depend on actual textures
and sprite hierarchy, and end-portal placement needs the real viewport. The
static plan runs the reconstructed per-object source rather than substituting
fake versions of those semantics. `PlayLayer::init` additionally depends on
director/view, texture cache, particle resources, a live player, audio and
the scheduled start callback, which are outside this adapter.

## Verification

```sh
cmake -S native/scene -B build/native-scene
cmake --build build/native-scene
ctest --test-dir build/native-scene --output-on-failure
```

The CTest uses authored records for settings, factory dispatch, placement,
classification, z overrides, tint, edge sections and malformed-input handling.
An independent local check combined the pinned setup extractor with this
library: 35,007 setup bytes yielded 1,958 native placement records with 26
distinct object keys and track 0. The APK and setup are not test fixtures.
