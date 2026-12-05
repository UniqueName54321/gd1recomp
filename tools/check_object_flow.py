"""Pinned ARM record → frame → factory → initialized object differential.

A deterministic Cocos boundary supplies resources, containers, and sprite/node
operations. The game-level parser, factory, init, and object setup run as ARM
code on both sides. An unmapped null page lets the harness observe the original
parser's unchecked failed-factory boundary without modifying its instructions.
"""
import argparse
from itertools import zip_longest
import math
from pathlib import Path
import re
from struct import pack, unpack

from unicorn import UcError, UC_HOOK_CODE, UC_HOOK_MEM_READ_UNMAPPED
from unicorn.arm_const import UC_ARM_REG_LR, UC_ARM_REG_PC, UC_ARM_REG_SP
from check_level import (
    Trial as LevelTrial, DICT, PARSE, DISPATCH, OBJECT, REGS, PAGE, INPUT,
    ALLOCATED, STOP, rawfloat as f, fbits as u, signed,
)
from elf32 import Elf, apk_lib

KEY = "_ZN10GameObject10keyToFrameEPKc"
FRAME = "_ZN10GameObject10frameToKeyEPKc"
INIT = "_ZN10GameObject4initEPKc"
CUSTOM = "_ZN10GameObject11customSetupEv"
TYPE = "_ZN10GameObject18setupTypeFromFrameEPKc"
GLOW = "_ZN10GameObject7addGlowEv"
RESET = "_ZN10GameObject11resetObjectEv"
RECT_METHOD = "_ZN10GameObject13getObjectRectEv"
RECT_SIZE = "_ZN10GameObject13getObjectRectEff"
RING = "_ZN10RingObject6createEPKc"
RING_INIT = "_ZN10RingObject4initEPKc"
RING_RESET = "_ZN10RingObject11resetObjectEv"
CTOR = "_ZN10GameObjectC1Ev"
RING_CTOR = "_ZN10RingObjectC1Ev"
DTOR = "_ZN10GameObjectD0Ev"
RING_DTOR = "_ZN10RingObjectD0Ev"
PARTICLE = "_ZN10GameObject20createAndAddParticleEPKci"
CORE = {DICT, PARSE, DISPATCH, OBJECT, KEY, FRAME, INIT, CUSTOM, TYPE, GLOW, RESET,
        RING, RING_INIT, RING_RESET, CTOR, RING_CTOR, DTOR, RING_DTOR, PARTICLE}
MANAGER, DIRECTOR, PARTICLE_LAYER, GLOW_SPRITE, PLIST, RECT = range(PAGE+0x30000,PAGE+0x36000,0x1000)
GLOW_VT, PARTICLE_VT, MANAGER_VT, LAYER_VT = range(PAGE+0x36000,PAGE+0x36400,0x100)
VIRTUAL = PAGE+0x38000

