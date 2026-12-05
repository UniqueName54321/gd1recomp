"""Report function and executable-span matching coverage for the pinned APK."""
import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import re

from elf32 import APK_SHA, Elf, apk_lib

ROOT = Path(__file__).resolve().parents[1]
GAME, DEP, UNKNOWN = "game", "dependency", "unknown"
DOMAINS = (GAME, DEP, UNKNOWN)
TITLES = {
    GAME: "RobTop game/application",
    DEP: "Third-party engine/runtime/libraries",
    UNKNOWN: "Unattributed or conflicting",
}

# Explicitly reviewed game owner families. Do not classify by whether a
# routine is matched, by where it lies, or by the presence of e.g. a CC or
# std type in one of its parameters. Generic app-side utilities stay unknown.
GAME_OWNERS = frozenset("""
AchievementBar AchievementCell AchievementManager AchievementNotifier
AchievementsLayer AudioEffectsLayer BonusDropdown ButtonPage
CheckpointObject ColorPickerDelegate ColorPickerPopup ColorSelectDelegate
ColorSelectPopup CreateMenuItem CreatorLayer DrawGridLayer EditButtonBar
EditLevelLayer EditorPauseLayer EditorUI EndLevelLayer EndPortalObject
GJDropDownLayer GJGameLevel GJGarageLayer GJListLayer GJMoreGamesLayer
GJSearchObject GameCell GameEffectsManager GameLevelManager GameManager
GameObject GameRateDelegate GameSoundManager GameStatsManager
GameStoreManager GameToolbox LevelBrowserLayer LevelCell LevelDownloadDelegate
LevelEditorLayer LevelInfoLayer LevelManagerDelegate LevelPage LevelSearchLayer
LevelSelectLayer LevelSettingsDelegate LevelSettingsLayer LevelSettingsObject
LevelTools LevelUpdateDelegate LevelUploadDelegate LoadingLayer MenuGameLayer
MenuLayer MoreGamesLayer MoreGamesManager MyLevelsLayer ObjectDecoder
ObjectManager OptionsLayer PauseLayer PlayLayer PlayerObject RateLevelDelegate
RateLevelLayer RingObject SavedLevelsLayer SearchButton ShareLevelLayer
SongCell SongInfoLayer SongObject SongsLayer StatsCell StatsLayer SupportLayer
TutorialLayer TutorialPopup UILayer UndoObject UploadPopup
""".split())

DEP_OWNERS = {
    "cocos2d": "Cocos2d-x namespace",
    "CocosDenshion": "CocosDenshion namespace",
    "SimpleAudioEngineOpenSL": "CocosDenshion OpenSL backend",
    "OpenSLEngine": "CocosDenshion OpenSL backend",
    "std": "C++ standard library/instantiation",
    "__gnu_cxx": "GNU C++ runtime/instantiation",
    "__cxxabiv1": "C++ ABI runtime",
    "pugi": "pugixml namespace",
    "_JNIEnv": "Android JNI runtime",
    "_JavaVM": "Android JNI runtime",
}
DEP_PATTERNS = [
    (r"Java_org_cocos2dx_lib_", "Cocos2d-x JNI"),
    (r"png_", "libpng"),
    (r"j(?:peg_|init_|div_round_up$|round_up$|copy_(?:block_row|sample_rows)$|zero_far$)", "libjpeg"),
    (r"(?:__)?(?:xml|html)(?=[A-Z_])", "libxml2"),
    (r"_?TIFF", "libtiff"),
    (r"(?:curl_|Curl_|curlx_)", "libcurl"),
    (r"(?:deflate|inflate|adler32|crc32|zlibVersion|zError|gz(?:open|close|read|write|seek|flush|tell|error|eof|getc|putc|rewind|printf|puts|gets|clearerr|setparams|dopen))", "zlib"),
    (r"(?:unz|zip)(?=[A-Z])", "minizip"),
    (r"km(?:AABB|GL|Mat|Plane|Quaternion|Ray|Vec)", "Kazmath"),
    (r"(?:__aeabi_|__gnu_Unwind_|_Unwind_|__cxa_|__dynamic_cast$|__gcclibcxx_)", "compiler/ABI runtime"),
]
DEP_PATTERNS = [(re.compile(pat), reason) for pat, reason in DEP_PATTERNS]
# libgcc names that can coexist as aliases of the corresponding __aeabi
# entry. Keep recognition narrow rather than labeling every double underscore.
LIBGCC = re.compile(r"__(?:u?(?:div|mod)(?:si|di)3|(?:add|sub|mul|div|eq|ne|lt|le|gt|ge|unord)(?:sf|df)3|(?:extend|trunc)(?:sfdf|dfsf)2|(?:float|fix)(?:uns)?(?:si|di|sf|df)(?:si|di|sf|df)|(?:ashl|ashr|lshr)di3|muldi3)$")


