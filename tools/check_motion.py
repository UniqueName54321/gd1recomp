"""Run only recovered ARM functions in Unicorn with a synthetic Cocos scene.
No APK installation; the original and rebuilt functions run against identical
mock Cocos objects. This is differential testing, not a whole-game test.
"""
import argparse
from pathlib import Path
from struct import pack, unpack, unpack_from
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_ARM, UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R3, UC_ARM_REG_SP, UC_ARM_REG_LR, UC_ARM_REG_PC, UC_ARM_REG_CPSR
from elf32 import Elf, apk_lib

PLAYER=0x1000000
POINT=0x1040000
PLAY=PLAYER+0xb000
STATE=PLAYER+0xc000
ACTIVE=PLAYER+0xd000
VIRTUAL=0x1050000
STOP=0x1051000
REGS=(UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3)
OBJECTS={
    "icon":0x32c,"streak":0x330,"particle":0x3b0,"exhaust":0x3b4,
    "thrust":0x3b8,"trail":0x3bc,"burstA":0x3c4,"burstB":0x3c8,
}

def rawfloat(i): return unpack("<f",pack("<I",i))[0]
def bits(f): return unpack("<I",pack("<f",f))[0]

def run(ref, patched, symbol, arg, options):
    syms={s[0]:s for s in ref.symbols(".dynsym")}
    if patched:
        rebuilt={s[0]:s for s in patched.symbols(".symtab")}
        sym=rebuilt[symbol]
    else: sym=syms[symbol]
    cpu=Uc(UC_ARCH_ARM,UC_MODE_ARM)
    cpu.mem_map(0,0x600000)
    cpu.mem_map(PLAYER,0x60000)
    # Respect ELF file offsets vs mapped virtual addresses.
    for h in ref.sections:
        if h[2]&2 and h[1]!=8:
            cpu.mem_write(h[3],ref.data[h[4]:h[4]+h[5]])
    if patched: cpu.mem_write(sym[1]&~1,patched.body(sym))
    def w(a,value):cpu.mem_write(a,pack("<I",value&0xffffffff))
    def r(a):return unpack("<I",cpu.mem_read(a,4))[0]
    def fl(a,v):w(a,bits(v))
    def flag(offset,value):cpu.mem_write(PLAYER+offset,bytes([int(value)]))
    def rdpt(a):return unpack("<ff",cpu.mem_read(a+24,8))
    def wrpt(a,xy):cpu.mem_write(a+24,pack("<ff",*xy))
    def dbl(a,v):cpu.mem_write(a,pack("<d",v))
    def rdbl(a):return unpack("<d",cpu.mem_read(a,8))[0]
    def note(*event):events.append(event)

    events=[]
    is_main=symbol=="_ZN9PlayLayer6updateEf"
    collisions=0
    calls={}
    obj_labels={PLAYER:"player"}
    virtual_names={
        0x30:"rotation",0x34:"rotate",0x44:"scaleY",0x48:"position",
        0x4c:"setPosition",0x8c:"parent",0x164:"angle",0x168:"setAngle",
        0x174:"gravity",0x178:"setGravity",0x10:"tickObject",
        0x288:"setStateVar",0x2d4:"setTouchedRing",0x2ac:"setLastP",0x29c:"getFlyMode",
    }
    for index,(offset,label) in enumerate(virtual_names.items()):
        address=VIRTUAL+index*4
        w(POINT+offset,address|1)
        calls[address]=label
    w(PLAYER,POINT)
    for j,(label,offset) in enumerate(OBJECTS.items(),1):
        addr=PLAYER+0x1000*j
        obj_labels[addr]=label
        w(addr,POINT);w(PLAYER+offset,addr)
        wrpt(addr+0x500,(5.0+j*2.0,10.0-j*3.0))
        wrpt(addr+0x550,(1.0+j,3.0+j))
        fl(addr+0x5a0,30.0+j)
    wrpt(PLAYER+0x500,(13.0,21.0))
    wrpt(PLAYER+0x3d0,(11.0,20.0))
    fl(PLAYER+0x5a4,12.0)
    dbl(PLAYER+0x338,5.77);dbl(PLAYER+0x340,11.0);dbl(PLAYER+0x348,0.9)
    dbl(PLAYER+0x368,options.get("velocity",-3.0))
    for field,ofs in {
        "dead":0x3ce,"locked":0x415,"fly":0x3cc,"flipped":0x3cd,
        "held":0x353,"canJump":0x352,"isJumping":0x351,
        "ground":0x414,"dust":0x359,"thrust":0x35a,"noCircle":0x350,
        "alternate":0x3c0,
    }.items():flag(ofs,options.get(field,0))
    w(PLAYER+0x38c,options.get("counter",0))
    fl(PLAYER+0x35c,options.get("temp",0.0))
    fl(PLAYER+0x360,options.get("tempAt",50.0))

    def named(n,label):
        calls[syms[n][1]&~1]=label
    for n,label in {
        "_ZN7cocos2d7CCPointC1Eff":"pointXY",
        "_ZN7cocos2d7CCPointC1ERKS0_":"pointCopy",
        "_ZN7cocos2d7CCPointaSERKS0_":"pointCopy",
        "_ZN7cocos2d7CCPointD1Ev":"ignore",
        "_ZN7cocos2d6CCNode19convertToWorldSpaceERKNS_7CCPointE":"world",
        "_ZN7cocos2d6CCNode18convertToNodeSpaceERKNS_7CCPointE":"local",
        "_ZN7cocos2d16CCParticleSystem10stopSystemEv":"stop",
        "_ZN7cocos2d16CCParticleSystem12resumeSystemEv":"resume",
        "_ZN7cocos2d16CCParticleSystem11resetSystemEv":"reset",
        "_ZN7cocos2d6CCNode14getActionByTagEi":"actionByTag",
        "_ZN7cocos2d6CCNode15stopActionByTagEi":"stopTag",
        "_ZN7cocos2d6CCNode9runActionEPNS_8CCActionE":"runAction",
        "_ZN7cocos2d5CCLogEPKcz":"ignore",
        "_ZN7cocos2d8CCAction6setTagEi":"setTag",
        "_ZN7cocos2d11CCDelayTime6createEf":"delay",
        "_ZN7cocos2d10CCCallFunc6createEPNS_8CCObjectEMS1_FvvE":"callback",
        "_ZN7cocos2d10CCSequence6createEPNS_18CCFiniteTimeActionEz":"sequence",
        "_ZN12PlayerObject13touchedObjectEP10GameObject":"touchedObject",
        "_ZN12PlayerObject18tryPlaceCheckpointEv":"tryPlaceCheckpoint",
        "_ZN12PlayerObject12stopRotationEv":"stopRotation",
        "_ZN12PlayerObject15runRotateActionEv":"runRotateAction",
        "_ZN12PlayerObject14activateStreakEv":"activateStreak",
        "_ZN12PlayerObject16deactivateStreakEv":"deactivateStreak",
        "_ZN12PlayerObject17spawnPortalCircleEN7cocos2d10_ccColor3BEf":"circle",
    }.items(): named(n,label)
    calls.update({0x1b1824:"pointAdd",0x1b1f6c:"clock",0x1b172c:"rgb",0x118144:"memcpy",
                  0x118a50:"atan2"})
    if is_main:
        w(PLAY+0x1ec,PLAYER);w(PLAY+0x1a0,STATE);w(PLAY+0x190,ACTIVE)
        w(PLAY+0x1a8,PLAYER+0x1000) # Synthetic audio manager
        cpu.mem_write(PLAY+0x1b4,bytes([int(options.get("frozen",False))]))
        cpu.mem_write(PLAY+0x1e0,bytes([int(options.get("audioPaused",False))]))
        for n,label in {
            "_ZN7cocos2d7CCArray5countEv":"count",
            "_ZN7cocos2d7CCArray13objectAtIndexEj":"objectAt",
            "_ZN9PlayLayer15checkCollisionsEf":"collision",
            "_ZN9PlayLayer12updateCameraEf":"camera",
            "_ZN9PlayLayer16updateVisibilityEv":"visibility",
            "_ZN9PlayLayer17checkSpawnObjectsEv":"spawn",
            "_ZN17AudioEffectsLayer9audioStepEf":"audio",
            "_ZN12PlayerObject18updateShipRotationEv":"shipRotate",
            "_ZN10GameObject11updateStateEv":"updateState",
        }.items():named(n,label)
    wa=PLAYER+0x50200
    for address in list(calls)+[STOP]:
        if address>=VIRTUAL:
            cpu.mem_write(address,b"\x70\x47") # valid Thumb BX LR, hooks supply values
    def hook(uc,address,size,_):
        nonlocal collisions
        if address==STOP:
            uc.emu_stop();return
        label=calls.get(address)
        if not label:return
        a,b,c,d=(uc.reg_read(reg) for reg in REGS)
        who=obj_labels.get(a)
        ret=a
        if label=="position":ret=a+0x500
        elif label=="count":ret=2 if a==STATE else 1
        elif label=="objectAt":ret=PLAYER+(0x2000+b*0x1000 if a==STATE else 0x4000)
        elif label=="tickObject":note(label,who,rawfloat(b))
        elif label=="setStateVar":note(label,who,b)
        elif label=="setTouchedRing":note(label,b)
        elif label=="setLastP":note(label,rdpt(b));wrpt(a+0x3d0,rdpt(b))
        elif label=="getFlyMode":ret=int(options.get("fly",False))
        elif label=="collision":
            collisions+=1;note(label,rawfloat(b))
            if collisions==options.get("haltAt"):
                cpu.mem_write(PLAY+0x1b4,b"\x01")
        elif label in ("camera","audio"):note(label,rawfloat(b))
        elif label=="angle":ret=r(a+0x5a0)
        elif label=="gravity":ret=a+0x550
        elif label=="rotation":ret=r(a+0x5a4)
        elif label=="parent":ret=PLAYER
        elif label=="setPosition":
            xy=rdpt(b);wrpt(a+0x500,xy);note(label,who,xy)
        elif label=="setGravity":
            xy=rdpt(b);wrpt(a+0x550,xy);note(label,who,xy)
        elif label=="rotate":
            w(a+0x5a4,b);note(label,who,rawfloat(b))
        elif label=="setAngle":
            w(a+0x5a0,b);note(label,who,rawfloat(b))
        elif label=="scaleY":note(label,who,rawfloat(b))
        elif label=="pointXY":wrpt(a,(rawfloat(b),rawfloat(c)))
        elif label=="pointCopy":wrpt(a,rdpt(b))
        elif label=="pointAdd":wrpt(a,tuple(x+y for x,y in zip(rdpt(b),rdpt(c))))
        elif label=="world":
            x,y=rdpt(c);wrpt(a,(x+80,y+50))
        elif label=="local":
            x,y=rdpt(c);wrpt(a,(x-40,y-30))
        elif label=="clock":ret=bits(51.0)
        elif label=="rgb":ret=(a&255)|((b&255)<<8)|((c&255)<<16)
        elif label=="circle":note(label,b&0xffffff,rawfloat(c))
        elif label=="memcpy":uc.mem_write(a,bytes(uc.mem_read(b,c)))
        elif label=="atan2":
            import math
            y,x=unpack("<dd",pack("<IIII",a,b,c,d))
            low,high=unpack("<II",pack("<d",math.atan2(y,x)))
            ret=low;uc.reg_write(UC_ARM_REG_R1,high)
        elif label=="delay":ret=wa;note(label,rawfloat(a))
        elif label=="callback":ret=wa+4;note(label,b,c)
        elif label=="sequence":ret=wa+8;note(label,a-wa,b-wa,c)
        elif label=="actionByTag":note(label,b);ret=wa if options.get("action") else 0
        elif label in ("stopTag","setTag"):note(label,b)
        elif label=="runAction":note(label,b-wa)
        elif label!="ignore":note(label,who)
        uc.reg_write(UC_ARM_REG_R0,ret)
        lr=uc.reg_read(UC_ARM_REG_LR)
        uc.reg_write(UC_ARM_REG_PC,lr)

    cpu.hook_add(UC_HOOK_CODE,hook)
    cpu.reg_write(UC_ARM_REG_SP,PLAYER+0x5f000)
    cpu.reg_write(UC_ARM_REG_LR,STOP|1)
    cpu.reg_write(UC_ARM_REG_R0,PLAY if is_main else PLAYER)
    cpu.reg_write(UC_ARM_REG_R1,arg)
    cpu.emu_start(sym[1],0,count=150000)
    if (cpu.reg_read(UC_ARM_REG_PC)&~1)!=STOP:raise RuntimeError("Function did not return")
    return {"events":events,"state":bytes(cpu.mem_read(PLAYER,0x500)),
            "loop_state":bytes(cpu.mem_read(PLAY,0x254)) if is_main else b"",
            "velocity":rdbl(PLAYER+0x368),"position":rdpt(PLAYER+0x500)}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("apk",type=Path)
    p.add_argument("patch",type=Path,help="gameplay.elf from the matcher")
    opts=p.parse_args()
    ref=Elf(apk_lib(opts.apk))
    rebuilt=Elf(opts.patch.read_bytes())
    matrix={
        "_ZN9PlayLayer6updateEf":[
            (bits(.1),{}),(bits(.016),{"haltAt":2,"fly":True}),
            (bits(.016),{"frozen":True,"audioPaused":True}),
        ],
        "_ZN12PlayerObject6updateEf":[
            (bits(.25),{"dead":True}),(bits(.25),{"locked":True}),
            (bits(.25),{"ground":True}),(bits(.25),{"dust":True}),
            (bits(.25),{"dust":True,"action":True}),
            (bits(.25),{"fly":True,"held":True,"ground":True,"velocity":1.0,"counter":19}),
            (bits(.25),{"fly":True,"thrust":True,"flipped":True,"temp":2.0}),
        ],
        "_ZN12PlayerObject11flipGravityEb":[
            (0,{}),(1,{}),(1,{"fly":True}),(0,{"fly":True,"flipped":True}),
            (1,{"noCircle":True,"velocity":5.0}),
        ],
        "_ZN12PlayerObject9hitGroundEb":[
            (0,{}),(0,{"alternate":True,"action":True}),(0,{"fly":True}),
            (1,{"flipped":True}),(0,{"ground":True}),
        ],
        "_ZN12PlayerObject10updateJumpEf":[
            (bits(.25),{"held":True,"canJump":True}),
            (bits(.25),{"isJumping":True,"velocity":3.0}),
            (bits(.25),{"isJumping":True,"velocity":-4.8}),
            (bits(.25),{"velocity":-24.0,"ground":True}),
            (bits(.25),{"flipped":True,"velocity":24.0,"ground":True}),
            (bits(.25),{"fly":True,"held":True,"velocity":12.0}),
            (bits(.25),{"fly":True,"flipped":True,"velocity":12.0}),
        ],
    }
    passed=0
    for symbol,cases in matrix.items():
        for i,(arg,case) in enumerate(cases):
            orig=run(ref,None,symbol,arg,case)
            new=run(ref,rebuilt,symbol,arg,case)
            if orig!=new:
                if orig["events"]!=new["events"]:
                    print("Original calls:",orig["events"])
                    print("Rebuilt calls:",new["events"])
                if orig["state"]!=new["state"]:
                    diff=[f"{i:#x}:{a:02x}>{b:02x}" for i,(a,b) in enumerate(zip(orig["state"],new["state"])) if a!=b]
                    print("State differences:",", ".join(diff))
                raise AssertionError((symbol,i,case))
            if symbol=="_ZN9PlayLayer6updateEf":
                collisions=[e[1] for e in new["events"] if e[0]=="collision"]
                expected=[.5]*4 if i==0 else [rawfloat(bits(rawfloat(arg)*60.0))/4]*2 if i==1 else []
                assert collisions==expected,(collisions,expected)
                audio=[e[1] for e in new["events"] if e[0]=="audio"]
                assert audio==([] if i==2 else [rawfloat(arg)]),audio
            passed+=1
        print(f"PASS {symbol}: {len(cases)} cases")
    print(f"PASS: {passed} original-vs-rebuilt ARM cases")

if __name__=="__main__":main()
