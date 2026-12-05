"""ARM practice-mode integration with original and rebuilt checkpoint bodies.

Cocos nodes, arrays, particles, audio, and UI are deterministic engine doubles.
The real ARM checkpoint path creates, saves, links, and restores each snapshot;
the harness does not seed artificial checkpoint getters or restoration values.
"""
import argparse
import math
from itertools import zip_longest
from pathlib import Path
from struct import pack, unpack

from unicorn.arm_const import UC_ARM_REG_LR, UC_ARM_REG_PC
from check_lifecycle import (
    LifecycleTrial, BASE_CASE, ROOT, REGS, BASE, DEATH, RESET,
    PLAYER_DEATH, CHECKPOINT, PLAYER_CHECKPOINT, PRACTICE, REMOVE_CP, FLIP,
    LifecycleSymbols, f, u,
)
from elf32 import Elf, apk_lib

MAKE = "_ZN9PlayLayer16createCheckpointEv"
MARK = "_ZN9PlayLayer14markCheckpointEv"
STORE = "_ZN9PlayLayer15storeCheckpointEP16CheckpointObject"
GET = "_ZN9PlayLayer17getLastCheckpointEv"
FACTORY = "_ZN16CheckpointObject6createEv"
SAVE = "_ZN12PlayerObject16saveToCheckpointEP16CheckpointObject"
GEM = "_ZN16CheckpointObject9getObjectEv"
TRY = "_ZN12PlayerObject18tryPlaceCheckpointEv"
PENDING = "_ZN12PlayerObject23removePendingCheckpointEv"
ADDTO = "_ZN9PlayLayer12addToSectionEP10GameObject"
RMFROM = "_ZN9PlayLayer23removeObjectFromSectionEP10GameObject"
SECTION = "_ZN9PlayLayer13sectionForPosEN7cocos2d7CCPointE"
COMPLETE = "_ZN9PlayLayer13levelCompleteEv"
ENTER = "_ZN9PlayLayer20setActiveEnterEffectE11EnterEffect"
VISUAL_CALLBACKS = {
    "_ZN9PlayLayer11spawnCircleEv":"spawnCircle",
    "_ZN9PlayLayer16showCompleteTextEv":"showCompleteText",
}
CORE = {MAKE,MARK,STORE,GET,FACTORY,SAVE,GEM,TRY,PENDING,ADDTO,RMFROM,SECTION,COMPLETE,ENTER}
BOUNDARY = {
    "_ZN7cocos2d6CCNodeC2Ev":"baseNodeCtor",
    "_ZN7cocos2d7CCArray12removeObjectEPNS_8CCObjectEb":"arrayRemove",
    "_ZN10GameObject6createEPKc":"createGem",
    "_ZN10GameObject11customSetupEv":"setupGem",
    "_ZN7cocos2d5CCLogEPKcz":"log",
    "_ZN16GameStatsManager14completedLevelEib":"completedLevel",
    "_ZN9PlayLayer18showCompleteEffectEv":"completeEffect",
}

