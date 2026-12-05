# End portal and the normal completion burst

The end portal now has exact source for its original 1.0 class entry points,
including the previously matched factory, spawn-X calculation, and colour
update. New public spans in this slice:

| Symbol | Code address | Bytes |
| --- | ---: | ---: |
| `EndPortalObject::EndPortalObject()` (complete) | `0x223700` | 80 |
| `EndPortalObject::~EndPortalObject()` (complete) | `0x223750` | 100 |
| `EndPortalObject::~EndPortalObject()` (deleting) | `0x2237b4` | 30 |
| `EndPortalObject::init()` | `0x223858` | 736 |
| `EndPortalObject::triggerObject()` | `0x223c20` | 604 |
| `EndPortalObject::setPosition(CCPoint const&)` | `0x223ea8` | 212 |
| `EndPortalObject::setVisible(bool)` | `0x223f7c` | 540 |
| `GameObject::createAndAddParticle(char const*,int)` | `0x1b9618` | 180 |
| `PlayLayer::showCompleteEffect()` | `0x196098` | 740 |

The two compiler-generated `cocos2d::_ccBezierConfig` constructor/destructor
entries are 42 bytes each (`0x223bc8`, `0x223bf4`) and are counted under Cocos,
not RobTop game ownership. The stripped local `CCPoint` addition at
`0x222e34` is separately verified over all 68 bytes.

## Geometry and ownership

- The object delegates to `GameObject::init` with the level-end editor
  icon, aborting on rejection. In gameplay it assigns the original
  shared zero rectangle, clears the spawn/invisible flags, sets type 7,
  and disables the usual entry transforms.
- A grouped end particle system is attached to the gameplay layer at
  z=3 with half the window height as its starting radius. The generic
  helper releases and detaches an old system before replacing the pointer;
  it then attaches, retains and stops the new system. This order is
  preserved, including the release before removal.
- The gradient sprite is attached to the additive batch, uses
  `SRC_ALPHA, ONE` blending, and scales to 1.5 times window height.
  Portal child tiles are rotated -90° and spaced every 30 units; their
  count is rounded from 1.5 times window height divided by 30.
- Position updates the base object first and independently moves the
  optional gradient and particle objects. The relative X offsets are
  -29 and -15 respectively. Visibility delegates to the base first.
  Only a false-to-true transition places the portal's start point and
  advances the particle system by one second. Ship mode uses the camera's
  vertical center; ground mode applies a minimum Y of 225.
- The complete constructor and destructor use the primary, colour and
  texture vptr address points of the original complete vtable. The
  deleting form calls the complete destructor then operator delete.
  Verification discards the synthetic vtable after checking its 732-byte
  compiler-derived shape and resolves the real address as a dependency.

## Completion sequence

- Trigger disables the UI menu and locks the player before switching on
  the completion ghost effect. It moves the player for one second on a
  Bézier curve toward `(portal.x+50, portal.y-20)`. The first control
  point is the player's start; the second has `x=start.x+40` and
  `y=portal.y+150`. Ease-in rate is 1.2. A callback to
  `PlayLayer::levelComplete` is part of that sequence, not called
  synchronously. A separate one-turn rotation is eased at rate 1.5.
- The normal completion visual effect plays the start sound, creates a
  flash in the gameplay layer and connects it to the scene-level parent
  at z=100. Flash geometry uses the screen dimensions and end portal
  position, and uses the player's colour. It starts camera shake and
  schedules `showCompleteText` for a delay of `(8+2)*0.195` seconds.
- Member callback address and zero receiver-adjustment are emitted by
  GCC using the source member pointer conversion. The fixture resolves the
  pinned GOT and literal references; no original instructions are injected.

The portal ARM differential tests exercise success and failure, visibility,
two viewport heights, particle replacement and position updates. Optional
lifetime cases use the rebuilt vptr-installing bodies with base lifecycle
dependencies mocked. Engine collaborators in the tests are fixtures,
not production engine implementations.
