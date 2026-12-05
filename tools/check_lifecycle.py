"""ARM lifecycle oracle and optional original-vs-rebuilt differential.

Both paths run the pinned game’s ARM control flow against identical synthetic
Cocos state. Hooks supply engine services and selected unlinked game effects;
they do not supply the death, respawn, checkpoint, or attempt routines tested.
"""
import argparse
from collections import Counter
from itertools import zip_longest
from pathlib import Path
from struct import pack, unpack

from unicorn.arm_const import UC_ARM_REG_PC, UC_ARM_REG_LR, UC_ARM_REG_SP
from check_init import (
    InitTrial, INIT, CREATE, DTOR, START, ROOT, LEVEL, GM, BASE, AUDIO, REGS, MASK,
    THUNK, VT, CASES as INIT_CASES, f, u,
)
from elf32 import Elf, apk_lib

DEATH="_ZN9PlayLayer13destroyPlayerEv"
PLAYER_DEATH="_ZN12PlayerObject15playerDestroyedEv"
PLAYER_RESET="_ZN12PlayerObject11resetObjectEv"
RESET="_ZN9PlayLayer10resetLevelEv"
FULL_RESET="_ZN9PlayLayer9fullResetEv"
ATTEMPTS="_ZN9PlayLayer14updateAttemptsEv"
CHECKPOINT="_ZN9PlayLayer18loadLastCheckpointEv"
PLAYER_CHECKPOINT="_ZN12PlayerObject18loadFromCheckpointEP16CheckpointObject"
PRACTICE="_ZN9PlayLayer18togglePracticeModeEb"
REMOVE_CP="_ZN9PlayLayer20removeLastCheckpointEv"
CAMERA_STOP="_ZN9PlayLayer15stopCameraShakeEv"
SORT="_Z5xCompPKvS0_"
FLIP="_ZN12PlayerObject11flipGravityEb"
FLY="_ZN12PlayerObject13toggleFlyModeEb"

LifecycleSymbols={INIT,CREATE,DTOR,START,DEATH,PLAYER_DEATH,RESET,FULL_RESET,ATTEMPTS,
                  CHECKPOINT,PLAYER_CHECKPOINT,PRACTICE,CAMERA_STOP,SORT,PLAYER_RESET,REMOVE_CP,FLIP}
SOUND=BASE+0xa000
STATS=BASE+0xb000

