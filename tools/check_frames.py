"""ARM differential checks for scene tokenization and object frame mappings.

Run from a verified frame fixture. The two ARM implementations are real;
legacy GNU basic_string, Cocos strings/arrays and libc atoi are mocked at
their observed ABI entries. This is not a portable replacement tokenizer.
"""
import argparse
from pathlib import Path
import re
from struct import pack, unpack

from unicorn import Uc, UC_ARCH_ARM, UC_MODE_ARM, UC_HOOK_CODE
from unicorn.arm_const import (
    UC_ARM_REG_PC, UC_ARM_REG_LR, UC_ARM_REG_SP, UC_ARM_REG_R0, UC_ARM_REG_R1,
    UC_ARM_REG_R2, UC_ARM_REG_R3,
)
from elf32 import Elf, apk_lib
from place_frames import (
    KEY, FRAME, SCENE_TOKENIZER, OBJECT_TOKENIZER, SCENE_EQUALITY,
    OBJECT_EQUALITY, STRIPPED, MAP_RE, FRAME_ABI,
)

PAGE = 0x1000000
SAVE = PAGE + 0x1000
ARG0 = PAGE + 0x2000
ARG1 = PAGE + 0x2010
STOP = PAGE + 0x4000
STACK = PAGE + 0xf000
ARRAY = PAGE + 0x8
REGS = (UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R3)
MASK = 0xffffffff


