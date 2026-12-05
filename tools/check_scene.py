"""ARM differential scene loading with the real tokenizer and section insertion.

Object records, Cocos allocation, and renderer actions use controlled doubles.
No real GL context, assets, or production engine implementations are needed.
"""
import argparse
from pathlib import Path
from struct import pack, unpack

from unicorn.arm_const import UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_PC, UC_ARM_REG_SP, UC_ARM_REG_LR
from check_frames import Trial as FrameTrial, SAVE, ARG0, STOP, STACK, REGS, MASK
from elf32 import Elf, apk_lib

SCENE="_ZN9PlayLayer22createObjectsFromSetupESs"
END_FACTORY="_ZN15EndPortalObject6createEv"
END_SPAWN="_ZN15EndPortalObject18calculateSpawnXPosEv"
END_COLORS="_ZN15EndPortalObject12updateColorsEN7cocos2d10_ccColor3BE"
SECTION="_ZN9PlayLayer12addToSectionEP10GameObject"
BALL="_ZN10GameObject12getBallFrameEi"
RAIN="_ZN9PlayLayer15toggleAudioRainEb"
MUSIC="_ZN11GameManager10resetMusicEv"
BASE=0x2000000
LAYER=BASE
SETTINGS=BASE+0x1000
PLAYER=BASE+0x2000
NORMAL=BASE+0x3000
ADDITIVE=BASE+0x3100
GL_VIEW=BASE+0x4000
AUDIO=BASE+0x4100
GM=BASE+0x4200
RECORDS=BASE+0x5000
SECTIONS=BASE+0x5100
SPAWNERS=BASE+0x5200
MASTER=BASE+0x5300
COLOR=BASE+0x5400
OBJ_VT=BASE+0x6000
END_VT=BASE+0x7000
GL_VT=BASE+0x8000
AUDIO_VT=BASE+0x8400
VIRTUAL=BASE+0x9000
OBJ_START=BASE+0x10000
END=BASE+0x18000
END_SPRITE=BASE+0x19000
END_PARTICLE=BASE+0x19400
PARTICLE_VT=BASE+0x8800
COLOR_RGB=(31,127,233)

def bits(f): return unpack("<I",pack("<f",f))[0]
def fl(i): return unpack("<f",pack("<I",i))[0]
def i32(n): return n if n<0x80000000 else n-0x100000000

