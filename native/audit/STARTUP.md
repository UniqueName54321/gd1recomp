# Original startup and native boundary audit

This is a diagnostic, not a native link recipe for the recovered classes.
From repository root, with Linux GCC/binutils, Python 3.10+, and Capstone 5:

    python3 native/audit/audit.py --profile host-default --output /tmp/gd1-host.json
    python3 native/audit/startup_audit.py --apk "$APK" --host-report /tmp/gd1-host.json --link-probe --output /tmp/gd1-startup.json

For a real engine comparison, first build the standalone type probe against
the checkout pinned in [engine/README.md](../engine/README.md):

    cmake -S native/audit -B /tmp/gd1-cocos-audit -DGD_COCOS_SOURCE="$COCOS"
    cmake --build /tmp/gd1-cocos-audit --target gd1_cocos_type_audit
    /tmp/gd1-cocos-audit/gd1_cocos_type_audit
    python3 native/audit/startup_audit.py --apk "$APK" --host-report /tmp/gd1-host.json --link-probe --engine-archive /tmp/gd1-cocos-audit/engine/libgd1_cocos.a --output /tmp/gd1-startup.json

The audit verifies the APK hash, scans control flow of 33 selected original
startup/lifecycle routines, follows three pinned switch tables, labels direct
calls from original symbols and PLT entries, and joins this to matching
evidence and actual host archive exports. It enumerates but does not guess
indirect targets. Static ordering is not an execution trace. The JSON includes
call metadata and selected asset dimensions, never raw code or assets.

## Verified host observations

- 1,109 direct and 361 indirect call sites. 131 unique direct callees are
  outside the matching evidence, including engine and toolchain helpers.
- A rooted relocatable link of compilable matching TUs retains 1,179 unresolved
  names, including synthetic ABI slots. The pointer, CheckpointObject and
  PlayerObject guards still reject their three original TUs on LP64.
- Adding the real Cocos comparison archive fails before executable linking:
  matching gameplay.cpp and upstream CCGeometry.cpp both strongly define
  CCRect::CCRectContainsPoint and CCRect::CCRectIntersectsRect. Isolate the
  algorithms under native names rather than suppressing duplicate checks.
- The standalone type probe compiles, links and passes a geometry test against
  actual Cocos2d-x 2.0.4. Host sizes in bytes: CCPoint 32, CCSize 32, CCRect 88,
  CCNode 352, CCSprite 712, CCLayer 400, CCObject member callback 16. Equal
  geometry sizes do not imply identity for object inheritance or callbacks.
- Upstream uses CCSpriteBatchNode::createWithTexture(texture, capacity)
  rather than Android create(texture, capacity). Its getTextureRect is
  header-inline, not an archive export; setTexParameters does have the same
  mangled name. Audio, Android viewport getters, and application GameManager
  and ObjectManager services require typed host implementations.
  See [N1 ABI findings](README.md) for the old GNU string and ILP32 boundaries.

## Original boot order

1. Create the scene and PlayLayer. Base-layer initialization must succeed
   before publishing current state through GameManager, retaining the level,
   and querying the viewport.
2. Create level space, retained arrays, normal/additive batches, ground and
   masks, glitter, and scenery. Then create effects manager, HUD, and player.
   Player init clamps icon frame IDs to 1–13, builds the two cube sprites and
   hidden ship sprite, then adds exhaust, trail, streak and land effects.
   Native player presentation needs the app's color choices, current layer
   and secondary-color operation as well as real Cocos drawing.
3. Allocate sections and parse level text. Construct each GameObject and
   optional glow, particles and companions; assemble master/batch/section
   membership and trigger order. ObjectManager::instance/getDefinition selects
   a custom definition or ordinary sprite-frame initialization. The original
   parser lacks a post-factory null guard; a native parser should not copy that
   failure behavior.
4. Add the synthetic end portal and default settings if needed, place the
   player, add ground lines/shadows, preload music and chart, attach the
   attempt label, initialize camera and visibility, and apply colors.
5. Startup schedules a one-second delay followed by startGame, which schedules
   update and resets the first attempt. Subsequent retries and the finish
   chain use their own ownership, audio, stats and UI boundaries.

See [original init trace](../../reference/PLAYLAYER-INIT.md),
[object flow](../../reference/OBJECT-FLOW.md) and [camera](../../reference/CAMERA.md)
for original offsets, ABI and branch conditions.

## Visual anchors across these boundaries

Pinned assets: 1020×723 game sheet, 512×512 game_bg_01_001.png and 128×128
groundSquare_001.png. Background anchors bottom-left at root z−1, tint
(40,125,255). Ground anchors top-left at y90 under ground layer z3, tint
(0,102,255). The floor line is 444×2. Portal 01's front is rotated and trimmed
in the atlas, with offset (5,0), trim 25×72 and source 35×72. Ground shadows
are likewise rotated/trimmed, rather than raw axis-aligned atlas crops.

Y is up and serialized object Y receives +90. Without a marker the player
starts at (0,105). Camera X uses 75−width/2 and live clamp 15; vertical
clamp is 0 through 1140−height with cube/ship interpolation divisors 10/30.
Background parallax scales horizontal and vertical movement by 0.1.
The synthetic end is at Y225 and X=max(screenRight+300, furthestObjectX+340).
