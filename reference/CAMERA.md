# PlayLayer camera follow, bounds, and scenery

`PlayLayer::updateCamera(float)` occupies 2,464 bytes in the pinned APK, at
Thumb code address `0x198d58` (symbol value `0x198d59`). The [matching C++](../src/camera.cpp)
uses an isolated Android ARM ABI view. Offsets below are ELF addresses and
members are relative to `PlayLayer` unless specified.

## Follow and bounds

- At `198d60..198dd0`, capture the viewport size, form the horizontal
  offset `pad = width / -2.0f + 75.0f`, and copy both the camera point at
  `+0x1f4` (X/Y at `+0x20c/+0x210`) and the player's current position. The
  input delta is spilled in the prologue and is not used to scale this
  routine's fixed follow step.
- In cube mode (`198de6..198fe4`), start with top inset 90 and bottom
  inset 120; swap them when gravity is flipped. When player Y crosses
  the top bound `wantedY + height - top`, target
  `playerY - height + top`; otherwise when it crosses the bottom
  bound `wantedY + bottom`, target `playerY - bottom`. The comparisons
  fetch the player position again; the target arithmetic uses the earlier
  copy. In normal gravity, if last-ground Y is exactly 105 and player Y
  is at or below the upper threshold, override the vertical target to 0.
  No last-ground query occurs in the flipped-gravity branch.
- In ship mode (`198fe6..199050`), target the larger of 0 and the flight
  center at `+0x13c` minus half the viewport height. Smooth toward the
  target as `wantedY += (targetY - wantedY)/divisor`, with divisor 10 in
  cube mode or 30 in ship mode. Then apply first a floor of 0, then a
  ceiling of `1140 - height` (`199058..199124`). Preserve that order:
  it is not an unordered min/max clamp with repaired bounds.
- Recompute wanted X from current player X plus `pad`; if `+0x1b5` is
  set, floor X at 15 (`199126..1991ac`).
- Unless both axis tweens are active, compute the end bound from
  `endPortalX (+0x1cc) - width + screenLeft`. If the portal X is positive,
  cap wanted X to that bound. When the remaining distance is strictly
  less than 50, request `moveCameraToPos` toward the cap and
  `endPortal.y - height/2` (`1991ae..1992ee`).
- Read the tween flags at `+0x1b6/+0x1b7` again after the possible
  movement request. Commit wanted X and Y individually only for axes
  that are not tweening (`1992f2..19932e`).

## Rendering and shake

The render-side point is a **copy** of the committed camera point.
When `+0x1d8` is set, take two independent draws from the same
`lrand48` wrapper used by scene initialization. Each float offset is
`(float(draw)/2147483648.0f * 2.0f - 1.0f) * shakeAmount` with magnitude
from `+0x1dc`. Apply them to the render-side point, never to stored
camera X/Y (`19933c..199402`).

Apply the resulting point in this order:

1. Query the level-layer camera twice and set center `(x,y,0)`, then eye
   `(x,y,1)` (`19941c..199460`).
2. Move the background to `((pad-x)*0.1, -y*0.1)`, adding the stored
   background tile width until X is no longer less than negative one tile
   width. Move the ground sprite to `(pad-x,90)` with the same wrap using
   its own width (`199464..1995ee`). These are one-direction loops:
   positive X is not wrapped, and equality at negative one tile width
   does not trigger another addition.
3. Set the ground parent layer position to `(0,-y)`, and move the glitter
   emitter to the camera-view center `(x+width/2,y+height/2)`
   (`1995f0..1996a0`).

The match preserves old GCC 4.4.3/ARMv5TE float comparison lowering, repeated
virtual calls, and Cocos point lifetime/receiver conversions. Source-equivalent
rewrites can change bytes: the insets are stored as independently initialized
locals and swapped, and the ceiling is compared with the bound as the left
operand. [The visual ARM suite](../tools/check_visual.py) compares the original
and rebuilt gameplay routine using synthetic camera/node dependencies, not a
production graphics backend.