CALLS={
    "_ZN9PlayLayer8showHintEv":"hint",
    "_ZN7UILayer10enableMenuEv":"enableMenu",
    "_ZN7cocos2d6CCNode15stopActionByTagEi":"stopTag",
    "_ZN7cocos2d6CCNode14stopAllActionsEv":"stopAll",
    "_ZN11GJGameLevel14savePercentageEib":"savePercentage",
    "_ZN11GameManager24reportPercentageForLevelEiib":"reportPercentage",
    "_ZN16GameSoundManager13sharedManagerEv":"sounds",
    "_ZN16GameSoundManager10playEffectEPKcfff":"sound",
    "_ZN16GameStatsManager11sharedStateEv":"stats",
    "_ZN16GameStatsManager13incrementStatEPKc":"incrementStat",
    "_ZN17AudioEffectsLayer14resetAudioVarsEv":"resetAudio",
    "_ZN12PlayerObject12stopRotationEv":"stopRotation",
    "_ZN12PlayerObject18deactivateParticleEv":"deactivateParticle",
    "_ZN12PlayerObject13touchedObjectEP10GameObject":"touchedObject",
    "_ZN12PlayerObject17toggleGhostEffectE9GhostType":"ghost",
    "_ZN12PlayerObject11resetStreakEv":"resetStreak",
    "_ZN12PlayerObject16deactivateStreakEv":"deactivateStreak",
    "_ZN12PlayerObject23removePendingCheckpointEv":"clearPendingCheckpoint",
    "_ZN16CheckpointObject9getObjectEv":"checkpointGem",
    "_ZN9PlayLayer23removeObjectFromSectionEP10GameObject":"removeSectionObject",
    "_ZN10GameObject10removeGlowEv":"removeGlow",
    "_ZN7cocos2d6CCNode18removeMeAndCleanupEv":"removeNode",
    "_ZN7cocos2d7CCArray16removeLastObjectEb":"removeArrayLast",
    "_ZN7UILayer21toggleCheckpointsMenuEb":"checkpointsMenu",
    "_ZN13CocosDenshion17SimpleAudioEngine20pauseBackgroundMusicEv":"pauseMusic",
    "_ZN7cocos2d7CCBlink6createEfj":"blink",
    "_ZN7cocos2d6CCShow6createEv":"show",
    "_ZN7cocos2d8CCFadeTo6createEfh":"fade",
    "_ZN7cocos2d8CCAction6setTagEi":"actionTag",
    "_ZN7cocos2d16CCParticleSystem11resetSystemEv":"resetParticle",
    "_ZN12CCCircleWave6createEfffb":"wave",
    "_ZN7cocos2d7CCArray5countEv":"count",
    "_ZN7cocos2d7CCArray13objectAtIndexEj":"at",
    "_ZN7cocos2d7CCArray10lastObjectEv":"last",
    "_ZN7cocos2d7CCArray9addObjectEPNS_8CCObjectE":"append",
    "_ZN7cocos2d7CCArray16removeAllObjectsEv":"clearArray",
    "_ZN9PlayLayer20setActiveEnterEffectE11EnterEffect":"enterEffect",
    "_ZN9PlayLayer15switchToFlyModeEP10GameObjectb":"switchToFly",
    "_ZN7cocos2d8CCString16createWithFormatEPKcz":"format",
    "_ZNK7cocos2d8CCString10getCStringEv":"cstring",
    "_ZN13CocosDenshion17SimpleAudioEngine24isBackgroundMusicPlayingEv":"musicPlaying",
    "_ZN13CocosDenshion17SimpleAudioEngine19playBackgroundMusicEPKcb":"playMusic",
    "_ZN13CocosDenshion17SimpleAudioEngine22setBackgroundMusicTimeEf":"seekMusic",
    "_ZN13CocosDenshion17SimpleAudioEngine21resumeBackgroundMusicEv":"resumeMusic",
    "_ZN13CocosDenshion17SimpleAudioEngine21rewindBackgroundMusicEv":"rewindMusic",
    "_ZN12PlayerObject14activateStreakEv":"activateStreak",
    "_ZN12PlayerObject17spawnPortalCircleEN7cocos2d10_ccColor3BEf":"portalCircle",
    "_ZN12PlayerObject13toggleFlyModeEb":"fly",
}

