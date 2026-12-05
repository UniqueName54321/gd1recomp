"""ARM differential for the practice-relevant pause overlay callbacks."""
import argparse
from pathlib import Path
from check_frames import Trial, PAGE, REGS, STOP, STACK
from elf32 import Elf, apk_lib
from unicorn.arm_const import UC_ARM_REG_LR, UC_ARM_REG_PC, UC_ARM_REG_SP

MANAGER, PLAY, OVERLAY, STUB = (PAGE+i for i in (0x800,0x1000,0x1800,0x6000))
PAUSE="_ZN10PauseLayer"
SYMS={PAUSE+n for n in ("14onPracticeModeEv","12onNormalModeEv","11onAutoCheckEv","8onResumeEv","9onRestartEv")}
IMPORTS={
    "_ZN11GameManager11sharedStateEv":"manager",
    "_ZN9PlayLayer18togglePracticeModeEb":"toggle",
    "_ZN9PlayLayer6resumeEv":"resume",
    "_ZN9PlayLayer10resetLevelEv":"reset",
    "_ZN7cocos2d6CCNode18removeMeAndCleanupEv":"remove",
}


class PauseTrial(Trial):
    def __init__(self,ref,fixture):
        super().__init__(ref)
        self.auto=False
        self.events=[]
        self.w(MANAGER,MANAGER+0x300)
        for i,(slot,tag) in enumerate(((0x138,"layer"),(0x1c8,"getAuto"),(0x1cc,"setAuto"))):
            entry=STUB+i*4
            self.uc.mem_write(entry,b"\x70\x47")
            self.w(MANAGER+0x300+slot,entry|1)
            self.calls[entry]="pause:"+tag
        for n,tag in IMPORTS.items():
            self.calls[self.ref[n][1]&~1]="pause:"+tag
        if fixture:
            seen=set()
            for s in fixture.symbols(".symtab"):
                if s[0] in SYMS and s[2]>0 and fixture.sections[s[4]][1]!=8:
                    assert s[1:3]==self.ref[s[0]][1:3]
                    self.uc.mem_write(s[1]&~1,fixture.body(s))
                    seen.add(s[0])
            assert seen==SYMS

    def call(self,uc,pc,size,ctx):
        tag=self.calls.get(pc,"")
        if not tag.startswith("pause:"):return super().call(uc,pc,size,ctx)
        tag=tag[6:]
        a,b,c,d=(uc.reg_read(r) for r in REGS)
        ret=a
        if tag=="manager":
            ret=MANAGER
        elif tag=="layer":
            assert a==MANAGER
            ret=PLAY
        elif tag in ("getAuto","setAuto"):
            assert a==MANAGER
            if tag=="getAuto":ret=int(self.auto)
            else:
                self.auto=bool(b)
                self.events.append((tag,b))
        elif tag=="remove":
            assert a==OVERLAY
            self.events.append(tag)
        elif tag in ("toggle","resume","reset"):
            assert a==PLAY
            self.events.append((tag,b) if tag=="toggle" else tag)
        else:raise AssertionError(tag)
        uc.reg_write(REGS[0],ret)
        uc.reg_write(UC_ARM_REG_PC,uc.reg_read(UC_ARM_REG_LR))

    def invoke(self,name):
        self.uc.reg_write(REGS[0],OVERLAY)
        self.uc.reg_write(UC_ARM_REG_SP,STACK)
        self.uc.reg_write(UC_ARM_REG_LR,STOP|1)
        self.uc.emu_start(self.ref[PAUSE+name][1],STOP,count=12000)
        assert self.uc.reg_read(UC_ARM_REG_PC)==STOP,hex(self.uc.reg_read(UC_ARM_REG_PC))
        return self.events,self.auto


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("apk",type=Path)
    cli.add_argument("fixture",type=Path)
    args=cli.parse_args()
    ref=Elf(apk_lib(args.apk))
    fixture=Elf(args.fixture.read_bytes())
    cases=(
        ("14onPracticeModeEv",False,([("toggle",1),"resume","remove"],False)),
        ("12onNormalModeEv",False,([("toggle",0),"resume","remove"],False)),
        ("8onResumeEv",False,(["resume","remove"],False)),
        ("9onRestartEv",False,(["resume","reset","remove"],False)),
        ("11onAutoCheckEv",False,([("setAuto",1)],True)),
        ("11onAutoCheckEv",True,([("setAuto",0)],False)),
    )
    for name,auto,expected in cases:
        original=PauseTrial(ref,None)
        rebuilt=PauseTrial(ref,fixture)
        original.auto=rebuilt.auto=auto
        actual=original.invoke(name),rebuilt.invoke(name)
        assert actual[0]==actual[1]==expected,(name,actual,expected)
    print(f"PASS {len(cases)} ARM practice pause overlay control differential cases")


if __name__=="__main__":
    main()
