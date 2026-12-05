"""Original-vs-rebuilt ARM checks for portal initialization and visual state."""
import argparse
from pathlib import Path
from struct import pack, unpack

from unicorn.arm_const import UC_ARM_REG_LR, UC_ARM_REG_PC, UC_ARM_REG_SP
from check_frames import Trial as FrameTrial, MASK, REGS, STACK, STOP
from elf32 import Elf, apk_lib

INIT="_ZN15EndPortalObject4initEv"
POSITION="_ZN15EndPortalObject11setPositionERKN7cocos2d7CCPointE"
VISIBLE="_ZN15EndPortalObject10setVisibleEb"
PARTICLE="_ZN10GameObject20createAndAddParticleEPKci"
POINT_ADD="gd10_end_point_add"
ROOT=0x2500000
PORTAL, PARTICLES, OLD, GLOW, MANAGER, PLAY, BATCH, LAYER, DIRECTOR, PLAYER, TEXTURE, POINT, ARG = (
    ROOT+i*0x400 for i in range(13))
NODES, TABLES, HOOK=ROOT+0x4000, ROOT+0x8000, ROOT+0x10000
STUBS={
    "_ZN10GameObject4initEPKc":"base_init",
    "_ZN10GameObject11setPositionERKN7cocos2d7CCPointE":"base_position",
    "_ZN10GameObject10setVisibleEb":"base_visible",
    "_ZN7cocos2d7CCPointC1Eff":"point",
    "_ZN7cocos2d7CCPointaSERKS0_":"assign_point",
    "_ZN7cocos2d7CCPointD1Ev":"point_dtor",
    "_ZN7cocos2d10CCDirector14sharedDirectorEv":"director",
    "_ZN7cocos2d10CCDirector10getWinSizeEv":"win_size",
    "_ZN7cocos2d6CCSizeD1Ev":"size_dtor",
    "_ZN7cocos2d20CCParticleSystemQuad6createEPKc":"particle_create",
    "_ZN7cocos2d16CCParticleSystem10stopSystemEv":"particle_stop",
    "_ZN7cocos2d8CCObject6retainEv":"retain",
    "_ZN7cocos2d8CCObject7releaseEv":"release",
    "_ZN7cocos2d6CCNode18removeMeAndCleanupEv":"remove",
    "_ZN11GameManager11sharedStateEv":"manager",
    "_ZN7cocos2d8CCSprite25createWithSpriteFrameNameEPKc":"sprite",
    "_ZN7cocos2d8CCSprite14getTextureRectEv":"texture",
}


def number(raw):
    return unpack("<f",pack("<I",raw))[0]


def signed(raw):
    return raw if raw<1<<31 else raw-(1<<32)


