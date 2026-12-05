"""Pinned ARM init oracle and optional original-vs-rebuilt differential.

Both execution paths use synthetic Cocos nodes, audio, and parser inputs. The
real ARM init and optional rebuilt overlay run the control flow and arithmetic.
"""
import argparse
from collections import Counter
from itertools import zip_longest
import math
from pathlib import Path
from struct import pack, unpack

from unicorn import UcError
from unicorn.arm_const import UC_ARM_REG_PC, UC_ARM_REG_LR, UC_ARM_REG_SP
from check_frames import Trial as FrameTrial, SAVE, STOP, STACK, REGS, MASK
from elf32 import Elf, apk_lib

INIT="_ZN9PlayLayer4initEP11GJGameLevel"
START="_ZN9PlayLayer9startGameEv"
DTOR="_ZN9PlayLayerD1Ev"
SCENE="_ZN9PlayLayer5sceneEP11GJGameLevel"
CREATE="_ZN9PlayLayer6createEP11GJGameLevel"
BASE=0x3000000
GM, LEVEL, ROOT, DIRECTOR, VIEW, CACHE, TEXTURE, AUDIO = range(BASE, BASE+0x8000, 0x1000)
APP=BASE+0x8000
ALLOC=BASE+0x10000
VT=BASE+0x70000
THUNK=BASE+0x90000

ARRAYS=("checkpoints","hazards","active","objects","updates","states","sections")
FIELDS={
    0x148:"settings", 0x150:"checkpoints", 0x158:"background", 0x15c:"ground-tile",
    0x160:"lower-tile", 0x164:"upper-tile", 0x168:"lower-line", 0x16c:"upper-line",
    0x170:"ground-layer", 0x174:"lower-layer", 0x178:"upper-layer", 0x188:"sections",
    0x18c:"hazards", 0x190:"active", 0x194:"updates", 0x19c:"objects",
    0x1a0:"states", 0x1a4:"glitter", 0x1a8:"audio-effects", 0x1d4:"attempt-label",
    0x1e4:"effects", 0x1e8:"ui", 0x1ec:"player", 0x1f0:"level",
    0x218:"normal", 0x21c:"additive", 0x220:"level-layer",
}

