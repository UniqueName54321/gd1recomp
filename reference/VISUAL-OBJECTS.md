# Object visibility and entry effects in Geometry Dash 1.0

The recovered visual object slice uses the APK's section array, runtime vtables
and engine ownership calls. These are exact linked ARM/Thumb spans:

| RobTop function | Code address | Span bytes |
| --- | ---: | ---: |
| `PlayLayer::updateVisibility()` | `0x198094` | 936 |
| `PlayLayer::applyEnterEffect(GameObject*)` | `0x198450` | 1,172 |
| `PlayLayer::getRelativeMod(cocos2d::CCPoint,float,float,float)` | `0x1988e4` | 404 |
| `GameObject::activateObject()` | `0x1b8218` | 248 |
| `GameObject::deactivateObject()` | `0x1b8310` | 160 |
| `GameObject::setOpacity(unsigned char)` | `0x1b95b0` | 102 |
| `GameObject::setVisible(bool)` | `0x1b96cc` | 222 |

## Culling and fade

- The displayed section range is inclusive: the left endpoint is
  `floor(cameraX / 100) - 1`, and the right endpoint is
  `ceil((cameraX + windowWidth) / 100) + 1`. Negative indices and indices
  at/above the section-array count are skipped. The routine constructs
  a viewport rectangle even though the remainder of this function does not
  intersect it with the object.
- The pass first activates every object in the new range. Types 8 and 10
  take the audio scale; type 7 gets a fade inset of 40% of its scaled
  texture width. Opacity comes from the object's real X position, a
  70-unit fade range, and the pinned virtual screen-right query. An object
  with the no-transform flag still takes the preceding paths, but skips
  opacity and entry effects.
- A second, independent pass visits the previous inclusive range and calls
  `deactivateObject` for each valid object. The two ranges may overlap:
  the object-side visibility latch, not an explicit range subtraction,
  controls whether a visit removes it. The new endpoints then replace the
  previous stored bounds at `+0x1bc` and `+0x1c0`.
- `getRelativeMod` chooses the appropriate left or right fade width,
  applies the inset, floors that width to 1, and saturates the quotient
  to 0–1 with the original float comparisons. The arithmetic order and
  IEEE comparison behavior are retained.

## Enter effect and object ownership

- An object without a cached effect adopts the scene's active effect at
  `+0x154`. The effect uses the same relative modifier with 60-unit
  ranges and no inset. The case table maps 2 to scale-in, 3 to scale-down,
  4 and 5 to vertical shifts, and 6 and 7 to horizontal shifts. Other
  values restore position and normal scale. Type 8 skips scale restoration
  and scale effects, but not all translation effects. A factor of exactly
  0 or 1 clears the object's cached effect.
- The first activation marks the object active, then sets visibility,
  registers tracked state objects, attaches the base sprite to its saved
  parent, and optionally attaches a glow overlay to the additive sprite
  batch. Start-hidden objects skip those visible-side operations.
- Activation clears the visibility latch even for an already-active
  object. Setting visibility marks the latch. Deactivation without a
  marked latch marks it and stops. Otherwise, an active object becomes
  inactive, hides, unregisters its state, and is removed from its parent
  without cleanup alongside the optional glow overlay. An inactive object
  is left alone.
- The visibility override resets particles only on a transition to
  visible and stops them only on a transition to hidden. It then forwards
  visibility to the base sprite and optional overlay. The opacity
  override forwards to both; the overlay conversion reproduces the
  original signed-to-float-to-byte lowering.

## Verification

These routines require the existing deferred-stack GCC profile. The
entry-effect switch's **32-byte external relative dispatch table** is
placed at `0x45adfc` and verified separately from executable bytes. No original
code or table bytes are injected into the rebuilt fixture. The ABI views
record the precise overridden members so GCC evaluates the receiver and
aggregate temporaries in the original order.

The object-state ARM differential harness runs both the original and
rebuilt bodies. On the activation and deactivation cases, nested virtual
visibility calls execute that side's actual override. External Cocos
and scene state operations are ABI mocks. Tests cover latch transitions,
hidden objects, registrations, parent and overlay attachment/detachment,
particle reset/stop, unchanged visibility and overlay opacity.
