#!/usr/bin/env python3
"""Compile matching TUs in isolation and index their host symbol dependencies.

Never links or executes a recovered TU. The optional reference probe reports
only ELF header/dynamic ABI metadata from the hash-pinned APK.
"""
import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import re
import struct
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
PROFILES = {
    "host-default": (),
    "host-legacy-string": ("-D_GLIBCXX_USE_CXX11_ABI=0",),
    "x86-ilp32": ("-m32", "-D_GLIBCXX_USE_CXX11_ABI=0"),
    "x86-ilp32-aligned": ("-m32", "-malign-double", "-D_GLIBCXX_USE_CXX11_ABI=0"),
}
COMMON = ("-std=gnu++98", "-O0", "-fno-exceptions", "-fno-pie", "-fno-pic", "-fdiagnostics-color=never")
DSOS = {
    "libstdc++.so": "cpp_runtime",
    "libgcc_s.so.1": "compiler_runtime",
    "libc.so.6": "c_runtime",
    "libm.so.6": "c_runtime",
    "libpthread.so.0": "c_runtime",
    "libdl.so.2": "c_runtime",
}
LIBC_BOUNDARY = frozenset("arc4random atan2 atoi ceil ceilf floor floorf fmod fmodf lrand48 memcpy memmove memset qsort rand round roundf sqrt sqrtf strcmp strlen strcmp strtol time".split())
PLATFORM = re.compile(r"^(?:__android_|AAsset|ANative|JNI_|Java_|egl[A-Z]|gl[A-Z]|SL_IID_)|^(?:JNIEnv|JavaVM|JniHelper|OpenSLEngine)::")
COMPILER = re.compile(r"^(?:__aeabi_|__gnu_Unwind_|_Unwind_|__udivdi3$|__divdi3$|__umoddi3$|__moddi3$|__stack_chk_|__x86\.|_GLOBAL_OFFSET_TABLE_$)")
CXX_RUNTIME = re.compile(r"^(?:__cxa_|__gxx_|__dynamic_cast$|_Zdl|_Zda|_Znw|_Zna|_ZSt)")
SCAFFOLD = re.compile(r"::slot_[0-9a-f_]+\(|\b(?:object_init_abi|end_lifetime_abi|ring_abi|practice_abi)::|(?:vtable|typeinfo(?: name)?) for (?:AllocatedGameObject|InitializationAllocObject)$")
REFERENCE_BLOBS = re.compile(r"^gd10_(?:chart_|.*(?:zero|black|rect|serial)$)")


def run(argv, data=None, check=False):
    p = subprocess.run(argv, input=data, text=True, capture_output=True, cwd=ROOT,
                       env={**os.environ, "LC_ALL": "C"}, check=False)
    if check and p.returncode:
        raise RuntimeError(f"{argv[0]} failed: {p.stderr.strip()}")
    return p


def parse_nm(text):
    for line in text.splitlines():
        # POSIX format: name type [value [size]]. nm diagnostics and
        # file/archive headers are not symbol entries.
        fields = line.split()
        if len(fields) >= 2 and len(fields[1]) == 1 and not fields[0].endswith(":"):
            name, kind = fields[:2]
            yield name.split("@", 1)[0], kind


def elf_target(path):
    with path.open("rb") as stream:
        head = stream.read(20)
    if len(head) != 20 or head[:4] != b"\x7fELF" or head[5] not in (1,2):
        return None
    machine = int.from_bytes(head[18:20], "little" if head[5] == 1 else "big")
    return head[4], machine


def runtime_exports(cxx, nm, flags, target, names):
    result = defaultdict(set)
    found = []
    for library in DSOS:
        p = run([cxx, *flags, f"-print-file-name={library}"], check=True)
        path = Path(p.stdout.strip())
        if not path.is_file() or elf_target(path) != target:
            continue  # GCC may fall back to 64-bit search paths under -m32.
        symbols = run([nm, "-D", "-g", "-P", "--defined-only", str(path)])
        if symbols.returncode:
            continue
        found.append(library)
        for name, _ in parse_nm(symbols.stdout):
            if name in names:
                result[name].add(library)
    return result, found


def category(name, pretty, exporters):
    # This is dependency purpose, not original ownership/coverage attribution.
    if SCAFFOLD.search(pretty):
        return "abi_scaffold"
    if COMPILER.match(name):
        return "compiler_runtime"
    if PLATFORM.match(name) or PLATFORM.match(pretty):
        return "platform"
    if name.startswith("gd10_"):
        return "reference_data" if REFERENCE_BLOBS.match(name) else "reference_helpers"
    if "cocos2d::JniHelper::" in pretty:
        return "platform"
    if CXX_RUNTIME.match(name) or pretty.startswith(("std::", "__gnu_cxx::", "__cxxabiv1::",
                                                     "vtable for __cxxabiv1::")):
        return "cpp_runtime"
    if pretty.startswith(("cocos2d::","CocosDenshion::")):
        return "engine"
    if any(id_.startswith(("libc.", "libm.", "libdl.", "libpthread.")) for id_ in exporters) or name in LIBC_BOUNDARY:
        return "c_runtime"
    if exporters:
        return DSOS[sorted(exporters)[0]]
    if name.startswith(("_ZTV", "_ZTI", "_ZTS", "_ZTT", "_ZTC")):
        return "type_abi"
    if name.startswith("_Z"):
        return "game_unimplemented_or_signature"
    return "unclassified"


