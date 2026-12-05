# Specialized object construction: rings

The pinned Android 1.0 executable exports 14 RingObject routines. This slice
reconstructs the 13 that were not already matched (1,114 executable bytes).
The existing practice-mode reset match is preserved.

- **Factory and lifetime.** The factory value-initializes 792 bytes and invokes
  the ring constructor. The constructor runs the base GameObject constructor
  and installs the primary and two secondary vptrs. The frame-name initializer
  honors failure from GameObject; on success it queries the window size even
  though the result is unused. The factory autoreleases an initialized ring
  and routes failed initialization through the deleting destructor.
- **Flags and scheduling.** Activating a ring consumes it and clears the
  pulse-scheduled flag through the virtual power-off entry. Power-on writes
  the powered flag every time, but only schedules new Cocos actions when the
  pulse-scheduled flag was clear. The two circle callbacks are scheduled at
  0 and 0.06 seconds. Power-off clears the scheduling flag; it does not
  directly stop actions or clear the powered flag. The prior practice reset
  calls the base reset, clears consumption and invokes power-off.
- **Presentation.** The position and visibility overrides forward to
  GameObject; recoloring here is a no-op. The scale override adds 0.3 and
  clamps the result to 1.2. Each circle callback creates a wave with radii
  5 and 55 over 0.25 seconds, sets its position from the ring, adds it to
  the current game layer with z-order 0, and sets circle mode 1.

The verifier strips compiler-generated ABI scaffolding and resolves the
vtable import by address. It does not copy the original vtable into the
linked matching fixture. The C++ layout declarations are limited to the
verified ARM ABI, not general Cocos headers.

Run the ARM differential suite with:

```sh
python tools/check_object_special.py "$APK" out/match/gameplay.elf
```

It executes the original and rebuilt Thumb bodies against identical
controlled peers and compares the recorded calls, flags and numeric
arguments. The tests do not claim Android rendering, timing or a standalone
game build.
## Circle-wave action setup

The ring callback feeds the original wave factory's ordinary (non-flicker)
branch, but both paths of the shared helper are matched and tested. The
ordinary branch eases radius expansion and opacity fade in parallel,
then removes the node. The flicker branch expands the radius throughout
and runs separate half-duration fade-in/fade-out tweens in parallel with
the expansion. Both schedule directly on the director's action manager
and neither requires adding the node to the scene first. Default settings
are white, opacity 255, opacity modifier 1, circle mode 0, line width 2,
and no follow target. Destruction releases a retained target, when present,
before destroying the point member and base node.

```sh
python tools/check_object_special_wave.py "$APK" out/match/gameplay.elf
```

This verifies action construction, registration, allocation and destruction
against controlled Cocos peers. It does not exercise actual rendering or
the progression of Cocos actions over time.
