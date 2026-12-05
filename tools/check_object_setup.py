"""Differential ARM cases for numeric-key and frame-name object setup."""
import argparse
from pathlib import Path
from struct import pack, unpack

from check_frames import Trial as FrameTrial, PAGE, SAVE, STACK, STOP, MASK, REGS
from elf32 import Elf, apk_lib
from unicorn.arm_const import UC_ARM_REG_LR, UC_ARM_REG_PC, UC_ARM_REG_SP

KEY = "_ZN10GameObject11customSetupEv"
FRAME = "_ZN10GameObject18setupTypeFromFrameEPKc"
OBJ, MANAGER, PARTICLE = PAGE + 0x5000, PAGE + 0x6000, PAGE + 0x7000
MVT, PVT, GET_EDIT, GROUP = PAGE + 0x8000, PAGE + 0x9000, PAGE + 0xa000, PAGE + 0xb000


class Trial(FrameTrial):
    def __init__(self, original, fixture=None):
        super().__init__(original)
        self.entry = {name: self.ref[name][1] for name in (KEY, FRAME)}
        if fixture is not None:
            seen = set()
            for sym in fixture.symbols(".symtab"):
                name = sym[0]
                if name in self.entry:
                    assert (sym[1], sym[2]) == self.ref[name][1:3]
                    self.uc.mem_write(sym[1] & ~1, fixture.body(sym))
                    seen.add(name)
            assert seen == self.entry.keys()
            for n, h in zip(fixture.names, fixture.sections):
                if n.startswith(".gd_setup_") or n == ".gd_level_ring_frame":
                    self.uc.mem_write(h[3], fixture.data[h[4]:h[4] + h[5]])
            assert ".gd_setup_table" in fixture.names
        self.calls.update({
            0x1a5850: "manager", GET_EDIT: "edit", GROUP: "group",
            0x1b9618: "particle", 0x291188: "point",
            0x291250: "assign_point", 0x1198c4: "drop_point",
            0x418e88: "copy_string", 0x1b73dc: "equal_strings",
        })
        self.w(MANAGER, MVT)
        self.w(MVT + 0x198, GET_EDIT | 1)
        self.w(PARTICLE, PVT)
        self.w(PVT + 0x278, GROUP | 1)

    def call(self, uc, pc, size, context):
        tag = self.calls.get(pc)
        a, b, c, _ = (uc.reg_read(r) for r in REGS)
        ret = a
        if tag == "manager":
            ret = MANAGER
        elif tag == "edit":
            assert a == MANAGER
            self.events.append(("edit", self.edit))
            ret = self.edit
        elif tag == "particle":
            assert a == OBJ
            self.events.append(("particle", self.string(b), c))
            self.w(OBJ + 0x280, PARTICLE)
            ret = PARTICLE
        elif tag == "group":
            assert a == PARTICLE
            self.events.append(("group", b))
        elif tag == "point":
            uc.mem_write(a, bytes(24) + pack("<II", b, c))
        elif tag == "assign_point":
            uc.mem_write(a + 24, bytes(uc.mem_read(b + 24, 8)))
        elif tag == "drop_point":
            pass
        elif tag == "copy_string":
            self.w(a, self.word(b))
        elif tag == "equal_strings":
            ret = self.value(a) == self.value(b)
        else:
            return super().call(uc, pc, size, context)
        uc.reg_write(REGS[0], ret & MASK)
        uc.reg_write(UC_ARM_REG_PC, uc.reg_read(UC_ARM_REG_LR))

    def run_setup(self, routine, key, frame, edit):
        self.next, self.events, self.edit = SAVE, [], edit
        self.uc.mem_write(OBJ, bytes(0x314))
        self.w(OBJ + 0x308, key)
        self.set_string(OBJ + 0x2dc, frame)
        arg = self.word(OBJ + 0x2dc)
        self.uc.mem_write(OBJ + 0x274, pack("<ff", 27., 29.))
        self.uc.mem_write(OBJ + 0x2a4, pack("<ff", .75, .875))
        self.w(OBJ + 0x310, 90)
        for reg, val in [(REGS[0], OBJ), (REGS[1], arg), (UC_ARM_REG_SP, STACK),
                         (UC_ARM_REG_LR, STOP | 1)]:
            self.uc.reg_write(reg, val)
        self.uc.emu_start(self.entry[routine], 0, count=10000)
        assert self.uc.reg_read(UC_ARM_REG_PC) & ~1 == STOP, (routine, key, frame, edit, hex(self.uc.reg_read(UC_ARM_REG_PC)))
        return bytes(self.uc.mem_read(OBJ, 0x314)), self.events


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("apk", type=Path)
    p.add_argument("fixture", type=Path)
    args = p.parse_args()
    apk = Elf(apk_lib(args.apk))
    original, rebuilt = Trial(apk), Trial(apk, Elf(args.fixture.read_bytes()))

    keys = {
        **dict.fromkeys((5, 15, 16, 17, 18, 19, 20, 21, 38, 41, 44), 7),
        8: 2, 9: 2, 10: 4, 11: 3, 12: 6, 13: 5, 35: 9, 36: 10, 37: 8, 39: 2,
    }
    frames = {
        "d_spikes_01_001.png": 7, "spike_d_spikes.png": 7,
        "bump_01_001.png": 9, "bump_01_001.png.bak": 0,
        "ring_01_001.png": 10, "ring_01_001.png.bak": 0,
        "rod_01_001.png": 7, "rod_ball_001.png": 8, "rod_0_rod_ball.png": 7,
        "spike_01_001.png": 2, "sandpit.png": 2, "portal_spike.png": 2,
        "portal_01_front_001.png": 4, "portal_02_front_001.png": 3,
        "portal_03_front_001.png": 6, "portal_04_front_001.png": 5,
        "portal_04_front_001.png.bak": 7, "portal_03_back_001.png": 7,
        "x_edit_e_01.png": 7, "x_edit_x_01.png": 0, "": 0,
    }
    scenarios = [(KEY, k, f, t) for k, f, t in (
        [(k, "unused.png", keys.get(k, 0)) for k in range(4, 46)]
        + [(-1, "unused.png", 0), (100, "x_edit_e_01.png", 7),
           (8, "x_edit_e_01.png", 2), (13, "x_edit_e_01.png", 5)]
    )] + [(FRAME, 8, f, t) for f, t in frames.items()]
    for routine, key, frame, obj_type in scenarios:
        for edit in (False, True):
            label = (routine, key, frame, edit)
            state, events = actual = rebuilt.run_setup(*label)
            assert actual == original.run_setup(*label), label
            assert unpack("<I", state[0x2b0:0x2b4])[0] == obj_type, label
            assert bool(state[0x2e2]) == (routine == KEY and obj_type in (7, 8)), label
            assert state[0x274:0x27c] == pack("<ff", *((30., 30.)
                if routine == KEY and (key == 8 or obj_type == 10) else (27., 29.))), label
            suffix = {4: "portalEffect01", 3: "portalEffect02", 6: "portalEffect03",
                      5: "portalEffect04", 9: "bumpEffect", 10: "ringEffect"}.get(obj_type)
            expected = [("edit", edit)] if suffix else []
            if suffix and not edit:
                expected += [("particle", suffix + ".plist", 0 if obj_type == 9 else 3),
                             ("group", 2)]
            assert events == expected, (label, events)
    print(f"{len(scenarios) * 2} ARM object-setup differential cases passed")


if __name__ == "__main__":
    main()
