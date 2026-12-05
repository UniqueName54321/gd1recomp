"""Execute verified wave construction/init/lifetime against original ARM peers."""
import argparse
from pathlib import Path
from struct import pack

from unicorn.arm_const import UC_ARM_REG_LR, UC_ARM_REG_PC, UC_ARM_REG_SP
from check_frames import Trial as FrameTrial, MASK, REGS, STACK, STOP
from elf32 import Elf, apk_lib
from check_object_special import ROOT, WAVE, LAYER, TABLE, HOOK, float_bits

PFX="_ZN12CCCircleWave"
METHODS=dict(create="6createEfffb",init="4initEfffb",setup="9baseSetupEf",
             constructor="C1Ev",destructor="D1Ev",base_destructor="D2Ev",deleting_destructor="D0Ev")
STUBS={
    "_ZN7cocos2d8CCObject11autoreleaseEv":"autorelease",
    "_ZN7cocos2d8CCObject7releaseEv":"release",
    "_ZN7cocos2d6CCNodeC2Ev":"node_ctor",
    "_ZN7cocos2d6CCNodeD2Ev":"node_dtor",
    "_ZN7cocos2d7CCPointC1Ev":"point_ctor",
    "_ZN7cocos2d7CCPointD1Ev":"point_dtor",
    "_ZN7cocos2d13CCActionTween6createEfPKcff":"tween",
    "_ZN7cocos2d9CCEaseOut6createEPNS_16CCActionIntervalEf":"ease",
    "_ZN7cocos2d10CCCallFunc6createEPNS_8CCObjectEMS1_FvvE":"callback",
    "_ZN7cocos2d7CCSpawn6createEPNS_18CCFiniteTimeActionEz":"spawn",
    "_ZN7cocos2d10CCSequence6createEPNS_18CCFiniteTimeActionEz":"sequence",
    "_ZN7cocos2d10CCDirector14sharedDirectorEv":"director",
    "_ZN7cocos2d15CCActionManager9addActionEPNS_8CCActionEPNS_6CCNodeEb":"add_action",
}
DIRECTOR, MANAGER, ACTIONS=ROOT+0x3000,ROOT+0x3400,ROOT+0x9000


