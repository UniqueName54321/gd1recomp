"""Differential ARM checks for Geometry Dash 1.0 ring-specific presentation."""
import argparse
from pathlib import Path
from struct import pack, unpack

from unicorn.arm_const import UC_ARM_REG_LR, UC_ARM_REG_PC, UC_ARM_REG_SP
from check_frames import Trial as FrameTrial, MASK, REGS, STACK, STOP
from elf32 import Elf, apk_lib


PFX = "_ZN10RingObject"
METHODS = dict(position="11setPositionERKN7cocos2d7CCPointE", visible="10setVisibleEb",
               colors="12updateColorsEN7cocos2d10_ccColor3BE", scale="8setScaleEf",
               activated="16triggerActivatedEv", on="13powerOnObjectEv",
               off="14powerOffObjectEv", circle="11spawnCircleEv", reset="11resetObjectEv")
STUBS = {
    "_ZN10GameObject11setPositionERKN7cocos2d7CCPointE": "position",
    "_ZN10GameObject10setVisibleEb": "visible",
    "_ZN10GameObject8setScaleEf": "scale",
    "_ZN10GameObject11resetObjectEv": "base_reset",
    "_ZN7cocos2d11CCDelayTime6createEf": "delay",
    "_ZN7cocos2d10CCCallFunc6createEPNS_8CCObjectEMS1_FvvE": "callback",
    "_ZN7cocos2d10CCSequence6createEPNS_18CCFiniteTimeActionEz": "sequence",
    "_ZN7cocos2d6CCNode9runActionEPNS_8CCActionE": "run",
    "_ZN12CCCircleWave6createEfffb": "wave",
    "_ZN7cocos2d7CCPointC1ERKS0_": "point_copy",
    "_ZN7cocos2d7CCPointD1Ev": "point_dtor",
    "_ZN11GameManager11sharedStateEv": "manager",
}
ROOT = 0x2a00000
RING, WAVE, MANAGER, PLAY, LAYER, POINT, DELAY, CALLBACK, SEQUENCE = (
    ROOT+i*0x400 for i in range(9))
TABLE, HOOK = ROOT+0x4000, ROOT+0x8000
FIELDS = (0x272, 0x30d, 0x30e)


def float_bits(value):
    return unpack("<I", pack("<f", value))[0]


