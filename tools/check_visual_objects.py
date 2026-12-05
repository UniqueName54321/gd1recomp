"""Differential ARM checks for GameObject activation, particles and visual propagation."""
import argparse
from pathlib import Path

from unicorn.arm_const import UC_ARM_REG_LR, UC_ARM_REG_PC, UC_ARM_REG_SP
from check_frames import Trial as FrameTrial, MASK, REGS, STACK, STOP
from elf32 import Elf, apk_lib

ACTIVATE = "_ZN10GameObject14activateObjectEv"
DEACTIVATE = "_ZN10GameObject16deactivateObjectEv"
VISIBLE = "_ZN10GameObject10setVisibleEb"
OPACITY = "_ZN10GameObject10setOpacityEh"
BASE = 0x2400000
OBJECT, OVERLAY, PARTICLE, PARENT, BATCH, MANAGER, LAYER = (BASE+i*0x400 for i in range(7))
VTS, HOOK = BASE+0x2000, BASE+0x6000

STUBS = {
    "_ZN11GameManager11sharedStateEv": "manager",
    "_ZN9PlayLayer19registerStateObjectEP10GameObject": "register_state",
    "_ZN9PlayLayer21unregisterStateObjectEP10GameObject": "unregister_state",
    "_ZN7cocos2d6CCNode26removeFromParentAndCleanupEb": "detach",
    "_ZN7cocos2d8CCSprite10setVisibleEb": "base_visible",
    "_ZN7cocos2d8CCSprite10setOpacityEh": "base_opacity",
    "_ZN7cocos2d16CCParticleSystem10stopSystemEv": "stop_particles",
    "_ZN7cocos2d16CCParticleSystem11resetSystemEv": "reset_particles",
}
VIRTUALS = (
    (OBJECT,0x70,"get_visible"), (OBJECT,0x74,"object_visible"),
    (OVERLAY,0x74,"overlay_visible"), (OVERLAY,0x12c,"overlay_opacity"),
    (PARTICLE,0x74,"particle_visible"), (PARENT,0xf0,"add_child"),
    (BATCH,0xec,"attach_overlay"), (MANAGER,0x138,"get_layer"), (LAYER,0x170,"get_batch"),
)


