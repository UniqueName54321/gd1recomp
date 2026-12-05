# Native dependency and ABI audit

From the repository root on a Linux host with GCC, GNU binutils and Python
3.10+:

```sh
python3 -m unittest discover -s native/audit
python3 native/audit/audit.py --output /tmp/gd1-native-dependencies.json
# Optional: hash-check a local APK and attach metadata, not symbols or code.
python3 native/audit/audit.py --apk "$APK" --output /tmp/gd1-native-dependencies-apk.json
```

`--profile` is repeatable; omit it to test all profiles. `--cxx`, `--nm`,
`--cxxfilt`, and `--jobs` override the executable/worker defaults. On non-x86
GCC targets the x86 ILP32 profiles are marked not applicable.

The audit compiles all `src/**/*.cpp` independently and does not link, execute
game code, or change the matching sources. It reads temporary compiler-created
objects with `nm` and removes them on exit. The generated JSON indexes
diagnostics for each TU, mangled and demangled dependencies, referencing TUs,
provider TUs and symbol binding types, and compatible host runtime DSOs that
actually export a requested symbol. A symbol with a source provider is not
necessarily safe to link or call. The optional APK path only adds its verified
hash, ELF class/machine/flags, and `DT_NEEDED`; the audit never outputs an APK
symbol dump or extracts binaries to the repository. Keep generated reports and
objects out of releases.

## Baseline: GCC 14.2.0, Linux x86_64

| Profile | Compiled | Pointer | Double field offset after a char | Recovered / real GNU string | Unique external names |
|---|---:|---:|---:|---:|---:|
| Host default | 35/38 | 8 | 8 | 8 / 32 | 1,178 |
| Host, old GNU string switch | 35/38 | 8 | 8 | 8 / 8 | 1,178 |
| x86 ILP32 | 37/38 | 4 | 4 | 4 / not installed | 1,171 |
| x86 ILP32, aligned doubles | 38/38 | 4 | 8 | 4 / not installed | 1,173 |

Three TUs reject LP64: `accessors.cpp` (32-bit pointer guard),
`checkpoint.cpp` (392-byte `CheckpointObject` size guard), and
`player_init.cpp` (1,096-byte `PlayerObject` guard). The player size guard also
fails under ordinary i386 layout. GCC's `-malign-double` makes that guard pass
by using 8-byte double alignment. That does not make i386 ARM-compatible and
does not make this a 32-bit native port. This host has the compiler needed for
standalone i386 objects, but no compatible i386 standard-library headers or
runtime libraries for the independent hosted probes.

In the aligned i386 compile, the 1,173 external symbol names comprise **912
ABI scaffold** names, **142 Cocos/CocosDenshion engine**, **52 remaining
application-side or signature-boundary** names, **17 C++ runtime**, **11 C
runtime**, **18 reference data**, **12 reference helper**, and **9 unresolved
type/vtable metadata**. There were no direct platform imports in these host
objects; the optional original ELF probe still finds the Android graphics and
logging dependencies `libGLESv2.so` and `liblog.so`, plus libc, libdl, libm,
libstdc++ and zlib. Counts are unique names, not functions and not matching or
port coverage. Cross-TU definitions are indexed separately. Because some LP64
TUs don't compile, LP64 dependency categories reflect an incomplete corpus.

The aligned profile found eight repeated names with one strong and one or more
weak/coalescible definitions, plus two weak-only names. No name had two strong
definitions. The strong+weak cases are constructor variants of
`GameObject`, `PlayerObject`, `PlayLayer`, and `EndPortalObject`; weak-only
variants are `AllocatedGameObject` constructors. This is expected from isolated
ABI views, not a declaration that merging class definitions is safe. Generated
`slot_*` placeholders and synthetic matching vtables are not 912 gameplay
implementations waiting to be ported.

## What to carry into the native port

- **Use native object models, not these class views.** Layout is encoded in
  opaque byte ranges and virtual slot indices. For example, the level slice's
  `GameObject` view grows from 792 bytes on i386 to 808 bytes on LP64 even
  though it compiles. Its hand-shaped CCPoint remains 32 bytes on both targets,
  which says nothing about the layout of a real host graphics object. Multiple
  inheritance, member callback representations, vtable order, and destructor
  thunks are additional independent ABI axes.
- **Convert strings at the boundary.** The matching slices declare the vintage
  one-pointer GNU `std::string` shape themselves. The modern 32-byte GNU host
  default is incompatible; the old ABI macro shrinks a real x86_64 GNU string
  to eight bytes but cannot fix the 32-bit parameter signatures. For example,
  the recovered `find(char const*, unsigned int)` and
  `substr(unsigned int,unsigned int)` names have no exact x86_64 libstdc++
  exports even with the old-string profile, because host `size_type` is
  64-bit. Pass owned native strings/string views rather than casting layouts.
- **Keep floating-point and callback ABI within each target.** The matching
  build uses ARMv5TE/Thumb with `-mfloat-abi=soft` ([compiler profile](../../tools/match.py)).
  This assigns ARM float arguments/results to integer registers/stack under
  the target ABI and may emit `__aeabi_*` runtime calls. Recompile arithmetic
  natively and differential-test results; do not bridge to those machine
  calls or Android member-function pointers. Similar scalar sizes do not make
  x86, x86_64, or ARM calling conventions interchangeable.
- **Prioritize real boundaries.** The candidate dependency backlog is engine
  graph/ownership, sprite/audio/input boundaries, unimplemented application
  services, and the reference-helper slots. Reimplement helpers with typed
  host interfaces. Supply chart and other asset data from separately verified
  user-owned inputs, not fixed Android addresses or copied binary sections.
  Do not try to solve this inventory by linking the original Android ELF or
  defining empty implementations for the synthetic slot placeholders.

The baseline is diagnostic evidence only. It does not certify portable
versions, a linked executable, a playable level, or native release eligibility.
