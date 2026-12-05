"""ARM differential checks for frame collision multipliers and sprite effects."""
import argparse
from pathlib import Path
from struct import pack, unpack

from check_frames import Trial, PAGE, REGS, SAVE, STACK, STOP
from elf32 import Elf, apk_lib
from unicorn.arm_const import UC_ARM_REG_LR, UC_ARM_REG_PC, UC_ARM_REG_SP

OBJECT,GLOW,PARTICLE,LAYER,MANAGER,SCENE,RECT,POINT=(PAGE+0x500*i for i in range(1,9))
BASE="_ZN10GameObject"
SET_X=BASE+"8setFlipXEb"
SET_Y=BASE+"8setFlipYEb"
ROTATE=BASE+"11setRotationEf"
POSITION=BASE+"11setPositionERKN7cocos2d7CCPointE"
SCALE=BASE+"14customScaleModEPKc"
ADD_GLOW=BASE+"7addGlowEv"
ROSTER={SET_X,SET_Y,ROTATE,POSITION,SCALE,ADD_GLOW}

DIRECT={
    "_ZN7cocos2d8CCSprite11setPositionERKNS_7CCPointE":"spritePosition",
    "_ZN7cocos2d8CCSprite11setRotationEf":"spriteRotation",
    "_ZN7cocos2d8CCSprite8setFlipXEb":"flipX",
    "_ZN7cocos2d8CCSprite8setFlipYEb":"flipY",
    "_ZN11GameManager11sharedStateEv":"manager",
    "_ZN7cocos2d8CCSprite14getTextureRectEv":"textureRect",
    "_ZN7cocos2d7CCPointC1Eff":"point",
    "_ZN7cocos2d7CCPointD1Ev":"pointDestructor",
    "_ZN7cocos2d6CCNode19convertToWorldSpaceERKNS_7CCPointE":"world",
    "_ZN7cocos2d6CCNode18convertToNodeSpaceERKNS_7CCPointE":"local",
    "_ZN7cocos2d8CCSprite25createWithSpriteFrameNameEPKc":"createGlow",
    "_ZN7cocos2d8CCObject6retainEv":"retain",
}
VIRTUAL={
    GLOW:{0x34:"rotation",0x4c:"position",0x12c:"opacity"},
    PARTICLE:{0x34:"rotation",0x3c:"scaleX",0x44:"scaleY",0x4c:"position"},
    OBJECT:{0x48:"getPosition"},
    MANAGER:{0x138:"getLayer",0x198:"edit"},
    LAYER:{0x174:"getScene"},
}


def bits(v):
    return unpack("<I",pack("<f",v))[0]


def value(v):
    return unpack("<f",pack("<I",v))[0]