class LifecycleTrial(InitTrial):
    def __init__(self, reference, case, fixtures=()):
        super().__init__(reference,case)
        self.code.update({n:self.ref[n][1] for n in LifecycleSymbols if n in self.ref})
        self.arrays={}
        self.cp={}
        self.cp_gems={}
        self.level_attempts=case.get("level_attempts",23)
        self.music=False
        self.lifecycle=False
        self.player=0
        self.entered=set()
        self.names[SOUND]="sound-manager"
        self.names[STATS]="stats-manager"
        for s,tag in CALLS.items():
            if s not in self.ref:raise AssertionError(f"Unresolved hook: {s}")
            self.custom[self.ref[s][1]&~1]=tag
        self.custom.update({0x11881c:"qsort",0x1b17a4:"deathColor4",0x1b172c:"rgb"})
        index=len(self.slotmap)
        self.extra_slots={}
        for n,slots in {
            "life-player":{0x48:"getPosition",0x4c:"position",0x74:"visible",0x130:"getColor",
                0x134:"color",0x34:"rotate",0x44:"scaleY",0x12c:"opacity",0x2a4:"isDead",0x2c8:"isLocked",0x2e0:"hasJumped",0x2e4:"hasRingJumped"},
            "life-object":{0x1b8:"objectReset",0x25c:"objectFlag",0x250:"spawnX"},
            "checkpoint":{0x128:"cpPlayer",0x130:"cpVelocity",0x138:"cpGravity",0x140:"cpFly",
                0x148:"cpCanJump",0x150:"cpGhost",0x158:"cpCamera",0x160:"cpBg",
                0x168:"cpGround",0x170:"cpEffect",0x178:"cpPortal"},
            "death-particle":{0x278:"deathParticleMode",0x280:"particleRemove",0x210:"particleStartColor",0x4c:"position"},
            "wave":{0x144:"waveColor",0x14c:"wavePosition"},
            "label":{0x150:"labelText",0x4c:"position"},
        }.items():
            self.slotmap[n]=VT+index*0x400
            for off,tag in slots.items():self.vhook(n,off,tag)
            index+=1
        for kind,slots in {
            "level":{0x128:"levelId",0x1b0:"getAttempts",0x1b4:"setAttempts",0x1e8:"levelType"},
            "gm":{0x138:"getCurrent"}, "particle":{0x280:"particleRemove",0x164:"getAngle",
                                                 0x168:"setAngle",0x174:"getGravity",0x178:"setGravity"},
            "node":{0x17c:"cleanReset",0x184:"startPos"},
        }.items():
            for off,tag in slots.items():self.vhook(kind,off,tag)
        # Test the real reset implementation even when entered from startGame
        # or the scheduled death callback; InitTrial normally spies on it.
        self.custom.pop(self.ref[RESET][1]&~1,None)
        for fixture,syms in fixtures:
            self.overlay(fixture,syms)
            for sym in syms:
                self.custom.pop(self.ref[sym][1]&~1,None)
        self.overlay_entries={self.code[s]&~1:s for s in self.overlaid}
        self.w(self.slotmap["life-player"]+0x1b8,self.ref[PLAYER_RESET][1])

    def vhook(self, kind, offset, tag):
        addr=BASE+0x9d000+len(self.extra_slots)*4
        self.extra_slots[addr]=tag
        self.custom[addr]=tag
        self.w(self.slotmap[kind]+offset,addr|1)
        self.uc.mem_write(addr,b"\x70\x47")

    def flag(self,a,offset,value=None):
        if value is None:return self.uc.mem_read(a+offset,1)[0]
        self.uc.mem_write(a+offset,bytes([value]))

    def named_array(self,address,contents=()):
        self.arrays[address]=list(contents)
        self.sync_array(address)
        return address

    def sync_array(self,address):
        elements=self.arrays[address]
        self.w(address+24,address+0x400)
        self.w(address+0x400,len(elements))
        self.w(address+0x408,address+0x500)
        for i_,item in enumerate(elements):self.w(address+0x500+i_*4,item)

    def call(self, uc, pc, size, ctx):
        if pc in self.overlay_entries:self.entered.add(self.overlay_entries[pc])
        tag=self.extra_slots.get(pc,self.custom.get(pc))
        a,b,c,d=(uc.reg_read(k) for k in REGS)
        if self.lifecycle:
            if tag=="array":
                name=f"spawn-queue-{self.uses['spawn-queue']+1}"
                self.uses['spawn-queue']+=1
                ret=self.named_array(self.new(name))
                self.event("newSpawnQueue",name)
                uc.reg_write(REGS[0],ret);uc.reg_write(UC_ARM_REG_PC,uc.reg_read(UC_ARM_REG_LR));return
            if tag=="particle":
                name=f"burst-{self.uses['burst']+1}";self.uses['burst']+=1
                self.event("deathParticle",self.string(a))
                ret=self.new(name,"death-particle")
                uc.reg_write(REGS[0],ret);uc.reg_write(UC_ARM_REG_PC,uc.reg_read(UC_ARM_REG_LR));return
            if tag=="callback":
                if a==ROOT:self.callback=(a,b,c)
                name=next((label for pointer,label in (
                    (self.ref[RESET][1],"resetLevel"),(self.code[RESET],"resetLevel"),
                    (self.ref[START][1],"startGame"),(self.ref["_ZN12PlayerObject11spawnCircleEv"][1],"spawnCircle"))
                    if b==pointer),hex(b))
                self.event(tag,self.name(a),name,c)
                ret=self.new("callback")
                uc.reg_write(REGS[0],ret);uc.reg_write(UC_ARM_REG_PC,uc.reg_read(UC_ARM_REG_LR));return
            if tag=="position" and a==self.player:
                self.point(a+0x650,*self.xy(b))
            if tag=="stopMusic":self.music=False
        if tag in ("position","visible","color","getColor","opacity","particleStartColor","scaleY","rgb") or pc not in self.extra_slots and tag not in CALLS.values() and tag not in ("qsort","deathColor4"):
            return super().call(uc,pc,size,ctx)
        ret=a
        if tag=="hint":self.event(tag)
        elif tag in ("sounds","stats"):ret=SOUND if tag=="sounds" else STATS
        elif tag=="sound":
            stack=uc.reg_read(UC_ARM_REG_SP)
            self.event(tag,self.string(b),f(c),f(d),f(self.word(stack)))
        elif tag in ("savePercentage","reportPercentage","switchToFly"):
            self.event(tag,self.name(a),self.name(b) if tag=="switchToFly" else b,c,
                       *((d,) if tag=="reportPercentage" else ()))
        elif tag=="incrementStat":self.event(tag,self.string(b))
        elif tag in ("enableMenu","stopAll","resetAudio","stopRotation","deactivateParticle",
                     "resetStreak","resetParticle","deactivateStreak","activateStreak","clearPendingCheckpoint"):
            self.event(tag,self.name(a))
        elif tag in ("stopTag","ghost","enterEffect","actionTag","particleRemove","deathParticleMode",
                     "objectFlag","checkpointsMenu"):
            self.event(tag,self.name(a),b)
        elif tag=="touchedObject":self.event(tag,self.name(a),self.name(b))
        elif tag=="checkpointGem":ret=self.cp_gems[a]
        elif tag=="removeSectionObject":self.event(tag,self.name(a),self.name(b))
        elif tag in ("removeGlow","removeNode"):self.event(tag,self.name(a))
        elif tag=="removeArrayLast":
            old=self.arrays[a].pop();self.sync_array(a)
            self.event(tag,self.name(old),b)
        elif tag=="fade":
            self.event(tag,f(a),b);ret=self.new("fade")
        elif tag=="blink":
            self.event(tag,f(a),b);ret=self.new("blink")
        elif tag=="show":ret=self.new("show")
        elif tag=="rotate":self.event(tag,self.name(a),f(b))
        elif tag=="portalCircle":self.event(tag,self.name(a),b&0xffffff,f(c))
        elif tag=="getAngle":ret=self.word(a+0x700)
        elif tag=="setAngle":
            self.w(a+0x700,b);self.event(tag,self.name(a),f(b))
        elif tag=="getGravity":ret=a+0x710
        elif tag=="setGravity":
            xy=self.xy(b);self.point(a+0x710,*xy)
            self.event(tag,self.name(a),*xy)
        elif tag=="wave":
            self.event(tag,f(a),f(b),f(c),d);ret=self.new("death-wave","wave")
        elif tag=="waveColor":self.event(tag,b&0xffffff)
        elif tag=="wavePosition":self.event(tag,*self.xy(b))
        elif tag=="deathColor4":
            self.uc.mem_write(a,pack("<ffff",*((b>>(8*k)&255)/255 for k in range(4))))
        elif tag=="count":ret=len(self.arrays[a])
        elif tag=="at":ret=self.arrays[a][b]
        elif tag=="last":ret=self.arrays[a][-1] if self.arrays[a] else 0
        elif tag=="append":
            self.arrays[a].append(b);self.sync_array(a)
            self.event(tag,self.name(a),self.name(b))
        elif tag=="clearArray":
            self.event(tag,self.name(a));self.named_array(a)
        elif tag=="qsort":
            assert c==4 and b<=24
            fn=self.ref.get(SORT)
            if fn is None or d not in (fn[1],self.code[SORT]):raise AssertionError(f"Unexpected comparator {d:#x}")
            # qsort itself is a libc double. Isolated comparator tests run
            # the actual original and rebuilt code with signed fractional X.
            a_obj=a-0x500
            names=tuple(self.name(x) for x in self.arrays[a_obj])
            self.event(tag,names)
            self.arrays[a_obj].sort(key=lambda x:int(self.xy(x+0x650)[0]))
            self.sync_array(a_obj)
        elif tag=="getPosition":ret=a+0x650
        elif tag=="isDead":ret=self.flag(a,0x3ce)
        elif tag=="isLocked":ret=self.flag(a,0x415)
        elif tag=="hasJumped":ret=self.case.get("jumped",1)
        elif tag=="hasRingJumped":ret=self.case.get("ringed",1)
        elif tag=="levelId":ret=self.case.get("id",5)
        elif tag=="levelType":ret=self.case.get("level_type",1)
        elif tag=="getAttempts":ret=self.level_attempts
        elif tag=="setAttempts":
            self.level_attempts=b;self.event(tag,b)
        elif tag=="getCurrent":ret=ROOT if self.current=="root" else 0
        elif tag=="format":
            fmt=self.string(a);assert fmt=="Attempt %i",fmt
            ret=self.reserve(fmt%b)
        elif tag=="cstring":ret=a
        elif tag=="labelText":self.event(tag,self.string(b))
        elif tag=="startPos":
            assert b==ROOT
            self.point(a,*self.xy(ROOT+0x228))
        elif tag=="cleanReset":
            assert a==ROOT
            ret=self.flag(ROOT,0x227)
        elif tag=="objectReset":self.event(tag,self.name(a))
        elif tag=="musicPlaying":ret=int(self.music)
        elif tag=="playMusic":
            self.music=True;self.event(tag,self.string(b),c)
        elif tag=="seekMusic":self.event(tag,f(b))
        elif tag in ("resumeMusic","rewindMusic","pauseMusic"):
            if tag=="pauseMusic":self.music=False
            self.event(tag)
        elif tag=="fly":
            self.event(tag,self.name(a),b)
            self.flag(a,0x3cc,b)
        elif tag=="spawnX":ret=u(self.xy(a+0x650)[0])
        elif tag.startswith("cp"):
            if tag in ("cpPlayer","cpCamera"):
                xy=self.cp[b][tag];self.point(a,*xy)
            else:ret=self.cp[a][tag]
        else:raise AssertionError(f"Unexpected lifecycle hook {tag} at {pc:#x}")
        uc.reg_write(REGS[0],ret&MASK)
        uc.reg_write(UC_ARM_REG_PC,uc.reg_read(UC_ARM_REG_LR))

    def prepare(self):
        assert self.run(INIT,ROOT,LEVEL)==1
        self.lifecycle=True
        self.events.clear()
        self.player=self.word(ROOT+0x1ec)
        self.w(self.player,self.slotmap["life-player"])
        self.w(self.word(ROOT+0x1d4),self.slotmap["label"])
        self.point(self.player+0x650,*self.case.get("death_position",(312.5,164)))
        self.w(self.player+0x410,self.word(ROOT+0x220))
        for off,name in ((0x3b0,"dust"),(0x3b4,"exhaust"),(0x3b8,"thrust"),(0x3bc,"trail"),
                         (0x3c4,"burst-a"),(0x3c8,"burst-b")):
            particle=self.new(name,"particle")
            self.w(self.player+off,particle)
            self.w(particle+0x700,u(30))
            self.point(particle+0x710,1,-2)
        for off in (0x150,0x194,0x19c):self.named_array(self.word(ROOT+off))
        self.w(ROOT+0x1cc,u(1000.0))
        self.flag(ROOT,0x214,int(self.case.get("test_mode",False)))
        self.flag(ROOT,0x215,int(self.case.get("practice",False)))
        self.flag(ROOT,0x1e1,int(self.case.get("suppress_hint",False)))
        self.flag(self.player,0x3cc,int(self.case.get("ship",False)))
        self.flag(self.player,0x3cd,int(self.case.get("flipped",False)))
        self.w(ROOT+0x248,self.case.get("attempts",0))
        self.point(ROOT+0x228,*self.case.get("reset_position",(0,105)))

    def seed_objects(self):
        coords=(300.25,-10.5,140.25)
        objs=[self.new(f"trigger-{k}","life-object") for k in range(3)]
        for obj,x in zip(objs,coords):self.point(obj+0x650,x,90)
        self.named_array(self.word(ROOT+0x194),objs)
        self.named_array(self.word(ROOT+0x19c),objs)
        return objs

    def seed_checkpoint(self,gravity=True,fly=True):
        old=self.new("previous checkpoint","checkpoint")
        cp=self.new("last checkpoint","checkpoint")
        portal=self.new("ship portal","life-object") if fly else 0
        data={"cpPlayer":(427.5,155.0),"cpCamera":(123.0,49.0),"cpVelocity":u(-2.25),
              "cpCanJump":1,"cpGravity":int(gravity),"cpFly":int(fly),"cpGhost":2,"cpPortal":portal,
              "cpBg":0x121234,"cpGround":0x565656,"cpEffect":3}
        self.cp[cp]=data
        self.cp_gems={old:self.new("previous gem","life-object"),cp:self.new("last gem","life-object")}
        self.named_array(self.word(ROOT+0x150),(old,cp))

    def run_case(self):
        if self.case.get("entry")==CREATE:
            return super().execute()
        self.prepare()
        kind=self.case["kind"]
        if kind=="guard":
            if self.case["guard"]==0x415:self.flag(self.player,0x415,1)
            else:self.flag(ROOT,0x1b4,1)
            self.run(DEATH,ROOT)
            assert not self.events,self.events
        elif kind=="death":
            if self.case.get("pending_checkpoint"):
                self.seed_checkpoint()
                self.w(self.player+0x35c,u(0.1))
            self.run(DEATH,ROOT)
            assert self.flag(ROOT,0x1b4)==self.flag(self.player,0x3ce)==1
            assert self.callback==(ROOT,self.code[RESET],0) or self.callback==(ROOT,self.ref[RESET][1],0)
            labels=[ev[0] for ev in self.events]
            assert labels.count("deathParticle")==labels.count("sound")==labels.count("runAction")-1==1
            assert labels.count("hint")==int(self.case.get("expect_hint",False)), self.events
            assert ("savePercentage","level",31,int(self.case.get("practice",False))) in self.events
            assert ("reportPercentage","gm",self.case.get("id",5),31,int(self.case.get("practice",False))) in self.events
            assert (("stopMusic","simple-audio",0) in self.events)==(not self.case.get("practice",False))
            if self.case.get("pending_checkpoint"):
                assert ("removeArrayLast","last checkpoint",1) in self.events
                assert self.word(self.player+0x35c)==0
            count=len(self.events)
            self.run(DEATH,ROOT)
            assert len(self.events)==count,"second death repeated effects"
        elif kind in ("reset","checkpoint","repeat"):
            self.seed_objects()
            if kind=="checkpoint":self.seed_checkpoint(self.case.get("restoreGravity",True),self.case.get("restoreFly",True))
            if kind=="repeat":
                self.run(DEATH,ROOT)
                assert self.callback and self.callback[1] in (self.ref[RESET][1],self.code[RESET])
                self.event("fireRespawn")
            self.run(RESET,ROOT)
            assert self.flag(ROOT,0x1b4)==0 and self.flag(self.player,0x3ce)==0
            if kind=="repeat":
                self.run(DEATH,ROOT)
                self.event("fireRespawn")
                self.run(RESET,ROOT)
            delta=2 if kind=="repeat" else 1
            assert self.word(ROOT+0x248)==self.case.get("attempts",0)+delta
            assert self.level_attempts==self.case.get("level_attempts",23)+delta
            assert tuple(self.name(x) for x in self.arrays[self.word(ROOT+0x198)])==("trigger-1","trigger-2","trigger-0")
            if kind=="checkpoint":
                assert self.xy(self.player+0x650)==(427.5,155)
                assert self.xy(ROOT+0x1f4)==(123,49)
                assert self.flag(self.player,0x3cd)==self.case.get("restoreGravity",True)
                assert self.flag(self.player,0x3cc)==self.case.get("restoreFly",True)
                velocity=unpack("<d",self.uc.mem_read(self.player+0x368,8))[0]
                assert velocity==(-1.125 if self.case.get("restoreGravity",True) else -2.25),velocity
                if self.case.get("test_mode"):
                    assert ("seekMusic",f(u(427.5/311.580108642578125))) in self.events
                else:
                    assert not any(ev[0] in ("playMusic","seekMusic","rewindMusic","resumeMusic")
                                   for ev in self.events),self.events
            else:
                assert self.xy(self.player+0x650)==self.case.get("reset_position",(0,105))
                assert not self.flag(self.player,0x3cd)
        elif kind=="sort":
            a,b=self.seed_objects()[:2]
            pa,pb=BASE+0x8100,BASE+0x8104
            self.w(pa,a);self.w(pb,b)
            for ax,bx,expected in ((-0.8,0.9,0),(1.1,-3.9,4),(-8.2,6.05,-14)):
                self.point(a+0x650,ax,90);self.point(b+0x650,bx,90)
                actual=self.run(SORT,pa,pb)
                assert actual==expected&MASK,(ax,bx,actual)
                self.event("compare",ax,bx,expected)
        elif kind=="practice":
            self.seed_objects()
            self.run(PRACTICE,ROOT,0)
            assert not self.events,"unchanged practice flag should do nothing"
            self.music=True
            self.run(PRACTICE,ROOT,1)
            assert self.flag(ROOT,0x215)==1
            assert self.events[:3]==[("checkpointsMenu","ui",1),("pauseMusic",),
                                     ("playMusic","StayInsideMe.mp3",1)],self.events
            self.seed_checkpoint()
            self.run(PRACTICE,ROOT,0)
            assert self.flag(ROOT,0x215)==0
            assert self.arrays[self.word(ROOT+0x150)]==[]
            assert [z for z in self.events if z[0]=="removeArrayLast"]==[
                ("removeArrayLast","last checkpoint",1),("removeArrayLast","previous checkpoint",1)]
            assert ("playMusic","track-2.ogg",0) in self.events
            assert self.events.count(("labelText","Attempt 1"))==1
        elif kind=="fullReset":
            self.seed_objects()
            self.run(FULL_RESET,ROOT)
            assert self.word(ROOT+0x248)==1 and self.level_attempts==24
            assert self.word(ROOT+0x24c)==0
            assert ("labelText","Attempt 1") in self.events
            assert not self.flag(ROOT,0x227)
        else:
            raise AssertionError(kind)
        self.event("final",self.flag(ROOT,0x1b4),self.flag(self.player,0x3cc),
                   self.flag(self.player,0x3cd),self.flag(self.player,0x3ce),
                   self.word(ROOT+0x248),self.level_attempts)
        self.run(DTOR,ROOT)
        assert self.current is None and not any(self.owner.values()),self.owner
        return self.events

