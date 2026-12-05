"""Compare level-entry ARM routines with synthetic Cocos and std::string calls."""
import argparse
from pathlib import Path
from struct import pack, unpack
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_ARM, UC_HOOK_CODE
from unicorn.arm_const import (UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2,
    UC_ARM_REG_R3, UC_ARM_REG_SP, UC_ARM_REG_LR, UC_ARM_REG_PC)
from elf32 import Elf, apk_lib

DICT="_ZN10GameObject17stringSetupToDictESs"
PARSE="_ZN10GameObject16objectFromStringESs"
SETTINGS="_ZN19LevelSettingsObject16objectFromStringESs"
DEFAULT="_ZN19LevelSettingsObject4initEv"
DISPATCH="_ZN10GameObject12createObjectEPKc"
OBJECT="_ZN10GameObject6createEPKc"
LEVEL="_ZN9PlayLayer6createEP11GJGameLevel"
SETTINGS_FACTORY="_ZN19LevelSettingsObject6createEv"
BALL="_ZN10GameObject12getBallFrameEi"
GET_STRING="_ZNK11GJGameLevel14getLevelStringEv"
REGS=(UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3)
PAGE=0x1000000
OO=PAGE+0x1000
SO=PAGE+0x2000
V=PAGE+0x3000
SV=PAGE+0x4000
FN=PAGE+0x5100
STOP=PAGE+0x7000
DI=PAGE+0x8000
AR=PAGE+0x9000
INPUT=PAGE+0xa000
RESULT=INPUT+0x100
ALLOCATED=PAGE+0xc000
LVDATA=PAGE+0xe000

def rawfloat(i): return unpack("<f",pack("<I",i))[0]
def fbits(f): return unpack("<I",pack("<f",f))[0]
def signed(i): return i if i<0x80000000 else i-0x100000000
def rgb(i): return tuple((i>>(8*j))&255 for j in range(3))

