"""Fingerprint the pinned original; emit native symbol inventory or local ELF."""
import argparse
import csv
import hashlib
from pathlib import Path
import subprocess
from elf32 import Elf, apk_lib

def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("apk",type=Path)
    cli.add_argument("--symbols",type=Path)
    cli.add_argument("--extract-elf",type=Path)
    args=cli.parse_args()
    native=apk_lib(args.apk)
    elf=Elf(native)
    symbols=[x for x in elf.symbols(".dynsym") if x[0]]
    funcs=[s for s in symbols if s[3]==2]
    print("Pinned APK SHA-256:",hashlib.sha256(args.apk.read_bytes()).hexdigest())
    print("libgame.so SHA-256:",hashlib.sha256(native).hexdigest())
    print("Defined exported symbols:",len(symbols),"of which ELF STT_FUNC:",len(funcs))
    if args.extract_elf:
        with args.extract_elf.open("xb") as out:out.write(native)
    if args.symbols:
        names=subprocess.run(["c++filt"],input="\n".join(s[0] for s in funcs),
            capture_output=True, text=True,check=True).stdout.splitlines()
        with args.symbols.open("w",encoding="utf-8",newline="") as f:
            w=csv.writer(f,delimiter="\t",lineterminator="\n")
            w.writerow(["ELF_vaddr","isa","size","symbol","demangled"])
            for s,name in sorted(zip(funcs,names),key=lambda row:row[0][1]):
                w.writerow([f"0x{s[1]&~1:08x}","Thumb" if s[1]&1 else "ARM",s[2],s[0],name])

if __name__=="__main__":main()
