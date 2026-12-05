"""Original ARM versus rebuilt scene-view/physics differential.

Cocos nodes, arrays and render commands are synthetic. Each case requires its
primary game routine(s) to execute from a supplied ELF before it counts as
differential; original-only helpers and rendering spies are not claimed rebuilt.
"""
import argparse
from itertools import zip_longest
import math
from pathlib import Path
from struct import pack, unpack

from unicorn.arm_const import UC_ARM_REG_LR, UC_ARM_REG_PC, UC_ARM_REG_SP
from check_init import InitTrial, BASE, ROOT, REGS, MASK, f, u
from elf32 import Elf, apk_lib
from check_motion import run as run_motion

CAMERA = "_ZN9PlayLayer12updateCameraEf"
CAMERA_X = "_ZN9PlayLayer11cameraMoveXEfff"
CAMERA_Y = "_ZN9PlayLayer11cameraMoveYEfff"
MOVE_CAMERA = "_ZN9PlayLayer15moveCameraToPosEN7cocos2d7CCPointE"
SHAKE = "_ZN9PlayLayer11shakeCameraEf"
STOP_SHAKE = "_ZN9PlayLayer15stopCameraShakeEv"
VIS = "_ZN9PlayLayer16updateVisibilityEv"
RELATIVE = "_ZN9PlayLayer14getRelativeModEN7cocos2d7CCPointEfff"
ENTER = "_ZN9PlayLayer16applyEnterEffectEP10GameObject"
JUMP = "_ZN12PlayerObject10updateJumpEf"
FLIP = "_ZN12PlayerObject11flipGravityEb"
P = (480.0, 320.0)
SYMBOLS = {CAMERA, CAMERA_X, CAMERA_Y, MOVE_CAMERA, SHAKE, STOP_SHAKE, VIS, RELATIVE,
           ENTER, JUMP, FLIP}

CALLS = {
    "_ZN7cocos2d6CCRectC1Effff": "rectCtor",
    "_ZN7cocos2d7CCArray5countEv": "arrayCount",
    "_ZN7cocos2d7CCArray13objectAtIndexEj": "arrayAt",
    "_ZN7cocos2d8CCCamera12setCenterXYZEfff": "cameraCenter",
    "_ZN7cocos2d8CCCamera9setEyeXYZEfff": "cameraEye",
    "_ZN7cocos2d6CCNode15stopActionByTagEi": "stopTag",
    "_ZN7cocos2d13CCActionTween6createEfPKcff": "tween",
    "_ZN7cocos2d11CCEaseInOut6createEPNS_16CCActionIntervalEf": "ease",
    "_ZN7cocos2d8CCAction6setTagEi": "actionTag",
}
NODE_SLOTS = {0x48:"getPosition",0x64:"getCamera",0x3c:"objectScaleX",0x44:"objectScaleY",
              0x38:"readScaleX",0x50:"getPositionX",0x58:"getPositionY"}
PLAYER_SLOTS = {**NODE_SLOTS,0x29c:"flying",0x2a0:"gravityFlipped",0x2cc:"lastGroundPoint"}
OBJECT_SLOTS = {**NODE_SLOTS,0x1c0:"activate",0x1c4:"deactivate",0x20c:"objectType",
                0x150:"audio",0x1d0:"objectStart",0x278:"dontTransform",0x12c:"opacity",
                0x258:"enterType",0x25c:"setEnterType",0x238:"startScaleX",0x240:"startScaleY"}