CALLS = {
    "_ZN7cocos2d8CCSpriteC2Ev":"spriteCtor",
    "_ZN7cocos2d8CCSpriteD2Ev":"spriteDtor",
    "_ZdlPv":"operatorDelete",
    "_ZN7cocos2d8CCSprite23initWithSpriteFrameNameEPKc":"spriteInit",
    "_ZN7cocos2d8CCSprite25createWithSpriteFrameNameEPKc":"spriteFactory",
    "_ZN7cocos2d8CCSprite14getTextureRectEv":"textureRect",
    "_ZN7cocos2d7CCPointC1Ev":"pointDefault",
    "_ZN7cocos2d7CCPointC1ERKS0_":"pointCopy",
    "_ZN7cocos2d7CCPointaSERKS0_":"pointCopy",
    "_ZN13ObjectManager8instanceEv":"manager",
    "_ZN13ObjectManager13getDefinitionEPKc":"definition",
    "_ZN11GameManager11sharedStateEv":"manager",
    "_ZN7cocos2d10CCDirector14sharedDirectorEv":"director",
    "_ZN7cocos2d10CCDirector10getWinSizeEv":"window",
    "_ZN7cocos2d6CCSizeD1Ev":"sizeDtor",
    "_ZN7cocos2d6CCSizeC1Eff":"point",
    "_ZN7cocos2d6CCRectC1Effff":"rectCtor",
    "_ZN7cocos2d20CCParticleSystemQuad6createEPKc":"particleFactory",
    "_ZN7cocos2d16CCParticleSystem10stopSystemEv":"stopParticle",
    "_ZN7cocos2d6CCNode18removeMeAndCleanupEv":"removeNode",
    "_ZN7cocos2d6CCNode18convertToNodeSpaceERKNS_7CCPointE":"localPoint",
    "_ZN7cocos2d8CCObject6retainEv":"retain",
    "_ZN7cocos2d8CCObject7releaseEv":"release",
    "_ZN7cocos2d8CCSprite11setRotationEf":"rotation",
    "_ZN7cocos2d8CCSprite11setPositionERKNS_7CCPointE":"position",
    "_ZN7cocos2d8CCSprite9setScaleXEf":"scaleX",
    "_ZN7cocos2d8CCSprite9setScaleYEf":"scaleY",
    "_ZN7cocos2d8CCSprite8setScaleEf":"scale",
    "_ZN7cocos2d8CCSprite8setFlipXEb":"flipX",
    "_ZN7cocos2d8CCSprite8setFlipYEb":"flipY",
}

def relevant(name):
    return (name in CORE or
            name.startswith(("_ZN10RingObject","_ZN10GameObject","_ZNK10GameObject")))

