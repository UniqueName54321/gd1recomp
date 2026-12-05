# Milestone 4: collision handling

This adds the collision stage used by the main gameplay loop from Milestone 3.
The supplied version-code-2 APK is still the only byte-match target.

## Byte matches and translations

Ten additional functions match across their entire linked ARM/Thumb symbol
spans: the independently scaled object hitbox, the six Cocos rectangle edge
and midpoint helpers, rectangle point containment and intersection, and
`PlayerObject::ringJump()`. The project total is **225 exact matches**.

The following three functions are C++ translations that pass the supplied
behavior tests but whose bytes are **not** identical:

| Function | Original ARM address | Original bytes | Rebuilt bytes |
| --- | --- | ---: | ---: |
| `PlayLayer::checkCollisions(float)` | `0x1977a0` | 2292 | 2248 |
| `PlayerObject::collidedWithObject(float, GameObject*)` | `0x1b43f0` | 1544 | 1564 |
| `PlayerObject::checkSnapJumpToObject(GameObject*)` | `0x1b49f8` | 924 | 924 |

The original and generated dispatch tables were compared locally; the
raw table bytes are omitted from the public release. The rebuilt table
points to the corresponding cases in the translated dispatcher, so its raw
entries differ. The solid contact translation is bigger than its original
slot and is linked into a separate verification-fixture section, not
overlaid onto the subsequent method. This fixture is not a game binary.

## Collision behavior

- The scanner checks the previous, current, and next valid sections, in that
  order, and queues type-2 hazards for a second pass. Hazards can therefore
  test the player's position *after* solid contact has moved it.
- Numeric types 3 and 4 are gravity portals, 5 and 6 switch ship mode, 9 is a
  jump pad, and 10 is a jump ring. Types 7 and 8 use the same solid contact
  branch as the dispatch default. Pad and ring activation is gated by the
  object's activation state.
- Solid collision uses current/previous vertical position and distinguishes
  cube and ship contact, including inverted landings. The lateral death check
  uses a hitbox scaled to 30% of the full width and height. A landing can
  trigger a horizontal snap for the original block transitions; that snap
  moves the player by at most one unit per call.
- An axis-aligned rectangle touching another at its boundary counts as an
  intersection. The Cocos rectangle's ARM layout has x/y at offsets 48/52
  and width/height at 80/84.

## Verification and limits

Use `tools/match.py` as described in the main README, then with the Python
Unicorn package installed:

```sh
python3 tools/check_collisions.py "$APK" build/gameplay.elf
python3 tools/check_motion.py "$APK" build/gameplay.elf
```

The 32 collision cases compare original and rebuilt ARM behavior with
synthetic objects (including one scanner-to-solid integration case). Tests
check state changes and ordered calls. Most Cocos methods, audiovisual
effects, object state callbacks, and portal/pad side effects use test doubles;
this is not exhaustive equivalence across real levels. The 27 prior motion
cases also pass. Targeted Ghidra listings (generated locally) are research aids,
not the C++ implementation. The underlying engine, remaining portal/pad effect
routines, Android integration, and playable rebuild are not delivered here.

A negative control changed the rebuilt cube floor from 105 to 103 in a
temporary copy. Byte verification (which allows this routine's translated
status) still passed, but the differential ground-clamp case correctly
detected the change. See [negative control](arm-collision-negative-control.txt).
