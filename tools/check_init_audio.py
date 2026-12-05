"""Compare ARM track lookups with the original, without shipping chart data."""
import argparse
from pathlib import Path

from check_frames import Trial, ARG0, MASK, REGS, SAVE, STACK, STOP
from elf32 import Elf, apk_lib
from unicorn.arm_const import UC_ARM_REG_LR, UC_ARM_REG_PC, UC_ARM_REG_SP

FILE = "_ZN10LevelTools16getAudioFileNameEi"
EFFECTS = "_ZN10LevelTools14getAudioStringEi"
FILENAMES = (
    "StereoMadness", "BackOnTrack", "Polargeist", "DryOut", "BaseAfterBase",
    "CantLetGo", "Jumper", "TimeMachine", "Cycles", "xStep",
)
EMPTY = 0x45be98
CHARTS = (
    0x498e48, 0x498190, 0x49995c, 0x49a36c, 0x49b370,
    0x49c47c, 0x4a0324, EMPTY, 0x49ed6c, 0x49d5ac,
)
ALLOC = "_ZNSaIcEC1Ev"
DESTROY = "_ZNSaIcED1Ev"
STRING = "_ZNSsC1EPKcRKSaIcE"


class AudioTrial(Trial):
    def __init__(self, reference, fixture):
        super().__init__(reference)
        if fixture is not None:
            seen = set()
            for s in fixture.symbols(".symtab"):
                name, va, size, *_ = s
                if name in (FILE, EFFECTS):
                    assert self.ref[name][1] == va and size > 0
                    self.uc.mem_write(va & ~1, fixture.body(s))
                    seen.add(name)
            assert seen == {FILE, EFFECTS}
            for n, h in zip(fixture.names, fixture.sections):
                if n.startswith(".gd_init_") and h[1] != 8 and h[5]:
                    self.uc.mem_write(h[3], fixture.data[h[4]:h[4]+h[5]])

    def call(self, uc, pc, size, data):
        tag = self.calls.get(pc)
        if tag in (ALLOC, STRING, DESTROY):
            a,b,c,_ = (uc.reg_read(r) for r in REGS)
            if tag == ALLOC:
                assert self.live_allocator is None
                self.live_allocator = a
            elif tag == STRING:
                assert c == self.live_allocator and a == ARG0
            elif tag == DESTROY:
                assert a == self.live_allocator
                self.live_allocator = None
            self.events.append(tag)
        super().call(uc, pc, size, data)

    def run(self, symbol, track):
        self.live_allocator = None
        self.events = []
        self.next = SAVE
        self.w(ARG0, 0)
        self.uc.reg_write(UC_ARM_REG_SP, STACK)
        self.uc.reg_write(UC_ARM_REG_LR, STOP | 1)
        if symbol == FILE:
            self.uc.reg_write(REGS[0], track & MASK)
        else:
            self.uc.reg_write(REGS[0], ARG0)
            self.uc.reg_write(REGS[1], track & MASK)
        self.uc.emu_start(self.ref[symbol][1], STOP, count=2000)
        assert self.uc.reg_read(UC_ARM_REG_PC) == STOP
        if symbol == FILE:
            assert not self.events
            return self.string(self.uc.reg_read(REGS[0]))
        assert self.events == [ALLOC, STRING, DESTROY] and self.live_allocator is None
        assert self.uc.reg_read(REGS[0]) == ARG0
        # Only inspect identity and the first byte, not the original chart contents.
        ptr = self.word(ARG0)
        return ptr, bool(self.uc.mem_read(ptr,1)[0])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("apk")
    p.add_argument("fixture", type=Path)
    args = p.parse_args()
    ref = Elf(apk_lib(args.apk))
    built = Elf(args.fixture.read_bytes())
    original, candidate = AudioTrial(ref, None), AudioTrial(ref, built)
    variants = [*range(10), -1, 10, -(2**31), 2**31-1]
    for track in variants:
        valid = 0 <= track < len(FILENAMES)
        file = FILENAMES[track if valid else 1] + ".mp3"
        chart = CHARTS[track] if valid else EMPTY
        assert original.run(FILE, track) == candidate.run(FILE, track) == file, track
        assert original.run(EFFECTS, track) == candidate.run(EFFECTS, track) == (chart, chart != EMPTY), track
    print(f"{len(variants)*2} ARM audio lookup and allocator-lifetime cases passed.")


if __name__ == "__main__":
    main()