DIRECT={
    "_ZN7cocos2d7CCLayer4initEv":"baseInit",
    "_ZN7cocos2d7CCLayerC2Ev":"baseCtor",
    "_ZN7cocos2d7CCPointC1Ev":"zeroPoint",
    "_ZN7cocos2d7CCScene6createEv":"scene",
    "_ZN11AppDelegate3getEv":"app",
    "_Znwj":"allocate",
    "_ZdlPv":"delete",
    "_ZN7cocos2d8CCObject11autoreleaseEv":"autorelease",
    "_ZN7cocos2d6CCNode8addChildEPS0_i":"addChild",
    "_ZN7cocos2d7CCLayerD2Ev":"baseDtor",
    "_ZN7cocos2d7CCLayer6createEv":"layer",
    "_ZN7cocos2d10CCDirector14sharedDirectorEv":"director",
    "_ZN7cocos2d10CCDirector10getWinSizeEv":"window",
    "_ZN7cocos2d10CCDirector13getOpenGLViewEv":"view",
    "_ZN7cocos2d8CCObject6retainEv":"retain",
    "_ZN7cocos2d8CCObject7releaseEv":"release",
    "_ZN7cocos2d7CCArray6createEv":"array",
    "_ZN7cocos2d14CCTextureCache18sharedTextureCacheEv":"textureCache",
    "_ZN7cocos2d14CCTextureCache8addImageEPKc":"texture",
    "_ZN7cocos2d17CCSpriteBatchNode6createEPNS_11CCTexture2DEj":"batch",
    "_ZN7cocos2d20CCParticleSystemQuad6createEPKc":"particle",
    "_ZN7cocos2d16CCParticleSystem10stopSystemEv":"stopParticle",
    "_ZN7cocos2d8CCSprite6createEPKc":"sprite",
    "_ZN7cocos2d8CCSprite25createWithSpriteFrameNameEPKc":"frame",
    "_ZN7cocos2d11CCTexture2D16setTexParametersEPNS_12_ccTexParamsE":"texParams",
    "_ZN7cocos2d8CCSprite14getTextureRectEv":"rect",
    "_ZN7cocos2d8CCSprite8setFlipXEb":"flipX",
    "_ZN7cocos2d6CCNode8getScaleEv":"getScale",
    "_ZN7cocos2d7CCPointC1Eff":"point",
    "_ZN7cocos2d7CCPointC1ERKS0_":"pointCopy",
    "_ZN7cocos2d7CCPointaSERKS0_":"pointCopy",
    "_ZN7cocos2d7CCPointD1Ev":"ignore",
    "_ZN7cocos2d6CCRectC1ERKS0_":"rectCopy",
    "_ZN7cocos2d6CCRectD1Ev":"rectDtor",
    "_ZN7cocos2d6CCSizeD1Ev":"sizeDtor",
    "_ZN11GameManager11sharedStateEv":"gameManager",
    "_ZN18GameEffectsManager6createEP9PlayLayer":"effects",
    "_ZN7UILayer6createEv":"ui",
    "_ZN12PlayerObject6createEiPN7cocos2d7CCLayerE":"player",
    "_ZN11GameManager11colorForIdxEi":"colorForIdx",
    "_ZN12PlayerObject14setSecondColorERKN7cocos2d10_ccColor3BE":"secondaryColor",
    "_ZN9PlayLayer22createObjectsFromSetupESs":"parse",
    "_ZN19LevelSettingsObject6createEv":"defaultSettings",
    "_ZN13CocosDenshion17SimpleAudioEngine12sharedEngineEv":"sharedAudio",
    "_ZN13CocosDenshion17SimpleAudioEngine19stopBackgroundMusicEb":"stopMusic",
    "_ZN13CocosDenshion17SimpleAudioEngine22preloadBackgroundMusicEPKc":"preload",
    "_ZN10LevelTools16getAudioFileNameEi":"audioFile",
    "_ZN10LevelTools14getAudioStringEi":"audioString",
    "_ZN17AudioEffectsLayer6createESs":"audioEffects",
    "_ZN7cocos2d13CCLabelBMFont6createEPKcS2_fNS_15CCTextAlignmentENS_7CCPointE":"label",
    "_ZN7cocos2d11CCDelayTime6createEf":"delay",
    "_ZN7cocos2d10CCCallFunc6createEPNS_8CCObjectEMS1_FvvE":"callback",
    "_ZN7cocos2d10CCSequence6createEPNS_18CCFiniteTimeActionEz":"sequence",
    "_ZN7cocos2d6CCNode9runActionEPNS_8CCActionE":"runAction",
    "_ZN9PlayLayer12updateCameraEf":"camera",
    "_ZN9PlayLayer16updateVisibilityEv":"visibility",
    "_ZN9PlayLayer14tintBackgroundEN7cocos2d10_ccColor3BEf":"tintBackground",
    "_ZN9PlayLayer10tintGroundEN7cocos2d10_ccColor3BEf":"tintGround",
    "_ZN9PlayLayer15toggleAudioRainEb":"rain",
    "_ZN9PlayLayer13toggleGlitterEb":"toggleGlitter",
    "_ZN9PlayLayer16animateOutGroundEb":"animateGround",
    "_ZN11GameManager10resetMusicEv":"resetMusic",
    "_ZN7cocos2d6CCNode14scheduleUpdateEv":"schedule",
    "_ZN9PlayLayer10resetLevelEv":"resetLevel",
}
GRAPH=(
    ("root","level-layer",1),("level-layer","normal",1),("level-layer","additive",0),
    ("root","ground-layer",3),("root","lower-layer",4),("root","upper-layer",4),
    ("level-layer","glitter",0),("root","background",-1),("ground-layer","ground-tile",2),
    ("lower-layer","lower-tile",5),("upper-layer","upper-tile",5),
    ("lower-layer","lower-line",6),("upper-layer","upper-line",6),("root","ui",10),
    ("normal","player",10),("ground-layer","ground-line",3),("background","audio-effects",1),
    ("ground-layer","shadow-left",3),("ground-layer","shadow-right",3),("level-layer","attempt-label",3),
)

