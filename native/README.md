# Native N1: Linux x86-64 bootstrap

N1 builds a standalone **diagnostic**, not a playable game. It opens a real
SDL2/OpenGL window, displays a texture decoded from your fingerprint-verified
local Geometry Dash 1.0 APK, and runs selected reconstructed C++ natively.
The graphics path is not yet a Cocos scene. It does not run Android, ADB, or
any original game executable. The [ADB launcher](../launcher/README.md) is
separate and has no role in N1.

## Build and run

On Debian-family Linux x86-64, install a C++17 compiler, CMake 3.18 or newer,
Python 3, OpenSSL and zlib development packages, libpng, SDL2 and GL/GLX:

```sh
sudo apt install build-essential cmake python3 libssl-dev zlib1g-dev libpng-dev libsdl2-dev libgl-dev libglx-dev
cmake -S native -B native/build -DCMAKE_BUILD_TYPE=Release
cmake --build native/build --parallel
native/build/gd_native_n1 --apk "$APK"
```

Set `APK` to your own copy of the version-code-2 APK named in the
[repository fingerprint](../evidence/fingerprint.txt). The diagnostics
show the original atlas in a window; Escape or close exits. Add
`--frames 3` for a finite graphics smoke run or `--headless` to run
APK+code checks without creating a window. The headless-only build option
`-DGD_NATIVE_GRAPHICS=OFF` omits SDL2/OpenGL as build dependencies.

```sh
cmake -S native -B native/build -DGD_NATIVE_TEST_APK="$APK"
cmake --build native/build --parallel
ctest --test-dir native/build --output-on-failure

# Optional: register the graphics test and run it with Mesa offscreen.
cmake -S native -B native/build -DGD_NATIVE_TEST_GRAPHICS=ON
SDL_VIDEODRIVER=offscreen LIBGL_ALWAYS_SOFTWARE=1 \
  ctest --test-dir native/build --output-on-failure
```

Use a working Mesa/SDL2 offscreen stack for that command, or run the
registered graphics test under your desktop display or `xvfb-run -a`.
The tools test only local data; CMake does not fetch a copy of Geometry
Dash or extract files to the source tree. See [N1 results](N1.md).

## Boundaries and next work

- The [APK asset layer](resources/README.md) reads only checked ZIP assets
  into memory. APKs, original sprites, music, levels, ELF files, and
  any locally extracted bytes stay untracked.
- The [native gameplay slice](gameplay/README.md) selects unchanged matching
  logic at build time and compiles it against typed host interfaces. It
  does not combine incompatible ARM class declarations into a desktop ABI.
- Read the [engine investigation](engine/README.md) and
  [dependency audit](audit/README.md) for the upstream version, build
  blockers, and per-symbol unresolved dependency report.
- The [playability checklist](PLAYABILITY.md) tracks the native path.
  No `native-v0.1.0-alpha` tag or release is eligible yet. It still
  requires a human to complete Stereo Madness in a standalone native
  build, from launch through the completion screen.

Keep native runtime, compatibility code, build files and tests under
`native/`. The original matching fixtures and numbers remain separate.
Follow [the repository workflow](../CONTRIBUTING.md) when contributing
or syncing a verified `main` revision.
