# Milestone 5: matching cleanup

Scope: the five behavioral translations listed at the end of Milestone 4.
This pass does not add level parsing, scene initialization, or engine
integration.

| Function | Original bytes | Milestone 5 verdict |
| --- | ---: | --- |
| `PlayerObject::update(float)` | 1600 | Exact |
| `PlayerObject::collidedWithObject(float, GameObject*)` | 1544 | Exact |
| `PlayerObject::checkSnapJumpToObject(GameObject*)` | 924 | Exact |
| `PlayLayer::checkCollisions(float)` | 2292 | Exact, plus all 32 dispatch-table bytes |
| `PlayerObject::flipGravity(bool)` | 1144 | Same length; 14 byte positions still differ |

That makes **229 byte-exact functions**. All 225 exact matches from
Milestone 4 are unchanged. The absolute byte comparison is over the entire
linked symbol; the verifier does not mask differences.

## What changed

- **Player update:** use the correct base-pointer evaluation before building
  position temporaries, and use an actual base-class conversion for the
  particle callback member pointer. The GOT entry and its relocation still
  resolve to the original callback address.
- **Solid contact and snap:** keep the narrowed collision rectangle alive
  through the death call, and recover the original position-setter receiver
  and temporary lifetimes.
- **Dispatcher:** recover the signed loop indices and rectangle lifetimes,
  including the original nested cleanup shape for leaving the hazard loop.
  The original and rebuilt eight dispatch offsets match independently.
- **Gravity flip:** recover particle setter evaluation and RGB color copies.
  The only remaining differences are Thumb stack displacements for the four
  particle-point temporaries and the second RGB local. The same-size method
  remains explicitly classified as translated. It passes the original-vs-
  rebuilt tests for normal, inverted, ship, and no-circle cases.

The verifier selects whole functions from an alternate GCC 4.4.3 compilation
that reproduces deferred stack allocation. It uses the stack-protector flag
with a raised buffer threshold to observe that allocator without introducing
canary instructions in the selected functions. The verifier rejects canary
references there, renames assembler-local labels to prevent collisions, and
copies no original instruction bytes into the rebuilt source or ELF. These
are verification fixtures, not a production build profile.

## Reproduce

Run `tools/match.py` as described in the main README and then:

```sh
python3 tools/check_collisions.py "$APK" build/gameplay.elf
python3 tools/check_motion.py "$APK" build/gameplay.elf
```

Requires Python Unicorn for those two harnesses. All **32 collision** and
**27 motion** cases pass. The tests use synthetic objects and selected Cocos
test doubles. The reconstruction still does not build into a playable game.

As a negative control, changing the floor height from 105 to 103 in a
temporary copy now makes the exact-byte verifier reject the dispatcher.
See [negative control](matching-negative-control-pass5.txt).
