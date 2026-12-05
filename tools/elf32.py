"""Little-endian ELF32 section/symbol parsing for the pinned reference and ARM object."""
import hashlib
import struct
import zipfile
from pathlib import Path

APK_SHA = "3d9ed380bdb4750213d87a397288849b9cd8e57b9eb73a86698940a7d3ac9d99"

def apk_lib(path, verify=True):
    if verify and hashlib.sha256(Path(path).read_bytes()).hexdigest() != APK_SHA:
        raise ValueError("This is not the pinned Geometry Dash 1.0 APK")
    with zipfile.ZipFile(path) as z:
        return z.read("lib/armeabi/libgame.so")

class Elf:
    def __init__(self, data):
        self.data = data
        if data[:7] != b"\x7fELF\x01\x01\x01":
            raise ValueError("Expected little-endian ELF32")
        self.kind, machine = struct.unpack_from("<HH", data, 16)
        if machine != 40:
            raise ValueError("Expected EM_ARM")
        shoff = struct.unpack_from("<I", data, 32)[0]
        entsize, count, snames = struct.unpack_from("<HHH", data, 46)
        assert entsize == 40
        self.sections = [struct.unpack_from("<10I", data, shoff+i*entsize) for i in range(count)]
        self.names = [self.string(snames, h[0]) for h in self.sections]

    def string(self, index, off):
        s = self.sections[index]
        p = s[4]+off
        return self.data[p:self.data.index(b"\0", p, s[4]+s[5])].decode("ascii", errors="replace")

    def symbols(self, name, undefined=False):
        s = self.sections[self.names.index(name)]
        for p in range(s[4], s[4]+s[5], s[9]):
            n, val, size, info, other, sec = struct.unpack_from("<IIIBBH", self.data,p)
            if (sec or undefined) and sec < len(self.sections):
                yield self.string(s[6],n), val, size, info&15, sec

    def span(self, va, size, sec):
        h = self.sections[sec]
        o = va-h[3]+h[4]
        assert h[4] <= o <= o+size <= h[4]+h[5]
        return self.data[o:o+size]

    def body(self, sym):
        _, val, size, _, sec = sym
        return self.span(val&~1,size,sec)