def outer_owner(symbol):
    """Read only the first owner encoded in an Itanium named function."""
    if symbol.startswith("_ZSt"):
        return "std"
    # Both virtual and non-virtual adjustment thunks have the same owner as
    # the target function; the initial call-offset fields are not part of it.
    mangled = re.sub(r"^_ZT(?:h[n0-9]+_|v[n0-9]+_[n0-9]+_|c(?:h[n0-9]+_|v[n0-9]+_[n0-9]+_){2})", "_Z", symbol)
    m = re.match(r"^_ZN[KVRrO]*(?:(St)|(\d+))", mangled)
    if not m:
        return None
    if m[1]:
        return "std"
    count = int(m[2])
    return mangled[m.end():m.end() + count] or None


def classify(symbol):
    owner = outer_owner(symbol)
    if owner in GAME_OWNERS or symbol.startswith("Java_com_customRobTop_"):
        return GAME, owner or "RobTop JNI"
    if owner in DEP_OWNERS:
        return DEP, DEP_OWNERS[owner]
    if LIBGCC.fullmatch(symbol):
        return DEP, "libgcc arithmetic runtime"
    for pattern, reason in DEP_PATTERNS:
        if pattern.match(symbol):
            return DEP, reason
    return UNKNOWN, "no reviewed ownership rule"


@dataclass(frozen=True)
class Symbol:
    name: str
    start: int
    size: int
    section: int
    isa: str


def get_symbols(elf):
    """Collect in-bounds positive-size STT_FUNC symbols, never data rows."""
    selected, excluded = [], Counter()
    for name, val, size, kind, sec in elf.symbols(".dynsym"):
        if not name or kind != 2:
            continue
        header = elf.sections[sec]
        start = val & ~1
        # SHF_EXECINSTR is not any section within an executable segment; it
        # marks the section itself. NOBITS doesn't contain file-backed bytes.
        if not header[2] & 4 or header[1] == 8:
            excluded["not_file_backed_executable"] += 1
        elif not size:
            excluded["zero_size"] += 1
        elif not (header[3] <= start < start + size <= header[3] + header[5]):
            excluded["out_of_bounds"] += 1
        else:
            selected.append(Symbol(name, start, size, sec, "Thumb" if val & 1 else "ARM"))
    return selected, dict(excluded)


def exact_symbols(matches, symbol_rows):
    """Validate every matcher row against the original ELF symbol inventory."""
    symbols = {s.name: s for s in symbol_rows}
    if len(symbols) != len(symbol_rows):
        raise ValueError("Ambiguous duplicate positive-size dynamic symbol name")
    exact, seen, statuses = set(), set(), Counter()
    with Path(matches).open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            name, status = row["symbol"], row["status"]
            if name in seen:
                raise ValueError(f"Duplicate matcher row: {name}")
            seen.add(name)
            sym = symbols.get(name)
            if sym is None:
                raise ValueError(f"Matcher symbol not in executable inventory: {name}")
            if (int(row["apk_address"], 16), int(row["apk_bytes"])) != (sym.start, sym.size):
                raise ValueError(f"Matcher row does not describe pinned symbol: {name}")
            if status not in {"exact", "translated", "different", "missing"}:
                raise ValueError(f"Unknown matcher status {status!r}: {name}")
            if status == "exact":
                if int(row["built_bytes"]) != sym.size or row["first_difference"]:
                    raise ValueError(f"Inconsistent exact status: {name}")
                exact.add(name)
            statuses[status] += 1
    if not seen:
        raise ValueError("Empty matcher report")
    return exact, dict(statuses)


