"""Exercise ARM auto-checkpoint policy and its frame/landing call sites.

Reuses the practice scene's deterministic Cocos doubles. The timer, checkpoint
placement and cleanup, and packed state accessors are real ARM functions.
"""
import argparse
from itertools import zip_longest
from pathlib import Path

from unicorn.arm_const import UC_ARM_REG_LR, UC_ARM_REG_PC
from check_lifecycle import ROOT, GM, REGS, u, f
from check_practice import PracticeTrial, TRY, PENDING
from elf32 import Elf, apk_lib

UPDATE = "_ZN12PlayerObject6updateEf"
HIT = "_ZN12PlayerObject9hitGroundEb"
AUTO = "_ZN11GameManager18setAutoCheckpointsEb"
STATE = "_ZN10GameObject11setStateVarEb"
GET_PORTAL = "_ZNK12PlayerObject10getPortalPEv"
SET_PORTAL = "_ZN12PlayerObject10setPortalPEN7cocos2d7CCPointE"
ROSTER = {UPDATE, HIT, TRY, PENDING, AUTO, STATE, GET_PORTAL, SET_PORTAL}

CALLS = {
    "_ZN7cocos2d6CCNode19convertToWorldSpaceERKNS_7CCPointE": "spaceTransform",
    "_ZN7cocos2d6CCNode18convertToNodeSpaceERKNS_7CCPointE": "spaceTransform",
    "_ZN7cocos2d6CCNode14getActionByTagEi": "actionQuery",
    "_ZN7cocos2d16CCParticleSystem12resumeSystemEv": "resumeParticle",
}


