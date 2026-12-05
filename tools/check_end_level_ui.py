"""Differential ARM tests for the completion screen with controlled Cocos calls."""
import argparse
from pathlib import Path
import struct

from unicorn.arm_const import UC_ARM_REG_LR, UC_ARM_REG_PC, UC_ARM_REG_SP
from check_frames import Trial as FrameTrial, STACK, STOP, REGS
from elf32 import Elf, apk_lib

P = "_ZN13EndLevelLayer"
CREATE, SETUP, TEXT, SHOW = (P+n for n in ("6createEv","11customSetupEv","10getEndTextEv","9showLayerEb"))
MENU, REPLAY, EXIT = (P+n for n in ("6onMenuEv","8onReplayEv","9exitLayerEv"))
SYMBOLS = (CREATE,SETUP,TEXT,SHOW,MENU,REPLAY,EXIT,P+"C1Ev",P+"D0Ev",P+"D1Ev",P+"D2Ev",
           "_ZThn296_N13EndLevelLayerD0Ev","_ZThn296_N13EndLevelLayerD1Ev")
BASE = 0x2500000
SCREEN, PANEL, DECORATION, DIRECTOR = (BASE+i*0x1000 for i in range(4))
GM, PLAY, VIRTUAL, NODE_VT, SCREEN_VT, GM_VT, PLAY_VT = (BASE+i*0x1000 for i in range(4,11))
ALLOC, NEW_OBJ, STRINGS = BASE+0xb000,BASE+0xc000,BASE+0x20000

STUBS = {
    "_Znwj": "allocate",
    "_ZdlPv": "delete",
    "_ZN15GJDropDownLayerC2Ev": "base constructor",
    "_ZN15GJDropDownLayerD2Ev": "base destructor",
    "_ZN15GJDropDownLayer4initEPKcf": "base init",
    "_ZN7cocos2d8CCObject11autoreleaseEv": "autorelease",
    "_ZN7cocos2d10CCDirector14sharedDirectorEv": "director",
    "_ZN7cocos2d10CCDirector10getWinSizeEv": "win size",
    "_ZN7cocos2d6CCSizeD1Ev": "drop size",
    "_ZN11GameManager11sharedStateEv": "game manager",
    "_ZN7cocos2d8CCSprite25createWithSpriteFrameNameEPKc": "sprite",
    "_ZN7cocos2d7CCPointC1Eff": "point",
    "_ZN7cocos2d7CCPointC1ERKS0_": "point copy",
    "_ZN7cocos2d7CCPointaSERKS0_": "point assign",
    "_ZN7cocos2d7CCPointD1Ev": "drop point",
    "_ZN7cocos2d8CCString16createWithFormatEPKcz": "format",
    "_ZNK7cocos2d8CCString10getCStringEv": "c_str",
    "_ZN7cocos2d13CCLabelBMFont6createEPKcS2_fNS_15CCTextAlignmentENS_7CCPointE": "label",
    "_ZN8TextArea6createEPKcfiN7cocos2d7CCPointES1_": "text area",
    "_ZN8TextArea9setStringEPKc": "text",
    "_ZN7cocos2d6CCNode8getScaleEv": "get scale",
    "_ZN7cocos2d6CCMenu6createEv": "new menu",
    "_ZN7cocos2d6CCNode19convertToWorldSpaceERKNS_7CCPointE": "to world",
    "_ZN7cocos2d6CCNode18convertToNodeSpaceERKNS_7CCPointE": "to node",
    "_ZN21CCMenuItemSpriteExtra6createEPN7cocos2d6CCNodeES2_PNS0_8CCObjectEMS3_FvS4_E": "item",
    "_ZN7cocos2d6CCNode14stopAllActionsEv": "stop",
    "_ZN7cocos2d8CCMoveTo6createEfRKNS_7CCPointE": "move",
    "_ZN7cocos2d15CCEaseBounceOut6createEPNS_16CCActionIntervalE": "bounce",
    "_ZN7cocos2d10CCCallFunc6createEPNS_8CCObjectEMS1_FvvE": "callback",
    "_ZN7cocos2d10CCSequence6createEPNS_18CCFiniteTimeActionEz": "sequence",
    "_ZN7cocos2d8CCFadeTo6createEfh": "fade",
    "_ZN7cocos2d11CCDelayTime6createEf": "delay",
    "_ZN7cocos2d6CCNode9runActionEPNS_8CCActionE": "run",
    "_ZN9PlayLayer6onQuitEv": "quit play",
    "_ZN15GJDropDownLayer9exitLayerEv": "base exit",
}


def bits(f):
    return struct.unpack("<I",struct.pack("<f",f))[0]


def fl(i):
    return struct.unpack("<f",struct.pack("<I",i))[0]


