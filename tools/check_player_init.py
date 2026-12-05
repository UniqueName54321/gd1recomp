"""Compare original and rebuilt ARM player initialization against the same synthetic Cocos collaborators."""
import argparse
from pathlib import Path
from struct import pack, unpack

from unicorn.arm_const import UC_ARM_REG_LR, UC_ARM_REG_PC, UC_ARM_REG_SP
from check_frames import Trial as FrameTrial, MASK, REGS, STACK, STOP
from elf32 import Elf, apk_lib

CREATE = "_ZN12PlayerObject6createEiPN7cocos2d7CCLayerE"
INIT = "_ZN12PlayerObject4initEiPN7cocos2d7CCLayerE"
BASE = 0x2400000
PLAYER, MANAGER, PLAY, EXPLICIT, FALLBACK = (BASE+n*0x800 for n in range(5))
VTABLE, MANAGER_VT, PLAY_VT = BASE+0x3000, BASE+0x3400, BASE+0x3800
NODES, HOOK, STRINGS = BASE+0x4000, BASE+0x9000, BASE+0xa000
PLAYER_SIZE = 0x448
PLAYER_INIT_BYTES = 0x442
STUBS = {
    "_Znwj": "allocate", "_ZN12PlayerObjectC1Ev": "construct",
    "_ZN7cocos2d8CCObject11autoreleaseEv": "autorelease",
    "_ZN10GameObject4initEPKc": "base_init",
    "_ZN11GameManager11sharedStateEv": "manager",
    "_ZN7cocos2d8CCString16createWithFormatEPKcz": "format",
    "_ZNK7cocos2d8CCString10getCStringEv": "c_str",
    "_ZN7cocos2d8CCSprite25createWithSpriteFrameNameEPKc": "sprite",
    "_ZN7cocos2d6CCNode18convertToNodeSpaceERKNS_7CCPointE": "to_node",
    "_ZN7cocos2d7CCPointC1Eff": "point", "_ZN7cocos2d7CCPointD1Ev": "point_drop",
    "_ZN7cocos2d20CCParticleSystemQuad6createEPKc": "particle",
    "_ZN7cocos2d16CCParticleSystem10stopSystemEv": "stop",
    "_ZN7cocos2d14CCMotionStreak6createEfffNS_10_ccColor3BEPKc": "streak",
    "_ZN12PlayerObject16deactivateStreakEv": "deactivate",
}
VIRTUALS = {
    0x08:"delete", 0x4c:"position", 0x74:"visible", 0xf0:"child",
    0x130:"blend", 0x150:"position_variance", 0x16c:"get_angle_var", 0x170:"set_angle_var",
    0x17c:"get_speed", 0x180:"set_speed", 0x184:"get_speed_var", 0x188:"rect_or_speed_var",
    0x1ec:"get_start_size", 0x1f0:"set_start_size", 0x1f4:"get_start_size_var", 0x1f8:"set_start_size_var",
    0x210:"start_color", 0x220:"end_color", 0x278:"position_type",
}
BASE_VALUES = {"speed":12.0, "speed_var":7.0, "angle_var":15.0, "start_size":8.0, "start_size_var":4.0}


def bits(x):
    return unpack("<I", pack("<f", x))[0]


def flt(x):
    return unpack("<f", pack("<I", x))[0]


def signed(x):
    return x if x < 1<<31 else x-(1<<32)


