"""ARM differential for best percentages, counters, and completion persistence.

Both ARM paths use a synthetic Cocos dictionary and DS coder. The progress
arithmetic, achievement selection, duplicate check and serialize/restore
calls execute in the binary under test.
"""
import argparse
import math
from struct import pack, unpack
from pathlib import Path

from check_frames import Trial, PAGE, REGS, SAVE, STOP, STACK, MASK
from elf32 import Elf, apk_lib
from unicorn.arm_const import UC_ARM_REG_PC, UC_ARM_REG_LR, UC_ARM_REG_SP

LEVEL, GAME, STATS, COUNTS, COMPLETED, CODER, COUNTS_2, COMPLETED_2 = (
    PAGE + off for off in (0x100,0x400,0x700,0x900,0xa00,0xb00,0xc00,0xd00)
)
SAVE_PERCENT = "_ZN11GJGameLevel14savePercentageEib"
REPORT = "_ZN11GameManager24reportPercentageForLevelEiib"
MANAGER = "_ZN16GameStatsManager"
COMPLETE = MANAGER+"14completedLevelEib"
HAS_COMPLETE = MANAGER+"17hasCompletedLevelEib"
COUNT = MANAGER+"13incrementStatEPKc"
ENCODE = MANAGER+"12encodeDataToEP13DS_Dictionary"
LOAD = MANAGER+"10dataLoadedEP13DS_Dictionary"
SETUP = MANAGER+"10firstSetupEv"
SYMBOLS = {SAVE_PERCENT, REPORT, COMPLETE, HAS_COMPLETE, COUNT, ENCODE, LOAD, SETUP,
           MANAGER+"4initEv", MANAGER+"7getStatEPKc",
           MANAGER+"11getLevelKeyEib", MANAGER+"16checkAchievementEPKc"}

DIRECT = {
    "floorf":"floor",
    "_ZN7cocos2d5CCLogEPKcz":"log",
    "_ZN7cocos2d8CCString16createWithFormatEPKcz":"formatInt",
    "_ZNK7cocos2d8CCString10getCStringEv":"asCString",
    "_ZNK7cocos2d8CCString8intValueEv":"intValue",
    "_ZN7cocos2d12CCDictionary6createEv":"newDict",
    "_ZN7cocos2d12CCDictionary12objectForKeyERKSs":"lookup",
    "_ZN7cocos2d12CCDictionary11valueForKeyERKSs":"value",
    "_ZN7cocos2d12CCDictionary9setObjectEPNS_8CCObjectERKSs":"set",
    "_ZN7cocos2d8CCObject6retainEv":"retain",
    "_ZN13DS_Dictionary13setDictForKeyEPKcPN7cocos2d12CCDictionaryE":"encodeDict",
    "_ZN13DS_Dictionary13getDictForKeyEPKc":"decodeDict",
    "_ZN11GameManager11sharedStateEv":"manager",
    "_ZN11GameManager23reportAchievementWithIDEPKci":"achievement",
}


def signed(n):
    return n-(1<<32) if n >= 1<<31 else n


