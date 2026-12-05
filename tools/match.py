"""Compile recovered C++ and compare full symbol byte spans, not mnemonics."""
import argparse
import csv
import re
from pathlib import Path
import subprocess
import sys
from elf32 import Elf, apk_lib
from place_gameplay import COMPLETION_PRIVATE, INIT_PRIVATE, place, split_collision_table, split_table
from place_frames import place_frames
from lifecycle_sections import remove_scaffolding

def run(args):
    subprocess.run([str(arg) for arg in args], check=True)

def discard_abi_only_constructors(path):
    """Do not link constructors synthesized from the partial class views."""
    source=path.read_text()
    for symbol in ("_ZN7cocos2d8CCObjectC2Ev", "_ZN19AllocatedGameObjectC2Ev", "_ZN10GameObjectC1Ev",
                   "_ZN19LevelSettingsObjectC1Ev", "_ZN9PlayLayerC1Ev",
                   "_ZN10GameObjectC2Ev", "_ZN15EndPortalObjectC1Ev",
                   "_ZN25InitializationAllocObjectC2Ev", "_ZN7UILayerC1Ev",
                   "_ZN17AudioEffectsLayerC1Ev", "_ZN18GameEffectsManagerC1Ev",
                   "_ZN12PlayerObjectC1Ev"):
        section=re.compile(r"(?ms)^\s*\.section\s+\.text\."+re.escape(symbol)
                           +r",[^\n]*\n.*?^\s*\.size\s+"+re.escape(symbol)+r",[^\n]*$")
        source=section.sub("",source)
    if "__stack_chk_" in source:
        raise ValueError("Unexpected stack guard in level fixtures")
    path.write_text(source)

def replace_compiled_sections(path, alternate, names, profile):
    """Select whole compiler-emitted functions without changing instructions."""
    primary=path.read_text()
    secondary=alternate.read_text()
    for symbol in names:
        section=re.compile(r"(?ms)^\s*\.section\s+\.text\."+re.escape(symbol)
                           +r",[^\n]*\n.*?^\s*\.size\s+"+re.escape(symbol)+r",[^\n]*$")
        old=section.search(primary)
        new=section.search(secondary)
        if old is None or new is None or "__stack_chk_" in new[0]:
            raise ValueError(f"Invalid {profile} assembly for {symbol}")
        replacement=re.sub(r"(?<![\w.])\.L[\w.$]+",
                           lambda m:f".Lmatch_{profile}_"+m[0][2:],new[0])
        primary=primary[:old.start()]+replacement+primary[old.end():]
    path.write_text(primary)


def parser():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("apk",type=Path)
    p.add_argument("--toolchain",type=Path,required=True,
        help="NDK r8 toolchains/arm-linux-androideabi-4.4.3/prebuilt/linux-x86")
    p.add_argument("--qemu-i386",type=Path,help="Run NDK's 32-bit host compiler under qemu-user")
    p.add_argument("--i386-loader",type=Path,help="Explicit 32-bit loader, e.g. /usr/lib32/ld-linux.so.2")
    p.add_argument("--i386-libdir",type=Path,help="32-bit library directory if using an explicit loader")
    p.add_argument("--assembler",default="arm-linux-gnueabi-as",help="GNU ARM cross assembler")
    p.add_argument("--linker",default="arm-linux-gnueabi-ld",help="GNU ARM cross linker")
    p.add_argument("--out",type=Path,default=Path("build"))
    return p

