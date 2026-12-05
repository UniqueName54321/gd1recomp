# Native N2: original Stereo Madness preview

N2 recovers the original Stereo Madness layout from the fingerprint-verified
local APK and renders a **static Cocos scene** on Linux x86-64. It does not
execute the original `PlayLayer`, Android, ADB, or the original game
executable. The actual engine is the upstream 2.0.4 comparison backend,
not a completed 2.0.1 Linux backport. The N1 atlas diagnostic remains
available, and the [ADB launcher](../launcher/README.md) is separate.

## Build and run the Cocos preview

Use the pinned source checkout described in the [engine notes](engine/README.md).
In addition to the N1 dependencies below, install development packages for
GLEW, Fontconfig, FreeType, libxml2, JPEG and TIFF.

```sh
cmake -S native -B native/build -DCMAKE_BUILD_TYPE=Release \
  -DGD_COCOS_SOURCE="$COCOS_204" -DGD_NATIVE_TEST_APK="$APK"
cmake --build native/build --parallel
native/build/render/gd_native_n2 --apk "$APK"
```

`COCOS_204` is a local clean checkout of the pinned 2.0.4 commit, not a
prebuilt engine. Use `--camera-x 10000` to inspect a later viewport,
`--frames 3` for a bounded run, or Escape/close to exit the window.
No play controls or physics are active. To enable offscreen verification:

```sh
cmake -S native -B native/build -DGD_NATIVE_TEST_GRAPHICS=ON
SDL_VIDEODRIVER=offscreen LIBGL_ALWAYS_SOFTWARE=1 \
  ctest --test-dir native/build --output-on-failure
```

If `GD_COCOS_SOURCE` is unset, the build skips Cocos and still builds the
N1 diagnostic, native parser and `levels/gd_level_probe`. See
[the N2 report](N2.md) for the verified native scope.

## Build and run the N1 diagnostic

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
