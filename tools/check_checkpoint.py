"""Differential ARM verification of checkpoint capture and object ownership."""
import argparse
from pathlib import Path
from struct import pack, unpack

from unicorn.arm_const import UC_ARM_REG_LR, UC_ARM_REG_PC, UC_ARM_REG_SP
from check_frames import Trial as FrameTrial, MASK, REGS, STACK, STOP
from elf32 import Elf, apk_lib

PREFIX="_ZN16CheckpointObject"
C1=PREFIX+"C1Ev"
D0,D1,D2=(PREFIX+s+"Ev" for s in ("D0","D1","D2"))
CREATE=PREFIX+"6createEv"
GET=PREFIX+"9getObjectEv"
SET=PREFIX+"9setObjectEP10GameObject"
SAVE="_ZN12PlayerObject16saveToCheckpointEP16CheckpointObject"
CAPTURE="_ZN9PlayLayer16createCheckpointEv"
BASE=0x2600000
CHECKPOINT, PLAYER, PLAY, MANAGER, MARKER, OLD, PORTAL, BATCH, POINT, ARG, OUT=(
    BASE+0x800*i for i in range(11))
TABLES,HOOK=BASE+0x8000,BASE+0xb000
VTABLE=0x52ef90
POINT_FIELDS=(0x12c,0x158)

STUBS={
    "_Znwj":"allocate", "_ZdlPv":"delete", "_ZN7cocos2d6CCNodeC2Ev":"base_ctor",
    "_ZN7cocos2d6CCNodeD2Ev":"base_dtor", "_ZN7cocos2d8CCObject11autoreleaseEv":"autorelease",
    "_ZN7cocos2d8CCObject6retainEv":"retain", "_ZN7cocos2d8CCObject7releaseEv":"release",
    "_ZN7cocos2d7CCPointC1Ev":"point_default", "_ZN7cocos2d7CCPointC1ERKS0_":"point_copy",
    "_ZN7cocos2d7CCPointaSERKS0_":"point_assign", "_ZN7cocos2d7CCPointD1Ev":"point_drop",
    "_ZN11GameManager11sharedStateEv":"manager",
    "_ZN10GameObject6createEPKc":"marker_create",
    "_ZN10GameObject11customSetupEv":"marker_setup",
}
VIRTUALS=(
    (PLAYER,0x48,"player_position"), (MANAGER,0x138,"get_play"),
    (PLAY,0x160,"camera_position"), (MARKER,0x298,"marker_parent"),
    (MARKER,0x274,"marker_key"), (MARKER,0x1d4,"marker_position"),
)

FIELDS=(
    ("12","PlayerPos","N7cocos2d7CCPointE",0x12c,"point",(11.25,-7.5)),
    ("13","PlayerYVel","f",0x14c,"float",-4.25),
    ("14","FlipGravity","b",0x150,"byte",1),
    ("10","FlyMode","b",0x151,"byte",1),
    ("10","CanJump","b",0x152,"byte",1),
    ("12","GhostType","i",0x154,"word",5),
    ("12","CameraPos","N7cocos2d7CCPointE",0x158,"point",(129.0,4.0)),
    ("10","BGColor","N7cocos2d10_ccColor3BE",0x178,"rgb",0x31b0ef),
    ("14","GroundColor","N7cocos2d10_ccColor3BE",0x17b,"rgb",0x0ce670),
    ("20","ActiveEnterEffect","11EnterEffect",0x180,"word",7),
    ("15","PortalObject","P10GameObject",0x184,"word",PORTAL),
)


def symbols(length,field,type_code):
    return PREFIX+length+"set"+field+"E"+type_code, "_ZNK16CheckpointObject"+length+"get"+field+"Ev"


def fbits(value):
    return unpack("<I",pack("<f",value))[0]


