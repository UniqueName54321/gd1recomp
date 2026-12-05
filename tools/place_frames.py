"""Place the generated frame and tokenizer code, with original-address ABI stubs."""
from pathlib import Path
import re
import subprocess
from elf32 import Elf

MAP_RE = re.compile(r"\bX\((\d+), (0x[0-9a-f]+), \"([^\"]+)\"\)")
FRAME_ABI = Path(__file__).resolve().parents[1] / "src/frames_abi.h"
KEY = "_ZN10GameObject10keyToFrameEPKc"
FRAME = "_ZN10GameObject10frameToKeyEPKc"
SCENE_TOKENIZER = "gd10_split_scene_records"
OBJECT_TOKENIZER = "gd10_split_object_fields"
SCENE_EQUALITY = "gd10_scene_string_equal"
OBJECT_EQUALITY = "gd10_object_string_equal"
STRIPPED = {
    "atoi": (0x118af8, 0),
    OBJECT_EQUALITY: (0x1b73dd, 36),
    SCENE_EQUALITY: (0x192d01, 36),
    "_ZNKSs7compareERKSs": (0x417d7c, 0),
    SCENE_TOKENIZER: (0x192af1, 344),
    OBJECT_TOKENIZER: (0x1b71cd, 344),
    "_ZNSaIcEC1Ev": (0x3f1f20, 0),
    "_ZNSaIcED1Ev": (0x3f1f30, 0),
    "_ZNSsC1Ev": (0x417670, 0),
    "_ZNKSs6lengthEv": (0x4176cc, 0),
    "_ZNKSs5emptyEv": (0x4176ec, 0),
    "_ZNKSs5c_strEv": (0x417750, 0),
    "_ZNKSs4findEPKcj": (0x417f28, 0),
    "_ZNSsC1EPKcRKSaIcE": (0x4181d0, 0),
    "_ZNKSs6substrEjj": (0x4184b8, 0),
    "_ZNSsD1Ev": (0x418550, 0),
    "_ZNSsaSERKSs": (0x418ff0, 0),
    "_ZNSsaSEPKc": (0x419764, 0),
}


def place_frames(ref, obj, out, assembler, linker):
    """Return exact-verifier candidates; stripped internals have a separate roster."""
    obj = Path(obj)
    out = Path(out)
    src = Elf(obj.read_bytes())
    imports = {s[0]:s for s in ref.symbols(".dynsym") if s[0] and s[3] == 2}
    for name,(value,size) in STRIPPED.items():
        imports[name] = (name,value,size,2,ref.names.index(".text"))
    pool = {".gd_frame_"+n:int(v,16) for n,v,_ in MAP_RE.findall(FRAME_ABI.read_text())}
    pool.update({".gd_frame_format":0x4a1808,
                 ".rodata":0x4a1ab0, # compiler-emitted 44-entry dispatch jump table
                 ".gd_scene_token_empty":0x45ab60,
                 ".gd_object_token_empty":0x4a1430})
    sections = {s[0]:s for s in src.symbols(".symtab") if s[0] and s[3] == 2}
    private = (SCENE_TOKENIZER, OBJECT_TOKENIZER, SCENE_EQUALITY, OBJECT_EQUALITY)
    allowed = {KEY, FRAME, *private}
    if sections.keys() != allowed:
        raise ValueError(f"Frame fixture roster differs: {sorted(sections.keys() ^ allowed)}")
    asm = [".syntax unified"]
    placements = {}
    for name,_,_,_,sec in src.symbols(".symtab",undefined=True):
        if sec or not name:
            continue
        if name not in imports:
            raise ValueError(f"Unknown frame import {name}")
        value = imports[name][1]
        address = value&~1
        new = address not in placements
        section = placements.setdefault(address,f".stub_{address:x}")
        asm.extend([f'.section {section},"ax",%nobits',".thumb" if value&1 else ".arm",
                    f".global {name}",f".type {name},%function"])
        if value&1:
            asm.append(".thumb_func")
        asm.append(f"{name}:")
        if new:
            asm.append(".space 2" if value&1 else ".space 4")
    for name in sections:
        _,value,size,_,sec = sections[name]
        if not value&1 or value&~1 or src.names[sec] != ".text."+name:
            raise ValueError(f"Unexpected compiler layout for {name}")
        address = imports[name][1]&~1
        if size > imports[name][2]:
            raise ValueError(f"Compiled span exceeds pinned frame reference: {name}")
        if address in placements:
            raise ValueError(f"Frame section collision at 0x{address:x}")
        placements[address] = src.names[sec]
    for name,address in pool.items():
        if name in src.names:
            if address in placements:
                raise ValueError(f"Frame data collision at 0x{address:x}")
            placements[address] = name
    ld = ["SECTIONS {"]
    for addr,sec in sorted(placements.items()):
        ld.append(f"  {sec} 0x{addr:x} : {{ *({sec}) }}")
    ld += ["  /DISCARD/ : { *(.ARM.exidx*) *(.ARM.extab*) *(.note*) *(.comment) }","}"]
    stubs = out/"frames-stubs.s"
    deps = out/"frames-stubs.o"
    script = out/"frames.ld"
    built = out/"frames.elf"
    stubs.write_text("\n".join(asm)+"\n")
    script.write_text("\n".join(ld)+"\n")
    subprocess.run([assembler,"-march=armv5te","-mfloat-abi=soft","-meabi=5",
                    "-o",str(deps),str(stubs)],check=True)
    subprocess.run([linker,"--use-blx","-T",str(script),"-o",str(built),str(obj),str(deps)],check=True)
    ef = Elf(built.read_bytes())
    for name,addr in pool.items():
        if name not in src.names:
            continue
        length = src.sections[src.names.index(name)][5]
        if name == ".rodata" and length != 176:
            raise ValueError("Expected 44 original key-to-frame table entries")
        found = ef.span(addr,length,ef.names.index(name))
        expect = ref.span(addr,length,ref.names.index(".rodata"))
        if found!=expect:
            raise ValueError(f"Frame data differs at 0x{addr:x}: {name}")
    symbols = {s[0]:s for s in ef.symbols(".symtab") if s[0] in sections}
    results = {}
    for name in private:
        if name not in symbols:
            continue
        fn = symbols[name]
        orig=imports[name]
        exact=ef.body(fn)==ref.body(orig)
        results[name] = (orig[1]&~1, orig[2], fn[2],exact)
    report=out/"private-matches.tsv"
    report.write_text("label\toriginal_va\toriginal_size\tcompiled_size\texact\n"+"".join(
        f"{name}\t0x{addr:08x}\t{old}\t{new}\t{str(ok).lower()}\n"
        for name,(addr,old,new,ok) in results.items()))
    if invalid := [name for name,(_,_,_,exact) in results.items() if not exact]:
        raise ValueError(f"Stripped frame functions do not match: {invalid}")
    return {name:(ef,symbols[name]) for name in (KEY,FRAME) if name in symbols}