class StatsTrial(Trial):
    def __init__(self, ref, fixture):
        super().__init__(ref)
        self.next=SAVE
        self.events=[]
        self.dicts={COUNTS:{},COMPLETED:{},COUNTS_2:{},COMPLETED_2:{}}
        self.keys={}
        self.created=0
        self.empty_string=self.reserve("")
        self.w(STATS+0x128,COUNTS)
        self.w(STATS+0x12c,COMPLETED)
        for n,t in DIRECT.items():
            self.calls[self.ref[n][1]&~1]=t
        if fixture is not None:
            found={s[0]:s for s in fixture.symbols(".symtab") if s[0] in SYMBOLS}
            assert set(found)==SYMBOLS,SYMBOLS-set(found)
            for n,s in found.items():
                assert s[1]==self.ref[n][1] and s[2]>0
                self.uc.mem_write(s[1]&~1,fixture.body(s))
            for n,h in zip(fixture.names,fixture.sections):
                if n.startswith(".gd_stats_") and h[1]!=8:
                    self.uc.mem_write(h[3],fixture.data[h[4]:h[4]+h[5]])

    def call(self,uc,pc,size,ctx):
        tag=self.calls.get(pc)
        if tag not in DIRECT.values():
            return super().call(uc,pc,size,ctx)
        a,b,c,_=(uc.reg_read(x) for x in REGS)
        ret=a
        if tag=="floor":
            ret=unpack("<I",pack("<f",math.floor(unpack("<f",pack("<I",a))[0])))[0]
        elif tag=="log":
            self.events.append((tag,self.string(a),signed(b),self.percents()))
        elif tag=="formatInt":
            ret=self.reserve(self.string(a)%signed(b))
        elif tag=="asCString":
            pass
        elif tag=="intValue":
            s=self.string(a)
            ret=int(s) if s else 0
        elif tag in ("lookup","value"):
            k=self.value(b)
            ret=self.dicts[a].get(k,0 if tag=="lookup" else self.empty_string)
            self.events.append((tag,a,k))
        elif tag=="set":
            k=self.value(c)
            self.dicts[a][k]=b
            self.events.append((tag,a,k,self.string(b)))
        elif tag=="manager":
            ret=GAME
        elif tag=="achievement":
            assert a==GAME
            self.events.append((tag,self.string(b),signed(c)))
        elif tag=="newDict":
            ret=(COUNTS_2,COMPLETED_2)[self.created]
            self.created+=1
            self.events.append((tag,ret))
        elif tag=="retain":
            self.events.append((tag,a))
        elif tag=="encodeDict":
            assert a==CODER
            k=self.string(b)
            self.keys[k]=c
            self.events.append((tag,k,c))
        elif tag=="decodeDict":
            assert a==CODER
            k=self.string(b)
            ret=self.keys[k]
            self.events.append((tag,k,ret))
        else: raise AssertionError(tag)
        uc.reg_write(REGS[0],ret&MASK)
        uc.reg_write(UC_ARM_REG_PC,uc.reg_read(UC_ARM_REG_LR))

    def run(self,name,*args):
        for reg,arg in zip(REGS,args):
            self.uc.reg_write(reg,arg&MASK)
        self.uc.reg_write(UC_ARM_REG_SP,STACK)
        self.uc.reg_write(UC_ARM_REG_LR,STOP|1)
        self.uc.emu_start(self.ref[name][1],STOP,count=24000)
        assert self.uc.reg_read(UC_ARM_REG_PC)==STOP,(name,hex(self.uc.reg_read(UC_ARM_REG_PC)),self.events)
        return self.uc.reg_read(REGS[0])

    def percents(self):
        return tuple(signed(self.word(LEVEL+i)) for i in (0x168,0x16c))

    def snapshot(self):
        return self.percents(),tuple(sorted((p,tuple(sorted((k,self.string(v)) for k,v in d.items())))
                                          for p,d in self.dicts.items())),self.events