class Trial(FrameTrial):
    def __init__(self, original, fixture, fields, point):
        super().__init__(original)
        self.uc.mem_map(ROOT, 0x10000)
        self.entry = {tag:self.ref[PFX+suffix][1] for tag,suffix in METHODS.items()}
        if fixture is not None:
            wanted = {PFX+suffix for suffix in METHODS.values()}
            seen = set()
            for image in fixture:
                for symbol in image.symbols(".symtab"):
                    name = symbol[0]
                    if name not in wanted or symbol[2] == 0 or image.sections[symbol[4]][1] == 8:
                        continue
                    assert name not in seen and symbol[1:3] == self.ref[name][1:3], name
                    self.uc.mem_write(symbol[1]&~1, image.body(symbol))
                    seen.add(name)
            assert seen == wanted, wanted-seen
        self.calls = {self.ref[name][1]&~1:tag for name,tag in STUBS.items()}
        # Hand external virtual calls to doubles; preserve the real ring
        # power-off entry so both activated/reset paths exercise its body.
        for i,node in enumerate((RING,WAVE,MANAGER,PLAY,LAYER)):
            self.w(node,TABLE+i*0x400)
        self.w(self.word(RING)+0x1f0,self.entry["off"])
        for i,(node,slot,tag) in enumerate((
            (RING,0x48,"get_position"), (WAVE,0x14c,"wave_position"),
            (WAVE,0x154,"wave_mode"), (MANAGER,0x138,"get_play"),
            (PLAY,0x174,"get_layer"), (LAYER,0xf0,"add_child"),
        )):
            address=HOOK+i*4
            self.w(self.word(node)+slot,address|1)
            self.calls[address]=tag
        self.uc.mem_write(POINT+24,pack("<ff",*point))
        for offset,value in zip(FIELDS,fields):
            self.uc.mem_write(RING+offset,bytes((value,)))
        self.events=[]

    def fields(self):
        return tuple(self.uc.mem_read(RING+o,1)[0] for o in FIELDS)

    def point_bits(self, address):
        return unpack("<II",self.uc.mem_read(address+24,8))

    def call(self, uc, pc, _size, _):
        if pc==STOP:
            uc.emu_stop()
            return
        tag=self.calls.get(pc)
        if tag is None:
            return
        a,b,c,d=(uc.reg_read(r) for r in REGS)
        ret=0
        if tag in ("position","wave_position"):
            assert a==(RING if tag=="position" else WAVE)
            self.events.append((tag,*self.point_bits(b)))
        elif tag in ("visible","scale","wave_mode"):
            assert a==(WAVE if tag=="wave_mode" else RING)
            self.events.append((tag,b))
        elif tag=="base_reset":
            assert a==RING
            self.events.append((tag,self.fields()))
        elif tag=="delay":
            self.events.append((tag,a,self.fields()))
            ret=DELAY
        elif tag=="callback":
            assert a==RING and c==0
            self.events.append((tag,b))
            ret=CALLBACK
        elif tag=="sequence":
            assert (a,b,c)==(DELAY,CALLBACK,0)
            self.events.append((tag,))
            ret=SEQUENCE
        elif tag=="run":
            assert (a,b)==(RING,SEQUENCE)
            self.events.append((tag,))
        elif tag=="wave":
            self.events.append((tag,a,b,c,d))
            ret=WAVE
        elif tag=="get_position":
            assert a==RING
            ret=POINT
        elif tag=="point_copy":
            assert b==POINT
            self.uc.mem_write(a,bytes(self.uc.mem_read(b,32)))
            self.events.append((tag,))
        elif tag=="point_dtor":
            self.events.append((tag,))
        elif tag=="manager":
            ret=MANAGER
        elif tag=="get_play":
            assert a==MANAGER
            ret=PLAY
        elif tag=="get_layer":
            assert a==PLAY
            ret=LAYER
        elif tag=="add_child":
            assert (a,b,c)==(LAYER,WAVE,0)
            self.events.append((tag,c))
        else:
            raise AssertionError(tag)
        uc.reg_write(REGS[0],ret&MASK)
        uc.reg_write(UC_ARM_REG_PC,uc.reg_read(UC_ARM_REG_LR))

    def step(self, method, argument):
        for reg,value in zip(REGS,(RING,argument,0,0)):
            self.uc.reg_write(reg,value)
        self.uc.reg_write(UC_ARM_REG_SP,STACK)
        self.uc.reg_write(UC_ARM_REG_LR,STOP|1)
        self.uc.emu_start(self.entry[method],STOP,count=50000)
        assert self.uc.reg_read(UC_ARM_REG_PC)==STOP,method

    def run_case(self, steps):
        for method,argument in steps:
            self.step(method,argument)
        return self.fields(),self.events


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("apk",type=Path)
    parser.add_argument("fixture",type=Path,help="Placed gameplay.elf with object_special fixture")
    parser.add_argument("--reset-fixture",type=Path,help="Placed baseline RingObject reset fixture, if separate")
    a=parser.parse_args()
    original=Elf(apk_lib(a.apk))
    fixture=[Elf(p.read_bytes()) for p in (a.fixture,a.reset_fixture) if p is not None]
    original_syms={s[0]:s[1] for s in original.symbols(".dynsym")}
    callback=original_syms[PFX+METHODS["circle"]]
    pulses=[e for value in (0.0,0.06) for e in (
        ("delay",float_bits(value),(1,0,1)),("callback",callback),("sequence",),("run",))]
    point=(211.5,-13.75)
    point_bits=tuple(map(float_bits,point))
    wave_trace=[("wave",*map(float_bits,(5.,55.,.25)),0),("point_copy",),
                ("wave_position",*point_bits),("point_dtor",),("add_child",0),("wave_mode",1)]
    cases=[
        ("initial power", (0,0,0), (("on",0),), ((1,0,1),pulses)),
        ("repeat power", (0,0,0), (("on",0),("on",0)), ((1,0,1),pulses)),
        ("already scheduled", (1,0,0), (("on",0),), ((1,0,1),[])),
        ("power off then rearm", (0,0,0), (("on",0),("off",0),("on",0)), ((1,0,1),pulses*2)),
        ("power off inactive", (0,0,0), (("off",0),), ((0,0,0),[])),
        ("activated consumes ring", (1,0,1), (("activated",0),), ((0,1,1),[])),
        ("reset clears consumed and scheduled", (1,1,1), (("reset",0),), ((0,0,1),[("base_reset",(1,1,1))])),
        ("circle visual setup", (0,0,0), (("circle",0),), ((0,0,0),wave_trace)),
        ("position forwarded", (0,0,0), (("position",POINT),), ((0,0,0),[("position",*point_bits)])),
        ("visibility forwarded both ways", (0,0,0), (("visible",0),("visible",1)), ((0,0,0),[("visible",0),("visible",1)])),
        ("recolor does nothing", (1,1,1), (("colors",0xb38af1),), ((1,1,1),[])),
        ("scale adds offset", (0,0,0), (("scale",float_bits(.5)),), ((0,0,0),[("scale",float_bits(.8))])),
        ("scale clamps", (0,0,0), (("scale",float_bits(2.)),), ((0,0,0),[("scale",float_bits(1.2))])),
        ("unordered scale clamps", (0,0,0), (("scale",0x7fc00000),), ((0,0,0),[("scale",float_bits(1.2))])),
    ]
    for label,fields,steps,expected in cases:
        first=Trial(original,None,fields,point).run_case(steps)
        second=Trial(original,fixture,fields,point).run_case(steps)
        assert first==second==expected, (label,expected,first,second)
        print("PASS",label)
    print(f"{len(cases)} ARM ring presentation cases passed")


if __name__=="__main__":
    main()