class Trial(FrameTrial):
    def __init__(self, ref, fixture, *, practice=False, elapsed=14.75, label_width=300.0,
                 choice=3, init_ok=True):
        super().__init__(ref)
        self.uc.mem_map(BASE,0x40000)
        self.entry = {s:self.ref[s][1] for s in SYMBOLS}
        if fixture is not None:
            syms = {s[0]:s for s in fixture.symbols(".symtab")}
            for name, address in self.entry.items():
                sym = syms[name]
                assert sym[1] == address, f"Fixture address drift: {name}"
                self.uc.mem_write(address&~1,fixture.body(sym))
            for name,h in zip(fixture.names,fixture.sections):
                if name.startswith(".gd_end_ui_") and h[2]&2 and h[5]:
                    self.uc.mem_write(h[3],fixture.data[h[4]:h[4]+h[5]])
        self.calls = {self.ref[s][1]&~1:tag for s,tag in STUBS.items()}
        self.calls[0x11875c] = "random"
        self.calls[0x1187ec] = "zero"
        for i,(vt,slot,name) in enumerate((
            (NODE_VT,0x48,"get position"),(NODE_VT,0x4c,"set position"),
            (NODE_VT,0x74,"visible"),(NODE_VT,0x84,"get content size"),
            (NODE_VT,0xec,"add child"),(NODE_VT,0xf0,"add child z"),
            (NODE_VT,0x150,"scale"),(NODE_VT,0x174,"scale"),
            (NODE_VT,0x1c4,"line space"),
            (SCREEN_VT,0x18c,"exit"),(SCREEN_VT,0x198,"layer visible"),
            (SCREEN_VT,0x1a0,"animation finished"),(SCREEN_VT,0x164,"opacity"),
            (GM_VT,0x138,"get play"),(PLAY_VT,0x168,"practice"),
            (PLAY_VT,0x18c,"attempts"),(PLAY_VT,0x190,"jumps"),(PLAY_VT,0x198,"elapsed"),
        )):
            addr = VIRTUAL+i*4
            self.w(vt+slot,addr|1)
            self.calls[addr] = name
        self.w(SCREEN,SCREEN_VT)
        self.w(SCREEN+0x1f0,DECORATION)
        self.w(SCREEN+0x1f8,PANEL)
        self.write_point(SCREEN+0x1b0,(3.0,25.0))
        self.uc.mem_write(ALLOC,b"\xa5"*516)
        self.w(GM,GM_VT)
        self.w(PLAY,PLAY_VT)
        for p in (PANEL,DECORATION):
            self.w(p,NODE_VT)
        self.objects = {SCREEN:"screen",PANEL:"panel",DECORATION:"decoration",PLAY:"play",ALLOC:"allocation"}
        self.positions = {}
        self.scales = {}
        self.string_values = {}
        self.events = []
        self.practice,self.elapsed,self.label_width,self.choice,self.init_ok = (
            practice,elapsed,label_width,choice,init_ok)

    def alloc(self,name):
        pointer = NEW_OBJ+0x100*(len(self.objects)-5)
        self.objects[pointer] = name
        self.w(pointer,NODE_VT)
        return pointer

    def store_string(self,value):
        p = STRINGS+len(self.string_values)*0x100
        self.string_values[p] = value
        self.uc.mem_write(p,value.encode("ascii")+b"\0")
        return p

    def write_point(self,p,data):
        self.w(p+24,bits(data[0]))
        self.w(p+28,bits(data[1]))

    def read_point(self,p):
        return fl(self.word(p+24)),fl(self.word(p+28))

    def call(self,uc,pc,_size,_):
        if pc == STOP:
            uc.emu_stop()
            return
        tag = self.calls.get(pc)
        if tag is None:
            return
        a,b,c,d = (uc.reg_read(r) for r in REGS)
        ret = a
        sp = uc.reg_read(UC_ARM_REG_SP)
        if tag == "allocate":
            self.events.append((tag,a))
            ret = ALLOC
        elif tag == "zero":
            self.events.append((tag,b,c))
            uc.mem_write(a,bytes([b&255])*c)
        elif tag in ("base constructor","base destructor","delete","autorelease","base exit"):
            self.events.append((tag,self.objects[a]))
        elif tag == "base init":
            self.events.append((tag,self.string(b),fl(c)))
            ret = int(self.init_ok)
        elif tag == "director":
            ret = DIRECTOR
        elif tag == "win size":
            assert b == DIRECTOR
            self.write_point(a,(570.0,320.0))
        elif tag == "drop size":
            pass
        elif tag == "game manager":
            ret = GM
        elif tag == "get play":
            assert a == GM
            ret = PLAY
        elif tag in ("practice","elapsed","attempts","jumps"):
            assert a == PLAY
            ret = {"practice":int(self.practice),"elapsed":bits(self.elapsed),"attempts":17,"jumps":620}[tag]
        elif tag == "point":
            self.write_point(a,(fl(b),fl(c)))
        elif tag in ("point copy","point assign"):
            self.write_point(a,self.read_point(b))
        elif tag == "drop point":
            pass
        elif tag == "format":
            fmt = self.string(a)
            args = (b,) if fmt in ("Attempts: %i","Jumps: %i") else (b,c)
            if fmt == "%02d:%02d:%02d":
                args = (b,c,d)
            elif fmt == "Time: %s":
                args = (self.string(b),)
            value = fmt%args
            self.events.append((tag,value))
            ret = self.store_string(value)
        elif tag == "c_str":
            assert a in self.string_values
        elif tag == "sprite":
            info = self.string(a)
            self.events.append((tag,info))
            ret = self.alloc(info)
        elif tag == "label":
            info = self.string(a)
            self.events.append((tag,info,self.string(b),fl(c),d,self.read_point(self.word(sp))))
            ret = self.alloc(info)
        elif tag == "text area":
            self.events.append((tag,self.string(a),fl(b),c,self.read_point(d),self.string(self.word(sp))))
            ret = self.alloc("practice area")
        elif tag == "text":
            self.events.append((tag,self.objects[a],self.string(b)))
        elif tag == "get position":
            self.write_point(a,self.positions.get(a,(0.0,0.0)))
        elif tag == "set position":
            self.positions[a] = self.read_point(b)
            self.events.append((tag,self.objects[a],self.positions[a]))
        elif tag == "get content size":
            self.write_point(a,(self.label_width,64.0))
            self.events.append((tag,self.objects[b]))
        elif tag == "scale":
            self.scales[a] = fl(b)
            self.events.append((tag,self.objects[a],fl(b)))
        elif tag == "get scale":
            ret = bits(self.scales.get(a,1.0))
        elif tag in ("visible","opacity"):
            self.events.append((tag,self.objects[a],b))
        elif tag == "line space":
            self.events.append((tag,self.objects[a],fl(b)))
        elif tag == "new menu":
            ret = self.alloc("menu")
        elif tag in ("to world","to node"):
            pos = self.read_point(c)
            self.events.append((tag,self.objects[b],pos))
            dx,dy = (7.0,11.0) if tag == "to world" else (-3.0,4.0)
            self.write_point(a,(pos[0]+dx,pos[1]+dy))
        elif tag == "item":
            assert b == 0 and c == SCREEN
            adjustment = self.word(sp)
            self.events.append((tag,self.objects[a],d,adjustment))
            ret = self.alloc(f"item {self.objects[a]}")
        elif tag in ("add child","add child z"):
            self.events.append((tag,self.objects[a],self.objects[b],c if tag=="add child z" else None))
        elif tag in ("stop","exit","layer visible","animation finished","quit play"):
            self.events.append((tag,self.objects[a]))
        elif tag == "random":
            ret = self.choice
        elif tag == "move":
            self.events.append((tag,fl(a),self.read_point(b)))
            ret = self.alloc("move")
        elif tag == "bounce":
            self.events.append((tag,self.objects[a]))
            ret = self.alloc("bounce")
        elif tag == "callback":
            self.events.append((tag,self.objects[a],b,c))
            ret = self.alloc("callback")
        elif tag == "sequence":
            self.events.append((tag,self.objects[a],self.objects[b],c))
            ret = self.alloc("sequence")
        elif tag == "fade":
            self.events.append((tag,fl(a),b))
            ret = self.alloc("fade")
        elif tag == "delay":
            self.events.append((tag,fl(a)))
            ret = self.alloc("delay")
        elif tag == "run":
            self.events.append((tag,self.objects[a],self.objects[b]))
            ret = b
        else:
            raise AssertionError(tag)
        uc.reg_write(REGS[0],ret)
        uc.reg_write(UC_ARM_REG_PC,uc.reg_read(UC_ARM_REG_LR))

    def run(self,name,arg=0):
        for reg,val in zip(REGS,(SCREEN,int(arg),0,0)):
            self.uc.reg_write(reg,val)
        self.uc.reg_write(UC_ARM_REG_SP,STACK)
        self.uc.reg_write(UC_ARM_REG_LR,STOP|1)
        self.uc.emu_start(self.entry[name],STOP,count=70000)
        assert self.uc.reg_read(UC_ARM_REG_PC) == STOP
        ret = self.uc.reg_read(REGS[0])
        if name == TEXT:
            return self.string(ret)
        if name == CREATE:
            vptrs = tuple(self.word(ALLOC+off) for off in (0,0x128,0x12c,0x130,0x13c,0x140))
            return ret,vptrs,self.events
        if name == SETUP:
            return self.events,self.read_point(SCREEN+0x1b0),self.objects[self.word(SCREEN+0x200)]
        return self.events


