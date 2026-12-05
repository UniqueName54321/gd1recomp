"""Differential ARM tests of PlayLayer curtain and RGB tint action wiring."""
import argparse
from pathlib import Path
from struct import pack, unpack

from unicorn.arm_const import UC_ARM_REG_LR, UC_ARM_REG_PC, UC_ARM_REG_SP
from check_frames import Trial as FrameTrial, STACK, STOP, REGS, MASK
from elf32 import Elf, apk_lib

BG = "_ZN9PlayLayer14tintBackgroundEN7cocos2d10_ccColor3BEf"
GROUND = "_ZN9PlayLayer10tintGroundEN7cocos2d10_ccColor3BEf"
CURTAIN = "_ZN9PlayLayer16animateOutGroundEb"
FINISH = "_ZN9PlayLayer24animateOutGroundFinishedEv"
SYMBOLS = (BG, GROUND, CURTAIN)
BASE = 0x2100000
LAYER, DIRECTOR, VIEW = BASE, BASE+0x800, BASE+0x900
VT, VTVIEW, VIRTUAL, ACTIONS = BASE+0x2200, BASE+0x2400, BASE+0x2800, BASE+0x4000
RGB = (17, 129, 241)
NODES = {
    0x158: "background", 0x15c: "ground", 0x160: "overlay1",
    0x164: "overlay2", 0x168: "decoration1", 0x16c: "decoration2",
    0x174: "lower", 0x178: "upper",
}
STUBS = {
    "_ZN7cocos2d6CCNode14stopAllActionsEv": "stop_all",
    "_ZN7cocos2d6CCNode15stopActionByTagEi": "stop_tag",
    "_ZN7cocos2d8CCTintTo6createEfhhh": "new_tint",
    "_ZN7cocos2d8CCAction6setTagEi": "tag",
    "_ZN7cocos2d6CCNode9runActionEPNS_8CCActionE": "run",
    "_ZN7cocos2d10CCDirector14sharedDirectorEv": "director",
    "_ZN7cocos2d10CCDirector13getOpenGLViewEv": "view",
    "_ZN7cocos2d7CCPointC1Eff": "new_point",
    "_ZN7cocos2d7CCPointD1Ev": "drop_point",
    "_ZN7cocos2d8CCMoveTo6createEfRKNS_7CCPointE": "new_move",
    "_ZN7cocos2d11CCEaseInOut6createEPNS_16CCActionIntervalEf": "new_ease",
    "_ZN7cocos2d11CCDelayTime6createEf": "new_delay",
    "_ZN7cocos2d10CCCallFunc6createEPNS_8CCObjectEMS1_FvvE": "new_callback",
    "_ZN7cocos2d10CCSequence6createEPNS_18CCFiniteTimeActionEz": "new_sequence",
    "_ZN7cocos2d9CCFadeOut6createEf": "new_fade",
    FINISH: "finish",
}


def float_bits(f):
    return unpack("<I", pack("<f", f))[0]


def bits_float(i):
    return unpack("<f", pack("<I", i))[0]


class Trial(FrameTrial):
    def __init__(self, original, rebuilt):
        super().__init__(original)
        self.uc.mem_map(BASE, 0x10000)
        self.entry = {k: self.ref[k][1] for k in SYMBOLS}
        if rebuilt:
            by_name = {s[0]: s for s in rebuilt.symbols(".symtab")}
            for name, address in self.entry.items():
                s = by_name[name]
                assert s[1] == address, f"Fixture address drift: {name}"
                self.uc.mem_write(address & ~1, rebuilt.body(s))
        self.calls = {self.ref[s][1] & ~1: tag for s, tag in STUBS.items()}
        self.nodes = {}
        for i, (offset, name) in enumerate(NODES.items()):
            addr = BASE+0x1000+i*0x100
            self.w(LAYER+offset, addr)
            self.w(addr, VT)
            self.nodes[addr] = name
        self.w(VIEW, VTVIEW)
        for i, (vt, offset, tag) in enumerate((
            (VT, 0x4c, "position"), (VT, 0x134, "color"),
            (VTVIEW, 0x40, "screen_top"), (VTVIEW, 0x44, "screen_bottom"),
        )):
            address = VIRTUAL+i*4
            self.w(vt+offset, address|1)
            self.calls[address] = tag
        self.uc.mem_write(LAYER+0x184, b"\x01")
        for offset in (0x1c8, 0x224):
            self.uc.mem_write(LAYER+offset, b"\xa0\xa1\xa2\xee")
        self.actions = {}
        self.events = []

    def action(self, name, *params):
        n = len(self.actions)+1
        addr = ACTIONS + n*4
        label = f"{name}:{n}"
        self.actions[addr] = label
        self.events.append((name, label, *params))
        return addr

    def point(self, address):
        return tuple(bits_float(self.word(address+off)) for off in (24,28))

    def call(self, uc, pc, _size, _):
        if pc == STOP:
            uc.emu_stop()
            return
        tag = self.calls.get(pc)
        if tag is None:
            return
        a, b, c, d = (uc.reg_read(r) for r in REGS)
        ret = 0
        if tag == "director":
            ret = DIRECTOR
        elif tag == "view":
            assert a == DIRECTOR
            ret = VIEW
        elif tag in ("screen_top", "screen_bottom"):
            assert a == VIEW
            ret = float_bits(180.0 if tag == "screen_top" else -5.5)
        elif tag == "new_point":
            self.w(a+24, b)
            self.w(a+28, c)
        elif tag == "drop_point":
            self.events.append((tag, self.point(a)))
        elif tag == "new_tint":
            ret = self.action(tag, bits_float(a), (b, c, d))
        elif tag == "new_move":
            ret = self.action(tag, bits_float(a), self.point(b))
        elif tag == "new_ease":
            ret = self.action(tag, self.actions[a], bits_float(b))
        elif tag in ("new_delay", "new_fade"):
            ret = self.action(tag, bits_float(a))
        elif tag == "new_callback":
            assert a == LAYER and b == self.ref[FINISH][1] and c == 0
            ret = self.action(tag, "animateOutGroundFinished")
        elif tag == "new_sequence":
            assert c == 0
            ret = self.action(tag, self.actions[a], self.actions[b])
        elif tag == "tag":
            self.events.append((tag, self.actions[a], b))
        elif tag == "run":
            self.events.append((tag, self.nodes[a], self.actions[b]))
            ret = b
        elif tag == "color":
            self.events.append((tag, self.nodes[a], tuple(uc.mem_read(b, 3))))
        elif tag == "position":
            self.events.append((tag, self.nodes[a], self.point(b)))
        elif tag == "stop_all":
            self.events.append((tag, self.nodes[a]))
        elif tag == "stop_tag":
            self.events.append((tag, self.nodes[a], b))
        elif tag == "finish":
            assert a == LAYER
            self.events.append((tag,))
        else:
            raise AssertionError(tag)
        uc.reg_write(REGS[0], ret&MASK)
        uc.reg_write(UC_ARM_REG_PC, uc.reg_read(UC_ARM_REG_LR))

    def run(self, name, argument, duration=0.0):
        for reg, value in zip(REGS, (LAYER, argument, float_bits(duration), 0)):
            self.uc.reg_write(reg, value)
        self.uc.reg_write(UC_ARM_REG_SP, STACK)
        self.uc.reg_write(UC_ARM_REG_LR, STOP|1)
        self.uc.emu_start(self.entry[name], STOP, count=50000)
        assert self.uc.reg_read(UC_ARM_REG_PC) == STOP, "Did not return from fixture"
        fields = tuple(bytes(self.uc.mem_read(LAYER+offset, size)) for offset, size in (
            (0x184, 1), (0x1c8, 4), (0x224, 4)))
        return self.events, fields