class VisualTrial(InitTrial):
    def __init__(self, ref, case, fixtures):
        super().__init__(ref, {"viewport":case["view"],"random":73}, fixtures)
        self.case = {**self.case, **case}
        self.executed = set()
        self.entries = {}
        self.local = {}
        self.arrays = {}
        self.enter_types = {}
        self.real_points = {}
        self.visibility = {}
        self.slot_next = BASE+0x9f000
        for name in SYMBOLS:
            sym = self.ref[name]
            address = self.code.setdefault(name, sym[1])
            self.entries[address&~1] = name
            self.custom.pop(sym[1]&~1, None)
        for name, tag in CALLS.items():
            sym = self.ref.get(name)
            if sym is not None:
                self.local[sym[1]&~1] = tag
        self.local.update({0x3f0f34:"floorf",0x3f0f84:"ceilf",0x192970:"pointAdd"})
        self.player = self.node("player",case.get("player",(0.0,100.0)), PLAYER_SLOTS)
        self.w(ROOT+0x1ec,self.player)
        for off, label in ((0x158,"background"),(0x15c,"ground-tile"),(0x170,"ground-layer"),(0x174,"lower-layer"),
                           (0x178,"upper-layer"),(0x1a4,"glitter"),(0x1a8,"audio-effects"),(0x220,"level-layer")):
            node = self.node(label, slots={0x184:"audioValue"} if label=="audio-effects" else {})
            self.w(ROOT+off,node)
        self.camera = self.node("camera")
        self.w(ROOT+0x14c,self.node("end-portal",case.get("end",(5000.0,150.0))))
        self.w(ROOT+0x17c,u(256.0))
        self.w(ROOT+0x180,u(512.0))
        for off, value in ((0x20c,case.get("x",0.0)),(0x210,case.get("y",0.0)),
                           (0x13c,case.get("lower",0.0)),(0x140,case.get("floor",0.0)),
                           (0x144,case.get("ceiling",0.0))):
            self.w(ROOT+off,u(value))
        for off, value in case.get("root_bytes",{}).items(): self.byte(ROOT+off,value)
        for off, value in case.get("player_bytes",{}).items(): self.byte(self.player+off,value)
        self.w(ROOT+0x154,case.get("enter",0))

    def byte(self,address,value=None):
        if value is None: return self.uc.mem_read(address,1)[0]
        self.uc.mem_write(address,bytes([value]))

    def node(self, name, point=(0.0,0.0), slots=None):
        obj = self.new(name)
        vt = obj+0x400
        parent = self.slotmap["node"]
        self.uc.mem_write(vt,bytes(self.uc.mem_read(parent,0x300)))
        self.w(obj,vt)
        for offset,tag in {**NODE_SLOTS,**(slots or {})}.items():
            pc = self.slot_next
            self.slot_next+=2
            assert pc<BASE+0xa0000
            self.uc.mem_write(pc,b"\x70\x47")
            self.w(vt+offset,pc|1)
            self.local[pc]=tag
        self.point(obj,*point)
        self.rect(obj+0x200,(0.0,0.0,60.0,60.0))
        return obj

    def array(self,name,items):
        obj=self.new(name)
        self.arrays[obj]=list(items)
        return obj

    def call(self, uc, pc, size, context):
        if pc in self.entries: self.executed.add(self.entries[pc])
        tag=self.local.get(pc)
        if tag is None:
            # Emit and update synthetic node position here rather than merely
            # logging: later game calls observe the new position.
            if self.custom.get(pc)=="position":
                a,b=(uc.reg_read(r) for r in REGS[:2])
                self.point(a,*self.xy(b))
            return super().call(uc,pc,size,context)
        a,b,c,d=(uc.reg_read(r) for r in REGS)
        sp=uc.reg_read(UC_ARM_REG_SP)
        ret=a
        if tag=="rectCtor":
            self.rect(a,(f(b),f(c),f(d),f(self.word(sp))))
            self.event(tag,f(b),f(c),f(d),f(self.word(sp)))
        elif tag=="arrayCount": ret=len(self.arrays[a])
        elif tag=="arrayAt":
            ret=self.arrays[a][b]
            if self.name(a)=="sections": self.event(tag,b)
        elif tag=="floorf":ret=u(float(math.floor(f(a))))
        elif tag=="ceilf":ret=u(float(math.ceil(f(a))))
        elif tag=="getPosition":ret=a
        elif tag=="getPositionX":ret=u(self.xy(a)[0])
        elif tag=="getPositionY":ret=u(self.xy(a)[1])
        elif tag=="getCamera":ret=self.camera
        elif tag=="flying":ret=self.byte(a+0x3cc)
        elif tag=="gravityFlipped":ret=self.case.get("gravity_flipped",0)
        elif tag=="lastGroundPoint":self.point(a,*self.case.get("last_ground",(0.0,0.0)))
        elif tag=="objectStart":self.point(a,*self.real_points[b])
        elif tag=="enterType":ret=self.enter_types.get(a,0)
        elif tag=="setEnterType":
            self.enter_types[a]=b
            self.event(tag,self.name(a),b)
        elif tag=="pointAdd":self.point(a,*(x+y for x,y in zip(self.xy(b),self.xy(c))))
        elif tag=="startScaleX":ret=u(1.25)
        elif tag=="startScaleY":ret=u(.75)
        elif tag=="readScaleX":ret=u(1.0)
        elif tag=="objectType":ret=self.visibility[a][0]
        elif tag=="dontTransform":ret=self.visibility[a][1]
        elif tag=="audioValue":ret=u(.5)
        elif tag=="audio":self.event(tag,self.name(a),f(b))
        elif tag=="activate":self.event(tag,self.name(a))
        elif tag=="deactivate":self.event(tag,self.name(a))
        elif tag in ("tween","ease"):
            ret=self.new(tag)
            if tag=="tween":self.event(tag,self.string(b),f(a),f(c),f(d))
            else:self.event(tag,self.name(a),f(b))
        elif tag in ("cameraCenter","cameraEye"):self.event(tag,f(b),f(c),f(d))
        elif tag in ("objectScaleX","objectScaleY"):self.event(tag,self.name(a),f(b))
        elif tag in ("stopTag","actionTag","opacity"):
            self.event(tag,self.name(a),b)
        else: raise AssertionError(f"Unknown hook {tag} at {pc:#x}")
        uc.reg_write(REGS[0],ret&MASK)
        uc.reg_write(UC_ARM_REG_PC,uc.reg_read(UC_ARM_REG_LR))

    def run_entry(self,name,*args):
        self.run(name,*args)
        assert name in self.executed, ("primary routine did not execute",name)

    def camera_state(self):
        return tuple(f(self.word(ROOT+off)) for off in (0x20c,0x210))

    def camera_case(self):
        self.w(ROOT+0x1cc,u(self.case.get("end_x",5000.0)))
        self.w(ROOT+0x1dc,u(self.case.get("shake_intensity",0.0)))
        self.run_entry(CAMERA,ROOT,u(1.0/60))
        return self.camera_state()

    def visibility_case(self):
        self.w(ROOT+0x1bc,self.case["old"][0]&MASK)
        self.w(ROOT+0x1c0,self.case["old"][1]&MASK)
        sections=[]
        for section in range(12):
            if section%3==2:
                objects=[]
            else:
                obj=self.node(f"object-{section}",(100.0*section+30.0,100.0),OBJECT_SLOTS)
                self.visibility[obj]=(8 if section%3==0 else (7 if section==7 else 1),section==4)
                self.real_points[obj]=self.xy(obj)
                objects=[obj]
            sections.append(self.array(f"section-{section}",objects))
        self.w(ROOT+0x188,self.array("sections",sections))
        self.run_entry(VIS,ROOT)
        return tuple(unpack("<i",pack("<I",self.word(ROOT+off)))[0] for off in (0x1bc,0x1c0))

    def tween_case(self):
        point=self.node("camera-target",(960.0,80.0))
        self.run_entry(MOVE_CAMERA,ROOT,point)
        return self.byte(ROOT+0x1b6),self.byte(ROOT+0x1b7),self.camera_state()

    def shake_case(self):
        self.run_entry(SHAKE,ROOT,u(.375))
        assert self.callback==(ROOT,self.ref[STOP_SHAKE][1],0)
        assert self.byte(ROOT+0x1d8)==1 and self.word(ROOT+0x1dc)==u(3.0)
        self.run_entry(STOP_SHAKE,ROOT)
        return self.byte(ROOT+0x1d8),f(self.word(ROOT+0x1dc))

    def execute(self):
        actions={"camera":self.camera_case,"visibility":self.visibility_case,
                 "tween":self.tween_case,"shake":self.shake_case}
        result=actions[self.case["kind"]]()
        assert self.events
        expected=self.case["expected"]
        assert result==expected,(result,expected)
        for event in self.case.get("anchors",()):
            assert event in self.events, (event,self.events)
        return tuple(self.events),result