class Trial(FrameTrial):
    def __init__(self, original, fixture, accepts):
        super().__init__(original)
        self.uc.mem_map(BASE, 0x10000)
        self.accepts = accepts
        self.entry = {name:self.ref[name][1] for name in (CREATE, INIT)}
        if fixture:
            rebuilt = {s[0]:s for s in fixture.symbols(".symtab")}
            for name, address in self.entry.items():
                sym = rebuilt[name]
                assert sym[1] == address, name
                self.uc.mem_write(address & ~1, fixture.body(sym))
            for n,h in zip(fixture.names,fixture.sections):
                if n.startswith(".gd_player_") and h[2]&2:
                    self.uc.mem_write(h[3], fixture.data[h[4]:h[4]+h[5]])
        self.calls = {self.ref[name][1]&~1:tag for name,tag in STUBS.items()}
        self.calls[0x1187ec] = "memset"
        self.nodes = {PLAYER:"player", EXPLICIT:"explicit", FALLBACK:"fallback"}
        self.events = []
        self.strings = {}
        self.uc.mem_write(PLAYER,b"\xa5"*PLAYER_SIZE)
        for obj in self.nodes:
            self.w(obj,VTABLE)
        self.w(MANAGER,MANAGER_VT)
        self.w(PLAY,PLAY_VT)
        self.uc.mem_write(0x54c360+24,pack("<ff",0.0,0.0))
        entries = [(VTABLE,slot,tag) for slot,tag in VIRTUALS.items()]
        entries += [(MANAGER_VT,0x138,"get_play"), (PLAY_VT,0x174,"get_layer")]
        for i,(table,slot,tag) in enumerate(entries):
            address=HOOK+i*4
            self.w(table+slot,address|1)
            self.calls[address]=tag

    def node(self, kind, value):
        n=len(self.nodes)-3
        addr=NODES+n*0x200
        self.nodes[addr]=f"{kind}:{n}"
        self.w(addr,VTABLE)
        self.events.append((kind,self.nodes[addr],value))
        return addr

    def point(self, address):
        return unpack("<ff",self.uc.mem_read(address+24,8))

    def call(self, uc, pc, _size, _):
        if pc == STOP:
            uc.emu_stop()
            return
        tag = self.calls.get(pc)
        if tag is None:
            return
        a,b,c,d = (uc.reg_read(r) for r in REGS)
        ret = 0
        if tag == "allocate":
            assert a == PLAYER_SIZE
            self.events.append((tag,a))
            ret=PLAYER
        elif tag == "memset":
            assert (a,b,c) == (PLAYER,0,PLAYER_INIT_BYTES)
            self.uc.mem_write(a,bytes(c))
            self.events.append((tag,c))
            ret=a
        elif tag == "construct":
            assert a == PLAYER and bytes(uc.mem_read(a,PLAYER_SIZE)) == bytes(PLAYER_INIT_BYTES)+b"\xa5"*(PLAYER_SIZE-PLAYER_INIT_BYTES)
            self.w(a,VTABLE)
            self.events.append((tag,))
        elif tag in ("delete","autorelease","deactivate"):
            self.events.append((tag,self.nodes[a]))
            ret = a if tag=="autorelease" else 0
        elif tag == "format":
            template=self.string(a)
            data=(template%signed(b)).encode()+b"\0"
            ret=STRINGS+0x100*len(self.strings)
            self.uc.mem_write(ret,data)
            self.strings[ret]=data[:-1].decode()
            self.events.append((tag,template,signed(b)))
        elif tag == "c_str":
            assert a in self.strings
            ret=a
        elif tag == "base_init":
            assert a == PLAYER
            self.events.append((tag,self.string(b)))
            ret=self.accepts
        elif tag == "manager":
            ret=MANAGER
            self.events.append((tag,))
        elif tag == "get_play":
            assert a == MANAGER
            ret=PLAY
            self.events.append((tag,))
        elif tag == "get_layer":
            assert a == PLAY
            ret=FALLBACK
            self.events.append((tag,))
        elif tag == "to_node":
            assert c == 0x54c360 and self.point(c)==(0.0,0.0)
            self.events.append((tag,self.nodes[b]))
            self.uc.mem_write(a+24,pack("<ff",2.5,8.0))
        elif tag in ("sprite","particle"):
            ret=self.node(tag,self.string(a))
        elif tag == "streak":
            filename=self.string(self.word(uc.reg_read(UC_ARM_REG_SP)))
            ret=self.node(tag,(flt(a),flt(b),flt(c),d&0xffffff,filename))
        elif tag == "child":
            self.events.append((tag,self.nodes[a],self.nodes[b],signed(c)))
        elif tag in ("visible","position_type"):
            self.events.append((tag,self.nodes[a],b))
        elif tag == "rect_or_speed_var":
            if a==PLAYER:
                assert b == 0x54c3a0
                self.events.append(("texture_rect",self.nodes[a],b))
            else:
                self.events.append(("set_speed_var",self.nodes[a],flt(b)))
        elif tag in ("position","position_variance"):
            self.events.append((tag,self.nodes[a],self.point(b)))
        elif tag == "point":
            self.w(a+24,b)
            self.w(a+28,c)
        elif tag == "point_drop":
            self.events.append((tag,self.point(a)))
        elif tag in ("start_color","end_color"):
            self.events.append((tag,self.nodes[a],unpack("<ffff",uc.mem_read(b,16))))
        elif tag == "blend":
            self.events.append((tag,self.nodes[a],b,c))
        elif tag == "stop":
            self.events.append((tag,self.nodes[a]))
        elif tag.startswith("get_"):
            ret=bits(BASE_VALUES[tag[4:]])
        elif tag.startswith("set_"):
            self.events.append((tag,self.nodes[a],flt(b)))
        else:
            raise AssertionError(tag)
        uc.reg_write(REGS[0],ret&MASK)
        uc.reg_write(UC_ARM_REG_PC,uc.reg_read(UC_ARM_REG_LR))

    def run(self, symbol, frame, layer):
        args=(frame,layer,0,0) if symbol == CREATE else (PLAYER,frame,layer,0)
        for reg,val in zip(REGS,args):
            self.uc.reg_write(reg,val&MASK)
        self.uc.reg_write(UC_ARM_REG_SP,STACK)
        self.uc.reg_write(UC_ARM_REG_LR,STOP|1)
        self.uc.emu_start(self.entry[symbol],STOP,count=50000)
        assert self.uc.reg_read(UC_ARM_REG_PC) == STOP
        return self.uc.reg_read(REGS[0]), self.events, bytes(self.uc.mem_read(PLAYER,PLAYER_SIZE))


