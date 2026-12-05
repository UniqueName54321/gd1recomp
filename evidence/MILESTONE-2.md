# Milestone 2: gameplay, with calls and virtual dispatch intact

41 newly matched methods. Every function is compared from its original entry
point through the end of its ELF symbol. The cumulative list of 210 methods
is `arm-byte-matches.tsv`; `src/gameplay.tsv` is the new subset.

Examples:

- `PlayLayer::checkSpawnObjects` (0x00198c80): while there is a pending
  object and its stored spawn X is strictly less than the player's X,
  call its virtual trigger and remove it from the front of the queue.
- `PlayLayer::addToSection` (0x00197290) and `reorderObjectSection`:
  reconstruct how section arrays are extended and how an updated object
  moves from its previous section. Play and editor section lookup both
  floor X divided by 100.0f. Ghidra treated the temporary point's destructor
  as non-returning in these routines and lost the rest of the bodies.
  The C++ follows the disassembly, including those bodies.
- `PlayLayer::cameraMoveX` and `cameraMoveY`: stop the prior tagged
  action, set the active flag, create the tween with the original key,
  ease it, tag it and run it. The `cTX` and `cTY` bytes are also checked.
- Checkpoints: mark, retrieve, remove and store the checkpoint in the
  appropriate scene section. Player rotation and lock/particle/streak
  routines are matched separately.
- Object updates include a virtual call to power off, position changes
  and forwarding scale changes to the glow sprite.

## What the linker verifies

The matcher emits one section per reconstructed method, then places each
at its original virtual address. Unrecovered dependencies are typed,
uninitialized symbols at the corresponding original ARM or Thumb address.
This reproduces branch relocation, including ARM/Thumb mode changes,
without borrowing any original code bytes. The resulting ELF is a matching
fixture, **not a playable replacement**. Constants, padding and branches
within each matched function are compared without masking.

## Next integration boundary

`PlayLayer::update`, `PlayerObject::update` and `updateJump`,
the collision paths, and level initialization still need manual
reconstruction. Those methods need more complete class layouts and
recovering original engine behavior. The checked virtual dispatch slots
in `src/gameplay.cpp` are verified for their uses here, not complete class
or vtable definitions.
