"""ARM differential for GameObject allocation, initialization and teardown.

Game factories and lifecycle bodies run actual ARM code; sprite, allocation,
and legacy string services are controlled ABI doubles.
"""
import argparse
from pathlib import Path

from check_init import InitTrial, BASE, f, u, REGS, MASK, UC_ARM_REG_LR, UC_ARM_REG_PC
from elf32 import Elf, apk_lib

C1, C2, D0, D1, D2 = ("_ZN10GameObject" + x + "Ev" for x in ("C1","C2","D0","D1","D2"))
INIT = "_ZN10GameObject4initEPKc"
FACTORY = "_ZN10GameObject6createEPKc"
LIFECYCLE = {C1, C2, D0, D1, D2, INIT}
SERIAL = 0x54c498
PIT = "pit_01_001.png"
CALLS = {
    "_Znwj": "allocate", "_ZdlPv": "delete",
    "_ZN7cocos2d8CCSpriteC2Ev": "baseCtor", "_ZN7cocos2d8CCSpriteD2Ev": "baseDtor",
    "_ZN7cocos2d7CCPointC1Ev": "pointCtor", "_ZN7cocos2d7CCPointD1Ev": "pointDtor",
    "_ZN13ObjectManager8instanceEv": "manager", "_ZN13ObjectManager13getDefinitionEPKc": "definition",
    "_ZN7cocos2d8CCSprite23initWithSpriteFrameNameEPKc": "frameInit",
    "_ZN7cocos2d8CCSprite14getTextureRectEv": "textureRect",
    "_ZN10GameObject9setScaleXEf": "scaleX", "_ZN10GameObject9setScaleYEf": "scaleY",
    "_ZN7cocos2d8CCObject11autoreleaseEv": "autorelease",
    "_ZN7cocos2d8CCObject7releaseEv": "release",
    "_ZN7cocos2d8CCString16createWithFormatEPKcz": "format",
    "_ZNK7cocos2d8CCString10getCStringEv": "getCString",
}