def validate(symbol, frame, layer, accepts, result):
    ret,events,raw=result
    tags=[event[0] for event in events]
    bounded=max(1,min(13,frame))
    assert [event[2] for event in events if event[0]=="format"] == [bounded,bounded]
    assert ("base_init",f"player_{bounded:02d}_001.png") in events
    basic=["format","format","base_init"]
    if symbol==CREATE:
        assert tags[:3] == ["allocate","memset","construct"]
        basic=tags[:3]+basic
    if not accepts:
        assert ret==0 and tags==basic+(["delete"] if symbol==CREATE else []),tags
        return
    assert ret==(PLAYER if symbol==CREATE else 1)
    assert ("manager" in tags) == (layer==0)
    assert raw[0x356] == (layer==0)
    assert unpack("<I",raw[0x410:0x414])[0] == (layer or FALLBACK)
    assert unpack("<ddd",raw[0x338:0x350]) == (5.7700018882751465,11.180031776428223,0.9581990242004395)
    for offset in (0x351,0x352,0x359,0x35a,0x3ce,0x414):
        assert raw[offset]==0,hex(offset)
    assert [x[2] for x in events if x[0]=="particle"]==["dragEffect.plist"]*3+["shipDragEffect.plist","landEffect.plist","landEffect.plist"]
    assert [x[2] for x in events if x[0]=="position_type"]==[0,0,0,2,2,2]
    assert ("texture_rect","player",0x54c3a0) in events
    assert ("visible","sprite:2",0) in events
    assert ("position","sprite:1",(2.5,8.0)) in events
    assert ("set_speed","particle:5",24.0) in events
    assert ("set_start_size","particle:5",12.0) in events
    assert ("blend","streak:9",0x302,1) in events
    assert ("streak","streak:9",(flt(bits(0.3)),3.0,10.0,0xffffff,"streak.png")) in events
    assert [x[3] for x in events if x[0]=="child"]==[1,-1,2,-1,-1,-1,1,1,1,0]
    assert len([x for x in events if x[0] in ("start_color","end_color")])==4
    assert tags[-2:] == (["deactivate","autorelease"] if symbol==CREATE else ["blend","deactivate"])


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("apk",type=Path)
    parser.add_argument("fixture",type=Path)
    args=parser.parse_args()
    original=Elf(apk_lib(args.apk))
    fixture=Elf(args.fixture.read_bytes())
    scenarios=(
        ("explicit layer",INIT,5,EXPLICIT,True),
        ("fallback gameplay layer",INIT,7,0,True),
        ("low frame clamps to 1",INIT,-3,EXPLICIT,True),
        ("high frame clamps to 13",INIT,99,EXPLICIT,True),
        ("base init failure",INIT,3,0,False),
        ("factory constructs and autoreleases",CREATE,13,0,True),
        ("factory deletes on init rejection",CREATE,0,EXPLICIT,False),
    )
    for name,symbol,frame,layer,accepts in scenarios:
        old=Trial(original,None,accepts).run(symbol,frame,layer)
        new=Trial(original,fixture,accepts).run(symbol,frame,layer)
        assert new==old,name
        validate(symbol,frame,layer,accepts,new)
        print(f"PASS {name}")
    print(f"PASS: {len(scenarios)} original-vs-rebuilt player startup cases")


if __name__ == "__main__":
    main()