CASES = [
    dict(name="paired camera move builds tagged X and Y actions",kind="tween",primary=MOVE_CAMERA,
         view=P,x=200.0,y=45.0,expected=(1,1,(200.0,45.0)),
         anchors=(("tween","cTX",f(u(1.2)),200.0,960.0),("tween","cTY",f(u(1.2)),45.0,80.0),
                  ("actionTag","ease",0),("actionTag","ease",1))),
    dict(name="shake schedules its own stop without clearing amplitude",kind="shake",primary=SHAKE,
         view=P,expected=(0,3.0),anchors=(("delay",.375),("sequence","delay","callback",0))),
    dict(name="cube camera near start",kind="camera",primary=CAMERA,view=P,player=(48.0,70.0),
         expected=(-117.0,0.0),anchors=(("position","ground-tile",-48.0,90.0),)),
    dict(name="cube camera follows a long jump",kind="camera",primary=CAMERA,view=P,player=(900.0,720.0),
         x=220.0,y=90.0,expected=(735.0,130.0),
         anchors=(("position","background",-90.0,-13.0),("position","ground-tile",-132.0,90.0),
                  ("position","glitter",975.0,290.0))),
    dict(name="end clamp starts paired camera tweens without snapping",kind="camera",primary=CAMERA,
         view=P,player=(4980.0,135.0),x=4500.0,y=30.0,expected=(4500.0,30.0),
         anchors=(("tween","cTX",f(u(1.2)),4500.0,4520.0),("tween","cTY",f(u(1.2)),30.0,-10.0))),
    dict(name="upright camera relaxes after leaving the original floor",kind="camera",primary=CAMERA,
         view=P,player=(800.0,255.0),x=300.0,y=105.0,last_ground=(750.0,105.0),
         expected=(635.0,94.5),anchors=(("position","ground-layer",0.0,-94.5),)),
    dict(name="inverted cube preserves camera height inside the swapped margins",kind="camera",
         primary=CAMERA,view=P,player=(800.0,255.0),x=300.0,y=105.0,gravity_flipped=1,
         last_ground=(750.0,105.0),expected=(635.0,105.0),
         anchors=(("position","ground-layer",0.0,-105.0),("position","glitter",875.0,265.0))),
    dict(name="wide viewport follows ship",kind="camera",primary=CAMERA,view=(720.0,320.0),
         player=(1275.0,330.0),x=655.0,y=25.0,lower=220.0,player_bytes={0x3cc:1},
         expected=(990.0,26.16666603088379),anchors=(("position","glitter",1350.0,186.1666717529297),)),
    dict(name="active camera clamps at the left floor",kind="camera",primary=CAMERA,view=P,
         player=(48.0,70.0),root_bytes={0x1b5:1},expected=(15.0,0.0),
         anchors=(("position","ground-tile",-180.0,90.0),)),
    dict(name="camera clamps above the level ceiling",kind="camera",primary=CAMERA,view=P,
         player=(300.0,1200.0),y=900.0,expected=(135.0,820.0),
         anchors=(("position","ground-layer",0.0,-820.0),)),
    dict(name="active camera tweens prevent ordinary follow from overwriting state",
         kind="camera",primary=CAMERA,view=P,player=(1100.0,250.0),x=500.0,y=50.0,
         root_bytes={0x1b6:1,0x1b7:1},expected=(500.0,50.0),
         anchors=(("cameraCenter",500.0,50.0,0.0),)),
    dict(name="camera shake applies center and eye offset",kind="camera",primary=CAMERA,view=P,
         player=(400.0,130.0),root_bytes={0x1d8:1},shake_intensity=3.0,expected=(235.0,0.0),
         anchors=(("cameraCenter",232.0,f(0xc03fffff),0.0),("cameraEye",232.0,f(0xc03fffff),1.0))),
    dict(name="viewport starts before section zero and applies move entry",kind="visibility",primary=VIS,
         view=(200.0,320.0),x=0.0,y=5.0,old=(-1,-1),enter=5,expected=(-1,3),
         anchors=(("opacity","object-0",109),("audio","object-0",0.5),
                  ("position","object-0",30.0,50.0),("setEnterType","object-1",0))),
    dict(name="viewport scrolls, expires former sections and scales entering object",kind="visibility",
         primary=VIS,view=(200.0,320.0),x=600.0,y=15.0,old=(-1,3),enter=2,expected=(5,9),
         anchors=(("activate","object-9"),("deactivate","object-3"),("objectScaleX","object-7",1.25))),
    dict(name="wide viewport clips end-of-array",kind="visibility",primary=VIS,view=(840.0,320.0),
         x=950.0,y=0.0,old=(1,6),enter=3,expected=(8,19),
         anchors=(("arrayAt",11),("deactivate","object-4"),("opacity","object-10",255))),
]

