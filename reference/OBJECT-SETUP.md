# Geometry Dash 1.0: GameObject setup

Two original ARM/Thumb game functions are byte-exact with the pinned GCC
4.4.3 XScale profile:

| Function | Original code start | Matched bytes |
| --- | ---: | ---: |
| `GameObject::customSetup()` | `0x1b83bc` | 1,228 |
| `GameObject::setupTypeFromFrame(char const*)` | `0x1b8888` | 1,720 |

The 160-byte numeric switch table at `0x4a166c` is verified separately, not
counted as executable-symbol coverage. The placement step separates GCC's
40 relative-branch table entries into their linked read-only section,
preserving the original Thumb dispatch offsets. No original instructions
are copied into either reconstructed body.

## Numeric keys

| Keys | Type | Main side effects |
| --- | ---: | --- |
| 5, 38 | 7 | Decoration |
| 8, 39 | 2 | Scale modifiers 0.2/0.4; only key 8 sets both collision dimensions to 30 |
| 9 | 2 | Scale modifiers 0.3/0.4 |
| 10, 11, 12, 13 | 4, 3, 6, 5 | Z 10; respective portal particles at Z 3 |
| 15–17 | 7 | Z −1 |
| 18–21 | 7 | Additive, player color, Z 0 |
| 35 | 9 | Scale modifiers 1/1; bump particles at Z 0, point offset (0, −4) |
| 36 | 10 | State-tracked and no-transform; scale modifiers 1.2/1.2; ring particles at Z 3 and both collision dimensions 30 |
| 37 | 8 | Player color |
| 41 | 7 | Additive and player color |
| 44 | 7 | Z 2, no-transform, disabled |
| Default | 7 or 0 | Contains `edit_e`: type 7 and sets bytes at 0x270, 0x2b8, 0x2f8; otherwise type 0 |

The final numeric pass sets disabled for types 7 and 8. It sets both
collision dimensions for type 1, key 8, or type 10; the type-1 test remains
in the matching C++ even though this classifier does not assign type 1.

## Frame names

The ordered checks are: substring `d_spikes`; exact bump/ring filenames;
substring `rod_0` and then `rod_ball`; substring `spike` or `pit`; exact
front portal filenames; substring `portal_`; substring `edit_e`; type 0.
In particular, `d_spikes` beats `spike` and a non-exact portal-prefixed
filename may still become type 7. Unlike numeric setup, this routine does
not run the disabled/collision-dimension postprocessing or assign portal
Z or key-specific scale modifiers. Frame-based rods also do not set Z.
Both routines request grouped Cocos particles only outside edit mode;
the bump offset is likewise assigned only when the gameplay particle
is created. The setup ABI is partial and several field names are
descriptive, not debug-symbol identifications.

`tools/check_object_setup.py APK gameplay.elf` exercises 134 ARM
original-versus-compiled cases. It compares the complete synthetic object
state and ordered particle/edit-mode calls, and pins expected types,
dimensions, and disabled flags independently. Numeric coverage walks the
full dense jump-table range and both boundaries; frame tests cover
priority overlaps, exact-name near misses, and defaults. Cocos particle,
point, manager, and GNU string operations are controlled ABI doubles,
not engine replacements.