class TransformTrial(Trial):
    def __init__(self,original,fixture,edit=False):
        super().__init__(original)
        self.next=SAVE
        self.events=[]
        self.edit=edit
        self.calls.update({self.ref[n][1]&~1:"transform:"+tag for n,tag in DIRECT.items()})
        for va,tag in ((0x1b704c,"pointAdd"),(0x1b73dc,"equal"),(0x1b70ec,"replace")):
            self.calls[va]="transform:"+tag
        stubs=PAGE+0x7000
        for obj,slots in VIRTUAL.items():
            self.w(obj,obj+0x300)
            for offset,tag in slots.items():
                self.w(obj+0x300+offset,stubs|1)
                self.uc.mem_write(stubs,b"\x70\x47")
                self.calls[stubs]="transform:"+tag
                stubs+=4
        self.w(OBJECT+0x26c,0)
        self.w(OBJECT+0x280,0)
        self.set_string(OBJECT+0x2dc,"block_01_001.png")
        self.xy(POINT,(12.0,34.0))
        self.xy(OBJECT+0x284,(-4.0,6.0))
        self.w(RECT+80,bits(30.0))
        self.w(RECT+84,bits(18.0))
        if fixture is not None:
            seen=set()
            for s in fixture.symbols(".symtab"):
                if s[0] in ROSTER and s[2] and fixture.sections[s[4]][1]!=8:
                    assert s[1:3]==self.ref[s[0]][1:3]
                    self.uc.mem_write(s[1]&~1,fixture.body(s))
                    seen.add(s[0])
            assert seen==ROSTER
            for n,h in zip(fixture.names,fixture.sections):
                if n.startswith(".gd_object_transform_") and h[1]!=8:
                    self.uc.mem_write(h[3],fixture.data[h[4]:h[4]+h[5]])

    def xy(self,addr,write=None):
        if write is not None:
            self.uc.mem_write(addr+24,pack("<ff",*write))
        return unpack("<ff",self.uc.mem_read(addr+24,8))

    def call(self,uc,pc,size,ctx):
        tag=self.calls.get(pc,"")
        if not tag.startswith("transform:"):
            return super().call(uc,pc,size,ctx)
        tag=tag[10:]
        a,b,c,d=(uc.reg_read(r) for r in REGS)
        ret=a
        identity={OBJECT:"object",GLOW:"glow",PARTICLE:"particle"}
        if tag in ("manager","getLayer","getScene","textureRect","getPosition","edit"):
            ret={"manager":MANAGER,"getLayer":LAYER,"getScene":SCENE,"textureRect":RECT,
                 "getPosition":POINT,"edit":int(self.edit)}[tag]
            if tag=="edit":self.events.append((tag,))
        elif tag in ("spritePosition","position"):
            self.events.append((tag,identity[a],self.xy(b)))
        elif tag in ("spriteRotation","rotation","scaleX","scaleY"):
            self.events.append((tag,identity[a],value(b)))
        elif tag in ("flipX","flipY","opacity"):
            self.events.append((tag,identity[a],b))
        elif tag=="point":
            self.xy(a,(value(b),value(c)))
        elif tag=="pointDestructor":
            pass
        elif tag=="pointAdd":
            x,y=self.xy(b)
            dx,dy=self.xy(c)
            self.xy(a,(x+dx,y+dy))
        elif tag in ("world","local"):
            assert b==(OBJECT if tag=="world" else SCENE)
            x,y=self.xy(c)
            self.events.append((tag,x,y))
            self.xy(a,(x+100,y+200) if tag=="world" else (x-45,y-67))
        elif tag=="equal":
            ret=int(self.value(a)==self.value(b))
        elif tag=="replace":
            frame,old,new=self.string(a),self.string(b),self.string(c)
            assert (old,new)==("_001.png","_glow_001.png")
            ret=self.reserve(frame.replace(old,new))
            self.events.append((tag,frame,self.string(ret)))
        elif tag=="createGlow":
            self.events.append((tag,self.string(a)))
            ret=GLOW
        elif tag=="retain":
            assert a==GLOW
            self.events.append((tag,))
        else:raise AssertionError(tag)
        uc.reg_write(REGS[0],ret)
        uc.reg_write(UC_ARM_REG_PC,uc.reg_read(UC_ARM_REG_LR))

    def invoke(self,symbol,*args):
        for reg,arg in zip(REGS,(OBJECT,*args)):
            self.uc.reg_write(reg,arg)
        self.uc.reg_write(UC_ARM_REG_SP,STACK)
        self.uc.reg_write(UC_ARM_REG_LR,STOP|1)
        self.uc.emu_start(self.ref[symbol][1],STOP,count=18000)
        assert self.uc.reg_read(UC_ARM_REG_PC)==STOP,(symbol,self.events)
        return self.events


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("apk",type=Path)
    p.add_argument("fixture",type=Path)
    args=p.parse_args()
    reference=Elf(apk_lib(args.apk))
    fixture=Elf(args.fixture.read_bytes())
    count=0

    def check(action,edit=False):
        nonlocal count
        a=action(TransformTrial(reference,None,edit))
        b=action(TransformTrial(reference,fixture,edit))
        assert a==b,(a,b)
        count+=1

    for name,x,y in (("d_spikes_01_001.png",.2,.4),("pit_01_001.png",.3,.4),
                     ("pit_spike",.2,.4),("bump_01_001.png",.2,.6),
                     ("ring_01_001.png",1.2,1.2),("ring_01_001.png.bak",.8,.9),
                     ("square_01_001.png",.8,.9),("SPIKE_001.png",.8,.9)):
        def scale(t):
            t.w(OBJECT+0x2a4,bits(.8))
            t.w(OBJECT+0x2a8,bits(.9))
            t.invoke(SCALE,t.reserve(name))
            result=(t.word(OBJECT+0x2a4),t.word(OBJECT+0x2a8))
            assert result==(bits(x),bits(y)),(name,result)
            return result
        check(scale)

    for (glow,particle) in ((False,False),(True,False),(False,True),(True,True)):
        for symbol,arg,expected in (
            (POSITION,POINT,[("spritePosition","object",(12,34))] +
             ([("world",11,15),("local",111,215),("position","particle",(66,148))] if particle else []) +
             ([("position","glow",(12,34))] if glow else [])),
            (ROTATE,bits(-90),[("spriteRotation","object",-90)] +
             ([("rotation","glow",-90)] if glow else [])+([("rotation","particle",-90)] if particle else [])),
            (SET_X,0,[("flipX","object",0)] + ([("flipX","glow",0)] if glow else []) +
             ([("scaleX","particle",1)] if particle else [])),
            (SET_Y,1,[("flipY","object",1)] + ([("flipY","glow",1)] if glow else []) +
             ([("scaleY","particle",-1)] if particle else [])),
        ):
            def transform(t):
                t.w(OBJECT+0x26c,GLOW if glow else 0)
                t.w(OBJECT+0x280,PARTICLE if particle else 0)
                actual=t.invoke(symbol,arg)
                assert actual==expected,(symbol,actual,expected)
                return actual
            check(transform)

    for key,edit,makes_glow in ((1,False,True),(8,False,True),(44,False,True),
                                (5,False,False),(45,False,False),(-1,False,False),(1,True,False)):
        def add(t):
            t.w(OBJECT+0x308,key)
            actual=t.invoke(ADD_GLOW)
            expected=[("edit",)]
            if makes_glow:
                expected += [("replace","block_01_001.png","block_01_glow_001.png"),
                    ("createGlow","block_01_glow_001.png"),("retain",),
                    ("position","glow",(12,34)),("opacity","glow",255)]
            assert actual==expected and t.word(OBJECT+0x26c)==(GLOW if makes_glow else 0),(key,edit,actual)
            assert t.uc.mem_read(OBJECT+0x27d,1)[0]==int(makes_glow)
            return actual
        check(add,edit)
    print(f"PASS {count} ARM object transform, collision modifier and glow differential cases")


if __name__=="__main__":
    main()
