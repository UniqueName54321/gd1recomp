"""Verify relinked gameplay functions against their exact APK locations.

The synthesized NOBITS sections label original dependency addresses for the
linker. They contain no implementation; the linked ELF is not executable.
"""
from collections import defaultdict
from pathlib import Path
import re
import subprocess
import struct
from elf32 import Elf

INIT_PRIVATE = {
    "gd10_init_random": (0x19286d, 12),
    "gd10_init_color3": (0x192879, 120),
    "gd10_init_color4": (0x1928f1, 128),
}

COMPLETION_PRIVATE = {"gd10_end_point_add": (0x222e35, 68)}

VALID = re.compile(r"[A-Za-z_][A-Za-z0-9_]*$")

def split_table(path, label, section):
    """Give the compiler-generated dispatch table its own original placement."""
    text=path.read_text()
    mark=label+":"
    if mark not in text:return
    start=text.index(mark)
    end=text.index("\t.size\t"+label,start)
    body=text[start:end]
    rx=r"(?m)^\s*\.section\s+\.rodata(?:\s*[^\n]*)?$"
    sections=(section,) if isinstance(section,str) else tuple(section)
    if len(re.findall(rx,body))!=len(sections):
        raise ValueError(f"Unexpected GCC dispatch table count: {label}")
    names=iter(sections)
    body=re.sub(rx,lambda _:f'\n\t.section\t{next(names)},"a",%progbits',body)
    path.write_text(text[:start]+body+text[end:])

def split_collision_table(path):
    split_table(path, "_ZN9PlayLayer15checkCollisionsEf", ".gd_collision_table")


# Address-only references to user-supplied assets/globals. No original
# bytes are copied into the link fixture, source or distributable archive.
DATA_IMPORTS = {
    "gd10_init_zero": 0x54bdf0,
    "gd10_player_reset_point_zero": 0x54c360,
    "gd10_end_empty_rect": 0x54d078,
    "gd10_object_serial": 0x54c498,
    "gd10_practice_ui_black": 0x4a2860,
    "gd10_end_ui_zero": 0x54d654,
    "gd10_player_point_zero": 0x54c360,
    "gd10_player_rect_zero": 0x54c3a0,
    "gd10_chart_backOnTrack": 0x498190,
    "gd10_chart_stereoMadness": 0x498e48,
    "gd10_chart_polargeist": 0x49995c,
    "gd10_chart_dryOut": 0x49a36c,
    "gd10_chart_baseAfterBase": 0x49b370,
    "gd10_chart_cantLetGo": 0x49c47c,
    "gd10_chart_timeMachine": 0x49d5ac,
    "gd10_chart_jumper": 0x49ed6c,
    "gd10_chart_cycles": 0x4a0324,
    "gd10_chart_empty": 0x45be98,
}


def relocate_original_got(ref, source, rebuilt, target, out):
    """Resolve GOT relocs against the original layout, never copy text bytes."""
    patch=bytearray(source.data)
    gotsec=ref.names.index(".got")
    gotbase=ref.sections[gotsec][3]
    did_patch=False
    for rel in source.sections:
        if rel[1]!=9 or rel[7]>=len(source.names): continue  # SHT_REL
        name=source.names[rel[7]].removeprefix(".text.")
        if name not in rebuilt: continue
        text=source.sections[rel[7]]
        symtab=source.sections[rel[6]]
        for p in range(rel[4],rel[4]+rel[5],8):
            offset,info=struct.unpack_from("<II",patch,p)
            kind=info & 255
            if kind not in (25,26): continue  # R_ARM_BASE_PREL / R_ARM_GOT_BREL
            n=struct.unpack_from("<I",patch,symtab[4]+(info>>8)*16)[0]
            symbol=source.string(symtab[6],n)
            addend=struct.unpack_from("<i",patch,text[4]+offset)[0]
            if kind==25:
                if symbol!="_GLOBAL_OFFSET_TABLE_":raise ValueError("Unexpected GOT-base reference")
                value=gotbase+addend-((target[name][1]&~1)+offset)
            else:
                expected=target[symbol][1]
                ties=[]
                for ref_rel in ref.sections:
                    if ref_rel[1]!=9:continue
                    for q in range(ref_rel[4],ref_rel[4]+ref_rel[5],8):
                        slot,sinfo=struct.unpack_from("<II",ref.data,q)
                        if sinfo!=23 or not gotbase<=slot<gotbase+ref.sections[gotsec][5]:continue
                        stored=struct.unpack("<I",ref.span(slot,4,gotsec))[0]
                        if stored==expected: ties.append(slot)
                if len(ties)!=1:raise ValueError(f"Ambiguous original GOT slot for {symbol}")
                value=ties[0]-gotbase+addend
            struct.pack_into("<I",patch,text[4]+offset,value&0xffffffff)
            struct.pack_into("<I",patch,p+4,0) # R_ARM_NONE; relocated above
            did_patch=True
    if not did_patch:return None
    path=out/"gameplay-got.o"
    path.write_bytes(patch)
    return path

