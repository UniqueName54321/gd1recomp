# Milestone 9: initial public release

Version **v0.1.0**, “Initial matching decompilation release”, publishes the
Milestone 8 matching baseline unchanged: 259 tracked exact functions,
seven exact stripped helpers, and 38,216 / 352,222 RobTop-attributed
executable symbol bytes (10.85%). This milestone adds documentation and
release verification, not a new reconstruction.

The public checkout was assembled from an explicit source, metadata and
documentation allowlist, with no inherited Git history. Excluded:
game APKs, assets, SDKs, extracted/compiled binaries, raw original
machine-code and table dumps, bulk symbol/decompiler exports, personal
data and credentials. Use the [local analysis workflow](../reference/LOCAL-ANALYSIS.md)
to generate optional analysis with your own APK.

The [release verifier](../tools/verify_release.sh) checks the current and
baseline ledgers, both stripped rosters, 250 ARM differential cases, nine
tracker tests, the static init trace, and the Markdown and machine-readable
coverage snapshots. The startup fixtures do not constitute a playable
build. See [Milestone 8](MILESTONE-8.md) for reconstruction details and
[the rights notice](../NOTICE.md) for the scope of the license.
