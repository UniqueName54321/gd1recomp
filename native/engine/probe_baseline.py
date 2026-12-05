"""Verify the Cocos version reported by the pinned APK against an upstream checkout."""

import argparse
from pathlib import Path
import re
import struct
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from elf32 import Elf, apk_lib

REVISION = "bf92165f2060afc184de2ac8651ea438a04eb030"
TAG = "cocos2d-2.0-rc2-x-2.0.1"
VERSION_SYMBOL = "_ZN7cocos2d14cocos2dVersionEv"


def apk_version(apk):
    elf = Elf(apk_lib(apk))
    entry, = (s for s in elf.symbols(".dynsym") if s[0] == VERSION_SYMBOL)
    addr = entry[1] & ~1
    if not entry[1] & 1:
        raise ValueError("Expected a Thumb version accessor")
    load, add, move, ret, delta = struct.unpack("<HHHHi", elf.body(entry))
    # Verify the accessor's PC-relative load/add/return form and calculate
    # its target at the original VMA. Do not search arbitrary APK strings.
    if load & 0xff00 != 0x4b00 or (add, move, ret) != (0x447b, 0x1c18, 0x4770):
        raise ValueError("Unexpected version accessor instruction layout")
    if ((addr + 4) & ~3) + 4 * (load & 0xff) != addr + 8:
        raise ValueError("Unexpected version accessor literal placement")
    string_addr = addr + 6 + delta
    i = elf.names.index(".rodata")
    remaining = elf.sections[i][3] + elf.sections[i][5] - string_addr
    if remaining <= 0:
        raise ValueError("Version accessor does not point to .rodata")
    span = elf.span(string_addr, min(remaining, 128), i)
    head, sep, _ = span.partition(b"\0")
    if not sep:
        raise ValueError("Unterminated engine version string")
    return head.decode("ascii")


def upstream_version(tree):
    revision = subprocess.check_output(
        ["git", "-C", str(tree), "rev-parse", "HEAD"], text=True).strip()
    if revision != REVISION:
        raise ValueError(f"Expected upstream commit {REVISION}, got {revision}")
    # Read the pinned Git object, not a possibly locally modified version file.
    source = subprocess.check_output(
        ["git", "-C", str(tree), "show", "HEAD:cocos2dx/cocos2d.cpp"], text=True)
    return re.search(r'cocos2dVersion\(\)\s*\{\s*return "([^"]+)";', source)[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("apk", type=Path)
    parser.add_argument("checkout", type=Path)
    args = parser.parse_args()
    apk = apk_version(args.apk)
    upstream = upstream_version(args.checkout)
    print(f"APK engine version: {apk}")
    print(f"Upstream {TAG} ({REVISION}): {upstream}")
    if apk != upstream or upstream != TAG:
        parser.exit(1, "Upstream and APK engine versions differ.\n")
    print("Version baseline matches. This does not establish source or ABI identity.")


if __name__ == "__main__":
    main()
