# Geometry Dash 1.0 object creation and setup

This map follows the pinned ARM/Thumb 1.0 library, not a current editor's object
list. Addresses are ELF virtual addresses with the Thumb bit cleared. The
matching byte counts include each original symbol's full executable-section
span.

| Entry | Address | Bytes | Role |
|---|---:|---:|---|
| `GameObject::stringSetupToDict` | `0x1ba4c8` | 188 | Build dictionary from alternating key/value tokens |
| `GameObject::keyToFrame` | `0x1bb7c0` | 464 | Interpret numeric IDs; preserve the original string on miss |
| `GameObject::frameToKey` | `0x1ba584` | 4,668 | Reverse exact frame-name lookup; preserve input on miss |
| `GameObject::objectFromString` | `0x1b9860` | 1,516 | Decode record, dispatch constructor, apply setup and transforms |
| `GameObject::createObject` | `0x1b7ab8` | 144 | Exact ring-frame test and factory dispatch |
| `GameObject::create` | `0x1b7bc4` | 128 | Allocate/init/autorelease or delete on failed init |
| `GameObject::init` | `0x1b7c44` | 616 | Sprite or custom-definition path, initialize object fields |
| `GameObject::customSetup` | `0x1b83bc` | 1,228 | Numeric object-type and effects setup |
| `GameObject::setupTypeFromFrame` | `0x1b8888` | 1,720 | Separate frame-name classification path |
| `RingObject::create` | `0x22293c` | 128 | Specialized ring allocation and failure cleanup |
| `RingObject::init` | `0x2229bc` | 82 | Base initialization plus viewport query on success |
| `RingObject::resetObject` | `0x222c0c` | 48 | Base activation reset followed by virtual power-off |

## The serialized-record route

The parser reads key `1` as the object ID, keys `2` and `3` as integer X/Y
with 90 added to Y, keys `4` and `5` as flips, and key `6` as integer rotation.
Numeric frame lookup follows the original C conversion, so input such as
` +39tail` resolves to ID 39 and `spike_02_001.png`. Reverse matching is a
case-sensitive frame-name comparison. A miss returns the supplied text, not a
default square or an error object. The complete known ID/frame map lives in
[`frames_abi.h`](../src/frames_abi.h).

On the normal parser route, the selected frame is passed to `createObject`.
Only the exact ring frame selects the specialized `RingObject` factory; the
pad and the four front gameplay portals keep the base `GameObject` factory.
After construction, the parser stores the numeric key, forces depth 2 for key
9, adds glow where applicable, calls numeric `customSetup`, applies flips and
rotation, and sets the stored start point. Background and ground tint markers
also read the three channel values and duration from keys `7` to `10`.

Both factories return null on failed sprite initialization and follow virtual
deletion, without autoreleasing the failed object. The record parser lacks the
same null check: after its factory returns null it attempts a virtual dispatch
through that pointer. The harness detects the resulting null object read for
unknown/missing assets. This is a preserved failure boundary, not a promise
that malformed original levels fail gracefully.

## Sprite and setup distinctions

- `ObjectManager::getDefinition` takes the requested logical frame name.
  A custom definition bypasses Cocos sprite-frame initialization. Otherwise,
  the selected sprite frame is used, and failure returns before success-only
  state assignments.
- For `pit_01_001.png`, a random draw selects one of the pit sprite variants.
  The logical frame name remains the original pit name, even if the displayed
  sprite is `pit_03_001.png`.
- Square and spike objects can create a retained glow. In-game flips, rotation,
  and position are forwarded as appropriate to attached visuals. The small
  spike (key 8) uses a 30×30 base box despite different sprite dimensions.
- Decorative spike frames from IDs 18–21 are type 7, distinct from the hazard
  spikes. The pad (35, type 9) uses the pad particle at layer depth 0 with
  stored offset (0,−4). The ring (36, type 10) uses its ring effect at layer
  depth 3, and its reset clears activation and its powered state.
- Front portals 01–04 (IDs 10–13) are types 4, 3, 6 and 5, respectively.
  They select the correspondingly numbered particle preset, attach it at layer
  depth 3, and use grouped particles. Editor mode omits these effects.
- Frame-only setup is a separate entry point: the four exact front names take
  their own branches, while a generic `portal_` name such as
  `portal_01_back_001.png` is classified as decoration. A frame-only call is
  not a substitute for the numeric parser's setup and depth changes.

## Differential verification

[`tools/check_object_flow.py`](../tools/check_object_flow.py) exercises the
original and rebuilt ARM paths with identical controlled dictionary, graphics,
particle, and allocation fixtures. The matrix compares rendered-state commands
and primitive state, including logical versus display frame, factory type,
object dimensions, real position versus start point, child effect details,
activation reset, and deletion order. It does not require or load actual
sprite art and makes no claim about on-device visuals. The null-failure
scenarios use an unmapped zero page to observe the parser boundary rather than
patching the parser.

A case is counted as differential only when its designated entries really ran
from supplied linked fixtures. The parser and numeric dispatch use the prior
level/frame fixtures; sprite/lifetime, setup, transforms, and RingObject use
distinct rebuild bundles. The engine's dictionary and token split adapter are
synthetic in this integrated test; the original tokenizer has its own
[frame and tokenizer suite](../tools/check_frames.py).
