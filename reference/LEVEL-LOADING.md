# Original 1.0 level-loading map

Addresses below are original ELF virtual addresses, with the Thumb bit
cleared. Refer to [level call sites](../evidence/level-call-sites.tsv) for the
ordered original direct calls; it excludes indirect virtual calls.
Milestone 7 matches the scene parser itself. The remaining large stage,
`PlayLayer::init`, has [ordered reconstruction notes](PLAYLAYER-INIT.md).

## PlayLayer construction and initialization

| Original entry | Status | Verified boundary |
| --- | --- | --- |
| `PlayLayer::create(GJGameLevel*)` `0x193bd4` | Exact | Value-initializes a 0x254-byte layer, calls its original constructor, calls `init(level)`, then autoreleases on success or deletes on failure. |
| `PlayLayer::init(GJGameLevel*)` `0x193c58`, 6,660 bytes | Traced, not rebuilt | Calls the Cocos layer initializer first; allocates retained arrays and builds sprite/batch/ground/UI state; creates the player; retrieves the level string through the retained level pointer at +0x1f0; calls the scene parser at `0x194f4a`. If settings at +0x148 are still null afterward, it creates and retains default settings. Later setup includes audio and music reset. |
| `GJGameLevel::getLevelString()` `0x210df0` | Exact | Copies the old GNU string stored at +0x134. It does not decode or parse it. |

## Scene parser and per-record dispatch

`PlayLayer::createObjectsFromSetup(std::string)` at `0x1967e8`
(2,680 bytes) tests against a single space and the empty string before the
normal record path. At `0x196906`, an internal splitter receives the level
text and the **semicolon** delimiter. The parser passes index 0 to
`LevelSettingsObject::objectFromString` and retains the result. It starts
ordinary records at index 1, invokes `GameObject::objectFromString` at
`0x1969a6`, and inserts each primary object into a section and the master array.
Objects with `getShouldSpawn()` also enter the trigger/spawn array. Objects
are initially hidden and routed to the normal or additive batch; the latter
can inherit the player color. Rod frames acquire a colored scaled ball,
and the portal-front frames acquire the corresponding back companion
with its transform copied. Key 31 updates the rightmost start marker.
The end portal is placed at
`max(viewRight + 300, furthestObjectX + 340)` and y=225. Its spawn
position is 300 units before that X. The end is added to a section and the
trigger/spawn array (not the master list). The compiled scene parser is
an exact 2,680-byte match.

The independently matched record path splits **comma** tokens into pairs,
asks the dictionary for fields, and resolves field 1 through the original
`GameObject::keyToFrame` (now matched; see [frame notes](FRAMES.md)). Fields 2 and 3
supply integer coordinates, with a +90 Y offset; fields 4 and 5 are flip
flags, and field 6 is integer rotation. The loader sets the numeric object
key; key 9 gets object depth value 2. It sets glow/custom state, flips,
current and starting rotation, and starting position. If the resolved frame
is a background/ground tint editor sprite, fields 7–9 supply RGB and field
10 supplies duration. The frame dispatch uses `RingObject::create` for
`ring_01_001.png`, otherwise `GameObject::create`.

Settings initialization produces background `(40, 125, 255)`, ground
`(0, 102, 255)`, and track 0. The reconstructed settings parser only runs
its color/track setter path if `kS1` exists. `kS1..kS3` are background RGB,
`kS4..kS6` ground RGB, and `kA1` supplies the track. That parser passes differential cases and matches the full original
symbol span as of Milestone 8.

Tests use synthetic inputs and test doubles for engine/runtime and
frame-mapping calls. The observed format is the pinned binary's, not an
attempt to accept modern levels or to add parser safety not present in 1.0.
