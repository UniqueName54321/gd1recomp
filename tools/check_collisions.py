"""Differential ARM collision cases using synthetic Cocos scene objects."""
import argparse
from pathlib import Path
from struct import pack, unpack
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_ARM, UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R3, UC_ARM_REG_SP, UC_ARM_REG_LR, UC_ARM_REG_PC
from elf32 import Elf, apk_lib

PLAYER=0x1000000
PLAY=PLAYER+0x1000
GM=PLAYER+0x2000
ARR=PLAYER+0x3000
HAZARDS=PLAYER+0x4000
V=PLAYER+0x50000
FN=PLAYER+0x51000
STOP=PLAYER+0x52000
REGS=(UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3)
PLAY_COLL="_ZN9PlayLayer15checkCollisionsEf"
CONTACT="_ZN12PlayerObject18collidedWithObjectEfP10GameObject"
SNAP="_ZN12PlayerObject21checkSnapJumpToObjectEP10GameObject"
INTERSECTS="_ZN7cocos2d6CCRect20CCRectIntersectsRectERKS0_S2_"

def bits(f):return unpack("<I",pack("<f",f))[0]
def fl(u):return unpack("<f",pack("<I",u))[0]
def object_(type_,at,size=(30,30),disabled=False,activated=False,key=1):
    return dict(type=type_,at=at,size=size,disabled=disabled,activated=activated,key=key)

