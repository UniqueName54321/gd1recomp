"""Exercise the pinned ARM completion path and optional rebuilt overlays.

The scheduler replays Cocos callback objects in action order; its timestamps are
synthetic durations, not measured Android timing. It records draw, audio, UI
and persistence calls without rendering or writing user progress.
The separate UI and persistence harnesses exercise those implementations.
"""
import argparse
import heapq
from itertools import zip_longest
import math
from pathlib import Path

from unicorn.arm_const import UC_ARM_REG_LR, UC_ARM_REG_PC, UC_ARM_REG_SP
from check_init import InitTrial, ROOT, LEVEL, GM, VIEW, BASE, REGS, MASK, u, f
from elf32 import Elf, apk_lib

PORTAL = "_ZN15EndPortalObject13triggerObjectEv"
COMPLETE = "_ZN9PlayLayer13levelCompleteEv"
EFFECT = "_ZN9PlayLayer18showCompleteEffectEv"
TEXT = "_ZN9PlayLayer16showCompleteTextEv"
END = "_ZN9PlayLayer12showEndLayerEv"
FIREWORK = "_ZN9PlayLayer13spawnFireworkEv"
CIRCLE = "_ZN9PlayLayer11spawnCircleEv"
SHAKE = "_ZN9PlayLayer11shakeCameraEf"
STOP_SHAKE = "_ZN9PlayLayer15stopCameraShakeEv"
LOCK = "_ZN12PlayerObject10lockPlayerEv"
REMOVE = "_ZN7cocos2d6CCNode18removeMeAndCleanupEv"
SYMBOLS = {PORTAL, COMPLETE, EFFECT, TEXT, END, CIRCLE, FIREWORK, SHAKE, STOP_SHAKE, LOCK}
SOUND, STATS = BASE+0xa000, BASE+0xb000
CALLS = {
    "_ZN7cocos2d5CCLogEPKcz":"log",
    "_ZN7UILayer11disableMenuEv":"disableMenu",
    "_ZN12PlayerObject17toggleGhostEffectE9GhostType":"ghost",
    "_ZN12PlayerObject13releaseButtonE12PlayerButton":"releaseButton",
    "_ZN12PlayerObject18deactivateParticleEv":"deactivateParticle",
    "_ZN7cocos2d6CCNode15stopActionByTagEi":"stopTag",
    "_ZN11GJGameLevel14savePercentageEib":"save",
    "_ZN11GameManager24reportPercentageForLevelEiib":"report",
    "_ZN16GameStatsManager11sharedStateEv":"statsManager",
    "_ZN16GameStatsManager14completedLevelEib":"completedLevel",
    "_ZN16GameSoundManager13sharedManagerEv":"soundManager",
    "_ZN16GameSoundManager10playEffectEPKcfff":"sound",
    "_ZN12CCCircleWave6createEfffb":"wave",
    "_ZN12CCLightFlash6createEv":"flashCreate",
    "_ZN7cocos2d10CCBezierTo6createEfRKNS_15_ccBezierConfigE":"bezier",
    "_ZN7cocos2d8CCEaseIn6createEPNS_16CCActionIntervalEf":"ease",
    "_ZN7cocos2d10CCRotateBy6createEff":"rotateBy",
    "_ZN7cocos2d9CCScaleTo6createEff":"scaleTo",
    "_ZN7cocos2d9CCScaleTo6createEfff":"scaleXY",
    "_ZN7cocos2d16CCEaseElasticOut6createEPNS_16CCActionIntervalEf":"ease",
    "_ZN7cocos2d6CCHide6createEv":"hide",
    "_ZN7cocos2d6CCNode18removeMeAndCleanupEv":"remove",
    "_ZN13EndLevelLayer6createEv":"endFactory",
}
CALLBACKS={PORTAL:"portal",COMPLETE:"complete",TEXT:"text",END:"end",CIRCLE:"circle",FIREWORK:"firework",
           STOP_SHAKE:"stopShake",EFFECT:"effect",REMOVE:"remove"}