MOTION = [
    ("upright cube jump loses vertical speed",JUMP,u(.5),{"isJumping":True,"velocity":3.0},2.55,()),
    ("inverted cube jump mirrors vertical speed",JUMP,u(.5),{"isJumping":True,"velocity":-3.0,"flipped":True},-2.55,()),
    ("held ship climbs from negative velocity",JUMP,u(.25),{"fly":True,"held":True,"velocity":-5.0},-4.8875,()),
    ("cube inversion halves velocity and flips dust",FLIP,1,{"velocity":6.0},3.0,
     (("setGravity","particle",(4.0,-6.0)),("circle",51455,45.0))),
    ("ship returns to upright gravity and recolors burst",FLIP,0,{"velocity":-6.0,"fly":True,"flipped":True},-3.0,
     (("setGravity","burstA",(8.0,-10.0)),("circle",16750080,45.0))),
]

def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("apk",type=Path)
    cli.add_argument("--fixture",type=Path,action="append",default=[])
    cli.add_argument("--trace",action="store_true")
    args=cli.parse_args()
    ref=Elf(apk_lib(args.apk))
    fixtures=[]
    seen=set()
    bodies={}
    for path in args.fixture:
        elf=Elf(path.read_bytes())
        selected={s[0] for s in elf.symbols(".symtab") if s[0] in SYMBOLS and s[2]
                  and elf.sections[s[4]][1]!=8}
        if not selected:cli.error(f"no visual test targets in {path}")
        if seen&selected:cli.error(f"duplicate overlay body in {path}: {seen&selected}")
        seen |= selected
        bodies.update((name,elf) for name in selected)
        scene_selected=selected-{JUMP,FLIP}
        if scene_selected:fixtures.append((elf,scene_selected))
    matched=0
    for case in CASES:
        oracle=VisualTrial(ref,case,())
        expected=oracle.execute()
        if args.trace:print(case["name"],expected)
        if fixtures:
            candidate=VisualTrial(ref,case,fixtures)
            actual=candidate.execute()
            for idx,(a,b) in enumerate(zip_longest(*[r[0] for r in (expected,actual)])):
                assert a==b,(case["name"],idx,a,b)
            assert expected[1]==actual[1],(case["name"],expected[1],actual[1])
            comparable=candidate.executed&candidate.overlaid
            is_matched=case["primary"] in comparable
        else:
            comparable=set()
            is_matched=False
        matched+=is_matched
        detail=", ".join(sorted(comparable))
        print(f"PASS {case['name']}: {len(expected[0])} events "
              f"[{'differential: '+detail if is_matched else 'oracle-only primary'}]")
    for name,symbol,arg,opts,velocity,anchors in MOTION:
        oracle=run_motion(ref,None,symbol,arg,opts)
        assert oracle["velocity"]==velocity,(name,oracle["velocity"],velocity)
        for event in anchors:assert event in oracle["events"],(name,event)
        fixture=bodies.get(symbol)
        if fixture:
            candidate=run_motion(ref,fixture,symbol,arg,opts)
            assert candidate==oracle,(name,candidate["events"],oracle["events"])
            matched+=1
        print(f"PASS {name}: {len(oracle['events'])} events "
              f"[{'differential: '+symbol if fixture else 'oracle-only primary'}]")
    print(f"PASS {matched} ARM visual differential and {len(CASES)+len(MOTION)-matched} oracle-only cases")

if __name__=="__main__":main()