BASE_CASE=dict(base_ok=True,parsed_settings=False,viewport=(480,320),track=2,random=0,style=1)
CASES={
    "factory init failure and ownership":dict(INIT_CASES["base init failure"],entry=CREATE),
    "locked player death guard":dict(BASE_CASE,kind="guard",guard=0x415),
    "scene death guard":dict(BASE_CASE,kind="guard",guard=0x1b4),
    "cube death with jump hint and percentage":dict(BASE_CASE,kind="death",attempts=2,id=1,jumped=0,expect_hint=True),
    "ship death in practice":dict(BASE_CASE,kind="death",attempts=3,ship=True,flipped=True,practice=True),
    "death removes its pending checkpoint":dict(BASE_CASE,kind="death",pending_checkpoint=True),
    "two death and respawn attempts":dict(BASE_CASE,kind="repeat",attempts=1),
    "fresh reset rebuilds trigger queue":dict(BASE_CASE,kind="reset",flipped=True),
    "checkpoint restores inverted ship":dict(BASE_CASE,kind="checkpoint",practice=True),
    "checkpoint restores upright cube":dict(BASE_CASE,kind="checkpoint",practice=True,flipped=True,
                                             restoreGravity=False,restoreFly=False),
    "checkpoint at start marker seeks to its X":dict(BASE_CASE,kind="checkpoint",practice=True,test_mode=True),
    "spawn comparator truncates signed coordinates":dict(BASE_CASE,kind="sort"),
    "practice enter and exit clears checkpoints":dict(BASE_CASE,kind="practice"),
    "full reset restarts local attempts":dict(BASE_CASE,kind="fullReset",attempts=8),
}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("apk",type=Path)
    parser.add_argument("--fixture",type=Path,action="append",default=[],
                        help="linked ARM ELF; repeat for each fixture with lifecycle methods")
    args=parser.parse_args()
    reference=Elf(apk_lib(args.apk))
    seen=set()
    fixtures=[]
    for path in args.fixture:
        elf=Elf(path.read_bytes())
        syms={s[0] for s in elf.symbols(".symtab") if s[0] in LifecycleSymbols and s[2]>0 and elf.sections[s[4]][1]!=8}
        if not syms:parser.error(f"no lifecycle definitions in {path}")
        if syms&seen:parser.error(f"duplicate fixture symbols: {', '.join(sorted(syms&seen))}")
        fixtures.append((elf,syms));seen.update(syms)
    cases=Counter()
    primary={"guard":{DEATH},"death":{DEATH,PLAYER_DEATH},"reset":{RESET,PLAYER_RESET},
             "checkpoint":{RESET,PLAYER_RESET},"repeat":{DEATH,PLAYER_DEATH,RESET,PLAYER_RESET},
             "sort":{SORT},"practice":{PRACTICE,RESET},"fullReset":{FULL_RESET,RESET}}
    for name,case in CASES.items():
        original=LifecycleTrial(reference,case).run_case()
        mode="oracle-only"
        if fixtures:
            trial=LifecycleTrial(reference,case,fixtures)
            rebuilt=trial.run_case()
            for j,(a,b) in enumerate(zip_longest(original,rebuilt)):
                if a!=b:raise AssertionError(f"{name}: event {j}: original={a!r}, rebuilt={b!r}")
            required={CREATE} if case.get("entry")==CREATE else primary[case["kind"]]
            if required<=trial.entered:
                mode="differential ("+", ".join(sorted(trial.entered))+")"
            elif trial.entered:
                mode="oracle-only primary; partial rebuilt ("+", ".join(sorted(trial.entered))+")"
        cases["differential" if mode.startswith("differential") else "oracle-only"]+=1
        print(f"PASS {name}: {len(original)} events [{mode}]")
    print(f"PASS {cases['differential']} ARM lifecycle differential and {cases['oracle-only']} oracle-only cases")

if __name__=="__main__":main()