class ObjectTrial(LevelTrial):
    def __init__(self, ref, case, fixtures):
        super().__init__(ref,None,case.get("entry",PARSE),case)
        self.code={n:s[1] for n,s in self.syms.items() if relevant(n)}
        self.executed=set()
        self.overlaid=set()
        self.redirect={}
        self.object_regs={}
        self.allocations=[]
        for elf, names in fixtures:
            for name,address,size,kind,sec in elf.symbols(".symtab"):
                if name not in names or not size or elf.sections[sec][1]==8:continue
                original=self.code[name]
                self.code[name]=address
                if original!=address:self.redirect[original&~1]=address
                self.u.mem_write(address&~1,elf.body((name,address,size,kind,sec)))
                self.overlaid.add(name)
            for name,section in zip(elf.names,elf.sections):
                if name.startswith((".gd_",".rodata")) and section[2]&2 and section[5] and section[1]!=8:
                    self.u.mem_write(section[3],elf.data[section[4]:section[4]+section[5]])
        self.visit={address&~1:name for name,address in self.code.items()}
        for name in CORE:
            self.calls.pop(self.syms[name][1]&~1,None)
        self.calls.pop(self.syms["_ZN10GameObject11customSetupEv"][1]&~1,None)
        for name,tag in CALLS.items():self.hook_symbol(name,tag)
        self.calls.update({0x417670:"emptyString",0x419764:"stringInit",0x417f28:"stringFind",
                           0x118c30:"roundf",0x1b6fc8:"rng",0x1b70ec:"replace",
                           0x291108:"pointDefault",0x3f1f20:"ignore",0x3f1f30:"ignore"})
        self.u.mem_unmap(0,0x1000)
        self.u.hook_add(UC_HOOK_MEM_READ_UNMAPPED,self.fault)
        self.u.hook_add(UC_HOOK_CODE,self.hook)
        self.failure=None
        self.vptrs={kind:self.syms[vt][1]+8 for kind,vt in (
            ("base","_ZTV10GameObject"),("ring","_ZTV10RingObject"))}
        # Replace engine slots only; game-level virtuals keep native targets.
        for vt in self.vptrs.values():
            self.slots(vt,{0x48:"getPosition"})
        self.w(MANAGER,MANAGER_VT)
        self.w(PARTICLE_LAYER,LAYER_VT)
        self.w(GLOW_SPRITE,GLOW_VT)
        self.w(PLIST,PARTICLE_VT)
        self.slots(MANAGER_VT,{0x198:"editMode",0x138:"getPlayLayer"})
        self.slots(LAYER_VT,{0x174:"getGameLayer",0xf0:"addChild"})
        self.slots(GLOW_VT,{0x4c:"position",0x74:"visible",0x12c:"opacity",0x144:"blend",
                            0x3c:"scaleX",0x44:"scaleY",0x150:"scale",0x34:"rotation",
                            0x18c:"flipX",0x190:"flipY"})
        self.slots(PARTICLE_VT,{0x278:"particleMode",0x4c:"position",0x74:"visible",
                                0x3c:"scaleX",0x44:"scaleY",0x34:"rotation"})
        self.w(RECT+80,u(case.get("width",44.0)))
        self.w(RECT+84,u(case.get("height",52.0)))

    def slots(self,vt,slots):
        for offset,tag in slots.items():
            fn=VIRTUAL+len(self.calls)*4
            self.w(vt+offset,fn|1)
            self.u.mem_write(fn,b"\x70\x47")
            self.calls[fn]=tag

    def pt(self,a):
        return f(self.r(a+24)),f(self.r(a+28))

    def point(self,a,x,y):
        self.u.mem_write(a+24,pack("<ff",x,y))

    def flag(self,a,offset,value=None):
        if value is None:return self.u.mem_read(a+offset,1)[0]
        self.u.mem_write(a+offset,bytes((value,)))

    def fault(self,uc,access,address,size,value,context):
        self.failure=("unmapped-read",address,size,uc.reg_read(UC_ARM_REG_PC))
        return False

    def label(self,a):
        return {GLOW_SPRITE:"glow",PLIST:"particle",PARTICLE_LAYER:"layer"}.get(a,"object")

    def hook(self,uc,pc,size,ctx):
        if pc in self.redirect:
            uc.reg_write(UC_ARM_REG_PC,self.redirect[pc]);return
        a,b,c,d=(uc.reg_read(r) for r in REGS)
        name=self.visit.get(pc)
        if name:
            self.executed.add(name)
            if name in (KEY,FRAME,DISPATCH,OBJECT,RING):
                self.event({KEY:"keyToFrame",FRAME:"frameToKey",DISPATCH:"dispatch",
                            OBJECT:"baseFactory",RING:"ringFactory"}[name],self.text(a))
            elif name in (INIT,CUSTOM,TYPE,GLOW,RESET,RING_INIT,RING_RESET,DTOR,RING_DTOR):
                self.event(name)
        tag=self.calls.get(pc)
        ret=a
        if tag=="new":
            self.event(tag,a)
            ret=ALLOCATED+len(self.allocations)*0x800
            self.allocations.append(ret)
        elif tag in ("spriteCtor","spriteDtor","operatorDelete"):
            self.event(tag,self.label(a))
            if tag=="spriteCtor":self.point(a+0x500,0,0)
        elif tag=="spriteInit":
            frame=self.text(b)
            self.event(tag,frame)
            ret=int(self.opt.get("asset",True))
        elif tag=="spriteFactory":
            self.event(tag,self.text(a));ret=GLOW_SPRITE
        elif tag=="textureRect":ret=RECT
        elif tag=="rectCtor":
            self.point(a+24,f(b),f(c))
            self.u.mem_write(a+80,pack("<fI",f(d),self.r(uc.reg_read(UC_ARM_REG_SP))))
        elif tag=="manager":ret=MANAGER
        elif tag=="definition":
            self.event(tag,self.text(b));ret=RECT if self.opt.get("definition") else 0
        elif tag=="director":ret=DIRECTOR
        elif tag=="window":self.point(a,480.0,320.0);self.event(tag,480.0,320.0)
        elif tag=="particleFactory":
            self.event(tag,self.text(a));ret=PLIST
        elif tag in ("stopParticle","removeNode","retain","release"):
            self.event(tag,self.label(a))
        elif tag=="getPlayLayer" or tag=="getGameLayer":ret=PARTICLE_LAYER
        elif tag=="editMode":ret=int(self.opt.get("editor",False))
        elif tag=="addChild":self.event(tag,self.label(a),self.label(b),signed(c))
        elif tag=="pointDefault":self.point(a,0,0)
        elif tag=="pointCopy":self.point(a,*self.pt(b))
        elif tag=="getPosition":ret=a+0x500
        elif tag=="localPoint":
            assert b==PARTICLE_LAYER
            x,y=self.pt(c);self.point(a,x-10,y-20);self.event(tag,x,y)
        elif tag=="position":
            self.point(a+0x500,*self.pt(b));self.event(tag,self.label(a),*self.pt(b))
        elif tag in ("scale","scaleX","scaleY","rotation"):
            self.object_regs[self.label(a),tag]=f(b);self.event(tag,self.label(a),f(b))
        elif tag in ("visible","opacity","flipX","flipY","particleMode"):
            self.object_regs[self.label(a),tag]=b;self.event(tag,self.label(a),b)
        elif tag=="blend":self.event(tag,self.label(a),b,c)
        elif tag=="sizeDtor":self.event(tag)
        elif tag=="rng":ret=self.opt.get("random",0)
        elif tag=="roundf":ret=u(float(math.floor(f(a)+.5)))
        elif tag=="replace":
            ret=self.cstr(self.text(a).replace(self.text(b),self.text(c)))
        elif tag=="emptyString":self.w(a,self.cstr(""))
        elif tag=="stringFind":
            ret=self.text(self.r(a)).find(self.text(b),c)
        elif tag=="atoi":
            value=re.match(r"\s*[+-]?[0-9]+",self.text(a))
            ret=int(value[0]) if value else 0
        else:return super().hook(uc,pc,size,ctx)
        uc.reg_write(REGS[0],ret&0xffffffff)
        uc.reg_write(UC_ARM_REG_PC,uc.reg_read(UC_ARM_REG_LR))

    def invoke(self,symbol,*args):
        self.failure=None
        for reg,value in zip(REGS,(*args,0,0,0)):
            self.u.reg_write(reg,value&0xffffffff)
        self.u.mem_write(STOP,b"\x70\x47")
        self.u.reg_write(UC_ARM_REG_SP,PAGE+0x7f000)
        self.u.reg_write(UC_ARM_REG_LR,STOP|1)
        try:self.u.emu_start(self.code[symbol],0,count=160000)
        except UcError as exc:
            if self.opt.get("nullRead") and self.failure:
                assert self.failure[1]==0 and self.failure[2]==4,self.failure
                self.event("nullObjectRead");return 0
            raise AssertionError((symbol,self.failure,self.events[-12:])) from exc
        if self.u.reg_read(UC_ARM_REG_PC)&~1!=STOP:
            raise AssertionError((symbol,hex(self.u.reg_read(UC_ARM_REG_PC)),
                                  hex(self.u.reg_read(UC_ARM_REG_LR)),self.events[-12:]))
        return self.u.reg_read(REGS[0])

    def execute(self):
        entry=self.opt.get("entry",PARSE)
        expected_frame=self.opt["frame"]
        obj=self.invoke(entry,INPUT if entry==PARSE else self.cstr(expected_frame))
        route="ring" if self.opt.get("ring") else "base"
        factory="ringFactory" if route=="ring" else "baseFactory"
        assert (factory,expected_frame) in self.events
        if not self.opt.get("asset",True):
            assert obj==0
            assert (RING_DTOR if route=="ring" else DTOR,) in self.events
            assert self.events[-2 if self.opt.get("nullRead") else -1]==("operatorDelete","object")
            assert ("autorelease",) not in self.events and CUSTOM not in self.executed
            return tuple(self.events),None

        assert obj in self.allocations and self.r(obj)==self.vptrs[route]
        assert ("autorelease",) in self.events
        assert self.text(self.r(obj+0x2dc))==expected_frame
        sprite_frames=[e[1] for e in self.events if e[0]=="spriteInit"]
        assert sprite_frames==([] if self.opt.get("definition") else [
            self.opt.get("sprite",expected_frame)]),sprite_frames
        if entry==PARSE:
            assert self.pt(obj+0x2bc)==self.opt.get("xy",(100.0,110.0))
            assert self.r(obj+0x308)==self.opt["key"]
            assert self.object_regs["object","rotation"]==self.opt.get("rotation",90.0)
            assert self.object_regs["object","flipX"]==1 and self.object_regs["object","flipY"]==0
        if self.opt.get("typeFromFrame"):
            self.invoke(TYPE,obj,self.cstr(expected_frame))
        assert self.r(obj+0x2b0)==self.opt.get("type",0)
        dims=(f(self.r(obj+0x274)),f(self.r(obj+0x278)))
        assert dims==self.opt.get("dims",(44.0,52.0)),dims
        assert self.r(obj+0x310)==self.opt.get("depth",1)
        assert self.flag(obj,0x2e2)==self.opt.get("noCollide",0)
        if "tint" in self.opt:
            assert self.r(obj+0x300)&0xffffff==self.opt["tint"]
            assert f(self.r(obj+0x304))==.25
        if "offset" in self.opt:assert self.pt(obj+0x284)==self.opt["offset"]
        if "plist" in self.opt:
            assert ("particleFactory",self.opt["plist"]) in self.events
            assert ("addChild","layer","particle",self.opt["particleZ"]) in self.events
            assert ("particleMode","particle",2) in self.events
            if entry==PARSE:
                assert self.object_regs["particle","scaleX"]==-1.0
                assert self.object_regs["particle","rotation"]==90.0
        else:
            assert not any(e[0]=="particleFactory" for e in self.events)
        glow=[e[1] for e in self.events if e[0]=="spriteFactory"]
        assert glow==([self.opt["glow"]] if "glow" in self.opt else []),glow
        reverse=self.text(self.invoke(FRAME,self.cstr(expected_frame)))
        assert reverse==self.opt.get("reverse",str(self.opt.get("key",expected_frame)))
        if self.opt.get("rect"):
            self.invoke(RECT_METHOD,RECT+0x200,obj)
            rect=(*self.pt(RECT+0x200+24),f(self.r(RECT+0x250)),f(self.r(RECT+0x254)))
            assert rect==self.opt["rect"],rect
            self.event("hitbox",*rect)
        if self.opt.get("reset"):
            self.flag(obj,0x30d,1)
            if route=="ring":self.flag(obj,0x272,1)
            self.invoke(RING_RESET if route=="ring" else RESET,obj)
            assert self.flag(obj,0x30d)==0
            if route=="ring":assert self.flag(obj,0x272)==0
        # Do not compare pointer words; compare the resource identity and all
        # observed primitive fields instead.
        final=(route,expected_frame,self.r(obj+0x308),self.r(obj+0x2b0),dims,
               self.r(obj+0x310),self.pt(obj+0x2bc),self.pt(obj+0x284),
               self.flag(obj,0x2e2),self.flag(obj,0x30d))
        return tuple(self.events),final