class PracticeTrial(LifecycleTrial):
    def __init__(self, ref, case, fixtures):
        super().__init__(ref,{**BASE_CASE,**case}, fixtures)
        self.extras={}
        self.gems=set()
        self.snapshots=set()
        self.visit={}
        self.called=set()
        self.capture_callbacks=[]
        self.clock=12.0
        for sym in CORE|LifecycleSymbols:
            self.code.setdefault(sym,self.ref[sym][1])
            self.visit[self.code[sym]&~1]=sym
        for real in (GEM,PENDING,RMFROM,ENTER):
            self.custom.pop(self.ref[real][1]&~1,None)
        for sym,tag in BOUNDARY.items():
            self.extras[self.ref[sym][1]&~1]=tag
        self.extras.update({0x3f0f34:"floorf",0x1b1f6c:"clock"})
        for kind,slots in (
            ("node",{0x160:"cameraPos",0x168:"isPractice"}),
            ("life-object",{0x48:"getPosition"}),
            ("wave",{0x15c:"lineWidth"}),
            ("gm",{0x1c8:"autoCP"}),
            ("level",{0x194:"verified"}),
        ):
            for off,tag in slots.items():self.vhook(kind,off,tag)
        self.slotmap["gem"]=BASE+0x7dc00
        for off,tag in {
            0x48:"gemPos",0x1c0:"activateGem",0x1d4:"gemStart",
            0x210:"getSection",0x214:"setSection",0x21c:"getStart",
            0x274:"setKey",0x298:"gemParent",
        }.items():self.vhook("gem",off,tag)

    def prepare(self):
        super().prepare()
        self.sections=self.named_array(self.word(ROOT+0x188))
        self.array=self.word(ROOT+0x150)
        self.portal=self.new("flight portal","life-object")
        self.point(self.portal+0x650,400.0,110.0)

    def call(self, uc, pc, size, ctx):
        if pc in self.visit:self.called.add(self.visit[pc])
        tag=self.extras.get(pc) or self.custom.get(pc)
        a,b,c,d=(uc.reg_read(r) for r in REGS)
        ret=a
        if self.lifecycle and pc==self.code[ENTER]&~1:self.event("setEnterEffect",b)
        if tag=="allocate" and self.lifecycle:
            assert a==392,a
            ret=self.new("checkpoint-%d"%(len(self.snapshots)+1))
            self.snapshots.add(ret)
            self.event("allocCheckpoint",self.name(ret))
        elif tag=="baseNodeCtor" and a in self.snapshots:pass
        elif tag=="arrayRemove":
            assert c==1
            present=b in self.arrays[a]
            if present:self.arrays[a].remove(b)
            self.sync_array(a)
            self.event(tag,self.name(a),self.name(b),present)
        elif tag=="createGem":
            name=self.string(a);self.event(tag,name)
            ret=self.new("gem-%d"%(len(self.gems)+1),"gem")
            self.gems.add(ret)
        elif tag=="setupGem":self.event(tag,self.name(a))
        elif tag in ("gemStart","gemPos","getStart"):
            if tag=="gemStart":
                self.point(a+0x650,*self.xy(b));self.event(tag,self.name(a),*self.xy(b))
            elif tag=="getStart":self.point(a,*self.xy(b+0x650))
            else:ret=a+0x650
        elif tag=="getSection":ret=self.word(a+0x700)
        elif tag=="setSection":self.w(a+0x700,b);self.event(tag,self.name(a),b)
        elif tag=="setKey":self.event(tag,self.name(a),b)
        elif tag=="gemParent":self.event(tag,self.name(a),self.name(b))
        elif tag=="activateGem":self.event(tag,self.name(a))
        elif tag=="floorf":ret=u(float(math.floor(f(a))))
        elif tag=="lineWidth":self.event(tag,self.name(a),b)
        elif tag=="clock":ret=u(self.clock)
        elif tag=="cameraPos":self.point(a,*self.xy(ROOT+0x1f4))
        elif tag=="isPractice":ret=self.flag(ROOT,0x215)
        elif tag=="autoCP":ret=self.case.get("auto",1)
        elif tag in ("verified","completedLevel"):self.event(tag,b,c) if tag=="completedLevel" else self.event(tag,b)
        elif tag=="log":self.event(tag,self.string(a))
        elif tag=="completeEffect":self.event(tag,self.name(a))
        elif tag=="callback" and b in {self.ref[n][1] for n in VISUAL_CALLBACKS}:
            n=next(n for n in VISUAL_CALLBACKS if self.ref[n][1]==b)
            self.capture_callbacks.append(n)
            self.event("completionCallback",VISUAL_CALLBACKS[n]);ret=self.new("callback")
        else:return super().call(uc,pc,size,ctx)
        uc.reg_write(REGS[0],ret&0xffffffff)
        uc.reg_write(UC_ARM_REG_PC,uc.reg_read(UC_ARM_REG_LR))

    def seed(self,xy,camera,velocity,gravity=0,ship=0,effect=0):
        self.point(self.player+0x650,*xy)
        self.point(ROOT+0x1f4,*camera)
        self.w(ROOT+0x224,0x112230+effect)
        self.w(ROOT+0x1c8,0x448890+effect)
        self.w(ROOT+0x154,effect)
        self.uc.mem_write(self.player+0x368,pack("<d",velocity))
        for off,val in ((0x352,1),(0x3cd,gravity),(0x3cc,ship)):
            self.flag(self.player,off,val)
        self.w(self.player+0x31c,2)
        self.w(self.player+0x43c,self.portal if ship else 0)

    def mark(self):
        self.run(MARK,ROOT)
        ret=self.run(GET,ROOT)
        assert ret==self.arrays[self.array][-1]
        gem=self.run(GEM,ret)
        assert gem in self.gems
        return ret,gem

    def stack_names(self):
        return tuple(self.name(x) for x in self.arrays[self.array])

    def reset(self):
        self.reset_event_start=len(self.events)
        self.run(RESET,ROOT)
        assert not self.flag(ROOT,0x1b4) and not self.flag(self.player,0x3ce)

    def state(self):
        return (self.xy(self.player+0x650),self.xy(ROOT+0x1f4),
                unpack("<d",self.uc.mem_read(self.player+0x368,8))[0],
                self.flag(self.player,0x3cd),self.flag(self.player,0x3cc),
                self.word(ROOT+0x154),self.flag(self.player,0x352))

    def assert_restored(self, state):
        assert self.state()==state,(self.state(),state)
        pos,_,_,_,ship,effect,_=state
        events=self.events[self.reset_event_start:]
        required=[("position","player",*pos),("fly","player",ship),("ghost","player",2)]
        if ship:required.append(("switchToFly","root","flight portal",1))
        required.extend([("resetStreak","player"),
                         ("tintBackground","root",0x112230+effect,0.0),
                         ("tintGround","root",0x448890+effect,0.0),
                         ("setEnterEffect",effect),("camera","root",0.0),("visibility","root")])
        i=0
        for event in required:
            i=events.index(event,i)+1
        self.event("restored",state)

    def execute(self):
        self.prepare()
        self.run(PRACTICE,ROOT,1)
        assert self.flag(ROOT,0x215)==1
        assert self.run(GET,ROOT)==0
        self.run(REMOVE_CP,ROOT)  # Empty removal must be a no-op.
        self.seed((125,155),(50,45),-2.25,effect=2)
        kind=self.case["kind"]
        if kind in ("cube_auto","auto_disabled"):
            self.flag(self.player,0x355,1)
            self.run(TRY,self.player)
            expected=() if kind=="auto_disabled" else ("checkpoint-1",)
            assert self.stack_names()==expected
            if expected:
                # Signed delta is strictly greater than 600; the requested
                # flag is consumed even when the distance vetoes the mark.
                for x,n in ((725,1),(726,2)):
                    self.seed((x,155),(50,45),-2.25,effect=2)
                    self.flag(self.player,0x355,1)
                    self.run(TRY,self.player)
                    assert len(self.arrays[self.array])==n
                    assert self.flag(self.player,0x355)==0
        elif kind in ("ship_auto","ship_pending_death"):
            old,_=self.mark()
            self.seed((726,190),(125,75),6.,gravity=1,ship=1,effect=3)
            self.run(TRY,self.player)
            pending=self.word(self.player+0x388)
            assert pending and pending!=old
            assert self.stack_names()==("checkpoint-1",)
            if kind=="ship_pending_death":
                self.run(DEATH,ROOT)
                assert self.word(self.player+0x388)==pending and self.run(GET,ROOT)==old
                assert self.callback and self.callback[1] in (self.ref[RESET][1],self.code[RESET])
                self.event("fireRespawn")
                self.reset()
                assert not self.word(self.player+0x388) and self.owner[self.name(pending)]==0
                assert ("release",self.name(pending)) in self.events
                self.assert_restored(((125.,155.),(50.,45.),-2.25,0,0,2,1))
            else:
                for x,committed in ((1326,False),(1327,True)):
                    self.seed((x,195),(140,80),-12.,ship=1)
                    self.run(TRY,self.player)
                    assert (self.word(self.player+0x388)==0)==committed
                    assert (len(self.arrays[self.array])==2)==committed
                assert self.run(GET,ROOT)==pending
                assert self.owner[self.name(pending)]==0
                marker=self.run(GEM,pending)
                assert all(marker not in self.arrays[s] for s in self.arrays[self.sections])
                self.reset()
                self.assert_restored(((726.,190.),(125.,75.),3.,1,1,3,1))
        else:
            first,first_gem=self.mark()
            self.seed((425,190),(125,75),6.,gravity=1,ship=1,effect=3)
            second,second_gem=self.mark()
            assert first!=second and first_gem!=second_gem
            assert self.arrays[self.array]==[first,second]
            assert self.arrays[self.arrays[self.sections][1]]==[first_gem]
            assert self.arrays[self.arrays[self.sections][4]]==[second_gem]
            self.seed((525,195),(140,80),-1.)
            if kind=="restore":
                self.reset()
                self.assert_restored(((425.,190.),(125.,75.),3.,1,1,3,1))
                assert ("switchToFly","root","flight portal",1) in self.events
                self.run(REMOVE_CP,ROOT)
                assert self.run(GET,ROOT)==first
                self.reset()
                self.assert_restored(((125.,155.),(50.,45.),-2.25,0,0,2,1))
            elif kind=="deaths":
                for j in range(2):
                    self.seed((525+10*j,195),(140,80),-1.)
                    self.run(DEATH,ROOT)
                    assert self.flag(self.player,0x3ce)==1
                    assert self.callback and self.callback[1] in (self.ref[RESET][1],self.code[RESET])
                    count=len(self.snapshots)
                    self.run(MARK,ROOT)
                    assert len(self.snapshots)==count,"dead player created a checkpoint"
                    self.event("fireRespawn")
                    self.reset()
                    self.assert_restored(((425.,190.),(125.,75.),3.,1,1,3,1))
                    assert self.run(GET,ROOT)==second
                assert self.word(ROOT+0x248)==2
                assert self.events.count(("labelText","Attempt 2"))==1
            elif kind=="finish":
                # levelComplete also needs an endpoint for its circle. This
                # synthetic endpoint is a rendering boundary, not a trigger.
                self.w(ROOT+0x14c,self.portal)
                self.run(COMPLETE,ROOT)
                assert self.flag(ROOT,0x1e0)==1
                assert ("savePercentage","level",100,1) in self.events
                assert ("reportPercentage","gm",5,100,1) in self.events
                assert not any(e[0] in ("completedLevel","completeEffect") for e in self.events)
                assert self.capture_callbacks==[next(n for n,v in VISUAL_CALLBACKS.items()
                                                     if v=="spawnCircle")]*5+[
                    next(n for n,v in VISUAL_CALLBACKS.items() if v=="showCompleteText")]
                assert self.arrays[self.array]==[first,second]
            elif kind=="switch":
                self.run(PRACTICE,ROOT,1)
                assert self.arrays[self.array]==[first,second]
            else:raise AssertionError(kind)
        before=self.stack_names()
        if kind!="finish":
            self.run(PRACTICE,ROOT,0)
            assert not self.flag(ROOT,0x215) and self.run(GET,ROOT)==0
            assert not any(self.arrays[s] for s in self.arrays[self.sections])
            assert ("checkpointsMenu","ui",0) in self.events and ("playMusic","track-2.ogg",0) in self.events
            if kind=="switch":
                deleted=[e[1] for e in self.events if e[0]=="removeArrayLast"]
                assert tuple(deleted)==tuple(reversed(before)),deleted
                self.run(PRACTICE,ROOT,1)
                assert self.run(GET,ROOT)==0
        self.event("summary",before,self.stack_names(),self.flag(ROOT,0x215))
        return tuple(self.events)


