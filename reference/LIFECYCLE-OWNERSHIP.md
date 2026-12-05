# Player and play-layer ownership ABI

Milestone 10 matches the complete-object constructors and exported destructor
entries for both classes. [The isolated ABI view](../src/lifecycle_owners.cpp)
describes only the layout needed by GCC to emit the verified code. It is not
a reconstructed Cocos hierarchy. Its unresolved placeholder vtable slots
never enter a linked fixture. The fixture places address-only references to
the original vtables, checks GCC's derived vtable shapes, and uses ordinary
GOT relocation. No vtable function-pointer arrays are copied into the
repository, and no constructor or destructor instructions are altered.

## PlayLayer

- The complete constructor calls the Cocos layer base constructor. It sets the
  primary vptr and secondary interface vptrs at object offsets
  `+0x128/+0x12c/+0x130`. Then it constructs two embedded `CCPoint` values at
  `+0x1f4` (camera position) and `+0x228` (start marker).
- The base and complete destructors release explicit owned state in this
  order, skipping null entries: effects, sections, level, hazards, active
  objects, all parsed objects, optional legacy collection, spawn triggers,
  checkpoints, state objects, and settings. They clear GameManager's
  non-owning current-layer pointer, destroy the two points in reverse order,
  and call the Cocos layer base destructor. Child nodes remain scene-graph
  owned and are not released a second time by this body.
- The deleting variant calls the complete destructor then the original
  allocator's deallocation function. The two ARM adjustment thunks remove
  the 296-byte secondary interface bias before dispatching to the two
  corresponding Thumb destructor variants.

## PlayerObject

- The complete constructor calls the `GameObject` base constructor, sets
  the two secondary sprite-interface vptrs at `+0x128/+0x12c`, and constructs
  four embedded points (`+0x390`, `+0x3d0`, `+0x3f0`, `+0x418`).
- The complete destructor destructs the four points in reverse order and
  calls `GameObject`'s base destructor. No explicit release of the sprite
  children or the externally parented particles appears in the derived
  destructor. The deleting variant additionally deallocates the object.
- The verification view doesn't invent a runtime definition for any
  placeholder slot, Cocos method, or allocator. Calls in the differential
  ownership test stand in for engine collaborators, not implementations
  that can be deployed to a real scene.

The [constructor/destructor differential suite](../tools/check_lifecycle_owners.py)
checks vptr writes, original argument values, ordering, the null-release
case, secondary-interface adjustment, and deallocation.
