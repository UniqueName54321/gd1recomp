# Milestone 3: the 1.0 gameplay loop and movement

All observations refer to the supplied Android 1.0 APK, version code 2.
"Spawn" and "camera tween" here refer to methods found in that binary. They
do not mean that Geometry Dash 2.2's editor triggers or camera controls
are present.

| Function | Original ARM address | Check |
|---|---:|---|
| `PlayLayer::update(float)` | `0x1974dc` | All 708 bytes match |
| `PlayerObject::updateJump(float)` | `0x1b3b60` | All 1,816 bytes match |
| `PlayerObject::playerIsFalling()` | `0x1b5a60` | All 180 bytes match |
| `PlayerObject::updateShipRotation()` | `0x1b3a04` | All 300 bytes match |
| `PlayerObject::hitGround(bool)` | `0x1b5e58` | All 420 bytes match |
| `PlayerObject::update(float)` | `0x1b3348` | Translated C++; same observed behavior in seven ARM cases, not byte-identical |
| `PlayerObject::flipGravity(bool)` | `0x1b55c8` | Translated C++; same observed behavior in five ARM cases, not byte-identical |

## What the original does

- The gameplay loop saves real-time delta for the audio step, scales its
  movement delta by 60, and caps the result at 2. It resets object state,
  updates active objects, snapshots the player's position, and normally
  divides the delta by 4. It runs four player movement / collision
  substeps at that smaller delta unless a collision changes the freeze
  flag. It then updates ship rotation (when flying), object state,
  camera, visibility, and the spawn queue. The audio call still uses
  real-time delta, not the scaled movement delta.
- The player update scales its incoming delta by 0.9. In normal motion
  it runs the jump step, then advances X and Y by the corresponding
  velocity times that delta. The same method also updates position trails
  and particles. A dead or locked player takes distinct paths.
- Jump integration preserves the original float-to-double conversion
  order. Cube launches use `jumpStart * flipMod()`. Airborne cube
  motion integrates `yVelocity -= gravity * dt * flipMod()`. The
  terminal-side clamp is -15 with normal gravity and +15 with flipped
  gravity. The ship has its own button-dependent acceleration multipliers
  and asymmetric speed clamps. Hitting the ground zeros vertical
  velocity and restores jump eligibility.
- `flipGravity(bool)` takes the desired gravity orientation. A request
  for the existing orientation returns without changes. A state change
  halves existing vertical velocity, changes the particle emitters, and
  updates the ship's vertical orientation. Gravity direction then comes
  from the existing `flipMod()` sign; the flip routine doesn't negate
  vertical velocity itself.

## How it was checked

The byte verifier recompiles the C++ with NDK GCC 4.4.3 and links direct
calls at the APK's original addresses. For the player update's callback
reference, it resolves the compiler's two GOT relocation types using the
APK's data relocation table and GOT address. It does not use the APK's
instructions as backfill or mask differences. Translated functions are
reported separately from exact matches.

The motion test runs the original ARM instructions and separately the
compiled reconstruction against the same synthetic player/scene objects.
It compares touched player state, bit-level velocity/coordinates, and
recorded effects, including collision substep order and early stop, audio
delta, jump/fall/ship cases, landing, and repeated gravity changes. Engine
calls which require real scenes, particles, actions, or rendering are
stubbed; results are not a test of the full Android runtime or all paths.

Run the matcher described in the root README before the motion test.
With [Unicorn](https://www.unicorn-engine.org/) installed for Python:

```sh
python3 tools/check_motion.py "$APK" build/gameplay.elf
```

The focused decompiler listings were used as diagnostic output and are
not distributed in the public repository. Unlike the first export, the focused run
uses a soft-float-capable ARM language selection and disables auto-guessing
non-returning functions. These are still pseudocode; the hand-checked
C++ and verifier are authoritative.

This is not a standalone game. The gameplay frame calls the original
collision and camera routines; their full implementations, scene setup,
engine linkage, and Java/JNI integration are not part of this pass.
