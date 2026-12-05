# Milestone 11: camera, scenery and visual gameplay

Milestone 11 builds from the public Milestone 10 commit. The
`v0.1.0` tag and its published contents are unchanged.

## Exact matching

| Scope | New verified symbols | Added exact span bytes |
| --- | ---: | ---: |
| `PlayLayer::updateCamera` | 1 | 2,464 |
| Section visibility, entry effects, object attachment and rendering state | 7 | 3,244 |
| Ship portal, player flight mode and flight-ground transitions | 3 | 2,176 |
| Camera shake and gravity sweep | 2 | 760 |
| **Total** | **13** | **8,644** |

The tracker now has **291 exact tracked symbols** and **54,936 /
352,222 RobTop-attributed executable symbol bytes (15.60%)**. All
278 Milestone 10 tracked exact matches were preserved by symbol, address
and extent. All seven separately tracked stripped helpers remain exact.
The fixed attribution rules and denominator are unchanged. The 32-byte
entry-effect dispatch table was checked independently, outside executable
coverage.

`updateCamera` now matches across the entire original function, including
follow and vertical smoothing, axis-specific tween guards and viewport
clamps, two separate shake samples, camera eye/center setup, background
parallax, and ground tiling. The source preserves single-precision
arithmetic and evaluation order rather than substituting an equivalent
modern viewport or physics formula. Scene layers and particle emitters
are still original engine collaborators, not reimplemented rendering
systems.

See [camera](../reference/CAMERA.md),
[visual object and culling notes](../reference/VISUAL-OBJECTS.md),
[ship transitions](../reference/SHIP-TRANSITIONS.md), and
[gravity and camera-shake effects](../reference/VISUAL-EFFECTS.md).
The [previous ledger](arm-byte-matches-milestone-10.tsv),
[current ledger](arm-byte-matches.tsv) and
[machine-readable report](progress.json) record the verified changes.

## Verification

All **330 ARM differential cases** are in the clean-checkout gate:
280 from Milestone 10 plus 50 new visual cases. The new cases cover
camera motion, inactive and active clamps, a cube jump, inverted camera
margins, vertical shake, viewport changes, background scrolling,
section culling and activation, sprite effects, ship transitions, and
two gravity-sweep directions. Every new case compares rebuilt ARM to
the original, with controlled Cocos and selected game collaborators.
They are not end-to-end graphics or Android playback tests.

The nine progress tracker tests, both coverage snapshots and static
initializer trace also pass. Scratch mutations to the gravity-overlay
scale and the ship exit-ring color failed byte matching and their
behavior tests. The production sources were unchanged by those controls.
