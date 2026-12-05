# Completion-screen ABI and matching

These 13 EndLevelLayer entries are byte-exact in the pinned Android ELF.
Ranges include original in-span literals, but not the separate text table.

| Function | Address (Thumb bit cleared) | Matched bytes |
|---|---:|---:|
| Constructor C1 | `0x249b6c` | 132 |
| Factory | `0x249bf0` | 144 |
| Base destructor D2 | `0x249c80` | 148 |
| Secondary-interface D1 thunk | `0x249d14` | 20 |
| Complete destructor D1 | `0x249d28` | 148 |
| Secondary-interface D0 thunk | `0x249dbc` | 20 |
| Deleting destructor D0 | `0x249dd0` | 30 |
| `customSetup()` | `0x249df0` | 2,644 |
| `getEndText()` | `0x24a844` | 124 |
| `showLayer(bool)` | `0x24a8c0` | 280 |
| `exitLayer()` | `0x24a9d8` | 18 |
| `onReplay()` | `0x24a9ec` | 148 |
| `onMenu()` | `0x24aa80` | 52 |

## Ownership and visibility

The factory value-initializes 516 bytes, calls base initialization with an
empty-looking one-space title and height 230, then autoreleases on success
or deletes on failure. The constructor and destructor bodies use the
original six address points into the EndLevelLayer virtual table. The two
secondary thunks adjust the touch-interface receiver by -296 bytes. The
576-byte compiler-derived table is only ABI scaffolding; verification
checks its extent, drops it, and resolves references to the table address
from the APK. No original vtable bytes ship in the reconstruction.

The panel at `+0x1f8` stops old actions before the layer-visible callback.
An immediate show sets the panel to its shown point (`+0x1b0`), opacity
100, and calls enter-animation-finished. An animated show runs a
one-second bounce and that same virtual callback on the panel, then
fades the layer from zero to 100 over one second. The callback's original
ARM member-pointer pair is slot offset 416 and virtual marker 1.

Replay dismisses the drop-down first and runs a 0.5-second delay followed
by `PlayLayer::fullReset`. The receiver PlayLayer and callback receiver
are obtained separately. Menu quits the current PlayLayer then dismisses
the drop-down. These paths do not directly construct a new scene.

## Screen contents

Setup captures window size and reads practice mode to choose a heading
sprite. It hides the base decoration at `+0x1f0`, moves the shown position
up five units, and adds attempts, jumps and elapsed time as three labels
on the panel. The time starts at the integer truncation of the clock; it
uses minutes and seconds with zero padding (or hours, minutes and seconds
when hours is nonzero). Practice mode is read again for the message
branch, which either creates the wrapped practice text or presents a
random congratulatory label. The ordinary branch compares the first
content-size width to 346 before adjusting scale, then caps the scale
to 0.9 with the original comparison and getter order. The message is
not driven by any online stats call.

Text choice uses `arc4random() % 5`: indices 0 and 1 both resolve to
“Awesome!” and the case-5 arm cannot be reached through normal random
output. The compiler still generates six relative dispatch entries at
`0x4abd34`, all 24 bytes verified separately. Replay and menu item
positions derive from a panel-to-world-to-menu conversion, with -100
and +100 X offsets. The menu itself is assigned at `+0x200`.

Reproduce with the pinned GCC 4.4.3 ARMv5TE/Thumb PIC/O0 profile,
deferred stack layout, and `-mtune=xscale`. The short string literals
are source identifiers or UI text, not bundled sprites, fonts, or
original binary resources. Imported renderer/action collaborators are
not reimplemented here.