def main():
    p=parser()
    a=p.parse_args()
    if bool(a.i386_loader)!=bool(a.i386_libdir):
        p.error("--i386-loader and --i386-libdir must be supplied together")
    root=Path(__file__).resolve().parents[1]
    a.out.mkdir(parents=True,exist_ok=True)
    ref=Elf(apk_lib(a.apk))
    compiler=a.toolchain/"libexec/gcc/arm-linux-androideabi/4.4.3/cc1plus"
    arm_flags=["-march=armv5te","-mfloat-abi=soft"]
    prefix=[a.qemu_i386] if a.qemu_i386 else []
    if a.i386_loader:prefix.extend([a.i386_loader,"--library-path",a.i386_libdir])
    if not compiler.is_file():p.error(f"Compiler not found: {compiler}")
    practice=("checkpoint","practice_restore","practice_state","practice_hud","practice_pause","practice_objects","practice_ui")
    object_build=("object_init","object_setup","object_transform","object_special","object_special_wave")
    bundles=("accessors","logic","gameplay","level","scene","frames","init_entry","init_local","init_audio","play_init","init_helpers","init_factories","lifecycle_owners","play_reset","player_death","player_init","visual_camera_effects","ship_visual","visual_objects","camera","completion_stats","complete_flow","end_portal","end_portal_lifetime","end_level_ui","level_archive",*practice,*object_build)
    tables={}
    placed_functions=set()
    for name in bundles:
        cpp=root/f"src/{name}.cpp"
        if not cpp.is_file():p.error(f"Missing C++ source: {cpp.name}")
        asm=a.out/f"{name}.s";obj=a.out/f"{name}.o"
        sections=["-ffunction-sections"] if name in ("gameplay","level","scene","frames","init_entry","init_local","init_audio","play_init","init_helpers","init_factories","lifecycle_owners","play_reset","player_death","player_init","visual_camera_effects","ship_visual","visual_objects","camera","completion_stats","complete_flow","end_portal","end_portal_lifetime","end_level_ui","level_archive",*practice,*object_build) else []
        common=prefix+[compiler,"-quiet",*arm_flags,"-mthumb","-mfpu=vfp","-mbionic",
                       "-fPIC","-O0","-fomit-frame-pointer","-fno-exceptions","-fno-rtti",
                       "-fno-unwind-tables",*sections]
        deferred=["-fstack-protector","--param","ssp-buffer-size=4096"]
        profile=[] if name in ("accessors","logic","gameplay") else deferred
        if name in ("init_helpers","play_init","lifecycle_owners","play_reset","player_init","visual_camera_effects","ship_visual","camera","completion_stats","complete_flow","end_portal","end_portal_lifetime","end_level_ui","level_archive",*practice,*object_build):
            profile=profile+["-mtune=xscale"]  # instruction selection, same ARMv5TE ISA
        if name in ("lifecycle_owners","end_portal_lifetime","checkpoint","practice_ui","object_init","object_special","object_special_wave"):
            profile=profile+["-fdata-sections"]  # isolate vtable shape scaffolding
        run(common+profile+["-o",asm,cpp])
        if name=="lifecycle_owners":
            remove_scaffolding(asm)
        if name=="end_portal_lifetime":
            remove_scaffolding(asm,("_ZN15EndPortalObjectC2Ev","_ZN15EndPortalObjectD2Ev"),
                                {"_ZTV15EndPortalObject":732})
        if name=="end_level_ui":
            remove_scaffolding(asm,(),{"_ZTV13EndLevelLayer":576})
            split_table(asm,"_ZN13EndLevelLayer10getEndTextEv",".gd_end_ui_text_table")
        if name=="checkpoint":
            remove_scaffolding(asm,(),{"_ZTV16CheckpointObject":392})
        if name=="practice_ui":
            remove_scaffolding(asm,(),{"_ZTV10PauseLayer":572})
        if name=="object_init":
            remove_scaffolding(asm,(),{"_ZTV10GameObject":732})
        if name=="object_special":
            remove_scaffolding(asm,("_ZN10RingObjectD2Ev",),{"_ZTV10RingObject":732})
        if name=="object_special_wave":
            remove_scaffolding(asm,(),{"_ZTV12CCCircleWave":368})
        if name=="object_setup":
            split_table(asm,"_ZN10GameObject11customSetupEv",".gd_setup_table")
        if name=="object_transform":
            split_table(asm,"_ZN10GameObject7addGlowEv",".gd_object_transform_glow_table")
        if name=="completion_stats":
            split_table(asm,"_ZN11GameManager24reportPercentageForLevelEiib",
                        (".gd_stats_normal_table",".gd_stats_practice_table"))
        if name=="gameplay":
            stack_asm=a.out/"gameplay-stack.s"
            # Deferred stack slots without instrumentation. Keep the compiler's
            # complete sections and local table/constant pools.
            run(common+deferred+["-o",stack_asm,cpp])
            replace_compiled_sections(asm,stack_asm,(
                "_ZN12PlayerObject6updateEf",
                "_ZN9PlayLayer15checkCollisionsEf",
                "_ZN12PlayerObject18collidedWithObjectEfP10GameObject",
                "_ZN12PlayerObject21checkSnapJumpToObjectEP10GameObject",
            ),"stack")
        if name in ("gameplay","level"):
            tuned=a.out/f"{name}-xscale.s"
            run(common+deferred+["-mtune=xscale","-o",tuned,cpp])
            tuned_symbol=("_ZN12PlayerObject11flipGravityEb" if name=="gameplay"
                          else "_ZN19LevelSettingsObject16objectFromStringESs")
            replace_compiled_sections(asm,tuned,(tuned_symbol,),"xscale")
        if name=="gameplay":
            split_collision_table(asm)
        if name == "visual_objects":
            split_table(asm,"_ZN9PlayLayer16applyEnterEffectEP10GameObject",".gd_enter_effect_table")
        if name == "init_audio":
            split_table(asm,"_ZN10LevelTools16getAudioFileNameEi",".gd_init_filename_table")
            split_table(asm,"_ZN10LevelTools14getAudioStringEi",".gd_init_chart_table")
        if name in ("level","scene","init_entry","init_audio","init_local","play_init","init_helpers","init_factories","play_reset","player_death","player_init","visual_camera_effects","ship_visual","visual_objects","camera","completion_stats","complete_flow","end_portal","end_level_ui","level_archive"):discard_abi_only_constructors(asm)
        run([a.assembler,*arm_flags,"-meabi=5","-o",obj,asm])
        if name in ("gameplay","level","scene","frames","init_entry","init_local","init_audio","play_init","init_helpers","init_factories","lifecycle_owners","play_reset","player_death","player_init","visual_camera_effects","ship_visual","visual_objects","camera","completion_stats","complete_flow","end_portal","end_portal_lifetime","end_level_ui","level_archive",*practice,*object_build):
            fixture_out=a.out if name=="gameplay" else a.out/name
            fixture_out.mkdir(exist_ok=True)
            fixture=(place_frames if name=="frames" else place)(ref,obj,fixture_out,a.assembler,a.linker)
            overlap=tables.keys() & fixture.keys()
            if overlap:raise ValueError(f"Duplicate reconstructed symbols: {sorted(overlap)}")
            placed_functions.update(fixture)
            tables.update(fixture)
            continue
        if name=="logic":
            # Link the isolated tempo routine and its table at the original
            # addresses, so *actual relocated words* can be compared, not masked.
            linked=a.out/"logic.elf"
            run([a.linker,"-e","0x1aa085","--section-start=.text=0x1aa084",
                 "--section-start=.rodata=0x498168","-o",linked,obj])
            obj=linked
        elf=Elf(obj.read_bytes())
        if name=="logic":
            va=0x498168
            assert elf.span(va,40,elf.names.index(".rodata"))==ref.span(va,40,ref.names.index(".rodata")), "BPM jump table differs"
        for sym in elf.symbols(".symtab"):tables[sym[0]]=(elf,sym)
    original={s[0]:s for s in ref.symbols(".dynsym")}
    targets=[]
    for name in ("candidates.tsv","logic.tsv","gameplay.tsv","physics-candidates.tsv","level-candidates.tsv","frames.tsv","init-entry.tsv","lifecycle.tsv","visual.tsv","completion.tsv","practice.tsv","objects.tsv"):
        f=root/"src"/name
        rows=[line.split("\t") for line in f.read_text().splitlines()]
        targets.extend(rows)
    if len({symbol for symbol,_ in targets})!=len(targets):
        raise ValueError("Duplicate symbol in verification manifests")
    private_rows=[]
    for symbol, (va, size) in (INIT_PRIVATE | COMPLETION_PRIVATE).items():
        built, sym=tables[symbol]
        actual=built.body(sym)
        expected=ref.span(va&~1,size,ref.names.index(".text"))
        exact=(sym[1]==va and actual==expected)
        difference=next((i for i,(r,o) in enumerate(zip(expected,actual)) if r!=o),min(len(expected),len(actual)))
        private_rows.append(("exact" if exact else "different", f"0x{va&~1:08x}", size, len(actual), symbol, "" if exact else difference))
    for filename,roster in (("init-private-matches.tsv",INIT_PRIVATE),
                            ("completion-private-matches.tsv",COMPLETION_PRIVATE)):
        with (a.out/filename).open("w", encoding="utf-8", newline="") as f:
            w=csv.writer(f, delimiter="\t", lineterminator="\n")
            w.writerow(["status","apk_address","apk_bytes","built_bytes","symbol","first_difference"])
            w.writerows(row for row in private_rows if row[4] in roster)
    if unlisted:=placed_functions-INIT_PRIVATE.keys()-COMPLETION_PRIVATE.keys()-{symbol for symbol,_ in targets}:
        raise ValueError(f"Missing verification manifest entries: {sorted(unlisted)}")
    # Lock coverage by identity as well as count; a new match cannot replace
    # a regressed or omitted v0.2.0 match.
    baseline_path=root/"evidence/arm-byte-matches-v0.2.0.tsv"
    with baseline_path.open(encoding="utf-8",newline="") as old:
        baseline={r["symbol"]:(r["apk_address"],int(r["apk_bytes"]))
                  for r in csv.DictReader(old,delimiter="\t") if r["status"]=="exact"}
    if len(baseline)!=403:
        raise ValueError("The v0.2.0 baseline must contain 403 exact symbols")
    verified={}
    tally={}
    with (a.out/"matches.tsv").open("w",encoding="utf-8",newline="") as f:
        w=csv.writer(f,delimiter="\t",lineterminator="\n")
        w.writerow(["status","apk_address","apk_bytes","built_bytes","symbol","method","first_difference"])
        for symbol,method in targets:
            src=original[symbol]; expect=ref.body(src)
            found=tables.get(symbol)
            actual=found[0].body(found[1]) if found else b""
            if found and actual==expect:
                status="exact"
                difference=""
                verified[symbol]=(f"0x{src[1]&~1:08x}",len(expect))
            else:
                status="missing" if not found else "different"
                difference=next((i for i,(r,o) in enumerate(zip(expect,actual)) if r!=o),min(len(expect),len(actual)))
            tally[status]=tally.get(status,0)+1
            w.writerow([status,f"0x{src[1]&~1:08x}",len(expect),len(actual),symbol,method,difference])
    if regressions := sorted(n for n,v in baseline.items() if verified.get(n)!=v):
        raise ValueError(f"v0.2.0 regressions: {regressions}")
    # The eight relocated offsets are part of the original collision
    # control flow. Comparing the dispatcher body alone is insufficient.
    collision_table=(a.out/"collision-table-verdict.txt").read_text().strip()
    if collision_table!="exact":
        raise ValueError("Collision dispatch table differs from the APK")
    print(tally)
    print("Stripped init/completion helpers:",sum(row[0]=="exact" for row in private_rows),"/",len(private_rows))
    return int(tally.get("different",0)+tally.get("missing",0)!=0 or any(row[0]!="exact" for row in private_rows))

if __name__=="__main__":
    sys.exit(main())