class Trial(FrameTrial):
    def __init__(self, original, fixture, follow=False):
        super().__init__(original)
        self.uc.mem_map(ROOT,0x10000)
        self.entry={k:self.ref[PFX+v][1] for k,v in METHODS.items()}
        if fixture is not None:
            rebuilt={s[0]:s for s in fixture.symbols(".symtab")}
            for tag,suffix in METHODS.items():
                sym=rebuilt[PFX+suffix]
                assert sym[1]==self.entry[tag] and sym[2]>0,tag
                self.uc.mem_write(sym[1]&~1,fixture.body(sym))
            for n,h in zip(fixture.names,fixture.sections):
                if n.startswith(".gd_circle_") and h[2]&2 and h[1]!=8:
                    self.uc.mem_write(h[3],fixture.data[h[4]:h[4]+h[5]])
        self.calls={self.ref[name][1]&~1:tag for name,tag in STUBS.items()}
        self.calls.update({0x432ac8:"new",0x430274:"delete",0x1187ec:"memset",HOOK:"get_manager"})
        self.w(WAVE+0x128,LAYER if follow else 0)
        self.w(DIRECTOR,TABLE)
        self.w(TABLE+64,HOOK|1)
        self.events=[]
        self.actions=[]
        self.last=0

    def action(self, event):
        self.events.append(event)
        self.actions.append(event[0])
        return ACTIONS+4*len(self.actions)

    def action_name(self, ptr):
        slot=(ptr-ACTIONS)//4
        assert 0<slot<=len(self.actions)
        return slot

    def call(self, uc, pc, _size, _):
        if pc==STOP:
            uc.emu_stop()
            return
        tag=self.calls.get(pc)
        if tag is None:
            return
        a,b,c,d=(uc.reg_read(r) for r in REGS)
        ret=0
        if tag=="new":
            self.events.append((tag,a))
            # Detect partial or missing initialization by dirtying allocation.
            self.uc.mem_write(WAVE,bytes((0xa5,))*a)
            ret=WAVE
        elif tag=="memset":
            assert (a,b,c)==(WAVE,0,360)
            self.uc.mem_write(a,bytes((b,))*c)
            self.events.append((tag,c))
            ret=a
        elif tag in ("node_ctor","node_dtor","autorelease","delete"):
            assert a==WAVE
            self.events.append((tag,))
            ret=a if tag!="delete" else 0
        elif tag in ("point_ctor","point_dtor"):
            assert a==WAVE+0x13c
            self.events.append((tag,))
            ret=a
        elif tag=="release":
            assert a==LAYER
            self.events.append((tag,))
        elif tag=="tween":
            ret=self.action((tag,self.string(b),a,c,d))
        elif tag=="ease":
            ret=self.action((tag,self.action_name(a),b))
        elif tag=="callback":
            assert (a,b,c)==(WAVE,self.ref["_ZN7cocos2d6CCNode18removeMeAndCleanupEv"][1],0)
            ret=self.action((tag,))
        elif tag in ("spawn","sequence"):
            assert c==0 or d==0
            ret=self.action((tag,self.action_name(a),self.action_name(b),
                             self.action_name(c) if c else 0))
        elif tag=="director":
            ret=DIRECTOR
        elif tag=="get_manager":
            assert a==DIRECTOR
            ret=MANAGER
        elif tag=="add_action":
            assert (a,c,d)==(MANAGER,WAVE,0)
            self.events.append((tag,self.action_name(b)))
        else:
            raise AssertionError(tag)
        uc.reg_write(REGS[0], ret&MASK)
        uc.reg_write(UC_ARM_REG_PC,uc.reg_read(UC_ARM_REG_LR))

    def run_case(self, method,*args):
        for reg,value in zip(REGS,(*args,0,0,0,0)):
            self.uc.reg_write(reg,value)
        self.uc.reg_write(UC_ARM_REG_SP,STACK)
        self.uc.reg_write(UC_ARM_REG_LR,STOP|1)
        if method=="init":
            self.w(STACK,args[4])
        self.uc.emu_start(self.entry[method],STOP,count=50000)
        assert self.uc.reg_read(UC_ARM_REG_PC)==STOP,method
        return (self.uc.reg_read(REGS[0]),self.events,
                self.word(WAVE),bytes(self.uc.mem_read(WAVE+0x128,64)))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("apk",type=Path)
    parser.add_argument("fixture",type=Path)
    a=parser.parse_args()
    original=Elf(apk_lib(a.apk))
    fixture=Elf(a.fixture.read_bytes())
    start,end,duration,half,zero,one,two,maxa=map(float_bits,(5.,55.,.25,.125,0.,1.,2.,255.))
    normal=[("tween","radius",duration,start,end),("ease",1,two),
            ("tween","opacity",duration,maxa,zero),("ease",3,two),("spawn",2,4,0),
            ("callback",),("sequence",5,6,0),("add_action",7)]
    flicker=[("tween","radius",duration,start,end),("tween","opacity",half,zero,maxa),
             ("tween","opacity",half,maxa,zero),("callback",),("sequence",2,3,4),
             ("spawn",1,5,0),("add_action",6)]
    alloc=[("new",360),("memset",360),("node_ctor",),("point_ctor",)]
    cases=[
        ("factory normal",False,"create",(start,end,duration,0),alloc+normal+[("autorelease",)]),
        ("factory flicker",False,"create",(start,end,duration,1),alloc+flicker+[("autorelease",)]),
        ("init normal",False,"init",(WAVE,start,end,duration,0),normal),
        ("init flicker",False,"init",(WAVE,start,end,duration,1),flicker),
        ("destructor no target",False,"destructor",(WAVE,),[("point_dtor",),("node_dtor",)]),
        ("base destructor releases target",True,"base_destructor",(WAVE,),[("release",),("point_dtor",),("node_dtor",)]),
        ("deleting destructor with target",True,"deleting_destructor",(WAVE,),
         [("release",),("point_dtor",),("node_dtor",),("delete",)]),
    ]
    for label,follow,method,args,events in cases:
        orig=Trial(original,None,follow).run_case(method,*args)
        rebuilt=Trial(original,fixture,follow).run_case(method,*args)
        assert orig==rebuilt and orig[1]==events,(label,events,orig,rebuilt)
        if method in ("init","create"):
            assert orig[0]==(WAVE if method=="create" else 1),label
            assert orig[3][8:20]==pack("<II3Bx",start,0 if args[-1] else maxa,255,255,255),label
            assert orig[3][-12:]==pack("<III",0,2,one),label
        print("PASS",label)
    print(f"{len(cases)} ARM circle-wave cases passed")


if __name__=="__main__":
    main()