SLOTS={
    "gm":{0x19c:"editMode",0x13c:"setCurrent",0x194:"wasHigh",0x1b0:"playerFrame",
          0x1b8:"playerColor",0x1c0:"playerColor2"},
    "level":{0x140:"levelString",0x160:"track"},
    "settings":{0x128:"bgColor",0x130:"groundColor"},
    "app":{0x34:"publishScene"},
    "batch":{0xf0:"addChild",0x130:"blend"},
    "view":{0x30:"viewScale",0x34:"viewScaleMax",0x38:"viewScaleH",0x3c:"viewScaleW",
            0x48:"viewLeft",0x4c:"viewRight"},
    "node":{0x18:"setTag",0xec:"addDefaultChild",0xf0:"addChild",0x4c:"position",0x74:"visible",0x7c:"anchor",
            0x3c:"scaleX",0x44:"scaleY",
            0x150:"scale",0x164:"getTexture",0x188:"setRect",0x134:"color",
            0x12c:"opacity",0x130:"getColor",0x144:"blend"},
    "particle":{0x278:"particleMode",0x150:"particlePosVar",0x4c:"position",0x210:"particleStartColor",
                0x220:"particleEndColor"},
}
LAYER_NAMES=("level-layer","ground-layer","lower-layer","upper-layer")
SPRITE_NAMES={
    "game_bg_01_001.png":("background",),"groundSquare_001.png":("ground-tile",),
    "whiteSquare60_001.png":("lower-tile","upper-tile"),
    "floorLine_001.png":("lower-line","upper-line","ground-line"),
    "groundSquareShadow_001.png":("shadow-left","shadow-right"),
}
def f(bits): return unpack("<f",pack("<I",bits))[0]
def u(value): return unpack("<I",pack("<f",value))[0]
def i(bits): return bits if bits < (1<<31) else bits-(1<<32)