class Case:
    def __init__(self,ref,patch,symbol,opt):
        self.ref=ref;self.opt=opt;self.symbol=symbol
        self.syms={s[0]:s for s in ref.symbols(".dynsym")}
        self.original=self.syms[symbol];self.s=self.original
        self.cpu=Uc(UC_ARCH_ARM,UC_MODE_ARM)
        self.cpu.mem_map(0,0x600000)
        self.cpu.mem_map(PLAYER,0x70000)
        for h in ref.sections:
            if h[2]&2 and h[1]!=8:
                self.cpu.mem_write(h[3],ref.data[h[4]:h[4]+h[5]])
        self.foreign={}
        if patch:
            entries={s[0]:s for s in patch.symbols(".symtab")}
            self.s=entries[symbol]
            for n,s in entries.items():
                if n in self.syms and s[1]!=self.syms[n][1]:
                    self.foreign[n]=s[1]&~1
            self.cpu.mem_write(self.s[1]&~1,patch.body(self.s))
            if symbol==PLAY_COLL and opt.get("integrated"):
                contact=entries[CONTACT]
                self.cpu.mem_write(contact[1]&~1,patch.body(contact))
            if symbol==PLAY_COLL:
                sect=patch.names.index(".gd_collision_table")
                self.cpu.mem_write(0x45addc,patch.span(0x45addc,32,sect))
        self.events=[];self.calls={};self.arrays={ARR:[],HAZARDS:[]};self.objects={}
        self.which=[]
        self.p(PLAYER+0x500,opt.get("pos",(130.,200.)))
        self.p(PLAYER+0x390,opt.get("previous",opt.get("pos",(130.,200.))))
        self.f64(PLAYER+0x368,opt.get("vy",-3.))
        self.f64(PLAYER+0x378,opt.get("snapOffset",0.))
        self.b(PLAYER+0x3cc,opt.get("fly",False))
        self.b(PLAYER+0x3cd,opt.get("flipped",False))
        self.b(PLAY+0x1b7,True)
        self.w(PLAY+0x1ec,PLAYER);self.w(PLAY+0x188,ARR);self.w(PLAY+0x18c,HAZARDS)
        self.w(PLAY+0x140,bits(opt.get("bottom",120.)))
        self.w(PLAY+0x144,bits(opt.get("top",300.)))
        for obj in opt.get("objects",[]):
            self.which.append(PLAYER+0x9000+len(self.which)*0x1000)
            self.objects[self.which[-1]]=dict(obj)
            self.p(self.which[-1]+0x500,obj["at"])
        for i,ids in enumerate(opt.get("sections",[[],list(range(len(self.which))),[]])):
            address=PLAYER+0x6000+0x200*i
            self.arrays[ARR].append(address)
            self.arrays[address]=[self.which[idx] for idx in ids]
        if "last" in opt:self.w(PLAYER+0x384,self.which[opt["last"]])
        self.setup_hooks()

    def w(self,a,v):self.cpu.mem_write(a,pack("<I",v&0xffffffff))
    def r(self,a):return unpack("<I",self.cpu.mem_read(a,4))[0]
    def b(self,a,v):self.cpu.mem_write(a,bytes([int(v)]))
    def rb(self,a):return self.cpu.mem_read(a,1)[0]
    def f64(self,a,v):self.cpu.mem_write(a,pack("<d",v))
    def rf64(self,a):return unpack("<d",self.cpu.mem_read(a,8))[0]
    def p(self,a,xy):self.cpu.mem_write(a+24,pack("<ff",*xy))
    def rp(self,a):return unpack("<ff",self.cpu.mem_read(a+24,8))
    def box(self,a,rect):
        x,y,w,h=rect
        self.cpu.mem_write(a+48,pack("<ff",x,y))
        self.cpu.mem_write(a+80,pack("<ff",w,h))
    def named(self,symbol,label):
        self.calls[self.syms[symbol][1]&~1]=label
        if symbol in self.foreign:self.calls[self.foreign[symbol]]=label
    def ident(self,address):return self.which.index(address) if address in self.which else -1
    def event(self,*v):self.events.append(v)

    def setup_hooks(self):
        for i,(slot,label) in enumerate({
            0x48:"getPosition",0x4c:"setPosition",
            0x1c8:"rect",0x1cc:"scaledRect",0x204:"objectKey",
            0x20c:"getType",0x22c:"getIsDisabled",0x280:"getHasBeenActivated",
            0x29c:"fly",0x2a0:"flipped",0x2b4:"setPortalP",
            0x2d4:"setTouchedRing",0x1e8:"triggerActivated",0x1ec:"powerOn",
            0x138:"getPlayLayer",
        }.items()):
            address=FN+4*i
            self.w(V+slot,address|1);self.calls[address]=label
            self.cpu.mem_write(address,b"\x70\x47")
        for a in [PLAYER,GM,PLAY,*self.which]:
            self.w(a,V)
        for symbol,label in {
            "_ZN7cocos2d7CCPointC1Eff":"pointXY",
            "_ZN7cocos2d7CCPointC1ERKS0_":"pointCopy",
            "_ZN7cocos2d7CCPointD1Ev":"ignore",
            "_ZN7cocos2d6CCRectD1Ev":"ignore",
            "_ZN7cocos2d7CCArray5countEv":"count",
            "_ZN7cocos2d7CCArray13objectAtIndexEj":"arrayAt",
            "_ZN7cocos2d7CCArray9addObjectEPNS_8CCObjectE":"arrayAdd",
            "_ZN7cocos2d7CCArray16removeAllObjectsEv":"arrayClear",
            "_ZN9PlayLayer13destroyPlayerEv":"death",
            "_ZN9PlayLayer17playGravityEffectEb":"gravityEffect",
            "_ZN9PlayLayer16animateOutGroundEb":"groundOut",
            "_ZN9PlayLayer15switchToFlyModeEP10GameObjectb":"switchFly",
            "_ZN9PlayLayer13toggleGlitterEb":"glitter",
            "_ZN9PlayLayer13sectionForPosEN7cocos2d7CCPointE":"section",
            "_ZN12PlayerObject9hitGroundEb":"ground",
            "_ZN12PlayerObject11flipGravityEb":"setFlipped",
            "_ZN12PlayerObject13toggleFlyModeEb":"setFly",
            "_ZN12PlayerObject13propellPlayerEv":"pad",
            "_ZN12PlayerObject8ringJumpEv":"ring",
            "_ZN12PlayerObject13touchedObjectEP10GameObject":"touchSolid",
            "_ZN11GameManager11sharedStateEv":"gm",
        }.items():self.named(symbol,label)
        if self.symbol==PLAY_COLL and not self.opt.get("integrated"):
            self.named(CONTACT,"solid")
        if self.symbol==CONTACT or self.opt.get("integrated"):
            self.named(SNAP,"snap")
        self.calls[0x192970]="pointAdd"
        self.cpu.mem_write(STOP,b"\x70\x47")

    def hook(self,uc,address,size,_):
        if address==STOP:
            uc.emu_stop();return
        label=self.calls.get(address)
        if label is None:return
        a,b,c,d=(uc.reg_read(reg) for reg in REGS)
        obj=self.objects.get(a)
        ret=a
        if label=="getPosition":ret=a+0x500
        elif label=="setPosition":
            pos=self.rp(b);self.p(a+0x500,pos);self.event("position",pos)
        elif label=="pointXY":self.p(a,(fl(b),fl(c)))
        elif label=="pointCopy":self.p(a,self.rp(b))
        elif label=="pointAdd":self.p(a,tuple(x+y for x,y in zip(self.rp(b),self.rp(c))))
        elif label in ("rect","scaledRect"):
            # Hidden sret pointer in r0; game object in r1.
            x,y=self.rp(b+0x500)
            w,h=self.objects[b]["size"] if b in self.objects else (30.,30.)
            if label=="scaledRect":w*=fl(c);h*=fl(d)
            self.box(a,(x-w/2,y-h/2,w,h))
            if label=="scaledRect":self.event(label,(fl(c),fl(d)))
        elif label=="count":ret=len(self.arrays[a])
        elif label=="arrayAt":ret=self.arrays[a][b]
        elif label=="arrayAdd":self.arrays[a].append(b);self.event("queueHazard",self.ident(b))
        elif label=="arrayClear":self.arrays[a].clear();self.event("clearHazards")
        elif label=="getType":ret=obj["type"]
        elif label=="objectKey":ret=obj["key"]
        elif label=="getIsDisabled":ret=int(obj["disabled"])
        elif label=="getHasBeenActivated":ret=int(obj["activated"])
        elif label=="fly":ret=self.rb(a+0x3cc)
        elif label=="flipped":ret=self.rb(a+0x3cd)
        elif label=="setFly":self.b(a+0x3cc,b);self.event(label,b)
        elif label=="setFlipped":self.b(a+0x3cd,b);self.event(label,b)
        elif label=="setPortalP":self.p(a+0x3f0,self.rp(b));self.event(label,self.rp(b))
        elif label=="setTouchedRing":self.w(a+0x438,b);self.event(label,self.ident(b))
        elif label=="triggerActivated":
            obj["activated"]=True;self.event(label,self.ident(a))
        elif label=="powerOn":self.event(label,self.ident(a))
        elif label=="section":ret=int(self.rp(b)[0]//100)
        elif label=="ground":
            self.b(a+0x414,True);self.f64(a+0x368,0.);self.event(label,b)
        elif label in ("solid","switchFly"):
            self.event(label,self.ident(c if label=="solid" else b))
        elif label in ("snap","touchSolid"):self.event(label,self.ident(b))
        elif label=="gm":ret=GM
        elif label=="getPlayLayer":ret=PLAY
        elif label in ("gravityEffect","glitter","groundOut"):self.event(label,b)
        elif label!="ignore":self.event(label)
        uc.reg_write(UC_ARM_REG_R0,ret&0xffffffff)
        uc.reg_write(UC_ARM_REG_PC,uc.reg_read(UC_ARM_REG_LR))

    def run(self):
        cpu=self.cpu
        if self.symbol==INTERSECTS:
            self.box(PLAY,self.opt["a"]);self.box(PLAY+0x100,self.opt["b"])
            a,b,c=PLAY,PLAY+0x100,0
        elif self.symbol==PLAY_COLL:
            a,b,c=PLAY,bits(0.25),0
        elif self.symbol==CONTACT:
            a,b,c=PLAYER,bits(0.25),self.which[0]
        else:
            a,b,c=PLAYER,self.which[-1],0
        cpu.reg_write(UC_ARM_REG_SP,PLAYER+0x6e000)
        cpu.reg_write(UC_ARM_REG_LR,STOP|1)
        for reg,arg in zip(REGS,(a,b,c,0)):cpu.reg_write(reg,arg)
        cpu.hook_add(UC_HOOK_CODE,self.hook)
        cpu.emu_start(self.s[1],0,count=150000)
        if (cpu.reg_read(UC_ARM_REG_PC)&~1)!=STOP:raise RuntimeError("Function did not return")
        if self.symbol==INTERSECTS:return bool(cpu.reg_read(UC_ARM_REG_R0))
        return (self.events,self.rp(PLAYER+0x500),self.rf64(PLAYER+0x368),
                self.rf64(PLAYER+0x378),self.rb(PLAYER+0x414),self.rb(PLAYER+0x3cd),
                self.rb(PLAY+0x1b7),tuple(self.arrays[HAZARDS]))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("apk",type=Path);p.add_argument("rebuilt",type=Path)
    a=p.parse_args()
    ref=Elf(apk_lib(a.apk));built=Elf(a.rebuilt.read_bytes())
    suites=[
        (INTERSECTS,"edge touching",{"a":(0,0,10,10),"b":(10,1,8,2)},True),
        (INTERSECTS,"horizontal gap",{"a":(0,0,10,10),"b":(10.01,1,8,2)},False),
        (INTERSECTS,"vertical gap",{"a":(0,0,10,10),"b":(1,11,8,2)},False),
        (INTERSECTS,"containment",{"a":(0,0,10,10),"b":(2,2,3,3)},True),
        (PLAY_COLL,"ground clamp",{"pos":(130,100)},["position","ground","clearHazards"]),
        (PLAY_COLL,"flipped floor death",{"pos":(130,100),"flipped":True},["death"]),
        (PLAY_COLL,"world ceiling death",{"pos":(130,1300)},["death"]),
        (PLAY_COLL,"ship upper clamp",{"pos":(130,285.5),"fly":True},["position","ground","clearHazards"]),
        (PLAY_COLL,"ship lower clamp",{"pos":(130,118),"fly":True,"flipped":True},["position","ground","clearHazards"]),
        (PLAY_COLL,"empty negative section",{"pos":(-3,200),"sections":[[]]},["clearHazards"]),
        (PLAY_COLL,"neighboring sections visited in order",{"objects":[object_(0,(130,200)),object_(0,(130,200)),object_(0,(130,200)),object_(0,(130,200))],"sections":[[0],[1],[2],[3]]},["solid","solid","solid","clearHazards"]),
        (PLAY_COLL,"integrated solid landing",{"pos":(130,134),"objects":[object_(0,(130,112),(30,20))],"integrated":True},["position","snap","ground","touchSolid","clearHazards"]),
        (PLAY_COLL,"normal solid",{"objects":[object_(0,(130,200))]},["solid","clearHazards"]),
        (PLAY_COLL,"disabled solid skipped",{"objects":[object_(0,(130,200),disabled=True)]},["clearHazards"]),
        (PLAY_COLL,"hazard deferred until after solid",{"objects":[object_(2,(130,200)),object_(0,(130,200))]},["queueHazard","solid","death"]),
        (PLAY_COLL,"hazard without overlap cleared",{"objects":[object_(2,(180,200))]},["queueHazard","clearHazards"]),
        (PLAY_COLL,"flip up",{"objects":[object_(3,(130,200))]},["gravityEffect","setPortalP","setFlipped","clearHazards"]),
        (PLAY_COLL,"flip down",{"flipped":True,"objects":[object_(4,(130,200))]},["gravityEffect","setPortalP","setFlipped","clearHazards"]),
        (PLAY_COLL,"enter ship",{"objects":[object_(5,(130,200))]},["switchFly","clearHazards"]),
        (PLAY_COLL,"exit ship",{"fly":True,"objects":[object_(6,(130,200))]},["setPortalP","setFly","glitter","groundOut","clearHazards"]),
        (PLAY_COLL,"new pad",{"objects":[object_(9,(130,200))]},["setPortalP","triggerActivated","pad","clearHazards"]),
        (PLAY_COLL,"used pad ignored",{"objects":[object_(9,(130,200),activated=True)]},["clearHazards"]),
        (PLAY_COLL,"new ring",{"objects":[object_(10,(130,200))]},["setTouchedRing","powerOn","ring","clearHazards"]),
        (PLAY_COLL,"used ring ignored",{"objects":[object_(10,(130,200),activated=True)]},["clearHazards"]),
        (CONTACT,"cube landing",{"pos":(130,134),"objects":[object_(0,(130,112),(30,20))]},["position","snap","ground","touchSolid"]),
        (CONTACT,"ship underside contact",{"pos":(130,100),"fly":True,"vy":3.,"objects":[object_(0,(130,128),(30,20))]},["position","snap","ground","touchSolid"]),
        (CONTACT,"inverted ceiling landing",{"pos":(130,100),"flipped":True,"vy":3.,"objects":[object_(0,(130,128),(30,20))]},["position","snap","ground","touchSolid"]),
        (CONTACT,"cube moving away from top",{"pos":(130,134),"vy":3.,"objects":[object_(0,(130,112),(30,20))]},[]),
        (CONTACT,"side collision kills",{"pos":(130,118),"objects":[object_(0,(130,118),(20,80))]},["scaledRect","death"]),
        (CONTACT,"outer overlap not enough for side kill",{"pos":(153,118),"objects":[object_(0,(130,118),(20,80))]},["scaledRect"]),
        (SNAP,"snap moves at most one unit",{"pos":(170,150),"last":0,"snapOffset":14.,"objects":[object_(0,(40,120),key=1),object_(0,(160,150),key=2)]},["position"]),
        (SNAP,"same-key transition does not snap",{"pos":(170,150),"last":0,"snapOffset":14.,"objects":[object_(0,(40,120),key=1),object_(0,(160,150),key=1)]},[]),
    ]
    for symbol,name,opt,expected in suites:
        original=Case(ref,None,symbol,opt).run()
        actual=Case(ref,built,symbol,opt).run()
        if actual!=original:
            print(name,"original",original,"rebuilt",actual)
            raise AssertionError(name)
        outcome=actual if isinstance(actual,bool) else [row[0] for row in actual[0]]
        assert outcome==expected,(name,outcome,expected)
        if name=="snap moves at most one unit":assert actual[1]==(171.,150.)
        if name=="neighboring sections visited in order":assert actual[0]==[("solid",0),("solid",1),("solid",2),("clearHazards",)]
        print("PASS",name)
    print(f"PASS: {len(suites)} original-vs-rebuilt ARM collision cases")

if __name__=="__main__":main()