class SceneTrial(FrameTrial):
    def __init__(self, ref, opts, scene=None, frames=None, gameplay=None, level=None):
        super().__init__(ref,frames)
        opts=opts.copy()
        self.opts=opts
        self.next=SAVE
        self.uc.mem_map(BASE,0x30000)
        self.custom={}
        self.objects={}
        self.arrays={x:[] for x in (RECORDS,SECTIONS,SPAWNERS,MASTER)}
        self.events=[]
        self.pos={}
        self.start={}
        self.child_idx=0
        self.new_scene_arrays=0
        self.aux_names={}
        self.points={}
        self.array_names={RECORDS:"records",SECTIONS:"sections",SPAWNERS:"spawns",MASTER:"objects"}
        self.entry.update({k:self.ref[k][1] for k in (SCENE,END_FACTORY,RAIN,MUSIC)})
        if scene:self.overlay(scene,(SCENE,END_FACTORY,END_SPAWN,END_COLORS,RAIN,MUSIC))
        if gameplay:self.overlay(gameplay,(SECTION,))
        if level:self.overlay(level,(BALL,))
        self.w(LAYER+0x188,SECTIONS)
        self.w(LAYER+0x194,SPAWNERS)
        self.w(LAYER+0x19c,MASTER)
        self.w(LAYER+0x1a8,AUDIO)
        self.w(LAYER+0x1c4,opts.get("ballStyle",2))
        self.w(LAYER+0x1d0,bits(opts.get("furthest",0)))
        self.w(LAYER+0x1ec,PLAYER)
        self.w(LAYER+0x218,NORMAL)
        self.w(LAYER+0x21c,ADDITIVE)
        self.point(LAYER+0x228,(opts.get("initialMarker",0),105))
        self.uc.mem_write(COLOR,bytes(COLOR_RGB))
        self.w(PLAYER,OBJ_VT);self.w(GL_VIEW,GL_VT);self.w(AUDIO,AUDIO_VT)
        self.set_string(GM+0x140,"test-song.ogg")
        vslots={0x8:"deleteObject",0x30:"getRotation",0x34:"setRotation",
            0x48:"getPosition",0x74:"visible",0x130:"getColor",0x134:"color",
            0x150:"scale",0x1d4:"startPos",0x1dc:"setFlipX",0x1e0:"setFlipY",
            0x1e4:"spawnX",0x214:"sectionIndex",0x218:"shouldSpawn",0x21c:"getStartPos",
            0x220:"getFrame",0x224:"blendAdditive",0x228:"usePlayerColor",
            0x234:"setStartRotation",0x270:"getKey",0x274:"setKey",0x290:"z",0x298:"parent"}
        for vt in (OBJ_VT,END_VT):
            for offset,tag in vslots.items():
                if tag=="spawnX" and vt==END_VT:
                    self.w(vt+offset,self.ref[END_SPAWN][1])
                else:self.vhook(vt,offset,tag)
        self.vhook(END_VT,0x148,"initEnd")
        self.vhook(GL_VT,0x4c,"screenRight")
        self.vhook(AUDIO_VT,0x18c,"setRain")
        self.vhook(PARTICLE_VT,0x210,"particleStartColor")
        self.vhook(PARTICLE_VT,0x220,"particleEndColor")
        for n,tag in {
            "_ZN7cocos2d7CCArray6createEv":"newArray",
            "_ZN7cocos2d7CCArray5countEv":"count",
            "_ZN7cocos2d7CCArray13objectAtIndexEj":"at",
            "_ZN7cocos2d7CCArray9addObjectEPNS_8CCObjectE":"append",
            "_ZN7cocos2d8CCString16createWithFormatEPKcz":"formatFrame",
            "_ZN7cocos2d8CCObject6retainEv":"retain",
            "_ZN7cocos2d8CCObject11autoreleaseEv":"autorelease",
            "_ZN19LevelSettingsObject16objectFromStringESs":"settings",
            "_ZN10GameObject16objectFromStringESs":"object",
            "_ZN10GameObject6createEPKc":"auxObject",
            "_ZN10GameObject11customSetupEv":"customSetup",
            "_ZN9PlayLayer13sectionForPosEN7cocos2d7CCPointE":"sectionForPos",
            "_ZN7cocos2d7CCPointC1Eff":"point",
            "_ZN7cocos2d7CCPointC1ERKS0_":"pointCopy",
            "_ZN7cocos2d7CCPointaSERKS0_":"pointAssign",
            "_ZN7cocos2d7CCPointD1Ev":"ignore",
            "_ZN7cocos2d8CCSprite7isFlipXEv":"isFlipX",
            "_ZN7cocos2d8CCSprite7isFlipYEv":"isFlipY",
            "_ZN7cocos2d8CCSprite14getTextureRectEv":"textureRect",
            "_ZN7cocos2d6CCNode19convertToWorldSpaceERKNS_7CCPointE":"world",
            "_ZN7cocos2d6CCNode18convertToNodeSpaceERKNS_7CCPointE":"local",
            "_ZN7cocos2d10CCDirector14sharedDirectorEv":"director",
            "_ZN7cocos2d10CCDirector13getOpenGLViewEv":"view",
            "_ZN15EndPortalObjectC1Ev":"ctorEnd",
            "_Znwj":"newEnd",
        }.items():
            self.custom[self.ref[n][1]&~1]=tag
        self.custom[0x1187ec]="memset"
        self.custom[0x418e88]="stringCopy"

    def overlay(self, fixture, names):
        chosen={s[0]:s for s in fixture.symbols(".symtab") if s[0] in names}
        assert set(chosen)==set(names), sorted(set(names)-chosen.keys())
        for n,s in chosen.items():
            assert self.ref[n][1]==s[1],n
            self.uc.mem_write(s[1]&~1,fixture.body(s))
        for name,h in zip(fixture.names,fixture.sections):
            if name.startswith(".gd_") and h[2]&2 and h[5]:
                self.uc.mem_write(h[3],fixture.data[h[4]:h[4]+h[5]])

    def vhook(self,vt,offset,tag):
        address=VIRTUAL+len(self.custom)*4
        self.custom[address]=tag
        self.w(vt+offset,address|1)
        self.uc.mem_write(address,b"\x70\x47")

    def point(self,address,p):
        self.uc.mem_write(address+24,pack("<ff",*p))

    def xy(self,address):
        return unpack("<ff",self.uc.mem_read(address+24,8))

    def record(self,address,name,fields,vt=OBJ_VT):
        row={"name":name,"frame":name,"key":1,"rotation":0,"xy":(0,90),"flipX":False,
             "flipY":False,"additive":False,"color":False,"spawn":False,"size":(20,40)}
        row.update(fields)
        self.objects[address]=row
        self.pos[address]=address+0x100
        self.start[address]=address+0x140
        self.point(self.pos[address],row["xy"])
        self.point(self.start[address],row["xy"])
        self.w(address,vt)

    def new_obj(self,name,fields):
        a=OBJ_START+self.child_idx*0x400
        self.child_idx+=1
        assert a<END,"fixture has too many objects"
        self.record(a,name,fields)
        return a

    def name(self,address):
        return self.objects[address]["name"]

    def event(self,*args):
        self.events.append(args)

    def call(self,u,pc,size,userdata):
        tag=self.custom.get(pc)
        if tag is None:
            return super().call(u,pc,size,userdata)
        a,b,c,d=(u.reg_read(k) for k in REGS)
        ret=a
        if tag=="newArray":
            lr=u.reg_read(UC_ARM_REG_LR)&~1
            if 0x192af0<=lr<0x192c48:ret=RECORDS
            else:
                ret=BASE+0x5600+4*self.new_scene_arrays
                self.array_names[ret]=f"section:{self.new_scene_arrays}"
                self.new_scene_arrays+=1
                self.arrays[ret]=[]
        elif tag=="count":ret=len(self.arrays[a])
        elif tag=="at":ret=self.arrays[a][b]
        elif tag=="append":
            self.arrays[a].append(b)
            if a in (MASTER,SPAWNERS):self.event(self.array_names[a],self.name(b))
        elif tag=="settings":
            self.event("settings",self.value(a));ret=SETTINGS
        elif tag=="retain":
            assert a==SETTINGS
            self.event("retainSettings")
        elif tag=="object":
            key=self.value(a);self.event("record",key)
            ret=self.new_obj(key,self.opts["records"][key])
        elif tag=="auxObject":
            frame=self.string(a);self.event("allocatePart",frame)
            ret=self.new_obj(frame,{})
        elif tag=="formatFrame":
            fmt=self.string(a);assert fmt=="rod_ball_%02d_001.png"
            ret=self.reserve(fmt%i32(b))
        elif tag=="getPosition":ret=self.pos[a]
        elif tag=="getStartPos":self.point(a,self.xy(self.start[b]))
        elif tag=="startPos":
            pt=self.xy(b)
            self.point(self.start[a],pt);self.point(self.pos[a],pt)
            if a==END:self.w(END+0x2d4,bits(pt[0]))
            self.event("startPos",self.name(a),*pt)
        elif tag=="point":self.point(a,(fl(b),fl(c)))
        elif tag in ("pointCopy","pointAssign"):self.point(a,self.xy(b))
        elif tag=="sectionForPos":ret=int(self.xy(b)[0]//100)
        elif tag=="sectionIndex":self.event("sectionIndex",self.name(a),i32(b))
        elif tag=="getFrame":self.set_string(a,self.objects[b]["frame"])
        elif tag=="getKey":ret=self.objects[a]["key"]
        elif tag=="setKey":
            self.objects[a]["key"]=b;self.event("key",self.name(a),b)
        elif tag=="getRotation":ret=bits(self.objects[a]["rotation"])
        elif tag=="setRotation":
            self.objects[a]["rotation"]=fl(b)
            self.event("setRotation",self.name(a),fl(b))
        elif tag in ("setStartRotation","scale"):self.event(tag,self.name(a),fl(b))
        elif tag in ("setFlipX","setFlipY","visible","z"):self.event(tag,self.name(a),i32(b))
        elif tag in ("usePlayerColor","blendAdditive","shouldSpawn","isFlipX","isFlipY"):
            k={"usePlayerColor":"color","blendAdditive":"additive","shouldSpawn":"spawn",
                "isFlipX":"flipX","isFlipY":"flipY"}[tag]
            ret=int(self.objects[a][k])
        elif tag=="textureRect":
            ret=a+0x220
            self.uc.mem_write(ret+80,pack("<ff",*self.objects[a]["size"]))
        elif tag=="world":
            x,y=self.xy(c); x0,y0=self.xy(self.pos[b])
            self.point(a,(x+x0,y+y0))
        elif tag=="local":
            assert b==ADDITIVE
            x,y=self.xy(c)
            self.point(a,(x-8,y-4))
        elif tag=="getColor":ret=COLOR
        elif tag=="color":self.event("color",self.name(a),tuple(u.mem_read(b,3)))
        elif tag=="parent":
            assert b in (NORMAL,ADDITIVE)
            self.event(tag,self.name(a),"normal" if b==NORMAL else "additive")
        elif tag in ("customSetup","spawnX"):self.event(tag,self.name(a))
        elif tag=="director":ret=LAYER+0x900
        elif tag=="view":ret=GL_VIEW
        elif tag=="screenRight":
            self.event("screenRight");ret=bits(self.opts.get("screen",480))
        elif tag=="newEnd":
            assert a==0x31c
            self.event("allocateEnd",a);ret=END
        elif tag=="memset":
            assert a==END and (b,c)==(0,0x31c)
            u.mem_write(a,bytes(c))
        elif tag=="ctorEnd":
            self.record(a,"end",{},END_VT);self.event("ctorEnd")
            self.record(END_SPRITE,"end sprite",{})
            self.w(END_PARTICLE,PARTICLE_VT)
            self.w(a+0x280,END_PARTICLE)
            self.w(a+0x318,END_SPRITE)
        elif tag=="initEnd":
            self.event("initEnd");ret=int(self.opts.get("endInit",True))
        elif tag in ("autorelease","deleteObject"):self.event(tag,self.name(a))
        elif tag in ("particleStartColor","particleEndColor"):
            assert a==END_PARTICLE
            self.event(tag,tuple(unpack("<ffff",u.mem_read(b,16))))
        elif tag=="setRain":self.event("rain",bool(b))
        elif tag=="stringCopy":self.w(a,self.word(b))
        elif tag!="ignore":raise AssertionError(tag)
        u.reg_write(UC_ARM_REG_R0,ret&MASK)
        u.reg_write(UC_ARM_REG_PC,u.reg_read(UC_ARM_REG_LR))

    def run_scene(self,method=SCENE,arg=0):
        self.set_string(ARG0,self.opts.get("line",""))
        self.uc.reg_write(UC_ARM_REG_R0,GM if method==MUSIC else LAYER)
        self.uc.reg_write(UC_ARM_REG_R1,ARG0 if method==SCENE else arg)
        self.uc.reg_write(UC_ARM_REG_SP,STACK)
        self.uc.reg_write(UC_ARM_REG_LR,STOP|1)
        self.uc.emu_start(self.entry[method],0,count=500000)
        if (self.uc.reg_read(UC_ARM_REG_PC)&~1)!=STOP:
            raise AssertionError("Scene function did not return")
        if method==END_FACTORY:
            return self.events,self.uc.reg_read(UC_ARM_REG_R0)
        if method==MUSIC:return self.events,self.value(GM+0x140)
        if method==RAIN:return self.events,None
        sections=[]
        for a in self.arrays[SECTIONS]:
            sections.append([self.name(x) for x in self.arrays[a]])
        state=dict(settings=self.word(LAYER+0x148)==SETTINGS,
                   marker=bool(self.uc.mem_read(LAYER+0x214,1)[0]),
                   start=self.xy(LAYER+0x228),end=fl(self.word(LAYER+0x1cc)),
                   furthest=fl(self.word(LAYER+0x1d0)),endObject=self.word(LAYER+0x14c)==END,
                   endSpawn=fl(self.word(END+0x2f4)), sections=sections,
                   master=[self.name(x) for x in self.arrays[MASTER]],
                   spawns=[self.name(x) for x in self.arrays[SPAWNERS]])
        return self.events,state

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("apk",type=Path)
    p.add_argument("scene",type=Path)
    p.add_argument("frames",type=Path)
    p.add_argument("gameplay",type=Path)
    p.add_argument("level",type=Path)
    a=p.parse_args()
    ref=Elf(apk_lib(a.apk))
    fixtures=[Elf(x.read_bytes()) for x in (a.scene,a.frames,a.gameplay,a.level)]
    def pair(opts,method=SCENE,arg=0):
        original=SceneTrial(ref,opts).run_scene(method,arg)
        rebuilt=SceneTrial(ref,opts,*fixtures).run_scene(method,arg)
        assert rebuilt==original,(opts,original,rebuilt)
        return rebuilt
    n=0
    def test(label,fn):
        nonlocal n
        fn();n+=1
        print("PASS",label)
    def blank(line):
        ev,s=pair({"line":line})
        assert not s["settings"] and s["master"]==[] and s["spawns"]==["end"]
        assert s["end"]==780 and s["endSpawn"]==480 and s["sections"][7]==["end"]
        assert ev.count(("screenRight",))==2
    test("empty scene still constructs a viewport-bounded end portal",lambda:blank(""))
    test("exactly one space also bypasses record parsing",lambda:blank(" "))
    def header_only():
        ev,s=pair({"line":"kS1,19;"})
        assert ev[:2]==[("settings","kS1,19"),("retainSettings",)] and s["settings"]
        assert s["master"]==[] and s["endObject"]
    test("header retained once; trailing semicolon does not add a record",header_only)
    def batches():
        ev,s=pair({"line":"H;basic;colored;glow",
          "records":{"basic":{"xy":(110,90),"spawn":True},
                       "colored":{"xy":(660,90),"additive":True,"color":True},
                       "glow":{"xy":(211,90),"additive":True}}})
        assert s["master"]==["basic","colored","glow"] and s["spawns"]==["basic","end"]
        assert s["sections"][1]==["basic"] and s["sections"][6]==["colored"]
        assert s["sections"][2]==["glow"] and s["sections"][10]==["end"]
        assert ev.index(("parent","basic","normal"))<ev.index(("objects","basic"))
        assert ("color","colored",COLOR_RGB) in ev and ("color","glow",COLOR_RGB) not in ev
        assert ("parent","glow","additive") in ev and ("parent","colored","additive") in ev
        assert s["end"]==1000 and s["endSpawn"]==700 and ev.count(("screenRight",))==1
        assert ("color","end sprite",COLOR_RGB) in ev and ("z","end",11) in ev
        particle_rgba=tuple(fl(bits(x/255.0)) for x in COLOR_RGB)+(1.0,)
        assert ("particleStartColor",particle_rgba) in ev
        assert ("particleEndColor",particle_rgba) in ev
    test("batch routing, spawn queue, section assignment, and content-bounded finish",batches)
    def rod(flip,style,out,index_x):
        ev,s=pair({"line":"H;rod","ballStyle":style,
            "records":{"rod":{"frame":"rod_01_001.png","xy":(120,140),"flipY":flip}}})
        ay=136 if flip else 186
        assert ("startPos",out,122.,float(ay)) in ev
        assert ("key",out,37) in ev and ("scale",out,fl(bits(.1))) in ev
        assert s["sections"][index_x]==["rod",out] and s["master"]==["rod"]
    test("upright rod adds a small colored ball in the additive batch",lambda:rod(False,2,"rod_ball_02_001.png",1))
    test("flipped rod uses the lower origin and clamps its style",lambda:rod(True,7,"rod_ball_03_001.png",1))
    def portals():
        fronts={f"p{i}":{"frame":f"portal_{i:02}_front_001.png","xy":(i*100+20,125),
                            "flipX":True,"flipY":True,"rotation":90.} for i in range(1,5)}
        ev,s=pair({"line":"H;p1;p2;p3;p4","records":fronts})
        for i in range(1,5):
            name=f"portal_{i:02}_back_001.png"
            assert ("allocatePart",name) in ev and ("key",name,38) in ev
            assert ("z",name,-1) in ev and ("parent",name,"normal") in ev
            assert ("setFlipX",name,1) in ev and ("setFlipY",name,1) in ev
            assert ("setStartRotation",name,90.) in ev
            assert s["sections"][i]==[f"p{i}",name]
        assert s["master"]==list(fronts)
    test("all four portal companion selections with copied transforms",portals)
    def start_markers():
        ev,s=pair({"line":"H;m1;m2;m3","initialMarker":150,
             "records":{k:{"xy":v,"key":31} for k,v in
                       {"m1":(140,110),"m2":(350,150),"m3":(200,120)}.items()}})
        assert s["marker"] and s["start"]==(350.,150.) and s["furthest"]==350
    test("key 31 preserves the rightmost start marker",start_markers)
    def end_failure():
        ev,result=pair({"endInit":False},END_FACTORY)
        assert result==0 and [x[0] for x in ev]==["allocateEnd","ctorEnd","initEnd","deleteObject"]
    test("failed end-portal initialization deletes the object",end_failure)
    def audio_rain():
        assert pair({},RAIN,1)==([("rain",True)],None)
    test("rain transition uses the initialization helper's audio slot",audio_rain)
    def audio_reset():
        assert pair({},MUSIC)==([],"")
    test("initialization's music reset clears the cached audio string",audio_reset)
    print(f"PASS: {n} original-vs-rebuilt ARM scene-loading cases")

if __name__=="__main__":main()
