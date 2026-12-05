#!/usr/bin/env python3
"""Check selected init trace anchors against the hash-pinned APK (no disassembler needed)."""
import argparse
import struct
from elf32 import Elf, apk_lib


def read(elf, address, fmt):
    size = struct.calcsize(fmt)
    for i, header in enumerate(elf.sections):
        if header[1] != 8 and header[3] and header[3] <= address <= header[3] + header[5] - size:
            return struct.unpack(fmt, elf.span(address, size, i))
    raise AssertionError(f"unmapped address {address:#x}")


def thumb_bl(elf, address):
    upper, lower = read(elf, address, "<HH")
    if upper & 0xF800 != 0xF000 or lower & 0xF800 != 0xF800:
        raise AssertionError(f"expected Thumb BL at {address:#x}")
    imm = ((upper & 0x7FF) << 12) | ((lower & 0x7FF) << 1)
    if imm & (1 << 22):
        imm -= 1 << 23
    return address + 4 + imm


def expect(actual, expected, label):
    if actual != expected:
        raise AssertionError(f"{label}: expected {expected!r}, found {actual!r}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("apk")
    elf = Elf(apk_lib(parser.parse_args().apk))
    symbols = {name: (va, size) for name, va, size, _, _ in elf.symbols(".dynsym")}
    expect(symbols["_ZN9PlayLayer4initEP11GJGameLevel"], (0x193C59, 6660), "init range")
    branches = {
        0x193C6E: "_ZN7cocos2d7CCLayer4initEv",
        0x193C84: 0x195638,  # Shared return tail, not a helper.
        0x193D50: "_ZN7cocos2d8CCObject6retainEv",
        0x193F7C: 0x19286C,
        0x194F1E: "_ZN7cocos2d8CCObject6retainEv",
        0x194F4A: "_ZN9PlayLayer22createObjectsFromSetupESs",
        0x194F7A: "_ZN7cocos2d8CCObject6retainEv",
        0x195040: "_ZN13CocosDenshion17SimpleAudioEngine19stopBackgroundMusicEb",
        0x195074: "_ZN13CocosDenshion17SimpleAudioEngine22preloadBackgroundMusicEPKc",
        0x195392: "_ZN7cocos2d11CCDelayTime6createEf",
        0x19561A: "_ZN11GameManager10resetMusicEv",
        0x195696: "_ZN9PlayLayer10resetLevelEv",
    }
    for address, target in branches.items():
        expected = target if isinstance(target, int) else symbols[target][0] & ~1
        expect(thumb_bl(elf, address), expected, f"branch at {address:#x}")
    got = 0x193C68 + read(elf, 0x193C8C, "<I")[0]
    callback_off, = read(elf, 0x1954D4, "<I")
    expect(read(elf, got + callback_off, "<I")[0],
           symbols["_ZN9PlayLayer9startGameEv"][0], "deferred callback")
    audio_vtable = symbols["_ZTV17AudioEffectsLayer"][0] + 8
    expect(read(elf, audio_vtable + 0x18C, "<I")[0],
           symbols["_ZN17AudioEffectsLayer13setRainActiveEb"][0], "rain setter")
    expect(read(elf, 0x1940A0, "<ff"), (0.0, 105.0), "default start coordinates")
    expect(read(elf, 0x1940B8, "<f"), (2147483648.0,), "random divisor")
    print(f"Verified init extent, {len(branches)} branch anchors, GOT callback, rain setter, and literals.")


if __name__ == "__main__":
    main()
