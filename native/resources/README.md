# Native local APK resources

With C++17, OpenSSL Crypto and zlib development files installed:

```sh
cmake -S native/resources -B build/resources
cmake --build build/resources
build/resources/gd_asset_probe "/path/to/Geometry Dash 1.0.apk"
python3 native/resources/check_apk.py build/resources/gd_asset_probe "/path/to/Geometry Dash 1.0.apk"
```

The port can `add_subdirectory(resources)` from `native/`, link
`gd_native_resources`, and include `gd_resources.hpp`:

```cpp
gd::resources::ApkAssets assets(path);
auto png = assets.read("GJ_GameSheet.png"); // relative to assets/
```

`entries()` gives asset names and uncompressed sizes; `contains()` checks a
name without reading it. `read()` returns owned bytes or throws
`std::runtime_error` for missing/unavailable names or invalid data. This
reader decompresses ZIP members, not PNG images, audio or plist payloads.

The user supplies a local lawful copy. The entire bounded input is read
once and SHA-256 checked against the launcher reference before parsing
anything. The reader accepts only flat entries under `assets/` with an
allowed resource extension (.png, .plist, .fnt, .mp3, .ogg), checks ZIP
layout, duplicate names, bounds, and output sizes, and validates member
CRC on every read. It does not extract any files, read executable ZIP
members as resources, load the original binary, or invoke Android.
This is a deliberately narrow importer for the pinned release layout,
not a general ZIP library.

The local validation decoded and CRC-checked 135 members (15,482,427
uncompressed bytes): 81 PNGs, 34 plists, 9 MP3s, 6 FNTs and 5 OGGs. The smoke
checks the 1,020×723 atlas PNG header and the 106,523-byte atlas plist. It
also rejects executable or traversal names and a fingerprint-modified
APK. No original member is included in the project or test fixtures.