class Trial(FrameTrial):
    def __init__(self,original,fixture):
        super().__init__(original)
        self.uc.mem_map(BASE,0x10000)
        self.events=[]
        self.labels={CHECKPOINT:"checkpoint", MARKER:"marker",OLD:"old"}
        self.entry={n:s[1] for n,s in self.ref.items()
                    if n.startswith((PREFIX,"_ZNK16CheckpointObject")) or n in (SAVE,CAPTURE)}
        if fixture:
            rebuilt={s[0]:s for s in fixture.symbols(".symtab") if s[2]}
            assert set(self.entry)<=set(rebuilt),set(self.entry)-set(rebuilt)
            for n,address in self.entry.items():
                s=rebuilt[n]
                assert address==s[1],n
                self.uc.mem_write(address&~1,fixture.body(s))
            for n,h in zip(fixture.names,fixture.sections):
                if n==".gd_checkpoint_marker":
                    self.uc.mem_write(h[3],fixture.data[h[4]:h[4]+h[5]])
        self.calls={self.ref[n][1]&~1:tag for n,tag in STUBS.items()}
        self.calls[0x1187ec]="memset"
        self.w(CHECKPOINT,VTABLE)
        tables={}
        for i,node in enumerate((PLAYER,MANAGER,PLAY,MARKER)):
            tables[node]=TABLES+i*0x400
            self.w(node,tables[node])
        for i,(node,slot,tag) in enumerate(VIRTUALS):
            address=HOOK+i*4
            self.w(tables[node]+slot,address|1)
            self.calls[address]=tag

    def put_point(self,a,xy):
        self.uc.mem_write(a+24,pack("<ff",*xy))

    def point(self,a):
        return unpack("<ff",self.uc.mem_read(a+24,8))

    def state(self):
        return bytes(self.uc.mem_read(CHECKPOINT+0x128,0x188-0x128))

    def configure_capture(self,flying,portal):
        self.put_point(POINT,(720.5,40.25))
        self.uc.mem_write(PLAYER+0x368,pack("<d",-5.75))
        self.uc.mem_write(PLAYER+0x352,b"\x01")
        self.uc.mem_write(PLAYER+0x3cc,bytes((flying,True)))
        self.w(PLAYER+0x43c,PORTAL if portal else 0)
        self.w(PLAYER+0x31c,9)
        self.w(PLAY+0x1ec,PLAYER)
        self.w(PLAY+0x218,BATCH)
        self.uc.mem_write(PLAY+0x224,b"\x11\x77\xe1")
        self.uc.mem_write(PLAY+0x1c8,b"\x02\x65\xff")
        self.w(PLAY+0x154,4)

    def call(self,uc,pc,_size,_):
        if pc==STOP:
            uc.emu_stop()
            return
        tag=self.calls.get(pc)
        if tag is None:
            return
        a,b,c,_=(uc.reg_read(r) for r in REGS)
        ret=0
        if tag=="allocate":
            assert a==0x188
            self.uc.mem_write(CHECKPOINT,b"\xa5"*a)
            ret=CHECKPOINT
            self.events.append((tag,a))
        elif tag=="memset":
            assert (a,b,c)==(CHECKPOINT,0,0x188)
            self.uc.mem_write(a,bytes(c))
            ret=a
            self.events.append((tag,c))
        elif tag in ("base_ctor","base_dtor","delete","autorelease"):
            assert a==CHECKPOINT
            self.events.append((tag,self.word(a)))
            if tag=="autorelease":
                ret=a
        elif tag in ("retain","release"):
            self.events.append((tag,self.labels[a]))
        elif tag=="point_default":
            self.put_point(a,(0.0,0.0))
            self.events.append((tag,a-CHECKPOINT))
        elif tag in ("point_copy","point_assign"):
            self.put_point(a,self.point(b))
            ret=a
        elif tag=="point_drop":
            if a in (CHECKPOINT+0x12c,CHECKPOINT+0x158):
                self.events.append((tag,a-CHECKPOINT))
        elif tag=="manager":
            ret=MANAGER
        elif tag=="get_play":
            assert a==MANAGER
            ret=PLAY
        elif tag=="camera_position":
            assert b==PLAY
            self.put_point(a,(601.125,12.0))
            ret=a
        elif tag=="player_position":
            assert a==PLAYER
            ret=POINT
        elif tag=="marker_create":
            self.events.append((tag,self.string(a)))
            ret=MARKER
        elif tag=="marker_setup":
            assert a==MARKER
            self.events.append((tag,))
        elif tag=="marker_parent":
            assert (a,b)==(MARKER,BATCH)
            self.events.append((tag,))
        elif tag=="marker_key":
            assert a==MARKER
            self.events.append((tag,b))
        elif tag=="marker_position":
            assert a==MARKER
            self.events.append((tag,self.point(b)))
        else:
            raise AssertionError(tag)
        uc.reg_write(REGS[0],ret&MASK)
        uc.reg_write(UC_ARM_REG_PC,uc.reg_read(UC_ARM_REG_LR))

    def run(self,name,*arguments):
        for reg,arg in zip(REGS,arguments+(0,)*(4-len(arguments))):
            self.uc.reg_write(reg,arg&MASK)
        self.uc.reg_write(UC_ARM_REG_SP,STACK)
        self.uc.reg_write(UC_ARM_REG_LR,STOP|1)
        self.uc.emu_start(self.entry[name],STOP,count=50000)
        assert self.uc.reg_read(UC_ARM_REG_PC)==STOP,name
        return self.uc.reg_read(REGS[0])

    def check_pair(self,field):
        length,label,type_code,offset,kind,value=field
        put,get=symbols(length,label,type_code)
        self.uc.mem_write(CHECKPOINT+0x128,b"\xce"*(0x188-0x128))
        if kind=="point":
            self.put_point(ARG,value)
            self.run(put,CHECKPOINT,ARG)
            before=self.point(CHECKPOINT+offset)
            self.run(get,OUT,CHECKPOINT)
            seen=self.point(OUT)
        else:
            raw=fbits(value) if kind=="float" else value
            n={"byte":1,"rgb":3}.get(kind,4)
            self.run(put,CHECKPOINT,raw)
            before=int.from_bytes(self.uc.mem_read(CHECKPOINT+offset,n),"little")
            seen=self.run(get,CHECKPOINT)
            value=raw
        assert before==seen==value,(label,before,seen,value)
        return self.state()


