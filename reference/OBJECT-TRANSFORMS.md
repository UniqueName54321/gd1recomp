# Collision modifiers, transforms and glow

The following six GameObject methods match the original ARM symbol spans
with the pinned XScale/deferred-stack profile: `customScaleMod` (448 bytes),
`setPosition` (300), `setRotation` (110), `setFlipX` (136), `setFlipY`
(136), and `addGlow` (244). The 45-entry glow switch table matches as
separate read-only data, not executable coverage.

## Frame-specific collision modifiers

The ordered tests in `customScaleMod` are distinct from the numeric
setup switch and the frame-type classifier.

| Rule, in order | Horizontal modifier | Vertical modifier |
| --- | ---: | ---: |
| Contains lowercase `spike` | 0.2 | 0.4 |
| Contains lowercase `pit` | 0.3 | 0.4 |
| Exactly `bump_01_001.png` | 0.2 | 0.6 |
| Exactly `ring_01_001.png` | 1.2 | 1.2 |
| Otherwise | unchanged | unchanged |

These are collision multipliers, not the sprite's displayed scale.
Existing exact `getObjectRect()` passes the stored multipliers to the
scaled overload, which multiplies the stored collision dimensions and
centers the result on the object's real position. The ID setup path
can select different modifiers or force a 30×30 base size. Do not
apply the frame-only table as a postprocess to numeric setup.

## Attached sprite effects

Position updates the base sprite first. When an attached particle is
present, the method reads texture width and height separately, forms a
half-size point, and adds the stored particle offset. It converts that
point through the object's world space and the gameplay layer's node
space before positioning the particle. The glow receives the original
position argument. The point addition is a placed original helper, not
part of this milestone's claimed matches.

Rotation updates the base sprite, then the glow and the particle.
Flipping passes through to the sprite and glow, but the particle
receives an absolute axis scale of `-1.0f` or `1.0f`, not an
incremental or multiplicative change to its old scale.

Glow creation is skipped in edit mode. IDs 1–4, 6–8, 35, 39, 40 and
44 take the same creation branch. That branch uses the original suffix
helper to obtain the sprite name, retains the newly created sprite,
then sets its position and opacity 255. The GameObject lifetime owns
the release, described in [initialization notes](OBJECT-INIT.md).
The suffix helper and Cocos asset loader remain dependencies.

The 31 transform differential scenarios use identical synthetic Cocos
objects and compare ordering, coordinates, scale signs, rejection and
ownership events. They do not test rendered graphics. The integrated
record-flow suite separately exercises real collision rectangle bodies
and checks the interaction between numeric setup and object creation.