class InitTrial(FrameTrial):
    def __init__(self, ref, case, fixtures=()):
        super().__init__(ref)
        self.case=case
        self.next=SAVE
        self.uc.mem_map(BASE,0xa0000)
        self.names={GM:"gm",LEVEL:"level",ROOT:"root",DIRECTOR:"director",VIEW:"view",
                    CACHE:"texture-cache",TEXTURE:"texture",AUDIO:"simple-audio",APP:"app",0:None}
        self.allocated=ALLOC
        self.events=[]
        self.graph=[]
        self.owner=Counter()
        self.uses=Counter()
        self.pointers={}
        self.current=None
        self.scene=None
        self.scene_tag=None
        self.scene_root=None
        self.colors={}
        self.scales={}
        self.callback=None
        self.redirects={}
        self.full={s[0]:s for s in ref.symbols(".dynsym") if s[0]}
        self.custom={}
        # Direct callees are identified by symbol (and stripped helpers below
        # by pinned ABI address), never init-local call site or output trace.
        for symbol,tag in DIRECT.items():
            sym=self.ref.get(symbol)
            if sym is None:
                raise AssertionError(f"Unknown direct dependency {symbol}: {tag}")
            self.custom[sym[1]&~1]=tag
        self.custom.update({0x1187ec:"memset",0x118144:"memcpy",0x1186e4:"round",0x1181ec:"ceil",0x19286c:"random",
                            0x192878:"rgb",0x1928f0:"color4",0x418550:"stringDtor"})
        self.slotmap={}
        for j,(kind,slots) in enumerate(SLOTS.items()):
            vt=VT+j*0x400
            self.slotmap[kind]=vt
            for offset in range(0,0x300,4):
                pc=THUNK+j*0x300+offset
                self.w(vt+offset,pc|1)
                self.custom[pc]=slots.get(offset,"unknownSlot")
                self.uc.mem_write(pc,b"\x70\x47")
        self.w(ROOT,self.slotmap["node"])
        self.w(APP,self.slotmap["app"])
        self.w(GM,self.slotmap["gm"])
        self.w(LEVEL,self.slotmap["level"])
        self.w(VIEW,self.slotmap["view"])
        self.pointers[TEXTURE]=TEXTURE+0x200
        self.rect(TEXTURE+0x200,(0,0,128,128))
        self.code={n:self.ref[n][1] for n in (INIT,START,DTOR,SCENE,CREATE)}
        self.overlaid=set()
        for fixture,symbols in fixtures:
            self.overlay(fixture,symbols)
        self.w(ROOT+0x198,self.new("extra-legacy-array") if case.get("optional_array") else 0)
        if case.get("optional_array"):self.owner["extra-legacy-array"]=1
        self.w(ROOT+0x248,7)
        self.w(ROOT+0x24c,9)
        self.w(ROOT+0x214,1)

    def overlay(self, elf, symbols):
        candidates={s[0]:s for s in elf.symbols(".symtab") if s[0] in symbols and s[2]>0
                    and elf.sections[s[4]][1]!=8}
        if set(candidates)!=set(symbols):
            raise AssertionError(f"Missing rebuilt implementation(s): {set(symbols)-set(candidates)}")
        self.overlaid.update(candidates)
        for name,sym in candidates.items():
            if not sym[1]&1:raise AssertionError(f"Expected Thumb fixture: {name}")
            original=self.ref[name][1]
            if original!=sym[1]:
                # The fixture linker can safely place an oversized candidate in
                # a spare address. Redirect incoming ARM control flow in the
                # emulator only, preserving LR so callers still return normally.
                self.redirects[original&~1]=sym[1]
            self.code[name]=sym[1]
            self.uc.mem_write(sym[1]&~1,elf.body(sym))
        for n,h in zip(elf.names,elf.sections):
            # NOBITS symbol stubs must never overwrite the original code or
            # tables. A real file-backed fixture section can supply constants.
            if h[2]&2 and h[5] and h[1]!=8 and n.startswith((".gd_",".rodata")):
                self.uc.mem_write(h[3],elf.data[h[4]:h[4]+h[5]])

    def new(self,name,kind="node"):
        a=self.allocated; self.allocated+=0x1000
        assert self.allocated<VT,"synthetic heap exhausted"
        self.names[a]=name
        self.w(a,self.slotmap[kind])
        self.rect(a+0x200,(0,0,128,128))
        return a

    def next_named(self,category,names,kind="node"):
        index=self.uses[category];self.uses[category]+=1
        return self.new(names[index],kind)

    def name(self,a):
        if a not in self.names:raise AssertionError(f"Invalid fixture object {a:#x}")
        return self.names[a]

    def point(self,a,x,y):self.uc.mem_write(a+24,pack("<ff",x,y))
    def xy(self,a):return unpack("<ff",self.uc.mem_read(a+24,8))
    def rect(self,a,xywh):
        self.uc.mem_write(a+48,pack("<ff",*xywh[:2]))
        self.uc.mem_write(a+80,pack("<ff",*xywh[2:]))

    def event(self,*values):self.events.append(values)

    def call(self, uc, pc, size, ctx):
        if pc in self.redirects:
            uc.reg_write(UC_ARM_REG_PC,self.redirects[pc])
            return
        tag=self.custom.get(pc)
        if tag is None:return super().call(uc,pc,size,ctx)
        a,b,c,d=(uc.reg_read(k) for k in REGS)
        lr=uc.reg_read(UC_ARM_REG_LR)
        ret=a
        if tag=="unknownSlot":raise AssertionError(f"Unexpected vslot {(pc-THUNK)%0x300:#x} on {a:#x}, LR={lr:#x}")
        if tag=="baseInit":
            self.event(tag,self.name(a));ret=int(self.case["base_ok"])
        elif tag=="baseCtor":
            self.event(tag,self.name(a))
        elif tag=="zeroPoint":self.point(a,0,0)
        elif tag=="allocate":
            self.event(tag,a);ret=ROOT
        elif tag=="memset":self.uc.mem_write(a,bytes([b&255])*c)
        elif tag=="memcpy":self.uc.mem_write(a,bytes(self.uc.mem_read(b,c)))
        elif tag in ("delete","autorelease"):self.event(tag,self.name(a))
        elif tag=="scene":
            self.event(tag);ret=self.new("scene")
        elif tag=="app":ret=APP
        elif tag=="publishScene":
            assert a==APP
            self.scene=self.name(b);self.event(tag,self.scene)
        elif tag=="addDefaultChild":
            assert self.name(a)=="scene"
            self.scene_root=self.name(b);self.event(tag,self.name(a),self.scene_root)
        elif tag=="setTag":
            assert self.name(a)=="scene"
            self.scene_tag=b;self.event(tag,self.scene_tag)
        elif tag=="baseDtor":
            self.event(tag,self.name(a))
            # Built-in graph ownership remains with the engine. This records
            # the scene edges relinquished by the synthetic base destructor.
            self.event("graphTeardown",tuple(self.graph))
        elif tag=="gameManager":ret=GM
        elif tag=="director":ret=DIRECTOR
        elif tag=="view":ret=VIEW
        elif tag=="window":
            assert b==DIRECTOR
            self.point(a,*self.case["viewport"]);self.event(tag,*self.case["viewport"])
        elif tag=="textureCache":ret=CACHE
        elif tag=="texture":
            assert a==CACHE
            self.event(tag,self.string(b));ret=TEXTURE
        elif tag=="layer":ret=self.next_named(tag,LAYER_NAMES)
        elif tag=="array":ret=self.next_named(tag,ARRAYS)
        elif tag=="batch":
            self.event(tag,self.name(a),b)
            ret=self.next_named(tag,("normal","additive"),"batch")
        elif tag in ("sprite","frame"):
            filename=self.string(a)
            self.event(tag,filename)
            ret=self.next_named(filename,SPRITE_NAMES[filename])
        elif tag=="particle":
            self.event(tag,self.string(a));ret=self.new("glitter","particle")
        elif tag in ("retain","release"):
            name=self.name(a);self.owner[name]+=1 if tag=="retain" else -1
            assert self.owner[name]>=0, (tag,name)
            self.event(tag,name)
        elif tag=="addChild":
            parent,child=self.name(a),self.name(b)
            assert child is not None and parent is not None
            record=(parent,child,i(c));self.graph.append(record);self.event(tag,*record)
        elif tag=="setCurrent":
            assert a==GM
            self.current=self.name(b);self.event(tag,self.current)
        elif tag in ("editMode","wasHigh"):
            assert a==GM
            self.event(tag,b)
        elif tag=="random":ret=self.case["random"]
        elif tag in ("round","ceil"):
            x=unpack("<d", pack("<II", a,b))[0]
            y=math.copysign(math.floor(abs(x)+.5),x) if tag=="round" else math.ceil(x)
            ret,hi=unpack("<II",pack("<d",y));uc.reg_write(REGS[1],hi)
        elif tag in ("rgb","color4"):
            if tag=="rgb":ret=a|(b<<8)|(c<<16)
            else:
                # color4 is a hidden-result function taking rgba by value.
                self.uc.mem_write(a,pack("<ffff",*((b>>(8*k)&255)/255 for k in range(4))))
        elif tag=="point":self.point(a,f(b),f(c))
        elif tag=="pointCopy":self.point(a,*self.xy(b))
        elif tag=="rectCopy":self.uc.mem_write(a,bytes(self.uc.mem_read(b,88)))
        elif tag=="rect":ret=a+0x200
        elif tag in ("rectDtor","sizeDtor"):self.event(tag)
        elif tag=="texParams":
            self.event(tag,self.name(a),tuple(unpack("<IIII",self.uc.mem_read(b,16))))
        elif tag=="setRect":
            self.event(tag,self.name(a),*unpack("<ff",self.uc.mem_read(b+48,8)),
                       *unpack("<ff",self.uc.mem_read(b+80,8)))
        elif tag in ("ignore","stringDtor"):pass
        elif tag=="getTexture":ret=TEXTURE
        elif tag in ("viewScale","viewScaleMax","viewScaleH","viewScaleW","viewLeft","viewRight"):
            w,_=self.case["viewport"]
            scale=self.case.get("view_scale",1.0)
            ret=u({"viewScale":scale,"viewScaleMax":scale,"viewScaleH":scale,
                   "viewScaleW":scale,"viewLeft":0.0,"viewRight":w}[tag])
        elif tag in ("position","particlePosVar"):
            p=self.xy(b);self.pointers[a]=p
            self.event(tag,self.name(a),*p)
        elif tag=="anchor":self.event(tag,self.name(a),*self.xy(b))
        elif tag in ("scale","scaleX","scaleY"):
            self.scales[(a,tag)]=f(b)
            self.event(tag,self.name(a),f(b))
        elif tag=="getScale":ret=u(self.scales.get((a,"scale"),1.0))
        elif tag=="blend":self.event(tag,self.name(a),b,c)
        elif tag in ("opacity","visible","particleMode","flipX"):
            self.event(tag,self.name(a),b)
        elif tag in ("color","secondaryColor"):
            col=bytes(self.uc.mem_read(b,3))
            if tag=="color":self.colors[a]=col
            self.event(tag,self.name(a),tuple(col))
        elif tag=="getColor":
            col=self.colors.get(a,b"\x37\x88\xcf")
            self.uc.mem_write(a+0x280,col);ret=a+0x280
        elif tag in ("particleStartColor","particleEndColor"):
            self.event(tag,self.name(a),tuple(unpack("<ffff",self.uc.mem_read(b,16))))
        elif tag=="stopParticle":self.event(tag,self.name(a))
        elif tag=="effects":
            self.event(tag,self.name(a));ret=self.new("effects")
        elif tag=="ui":ret=self.new("ui")
        elif tag=="playerFrame":ret=15
        elif tag=="playerColor":ret=3
        elif tag=="playerColor2":ret=9
        elif tag=="player":
            self.event(tag,a,b);ret=self.new("player")
        elif tag=="colorForIdx":
            assert a==GM and b in (3,9), (a,b)
            self.event(tag,b)
            ret=0x0100+(3*b<<16)+b
        elif tag=="levelString":
            assert b==LEVEL
            self.set_string(a,"fixture:level");self.event(tag,self.name(b))
        elif tag=="parse":
            self.event(tag,self.name(a),self.value(b))
            if self.case["parsed_settings"]:
                p=self.new("parsed-settings","settings")
                self.w(a+0x148,p)
                self.owner["parsed-settings"]+=1
                self.event("parserOwns","parsed-settings")
        elif tag=="defaultSettings":
            self.event(tag);ret=self.new("default-settings","settings")
        elif tag=="track":
            assert a==LEVEL
            ret=self.case["track"];self.event(tag,ret)
        elif tag=="audioFile":
            self.event(tag,a);ret=self.reserve(f"track-{a}.ogg")
        elif tag=="audioString":
            self.event(tag,b);self.set_string(a,f"track-{b}")
        elif tag=="sharedAudio":ret=AUDIO
        elif tag=="stopMusic":
            self.event(tag,self.name(a),b)
        elif tag=="preload":
            self.event(tag,self.name(a),self.string(b))
        elif tag=="audioEffects":
            self.event(tag,self.value(a));ret=self.new("audio-effects")
        elif tag=="label":
            stack=uc.reg_read(UC_ARM_REG_SP)
            self.event(tag,self.string(a),self.string(b),f(c),d,*self.xy(self.word(stack)))
            ret=self.new("attempt-label")
        elif tag=="delay":
            self.event(tag,f(a));ret=self.new("delay")
        elif tag=="callback":
            self.callback=(a,b,c)
            self.event(tag,self.name(a),"startGame" if b==self.ref[START][1] else hex(b),c)
            ret=self.new("callback")
        elif tag=="sequence":
            self.event(tag,self.name(a),self.name(b),c);ret=self.new("sequence")
        elif tag=="runAction":self.event(tag,self.name(a),self.name(b))
        elif tag=="camera":self.event(tag,self.name(a),f(b))
        elif tag in ("visibility","resetLevel","schedule","resetMusic"):
            self.event(tag,self.name(a))
        elif tag in ("rain","toggleGlitter","animateGround"):
            self.event(tag,self.name(a),b)
        elif tag in ("bgColor","groundColor"):
            self.event(tag,self.name(a));ret={"bgColor":0x334455,"groundColor":0x667788}[tag]
        elif tag in ("tintBackground","tintGround"):
            self.event(tag,self.name(a),b&0xffffff,f(c))
        else:raise AssertionError(f"Unhandled fixture call {tag} at {pc:#x}")
        uc.reg_write(REGS[0],ret&MASK)
        uc.reg_write(UC_ARM_REG_PC,lr)

    def run(self,name,*args):
        for reg,value in zip(REGS,args):self.uc.reg_write(reg,value)
        self.uc.reg_write(UC_ARM_REG_SP,STACK)
        self.uc.reg_write(UC_ARM_REG_LR,STOP|1)
        try:self.uc.emu_start(self.code[name],0,count=90000)
        except UcError as error:
            pc=self.uc.reg_read(UC_ARM_REG_PC)
            lr=self.uc.reg_read(UC_ARM_REG_LR)
            raise AssertionError(f"{name}: {error}; PC={pc:#x}, LR={lr:#x}, latest={self.events[-4:]}") from error
        assert self.uc.reg_read(UC_ARM_REG_PC)&~1 == STOP,("did not return",name)
        return self.uc.reg_read(REGS[0])

    def execute(self):
        entry=self.case.get("entry",INIT)
        ret=self.run(entry,*((ROOT,LEVEL) if entry==INIT else (LEVEL,)))
        if not self.case["base_ok"]:
            assert ret==0,ret
            if entry==INIT:
                assert self.events==[("baseInit","root")],self.events
                assert self.word(ROOT+0x248)==7 and self.word(ROOT+0x24c)==9
            else:
                assert self.events==[("allocate",0x254),("baseCtor","root"),("baseInit","root"),
                                     ("setCurrent",None),("baseDtor","root"),("graphTeardown",()),
                                     ("delete","root")],self.events
            assert not self.graph and self.current is None
            return self.events
        if entry==SCENE:
            assert self.name(ret)=="scene" and self.scene=="scene" and self.scene_root=="root"
            assert self.scene_tag==5
            assert self.events[:3]==[("scene",),("publishScene","scene"),("allocate",0x254)]
            assert self.events[-3:]==[("autorelease","root"),("addDefaultChild","scene","root"),("setTag",5)]
        elif entry==CREATE:
            assert self.name(ret)=="root" and self.events[-1]==("autorelease","root")
        else:assert ret==1
        actual={offset:self.name(self.word(ROOT+offset)) for offset in FIELDS}
        expected=FIELDS|{0x148:"parsed-settings" if self.case["parsed_settings"] else "default-settings"}
        assert actual==expected,(actual,expected)
        app_flags=(tuple(self.uc.mem_read(ROOT+off,1)[0] for off in (0x1e0,0x1b5,0x214,0x227)),
                   self.word(ROOT+0x248),self.word(ROOT+0x24c))
        assert app_flags==((0,1,0,1),0,0),app_flags
        assert self.xy(ROOT+0x228)==(0.0,105.0)
        assert self.word(ROOT+0x1c4)==self.case["style"]
        self.event("initFields",tuple(actual.items()),app_flags,self.word(ROOT+0x1c4))
        assert ("resetLevel","root") not in self.events,"gameplay started before deferred callback"
        assert ("visible","player",0) in self.events
        assert ("preload","simple-audio",f"track-{self.case['track']}.ogg") in self.events
        assert self.callback==(ROOT,self.ref[START][1],0)
        assert self.current=="root"
        assert set(child for _,child,_ in self.graph).isdisjoint(self.owner)
        assert tuple(self.graph)==GRAPH,self.graph
        assert tuple(ev[1] for ev in self.events if ev[0]=="retain")==(
            ("level",)+ARRAYS[:6]+("effects","sections")+
            (() if self.case["parsed_settings"] else ("default-settings",))
        )
        assert ("blend","additive",770,1) in self.events
        self.event("fireDeferred")
        self.run(START,ROOT)
        assert self.events[-3:]==[("schedule","root"),("visible","player",1),("resetLevel","root")],self.events[-5:]
        start=len(self.events)
        self.run(DTOR,ROOT)
        assert self.current is None
        assert not any(self.owner.values()),self.owner
        releases=tuple(ev[1] for ev in self.events[start:] if ev[0]=="release")
        expected=("effects","sections","level","hazards","active","objects")
        if self.case.get("optional_array"):expected+=("extra-legacy-array",)
        expected+=("updates","checkpoints","states",actual[0x148])
        assert releases==expected,releases
        assert self.events[-2][0]=="baseDtor" and self.events[-1][0]=="graphTeardown"
        return self.events

