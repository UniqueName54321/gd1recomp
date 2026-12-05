# Geometry Dash 1.0 APK launcher

This Python 3.9+ command-line launcher runs the **original Android APK** using
ADB, not a rebuilt desktop game. It works with platform-appropriate ADB on Linux,
macOS, and Windows. You need your own copy of the exact APK used by this project;
the launcher does not include, obtain, or modify it.

## Requirements

- [Android SDK Platform-Tools](https://developer.android.com/tools/releases/platform-tools)
  (including [ADB](https://developer.android.com/tools/adb)) on `PATH`, in the
  SDK indicated by `ANDROID_HOME`, or selected via `--adb /path/to/adb`.
- A running Android virtual device, preferably an isolated older guest that can
  install legacy APKs and explicitly advertises the 32-bit `armeabi` app ABI.
  A dedicated physical Android test device also works if compatible and its
  debugging connection is authorized. A desktop host's CPU is **not** the guest
  ABI; a VM that reports only x86 or arm64-v8a cannot use this launcher to
  translate the APK. The launcher does not create or configure a guest.
- The supplied manifest is version 1.0 (version code 2), minimum Android
  API 8 and target API 16. Android 14 introduced a [minimum installable target SDK](https://developer.android.com/about/versions/14/behavior-changes-all#minimum-target-api-level).
  Use a compatible older guest instead of trying to bypass the OS check.
  Keep legacy Android guests offline except for their local ADB connection.

## Run

From this directory, with the guest already running:

```sh
python3 gd10_launcher.py verify "/path/to/Geometry Dash 1.0.apk"
python3 gd10_launcher.py devices
python3 gd10_launcher.py run --serial emulator-5554 --install "/path/to/Geometry Dash 1.0.apk"
```

Replace `emulator-5554` with the exact serial from `devices`. On Windows,
substitute `py -3` or `python` for `python3`. Omit `--install` on subsequent
runs. The script won't auto-select a serial, install without that flag, or
overwrite, uninstall, or downgrade any existing package. Because modern
Geometry Dash can use the same package name, keep this build in a separate guest.
The launcher verifies the installed APK by reading it back via ADB; if the guest
doesn't permit the read, the script stops rather than assuming it is correct.
An ADB-reported activity start does not prove the game renders or runs correctly.

## Test

```sh
python3 -m unittest discover -v
```

Tests use a simulated ADB process, including success, incompatible targets,
missing installs, and refusal to touch a different installed build.