ROUTE={DISPATCH,INIT}
PARSED=ROUTE|{PARSE,DICT,KEY,CUSTOM,GLOW,FRAME}
FAIL_PARSE=ROUTE|{PARSE,DICT,KEY,OBJECT,DTOR}
CASES=[]

def row(name,key,frame,kind=0,**kwargs):
    raw=kwargs.pop("raw",str(key))
    record=f"1,{raw},2,100,3,20,4,1,5,0,6,90"+kwargs.pop("extra","")
    gate=PARSED | ({RING,RING_INIT} if kwargs.get("ring") else {OBJECT})
    if kwargs.get("reset"):gate.add(RING_RESET if kwargs.get("ring") else RESET)
    if kwargs.get("rect"):gate.update((RECT_METHOD,RECT_SIZE))
    CASES.append((name,dict(record=record,key=key,frame=frame,type=kind,**kwargs),gate))

row("solid frame, glow and hitbox",1,"square_01_001.png",
    glow="square_01_glow_001.png",rect=(78.,84.,44.,52.))
row("small spike forces a 30 by 30 base box",8,"spike_01_001.png",2,
    dims=(30.,30.),glow="spike_01_glow_001.png")
row("large spike with signed numeric prefix",39,"spike_02_001.png",2,
    raw=" +39tail",glow="spike_02_glow_001.png")
