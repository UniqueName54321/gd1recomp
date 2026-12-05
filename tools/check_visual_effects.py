"""ARM differential for gravity sweep and camera-shake action scheduling."""
import argparse
from pathlib import Path
from struct import pack, unpack

from check_frames import Trial, PAGE, REGS, STACK, STOP, MASK
from elf32 import Elf, apk_lib
from unicorn.arm_const import UC_ARM_REG_LR, UC_ARM_REG_PC, UC_ARM_REG_SP

ROOT, SPRITE, VT, THUNKS, RECT, DIRECTOR, MOVE, DELAY, CALLBACK, SEQ = (
    PAGE + x for x in (0x100, 0x600, 0x900, 0x1000, 0x1500, 0x1700, 0x1800, 0x1900, 0x1a00, 0x1b00)
)
SWEEP = "_ZN9PlayLayer17playGravityEffectEb"
SHAKE = "_ZN9PlayLayer11shakeCameraEf"
DIRECT = {
    "_ZN7cocos2d10CCDirector14sharedDirectorEv":"director",
    "_ZN7cocos2d10CCDirector10getWinSizeEv":"window",
    "_ZN7cocos2d8CCSprite6createEPKc":"sprite",
    "_ZN7cocos2d8CCSprite14getTextureRectEv":"rect",
    "_ZN7cocos2d8CCSprite8setFlipYEb":"flipY",
    "_ZN7cocos2d7CCPointC1Ev":"defaultPoint",
    "_ZN7cocos2d7CCPointC1Eff":"point",
    "_ZN7cocos2d7CCPointaSERKS0_":"assign",
    "_ZN7cocos2d7CCPointD1Ev":"dtor",
    "_ZN7cocos2d6CCSizeD1Ev":"dtor",
    "_ZN7cocos2d8CCMoveTo6createEfRKNS_7CCPointE":"move",
    "_ZN7cocos2d11CCDelayTime6createEf":"delay",
    "_ZN7cocos2d10CCCallFunc6createEPNS_8CCObjectEMS1_FvvE":"callback",
    "_ZN7cocos2d10CCSequence6createEPNS_18CCFiniteTimeActionEz":"sequence",
    "_ZN7cocos2d6CCNode9runActionEPNS_8CCActionE":"runAction",
}
SLOTS = {0x3c:"scaleX",0x40:"getScaleY",0x44:"scaleY",0x4c:"position",
         0xf0:"addChild",0x134:"color",0x144:"blend"}


def f(x):
    return unpack("<f",pack("<I",x))[0]


def u(x):
    return unpack("<I",pack("<f",x))[0]