NODE_SLOTS={0x48:"getPosition",0x4c:"position",0xf0:"addChild",0x130:"getColor",
            0x150:"setScale",0x3c:"scaleX",0x44:"scaleY",0x74:"visible",0x8c:"parent"}

class Trial(InitTrial):
    def __init__(self, ref, case, fixtures):
        super().__init__(ref, {"viewport":(480.0,320.0),"random":case.get("random",73)}, fixtures)
        self.case.update(case)
        self.extra={}
        self.slot_next=BASE+0x9f000
        self.event_nodes=0
        self.queue=[]
        self.now=0.0
        self.actions={}
        self.entered=set()
        self.symbol_at={}
        for sym in SYMBOLS:
            native=self.ref[sym][1]
            self.custom.pop(native&~1,None)
            start=self.code.setdefault(sym,native)
            self.symbol_at[start&~1]=sym
        self.code[REMOVE]=self.ref[REMOVE][1]
        self.callbacks={self.ref[sym][1]:sym for sym in CALLBACKS}
        self.callbacks.update((self.code[sym],sym) for sym in CALLBACKS)
        for sym,tag in CALLS.items():
            self.extra[self.ref[sym][1]&~1]=tag
        self.extra.update({0x3f0e2c:"sqrtf",0x185054:"flashPlay",0x222e34:"pointAdd",
                           0x192970:"pointAdd",0x223bc8:"bezierCtor",0x223bf4:"ignore"})
        self.names.update({SOUND:"sound-manager",STATS:"stats-manager"})
        portal=case["portal"]
        self.player=self.node("player",(portal[0]-55.0,100.0))
        self.w(self.player+0x414,1)
        self.portal=self.node("portal",portal)
        self.ui=self.node("ui")
        self.game_layer=self.node("game-layer")
        self.w(ROOT+0x14c,self.portal)
        self.w(ROOT+0x1e8,self.ui)
        self.w(ROOT+0x1ec,self.player)
        self.w(ROOT+0x1f0,LEVEL)
        self.w(ROOT+0x220,self.game_layer)
        self.byte(ROOT+0x214,case.get("test",0))
        self.byte(ROOT+0x215,case.get("practice",0))
        self.slots(ROOT,{0x154:"getUI",0x158:"getPlayer"})
        self.slots(GM,{0x138:"getPlay",0x1b8:"firstColor",0x1c0:"secondColor"})
        self.slots(LEVEL,{0x194:"setVerified",0x1e8:"levelType",0x128:"levelId"})
        self.slots(VIEW,{0x40:"viewPhysicalWidth"})
        self.slots(ROOT,{0x8c:"parent"})
        self.rgb=self.player+0x300
        self.uc.mem_write(self.rgb,bytes((26,126,226)))

    def byte(self,address,value=None):
        if value is not None:self.uc.mem_write(address,bytes((value,)))
        else:return self.uc.mem_read(address,1)[0]

    def slots(self, node, overrides):
        # Preserve standard InitTrial slots while giving each synthetic class
        # the unique vtable entries this path actually calls.
        vt=node+0x500
        old=self.word(node)
        self.uc.mem_write(vt,bytes(self.uc.mem_read(old,0x300)))
        self.w(node,vt)
        for offset,tag in overrides.items():
            pc=self.slot_next
            self.slot_next+=2
            assert pc<BASE+0xa0000
            self.uc.mem_write(pc,b"\x70\x47")
            self.w(vt+offset,pc|1)
            self.extra[pc]=tag

    def node(self,label,point=(0.0,0.0),overrides=None):
        # Only nodes need ABI-sized objects. Action objects are compact.
        node=self.new(label)
        self.slots(node,{**NODE_SLOTS,**(overrides or {})})
        self.point(node,*point)
        return node

    def action(self,tag,duration=0.0,callbacks=()):
        address=BASE+0xa0000+self.event_nodes*4
        self.event_nodes+=1
        self.names[address]=tag
        self.actions[address]=(duration,tuple(callbacks))
        return address

    def trace_actions(self, action):
        _,callbacks=self.actions[action]
        for offset,obj,sym in callbacks:
            heapq.heappush(self.queue,(self.now+offset,self.event_nodes,obj,sym))
            self.event_nodes+=1

    def drain(self):
        count=0
        while self.queue:
            self.now,_,obj,sym=heapq.heappop(self.queue)
            count+=1
            assert count<100,"Completion callbacks did not drain"
            self.event("dispatch",CALLBACKS[sym],self.name(obj),round(self.now,6))
            self.run(sym,obj)

    def call(self,uc,pc,size,context):
        if pc in self.symbol_at:self.entered.add(self.symbol_at[pc])
        tag=self.extra.get(pc) or self.custom.get(pc)
        a,b,c,d=(uc.reg_read(r) for r in REGS)
        sp=uc.reg_read(UC_ARM_REG_SP)
        ret=a
        if tag=="callback":
            sym=self.callbacks.get(b)
            assert sym is not None and c==0,(hex(b),c)
            self.event(tag,self.name(a),CALLBACKS[sym])
            ret=self.action(tag,callbacks=((0.0,a,sym),))
        elif tag=="delay":
            self.event(tag,f(a));ret=self.action(tag,max(0.0,f(a)))
        elif tag=="sequence":
            parts=[a,b]
            for part in (c,d,*(self.word(sp+4*j) for j in range(6))):
                if part==0:break
                parts.append(part)
            else:raise AssertionError("Unterminated engine sequence")
            timer=0.0
            callbacks=[]
            for part in parts:
                length,work=self.actions[part]
                callbacks.extend((timer+offset,obj,sym) for offset,obj,sym in work)
                timer+=length
            self.event(tag,tuple(self.name(part) for part in parts))
            ret=self.action(tag,timer,callbacks)
        elif tag=="runAction":
            self.event(tag,self.name(a),self.name(b));self.trace_actions(b)
        elif tag in ("ease",):
            length,callbacks=self.actions[a]
            self.event(tag,self.name(a),f(b));ret=self.action(tag,length,callbacks)
        elif tag in ("bezier","rotateBy","scaleTo","scaleXY","hide"):
            args= (tuple(self.xy(b+j*32) for j in range(3)) if tag=="bezier" else
                   () if tag=="hide" else (f(b),f(c)) if tag=="scaleXY" else (f(b),))
            self.event(tag,f(a),args) if tag!="hide" else self.event(tag)
            ret=self.action(tag,0.0 if tag=="hide" else f(a))
        elif tag=="bezierCtor":
            for j in range(3):self.point(a+32*j,0.0,0.0)
        elif tag=="pointAdd": self.point(a,*(x+y for x,y in zip(self.xy(b),self.xy(c))))
        elif tag=="sqrtf":ret=u(math.sqrt(f(a)))
        elif tag=="getPlay":ret=ROOT
        elif tag=="getUI":ret=self.ui
        elif tag=="getPlayer":ret=self.player
        elif tag=="getPosition":ret=a
        elif tag=="getColor":ret=self.rgb
        elif tag in ("firstColor","secondColor"):ret=7 if tag=="firstColor" else 11
        elif tag=="parent":ret=self.game_layer
        elif tag=="viewPhysicalWidth":ret=u(self.case["viewport"][0])
        elif tag=="colorForIdx":
            assert a==GM and b in (7,11),(a,b)
            ret={7:0x114488,11:0x995522}[b]
        elif tag=="statsManager":ret=STATS
        elif tag=="soundManager":ret=SOUND
        elif tag=="levelType":ret=self.case.get("type",1)
        elif tag=="levelId":ret=8123
        elif tag=="setVerified":self.event(tag,b)
        elif tag=="save":self.event(tag,b,c)
        elif tag=="report":self.event(tag,b,c,d)
        elif tag=="completedLevel":self.event(tag,b,c)
        elif tag=="disableMenu":self.event(tag,self.name(a))
        elif tag in ("ghost","stopTag","releaseButton"):self.event(tag,self.name(a),b)
        elif tag=="deactivateParticle":self.event(tag,self.name(a))
        elif tag=="log":self.event(tag,self.string(a))
        elif tag=="sound":self.event(tag,self.string(b),f(c),f(d),f(self.word(sp)))
        elif tag=="wave":
            self.event(tag,f(a),f(b),f(c),d)
            ret=self.node("wave",overrides={0x15c:"lineWidth",0x144:"waveColor",
                                           0x14c:"position",0x154:"waveFlag"})
        elif tag in ("waveColor","lineWidth","waveFlag","flashCount"):
            self.event(tag,self.name(a),b)
        elif tag=="position":
            self.point(a,*self.xy(b));self.event(tag,self.name(a),*self.xy(b))
        elif tag=="setScale":self.event(tag,self.name(a),f(b))
        elif tag=="flashCreate":ret=self.node("flash",overrides={0x134:"flashCount"})
        elif tag=="flashPlay":
            scalars=tuple(f(self.word(sp+4*j)) for j in range(13))
            count,fade,offset=(self.word(sp+4*j) for j in (13,14,15))
            self.event(tag,self.xy(b),c&0xffffff,f(d),scalars,count,fade,offset,f(self.word(sp+64)))
        elif tag=="frame":
            self.event(tag,self.string(a))
            ret=self.node("completion-banner")
        elif tag=="particle":
            self.event(tag,self.string(a))
            ret=self.node("completion-particle",overrides={0x280:"autoRemove",0x210:"startColor",
                                                           0x220:"endColor"})
        elif tag=="autoRemove":self.event(tag,self.name(a),b)
        elif tag in ("startColor","endColor"):
            self.event(tag,self.name(a),bytes(uc.mem_read(b,16)))
        elif tag=="remove":self.event(tag,self.name(a))
        elif tag=="endFactory":
            self.event(tag)
            ret=self.node("end-layer",overrides={0x190:"showLayer"})
        elif tag=="showLayer":self.event(tag,self.name(a),b)
        else:return super().call(uc,pc,size,context)
        uc.reg_write(REGS[0],ret&MASK)
        uc.reg_write(UC_ARM_REG_PC,uc.reg_read(UC_ARM_REG_LR))

    def execute(self):
        original=tuple(self.events)
        repeats=self.case.get("repeats",1)
        portal_x, portal_y=self.case["portal"]
        for _ in range(repeats):
            self.run(PORTAL,self.portal)
            assert self.byte(self.player+0x415)==1 and self.byte(self.player+0x414)==0
            assert self.queue and self.queue[0][3]==COMPLETE
            # The trigger locks input and schedules completion, but does not
            # set the completion flag until the target callback actually runs.
            assert self.byte(ROOT+0x1e0)==int(bool(original))
            self.drain()
            assert self.byte(ROOT+0x1e0)==1 and not self.queue
            original=tuple(self.events)
        # Exact repeat count is deliberate: an artificial direct retrigger
        # schedules again; this harness does not assume an in-game spawning
        # system delivers the portal twice or that real persistence repeats.
        for tag in ("disableMenu","bezier","rotateBy","endFactory","showLayer","remove"):
            assert sum(e[0]==tag for e in self.events)==repeats,(tag,self.events)
        assert self.events.count(("bezier",1.0,((portal_x+50,portal_y-20),
                       (portal_x-55,100.0),(portal_x-15,portal_y+150))))==repeats
        assert self.events.count(("showLayer","end-layer",0))==repeats
        assert self.events.count(("addChild","root","end-layer",100))==repeats
        assert self.events.index(("disableMenu","ui")) < self.events.index(("releaseButton","player",1))
        assert self.events.index(("addChild","root","end-layer",100)) < self.events.index(("showLayer","end-layer",0))
        assert self.events.count(("position","wave",portal_x,portal_y))>=repeats
        progress=[e for e in self.events if e[0] in ("setVerified","save","report","completedLevel")]
        assert progress==self.case["progress"]*repeats,progress
        practice=bool(self.case.get("practice"))
        frame="GJ_practiceComplete_001.png" if practice else "GJ_levelComplete_001.png"
        assert [e for e in self.events if e[0]=="frame"]==[("frame",frame)]*repeats
        sounds=[e for e in self.events if e[0]=="sound"]
        flashes=[e for e in self.events if e[0]=="flashPlay"]
        assert sounds==([] if practice else [("sound","endStart_02.ogg",1.0,0.0,1.0)]*repeats),sounds
        assert [e[1] for e in flashes]==([] if practice else [(portal_x+30,portal_y)]*repeats),flashes
        expected={"complete":repeats,"text":repeats,"end":repeats,"remove":repeats,
                  "circle":repeats*(5 if practice else 10),
                  "firework":repeats*(0 if practice else 10),
                  "stopShake":repeats*(0 if practice else 1)}
        for tag,n in expected.items():
            assert sum(e[0]=="dispatch" and e[1]==tag for e in self.events)==n,(tag,n)
        end_order=[(e[1],e[3]) for e in self.events
                   if e[0]=="dispatch" and e[1] in ("complete","text","end")]
        elapsed=1.1 if practice else 2.95
        assert end_order[:3]==[("complete",1.0),("text",elapsed),("end",elapsed+1.5)],end_order
        return tuple(self.events)


