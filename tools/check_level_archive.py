"""Compare level archive calls and round trips with a synthetic dictionary."""
import argparse
from pathlib import Path

from check_completion_stats import StatsTrial, signed, LEVEL, CODER
from check_frames import REGS, MASK, PAGE
from elf32 import Elf, apk_lib
from unicorn.arm_const import UC_ARM_REG_PC, UC_ARM_REG_LR

ENCODE = "_ZN11GJGameLevel15encodeWithCoderEP13DS_Dictionary"
DECODE = "_ZN11GJGameLevel15createWithCoderEP13DS_Dictionary"
CREATE = "_ZN11GJGameLevel6createEv"
VTABLE = PAGE+0x6000
STUBS = PAGE+0x6800
DIRECT = {CREATE:"create"}
for kind, setter in (("Integer","i"), ("Bool","b"), ("String","RKSs")):
    DIRECT[f"_ZN13DS_Dictionary{len(kind)+9}set{kind}ForKeyEPKc{setter}"] = "set"+kind
    DIRECT[f"_ZN13DS_Dictionary{len(kind)+9}get{kind}ForKeyEPKc"] = "get"+kind

FIELDS = (
    (1,0x128,"Integer"), (2,0x12c,"String"), (3,0x130,"String"),
    (4,0x134,"String"), (5,0x138,"String"), (6,0x13c,"Integer"),
    (7,0x140,"Integer"), (8,0x144,"Integer"), (9,0x148,"Integer"),
    (10,0x14c,"Integer"), (11,0x150,"Integer"), (12,0x154,"Integer"),
    (13,0x158,"Bool"), (14,0x159,"Bool"), (15,0x15a,"Bool"),
    (18,0x164,"Integer"), (19,0x168,"Integer"), (20,0x16c,"Integer"),
    (22,0x170,"Integer"), (23,0x174,"Integer"), (21,0x19c,"Integer"),
    (16,0x15c,"Integer"), (17,0x160,"Integer"),
)
ORDER = tuple(f[0] for f in FIELDS)
BY_KEY = {i:(off,kind) for i,off,kind in FIELDS}


class ArchiveTrial(StatsTrial):
    def __init__(self, ref, fixture):
        super().__init__(ref,None)
        self.archive={}
        self.calls[0x418550]="archive:destroy"  # GNU string D1 PLT entry
        for name,tag in DIRECT.items():
            self.calls[self.ref[name][1]&~1]="archive:"+tag
        self.w(LEVEL,VTABLE)
        for i in range(1,24):
            slot=0x4b+2*(i-1) if i!=21 else 0x7b
            if i>=22:slot-=2
            entry=STUBS+4*i
            self.w(VTABLE+4*slot,entry|1)
            self.uc.mem_write(entry,b"\x70\x47")
            self.calls[entry]=f"archive:field:{i}"
        if fixture is not None:
            found=set()
            for s in fixture.symbols(".symtab"):
                if s[0] in (ENCODE,DECODE):
                    assert s[1]==self.ref[s[0]][1] and s[2]==self.ref[s[0]][2]
                    self.uc.mem_write(s[1]&~1,fixture.body(s))
                    found.add(s[0])
            assert found=={ENCODE,DECODE}
            for n,h in zip(fixture.names,fixture.sections):
                if n.startswith(".gd_level_archive_") and h[1]!=8:
                    self.uc.mem_write(h[3],fixture.data[h[4]:h[4]+h[5]])

    def field(self,i,value=None):
        offset,kind=BY_KEY[i]
        address=LEVEL+offset
        if value is not None:
            if kind=="String":self.set_string(address,value)
            elif kind=="Bool":self.uc.mem_write(address,bytes([value]))
            else:self.w(address,value)
        if kind=="String":return self.value(address)
        if kind=="Bool":return bool(self.uc.mem_read(address,1)[0])
        return signed(self.word(address))

    def call(self,uc,pc,size,ctx):
        tag=self.calls.get(pc,"")
        if not tag.startswith("archive:"):
            return super().call(uc,pc,size,ctx)
        tag=tag[8:]
        a,b,c,_=(uc.reg_read(x) for x in REGS)
        ret=a
        if tag=="create":
            self.events.append(("create",))
            ret=LEVEL
        elif tag=="destroy":
            self.events.append(("release temporary", self.value(a)))
        elif tag.startswith("field:"):
            i=int(tag.split(":")[-1])
            assert a==LEVEL
            kind=BY_KEY[i][1]
            value=self.value(b) if kind=="String" else bool(b) if kind=="Bool" else signed(b)
            self.events.append(("store",i,value))
            self.field(i,value)
        elif tag.startswith("set"):
            assert a==CODER
            key=self.string(b)
            value=self.value(c) if tag=="setString" else bool(c) if tag=="setBool" else signed(c)
            self.archive[key]=value
            self.events.append((tag,key,value))
        elif tag.startswith("get"):
            assert (b if tag=="getString" else a)==CODER
            key=self.string(c if tag=="getString" else b)
            default="" if tag=="getString" else False if tag=="getBool" else 0
            value=self.archive.get(key,default)
            self.events.append((tag,key,value))
            if tag=="getString":self.set_string(a,value)
            else:ret=value
        else:raise AssertionError(tag)
        uc.reg_write(REGS[0],ret&MASK)
        uc.reg_write(UC_ARM_REG_PC,uc.reg_read(UC_ARM_REG_LR))


def round_trip(t, values):
    for i in ORDER:t.field(i,values[i])
    t.run(ENCODE,LEVEL,CODER)
    assert list(t.archive)==["kCEK",*(f"k{i}" for i in ORDER)]
    assert t.archive=={"kCEK":4,**{f"k{i}":v for i,v in values.items()}}
    assert t.run(DECODE,CODER)==LEVEL
    assert [event[1] for event in t.events if event[0]=="store"]==list(ORDER)
    assert [event[1] for event in t.events if event[0]=="release temporary"]==[values[i] for i in (2,3,4,5)]
    assert {i:t.field(i) for i in ORDER}==values


def empty(t):
    for i in ORDER:
        kind=BY_KEY[i][1]
        t.field(i,"old" if kind=="String" else True if kind=="Bool" else 17)
    assert t.run(DECODE,CODER)==LEVEL
    assert [event[1] for event in t.events if event[0]=="store"]==list(ORDER)
    assert not any(t.field(i) for i in ORDER)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("apk",type=Path)
    p.add_argument("fixture",type=Path)
    args=p.parse_args()
    ref=Elf(apk_lib(args.apk))
    fixture=Elf(args.fixture.read_bytes())
    values={i:(f"text-{i}" if kind=="String" else i%2==1 if kind=="Bool" else -2*i)
            for i,_,kind in FIELDS}
    for action in (lambda t:round_trip(t,values | {18:11,19:100,20:67}),
                   lambda t:round_trip(t,values | {18:3,19:0,20:100}),empty):
        original=ArchiveTrial(ref,None)
        rebuilt=ArchiveTrial(ref,fixture)
        action(original)
        action(rebuilt)
        assert (original.events,original.archive)==(rebuilt.events,rebuilt.archive)
    print("PASS 3 ARM level archive differential cases")


if __name__=="__main__":
    main()