def coverage(rows, exact):
    """Count unique entries, then sweep the unions of their executable spans."""
    entries = defaultdict(list)
    for s in rows:
        entries[(s.section, s.start)].append(s)
    result = {
        domain: dict(functions_total=0, functions_exact=0, executable_bytes_total=0,
                     executable_bytes_exact=0) for domain in DOMAINS
    }
    events = defaultdict(lambda: [Counter(), Counter()])
    conflicts = 0
    for (section, start), aliases in entries.items():
        labels = {classify(s.name)[0] for s in aliases} - {UNKNOWN}
        mixed = len(labels) > 1 or len({s.isa for s in aliases}) > 1
        if mixed:
            conflicts += 1
        domain = next(iter(labels)) if len(labels) == 1 and not mixed else UNKNOWN
        longest = max(s.size for s in aliases)
        longest_exact = max((s.size for s in aliases if s.name in exact), default=0)
        result[domain]["functions_total"] += 1
        result[domain]["functions_exact"] += longest_exact == longest
        events[(section, start)][0][domain] += 1
        events[(section, start + longest)][0][domain] -= 1
        if longest_exact:
            events[(section, start)][1][domain] += 1
            events[(section, start + longest_exact)][1][domain] -= 1

    active, matched = Counter(), Counter()
    previous = None
    overlap = 0
    for point, deltas in sorted(events.items()):
        if previous is not None and previous[0] == point[0] and any(active.values()):
            length = point[1] - previous[1]
            domains = {d for d in active if active[d]}
            domain = next(iter(domains)) if len(domains) == 1 else UNKNOWN
            if len(domains) > 1:
                overlap += length
            result[domain]["executable_bytes_total"] += length
            if any(matched.values()):
                result[domain]["executable_bytes_exact"] += length
        if previous is not None and previous[0] != point[0] and (any(active.values()) or any(matched.values())):
            raise ValueError("Unclosed executable section")
        active.update(deltas[0])
        matched.update(deltas[1])
        previous = point
    if any(active.values()) or any(matched.values()):
        raise ValueError("Unclosed executable span")
    return result, conflicts, overlap


def build_report(apk, matches):
    native = apk_lib(apk)
    elf = Elf(native)
    rows, excluded = get_symbols(elf)
    exact, statuses = exact_symbols(matches, rows)
    domains, conflicting, overlap = coverage(rows, exact)
    executable = {
        name: h[5] for name, h in zip(elf.names, elf.sections)
        if h[2] & 4 and h[1] != 8 and h[5]
    }
    return {
        "apk_sha256": APK_SHA,
        "native_sha256": hashlib.sha256(native).hexdigest(),
        "match_report_sha256": hashlib.sha256(Path(matches).read_bytes()).hexdigest(),
        "matcher_rows": statuses,
        "positive_ranges_symbol_rows": len(rows),
        "excluded_symbol_rows": excluded,
        "conflicting_entry_aliases": conflicting,
        "overlapping_mixed_domain_bytes": overlap,
        "executable_section_bytes": executable,
        "domains": domains,
    }