CASES={
    "base init failure":dict(base_ok=False,parsed_settings=False,viewport=(480,320),track=0,random=0,style=1),
    "default settings and deferred lifecycle":dict(base_ok=True,parsed_settings=False,viewport=(480,320),track=0,random=0,style=1),
    "parsed settings, wide viewport and optional ownership":dict(base_ok=True,parsed_settings=True,viewport=(736,414),track=4,random=0x60000000,style=3,optional_array=True,view_scale=1.5),
}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("apk",type=Path)
    parser.add_argument("fixture",type=Path,nargs="?",help="linked PlayLayer::init candidate ELF; omit for original-only oracle")
    parser.add_argument("--scene-fixture",type=Path,help="optional ELF implementing PlayLayer::scene")
    parser.add_argument("--create-fixture",type=Path,help="optional ELF implementing PlayLayer::create")
    parser.add_argument("--start-fixture",type=Path,help="optional ELF implementing PlayLayer::startGame")
    args=parser.parse_args()
    elf=Elf(apk_lib(args.apk))
    fixtures=tuple((Elf(path.read_bytes()),{symbol}) for path,symbol in
                   ((args.fixture,INIT),(args.scene_fixture,SCENE),
                    (args.create_fixture,CREATE),(args.start_fixture,START)) if path)
    cases=CASES.copy()
    cases["create failure releases its allocation"]=dict(CASES["base init failure"],entry=CREATE)
    cases["scene publishes and owns initialized layer"]=dict(
        CASES["default settings and deferred lifecycle"],entry=SCENE)
    for name,case in cases.items():
        original=InitTrial(elf,case).execute()
        if fixtures:
            rebuilt=InitTrial(elf,case,fixtures).execute()
            for step,(a,b) in enumerate(zip_longest(original,rebuilt)):
                if a!=b:raise AssertionError(f"{name}: event {step}: original {a!r}, rebuilt {b!r}")
        print(f"PASS {name}: {len(original)} events")
    print(f"PASS {len(cases)} ARM init "+("differential cases" if fixtures else "reference-oracle cases (no candidate run)"))
    if fixtures:
        print("Overlaid rebuilt symbols: "+", ".join(sorted(n for _,ns in fixtures for n in ns)))

if __name__=="__main__":main()
