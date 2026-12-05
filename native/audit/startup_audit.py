#!/usr/bin/env python3
"""Audit the pinned ARM startup/lifecycle calls and source-only host linkage.

Only ordered call metadata and small asset dimensions are written. Never
execute an original/reconstructed routine or bundle APK contents.
"""
import argparse
from collections import Counter, defaultdict
import csv
import json
from pathlib import Path
import plistlib
import struct
import sys
import tempfile
import zipfile

from audit import ROOT, COMMON, category, parse_nm, run

sys.path.insert(0, str(ROOT / "tools"))
from elf32 import APK_SHA, Elf, apk_lib
from progress import LIBGCC

ROOTS = (
    "_ZN9PlayLayer5sceneEP11GJGameLevel", "_ZN9PlayLayer6createEP11GJGameLevel",
    "_ZN9PlayLayerC1Ev", "_ZN9PlayLayer4initEP11GJGameLevel",
    "_ZN9PlayLayer22createObjectsFromSetupESs", "_ZN19LevelSettingsObject16objectFromStringESs",
    "_ZN10GameObject16objectFromStringESs", "_ZN10GameObject17stringSetupToDictESs",
    "_ZN10GameObject10keyToFrameEPKc", "_ZN10GameObject12createObjectEPKc",
    "_ZN10GameObject6createEPKc", "_ZN10GameObject4initEPKc", "_ZN10GameObject11customSetupEv",
    "_ZN10GameObject18setupTypeFromFrameEPKc", "_ZN10GameObject7addGlowEv",
    "_ZN10GameObject20createAndAddParticleEPKci", "_ZN10GameObject11setPositionERKN7cocos2d7CCPointE",
    "_ZN10RingObject6createEPKc", "_ZN10RingObject4initEPKc",
    "_ZN15EndPortalObject6createEv", "_ZN15EndPortalObject4initEv", "_ZN15EndPortalObject13triggerObjectEv",
    "_ZN12PlayerObject6createEiPN7cocos2d7CCLayerE", "_ZN12PlayerObject4initEiPN7cocos2d7CCLayerE",
    "_ZN9PlayLayer9startGameEv", "_ZN9PlayLayer10resetLevelEv",
    "_ZN9PlayLayer12updateCameraEf", "_ZN9PlayLayer16updateVisibilityEv",
    "_ZN9PlayLayer13destroyPlayerEv", "_ZN9PlayLayer13levelCompleteEv",
    "_ZN9PlayLayer12showEndLayerEv", "_ZN9PlayLayerD1Ev", "_ZN13EndLevelLayer11customSetupEv",
)
EXTRA_HELPERS = {
    0x1b6fc8:"gd10_object_random", 0x1b704c:"gd10_level_point_add",
    0x1b70ec:"gd10_object_replace_suffix", 0x1b6fd4:"gd10_object_color3",
    0x1bbb40:"gd10_level_color3", 0x192970:"gd10_collision_point_add",
    0x1b172c:"gd10_color3", 0x1b17a4:"gd10_death_color4",
    0x3f1f20:"_ZNSaIcEC1Ev", 0x3f1f30:"_ZNSaIcED1Ev",
    0x417670:"_ZNSsC1Ev", 0x4181d0:"_ZNSsC1EPKcRKSaIcE",
    0x418e88:"_ZNSsC1ERKSs", 0x418550:"_ZNSsD1Ev", 0x417750:"_ZNKSs5c_strEv",
    0x417f28:"_ZNKSs4findEPKcj", 0x419764:"_ZNSsaSEPKc",
}
# Pinned tables read from the APK and range-checked before following them.
# (MOV PC location) -> (address, number of 32-bit table-relative offsets).
JUMP_TABLES = {0x1b83e2:(0x4a166c,40),0x1bb7ec:(0x4a1ab0,44),
               0x1b7ee6:(0x4a14d0,45)}