class Trial:
    def __init__(self, original, fixture=None):
        self.uc = Uc(UC_ARCH_ARM, UC_MODE_ARM)
        self.uc.mem_map(0, 0x600000)
        self.uc.mem_map(PAGE, 0x10000)
        self.ref = {s[0]:s for s in original.symbols(".dynsym") if s[0] and s[3] == 2}
        self.entry = {k:self.ref[k][1] for k in (KEY, FRAME)}
        internals = (SCENE_TOKENIZER, OBJECT_TOKENIZER, SCENE_EQUALITY, OBJECT_EQUALITY)
        self.entry.update({k:STRIPPED[k][0] for k in internals})
        for h in original.sections:
            if h[2]&2 and h[1]!=8 and h[5]:
                self.uc.mem_write(h[3], original.data[h[4]:h[4]+h[5]])
        if fixture:
            seen = set()
            for sym in fixture.symbols(".symtab"):
                name = sym[0]
                if name in self.entry:
                    if sym[1] != self.entry[name] or sym[2] <= 0:
                        raise AssertionError(f"Fixture entry drift: {name}")
                    self.uc.mem_write(sym[1]&~1, fixture.body(sym))
                    seen.add(name)
            assert seen==set(self.entry), sorted(self.entry.keys()-seen)
            for n,h in zip(fixture.names,fixture.sections):
                if (n.startswith(".gd_") or n == ".rodata") and h[2]&2 and h[5]:
                    self.uc.mem_write(h[3], fixture.data[h[4]:h[4]+h[5]])
        self.calls = {addr&~1:label for label,(addr,_) in STRIPPED.items()}
        for game_code in internals:
            del self.calls[self.entry[game_code]&~1]
        self.calls.update({self.ref[name][1]&~1:tag for name,tag in {
            "_ZN7cocos2d7CCArray6createEv": "new_array",
            "_ZN7cocos2d7CCArray9addObjectEPNS_8CCObjectE": "append",
            "_ZN7cocos2d8CCString6createERKSs": "new_string",
            "_ZN7cocos2d8CCString16createWithFormatEPKcz": "format",
            "_ZNK7cocos2d8CCString10getCStringEv": "cocos_string",
        }.items()})
        self.uc.hook_add(UC_HOOK_CODE, self.call)
        self.uc.mem_write(STOP,b"\x70\x47")

    def word(self, a):
        return unpack("<I",self.uc.mem_read(a,4))[0]

    def w(self, a, x):
        self.uc.mem_write(a,pack("<I",x&MASK))

    def string(self, a):
        # All literals/inputs in this harness are short and ASCII.
        s = bytes(self.uc.mem_read(a,128)).split(b"\0",1)
        assert len(s)==2, f"Unterminated string at 0x{a:x}"
        return s[0].decode("ascii")

    def reserve(self, value):
        addr = self.next
        data = value.encode("ascii") + b"\0"
        self.uc.mem_write(addr,data)
        self.next += (len(data)+3)&~3
        assert self.next < ARG0
        return addr

    def set_string(self, obj, s):
        self.w(obj,self.reserve(s))

    def value(self, obj):
        return self.string(self.word(obj))

    def call(self, uc, pc, _size, _):
        if pc == STOP:
            uc.emu_stop()
            return
        tag = self.calls.get(pc)
        if tag is None:
            return
        a,b,c,d = (uc.reg_read(r) for r in REGS)
        ret = a
        if tag == "atoi":
            m = re.match(r"\s*([+-]?\d+)",self.string(a))
            ret = int(m[1]) if m else 0
        elif tag == "_ZNSsC1Ev":
            self.set_string(a,"")
        elif tag in ("_ZNSsC1EPKcRKSaIcE","_ZNSsaSEPKc"):
            self.w(a,b)
        elif tag == "_ZNSsaSERKSs":
            self.w(a,self.word(b))
        elif tag == "_ZNKSs6substrEjj":
            self.set_string(a,self.value(b)[c:c+d])
        elif tag == "_ZNKSs4findEPKcj":
            ret = self.value(a).find(self.string(b),c)
        elif tag == "_ZNKSs7compareERKSs":
            x,y = self.value(a),self.value(b)
            ret = (x>y)-(y>x)
        elif tag == "_ZNKSs6lengthEv":
            ret = len(self.value(a))
        elif tag == "_ZNKSs5emptyEv":
            ret = not self.value(a)
        elif tag == "_ZNKSs5c_strEv":
            ret = self.word(a)
        elif tag in ("_ZNSaIcEC1Ev","_ZNSaIcED1Ev","_ZNSsD1Ev"):
            pass
        elif tag == "format":
            assert self.string(a) == "%i"
            ret = self.reserve(str(b))
        elif tag == "cocos_string":
            ret = a
        elif tag == "new_array":
            ret = ARRAY
        elif tag == "new_string":
            ret = self.word(a)
        elif tag == "append":
            assert a==ARRAY
            self.tokens.append(self.string(b))
        else:
            raise AssertionError(tag)
        uc.reg_write(UC_ARM_REG_R0,ret&MASK)
        uc.reg_write(UC_ARM_REG_PC,uc.reg_read(UC_ARM_REG_LR))

    def run(self, symbol, first, second=""):
        self.next = SAVE
        self.tokens = []
        arg0, arg1 = self.reserve(first),self.reserve(second)
        if symbol in (SCENE_EQUALITY,OBJECT_EQUALITY):
            self.w(ARG0,arg0)
            self.w(ARG1,arg1)
            arg0,arg1 = ARG0,ARG1
        self.uc.reg_write(UC_ARM_REG_R0,arg0)
        self.uc.reg_write(UC_ARM_REG_R1,arg1)
        self.uc.reg_write(UC_ARM_REG_SP,STACK)
        self.uc.reg_write(UC_ARM_REG_LR,STOP|1)
        self.uc.emu_start(self.entry[symbol],0,count=20000)
        if (self.uc.reg_read(UC_ARM_REG_PC)&~1)!=STOP:
            raise AssertionError("Frame/tokenizer function did not return")
        result = self.uc.reg_read(UC_ARM_REG_R0)
        if symbol in (KEY,FRAME):
            return self.string(result),result==arg0
        if symbol in (SCENE_EQUALITY,OBJECT_EQUALITY):
            return bool(result)
        assert result==ARRAY
        return self.tokens


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("apk",type=Path)
    p.add_argument("fixture",type=Path)
    a=p.parse_args()
    apk = Elf(apk_lib(a.apk))
    original = Trial(apk)
    rebuilt = Trial(apk,Elf(a.fixture.read_bytes()))
    mapping = {int(n): s for n, _, s in MAP_RE.findall(FRAME_ABI.read_text())}
    assert len(mapping)==40
    cases = [(KEY,str(n),"",(mapping.get(n,str(n)),n not in mapping)) for n in range(44)]
    cases += [
        (KEY,"-1","",("-1",True)),(KEY,"44","",("44",True)),
        (KEY," +39tail","",("spike_02_001.png",False)),
        (KEY,"","",("",True)),(KEY,"non-number","",("non-number",True)),
        (FRAME,"SQUARE_01_001.PNG","",("SQUARE_01_001.PNG",True)),
        (FRAME,"09","",("09",True)),(FRAME,"","",("",True)),
    ]
    cases += [(FRAME,s,"",(str(n),False)) for n,s in mapping.items()]
    for symbol,delim in ((SCENE_TOKENIZER,";"),(OBJECT_TOKENIZER,",")):
        cases += [(symbol, first,delim,expected) for first,expected in (
            ("",[]),("one",["one"]),(delim,[""]),
            ("a"+delim+"b",["a","b"]),
            ("a"+delim,["a"]),(delim+"a",["","a"]),
            ("a"+delim*2+"b"+delim,["a","","b"]),
        )]
        cases += [(symbol,"alpha::beta","::",["alpha",":beta"]),
                  (symbol,"ab","",["",""])]
    for symbol in (SCENE_EQUALITY,OBJECT_EQUALITY):
        cases += [(symbol, x,y,expected) for x,y,expected in (
            ("","",True),(" ","",False),("p","p",True),("Portal","portal",False)
        )]
    for name,first,second,expected in cases:
        x = original.run(name,first,second)
        y = rebuilt.run(name,first,second)
        assert x==y==expected, (name,first,second,x,y,expected)
    print(f"PASS {len(cases)} frame/tokenizer/equality ARM differential cases")


if __name__=="__main__":
    main()