COMMON={PRACTICE,GET,REMOVE_CP}
MANUAL={MARK,MAKE,FACTORY,STORE,SAVE,GEM}
RESTORE={RESET,CHECKPOINT,PLAYER_CHECKPOINT,FLIP}
CASES=[
    ("consecutive marks restore newest, then earlier cube after LIFO delete",{"kind":"restore"},COMMON|MANUAL|RESTORE),
    ("two deaths and delayed resets retain the newest practice checkpoint",{"kind":"deaths"},
     COMMON|MANUAL|RESTORE|{DEATH,PLAYER_DEATH}),
    ("normal/practice toggles clear checkpoints in order and restore normal music",{"kind":"switch"},COMMON|MANUAL|{RESET}),
    ("practice finish saves practice progress without discarding checkpoints",{"kind":"finish"}, {PRACTICE,GET}|MANUAL|{COMPLETE}),
    ("cube auto checkpoints require a queued request and strictly more than 600 units",{"kind":"cube_auto"},
     COMMON|MANUAL|{TRY}),
    ("disabled auto checkpoints preserve an empty stack",{"kind":"auto_disabled","auto":0},{PRACTICE,GET,TRY}),
    ("ship auto checkpoint persists original snapshot after pending-distance gate",{"kind":"ship_auto"},
     COMMON|MANUAL|RESTORE|{TRY,PENDING}),
    ("death preserves uncommitted ship snapshot until reset discards it",{"kind":"ship_pending_death"},
     COMMON|MANUAL|RESTORE|{TRY,PENDING,DEATH,PLAYER_DEATH}),
]


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("apk",type=Path)
    cli.add_argument("--fixture",type=Path,action="append",default=[])
    cli.add_argument("--trace",action="store_true")
    args=cli.parse_args()
    ref=Elf(apk_lib(args.apk))
    allow=CORE|LifecycleSymbols|{s[0] for s in ref.symbols(".dynsym")
                                  if s[0].startswith(("_ZN16CheckpointObject","_ZNK16CheckpointObject"))}
    fixtures=[]
    seen=set()
    for path in args.fixture:
        elf=Elf(path.read_bytes())
        selected={s[0] for s in elf.symbols(".symtab") if s[0] in allow and s[2]>0
                  and elf.sections[s[4]][1]!=8}
        if not selected:cli.error(f"no practice bodies in {path}")
        if seen&selected:cli.error(f"duplicate practice bodies in {path}: {seen&selected}")
        seen|=selected
        fixtures.append((elf,selected))
    matched=0
    for name,case,gate in CASES:
        original=PracticeTrial(ref,case,())
        expected=original.execute()
        assert gate<=original.called,(name,gate-original.called)
        if args.trace:
            for event in expected:print(event)
        rebuilt=set()
        if fixtures:
            candidate=PracticeTrial(ref,case,fixtures)
            actual=candidate.execute()
            for idx,(old,new) in enumerate(zip_longest(expected,actual)):
                assert old==new,(name,idx,old,new)
            rebuilt=candidate.entered
        verified=gate<=rebuilt
        matched+=verified
        label="differential" if verified else "oracle-only core"
        print(f"PASS {name}: {len(expected)} events [{label}; {len(rebuilt)} rebuilt entries executed]")
    print(f"PASS {matched} ARM practice differential and {len(CASES)-matched} oracle-only cases")


if __name__=="__main__":main()
