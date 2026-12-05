# gd1recomp

**10.85% of RobTop-attributed executable symbol bytes match exactly**

38,216 of 352,222 tracked bytes across 251 RobTop function entries. Across
all attributed domains, the verifier reports 259 exact symbols, with seven
additional stripped helpers verified separately.

gd1recomp is an unofficial, matching C++ reconstruction of the original
Android Geometry Dash 1.0 (version code 2, `armeabi/libgame.so`). It is
**not a playable rebuild, native port, or redistribution of the game**.
These source files produce isolated verification fixtures, not a replacement
library or APK. The optional [ADB launcher](launcher/README.md) runs the
original APK you supply in a compatible Android guest; it does not run the
reconstruction.

## What matches

The first public release includes the main gameplay update and collision
paths, level settings and object parsing, frame lookup and scene setup.
`PlayLayer::init` matches its entire 6,660-byte symbol span. Numerous
engine dependencies, scene teardown, end-portal initialization, the JNI
bridge, rendering and audio integration, and a full linked game remain
outside this release. The partial ABI types are useful for compiling
individual routines, not headers for a working general-purpose engine.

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
git checkout v0.1.0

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
temporary build, verifies the exact and stripped match lists, runs 250 ARM
differential cases, nine progress tests and a static initializer check,
and checks both coverage snapshots. The ARM tests execute original and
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
[milestones](evidence/MILESTONE-9.md), explain the reconstruction.

## Contributing and rights

Read [CONTRIBUTING.md](CONTRIBUTING.md) and [AGENTS.md](AGENTS.md).
No leaked proprietary source, APKs, assets, copied machine code, or raw
decompiler exports belong in this repository or its issues. The
[MIT license](LICENSE) applies only to original contributions to the
extent their contributors have rights to grant. It grants no rights to
RobTop's game, trademarks, or any third-party material.
[See NOTICE](NOTICE.md) for scope. This independent project is not
affiliated with or endorsed by RobTop Games.
