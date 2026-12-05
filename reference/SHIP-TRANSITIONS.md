# Ship portal and flight-ground transition

| Function | Pinned ELF span (Thumb bit cleared) | Match |
| --- | --- | ---: |
| `PlayLayer::switchToFlyMode(GameObject*, bool)` | `0x199a84..0x199ca4` | 544/544 bytes |
| `PlayLayer::animateInGround(bool)` | `0x199ca4..0x199fc8` | 804/804 bytes |
| `PlayerObject::toggleFlyMode(bool)` | `0x1b5b18..0x1b5e54` | 828/828 bytes |

The portal path copies the portal's position through the player's virtual
setter (slot `0x2b4`), stores the portal object (slot `0x2dc`), enables
flight on the player and resumes glitter. Only then does it acquire the
window size. It reads the portal position a second time, and uses its Y
coordinate to calculate the flight band. The original single-precision
arithmetic uses `floorf((portalY - 160 + 10) / 30) * 30`, then picks the
result only if strictly greater than 90. This is a floating-point floor,
not truncation toward zero or rounding to the nearest tile. The band
spans 300 units, with its center 150 above the bottom (fields
`+0x140/+0x144/+0x13c`).

The band calculation and portal side effects occur on both paths, even
if the flight-ground visual is already active. `animateInGround` guards
its own work with the flag at `+0x184`: no additional actions if already
in; otherwise stop actions and show both mask layers. For an animated
transition run separate 0.5-second moves, eased with rate 2, position
the two layers at their prepared Y coordinates, and start four 0.5-second
fade-ins from opacity zero. The immediate branch sets mask positions
directly and sets all four sprites to full opacity, without moving or
fade actions.

Finally the portal handler targets camera Y at flight center minus half
the viewport height. The animated branch calls `cameraMoveY` with
duration 0.5 and ease 1.4. The immediate branch writes camera Y and sets
the camera-Y control flag `+0x1b7`; it does not call the tween helper.
The cube-portal branch in the matched collision dispatch separately
turns off flight and glitter, calls `animateOutGround(false)`, and
clears that camera-Y flag. It does not call `switchToFlyMode` in reverse.

## Player flight-mode change

A repeated request for the current mode is a no-op. On either actual change,
stop rotation, store the new mode at `+0x3cc`, halve the double-precision
vertical velocity at `+0x368`, zero rotation, clear three contact/input
flags, and remove any pending checkpoint.

- **Ship:** Scale the primary icon to 0.55 and move it five units up.
  Show the ship icon and move it five units down. Reset exhaust and thrust,
  stop thrust, clear its transition flag, and deactivate the particle effect.
  Spawn a magenta portal ring (size 50), activate the streak, and set Y scale
  to -1 only under inverted gravity.
- **Cube:** Run the rotate action, restore the primary icon's scale and
  origin, hide the ship icon, and stop all three ship/trailing particles.
  Spawn a green portal ring (size 50) unless inside object reset, deactivate
  the streak, and restore Y scale to +1.

The two layer methods match even without a tuning override. Compile this
bundle with the usual SSP scene allocation profile plus `-mtune=xscale`
so the packed RGB argument temporaries in the player method match too.
No extra linker placements are needed: the fixture already knows the
stripped RGB constructor and the default point address.

[The differential harness](../tools/check_ship_visual.py) tests all three
routines independently and together, using controlled Cocos and math
collaborators. It checks both camera branches, flight tile/clamp boundaries,
opaque versus faded masks, repeated requests, reset-ring suppression and
inverted ship scale. It does not implement a Cocos renderer.