class Trial(FrameTrial):
    def __init__(self,original,fixture,options):
        super().__init__(original)
        self.uc.mem_map(ROOT,0x20000)
        self.options=options
        self.entry={n:self.ref[n][1] for n in (INIT,POSITION,VISIBLE,PARTICLE)}
        if fixture:
            rebuilt={s[0]:s for s in fixture.symbols(".symtab")}
            for name,address in {**self.entry,POINT_ADD:0x222e35}.items():
                sym=rebuilt[name]
                assert sym[1]==address,name
                self.uc.mem_write(address&~1,fixture.body(sym))
            for n,h in zip(fixture.names,fixture.sections):
                if n.startswith(".gd_end_") and h[2]&2 and h[1]!=8:
                    self.uc.mem_write(h[3],fixture.data[h[4]:h[4]+h[5]])
        self.calls={self.ref[name][1]&~1:tag for name,tag in STUBS.items()}
        self.calls[0x118c30]="roundf"
        self.events=[]
        self.squares=[]
        self.table={}
        self.named={PORTAL:"portal",GLOW:"glow",PARTICLES:"particle",OLD:"old",
                    LAYER:"layer",BATCH:"batch",NODES:"square:0"}
        nodes=(PORTAL,PARTICLES,GLOW,MANAGER,PLAY,BATCH,LAYER,PLAYER,NODES)
        for i,node in enumerate(nodes):
            self.table[node]=TABLES+i*0x400
            self.w(node,self.table[node])
        for i,(node,slot,tag) in enumerate((
            (PORTAL,0x188,"set_texture"), (PORTAL,0xec,"child"), (PORTAL,0x48,"get_position"),
            (PORTAL,0x70,"get_visible"), (PORTAL,0x1d4,"start_pos"), (PARTICLES,0x278,"position_type"),
            (PARTICLES,0x1b0,"radius"), (PARTICLES,0x10,"update"), (PARTICLES,0x4c,"set_pos"),
            (GLOW,0x144,"blend"), (GLOW,0x44,"scale_y"), (GLOW,0x4c,"set_pos"),
            (MANAGER,0x138,"get_play"), (PLAY,0x170,"get_batch"), (PLAY,0x174,"get_layer"),
            (PLAY,0x158,"get_player"), (PLAY,0x160,"get_camera_pos"), (PLAYER,0x29c,"fly"),
            (BATCH,0xec,"child"), (LAYER,0xf0,"child_z"),
            (NODES,0x34,"rotate"), (NODES,0x4c,"set_pos"),
        )):
            address=HOOK+i*4
            self.w(self.table[node]+slot,address|1)
            self.calls[address]=tag
        self.write_point(POINT,1000.0,88.0)
        self.write_point(ARG,1020.0,120.0)
        self.write_point(PORTAL+0x284,-15.0,0.0)
        self.w(PORTAL+0x280,options.get("particle_pointer",0))
        self.w(PORTAL+0x318,GLOW if options.get("glow") else 0)
        self.uc.mem_write(0x54d078,bytes(88))
        self.uc.mem_write(TEXTURE+80,pack("<ff",50.0,90.0))
        for offset in (0x270,0x2b8,0x2f8):
            self.uc.mem_write(PORTAL+offset,b"\x01")

    def write_point(self,a,x,y):
        self.uc.mem_write(a+24,pack("<ff",x,y))

    def point(self,a):
        return unpack("<ff",self.uc.mem_read(a+24,8))

    def call(self,uc,pc,_size,_):
        if pc==STOP:
            uc.emu_stop()
            return
        tag=self.calls.get(pc)
        if tag is None:
            return
        a,b,c,_d=(uc.reg_read(r) for r in REGS)
        ret=0
        if tag=="base_init":
            assert a==PORTAL
            self.events.append((tag,self.string(b)))
            ret=self.options.get("accept",True)
        elif tag=="base_position":
            assert a==PORTAL
            self.events.append((tag,self.point(b)))
            self.write_point(POINT,*self.point(b))
        elif tag=="base_visible":
            assert a==PORTAL
            self.events.append((tag,b))
        elif tag=="point":
            self.w(a+24,b)
            self.w(a+28,c)
        elif tag=="assign_point":
            self.write_point(a,*self.point(b))
            ret=a
        elif tag in ("point_dtor","size_dtor"):
            pass
        elif tag=="director":
            ret=DIRECTOR
        elif tag=="win_size":
            assert b==DIRECTOR
            self.events.append((tag,))
            self.write_point(a,480.0,self.options.get("height",320.0))
        elif tag=="manager":
            ret=MANAGER
        elif tag=="get_play":
            assert a==MANAGER
            ret=PLAY
        elif tag in ("get_batch","get_layer","get_player"):
            assert a==PLAY
            ret={"get_batch":BATCH,"get_layer":LAYER,"get_player":PLAYER}[tag]
        elif tag=="get_camera_pos":
            assert b==PLAY
            self.events.append((tag,))
            self.write_point(a,13.0,self.options.get("camera_y",20.0))
        elif tag=="fly":
            assert a==PLAYER
            ret=self.options.get("flying",False)
        elif tag=="get_visible":
            assert a==PORTAL
            ret=self.options.get("was_visible",False)
        elif tag=="get_position":
            assert a==PORTAL
            ret=POINT
        elif tag=="set_texture":
            assert (a,b)==(PORTAL,0x54d078)
            self.events.append((tag,))
        elif tag=="particle_create":
            ret=PARTICLES
            self.events.append((tag,self.string(a)))
        elif tag in ("release","remove","retain","particle_stop"):
            self.events.append((tag,self.named[a]))
        elif tag in ("child","child_z"):
            self.events.append((tag,self.named[a],self.named[b],signed(c) if tag=="child_z" else 0))
        elif tag=="sprite":
            name=self.string(a)
            if name=="gradientBar.png":
                ret=GLOW
            else:
                assert name=="square_02_001.png"
                n=len(self.squares)
                ret=NODES+0x100*n
                self.squares.append(ret)
                self.named[ret]=f"square:{n}"
                self.w(ret,self.table[NODES])
            self.events.append((tag,name))
        elif tag=="texture":
            assert a==GLOW
            ret=TEXTURE
        elif tag=="roundf":
            value=number(a)
            assert value>=0.0
            ret=unpack("<I",pack("<f",int(value+0.5)))[0]
        elif tag in ("position_type","blend"):
            self.events.append((tag,self.named[a],b,c if tag=="blend" else 0))
        elif tag in ("radius","scale_y","rotate","update"):
            self.events.append((tag,self.named[a],number(b)))
        elif tag in ("set_pos","start_pos"):
            self.events.append((tag,self.named[a],self.point(b)))
        else:
            raise AssertionError(tag)
        uc.reg_write(REGS[0],ret&MASK)
        uc.reg_write(UC_ARM_REG_PC,uc.reg_read(UC_ARM_REG_LR))

    def run(self,name,argument):
        if name==PARTICLE:
            self.uc.mem_write(ARG,b"testParticle.plist\0")
            args=(PORTAL,ARG,argument,0)
        else:
            args=(PORTAL,argument,0,0)
        for reg,val in zip(REGS,args):
            self.uc.reg_write(reg,val&MASK)
        self.uc.reg_write(UC_ARM_REG_SP,STACK)
        self.uc.reg_write(UC_ARM_REG_LR,STOP|1)
        self.uc.emu_start(self.entry[name],STOP,count=50000)
        assert self.uc.reg_read(UC_ARM_REG_PC)==STOP,name
        return (self.uc.reg_read(REGS[0]) if name in (INIT,PARTICLE) else None,
                self.events,self.point(PORTAL+0x284),bytes(self.uc.mem_read(PORTAL,0x31c)))