EPILOGUE_ONLY = {(0x193c84,0x195638)}
PNGS = ("GJ_GameSheet.png", "game_bg_01_001.png", "groundSquare_001.png")
FRAMES = (
    "square_01_001.png", "spike_01_001.png", "spike_02_001.png",
    "bump_01_001.png", "ring_01_001.png", "portal_01_front_001.png",
    "portal_01_back_001.png", "floorLine_001.png", "groundSquareShadow_001.png",
    "whiteSquare60_001.png", "player_01_001.png", "player_01_2_001.png", "ship_01_001.png",
)


def names_from_evidence():
    exact = set()
    private = EXTRA_HELPERS.copy()
    for file in ("arm-byte-matches.tsv", "init-private-matches.tsv", "completion-private-matches.tsv"):
        with (ROOT/"evidence"/file).open() as stream:
            for row in csv.DictReader(stream,delimiter="\t"):
                if row["status"]=="exact":
                    exact.add(row["symbol"])
                    if row["symbol"].startswith("gd10_"):
                        private[int(row["apk_address"],16)]=row["symbol"]
    with (ROOT/"evidence"/"frames-private-matches.tsv").open() as stream:
        for row in csv.DictReader(stream,delimiter="\t"):
            if row["exact"]=="true":
                exact.add(row["label"])
                private[int(row["original_va"],16)]=row["label"]
    return exact, private


