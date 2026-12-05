# N1 engine baseline

The user-supplied Android 1.0 APK reports **`cocos2d-2.0-rc2-x-2.0.1`**.
The version accessor `cocos2d::cocos2dVersion()` resolves by a PC-relative
pointer into the pinned ELF's read-only data. It agrees with the string
returned by the [official upstream 2.0.1 tag](https://github.com/cocos2d/cocos2d-x/blob/bf92165f2060afc184de2ac8651ea438a04eb030/cocos2dx/cocos2d.cpp)
at commit `bf92165f2060afc184de2ac8651ea438a04eb030`. The APK also exports the
Kazmath routines used by the native source smoke. A shared version string and
API names are **not** proof that RobTop's copy is unmodified or has the same
ABI, nor evidence of a matching native engine.

## Reproduce the source probe

Fetch only the source needed for the test, outside this repository. This
does not vendor Cocos, use historical prebuilt libraries or modify the
upstream files. Cocos2d-x's core source carries its own MIT notice; consult
upstream notices for bundled dependencies such as Kazmath.

```sh
git clone --filter=blob:none --no-checkout --depth 1 \
  --branch cocos2d-2.0-rc2-x-2.0.1 \
  https://github.com/cocos2d/cocos2d-x /tmp/gd1-cocos-upstream
git -C /tmp/gd1-cocos-upstream sparse-checkout set --no-cone \
  /cocos2dx/cocos2d.cpp /cocos2dx/include/ /cocos2dx/actions/ \
  /cocos2dx/cocoa/ '/cocos2dx/platform/*.h' /cocos2dx/kazmath/
git -C /tmp/gd1-cocos-upstream checkout --detach \
  bf92165f2060afc184de2ac8651ea438a04eb030

python3 native/engine/probe_baseline.py "$APK" /tmp/gd1-cocos-upstream
native/engine/check_linux_baseline.sh /tmp/gd1-cocos-upstream
```

The unmodified Cocos Linux compile was attempted with GCC 14.2; it stopped
at the missing `CCPlatformDefine.h`. The pinned Git tree has only Android,
iOS and Win32 platform directories, plus third-party assets. Its README
mentions Linux and it recognizes the `LINUX` macro, but it contains no Linux
engine backend/build project. The script then compiles and executes the
portable upstream Kazmath sources on native Linux, using only a local
export-annotation header, and checks rotation, translation, matrix
composition and point transformation.

The [later official 2.0.4 tag](https://github.com/cocos2d/cocos2d-x/tree/d064947c168ba8afbab1a6c99546d61cc8c916b7/cocos2dx/platform/linux)
does include a Linux backend. Its window, application and file/image adapters
are a useful comparison, not a proposed drop-in replacement for the 2.0.1
source or APK ABI. A next step is to supply an explicit desktop platform
adapter for the identified baseline, compare engine APIs against the pinned
APK, and build an actual Cocos director/scene before attempting game
integration. N1's SDL2/OpenGL diagnostic deliberately does not claim any of
those steps.
