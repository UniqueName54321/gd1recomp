# Geometry Dash 1.0 matching progress

Pinned Android `armeabi/libgame.so`, version code 2. Percentages use the **attributed dynamic-symbol inventory**, not total game code.

| Domain | Exact function entries | Exact executable-span bytes |
| --- | ---: | ---: |
| RobTop game/application | 419 / 1,661 (25.23%) | 81,550 / 352,222 (23.15%) |
| Third-party engine/runtime/libraries | 10 / 8,820 (0.11%) | 854 / 1,203,202 (0.07%) |
| Unattributed or conflicting | 8 / 1,328 (0.60%) | 1,148 / 168,256 (0.68%) |
| **All inventoried entries** | 437 / 11,809 (3.70%) | 83,552 / 1,723,680 (4.85%) |

- **Verifier rows:** 437 exact. These are symbol names; aliases can make that count different from the number of unique function entries.
- **Inventory:** 11,851 positive-size executable symbol rows before deduplication. Excluded symbol rows: 17 zero size.
- **Executable footprint:** 3,334,756 file-backed executable-section bytes (`.plt`: 3,356, `.text`: 3,331,400); 1,723,680 lie in the tracked union of symbol spans; 1,611,076 are outside the measurable inventory (for example stripped/local routines, padding, or PLT).
- **Ownership conflicts:** 0 conflicting entry/ISA groups; 0 bytes covered by spans assigned to different domains. Ambiguous cases stay unattributed.

## Counting rules

A function entry is a distinct normalized ARM/Thumb start in an executable section; aliases at that entry count once. An entry counts as exact only if a verified symbol covers its full recorded extent (the longest positive-size alias). Different entries can share bytes; each address is counted once in the byte totals. A shorter verified alias contributes only its verified byte span, not a full function entry. Behavioral translations and missing routines do not contribute exact bytes.

Executable-span bytes are file-backed bytes under defined ELF `STT_FUNC` symbols in `SHF_EXECINSTR` sections. A span can include literal pools or in-symbol alignment; this is **not** a decoded instruction-byte metric. Separately verified tables in non-executable sections do not inflate it. The stripped ELF provides no complete function-boundary inventory, so neither percentage measures a full rebuild.

Ownership uses reviewed game class names, identifiable dependency namespaces/API families, and fixed JNI prefixes in `tools/progress.py`. C++ library template instantiations count as dependency code even when called from the game. Unknown aliases can inherit the one known owner domain for the same entry; conflicting ownership remains unknown. Unreviewed names and shared/generic support code are not assumed to be RobTop's.

## Regenerate

After running the match verifier, run:

```sh
python3 tools/progress.py "$APK" --matches build/matches.tsv --write PROGRESS.md
```

Use `--check PROGRESS.md` instead of `--write` to fail if the checked-in snapshot is stale. Use `--json` for machine-readable output.

Reference `libgame.so` SHA-256: `cd0a4e90b41421767c80f22014bcaf962d4160ef7368d04fff278585c73acffe`.
Verifier report SHA-256: `8bfca1659f98ade9f73ddc82b1ca0c117f3422d1bb391d3b6ae8255f0b4675cf`.