def assess(ref,fixture,action):
    a=StatsTrial(ref,None)
    b=StatsTrial(ref,fixture)
    action(a)
    action(b)
    assert a.snapshot()==b.snapshot(),(a.snapshot(),b.snapshot())


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("apk",type=Path)
    p.add_argument("fixture",type=Path)
    args=p.parse_args()
    ref=Elf(apk_lib(args.apk))
    fixture=Elf(args.fixture.read_bytes())
    total=0

    for mode,old,value,expected in (
        (0,0,-(2**31),(0,62)), (0,55,32,(55,62)), (0,55,55,(55,62)),
        (0,55,56,(56,62)), (0,55,100,(100,62)), (0,55,2**31-1,(100,62)),
        (1,55,-1,(81,55)), (1,55,56,(81,56)), (1,100,101,(81,100)),
    ):
        def percentage(t):
            origin=(81,old) if mode else (old,62)
            for offset,val in zip((0x168,0x16c),origin):t.w(LEVEL+offset,val)
            t.run(SAVE_PERCENT,LEVEL,value,mode)
            assert t.percents()==expected,(mode,old,value,t.percents())
            want=[] if expected==origin else [("log",
                "New Practice Mode record! %i" if mode else "New Normal Mode record! %i",
                expected[mode],origin)]
            assert t.events==want
        assess(ref,fixture,percentage)
        total+=1

    for ident,mode,value in ((1,0,78),(7,1,100),(3,1,-7),(0,0,25),(0,1,31),(-1,0,88),(8,1,89),(8,0,101)):
        def report(t):
            t.run(REPORT,GAME,ident,value,mode)
            events=[("achievement",f"geometry.ach.level{ident:02d}{'a' if mode else 'b'}",value)] if 1<=ident<=7 else []
            assert t.events==events,(ident,mode,value,t.events)
        assess(ref,fixture,report)
        total+=1

    for custom,key in ((0,"n_72"),(1,"c_72")):
        def completion(t):
            assert t.run(HAS_COMPLETE,STATS,72,custom)==0
            assert t.run(HAS_COMPLETE,STATS,72,1-custom)==0
            t.run(COMPLETE,STATS,72,custom)
            assert t.run(HAS_COMPLETE,STATS,72,custom)==1
            assert t.run(HAS_COMPLETE,STATS,72,1-custom)==0
            t.run(COMPLETE,STATS,72,custom)
            assert t.string(t.dicts[COMPLETED][key])=="1"
            stat="4" if custom else "3"
            assert t.string(t.dicts[COUNTS][stat])=="1"
            assert [x for x in t.events if x[0]=="set"]==[("set",COMPLETED,key,"1"),("set",COUNTS,stat,"1")]
            actual=[x for x in t.events if x[0]=="achievement"]
            expected=[("achievement","geometry.ach.custom01",100),
                      ("achievement","geometry.ach.custom02",10)] if custom else []
            assert actual==expected
        assess(ref,fixture,completion)
        total+=1

    for key,initial,achievements in (
        ("1",None,(("jump01",0),("jump02",0))),
        ("1",999,(("jump01",100),("jump02",10))),
        ("1",13000,(("jump01",100),("jump02",100))),
        ("2",99,(("attempt01",100),("attempt02",20))),
        ("2",499,(("attempt01",100),("attempt02",100))),
        ("4",10,(("custom01",100),("custom02",110))),
        ("misc",None,()),
    ):
        def counter(t):
            if initial is not None:t.dicts[COUNTS][key]=t.reserve(str(initial))
            t.run(COUNT,STATS,t.reserve(key))
            assert int(t.string(t.dicts[COUNTS][key]))==(initial or 0)+1
            assert [x[1:] for x in t.events if x[0]=="achievement"]==[
                (f"geometry.ach.{name}",v) for name,v in achievements],t.events
        assess(ref,fixture,counter)
        total+=1

    def persistence(t):
        assert t.run(MANAGER+"4initEv",STATS)==1
        t.run(SETUP,STATS)
        assert t.events==[("newDict",COUNTS_2),("retain",COUNTS_2),
                          ("newDict",COMPLETED_2),("retain",COMPLETED_2)]
        t.events.clear()
        t.run(ENCODE,STATS,CODER)
        t.w(STATS+0x128,0)
        t.w(STATS+0x12c,0)
        t.run(LOAD,STATS,CODER)
        assert (t.word(STATS+0x128),t.word(STATS+0x12c))==(COUNTS_2,COMPLETED_2)
        assert t.events==[("encodeDict","GS_value",COUNTS_2),("encodeDict","GS_completed",COMPLETED_2),
                          ("decodeDict","GS_value",COUNTS_2),("retain",COUNTS_2),
                          ("decodeDict","GS_completed",COMPLETED_2),("retain",COMPLETED_2)]
    assess(ref,fixture,persistence)
    print(f"PASS {total+1} ARM percentage, statistics and persistence differential cases")


if __name__=="__main__":
    main()