def duplicate_kind(name, entries):
    # nm can show local-looking 'u' for STB_GNU_UNIQUE and lower-case
    # weak-undefined 'w'/'v'. The latter are not providers.
    n_strong = sum(t not in {"W", "V", "u"} for t in entries.values())
    if n_strong > 1:
        return "strong_collision"
    if n_strong == 1:
        return "strong_with_coalescible"
    if name.startswith(("_ZTV", "_ZTI", "_ZTS", "_ZTT", "_ZTC")):
        return "coalescible_type_metadata"
    return "coalescible_function_or_data"


def clean_diagnostics(s, scratch):
    return s.replace(str(scratch), "<temporary>").replace(str(ROOT)+"/", "").strip()


def probe_sizes(cxx, nm, flags, scratch, label, snippet):
    obj = scratch / f"{label}.o"
    p = run([cxx, *COMMON, *flags, "-x", "c++", "-c", "-o", str(obj), "-"], snippet)
    if p.returncode:
        return None, clean_diagnostics(p.stderr, scratch), None
    output = run([nm, "-P", "-g", "--defined-only", str(obj)], check=True)
    sizes = {fields[0].removeprefix("audit_"): int(fields[3],16)
             for fields in (line.split() for line in output.stdout.splitlines())
             if len(fields)==4 and fields[0].startswith("audit_")}
    return sizes, None, elf_target(obj)


def measure(cxx, nm, flags, scratch):
    macro = '#define SIZE(name, expression) extern "C" { char audit_##name[(expression)]; }\n'
    platform = """
SIZE(pointer, sizeof(void*))
SIZE(long_type, sizeof(long))
SIZE(size_t, sizeof(__SIZE_TYPE__))
SIZE(double_type, sizeof(double))
struct Align { char pad; double value; };
SIZE(aggregate_double_offset, __builtin_offsetof(Align, value))
SIZE(member_function_pointer, sizeof(void (Align::*)()))
"""
    probes = {
        "machine": platform,
        "host_std_string": "#include <string>\nSIZE(std_string, sizeof(std::string))\n",
        "level_abi": '#include "src/level_abi.h"\n'
                     'SIZE(recovered_string, sizeof(std::string))\n'
                     'SIZE(point, sizeof(cocos2d::CCPoint))\n'
                     'SIZE(object_record_view, sizeof(GameObject))\n',
        "checkpoint_abi": '#include "src/checkpoint.h"\nSIZE(checkpoint, sizeof(CheckpointObject))\n',
        "player_init_abi": '#include "src/player_init_abi.h"\nSIZE(player, sizeof(PlayerObject))\n',
    }
    results = {}
    target = None
    for name, code in probes.items():
        metrics, diagnostic, may_target = probe_sizes(cxx, nm, flags, scratch, name, macro + code)
        if name=="machine":
            target = may_target
        results[name] = {"sizes": metrics, "error": diagnostic}
    return target, results


def reference_metadata(apk):
    sys.path.insert(0, str(ROOT / "tools"))
    from elf32 import APK_SHA, Elf, apk_lib
    data = apk_lib(apk)
    elf = Elf(data)
    dyn_idx = elf.names.index(".dynamic")
    dyn = elf.sections[dyn_idx]
    entries = struct.iter_unpack("<II", data[dyn[4]:dyn[4]+dyn[5]])
    needed = [elf.string(dyn[6], val) for tag,val in entries if tag == 1]
    return {
        "apk_sha256": APK_SHA, "elf_class_bits": 32, "elf_machine": "ARM",
        "elf_flags": f"0x{struct.unpack_from('<I',data,36)[0]:08x}",
        "dt_needed": sorted(needed),
        "compiler_profile": "ARMv5TE Thumb, soft-float calls (tools/match.py)",
    }