ONLINE=[("setVerified",1),("save",100,0),("report",8123,100,0),("completedLevel",8123,0)]
CASES=[
    dict(name="online finish locks, records 100%, and displays results",portal=(1034.,225.),progress=ONLINE),
    dict(name="empty geometry still supports completion at viewport-derived portal",
         empty=True,portal=(780.,225.),type=2,progress=[("setVerified",1),("save",100,0)]),
    dict(name="repeated direct trigger replays the observed finish sequence",
         portal=(1268.,255.),random=0x6a55aa01,repeats=2,progress=ONLINE),
    dict(name="practice records practice percentage but skips normal stats and fireworks",
         portal=(1150.,260.),practice=1,
         progress=[("setVerified",1),("save",100,1),("report",8123,100,1)]),
    dict(name="start marker skips verification, percentage and stats", portal=(1034.,225.),test=1,progress=[]),
    dict(name="built-in level records a local completion without online report", portal=(1034.,225.),
         type=0,progress=[("setVerified",1),("save",100,0),("completedLevel",8123,1)]),
]


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("apk",type=Path)
    parser.add_argument("--fixture",type=Path,action="append",default=[])
    parser.add_argument("--trace",action="store_true")
    args=parser.parse_args()
    ref=Elf(apk_lib(args.apk))
    fixtures=[]
    seen=set()
    for path in args.fixture:
        fixture=Elf(path.read_bytes())
        selected={s[0] for s in fixture.symbols(".symtab") if s[0] in SYMBOLS and s[2]>0
                  and fixture.sections[s[4]][1]!=8}
        if not selected:parser.error(f"no completion targets in {path}")
        if selected&seen:parser.error(f"duplicate completion bodies in {path}: {selected&seen}")
        seen|=selected
        fixtures.append((fixture,selected))
    passed=0
    for case in CASES:
        if case.get("empty"):
            # The scene test owns parser matching. Read the original scene's
            # empty-input output here to ground the downstream geometry.
            from check_scene import SceneTrial
            _,scene=SceneTrial(ref,{"line":""}).run_scene()
            assert scene["endObject"] and not scene["master"] and scene["spawns"]==["end"]
            assert scene["end"]==case["portal"][0]
        original=Trial(ref,case,()).execute()
        if args.trace:
            for event in original:print(event)
        rebuilt=set()
        if fixtures:
            candidate=Trial(ref,case,fixtures)
            actual=candidate.execute()
            for idx,(expected,result) in enumerate(zip_longest(original,actual)):
                assert expected==result,(case["name"],idx,expected,result)
            rebuilt=candidate.entered&candidate.overlaid
        gate={PORTAL,COMPLETE,TEXT,END}
        if not case.get("practice"):gate.add(EFFECT)
        comparable=gate<=rebuilt
        passed+=comparable
        detail=", ".join(sorted(rebuilt))
        print(f"PASS {case['name']}: {len(original)} events "
              f"[{'differential: '+detail if comparable else 'oracle-only core; rebuilt: '+(detail or 'none')}]")
    print(f"PASS {passed} ARM completion differential and {len(CASES)-passed} oracle-only cases")


if __name__=="__main__":main()