class VisualEffects(Trial):
    def __init__(self, ref, fixture=None):
        super().__init__(ref)
        for k,v in DIRECT.items():
            self.calls[self.ref[k][1]&~1]=v
        for off, tag in SLOTS.items():
            pc=THUNKS+off
            self.calls[pc]=tag
            self.w(VT+off,pc|1)
            self.uc.mem_write(pc,b"\x70\x47")
        self.w(ROOT,VT)
        self.w(SPRITE,VT)
        self.events=[]
        self.y=1.0
        if fixture:
            syms={s[0]:s for s in fixture.symbols(".symtab") if s[0] in (SHAKE,SWEEP)}
            assert set(syms)=={SHAKE,SWEEP}
            for n,s in syms.items():
                assert s[1]==self.ref[n][1] and s[2]>0
                self.uc.mem_write(s[1]&~1,fixture.body(s))
            for n,h in zip(fixture.names,fixture.sections):
                if n==".gd_visual_gravity_overlay":
                    self.uc.mem_write(h[3],fixture.data[h[4]:h[4]+h[5]])

    def xy(self,a):
        return unpack("<ff",self.uc.mem_read(a+24,8))

    def setxy(self,a,x,y):
        self.uc.mem_write(a+24,pack("<ff",x,y))

    def call(self, uc, pc, size, ctx):
        tag=self.calls.get(pc)
        if tag not in DIRECT.values() and tag not in SLOTS.values():
            return super().call(uc,pc,size,ctx)
        a,b,c,_=(uc.reg_read(r) for r in REGS)
        ret=a
        event=None
        if tag=="director":
            ret=DIRECTOR
        elif tag=="window":
            assert b==DIRECTOR
            self.setxy(a,*self.viewport)
        elif tag=="sprite":
            event=(tag,self.string(a))
            ret=SPRITE
        elif tag=="rect":
            assert a==SPRITE
            ret=RECT
        elif tag in ("scaleX","scaleY"):
            assert a==SPRITE
            event=(tag,f(b))
            if tag=="scaleY":
                self.y=f(b)
        elif tag=="getScaleY":
            assert a==SPRITE
            ret=u(self.y)
        elif tag in ("defaultPoint","point","assign"):
            self.setxy(a,*((0,0) if tag=="defaultPoint" else (f(b),f(c)) if tag=="point" else self.xy(b)))
        elif tag=="dtor":
            pass
        elif tag=="blend":
            assert a==SPRITE
            event=(tag,b,c)
        elif tag=="addChild":
            assert a==ROOT and b==SPRITE
            event=(tag,c)
        elif tag=="position":
            assert a==SPRITE
            event=(tag,self.xy(b))
        elif tag=="flipY":
            assert a==SPRITE
            event=(tag,b)
        elif tag=="color":
            assert a==SPRITE
            event=(tag,tuple(uc.mem_read(b,3)))
        elif tag=="move":
            event=(tag,f(a),self.xy(b))
            ret=MOVE
        elif tag=="delay":
            event=(tag,f(a))
            ret=DELAY
        elif tag=="callback":
            callbacks={self.ref[n][1]:label for n,label in (
                ("_ZN7cocos2d6CCNode18removeMeAndCleanupEv","remove"),
                ("_ZN9PlayLayer15stopCameraShakeEv","stopShake"),
            )}
            event=(tag,a,callbacks[b],c)
            ret=CALLBACK
        elif tag=="sequence":
            event=(tag,a,b,c)
            ret=SEQ
        elif tag=="runAction":
            event=(tag,a,b)
        else:
            raise AssertionError(tag)
        if event:
            self.events.append(event)
        uc.reg_write(REGS[0],ret&MASK)
        uc.reg_write(UC_ARM_REG_PC,uc.reg_read(UC_ARM_REG_LR))

    def execute(self, name, arg, viewport=(480,320), tex=(120,64)):
        self.viewport=viewport
        self.uc.mem_write(RECT+80,pack("<ff",*tex))
        self.uc.reg_write(REGS[0],ROOT)
        self.uc.reg_write(REGS[1],arg)
        self.uc.reg_write(UC_ARM_REG_SP,STACK)
        self.uc.reg_write(UC_ARM_REG_LR,STOP|1)
        self.uc.emu_start(self.ref[name][1],STOP,count=9000)
        assert self.uc.reg_read(UC_ARM_REG_PC)==STOP
        return self.events,self.uc.mem_read(ROOT+0x1d8,1)[0],f(self.word(ROOT+0x1dc))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("apk",type=Path)
    p.add_argument("fixture",type=Path)
    args=p.parse_args()
    ref=Elf(apk_lib(args.apk))
    fixture=Elf(args.fixture.read_bytes())
    count=0
    for viewport in ((480,320),(720,360)):
        for flipped in (False,True):
            scene=VisualEffects(ref,fixture).execute(SWEEP,int(flipped),viewport)
            assert scene==VisualEffects(ref).execute(SWEEP,int(flipped),viewport)
            w,h=viewport
            top=(w/2,h+80)
            bottom=(w/2,-80)
            expected=[("sprite","gravityOverlay.png"),("blend",770,1),("scaleX",w/120),("scaleY",2.5)]
            if not flipped:
                expected += [("flipY",1)]
            expected += [("addChild",0),("position",bottom if flipped else top),
                         ("color",(255,255,0) if flipped else (0,255,255)),
                         ("move",f(u(0.4)),top if flipped else bottom),
                         ("callback",SPRITE,"remove",0),("sequence",MOVE,CALLBACK,0),
                         ("runAction",SPRITE,SEQ)]
            assert scene==(expected,0,0.0),(viewport,flipped,scene,expected)
            count+=1
    for duration in (0.0,0.125,0.75):
        state=VisualEffects(ref,fixture).execute(SHAKE,u(duration))
        assert state==VisualEffects(ref).execute(SHAKE,u(duration))
        expected=[("delay",duration),("callback",ROOT,"stopShake",0),
                  ("sequence",DELAY,CALLBACK,0),("runAction",ROOT,SEQ)]
        assert state==(expected,1,3.0),(duration,state)
        count+=1
    print(f"PASS {count} ARM gravity sweep and camera-shake differential cases")


if __name__=="__main__":
    main()