class Trial:
    def __init__(self, ref, fixture, symbol, opt):
        self.u=Uc(UC_ARCH_ARM,UC_MODE_ARM)
        self.u.mem_map(0,0x600000)
        self.u.mem_map(PAGE,0x80000)
        for h in ref.sections:
            if h[2]&2 and h[1]!=8 and h[5]:
                self.u.mem_write(h[3],ref.data[h[4]:h[4]+h[5]])
        self.syms={x[0]:x for x in ref.symbols(".dynsym")}
        self.entry=self.syms[symbol][1]
        if fixture:
            for name in (DICT,PARSE,SETTINGS,DEFAULT,DISPATCH,OBJECT,LEVEL,
                         SETTINGS_FACTORY,BALL,GET_STRING):
                fn=next(s for s in fixture.symbols(".symtab") if s[0]==name)
                if name!=SETTINGS:assert fn[1]==self.syms[name][1],name
                if name==symbol:self.entry=fn[1]
                self.u.mem_write(fn[1]&~1,fixture.body(fn))
        self.symbol=symbol
        self.opt=opt
        self.calls={STOP:"stop"}
        self.events=[]
        self.values={}
        self.texts={}
        self.tokens=[]
        self.fields={}
        self.objectKey=0
        self.cursor=PAGE+0x18000
        self.w(OO,V);self.w(SO,SV);self.w(ALLOCATED,V)
        self.u.mem_write(ALLOCATED+4,b"\x77"*0x340)
        self.vtable(V,{0x8:"deletingDtor",0x34:"rotation",0x1d4:"startPos",
                       0x1dc:"flipX",0x1e0:"flipY",0x234:"startRotation",
                       0x264:"tint",0x26c:"tintDuration",0x270:"getObjectKey",
                       0x274:"setObjectKey",0x290:"z"})
        self.vtable(SV,{0x12c:"background",0x134:"ground",0x13c:"track"})
        for name,label in {
            "_ZN7cocos2d12CCDictionary6createEv":"newDict",
            "_ZN7cocos2d7CCArray5countEv":"count",
            "_ZN7cocos2d7CCArray13objectAtIndexEj":"at",
            "_ZN7cocos2d12CCDictionary9setObjectEPNS_8CCObjectERKSs":"put",
            "_ZN7cocos2d12CCDictionary11valueForKeyERKSs":"get",
            "_ZN7cocos2d12CCDictionary12objectForKeyERKSs":"getOrNull",
            "_ZNK7cocos2d8CCString10getCStringEv":"getCString",
            "_ZNK7cocos2d8CCString8intValueEv":"int",
            "_ZNK7cocos2d8CCString9boolValueEv":"bool",
            "_ZNK7cocos2d8CCString10floatValueEv":"float",
            "_ZN7cocos2d8CCString16createWithFormatEPKcz":"format",
            "_ZN10GameObject10keyToFrameEPKc":"frame",
            "_ZN10GameObject7addGlowEv":"glow",
            "_ZN10GameObject11customSetupEv":"setup",
            "_ZN7cocos2d7CCPointC1Eff":"point",
            "_ZN7cocos2d7CCPointD1Ev":"ignore",
            "_ZN10RingObject6createEPKc":"ringRoute",
            "_ZN9PlayLayerC1Ev":"ctor",
            "_ZN10GameObjectC1Ev":"ctor",
            "_ZN19LevelSettingsObjectC1Ev":"ctor",
            "_ZN10GameObject4initEPKc":"init",
            "_ZN9PlayLayer4initEP11GJGameLevel":"init",
            "_ZN7cocos2d8CCObject11autoreleaseEv":"autorelease",
            "_Znwj":"new",
        }.items(): self.hook_symbol(name,label)
        if symbol in (DISPATCH,PARSE):
            self.hook_symbol(OBJECT,"baseRoute")
        if symbol==SETTINGS:self.hook_symbol(SETTINGS_FACTORY,"settingsRoute")
        if symbol==SETTINGS_FACTORY:self.hook_symbol(DEFAULT,"init")
        self.calls.update({0x1b71cc:"split",0x1b73dc:"equal",0x1b6fd4:"rgb",0x1bbb40:"rgb",
            0x3f1f20:"ignore",0x3f1f30:"ignore",0x4181d0:"stringInit",0x418e88:"copy",
            0x418550:"ignore",0x417750:"c_str",0x118af8:"atoi",0x1187ec:"memset",0x118144:"memcpy"})
        self.w(INPUT,self.cstr(opt.get("record","")))
        self.w(LVDATA+0x134,self.cstr(opt.get("record","")))

    def w(self,a,x):self.u.mem_write(a,pack("<I",x&0xffffffff))
    def r(self,a):return unpack("<I",self.u.mem_read(a,4))[0]
    def hook_symbol(self,n,k):self.calls[self.syms[n][1]&~1]=k
    def vtable(self,addr,slots):
        for slot,label in slots.items():
            fn=FN+4*len(self.calls)
            self.w(addr+slot,fn|1)
            self.u.mem_write(fn,b"\x70\x47")
            self.calls[fn]=label
    def text(self,ptr):
        if ptr not in self.texts:
            s=bytes(self.u.mem_read(ptr,128)).split(b"\0",1)[0].decode()
            self.texts[ptr]=s
        return self.texts[ptr]
    def cstr(self,s):
        a=self.cursor
        b=s.encode()+b"\0"
        self.cursor+=(len(b)+3)&~3
        self.u.mem_write(a,b)
        self.texts[a]=s
        return a
    def token(self,s):
        a=self.cursor
        self.cursor+=4
        self.values[a]=s
        return a
    def event(self,*xs):self.events.append(xs)

    def hook(self,u,pc,_size,_):
        tag=self.calls.get(pc)
        if tag is None:return
        if tag=="stop":u.emu_stop();return
        a,b,c,d=(u.reg_read(i) for i in REGS)
        ret=a
        if tag=="c_str":ret=self.r(a)
        elif tag=="stringInit":self.w(a,b)
        elif tag=="copy":self.w(a,self.r(b))
        elif tag=="split":
            delim=self.text(b); line=self.text(a)
            self.event("split",line,delim)
            self.tokens=[self.token(x) for x in (line.split(delim) if line else [])]
            ret=AR
        elif tag=="newDict":ret=DI
        elif tag=="count":ret=len(self.tokens)
        elif tag=="at":ret=self.tokens[b]
        elif tag=="getCString":ret=self.cstr(self.values[a])
        elif tag=="put":
            key=self.text(self.r(c))
            self.fields[key]=b
            self.event("put",key,self.values[b])
        elif tag in ("get","getOrNull"):
            key=self.text(self.r(b))
            ret=self.fields.get(key,0)
            if not ret and tag=="get": ret=self.token("")
        elif tag=="int":ret=int(self.values[a] or 0)
        elif tag=="bool":ret=int(self.values[a] not in ("","0","false"))
        elif tag=="float":ret=fbits(float(self.values[a] or 0))
        elif tag=="atoi":ret=int(self.text(a) or 0)
        elif tag=="equal":ret=int(self.text(self.r(a))==self.text(self.r(b)))
        elif tag=="format":
            self.event(tag,self.text(a),signed(b))
            ret=self.token(self.text(a)%signed(b))
        elif tag=="frame":ret=self.cstr(self.opt["frame"])
        elif tag in ("ringRoute","baseRoute"):
            self.event(tag,self.text(a));ret=OO
        elif tag=="settingsRoute":ret=SO
        elif tag=="getObjectKey":ret=self.objectKey
        elif tag=="setObjectKey":
            self.objectKey=b;self.event(tag,b)
        elif tag=="point":
            self.w(a+24,b);self.w(a+28,c)
        elif tag=="startPos":self.event(tag,rawfloat(self.r(b+24)),rawfloat(self.r(b+28)))
        elif tag in ("rotation","startRotation","tintDuration"):self.event(tag,rawfloat(b))
        elif tag=="rgb":ret=(a&255)|((b&255)<<8)|((c&255)<<16)
        elif tag in ("tint","background","ground"):self.event(tag,*rgb(b))
        elif tag in ("flipX","flipY","track","z"):self.event(tag,b)
        elif tag=="new":
            self.event(tag,a);ret=ALLOCATED
        elif tag=="memset":
            self.event(tag,b,c)
            u.mem_write(a,bytes([b&255])*c)
        elif tag=="memcpy":u.mem_write(a,bytes(u.mem_read(b,c)))
        elif tag=="ctor":
            self.event(tag,self.r(a+4))
            self.w(a,V)
        elif tag=="init":
            self.event(tag,bool(self.opt["init"]))
            ret=int(self.opt["init"])
        elif tag in ("autorelease","deletingDtor","glow","setup"):
            self.event(tag)
        elif tag!="ignore":raise AssertionError(tag)
        u.reg_write(UC_ARM_REG_R0,ret&0xffffffff)
        u.reg_write(UC_ARM_REG_PC,u.reg_read(UC_ARM_REG_LR))

    def run(self):
        u=self.u;s=self.symbol;o=self.opt
        args={DEFAULT:(SO,0),GET_STRING:(RESULT,LVDATA),BALL:(o.get("index",0),0),
              OBJECT:(self.cstr(o.get("frame","block-test.png")),0),
              DISPATCH:(self.cstr(o.get("frame","block-test.png")),0),
              LEVEL:(LVDATA,0),SETTINGS_FACTORY:(0,0)}
        a,b=args.get(s,(INPUT,0))
        u.mem_write(STOP,b"\x70\x47")
        u.reg_write(UC_ARM_REG_R0,a&0xffffffff)
        u.reg_write(UC_ARM_REG_R1,b)
        u.reg_write(UC_ARM_REG_SP,PAGE+0x7f000)
        u.reg_write(UC_ARM_REG_LR,STOP|1)
        u.hook_add(UC_HOOK_CODE,self.hook)
        u.emu_start(self.entry,0,count=120000)
        if (u.reg_read(UC_ARM_REG_PC)&~1)!=STOP:raise AssertionError("function did not return")
        res=u.reg_read(UC_ARM_REG_R0)
        if s==BALL:res=self.text(res)
        if s==GET_STRING:res=self.text(self.r(RESULT))
        if s==DEFAULT:res=(res,tuple(u.mem_read(SO+0x128,6)),self.r(SO+0x130))
        return res, self.events

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("apk",type=Path);p.add_argument("fixture",type=Path)
    a=p.parse_args()
    orig=Elf(apk_lib(a.apk)); fixture=Elf(a.fixture.read_bytes())
    cases=[
        (DICT,"empty token array",{"record":""},
         (DI,[("split","",",")])),
        (DICT,"ordered key/value pairs",{"record":"1,9,2,100,2,104"},
         (DI,[("split","1,9,2,100,2,104",","),("put","1","9"),("put","2","100"),("put","2","104")])),
        (DISPATCH,"ring frame routes to RingObject",{"frame":"ring_01_001.png"},
         (OO,[("ringRoute","ring_01_001.png")])),
        (DISPATCH,"another frame routes to GameObject",{"frame":"block-test.png"},
         (OO,[("baseRoute","block-test.png")])),
        (DEFAULT,"initial settings defaults",{},
         ((1,(40,125,255,0,102,255),0),[])),
        (GET_STRING,"level setup getter copies the string",{"record":"header;obj"},
         ("header;obj",[])),
        (SETTINGS,"header without kS1 keeps defaults",{"record":"kA1,7"},
         (SO,[("split","kA1,7",","),("put","kA1","7")])),
        (SETTINGS,"present kS1 enables colours and track",{"record":"kS1,11,kS2,22,kS3,33,kS4,44,kS5,55,kS6,66,kA1,2"},None),
        (PARSE,"object transforms and key-9 depth",{"record":"1,9,2,100,3,30,4,1,5,0,6,90","frame":"block-test.png"},None),
        (PARSE,"tint channels and duration",{"record":"1,4,2,7,3,8,4,0,5,1,6,45,7,1,8,2,9,3,10,0.5",
          "frame":"edit_eTintGBtn_001.png"},None),
    ]
    for idx in (-1,2,6):
        clamped=max(0,min(idx,3))
        cases.append((BALL,f"ball frame clamp {idx}",{"index":idx},
                      (f"rod_ball_{clamped:02}_001.png",[("format","rod_ball_%02d_001.png",clamped)])))
    for sym,size,label in ((OBJECT,0x318,"object"),(LEVEL,0x254,"play layer"),(SETTINGS_FACTORY,0x134,"settings")):
        for ok in (True,False):
            ev=[("new",size),("memset",0,size),("ctor",0),("init",ok),
                ("autorelease",) if ok else ("deletingDtor",)]
            cases.append((sym,f"{label} factory {'accepts' if ok else 'discards'}",{"init":ok},(ALLOCATED if ok else 0,ev)))
    for sym,label,opt,expected in cases:
        x=Trial(orig,None,sym,opt).run()
        y=Trial(orig,fixture,sym,opt).run()
        assert x==y,(label,x,y)
        if expected is not None:assert y==expected,(label,y,expected)
        if label=="present kS1 enables colours and track":assert y[1][-3:]==[("background",11,22,33),("ground",44,55,66),("track",2)]
        if label=="object transforms and key-9 depth":
            assert y[1][-9:]==[("setObjectKey",9),("z",2),("glow",),("setup",),
                ("flipX",1),("flipY",0),("rotation",90.),("startRotation",90.),("startPos",100.,120.)]
        if label=="tint channels and duration":assert y[1][-2:]==[("tint",1,2,3),("tintDuration",0.5)]
        print("PASS",label)
    print(f"PASS: {len(cases)} original-vs-rebuilt ARM level-entry cases")

if __name__=="__main__":main()
