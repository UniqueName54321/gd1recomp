"""Original-vs-rebuilt ARM constructor, destructor and ownership cases.

Cocos constructors, releases, deallocation, and the singleton are test doubles.
The compiled ownership code, constructor prologues, and ABI thunks execute.
"""
import argparse
from pathlib import Path
from struct import pack

from unicorn.arm_const import UC_ARM_REG_LR, UC_ARM_REG_PC, UC_ARM_REG_SP
from check_frames import Trial, ARG0, PAGE, REGS, STACK, STOP
from elf32 import Elf, apk_lib

PL = "_ZN9PlayLayer"
PO = "_ZN12PlayerObject"
LAYER = 0x52f118
PLAYER = 0x530428
SET_LAYER = PAGE + 0x4010
GM = PAGE + 0x4200
VTABLE = PAGE + 0x4300
PLAY_PTRS = (0x1e4, 0x188, 0x1f0, 0x18c, 0x190, 0x19c, 0x198, 0x194, 0x150, 0x1a0, 0x148)
SYMBOLS = [PL+s+"Ev" for s in ("C1","D1","D2","D0")] + [
    PO+s+"Ev" for s in ("C1","D1","D0")
] + ["_ZThn296_N9PlayLayer"+s+"Ev" for s in ("D1","D0")]


class Owners(Trial):
    def __init__(self, reference, fixture, populated):
        super().__init__(reference)
        self.events = []
        self.populated = populated
        if fixture is not None:
            entries = {s[0]:s for s in fixture.symbols(".symtab") if s[0] in SYMBOLS}
            assert set(entries) == set(SYMBOLS), "incomplete owner fixture"
            for n,s in entries.items():
                assert s[1] == self.ref[n][1] and s[2] == self.ref[n][2], n
                self.uc.mem_write(s[1] & ~1, fixture.body(s))
        self.calls.update({self.ref[n][1] & ~1:t for n,t in {
            "_ZN7cocos2d7CCLayerC2Ev":"layer_ctor",
            "_ZN7cocos2d7CCLayerD2Ev":"layer_dtor",
            "_ZN10GameObjectC2Ev":"game_object_ctor",
            "_ZN10GameObjectD2Ev":"game_object_dtor",
            "_ZN7cocos2d7CCPointC1Ev":"point_ctor",
            "_ZN7cocos2d7CCPointD1Ev":"point_dtor",
            "_ZN7cocos2d8CCObject7releaseEv":"release",
            "_ZN11GameManager11sharedStateEv":"manager",
            "_ZdlPv":"delete",
        }.items()})
        self.w(GM, VTABLE)
        self.w(VTABLE+0x13c, SET_LAYER|1)
        self.calls[SET_LAYER] = "clear_current_layer"
        self.uc.mem_write(SET_LAYER,b"\x70\x47")
        for offset in populated:
            self.w(ARG0+offset, self.fake(offset))

    @staticmethod
    def fake(offset):
        return PAGE + 0x6000 + offset

    def call(self, uc, pc, size, data):
        tag = self.calls.get(pc)
        if tag not in ("point_ctor","point_dtor","layer_ctor","layer_dtor",
                       "game_object_ctor","game_object_dtor","release","manager",
                       "clear_current_layer","delete"):
            return super().call(uc,pc,size,data)
        this,arg,_,_ = (uc.reg_read(reg) for reg in REGS)
        if tag == "manager":
            self.events.append((tag,))
            this = GM
        elif tag == "clear_current_layer":
            assert this == GM and arg == 0
            self.events.append((tag, arg))
        elif tag == "release":
            offset=this-PAGE-0x6000
            assert offset in self.populated, offset
            self.events.append((tag,offset))
        else:
            if tag not in ("point_ctor","point_dtor"):
                assert this == ARG0
            self.events.append((tag,this-ARG0))
            if tag == "point_ctor":
                self.uc.mem_write(this+24, pack("<ff",0.0,0.0))
        uc.reg_write(REGS[0],this)
        uc.reg_write(UC_ARM_REG_PC,uc.reg_read(UC_ARM_REG_LR))

    def run(self, name, bias):
        self.uc.reg_write(UC_ARM_REG_SP, STACK)
        self.uc.reg_write(UC_ARM_REG_LR, STOP|1)
        self.uc.reg_write(REGS[0], ARG0+bias)
        self.uc.emu_start(self.ref[name][1], STOP,count=3000)
        assert self.uc.reg_read(UC_ARM_REG_PC) == STOP
        vptrs=tuple(self.word(ARG0+o) for o in (0,0x128,0x12c,0x130))
        held=tuple(self.word(ARG0+offset) for offset in self.populated)
        return self.events,vptrs,held


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("apk",type=Path)
    ap.add_argument("fixture",type=Path)
    a=ap.parse_args()
    ref=Elf(apk_lib(a.apk))
    fixture=Elf(a.fixture.read_bytes())
    cases=[
        (PL+"C1Ev",0,()), (PO+"C1Ev",0,()),
        (PL+"D1Ev",0,PLAY_PTRS), (PL+"D2Ev",0,()), (PL+"D0Ev",0,PLAY_PTRS),
        ("_ZThn296_N9PlayLayerD1Ev",0x128,PLAY_PTRS[::2]),
        ("_ZThn296_N9PlayLayerD0Ev",0x128,()),
        (PO+"D1Ev",0,()), (PO+"D0Ev",0,()),
    ]
    for name,bias,held in cases:
        original=Owners(ref,None,held).run(name,bias)
        candidate=Owners(ref,fixture,held).run(name,bias)
        assert original==candidate,(name,original,candidate)
        calls,vptrs,fields=candidate
        assert fields == tuple(Owners.fake(o) for o in held), name
        play=name.startswith(PL) or name.startswith("_ZTh")
        if play:
            assert vptrs == (LAYER,LAYER+0x1a4,LAYER+0x1d4,LAYER+0x1e0), name
            points=(0x1f4,0x228)
        else:
            assert vptrs == (PLAYER,PLAYER+0x2f0,PLAYER+0x308,0), name
            points=(0x390,0x3d0,0x3f0,0x418)
        if name.endswith("C1Ev"):
            expected=[("layer_ctor" if play else "game_object_ctor",0)]
            expected += [("point_ctor",s) for s in points]
        else:
            expected=[("release",s) for s in PLAY_PTRS if s in held] if play else []
            if play:
                expected += [("manager",),("clear_current_layer",0)]
            expected += [("point_dtor",s) for s in reversed(points)]
            expected += [("layer_dtor" if play else "game_object_dtor",0)]
            if name.endswith("D0Ev"):
                expected += [("delete",0)]
        assert calls==expected,(name,calls,expected)
    print(f"PASS {len(cases)} ARM constructor/destructor ownership differential cases")


if __name__=="__main__":
    main()
