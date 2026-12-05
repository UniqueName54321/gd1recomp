"""Differential test for object membership vs trigger consumption during practice."""
import argparse
from pathlib import Path

from check_frames import Trial, PAGE, REGS, STOP, STACK
from elf32 import Elf, apk_lib
from unicorn.arm_const import UC_ARM_REG_LR, UC_ARM_REG_PC, UC_ARM_REG_SP

OBJECT, GLOW, PARENT, ROOT, PLAY, MANAGER = (PAGE+i*0x500 for i in range(6))
ON = "_ZN10GameObject14activateObjectEv"
OFF = "_ZN10GameObject16deactivateObjectEv"
TRIGGER = "_ZN10GameObject16triggerActivatedEv"
RESET = "_ZN10GameObject11resetObjectEv"
RING = "_ZN10RingObject11resetObjectEv"
IMPORTS = {
    "_ZN11GameManager11sharedStateEv":"manager",
    "_ZN9PlayLayer19registerStateObjectEP10GameObject":"register",
    "_ZN9PlayLayer21unregisterStateObjectEP10GameObject":"unregister",
    "_ZN7cocos2d6CCNode26removeFromParentAndCleanupEb":"remove",
}
FLAGS = (0x27c,0x2f0,0x30d)


class ObjectTrial(Trial):
    def __init__(self,ref,fixtures):
        super().__init__(ref)
        self.original=ref
        self.events=[]
        self.w(OBJECT+0x26c,GLOW)
        self.w(OBJECT+0x310,7)
        for n,tag in IMPORTS.items():self.calls[self.ref[n][1]&~1]="obj:"+tag
        stub=PAGE+0x6600
        for addr,slots in ((OBJECT,{0x74:"visible",0x1f0:"powerOff"}),
                           (MANAGER,{0x138:"play"}),(PLAY,{0x170:"root"}),
                           (ROOT,{0xec:"addGlow"}),(PARENT,{0xf0:"add"})):
            self.w(addr,addr+0x300)
            for off,tag in slots.items():
                self.w(addr+0x300+off,stub|1)
                self.uc.mem_write(stub,b"\x70\x47")
                self.calls[stub]="obj:"+tag
                stub+=4
        seen=set()
        for fixture in fixtures:
            for s in fixture.symbols(".symtab"):
                if s[0] in (ON,OFF,TRIGGER,RESET,RING) and s[2] and fixture.sections[s[4]][1]!=8:
                    ref=self.ref[s[0]]
                    body=fixture.body(s)
                    assert s[2]==ref[2] and s[0] not in seen
                    if s[0] in (TRIGGER,RESET):
                        # Position-independent leaves from baseline accessors.o.
                        assert body==self.original.body(ref)
                    else:assert s[1]==ref[1]
                    self.uc.mem_write(ref[1]&~1,body)
                    seen.add(s[0])
        if fixtures:assert seen=={ON,OFF,TRIGGER,RESET,RING}

    def call(self,uc,pc,size,ctx):
        tag=self.calls.get(pc,"")
        if not tag.startswith("obj:"):return super().call(uc,pc,size,ctx)
        tag=tag[4:]
        a,b,c,d=(uc.reg_read(r) for r in REGS)
        ret=a
        if tag in ("manager","play","root"):
            ret={"manager":MANAGER,"play":PLAY,"root":ROOT}[tag]
        elif tag=="addGlow":
            assert (a,b)==(ROOT,GLOW)
            self.events.append(tag)
        elif tag=="add":
            assert (a,b,c)==(PARENT,OBJECT,7)
            self.events.append(tag)
        elif tag=="visible":
            assert a==OBJECT
            self.events.append("show" if b else "hide")
        elif tag in ("register","unregister"):
            assert (a,b)==(PLAY,OBJECT)
            self.events.append(tag)
        elif tag=="remove":
            assert a in (OBJECT,GLOW) and not b
            self.events.append("removeGlow" if a==GLOW else tag)
        elif tag=="powerOff":
            assert a==OBJECT
            self.events.append((tag,self.flags()[2]))
        else:raise AssertionError(tag)
        uc.reg_write(REGS[0],ret)
        uc.reg_write(UC_ARM_REG_PC,uc.reg_read(UC_ARM_REG_LR))

    def flags(self):
        return tuple(self.uc.mem_read(OBJECT+o,1)[0] for o in FLAGS)

    def run_case(self,flag_values,track,glow,suppress,parent,steps):
        for offset,value in (*zip(FLAGS,flag_values),(0x271,track),(0x27d,glow),(0x2f8,suppress)):
            self.uc.mem_write(OBJECT+offset,bytes([value]))
        self.w(OBJECT+0x314,PARENT if parent else 0)
        trace=[]
        for name in steps:
            self.events.clear()
            self.uc.reg_write(REGS[0],OBJECT)
            self.uc.reg_write(UC_ARM_REG_SP,STACK)
            self.uc.reg_write(UC_ARM_REG_LR,STOP|1)
            self.uc.emu_start(self.ref[name][1],STOP,count=12000)
            assert self.uc.reg_read(UC_ARM_REG_PC)==STOP
            trace.append((self.flags(),tuple(self.events)))
        return trace


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("apk",type=Path)
    p.add_argument("fixtures",type=Path,nargs="+")
    a=p.parse_args()
    ref=Elf(apk_lib(a.apk))
    fixtures=[Elf(p.read_bytes()) for p in a.fixtures]
    cases=(
        (((0,1,0),1,1,0,1,(ON,ON)),[((1,0,0),("show","register","add","addGlow")),((1,0,0),())]),
        (((0,1,1),1,1,1,1,(ON,)),[((1,0,1),())]),
        (((0,1,1),0,0,0,0,(ON,)),[((1,0,1),("show",))]),
        (((1,0,1),1,1,0,1,(OFF,OFF,OFF)),[((1,1,1),()),((0,1,1),("hide","unregister","remove","removeGlow")),((0,1,1),())]),
        (((1,1,0),0,0,0,0,(OFF,)),[((0,1,0),("hide","unregister","remove"))]),
        (((1,0,0),0,0,0,0,(TRIGGER,RING)),[((1,0,1),()),((1,0,0),(("powerOff",0),))]),
        (((0,1,1),0,0,0,0,(RESET,TRIGGER)),[((0,1,0),()),((0,1,1),())]),
    )
    for params,expected in cases:
        baseline=ObjectTrial(ref,[]).run_case(*params)
        rebuilt=ObjectTrial(ref,fixtures).run_case(*params)
        assert baseline==rebuilt==expected,(params,baseline,rebuilt)
    print(f"PASS {len(cases)} ARM practice object state differential cases")


if __name__=="__main__":
    main()
