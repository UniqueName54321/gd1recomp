# Initial matching decompilation release

gd1recomp matches **10.85% of RobTop-attributed executable symbol bytes**
in the pinned Android Geometry Dash 1.0 build (38,216 / 352,222 bytes).
This release preserves 259 exact tracked functions and seven separately
verified stripped helpers, including the complete `PlayLayer::init` body.

The public release reproduces the Milestone 8 baseline without introducing
new gameplay reconstructions. All 250 ARM differential cases, nine progress
tracker tests, and the static initializer verifier passed from a clean
checkout. See [PROGRESS.md](PROGRESS.md) and
[evidence/progress.json](evidence/progress.json) for the breakdown.

**Source and verification tools only.** This is not a playable build or
native port. Bring your own legally obtained copy of the specific APK to
reproduce the results. No original executable, APK, assets, or raw
decompiler outputs are included.
