# gd1recomp

**23.15% of RobTop-attributed executable symbol bytes match exactly**

81,550 of 352,222 tracked bytes across 419 RobTop function entries. Across
all domains, the verifier reports 437 exact symbols, with eight
additional stripped helpers verified separately.

gd1recomp is an unofficial project for the original Android Geometry Dash
1.0 (version code 2, `armeabi/libgame.so`). The two tracks share a repository
but measure different outcomes.

## Development and releases

| Track | Branch | Release gate |
| --- | --- | --- |
| Matching decompilation | [`main`](https://github.com/UniqueName54321/gd1recomp/tree/main) | `v0.x.0` tags mark major coverage milestones. **`v0.3.0` requires at least 30% verified RobTop-attributed executable symbol byte coverage** and a passing clean-checkout matching gate. |
| Native port | [`native-port`](https://github.com/UniqueName54321/gd1recomp/tree/native-port) | Experimental releases use `native-v0.x.0-alpha` tags and are marked as GitHub pre-releases. **`native-v0.1.0-alpha` requires a standalone native build in which a human can start, play, and complete Stereo Madness without Android emulation.** |

The matching code builds verification fixtures, not a replacement library
or playable game. The optional [ADB launcher](launcher/README.md) runs the
original APK in a compatible Android guest and does not qualify as a native
build. The native branch is reserved for port development; its existence
doesn't mean there is a playable build yet.

Verified improvements flow from `main` to `native-port` at sync points.
Portable runtime and compatibility code lives under `native/` on the native
branch. It does not flow back into the matching source or the coverage
numerator. Neither track distributes proprietary APKs, original assets,
extracted executables, or raw binary dumps. Any required original data stays
local and comes from the user's legally obtained copy.

## What matches

The public `v0.1.0` baseline matched gameplay update and collision paths,
level settings and object parsing, frame lookup, and the full
6,660-byte `PlayLayer::init`. [Milestone 10](evidence/MILESTONE-10.md)
adds player construction, initialization, death and reset, deferred
respawn, and the player and play-layer constructors and destructors.

[Milestone 11](evidence/MILESTONE-11.md) follows the original camera
and visual update path. The full 2,464-byte `PlayLayer::updateCamera`
matches, including cube and ship follow, vertical limits, background
parallax and ground tiling. Section culling, object entry effects,
ship-mode transitions and gravity overlays also match. Modern Geometry Dash's rendering and physics are outside
this project.

[Milestone 12](evidence/MILESTONE-12.md) matches the original end portal,
player finish path, celebration and result screen. It also covers the
separate normal and practice bests, attempt and jump statistics, duplicate
completion checks, and the level and global statistics dictionary codecs.

[Milestone 13](evidence/MILESTONE-13.md) matches checkpoint capture and
restore, automatic placement rules, marker ownership, and practice HUD and
pause controls. Checkpoints save selected player and scenery fields, not
the entire scene. The original delayed ship checkpoint and its marker
cleanup are preserved.

[Milestone 14](evidence/MILESTONE-14.md) matches GameObject construction,
frame- and ID-specific setup, collision modifiers, attached sprite
transforms and glow, RingObject, and circle-wave helpers. The original
record parser's behavior on rejected frames is preserved.

Many collaborators remain imports, including parts of the Cocos engine,
visual effects and audio backends, the JNI bridge, and the final
on-disk storage backend. The verification fixtures are not a full linked game.
The partial ABI types describe the compiled slices, not general-purpose
engine headers.

See [PROGRESS.md](PROGRESS.md) for the full breakdown and
[evidence/progress.json](evidence/progress.json) for dashboard input. The
denominator is the union of defined, positive-size, attributed dynamic
function symbol spans in the pinned APK. Aliases and overlapping bytes
are not double-counted. In-symbol literal pools are included. Separate
data tables, stripped helpers, and unattributed code do not count toward
the RobTop percentage. This is not the percentage of the full game or
the number of decoded instructions.

## Verify from a clean checkout

You need your own legally obtained copy of the exact Android 1.0 APK.
The verifier checks [both reference fingerprints](evidence/fingerprint.txt);
an APK from another build will not work. The repository does not supply
or link to copies of the game.

On Linux, use Python 3.10 or newer, GNU ARM binutils
(`arm-linux-gnueabi-as` and `arm-linux-gnueabi-ld`), and GCC 4.4.3
`cc1plus` from the official
[Android NDK r8 Linux x86 archive](https://dl.google.com/android/ndk/android-ndk-r8-linux-x86.tar.bz2).
Archive SHA-256:
`472961333f7bff31453cd2e2a40513dfa1f1567a0f5172e1f54d35fdd109d33b`.

```sh
git clone https://github.com/UniqueName54321/gd1recomp.git
cd gd1recomp
# To reproduce the original publication instead: git checkout v0.1.0

python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-verification.txt
APK="/absolute/path/to/your/Geometry Dash 1.0.apk"
TC="/absolute/path/to/android-ndk-r8/toolchains/arm-linux-androideabi-4.4.3/prebuilt/linux-x86"

python3 tools/inspect_apk.py "$APK"
./tools/verify_release.sh "$APK" --toolchain "$TC"
```

If the host cannot execute the NDK's 32-bit Linux x86 compiler directly,
install QEMU user mode and an i386 glibc runtime and append:

```sh
--qemu-i386 /usr/bin/qemu-i386 \
--i386-loader /lib32/ld-linux.so.2 --i386-libdir /lib32
```

Adjust those paths for your distribution. Use `--assembler` and `--linker`
to override the ARM binutils paths. The release checker creates a fresh
temporary build, verifies the exact and stripped match lists, and runs
669 ARM differential cases (458 preserved plus 211 object construction cases),
nine progress tests, and the static initializer check. It also checks both coverage
snapshots. The ARM tests execute original and
recompiled routines on the same inputs, with controlled collaborators for
engine services. They are not full-game integration tests.

## How matching works

GCC compiles the reconstructed functions as Thumb/PIC for ARMv5TE. The
verification linker places their compiled bodies at the original addresses
to resolve PC-relative references and validates each complete symbol span
against the APK. The linker fixtures label dependencies without including
their implementation. Selected functions use a verified GCC stack layout
and the XScale tuning profile while retaining ARMv5TE. The verifier
compares complete bytes with no matching mask and checks dispatch tables
separately. It does not substitute original instructions for rebuilt code.

To produce your own analysis locally:

```sh
mkdir -p local-analysis
python3 tools/inspect_apk.py "$APK" \
  --symbols local-analysis/native-symbols.tsv \
  --extract-elf local-analysis/libgame.so
```

Optional Ghidra scripts such as [ExportGD.java](tools/ExportGD.java) can
generate decompiler listings using the ELF you extracted locally.
See [local analysis instructions](reference/LOCAL-ANALYSIS.md). Original
machine-code dumps, bulky generated pseudocode, assets and executables
are not distributed here. The hand-authored
[level-loading](reference/LEVEL-LOADING.md) and
[initialization](reference/PLAYLAYER-INIT.md) notes, plus the
[player initialization](reference/PLAYER-INIT.md),
[player death](reference/PLAYER-DEATH.md),
[level reset](reference/PLAYLAYER-RESET.md), and
[teardown ownership](reference/LIFECYCLE-OWNERSHIP.md) notes, explain the
reconstruction. The visual pass has notes on [camera](reference/CAMERA.md),
[objects and culling](reference/VISUAL-OBJECTS.md),
[ship transitions](reference/SHIP-TRANSITIONS.md), and
[gravity and shake effects](reference/VISUAL-EFFECTS.md). See [Milestone 9](evidence/MILESTONE-9.md) for the initial
publication. The completion pass is documented in
[end portal](reference/END-PORTAL.md), [finish flow](reference/COMPLETION-FLOW.md),
[results UI](reference/COMPLETION-SCREEN.md), and [progress and stats](reference/PROGRESS-STATS.md).

The practice pass has notes on [checkpoint ownership](reference/CHECKPOINTS.md),
[automatic placement and restore](reference/PRACTICE-FLOW.md), and
[HUD and pause behavior](reference/PRACTICE-RESTORE.md). See the
[v0.2.0 release notes](evidence/RELEASE-v0.2.0.md) for Milestones 10–13.

The object-construction pass is documented in [object flow](reference/OBJECT-FLOW.md),
[initialization](reference/OBJECT-INIT.md), [numeric and frame setup](reference/OBJECT-SETUP.md),
[transforms and hitboxes](reference/OBJECT-TRANSFORMS.md), and
[specialized objects](reference/OBJECT-SPECIAL.md).

## Contributing and rights

Read [CONTRIBUTING.md](CONTRIBUTING.md) and [AGENTS.md](AGENTS.md).
No leaked proprietary source, APKs, assets, copied machine code, or raw
decompiler exports belong in this repository or its issues. The
[MIT license](LICENSE) applies only to original contributions to the
extent their contributors have rights to grant. It grants no rights to
RobTop's game, trademarks, or any third-party material.
[See NOTICE](NOTICE.md) for scope. This independent project is not
affiliated with or endorsed by RobTop Games.