def both(ref,fixture,name,arg=0,**kwargs):
    old = Trial(ref,None,**kwargs).run(name,arg)
    actual = Trial(ref,fixture,**kwargs).run(name,arg)
    assert actual == old,(name,arg,kwargs,actual,old)
    return actual


def verify_setup(ref,fixture,*,practice,elapsed,label_width,expected_clock,expected_scale):
    events,shown,menu_name = both(ref,fixture,SETUP,practice=practice,elapsed=elapsed,label_width=label_width)
    assert shown == (3.0,30.0) and menu_name == "menu"
    frame = f"GJ_{'practice' if practice else 'level'}Complete_001.png"
    assert ("sprite",frame) in events
    assert ("set position",frame,(285.0,225.0)) in events
    assert ("visible","decoration",0) in events
    captions = ("Attempts: 17","Jumps: 620",f"Time: {expected_clock}")
    assert [e[1] for e in events if e[0]=="label"] == list(captions)+([] if practice else ["Well Done!"])
    for i,text in enumerate(captions):
        assert ("add child z","panel",text,3) in events
        assert ("set position",text,(285.0,190.0-i*24.0)) in events
    if practice:
        assert ("line space","practice area",34.0) in events
        assert ("set position","practice area",(285.0,109.0)) in events
        assert ("text","practice area","Well done... Now try to complete it without any checkpoints!") in events
    else:
        assert ("scale","Well Done!",expected_scale) == [e for e in events if e[:2]==("scale","Well Done!")][-1]
    assert ("add child z","panel","menu",1) in events
    assert [e for e in events if e[0]=="item"] == [
        ("item","GJ_replayBtn_001.png",0x24a9ed,0),("item","GJ_menuBtn_001.png",0x24aa81,0)]
    assert [e for e in events if e[0]=="set position" and e[1].startswith("item ")] == [
        ("set position","item GJ_replayBtn_001.png",(189.0,50.0)),
        ("set position","item GJ_menuBtn_001.png",(389.0,50.0))]
    print(f"PASS setup practice={practice} elapsed={expected_clock} label_width={label_width:g}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("apk",type=Path)
    parser.add_argument("fixture",type=Path)
    args = parser.parse_args()
    ref, fixture = Elf(apk_lib(args.apk)), Elf(args.fixture.read_bytes())
    runs = 0
    for init_ok in (True,False):
        ret,vptrs,events = both(ref,fixture,CREATE,init_ok=init_ok)
        assert ret==(ALLOC if init_ok else 0)
        assert vptrs == tuple(0x5357b0+n for n in (8,460,508,520,536,568))
        expected = [("allocate",516),("zero",0,516),("base constructor","allocation"),("base init"," ",230.0)]
        expected += [("autorelease","allocation")] if init_ok else [("base destructor","allocation"),("delete","allocation")]
        assert events == expected
        runs+=1
        print("PASS factory", "autorelease" if init_ok else "failed init deletion")
    for n,text in enumerate(("Awesome!","Awesome!","Good Job!","Well Done!","Impressive!")):
        assert both(ref,fixture,TEXT,choice=n) == text
        runs+=1
        print(f"PASS result text random remainder {n}")
    assert both(ref,fixture,SHOW,1) == [("stop","panel"),("layer visible","screen"),
        ("set position","panel",(3.0,25.0)),("opacity","screen",100),("animation finished","screen")]
    assert both(ref,fixture,SHOW) == [("stop","panel"),("layer visible","screen"),("move",1.0,(3.0,25.0)),
        ("bounce","move"),("callback","screen",416,1),("sequence","bounce","callback",0),
        ("run","panel","sequence"),("opacity","screen",0),("fade",1.0,100),("run","screen","fade")]
    assert both(ref,fixture,REPLAY) == [("exit","screen"),("delay",0.5),("callback","play",0x19ab6d,0),
        ("sequence","delay","callback",0),("run","play","sequence")]
    assert both(ref,fixture,MENU) == [("quit play","play"),("exit","screen")]
    assert both(ref,fixture,EXIT) == [("base exit","screen")]
    runs+=5
    print("PASS immediate and animated show, replay, menu and base exit")
    verify_setup(ref,fixture,practice=False,elapsed=14.75,label_width=300.0,
                 expected_clock="00:14",expected_scale=fl(bits(0.9)))
    verify_setup(ref,fixture,practice=False,elapsed=3670.25,label_width=600.0,
                 expected_clock="01:01:10",expected_scale=fl(bits(346.0/600.0)))
    verify_setup(ref,fixture,practice=True,elapsed=71.5,label_width=300.0,
                 expected_clock="01:11",expected_scale=None)
    runs+=3
    print(f"PASS {runs} completion-screen differential cases (controlled Cocos/random collaborators)")


if __name__ == "__main__":
    main()