def plt_symbols(elf):
    # Pinned GNU ARM ELF uses a 20-byte initial stub, then 12-byte entries.
    plt = elf.sections[elf.names.index(".plt")]
    rel = elf.sections[elf.names.index(".rel.plt")]
    sym = elf.sections[rel[6]]
    assert rel[9] == 8 and sym[9] == 16 and plt[5] == 20 + 12*(rel[5]//8)
    result={}
    for n,(_,info) in enumerate(struct.iter_unpack("<II", elf.data[rel[4]:rel[4]+rel[5]])):
        assert info&255 == 22  # R_ARM_JUMP_SLOT
        name_idx=struct.unpack_from("<I",elf.data,sym[4]+(info>>8)*16)[0]
        result[plt[3]+20+12*n]=elf.string(sym[6],name_idx)
    return result


def table_targets(elf, start, end, table, count):
    sec = next(i for i,h in enumerate(elf.sections)
               if h[2]&2 and h[1]!=8 and h[3] <= table <= table+count*4 <= h[3]+h[5])
    targets={table+off for (off,) in struct.iter_unpack("<i",elf.span(table,count*4,sec))}
    if not targets or any(not start<=t<end or t&1 for t in targets):
        raise ValueError(f"Unexpected pinned table destinations at {table:#x}")
    return targets


def branch_scan(elf, sym):
    from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_MODE_ARM, CS_GRP_JUMP
    from capstone.arm import ARM_OP_IMM, ARM_REG_PC, ARM_CC_AL
    start=sym[1]&~1
    length=sym[2]
    code=elf.body(sym)
    decoder=Cs(CS_ARCH_ARM,CS_MODE_THUMB if sym[1]&1 else CS_MODE_ARM)
    decoder.detail=True
    # Walk branch successors instead of treating embedded literals as opcodes.
    # Indirect jumps/jump tables intentionally terminate that branch.
    stack=[start]
    seen=set()
    calls={}
    cut={}
    while stack:
        address=stack.pop()
        while start<=address<start+length and address not in seen:
            seen.add(address)
            insn=next(decoder.disasm(code[address-start:],address,count=1),None)
            if insn is None:
                cut[address]="undecodable"
                break
            ops=insn.operands
            immediate=ops[-1].imm if ops and ops[-1].type==ARM_OP_IMM else None
            mn=insn.mnemonic.split(".")[0]
            if mn in ("bl","blx"):
                if immediate is None or not start<=immediate<start+length:
                    calls[address] = ("indirect-call" if immediate is None else "direct-call",immediate)
                elif start<=immediate<start+length:
                    stack.append(immediate)
                    if (address,immediate) in EPILOGUE_ONLY:break
            elif mn in ("cbz","cbnz") or (mn.startswith("b") and CS_GRP_JUMP in insn.groups):
                if mn.startswith("bx") and insn.op_str=="lr":
                    break
                if immediate is not None:
                    if start<=immediate<start+length:
                        stack.append(immediate)
                    else:
                        calls[address]=("direct-tail",immediate)
                else:
                    cut[address]="indirect-branch"
                if insn.cc==ARM_CC_AL and mn not in ("cbz","cbnz"):
                    break
            elif "pc" in insn.op_str and (ARM_REG_PC in insn.regs_access()[1]):
                if address in JUMP_TABLES:
                    table,count=JUMP_TABLES[address]
                    stack.extend(table_targets(elf,start,start+length,table,count))
                elif mn not in ("pop",):
                    cut[address]="pc-write-or-jump-table"
                if insn.cc==ARM_CC_AL:break
            address+=insn.size
    return calls, cut


def asset_facts(path):
    with zipfile.ZipFile(path) as archive:
        sizes={}
        for name in PNGS:
            with archive.open("assets/"+name) as stream:
                header=stream.read(24)
            assert header[:8]==b"\x89PNG\r\n\x1a\n" and header[12:16]==b"IHDR"
            sizes[name]=struct.unpack(">II", header[16:24])
        atlas=plistlib.loads(archive.read("assets/GJ_GameSheet.plist"))
        return {
            "loose_png_sizes":sizes,
            "atlas_format":atlas["metadata"]["format"],
            "atlas_frames":{name:{k:v for k,v in atlas["frames"][name].items()
                                 if k in ("frame","offset","rotated","sourceSize")} for name in FRAMES},
        }


def engine_exports(archives, nm):
    providers=defaultdict(set)
    for path in archives:
        if not path.is_file():
            raise ValueError(f"Missing host engine archive: {path}")
        for symbol,kind in parse_nm(run([nm,"-P","-g","--defined-only",str(path)],check=True).stdout):
            providers[symbol].add(path.name)
    return providers


def link_probe(args, host, names):
    roots=set(ROOTS)
    source=(ROOT/"src")
    failed={}
    with tempfile.TemporaryDirectory(prefix="gd-native-startup-") as temporary:
        temp=Path(temporary)
        objects=[]
        available=sorted(source.rglob("*.cpp"))
        for path in available:
            obj=temp/(path.stem+".o")
            p=run([args.cxx,*COMMON,"-ffunction-sections","-fdata-sections","-c",str(path.relative_to(ROOT)),
                   "-o",str(obj)])
            if p.returncode:
                failed[path.name]=p.stderr.replace(str(temp),"<temporary>").strip()
            else:
                objects.append(str(obj))
        extracted = {}
        for role, archives in (("matching_only",[]),("with_real_host_engine",args.engine_archive)):
            if role=="with_real_host_engine" and not archives:continue
            output=temp/(role+".o")
            p=run([args.cxx,"-no-pie","-nostdlib","-r","-Wl,--gc-sections",*("-Wl,-u,"+x for x in sorted(roots)),
                   "-o",str(output),*objects,"-Wl,--start-group",*(str(x) for x in archives),"-Wl,--end-group"])
            if p.returncode:
                extracted[role]={"linked":False,"diagnostics":p.stderr.replace(str(temp),"<temporary>").strip()}
                continue
            out=run([args.nm,"-P","-g",str(output)],check=True).stdout
            undef = {}
            for name,kind in parse_nm(out):
                if kind not in ("U","w","v"):
                    continue
                info=host["unresolved"].get(name,{})
                undef[name]={"strength":kind,"category":info.get("category",category(name,names.get(name,name),[])),
                             "demangled":info.get("demangled",names.get(name,name))}
            extracted[role]={"linked":True,"complete":False,"unresolved":dict(sorted(undef.items()))}
        return {"compile_failures":failed,"compiled_units":len(objects),"scoped_relocatable_links":extracted,
                "note":"An -r link is not a runnable executable. It retains all unresolved references."}


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--apk",type=Path,required=True)
    cli.add_argument("--host-report",type=Path,required=True,help="N1 audit.py JSON including host-default")
    cli.add_argument("--engine-archive",type=lambda p:Path(p).resolve(),action="append",default=[],
                     help="actual native static engine/backend archive; repeatable")
    cli.add_argument("--output",type=Path,required=True)
    cli.add_argument("--link-probe",action="store_true",
                     help="compile a scoped startup set and perform native -r probes (never run)")
    cli.add_argument("--cxx",default="g++")
    cli.add_argument("--nm",default="nm")
    cli.add_argument("--cxxfilt",default="c++filt")
    args=cli.parse_args()
    host_json=json.loads(args.host_report.read_text())
    host=host_json["profiles"]["host-default"]
    elf=Elf(apk_lib(args.apk))
    dyn={s[0]:s for s in elf.symbols(".dynsym") if s[0] and s[2] and s[3]==2}
    by_addr=defaultdict(list)
    for name,sym in dyn.items():
        by_addr[sym[1]&~1].append(name)
    exact,private=names_from_evidence()
    for address,names in by_addr.items():
        names.sort(key=lambda s:(s not in exact,s))
    plt=plt_symbols(elf)
    engine=engine_exports(args.engine_archive,args.nm)
    scans={name:branch_scan(elf,dyn[name]) for name in ROOTS}
    used=set(ROOTS)
    for calls,_ in scans.values():
        for _,target in calls.values():
            if target is not None:
                used.update(by_addr.get(target, [plt.get(target) or private.get(target) or f"unlabeled@{target:#x}"]))
    used|=set(host["unresolved"]) | set(engine)
    names=dict(zip(sorted(used),run([args.cxxfilt],"\n".join(sorted(used))+"\n",check=True)
                   .stdout.splitlines(),strict=True))
    result={"schema":1,"apk_sha256":APK_SHA,"original_calls":{},"original_asset_metadata":asset_facts(args.apk),
            "host_compiler":host_json["compiler"],
            "engine_archives":[p.name for p in args.engine_archive],
            "diagnostic_scope":"CFG static calls in selected routines, not execution order; "
                               "three pinned switch tables followed, other indirect branches/calls unresolved."}
    pending=defaultdict(set)
    for name,(calls,cut) in scans.items():
        entry=dyn[name][1]&~1
        edges=[]
        for pc,(kind,target) in sorted(calls.items()):
            edge={"relative_address":pc-entry,"kind":kind}
            if target is not None:
                aliases=by_addr.get(target,[])
                callee=(aliases[0] if aliases else
                        plt.get(target) or private.get(target) or f"unlabeled@{target:#x}")
                purpose=("stripped_unattributed" if callee.startswith("unlabeled@") else
                         "compiler_runtime" if LIBGCC.match(callee) else category(callee,names[callee],[]))
                if target in plt and purpose=="unclassified":
                    purpose="platform_or_runtime_import"
                verified=any(a in exact for a in aliases) or callee in exact
                edge.update(symbol=callee,demangled=names[callee],arm_verified=verified,
                            category=purpose,host_engine_exports=sorted(engine[callee]),
                            host_source_provider_edge=callee in host["source_provider_edges"],
                            host_runtime_exports=host["unresolved"].get(callee,{}).get("host_runtime_exports",[]))
                if not verified:pending[callee].add(name)
            edges.append(edge)
        result["original_calls"][name]={
            "demangled":names[name],"bytes":dyn[name][2],"arm_verified":name in exact,
            "calls":edges,"control_flow_cuts":{pc-entry:why for pc,why in sorted(cut.items())}}
    result["not_in_matching_evidence"]={
        name:{"demangled":names[name],"callers":sorted(callers),"host_engine_exports":sorted(engine[name])}
        for name,callers in sorted(pending.items())
    }
    if args.link_probe:
        result["host_link_probe"]=link_probe(args,host,names)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
    counts=Counter(e["kind"] for entry in result["original_calls"].values() for e in entry["calls"])
    print(f"{len(scans)} startup/lifecycle routines; {counts['direct-call']} direct calls, "
          f"{counts['direct-tail']} direct tail exits, {counts['indirect-call']} indirect call sites")
    print(f"{len(pending)} unique direct callee names not in ARM matching evidence")
    for name,probe in result.get("host_link_probe",{}).get("scoped_relocatable_links",{}).items():
        if probe["linked"]:
            print(f"{name}: relocatable only, {len(probe['unresolved'])} unresolved names")
        else:print(f"{name}: link probe failed")
    print(f"Local metadata report: {args.output}")


if __name__=="__main__":
    main()