def check_capture(t,complete,flying,portal):
    t.configure_capture(flying,portal)
    if complete:
        assert t.run(CAPTURE,PLAY)==CHECKPOINT
        assert t.events[-6:]==[
            ("marker_create","checkpoint_01_001.png"),("marker_parent",),("marker_key",44),
            ("marker_setup",),("marker_position",(720.5,40.25)),("retain","marker")]
        assert t.word(CHECKPOINT+0x128)==MARKER
        assert t.point(CHECKPOINT+0x158)==(601.125,12.0)
        assert bytes(t.uc.mem_read(CHECKPOINT+0x178,6))==b"\x11\x77\xe1\x02\x65\xff"
        assert t.word(CHECKPOINT+0x180)==4
    else:
        t.run(SAVE,PLAYER,CHECKPOINT)
    assert t.point(CHECKPOINT+0x12c)==(720.5,40.25)
    assert t.word(CHECKPOINT+0x14c)==fbits(-5.75)
    assert bytes(t.uc.mem_read(CHECKPOINT+0x150,3))==bytes((True,flying,True))
    assert t.word(CHECKPOINT+0x154)==9
    assert t.word(CHECKPOINT+0x184)==(PORTAL if flying and portal else 0)
    return t.state(),t.events


def check_factory(t):
    assert t.run(CREATE)==CHECKPOINT
    assert t.events==[
        ("allocate",0x188),("memset",0x188),("base_ctor",0),
        ("point_default",0x12c),("point_default",0x158),("autorelease",VTABLE)]
    assert t.word(CHECKPOINT)==VTABLE
    assert t.state()==bytes(0x188-0x128)
    return t.state(),t.events


def check_marker(t,old,new,events):
    t.w(CHECKPOINT+0x128,old)
    t.run(SET,CHECKPOINT,new)
    assert t.run(GET,CHECKPOINT)==new
    assert t.events==events
    return t.state(),t.events


def check_dtor(t,name,marker):
    t.w(CHECKPOINT+0x128,marker)
    t.run(name,CHECKPOINT)
    expected=[("release","marker")] if marker else []
    expected += [("point_drop",0x158),("point_drop",0x12c),("base_dtor",VTABLE)]
    if name==D0:
        expected.append(("delete",VTABLE))
    assert t.events==expected
    return t.events


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("apk",type=Path)
    parser.add_argument("fixture",type=Path)
    args=parser.parse_args()
    original=Elf(apk_lib(args.apk))
    fixture=Elf(args.fixture.read_bytes())
    cases=[
        ("factory value-initialization and autorelease",check_factory,()),
        ("snapshot captures ship and portal",check_capture,(True,True,True)),
        ("snapshot ignores stale portal when grounded",check_capture,(True,False,True)),
        ("player-only capture without portal",check_capture,(False,True,False)),
        ("replace retain precedes release",check_marker,(OLD,MARKER,[("retain","marker"),("release","old")])),
        ("same marker does not touch retain count",check_marker,(MARKER,MARKER,[])),
        ("clearing marker releases",check_marker,(OLD,0,[("release","old")])),
        ("complete destructor releases marker",check_dtor,(D1,MARKER)),
        ("base destructor permits absent marker",check_dtor,(D2,0)),
        ("deleting destructor frees storage",check_dtor,(D0,MARKER)),
    ]
    for label,fn,params in cases:
        assert fn(Trial(original,None),*params)==fn(Trial(original,fixture),*params),label
        print(f"PASS {label}")
    for field in FIELDS:
        assert Trial(original,None).check_pair(field)==Trial(original,fixture).check_pair(field),field[1]
        print(f"PASS checkpoint accessor round-trip {field[1]}")
    print(f"PASS: {len(cases)+len(FIELDS)} original-vs-rebuilt checkpoint capture and ownership cases")


if __name__=="__main__":
    main()