class PracticeStateTrial(PracticeTrial):
    def __init__(self, ref, case, fixtures):
        super().__init__(ref, case, fixtures)
        for sym in ROSTER:
            self.code.setdefault(sym, self.ref[sym][1])
            self.visit[self.code[sym]&~1]=sym
            self.custom.pop(self.ref[sym][1]&~1,None)
        for sym,tag in CALLS.items():
            self.extras[self.ref[sym][1]&~1]=tag
        self.extras[0x1b1824]="pointAdd"
        for slot,tag in ((0x48,"getPosition"),(0x8c,"checkpointParent")):
            self.vhook("particle",slot,tag)

    def call(self, uc, pc, size, ctx):
        if pc in self.visit:self.called.add(self.visit[pc])
        tag=self.extras.get(pc) or self.custom.get(pc)
        if tag in ("spaceTransform","actionQuery","pointAdd","checkpointParent","resumeParticle"):
            a,b,c,_=(uc.reg_read(r) for r in REGS)
            ret=a
            if tag=="spaceTransform":
                self.point(a,*self.xy(c))
            elif tag=="actionQuery":
                self.event(tag,self.name(a),b)
                ret=0
            elif tag=="pointAdd":
                self.point(a,*(x+y for x,y in zip(self.xy(b),self.xy(c))))
            elif tag=="checkpointParent":
                ret=self.word(ROOT+0x220)
            else:
                self.event(tag,self.name(a))
            uc.reg_write(REGS[0],ret)
            uc.reg_write(UC_ARM_REG_PC,uc.reg_read(UC_ARM_REG_LR))
            return
        if tag=="position" and self.lifecycle:
            a,b=(uc.reg_read(r) for r in REGS[:2])
            self.point(a+0x650,*self.xy(b))
        return super().call(uc,pc,size,ctx)

    def execute_aux(self, kind):
        self.prepare()
        self.seed((140.0,155.0),(35.0,24.0),0.0,ship=int(kind in ("ship-timer","dead-timer","ship-landing")))
        self.flag(ROOT,0x215,1)
        self.flag(self.player,0x355,1)
        if kind in ("no-active-layer","normal-mode"):
            if kind=="no-active-layer":
                self.current=None
            else:
                self.flag(ROOT,0x215,0)
            self.run(TRY,self.player)
            assert self.flag(self.player,0x355)==1 and not self.snapshots
        elif kind in ("ship-timer","dead-timer"):
            icon=self.new("ship-icon","life-player")
            streak=self.new("streak","life-player")
            self.point(icon+0x650,5,10)
            self.w(self.player+0x32c,icon)
            self.w(self.player+0x330,streak)
            self.w(self.player+0x38c,18 if kind=="ship-timer" else 19)
            if kind=="dead-timer":
                self.flag(self.player,0x3ce,1)
            self.run(UPDATE,self.player,u(0.0))
            assert self.word(self.player+0x38c)==19
            assert TRY not in self.called and not self.snapshots
            if kind=="ship-timer":
                self.run(UPDATE,self.player,u(0.0))
                assert self.word(self.player+0x38c)==0 and TRY in self.called
                pending=self.word(self.player+0x388)
                assert self.name(pending)=="checkpoint-1"
                assert self.owner[self.name(pending)]==1 and not self.stack_names()
        elif kind in ("cube-landing","ship-landing"):
            self.run(HIT,self.player,1)
            assert self.flag(self.player,0x414)==1 and self.flag(self.player,0x352)==1
            assert self.xy(self.player+0x418)==(140.0,155.0)
            if kind=="cube-landing":
                assert TRY in self.called and self.stack_names()==("checkpoint-1",)
                assert self.word(self.player+0x35c)==u(1.0)
            else:
                assert TRY not in self.called and not self.snapshots
        elif kind=="cleanup":
            before=len(self.events)
            self.run(PENDING,self.player)
            assert len(self.events)==before
            self.mark()
            self.seed((741.0,155.0),(35.0,24.0),0.0,ship=1)
            self.run(TRY,self.player)
            pending=self.word(self.player+0x388)
            marker=self.run("_ZN16CheckpointObject9getObjectEv",pending)
            assert self.owner[self.name(pending)]==1
            self.run(PENDING,self.player)
            assert not self.word(self.player+0x388) and self.owner[self.name(pending)]==0
            assert all(marker not in self.arrays[s] for s in self.arrays[self.sections])
            assert self.stack_names()==("checkpoint-1",)
        elif kind=="accessors":
            self.run(AUTO,GM,1)
            assert self.flag(GM,0x188)==1
            self.run(AUTO,GM,0)
            assert self.flag(GM,0x188)==0
            obj=self.new("state object")
            self.run(STATE,obj,1)
            assert self.flag(obj,0x30e)==1
            self.run(STATE,obj,0)
            assert self.flag(obj,0x30e)==0
            src,dst=self.new("source point"),self.new("result point")
            self.point(src,-35.5,101.25)
            self.run(SET_PORTAL,self.player,src)
            self.run(GET_PORTAL,dst,self.player)
            assert self.xy(self.player+0x3f0)==self.xy(dst)==(-35.5,101.25)
            self.event("portalRoundTrip",*self.xy(dst))
        else:
            raise AssertionError(kind)
        self.event("policyState",self.flag(self.player,0x355),self.word(self.player+0x38c),
                   self.name(self.word(self.player+0x388)),self.stack_names())
        return tuple(self.events)


CASES = {
    "no-active-layer": {TRY},
    "normal-mode": {TRY},
    "ship-timer": {UPDATE,TRY},
    "dead-timer": {UPDATE},
    "cube-landing": {HIT,TRY},
    "ship-landing": {HIT},
    "cleanup": {TRY,PENDING},
    "accessors": {AUTO,STATE,GET_PORTAL,SET_PORTAL},
}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("apk",type=Path)
    parser.add_argument("practice",type=Path,help="linked practice_state/gameplay.elf")
    parser.add_argument("gameplay",type=Path,help="linked gameplay.elf with update and hitGround")
    args=parser.parse_args()
    ref=Elf(apk_lib(args.apk))
    fixtures=[(Elf(args.practice.read_bytes()),ROSTER-{UPDATE,HIT}),
              (Elf(args.gameplay.read_bytes()),{UPDATE,HIT})]
    for kind,required in CASES.items():
        original=PracticeStateTrial(ref,{},())
        expected=original.execute_aux(kind)
        rebuilt=PracticeStateTrial(ref,{},fixtures)
        actual=rebuilt.execute_aux(kind)
        assert required<=original.called and required<=rebuilt.entered,(kind,required-rebuilt.entered)
        for step,(old,new) in enumerate(zip_longest(expected,actual)):
            assert old==new,(kind,step,old,new)
        print(f"PASS {kind}: {len(actual)} matching events")
    print(f"PASS {len(CASES)} ARM practice policy and tick differential cases")


if __name__=="__main__":
    main()