def check_tint(symbol, duration, result):
    events, (enabled, ground, background) = result
    old = b"\xa0\xa1\xa2\xee"
    color = bytes(RGB)+b"\xee"
    assert enabled == b"\x01"
    target = "background" if symbol == BG else "ground"
    assert ground == (old if symbol == BG else color)
    assert background == (color if symbol == BG else old)
    expected = [("stop_all", target)]
    nodes = [target]
    if symbol == GROUND:
        nodes += ["overlay1", "overlay2"]
        expected += [("stop_tag", n, 3) for n in nodes[1:]]
    for i, node in enumerate(nodes, 1):
        if duration > 0.0:
            action = f"new_tint:{i}"
            expected.append(("new_tint", action, duration, RGB))
            if i > 1:
                expected.append(("tag", action, 3))
            expected.append(("run", node, action))
        else:
            expected.append(("color", node, RGB))
    assert events == expected, (events, expected)


def check_curtain(immediate, result):
    events, (enabled, ground, background) = result
    assert enabled == b"\0" and ground == background == b"\xa0\xa1\xa2\xee"
    assert events[-2:] == [("drop_point", (0.0, 182.0)), ("drop_point", (0.0, -7.5))]
    if immediate:
        assert events[:-2] == [
            ("stop_all", "lower"), ("stop_all", "upper"), ("finish",),
            ("position", "lower", (0.0, -7.5)), ("position", "upper", (0.0, 182.0)),
        ]
    else:
        assert [e[0] for e in events[:-2]] == [
            "new_move", "new_ease", "new_move", "new_ease", "new_delay",
            "new_callback", "new_sequence", "run", "run", "run", "stop_all",
            "stop_all", "new_fade", "run", "new_fade", "run", "stop_all",
            "stop_all", "new_fade", "run", "new_fade", "run",
        ]
        assert events[0][2:] == (bits_float(float_bits(0.4)), (0.0, -7.5))
        assert events[2][2:] == (bits_float(float_bits(0.4)), (0.0, 182.0))
        assert events[7:10] == [
            ("run", "lower", "new_ease:2"), ("run", "upper", "new_ease:4"),
            ("run", "lower", "new_sequence:7"),
        ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("apk", type=Path)
    parser.add_argument("fixture", type=Path)
    args = parser.parse_args()
    original = Elf(apk_lib(args.apk))
    rebuilt = Elf(args.fixture.read_bytes())
    runs = 0
    for symbol in (BG, GROUND):
        for duration in (0.0, 0.5, -0.5, float("nan")):
            rgb_arg = int.from_bytes(bytes(RGB)+b"\xcc", "little")
            pre = Trial(original, None).run(symbol, rgb_arg, duration)
            post = Trial(original, rebuilt).run(symbol, rgb_arg, duration)
            assert pre == post, (symbol, duration, pre, post)
            check_tint(symbol, duration, pre)
            runs += 1
            print(f"PASS {symbol.split('EN7')[0]} duration={duration}: field, tags, actions/color")
    for immediate in (0, 1):
        pre = Trial(original, None).run(CURTAIN, immediate)
        post = Trial(original, rebuilt).run(CURTAIN, immediate)
        assert pre == post, (immediate, pre, post)
        check_curtain(immediate, pre)
        runs += 1
        print(f"PASS animateOutGround immediately={immediate}: points, action ordering, callback")
    print(f"PASS {runs} original-vs-rebuilt ARM cases (Cocos doubles)")


if __name__ == "__main__":
    main()