class ObjectTrial(InitTrial):
    def __init__(self, ref, mode, fixtures):
        super().__init__(ref, {}, fixtures)
        self.mode = mode
        for name in LIFECYCLE | {FACTORY}:
            self.code.setdefault(name, self.ref[name][1])
        self.called = []
        self.entries = {self.ref[name][1] & ~1: name for name in LIFECYCLE | {FACTORY}}
        self.abi = {self.ref[name][1] & ~1: tag for name, tag in CALLS.items()}
        self.abi.update({
            0x417670: "stringDefault", 0x4181d0: "stringCopy", 0x419764: "stringAssign",
            0x418550: "stringDtor", 0x3f1f20: "ignore", 0x3f1f30: "ignore",
            0x1b73dc: "equal", 0x1b6fc8: "random", 0x118c30: "roundFloat", 0x1b6fd4: "color",
        })
        self.obj = self.new("object")
        self.manager = self.new("object-manager")
        self.formatted = self.new("formatted-frame")
        self.rect(self.obj + 0x400, (0, 0, 41.25, 64.5))
        self.vtable = self.full["_ZTV10GameObject"][1]
        self.w(SERIAL, 37)

    def call(self, uc, pc, size, ctx):
        if pc in self.entries:
            self.called.append(self.entries[pc])
        tag = self.abi.get(pc)
        if tag is None:
            return super().call(uc, pc, size, ctx)
        a, b, c, _ = (uc.reg_read(r) for r in REGS)
        ret = a
        if tag == "allocate":
            assert a == 0x318
            uc.mem_write(self.obj, bytes([0xa5]) * a)
            self.event(tag, a)
            ret = self.obj
        elif tag in ("baseCtor", "baseDtor", "delete", "autorelease"):
            assert a == self.obj
            self.event(tag)
            if tag == "baseCtor":
                if not self.mode.startswith("direct"):
                    assert bytes(uc.mem_read(a, 0x318)) == bytes(0x318)
                for off in (0, 0x128, 0x12c):
                    self.w(a + off, 0xfedc)
        elif tag in ("pointCtor", "pointDtor"):
            self.event(tag, a - self.obj)
            if tag == "pointCtor":
                self.point(a, 0, 0)
        elif tag == "manager":
            ret = self.manager
        elif tag == "definition":
            assert a == self.manager
            self.event(tag, self.string(b))
            ret = self.manager if self.mode == "definition" else 0
        elif tag == "frameInit":
            self.event(tag, self.string(b))
            ret = int(self.mode != "fail")
        elif tag == "textureRect":
            self.event(tag)
            ret = self.obj + 0x400
        elif tag in ("scaleX", "scaleY"):
            assert a == self.obj
            self.event(tag, f(b))
        elif tag == "release":
            assert self.owner[self.name(a)] == 1
            self.owner[self.name(a)] -= 1
            self.event(tag, self.name(a))
        elif tag == "stringDefault":
            self.set_string(a, "")
        elif tag in ("stringCopy", "stringAssign"):
            self.w(a, b)
        elif tag == "stringDtor":
            if a == self.obj + 0x2dc:
                self.event("destroyFrame")
        elif tag == "equal":
            ret = int(self.value(a) == self.value(b))
        elif tag == "random":
            self.event(tag)
            ret = 0x40000000
        elif tag == "roundFloat":
            ret = u(int(f(a) + 0.5))
        elif tag == "format":
            self.set_string(self.formatted, self.string(a) % b)
            ret = self.formatted
        elif tag == "getCString":
            ret = self.word(a)
        elif tag == "color":
            ret = a | b << 8 | c << 16
        elif tag != "ignore":
            raise AssertionError(tag)
        uc.reg_write(REGS[0], ret & MASK)
        uc.reg_write(UC_ARM_REG_PC, uc.reg_read(UC_ARM_REG_LR))

    def check_vptr(self):
        for off, expected in ((0, 8), (0x128, 0x2ac), (0x12c, 0x2c4)):
            assert self.word(self.obj + off) == self.vtable + expected

    def execute(self):
        constructed = [("baseCtor",), ("pointCtor", 0x284), ("pointCtor", 0x2bc)]
        torn_down = [("destroyFrame",), ("pointDtor", 0x2bc), ("pointDtor", 0x284), ("baseDtor",)]
        if self.mode.startswith("direct"):
            complete = self.mode == "direct-owned"
            ctor, dtor = (C1, D1) if complete else (C2, D2)
            self.run(ctor, self.obj)
            self.check_vptr()
            expect = []
            if complete:
                for off, name in ((0x280, "particles"), (0x26c, "glow")):
                    self.w(self.obj + off, self.new(name))
                    self.owner[name] = 1
                    expect.append(("release", name))
            self.run(dtor, self.obj)
            assert self.called == [ctor, dtor]
            assert self.events == constructed + expect + torn_down, self.events
            assert not any(self.owner.values())
        else:
            name = PIT if self.mode == "pit" else "object_fixture_001.png"
            ret = self.run(FACTORY, self.reserve(name))
            self.check_vptr()
            expect = [("allocate",0x318)] + constructed
            if self.mode == "pit":
                expect.append(("random",))
            expect.append(("definition", name))
            if self.mode != "definition":
                expect.append(("frameInit", "pit_02_001.png" if self.mode == "pit" else name))
            if self.mode == "fail":
                assert ret == 0
                assert self.word(SERIAL) == 37
                assert self.called == [FACTORY,C1,INIT,D0,D1]
                assert self.events == expect + torn_down + [("delete",)], self.events
            else:
                assert ret == self.obj
                assert self.word(SERIAL) == 38
                assert self.called == [FACTORY,C1,INIT]
                assert self.value(self.obj + 0x2dc) == name
                for off, value in ((0x274,u(41.25)), (0x278,u(64.5)), (0x2ac,37),
                                   (0x2a4,u(1.0)), (0x2a8,u(1.0)), (0x2e8,u(1.01)),
                                   (0x2ec,u(1.01)), (0x2fc,0), (0x304,u(0.5)), (0x310,1)):
                    assert self.word(self.obj + off) == value, hex(off)
                assert bytes(self.uc.mem_read(self.obj+0x300,3)) == b"\xf4\xff\xff"
                assert self.events == expect + [("textureRect",), ("textureRect",),
                    ("scaleX",f(u(1.01))), ("scaleY",f(u(1.01))), ("autorelease",)], self.events
        return self.called, self.events

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("apk", type=Path)
    parser.add_argument("lifecycle", type=Path)
    parser.add_argument("level", type=Path)
    args = parser.parse_args()
    ref = Elf(apk_lib(args.apk))
    fixtures = ((Elf(args.lifecycle.read_bytes()), LIFECYCLE),
                (Elf(args.level.read_bytes()), {FACTORY}))
    cases = ("plain", "definition", "fail", "pit", "direct-owned", "direct-null")
    for case in cases:
        original = ObjectTrial(ref, case, ()).execute()
        rebuilt = ObjectTrial(ref, case, fixtures).execute()
        assert original == rebuilt, case
        print(f"PASS object-init/{case}")
    print(f"{len(cases)} ARM object-init differentials passed")

if __name__ == "__main__":
    main()