def place(ref, obj, out, assembler, linker):
    source = Elf(Path(obj).read_bytes())
    exports = {s[0]: s for s in ref.symbols(".dynsym") if s[0]}
    target = {name: s for name, s in exports.items() if s[3] == 2}
    vtables = {name: exports[name] for name in ("_ZTV9PlayLayer", "_ZTV12PlayerObject",
                                               "_ZTV13EndLevelLayer", "_ZTV15EndPortalObject",
                                               "_ZTV16CheckpointObject", "_ZTV10PauseLayer",
                                               "_ZTV10GameObject", "_ZTV10RingObject", "_ZTV12CCCircleWave")}
    target.update(vtables)
    # Stripped internal helper. The address is pinned to the verified APK.
    target["gd10_clock_seconds"]=("gd10_clock_seconds",0x1b1f6d,68,2,ref.names.index(".text"))
    target["gd10_color3"]=("gd10_color3",0x1b172d,0,2,ref.names.index(".text"))
    for label, va in (("gd10_point_add",0x1b1825),("gd10_collision_point_add",0x192971),("atan2",0x118a50),("memcpy",0x118144)):
        target[label]=(label,va,0,2,ref.names.index(".text"))
    # Stripped C++ runtime and translation-unit-local game helpers needed by
    # level loading. These labels are placement information, never code.
    for label,va in (
        ("_ZNSsC1Ev",0x417670),("gd10_object_random",0x1b6fc9),
        ("_ZNSaIcEC1Ev",0x3f1f20),("_ZNSaIcED1Ev",0x3f1f30),
        ("_ZNSsC1EPKcRKSaIcE",0x4181d0),("_ZNSsC1ERKSs",0x418e88),
        ("_ZNSsD1Ev",0x418550),("_ZNKSs5c_strEv",0x417750),
        ("gd10_level_color3",0x1bbb41),("gd10_object_string_equal",0x1b73dd),
        ("gd10_split_object_fields",0x1b71cd),("memset",0x1187ec),
        ("atoi",0x118af8),("gd10_object_color3",0x1b6fd5),
        ("gd10_split_scene_records",0x192af1),("gd10_scene_string_equal",0x192d01),
        ("gd10_level_point_add",0x1b704d),("gd10_object_replace_suffix",0x1b70ed),
        ("gd10_portal_float_color",0x222db5),("_ZNKSs4findEPKcj",0x417f28),("_ZNSsaSEPKc",0x419764),
    ):
        target[label]=(label,va,0,2,ref.names.index(".text"))
    for label, (va, length) in (INIT_PRIVATE | COMPLETION_PRIVATE).items():
        target[label]=(label,va,length,2,ref.names.index(".text"))
    for label,va in (("lrand48",0x118a74),("round",0x1186e4),("ceil",0x1181ec),
                     ("qsort",0x11881c),("gd10_death_color4",0x1b17a5),
                     ("arc4random",0x11875c),("roundf",0x118c30),("gd10_end_ui_point_add",0x2492a1)):
        target[label]=(label,va,0,2,ref.names.index(".text"))
    data_sections={".gd_object_pit":0x4a1490,
                   ".gd_object_pit_format":0x4a14a0,
                   ".gd_circle_radius":0x459804,
                   ".gd_circle_opacity":0x45980c,
                   ".gd_setup_table":0x4a166c,
                   ".gd_setup_bump":0x4a15dc,
                   ".gd_setup_ring":0x4a15f0,
                   ".gd_setup_portal01":0x4a1604,
                   ".gd_setup_portal02":0x4a161c,
                   ".gd_setup_portal03":0x4a1634,
                   ".gd_setup_portal04":0x4a164c,
                   ".gd_setup_editor":0x4a1664,
                   ".gd_setup_d_spikes":0x4a170c,
                   ".gd_setup_bump_frame":0x4a1718,
                   ".gd_setup_rod":0x4a1728,
                   ".gd_setup_rod_ball":0x4a1730,
                   ".gd_setup_spike":0x4a173c,
                   ".gd_setup_pit":0x4a1744,
                   ".gd_setup_front01":0x4a1748,
                   ".gd_setup_front02":0x4a1760,
                   ".gd_setup_front03":0x4a1778,
                   ".gd_setup_front04":0x4a1790,
                   ".gd_setup_portal_prefix":0x4a17a8,
                   ".gd_object_transform_spike":0x4a173c,
                   ".gd_object_transform_pit":0x4a1744,
                   ".gd_object_transform_bump":0x4a1718,
                   ".gd_object_transform_ring":0x4a1480,
                   ".gd_object_transform_suffix":0x4a14b4,
                   ".gd_object_transform_glowSuffix":0x4a14c0,
                   ".gd_object_transform_glow_table":0x4a14d0,
                   ".gd_checkpoint_marker":0x45ae90, ".gd_practice_ui_quit_sound":0x4a2820,
                   ".rodata":0x45ae1c,".gd_jump_stat":0x4a13c0,".gd_collision_table":0x45addc,
                   ".gd_level_separator":0x4a1814,".gd_level_ring_frame":0x4a1480,
                   ".gd_level_ball_format":0x4a1b60,
                   ".gd_level_ks1":0x4a1c64,".gd_level_ks2":0x4a1c6c,
                   ".gd_level_ks3":0x4a1c70,".gd_level_ks4":0x4a1c74,
                   ".gd_level_ks5":0x4a1c78,".gd_level_ks6":0x4a1c7c,
                   ".gd_level_ka1":0x4a1c80,
                   ".gd_level_bg_tint":0x4a17c8,".gd_level_ground_tint":0x4a17e0,
                   ".gd_level_key1":0x4a17b0,".gd_level_key2":0x4a17b4,
                   ".gd_level_key3":0x4a17b8,".gd_level_key4":0x4a17bc,
                   ".gd_level_key5":0x4a17c0,".gd_level_key6":0x4a17c4,
                   ".gd_level_key7":0x4a17f8,".gd_level_key8":0x4a17fc,
                   ".gd_level_key9":0x4a1800,".gd_level_key10":0x4a1804,
                   ".gd_scene_space":0x45ad18,".gd_scene_empty":0x45ab60,
                   ".gd_scene_separator":0x45ad1c,".gd_scene_rodPrefix":0x45ad20,
                   ".gd_scene_portalPrefix":0x45ad28,".gd_scene_front1":0x45ad34,
                   ".gd_scene_back1":0x45ad4c,".gd_scene_front2":0x45ad64,
                   ".gd_scene_back2":0x45ad7c,".gd_scene_front3":0x45ad94,
                   ".gd_scene_back3":0x45adac,".gd_scene_back4":0x45adc4,
                   ".gd_scene_noMusic":0x45b038,
                   ".gd_reset_attempt_stat":0x45aea8, ".gd_reset_attempt_format":0x45aeac,
                   ".gd_reset_practice_track":0x45aeb8, ".gd_death_explode_sound":0x45ae38,
                   ".gd_death_explode_particle":0x4a13c4, ".gd_visual_gravity_overlay":0x45ae24,
                   ".gd_enter_effect_table":0x45adfc,
                   ".gd_level_archive_kCEK":0x4a8cc0,
                   ".gd_level_archive_k1":0x4a8c64,
                   ".gd_level_archive_k2":0x4a8c68,
                   ".gd_level_archive_k3":0x4a8c6c,
                   ".gd_level_archive_k4":0x4a8c70,
                   ".gd_level_archive_k5":0x4a8c74,
                   ".gd_level_archive_k6":0x4a8c78,
                   ".gd_level_archive_k7":0x4a8c7c,
                   ".gd_level_archive_k8":0x4a8c80,
                   ".gd_level_archive_k9":0x4a8c84,
                   ".gd_level_archive_k10":0x4a8c88,
                   ".gd_level_archive_k11":0x4a8c8c,
                   ".gd_level_archive_k12":0x4a8c90,
                   ".gd_level_archive_k13":0x4a8c94,
                   ".gd_level_archive_k14":0x4a8c98,
                   ".gd_level_archive_k15":0x4a8c9c,
                   ".gd_level_archive_k18":0x4a8ca0,
                   ".gd_level_archive_k19":0x4a8ca4,
                   ".gd_level_archive_k20":0x4a8ca8,
                   ".gd_level_archive_k22":0x4a8cac,
                   ".gd_level_archive_k23":0x4a8cb0,
                   ".gd_level_archive_k21":0x4a8cb4,
                   ".gd_level_archive_k16":0x4a8cb8,
                   ".gd_level_archive_k17":0x4a8cbc,
                   ".gd_finish_win":0x45ac64, ".gd_finish_test":0x45ac70,
                   ".gd_finish_show_end":0x45acfc, ".gd_finish_firework":0x45acec, ".gd_finish_practice_frame":0x45ac8c,
                   ".gd_finish_normal_frame":0x45aca8, ".gd_finish_particles":0x45acc4,
                   ".gd_end_portal_frame":0x4a9208, ".gd_end_portal_particle":0x4a9224,
                   ".gd_end_gradient_frame":0x4a923c, ".gd_end_square_frame":0x4a924c,
                   ".gd_end_trigger_log":0x4a9260, ".gd_end_completion_sound":0x45acdc,
                   ".gd_end_ui_text_table":0x4abd34,
                   ".gd_end_ui_awesome":0x4abcf8, ".gd_end_ui_good":0x4abd04,
                   ".gd_end_ui_well":0x4abd10, ".gd_end_ui_impressive":0x4abd1c,
                   ".gd_end_ui_amazing":0x4abd28, ".gd_end_ui_blank_title":0x4abbf0,
                   ".gd_end_ui_practice_complete":0x4abbf4, ".gd_end_ui_level_complete":0x4abc10,
                   ".gd_end_ui_attempts_format":0x4abc2c, ".gd_end_ui_gold_font":0x4abc3c,
                   ".gd_end_ui_jumps_format":0x4abc4c, ".gd_end_ui_short_time":0x4abc58,
                   ".gd_end_ui_long_time":0x4abc64, ".gd_end_ui_time_format":0x4abc74,
                   ".gd_end_ui_big_font":0x4abc80, ".gd_end_ui_practice_message":0x4abc8c,
                   ".gd_end_ui_replay_button":0x4abccc, ".gd_end_ui_menu_button":0x4abce4,
                   ".gd_stats_normal_table":0x45bac4, ".gd_stats_practice_table":0x45bae4,
                   ".gd_stats_practiceImproved":0x4a8c08, ".gd_stats_normalImproved":0x4a8c28,
                   ".gd_stats_integerFormat":0x4ab800, ".gd_stats_customLevelFormat":0x4ab88c,
                   ".gd_stats_normalLevelFormat":0x4ab894, ".gd_stats_statCustomCompleted":0x4ab7d8,
                   ".gd_stats_statNormalCompleted":0x4ab7d0, ".gd_stats_statsKey":0x4ab89c,
                   ".gd_stats_completedKey":0x4ab8a8, ".gd_stats_custom01":0x4ab804,
                   ".gd_stats_custom02":0x4ab81c, ".gd_stats_jump01":0x4ab834,
                   ".gd_stats_jump02":0x4ab848, ".gd_stats_attempt01":0x4ab85c,
                   ".gd_stats_attempt02":0x4ab874,
                   ".gd_stats_level01Normal":0x45b974,
                   ".gd_stats_level02Normal":0x45b98c,
                   ".gd_stats_level03Normal":0x45b9a4,
                   ".gd_stats_level04Normal":0x45b9bc,
                   ".gd_stats_level05Normal":0x45b9d4,
                   ".gd_stats_level06Normal":0x45b9ec,
                   ".gd_stats_level07Normal":0x45ba04,
                   ".gd_stats_level01Practice":0x45ba1c,
                   ".gd_stats_level02Practice":0x45ba34,
                   ".gd_stats_level03Practice":0x45ba4c,
                   ".gd_stats_level04Practice":0x45ba64,
                   ".gd_stats_level05Practice":0x45ba7c,
                   ".gd_stats_level06Practice":0x45ba94,
                   ".gd_stats_level07Practice":0x45baac,

                   ".gd_player_primary_format":0x4a1338, ".gd_player_secondary_format":0x4a134c,
                   ".gd_player_ship_frame":0x4a1364, ".gd_player_drag_effect":0x4a1374,
                   ".gd_player_ship_drag_effect":0x4a1388, ".gd_player_land_effect":0x4a13a0,
                   ".gd_player_streak":0x4a13b4, ".gd_player_streak_white":0x4a140c,
                   ".gd_init_sheet":0x45abb0, ".gd_init_glitter_file":0x45abc4,
                   ".gd_init_bg":0x45abd8, ".gd_init_ground_file":0x45abec,
                   ".gd_init_mask":0x45ac04, ".gd_init_line":0x45ac1c,
                   ".gd_init_shadow":0x45ac30, ".gd_init_attempt":0x45ac4c,
                   ".gd_init_font":0x45ac58, ".gd_init_background_params":0x45af2c,
                   ".gd_init_ground_params":0x45af3c, ".gd_init_black":0x45af20,
                   ".gd_init_filename_table":0x497c8c, ".gd_init_chart_table":0x4a0e08,
                   ".gd_init_audio_backOnTrack":0x497bf4, ".gd_init_audio_baseAfterBase":0x497c04,
                   ".gd_init_audio_cantLetGo":0x497c18, ".gd_init_audio_cycles":0x497c28,
                   ".gd_init_audio_dryOut":0x497c34, ".gd_init_audio_polargeist":0x497c40,
                   ".gd_init_audio_stereoMadness":0x497c50, ".gd_init_audio_xStep":0x497c64,
                   ".gd_init_audio_jumper":0x497c70, ".gd_init_audio_timeMachine":0x497c7c}
    rebuilt = {s[0]: s for s in source.symbols(".symtab") if s[3] == 2 and s[0] and not s[0].startswith(".LTHUNK")}
    # Rebuilt entries always use the original addresses. In particular, the
    # full initializer may not overflow into the adjacent startGame body.
    for name,sym in rebuilt.items():
        if name in target and target[name][2]>0 and sym[2]>target[name][2]:
            raise ValueError(f"Compiled span exceeds pinned symbol: {name} ({sym[2]} > {target[name][2]})")
    references = defaultdict(list)
    data_refs = {}
    for name, value, size, kind, section in source.symbols(".symtab", undefined=True):
        if section or not name or name=="_GLOBAL_OFFSET_TABLE_": continue
        if name in vtables:
            data_refs[name] = vtables[name][1]
            continue
        if name in DATA_IMPORTS:
            data_refs[name] = DATA_IMPORTS[name]
            continue
        if not VALID.fullmatch(name) or name not in target:
            raise ValueError(f"Unknown original function target: {name}")
        references[target[name][1]].append(name)

    asm = [".syntax unified"]
    placements = []
    for i,(val,names) in enumerate(sorted(references.items())):
        sect=f".ref{i}"
        asm.extend((f'.section {sect},"ax",%nobits', ".thumb" if val & 1 else ".arm"))
        for name in names:
            asm.extend((f".global {name}", f".type {name},%function"))
            if val&1: asm.append(".thumb_func")
            asm.append(f"{name}:")
        asm.append(".space 2" if val&1 else ".space 4")
        placements.append((val&~1,sect))
    for i,(name,addr) in enumerate(sorted(data_refs.items())):
        sect=f".data_ref{i}"
        asm.extend((f'.section {sect},"a",%nobits', f".global {name}", f".hidden {name}",
                    f".type {name},%object", f"{name}:", ".space 1"))
        placements.append((addr,sect))
    for name,sym in rebuilt.items():
        if not VALID.fullmatch(name) or name not in target:
            raise ValueError(f"No original function for {name}")
        sec=source.names[sym[4]]
        if sec != ".text."+name or sym[1]&~1:
            raise ValueError(f"Expected one function per section, at section start: {name}")
        placements.append((target[name][1]&~1,sec))
    for data,addr in data_sections.items():
        if data in source.names: placements.append((addr,data))
    if len({address for address,_ in placements})!=len(placements):
        raise ValueError("Two section placements alias, check original symbol addresses")
    ldscript=["SECTIONS {"]
    for addr,sect in sorted(placements):
        ldscript.append(f"  {sect} 0x{addr:x} : {{ *({sect}) }}")
    ldscript.extend(("  /DISCARD/ : { *(.ARM.exidx*) *(.ARM.extab*) *(.note*) *(.comment) }","}"))
    asm_path=out/"dependencies.s"; asm_obj=out/"dependencies.o"
    script_path=out/"gameplay.ld"; output=out/"gameplay.elf"
    asm_path.write_text("\n".join(asm)+"\n")
    script_path.write_text("\n".join(ldscript)+"\n")
    subprocess.run([assembler,"-march=armv5te","-mfloat-abi=soft","-meabi=5","-o",asm_obj,asm_path],check=True)
    obj=relocate_original_got(ref,source,rebuilt,target,out) or obj
    subprocess.run([linker,"--use-blx","-T",script_path,"-o",output,obj,asm_obj],check=True)
    elf=Elf(output.read_bytes())
    for data,addr in data_sections.items():
        if data not in source.names: continue
        length=source.sections[source.names.index(data)][5]
        actual=elf.span(addr,length,elf.names.index(data))
        original=ref.span(addr,length,ref.names.index(".rodata"))
        if data==".gd_collision_table":
            if length!=32:raise ValueError("Expected eight collision dispatch entries")
            (out/"collision-table-verdict.txt").write_text(
                ("exact" if actual==original else "translated")+"\n")
        elif data in (".gd_enter_effect_table", ".gd_stats_normal_table",
                      ".gd_stats_practice_table", ".gd_end_ui_text_table"):
            count=6 if data==".gd_end_ui_text_table" else 8
            if length != count*4 or actual != original:
                raise ValueError(f"Original {count}-entry dispatch table differs: {data}")
        elif actual!=original:raise ValueError("Data differs from the APK: "+data)
    linked={s[0]:s for s in elf.symbols(".symtab") if s[0] in rebuilt}
    for name,sym in linked.items():
        if sym[1]!=target[name][1]:
            raise ValueError(f"Linker moved function away from its original address: {name}")
    if set(linked)!=set(rebuilt):
        raise ValueError("Linker dropped a rebuilt function")
    return {name:(elf,sym) for name,sym in linked.items()}