row("pit alternates sprite while retaining logical frame and depth",9,"pit_01_001.png",2,
    random=0x7fffffff,sprite="pit_03_001.png",depth=2)
row("decorative spike is not a hazard",18,"d_spikes_01_001.png",7,noCollide=1,depth=0)
row("background tint marker stores packed RGB and duration",29,"edit_eTintBGBtn_001.png",7,
    noCollide=1,tint=0x432d17,extra=",7,23,8,45,9,67,10,.25")
row("pad retains the base class and offsets its particle",35,"bump_01_001.png",9,
    glow="bump_01_glow_001.png",offset=(0.,-4.),plist="bumpEffect.plist",particleZ=0)
row("ring subclass creates particles and resets activation",36,"ring_01_001.png",10,
    ring=True,reset=True,dims=(30.,30.),plist="ringEffect.plist",particleZ=3)
for n,kind in enumerate((4,3,6,5),1):
    row(f"front portal {n} selects its matching particle",9+n,f"portal_{n:02}_front_001.png",
        kind,plist=f"portalEffect{n:02}.plist",particleZ=3,depth=10)
row("editor mode omits portal particles",10,"portal_01_front_001.png",4,editor=True,depth=10)
CASES.extend((
    ("generic back portal uses frame-based decoration route",
     dict(entry=DISPATCH,frame="portal_01_back_001.png",typeFromFrame=True,type=7),
     ROUTE|{OBJECT,TYPE,FRAME}),
    ("custom definition bypasses sprite-frame init",
     dict(entry=DISPATCH,frame="custom_test.png",definition=True),ROUTE|{OBJECT,FRAME}),
    ("unknown numeric frame returned verbatim; parser sees failed factory",
     dict(record="1,999,2,20",frame="999",asset=False,nullRead=True),FAIL_PARSE),
    ("missing ID reaches the empty sprite-frame failure boundary",
     dict(record="2,20,3,10",frame="",asset=False,nullRead=True),FAIL_PARSE),
    ("base factory returns null after failed sprite init and deletion",
     dict(entry=DISPATCH,frame="square_01_001.png",asset=False),ROUTE|{OBJECT,DTOR}),
    ("ring factory returns null after failed base sprite init and deletion",
     dict(entry=DISPATCH,frame="ring_01_001.png",asset=False,ring=True),
     ROUTE|{RING,RING_INIT,RING_DTOR}),
))


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("apk",type=Path)
    cli.add_argument("--fixture",type=Path,action="append",default=[])
    cli.add_argument("--trace",action="store_true")
    args=cli.parse_args()
    ref=Elf(apk_lib(args.apk))
    known={s[0] for s in ref.symbols(".dynsym") if relevant(s[0])}
    fixtures=[]
    seen=set()
    for path in args.fixture:
        elf=Elf(path.read_bytes())
        selected={s[0] for s in elf.symbols(".symtab") if s[0] in known and s[2]>0
                  and elf.sections[s[4]][1]!=8}
        if not selected:cli.error(f"no object-flow targets in {path}")
        if selected&seen:cli.error(f"duplicate object-flow bodies in {path}: {selected&seen}")
        seen|=selected
        fixtures.append((elf,selected))
    matched=0
    for name,case,gate in CASES:
        original=ObjectTrial(ref,case,())
        expected=original.execute()
        assert gate<=original.executed,(name,gate-original.executed)
        if args.trace:
            for event in expected[0]:print(event)
        rebuilt=set()
        if fixtures:
            candidate=ObjectTrial(ref,case,fixtures)
            actual=candidate.execute()
            for i,(a,b) in enumerate(zip_longest(expected[0],actual[0])):
                assert a==b,(name,i,a,b)
            assert expected[1]==actual[1],(name,expected[1],actual[1])
            rebuilt=candidate.executed&candidate.overlaid
        differential=gate<=rebuilt
        matched+=differential
        missing=sorted(gate-rebuilt)
        status="differential" if differential else "oracle-only core; missing "+", ".join(missing)
        print(f"PASS {name}: {len(expected[0])} events [{status}; {len(rebuilt)} rebuilt entries executed]")
    print(f"PASS {matched} ARM object-flow differential and {len(CASES)-matched} oracle-only cases")


if __name__=="__main__":main()