def audit_profile(args, label, paths, target_triple, scratch):
    flags = PROFILES[label]
    if label.startswith("x86-") and not re.match(r"(?:x86_64|i.86)(?:-|$)",target_triple):
        return {"state": "not_applicable", "reason": "not an x86 GCC target", "flags": list(flags)}
    target, probes = measure(args.cxx,args.nm,flags,scratch)
    def compile_one(rel):
        obj = scratch / f"{rel.stem}.o"
        result = run([args.cxx, *COMMON, *flags, "-c", rel.as_posix(), "-o", str(obj)])
        status = {"compiled": result.returncode==0, "diagnostics": clean_diagnostics(result.stderr, scratch)}
        if result.returncode:
            return rel.as_posix(), status, []
        s = run([args.nm, "-g", "-P", str(obj)], check=True)
        return rel.as_posix(), status, list(parse_nm(s.stdout))
    defs, refs = defaultdict(dict), defaultdict(dict)
    units = {}
    with ThreadPoolExecutor(max_workers=args.jobs) as exe:
        for rel, status, symbols in exe.map(compile_one, paths):
            units[rel]=status
            for name, kind in symbols:
                (refs if kind in {"U", "w", "v"} else defs)[name][rel]=kind
    pending=sorted(set(refs)-set(defs))
    duplicate=sorted(n for n in defs if len(defs[n])>1)
    names = sorted(set(refs) | set(duplicate))
    decoded=dict(zip(names, run([args.cxxfilt], "\n".join(names)+"\n", check=True).stdout.splitlines(), strict=True)) if names else {}
    runtimes, checked = runtime_exports(args.cxx,args.nm,flags,target,set(pending))
    missing = {}
    for name in pending:
        matches = sorted(runtimes[name])
        missing[name] = {"demangled": decoded[name], "category": category(name, decoded[name], matches),
                         "users": refs[name], "host_runtime_exports": matches,
                         "weak_only": all(k != "U" for k in refs[name].values())}
    duplicates = {n:{"demangled":decoded[n],"kind":duplicate_kind(n,defs[n]),"providers":defs[n]}
                  for n in duplicate}
    linked = {n:{"demangled":decoded[n],"providers":defs[n],"users":refs[n]}
              for n in sorted(set(refs)&set(defs))}
    for rel,info in units.items():
        info["externally_unresolved"]= [n for n in missing if rel in refs[n]]
        info["has_source_provider"]= [n for n in linked if rel in refs[n]]
    return {
        "state": "audited", "flags": list(flags), "elf_target": target, "probes": probes,
        "summary": {"translation_units":len(units), "compiled":sum(v["compiled"] for v in units.values()),
                    "unresolved":dict(sorted(Counter(v["category"] for v in missing.values()).items())),
                    "duplicate_definitions": dict(sorted(Counter(v["kind"] for v in duplicates.values()).items()))},
        "checked_host_runtimes": checked, "units": units, "unresolved": missing,
        "source_provider_edges": linked, "duplicates": duplicates,
    }


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--cxx",default=os.environ.get("CXX","g++"),help="GNU frontend executable (not command + flags)")
    cli.add_argument("--nm",default="nm")
    cli.add_argument("--cxxfilt",default="c++filt")
    cli.add_argument("--profile",action="append",choices=PROFILES)
    cli.add_argument("--jobs",type=int,default=min(8,os.cpu_count() or 1))
    cli.add_argument("--apk",type=Path,help="optional pinned APK for ELF metadata only")
    cli.add_argument("--output",required=True,type=Path,help="path for the generated JSON report")
    args=cli.parse_args()
    if args.jobs<1:cli.error("--jobs must be positive")
    target=run([args.cxx,"-dumpmachine"],check=True).stdout.strip()
    version=run([args.cxx,"--version"],check=True).stdout.splitlines()[0]
    paths=sorted(f.relative_to(ROOT) for f in (ROOT/"src").rglob("*.cpp"))
    data={"format_version":1,"compiler":{"version":version,"target":target},
          "common_flags":list(COMMON),"profiles":{}}
    if args.apk:
        data["reference"]=reference_metadata(args.apk)
    with tempfile.TemporaryDirectory(prefix="gd1-native-audit-") as temp:
        for name in dict.fromkeys(args.profile or PROFILES):
            scratch=Path(temp)/name
            scratch.mkdir()
            data["profiles"][name]=audit_profile(args,name,paths,target,scratch)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(data,indent=2,sort_keys=True)+"\n")
    for name,p in data["profiles"].items():
        if p["state"]!="audited":
            print(f"{name}: not applicable ({p['reason']})")
            continue
        s=p["summary"]
        print(f"{name}: {s['compiled']}/{s['translation_units']} TUs compile; "
              f"{sum(s['unresolved'].values())} unresolved symbol names; "
              f"{s['duplicate_definitions'].get('strong_collision',0)} strong duplicate names")
        for rel,unit in p["units"].items():
            if not unit["compiled"]:
                print("  "+rel+": "+next((s.strip() for s in unit["diagnostics"].splitlines()
                                           if "error:" in s),unit["diagnostics"]))
    print(f"Full dependency and ABI report: {args.output}")


if __name__=="__main__":
    main()
