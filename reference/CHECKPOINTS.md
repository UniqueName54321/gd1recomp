# Checkpoint allocation, capture and ownership in 1.0

This source slice matches 32 exported RobTop symbols over 1,832 executable
bytes. The already-matched `markCheckpoint`, `storeCheckpoint`, checkpoint
array access and removal retain their existing source and byte baselines.

| Entry or group | ARM code address | Exact bytes |
| --- | ---: | ---: |
| `CheckpointObject` capture accessors (11 getter/setter pairs) | `0x193428–0x1936e8` | 682 across 22 functions |
| `PlayLayer::createCheckpoint()` | `0x19a7b4` | 328 |
| `CheckpointObject` base destructor | `0x19b82c` | 116 |
| `CheckpointObject` complete destructor | `0x19b8a0` | 116 |
| `CheckpointObject` deleting destructor | `0x19b914` | 30 |
| `CheckpointObject` complete constructor | `0x19b934` | 68 |
| `CheckpointObject::create()` | `0x19b978` | 122 |
| `CheckpointObject::init()` | `0x19b9f4` | 12 |
| `CheckpointObject::setObject(GameObject*)` | `0x19ba00` | 76 |
| `CheckpointObject::getObject()` | `0x19ba4c` | 18 |
| `PlayerObject::saveToCheckpoint(CheckpointObject*)` | `0x1b66e4` | 264 |

## Snapshot contents

| Object offset | Saved state |
| ---: | --- |
| `0x128` | Owning pointer to the checkpoint's marker |
| `0x12c` | Player position, copied as a Cocos point |
| `0x14c` | Vertical velocity, converted from the player's double to float |
| `0x150–0x152` | Gravity orientation, flight mode, jump eligibility |
| `0x154` | Ghost effect type |
| `0x158` | Camera point obtained from the current PlayLayer through GameManager |
| `0x178–0x17d` | Packed three-byte background and ground colors |
| `0x180` | Active entry effect |
| `0x184` | Non-owning portal pointer, set by capture only when flying with a portal |

The constructor installs the primary vptr and constructs the two point
members after the `CCNode` base. The factory allocates and value-initializes
the full 0x188-byte object, calls its initializer, and autoreleases the
successful result. The marker assignment does nothing if the pointer is
unchanged. Otherwise it retains the replacement first, releases the
previous marker, and then updates the field. Null is accepted. The destructor
releases only the marker's ownership here, destroys the two member points
in reverse order, and calls the base destructor; the deleting entry then
frees storage.

`PlayLayer::createCheckpoint` captures player state before scene state.
It creates `checkpoint_01_001.png`, assigns the level batch as the marker
parent, sets object key 44, runs custom setup, gives the marker the player's
start position, and hands it to the checkpoint's owning setter. It does not
itself add the checkpoint to the array or activate its marker. The caller
does this after creation; the manual path guards out dead players.

## Verification boundary

The ARM fixture selects GCC 4.4.3 XScale tuning and deferred stack allocation.
It validates the 392-byte compiler-produced vtable shape, removes that
ABI scaffolding as a whole, and resolves the original vtable address.
Both real destructor forms and their deleting wrapper remain in the
fixture; no original text bytes are inserted. The source marker string
is checked against the original read-only record.

The direct differential suite runs both original and rebuilt capture,
factory, ownership, destructor and all 11 accessor pairs with mock Cocos
allocation/reference-count, node and point operations. It verifies the real
nested calls in snapshot creation, tests a flying portal, a stale portal
when grounded and a missing portal, and checks marker replacement and
release order. This is not a portable reimplementation of the Cocos
runtime or an in-engine visualization.
