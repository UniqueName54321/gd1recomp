# Camera shake and gravity sweep

The matching [camera effects slice](../src/visual_camera_effects.cpp) is
isolated from gameplay linkage. It does not implement a renderer or replace
Cocos action classes.

- `PlayLayer::shakeCamera(float)` sets the shake latch (`+0x1d8`) and
  sets the shake amplitude (`+0x1dc`) to 3. It starts a delay followed
  by the existing `stopCameraShake` callback on the PlayLayer itself.
  Starting the sequence does not immediately stop the shake.
- `PlayLayer::playGravityEffect(bool)` places a temporary additive sprite
  on the root layer at z=0. Its X scale is window width divided by
  texture width; Y scale is 2.5. The endpoints are at half window width and
  just beyond the vertical window bounds, inset outward by half the
  scaled sprite height. Thus the full sprite starts and ends off-screen
  even for a wider viewport.
- Inverting gravity sweeps upward with yellow; restoration flips the sprite
  and sweeps downward with cyan. Both use a 0.4-second move followed by
  `CCNode::removeMeAndCleanup` on the temporary sprite. The owning child
  attachment precedes position, color and action setup.
- Both callbacks are typed pointers to members. GCC emits a zero receiver
  adjustment and an original-address GOT reference; the verifier checks
  those bytes as part of the symbols. No overlay graphics or Cocos binaries
  are required in the repository; only the short resource identifier is
  provided to the game-facing API.

[ARM tests](../tools/check_visual_effects.py) exercise both directions at
two viewport sizes and multiple shake durations. They verify geometry,
color, blend, parent and action sequence against the original using
controlled Cocos calls.