class Trial(FrameTrial):
    def __init__(self, original, fixture, props):
        super().__init__(original)
        self.uc.mem_map(BASE,0x10000)
        self.entries = {n:self.ref[n][1] for n in (ACTIVATE,DEACTIVATE,VISIBLE,OPACITY)}
        if fixture:
            rebuilt={s[0]:s for s in fixture.symbols(".symtab")}
            for n,address in self.entries.items():
                sym=rebuilt[n]
                assert sym[1]==address,n
                self.uc.mem_write(address&~1,fixture.body(sym))
        self.events=[]
        self.initial_visible=props.get("visible",False)
        self.calls={self.ref[n][1]&~1:first for n,first in STUBS.items()}
        self.VT={}
        for i,node in enumerate((OBJECT,OVERLAY,PARTICLE,PARENT,BATCH,MANAGER,LAYER)):
            self.VT[node]=VTS+i*0x400
            self.w(node,self.VT[node])
        for i,(receiver,offset,tag) in enumerate(VIRTUALS):
            address=HOOK+i*4
            self.w(self.VT[receiver]+offset,address|1)
            self.calls[address]=tag
        for offset,enabled in ((0x271,props.get("tracks")), (0x27c,props.get("active")), (0x27d,props.get("overlay")),
                               (0x2f0,props.get("visibility_latch")), (0x2f8,props.get("hidden"))):
            self.uc.mem_write(OBJECT+offset,bytes([bool(enabled)]))
        for offset,value in ((0x26c,OVERLAY if props.get("overlay") else 0), (0x280,PARTICLE if props.get("particle") else 0),
                             (0x310,-3), (0x314,PARENT if props.get("parent") else 0)):
            self.w(OBJECT+offset,value)

    def call(self,uc,pc,_size,_):
        if pc==STOP:
            uc.emu_stop()
            return
        tag=self.calls.get(pc)
        if tag is None:
            return
        a,b,c,_d=(uc.reg_read(r) for r in REGS)
        ret=0
        if tag=="manager":
            ret=MANAGER
        elif tag=="get_layer":
            assert a==MANAGER
            ret=LAYER
        elif tag=="get_batch":
            assert a==LAYER
            ret=BATCH
        elif tag=="get_visible":
            assert a==OBJECT
            ret=self.initial_visible
        elif tag=="object_visible":
            # Exercise the actual override in activate/deactivate, not a mock
            # visibility side effect. Preserve LR for the nested virtual call.
            assert a==OBJECT
            self.events.append((tag,b))
            uc.reg_write(UC_ARM_REG_PC,self.entries[VISIBLE])
            return
        elif tag in ("register_state","unregister_state"):
            assert (a,b)==(LAYER,OBJECT)
        elif tag=="add_child":
            assert (a,b,c)==(PARENT,OBJECT,MASK-2)
        elif tag=="attach_overlay":
            assert (a,b)==(BATCH,OVERLAY)
        elif tag=="detach":
            assert a in (OBJECT,OVERLAY) and b==0
            self.events.append((tag,"object" if a==OBJECT else "overlay"))
        elif tag in ("base_visible","base_opacity","overlay_visible","overlay_opacity","particle_visible"):
            target=OVERLAY if tag.startswith("overlay_") else PARTICLE if tag.startswith("particle_") else OBJECT
            assert a==target
            self.events.append((tag,b))
        elif tag in ("stop_particles","reset_particles"):
            assert a==PARTICLE
        else:
            raise AssertionError(tag)
        if tag not in ("detach","base_visible","base_opacity","overlay_visible","overlay_opacity","particle_visible"):
            self.events.append((tag,))
        uc.reg_write(REGS[0],ret&MASK)
        uc.reg_write(UC_ARM_REG_PC,uc.reg_read(UC_ARM_REG_LR))

    def run(self,name,argument):
        for reg,val in zip(REGS,(OBJECT,argument,0,0)):
            self.uc.reg_write(reg,val)
        self.uc.reg_write(UC_ARM_REG_SP,STACK)
        self.uc.reg_write(UC_ARM_REG_LR,STOP|1)
        self.uc.emu_start(self.entries[name],STOP,count=50000)
        assert self.uc.reg_read(UC_ARM_REG_PC)==STOP
        flag=lambda off: self.uc.mem_read(OBJECT+off,1)[0]
        return tuple(self.events), (flag(0x27c),flag(0x2f0))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("apk",type=Path)
    parser.add_argument("fixture",type=Path)
    args=parser.parse_args()
    original=Elf(apk_lib(args.apk))
    fixture=Elf(args.fixture.read_bytes())
    cases=(
        ("activation registers state and attaches both sprites",ACTIVATE,0,
         dict(tracks=True,parent=True,overlay=True,particle=True),
         (("object_visible",1),("get_visible",),("particle_visible",1),("reset_particles",),("base_visible",1),
          ("overlay_visible",1),("manager",),("get_layer",),("register_state",),("add_child",),
          ("manager",),("get_layer",),("get_batch",),("attach_overlay",)), (1,1)),
        ("repeat activation clears the visibility latch",ACTIVATE,0,
         dict(active=True,visibility_latch=True),(),(1,0)),
        ("hidden object activation skips visible scene attachment",ACTIVATE,0,
         dict(hidden=True,parent=True,tracks=True,overlay=True),(),(1,0)),
        ("first cull marks but does not detach",DEACTIVATE,0,
         dict(active=True,overlay=True),(),(1,1)),
        ("cull detaches active object and overlay",DEACTIVATE,0,
         dict(active=True,visibility_latch=True,overlay=True,particle=True,visible=True),
         (("object_visible",0),("get_visible",),("particle_visible",0),("stop_particles",),("base_visible",0),
          ("overlay_visible",0),("manager",),("get_layer",),("unregister_state",),("detach","object"),("detach","overlay")),(0,1)),
        ("cull skips inactive object",DEACTIVATE,0,dict(visibility_latch=True),(),(0,1)),
        ("unchanged visibility does not reset particles",VISIBLE,1,
         dict(visible=True,overlay=True,particle=True),(("get_visible",),("base_visible",1),("overlay_visible",1)),(0,1)),
        ("opacity propagates to overlay",OPACITY,241,
         dict(overlay=True),(("base_opacity",241),("overlay_opacity",241)),(0,0)),
        ("opacity works without overlay",OPACITY,0,
         {},(("base_opacity",0),),(0,0)),
    )
    for label,name,argument,props,events,fields in cases:
        old=Trial(original,None,props).run(name,argument)
        new=Trial(original,fixture,props).run(name,argument)
        assert old==new== (events,fields),(label,old,new)
        print(f"PASS {label}")
    print(f"PASS: {len(cases)} original-vs-rebuilt visual object state cases")


if __name__=="__main__":
    main()