def validate(name,arg,opts,result):
    retval,events,offset,state=result
    if name==INIT and not opts.get("accept",True):
        assert retval==0 and events==[("base_init","edit_eLevelEndBtn_001.png")]
    elif name==INIT:
        assert retval==1 and offset==(-15.0,0.0)
        height=opts["height"]
        n=int(height*1.5/30+0.5)
        assert len([event for event in events if event==("sprite","square_02_001.png")])==n
        assert [(e[1],e[2]) for e in events if e[0]=="set_pos"] == [
            (f"square:{i}",(0.0,((n//2)-i)*30.0)) for i in range(n)]
        assert ("radius","particle",height/2.0) in events
        assert ("blend","glow",0x302,1) in events
        assert ("position_type","particle",2,0) in events
        assert ("child_z","layer","particle",3) in events
        assert (state[0x270],state[0x2b0],state[0x2b8],state[0x2f8],state[0x30c])==(0,7,0,0,1)
    elif name==POSITION:
        expected=[("base_position",(1020.0,120.0))]
        if opts.get("glow"):
            expected+=[("set_pos","glow",(991.0,120.0))]
        if opts.get("particle_pointer"):
            expected+=[("set_pos","particle",(1005.0,120.0))]
        assert events==expected
    elif name==PARTICLE:
        assert retval==PARTICLES
        assert events==[("release","old"),("remove","old"),("particle_create","testParticle.plist"),
                        ("child_z","layer","particle",arg),("retain","particle"),("particle_stop","particle")]
    elif not arg or opts.get("was_visible"):
        assert events==[("base_visible",arg)]
    else:
        y=opts.get("camera_y",20.0)+opts.get("height",320.0)/2.0
        if not opts.get("flying"):
            y=max(y,225.0)
        assert events[-2:]==[("start_pos","portal",(1000.0,y)),("update","particle",1.0)]
        assert [e[0] for e in events].count("get_camera_pos")==(
            1 if opts.get("flying") or y==225.0 else 2)


LIFETIME=("_ZN15EndPortalObjectC1Ev","_ZN15EndPortalObjectD1Ev","_ZN15EndPortalObjectD0Ev")


class LifetimeTrial(FrameTrial):
    def __init__(self,original,fixture):
        super().__init__(original)
        self.uc.mem_map(ROOT,0x20000)
        self.entry={n:self.ref[n][1] for n in LIFETIME}
        self.events=[]
        self.calls={self.ref[n][1]&~1:tag for n,tag in {
            "_ZN10GameObjectC2Ev":"base_ctor",
            "_ZN10GameObjectD2Ev":"base_dtor",
            "_ZdlPv":"delete",
        }.items()}
        if fixture:
            linked={s[0]:s for s in fixture.symbols(".symtab")}
            for name,address in self.entry.items():
                sym=linked[name]
                assert sym[1]==address
                self.uc.mem_write(address&~1,fixture.body(sym))

    def tables(self):
        return tuple(self.word(PORTAL+o) for o in (0,0x128,0x12c))

    def call(self,uc,pc,_size,_):
        if pc==STOP:
            uc.emu_stop()
            return
        tag=self.calls.get(pc)
        if tag is None:
            return
        assert uc.reg_read(REGS[0])==PORTAL
        self.events.append((tag,self.tables()))
        uc.reg_write(UC_ARM_REG_PC,uc.reg_read(UC_ARM_REG_LR))

    def run(self,name):
        for o in (0,0x128,0x12c):
            self.w(PORTAL+o,0xa5a5a5a5)
        self.w(PORTAL+0x318,GLOW)
        self.uc.reg_write(REGS[0],PORTAL)
        self.uc.reg_write(UC_ARM_REG_SP,STACK)
        self.uc.reg_write(UC_ARM_REG_LR,STOP|1)
        self.uc.emu_start(self.entry[name],STOP,count=50000)
        assert self.uc.reg_read(UC_ARM_REG_PC)==STOP and self.word(PORTAL+0x318)==GLOW
        return self.events,self.tables()


def check_lifetime(original,fixture):
    expected=(0x534000,0x5342a4,0x5342bc)
    definitions=(
        ("complete portal constructor",[("base_ctor",(0xa5a5a5a5,)*3)]),
        ("complete portal destructor",[("base_dtor",expected)]),
        ("deleting portal destructor",[("base_dtor",expected),("delete",expected)]),
    )
    for name,(label,events) in zip(LIFETIME,definitions):
        old=LifetimeTrial(original,None).run(name)
        new=LifetimeTrial(original,fixture).run(name)
        assert old==new==(events,expected),(label,old,new)
        print(f"PASS {label}")
    return len(LIFETIME)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("apk",type=Path)
    parser.add_argument("fixture",type=Path)
    parser.add_argument("--lifetime",type=Path,help="also test the portal constructor/destructor entries")
    args=parser.parse_args()
    original=Elf(apk_lib(args.apk))
    fixture=Elf(args.fixture.read_bytes())
    cases=(
        ("base portal init failure",INIT,0,dict(accept=False)),
        ("portal init at a small viewport",INIT,0,dict(height=100.0)),
        ("portal init at a tall viewport",INIT,0,dict(height=330.0)),
        ("replace existing particle ownership",PARTICLE,3,dict(particle_pointer=OLD)),
        ("position without effects",POSITION,ARG,{}),
        ("position moves glow and particle together",POSITION,ARG,dict(glow=True,particle_pointer=PARTICLES)),
        ("hide passes through only",VISIBLE,0,dict(was_visible=True)),
        ("already visible does not update particles",VISIBLE,1,dict(was_visible=True)),
        ("first visible in ship mode",VISIBLE,1,dict(flying=True,particle_pointer=PARTICLES)),
        ("ground mode applies scene floor",VISIBLE,1,dict(particle_pointer=PARTICLES)),
        ("ground mode can follow higher camera",VISIBLE,1,dict(camera_y=120.0,particle_pointer=PARTICLES)),
    )
    for label,name,argument,options in cases:
        old=Trial(original,None,options).run(name,argument)
        new=Trial(original,fixture,options).run(name,argument)
        assert old==new,(label,old[:3],new[:3])
        validate(name,argument,options,new)
        print(f"PASS {label}")
    count=len(cases)
    if args.lifetime:
        count+=check_lifetime(original,Elf(args.lifetime.read_bytes()))
    print(f"PASS: {count} original-vs-rebuilt end portal cases")


if __name__=="__main__":
    main()