def render(report):
    domains = report["domains"]
    total = {key: sum(d[key] for d in domains.values()) for key in domains[GAME]}
    section_bytes = sum(report["executable_section_bytes"].values())
    sections = ", ".join(
        f"`{name}`: {size:,}" for name, size in report["executable_section_bytes"].items()
    )
    statuses = ", ".join(f"{report['matcher_rows'][key]:,} {key}"
                         for key in ("exact", "translated", "different", "missing")
                         if key in report["matcher_rows"])
    excluded = ", ".join(f"{v:,} {k.replace('_', ' ')}"
                         for k, v in sorted(report["excluded_symbol_rows"].items())) or "none"
    out = [
        "# Geometry Dash 1.0 matching progress",
        "",
        "Pinned Android `armeabi/libgame.so`, version code 2. "
        "Percentages use the **attributed dynamic-symbol inventory**, not total game code.",
        "",
        "| Domain | Exact function entries | Exact executable-span bytes |",
        "| --- | ---: | ---: |",
    ]

    def fraction(n, d):
        return f"{n:,} / {d:,} ({100 * n / d:.2f}%)" if d else "0 / 0 (n/a)"

    def add_row(title, values):
        f = fraction(values["functions_exact"], values["functions_total"])
        b = fraction(values["executable_bytes_exact"], values["executable_bytes_total"])
        out.append(f"| {title} | {f} | {b} |")

    for domain in DOMAINS:
        add_row(TITLES[domain], domains[domain])
    add_row("**All inventoried entries**", total)
    out.extend([
        "",
        f"- **Verifier rows:** {statuses}. These are symbol names; aliases can make that count "
        "different from the number of unique function entries.",
        f"- **Inventory:** {report['positive_ranges_symbol_rows']:,} positive-size executable "
        f"symbol rows before deduplication. Excluded symbol rows: {excluded}.",
        f"- **Executable footprint:** {section_bytes:,} file-backed executable-section bytes "
        f"({sections}); {total['executable_bytes_total']:,} lie in the tracked union of symbol spans; "
        f"{section_bytes - total['executable_bytes_total']:,} are outside the measurable inventory "
        "(for example stripped/local routines, padding, or PLT).",
        f"- **Ownership conflicts:** {report['conflicting_entry_aliases']:,} conflicting entry/ISA "
        f"groups; {report['overlapping_mixed_domain_bytes']:,} bytes covered by spans assigned "
        "to different domains. Ambiguous cases stay unattributed.",
        "",
        "## Counting rules",
        "",
        "A function entry is a distinct normalized ARM/Thumb start in an executable section; "
        "aliases at that entry count once. An entry counts as exact only if a verified symbol "
        "covers its full recorded extent (the longest positive-size alias). Different entries "
        "can share bytes; each address is counted once in the byte totals. A shorter verified "
        "alias contributes only its verified byte span, not a full function entry. "
        "Behavioral translations and missing routines do not contribute exact bytes.",
        "",
        "Executable-span bytes are file-backed bytes under defined ELF `STT_FUNC` symbols in "
        "`SHF_EXECINSTR` sections. A span can include literal pools or in-symbol alignment; this "
        "is **not** a decoded instruction-byte metric. Separately verified tables in non-executable "
        "sections do not inflate it. The stripped ELF provides no complete function-boundary "
        "inventory, so neither percentage measures a full rebuild.",
        "",
        "Ownership uses reviewed game class names, identifiable dependency namespaces/API "
        "families, and fixed JNI prefixes in `tools/progress.py`. C++ library template "
        "instantiations count as dependency code even when called from the game. "
        "Unknown aliases can inherit the one known owner domain for the same entry; conflicting "
        "ownership remains unknown. Unreviewed names and shared/generic support code are not "
        "assumed to be RobTop's.",
        "",
        "## Regenerate",
        "",
        "After running the match verifier, run:",
        "",
        "```sh",
        'python3 tools/progress.py "$APK" --matches build/matches.tsv --write PROGRESS.md',
        "```",
        "",
        "Use `--check PROGRESS.md` instead of `--write` to fail if the checked-in snapshot "
        "is stale. Use `--json` for machine-readable output.",
        "",
        f"Reference `libgame.so` SHA-256: `{report['native_sha256']}`.",
        f"Verifier report SHA-256: `{report['match_report_sha256']}`.",
    ])
    return "\n".join(out) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("apk", type=Path, help="pinned Geometry Dash 1.0 APK")
    parser.add_argument("--matches", type=Path, default=ROOT / "evidence" / "arm-byte-matches.tsv")
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--write", type=Path, help="write Markdown to this path")
    modes.add_argument("--check", type=Path, help="verify a checked-in Markdown snapshot")
    modes.add_argument("--json", action="store_true", help="instead emit the numeric JSON report")
    args = parser.parse_args()
    report = build_report(args.apk, args.matches)
    if args.json:
        print(json.dumps({"schema_version": 1, **report}, indent=2, sort_keys=True))
        return
    markdown = render(report)
    if args.write:
        args.write.write_text(markdown, encoding="utf-8")
    elif args.check:
        if args.check.read_text(encoding="utf-8") != markdown:
            parser.exit(1, f"Stale matching progress snapshot: {args.check}\n")
    else:
        print(markdown, end="")


if __name__ == "__main__":
    main()
