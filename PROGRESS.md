# Geometry Dash 1.0 matching progress

Pinned Android `armeabi/libgame.so`, version code 2. Percentages use the **attributed dynamic-symbol inventory**, not total game code.

| Domain | Exact function entries | Exact executable-span bytes |
| --- | ---: | ---: |
| RobTop game/application | 251 / 1,661 (15.11%) | 38,216 / 352,222 (10.85%) |
| Third-party engine/runtime/libraries | 8 / 8,820 (0.09%) | 770 / 1,203,202 (0.06%) |
| Unattributed or conflicting | 0 / 1,328 (0.00%) | 0 / 168,256 (0.00%) |
| **All inventoried entries** | 259 / 11,809 (2.19%) | 38,986 / 1,723,680 (2.26%) |

- **Verifier rows:** 259 exact. These are symbol names; aliases can make that count different from the number of unique function entries.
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
Verifier report SHA-256: `9624c21347fc2cb650f693d3b12c21ae3838ecf16b52f77dd7925e005d196646`.
