# GameObject creation, initialization, and lifetime

The offsets below are for the APK pinned by this project. This pass adds six
exact ARM/Thumb functions (1,278 bytes) without counting the previously matched
factory routines a second time:

| Body | Address (without Thumb bit) | Bytes |
| --- | ---: | ---: |
| `GameObject::GameObject()` C1 | `0x1b7b48` | 124 |
| `GameObject::GameObject()` C2 | `0x1b26f8` | 124 |
| `GameObject::~GameObject()` D0 | `0x1b7a98` | 30 |
| `GameObject::~GameObject()` D1 | `0x1b79d8` | 192 |
| `GameObject::~GameObject()` D2 | `0x1b7918` | 192 |
| `GameObject::init(char const*)` | `0x1b7c44` | 616 |

## Lifecycle and ownership

The ordinary factory zero-initializes the `0x318`-byte allocation before
calling C1. The constructor does not zero it again. Both constructor variants
invoke the sprite base constructor, install the primary and two secondary
vptrs, construct embedded points at `+0x284` and `+0x2bc` in that order, and
construct the embedded string at `+0x2dc`. The secondary vptrs at object
offsets `+0x128` and `+0x12c` point to `_ZTV10GameObject+0x2ac` and
`+0x2c4`, respectively; the primary points to `+8`.

On success the factory autoreleases the new object. On initialization failure
it instead invokes the virtual deleting destructor. D0 calls D1 then operator
delete. D1 and D2 release the nonnull particle pointer at `+0x280` before the
nonnull glow pointer at `+0x26c`. Normal C++ member destruction then destroys
the embedded frame string, the point at `+0x2bc`, the point at `+0x284`, and
the sprite base. The factory and engine collaborators are not reimplemented by
the test harness.

## Frame choice and defaults

Only the exact input `pit_01_001.png` takes the randomized frame branch.
The original random helper, float normalization, round, and
`pit_%02d_001.png` format select the sprite frame; neither the definition
lookup nor the persistent frame name uses the substituted string. A nonnull
definition deliberately **bypasses** the sprite-frame initializer. Without
a definition, failure from the sprite initializer returns immediately before
the GameObject default or serial writes.

After that gate, initialization writes draw order, entry effect and spawn
defaults, saves the input frame name, and uses two texture-rectangle getter
calls to read width and height. It starts both scale modifiers at 1, assigns
the current serial and increments it, records starting scale 1.01 and
rotation 0, initializes the `(244,255,255)` tint with duration 0.5, calls the
two virtual scale setters, and clears the flag at `+0x27c`.

## Matching and verification

The independent translation unit uses pinned GCC 4.4.3, XScale tuning,
explicit stack protection with a 4096-byte threshold, and data sections.
The positive definition test followed by a failure-bearing `else` is
intentional: negating a temporary Boolean in the source yielded an extra
Thumb normalization sequence. Ordinary C++ generates all constructor and
destructor variants. The compiler-generated skeletal vtable is not used as
a replacement for the original vtable; the verifier binds the source to its
existing ABI address. This does not count the table as executable coverage.

Run `tools/check_object_init.py APK OBJECT_INIT_ELF LEVEL_ELF` with the
matcher outputs. The six original-vs-rebuilt cases cover ordinary success,
definition bypass, rejected frame cleanup, randomized pit selection, owned
particle/glow teardown, and null base-variant teardown. External sprite,
allocation, string, random, and ownership boundaries are controlled doubles;
the GameObject methods and existing factory themselves are ARM code.
