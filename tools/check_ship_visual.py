"""ARM differential tests for ship entry and flight-ground visual transitions."""
import argparse
import math
from pathlib import Path
import struct

from unicorn.arm_const import UC_ARM_REG_LR, UC_ARM_REG_PC, UC_ARM_REG_SP
from check_frames import Trial as FrameTrial, STACK, STOP, REGS
from elf32 import Elf, apk_lib

SWITCH = "_ZN9PlayLayer15switchToFlyModeEP10GameObjectb"
ANIMATE = "_ZN9PlayLayer15animateInGroundEb"
TOGGLE = "_ZN12PlayerObject13toggleFlyModeEb"
BASE = 0x2300000
LAYER, PLAYER, PORTAL = BASE, BASE+0x1000, BASE+0x2000
PORTAL_POINT, DIRECTOR, NODE_VT = BASE+0x2200, BASE+0x2300, BASE+0x3000
PLAYER_VT, PORTAL_VT, VIRTUAL = BASE+0x3400, BASE+0x3800, BASE+0x4000
ACTIONS = BASE+0x6000
PLAYER_NODES = {
    0x324: "primary icon", 0x32c: "ship icon", 0x3b4: "exhaust",
    0x3b8: "thrust", 0x3bc: "trail particle",
}
TOGGLE_STUBS = {
    "_ZN12PlayerObject12stopRotationEv": "stop rotation",
    "_ZN12PlayerObject23removePendingCheckpointEv": "drop checkpoint",
    "_ZN12PlayerObject18deactivateParticleEv": "deactivate particle",
    "_ZN12PlayerObject15runRotateActionEv": "run rotation",
    "_ZN12PlayerObject14activateStreakEv": "activate streak",
    "_ZN12PlayerObject16deactivateStreakEv": "deactivate streak",
    "_ZN12PlayerObject17spawnPortalCircleEN7cocos2d10_ccColor3BEf": "portal circle",
    "_ZN7cocos2d16CCParticleSystem11resetSystemEv": "reset particle",
    "_ZN7cocos2d16CCParticleSystem10stopSystemEv": "stop particle",
}
NODES = {
    0x160: "lower mask", 0x164: "upper mask", 0x168: "lower line",
    0x16c: "upper line", 0x174: "lower layer", 0x178: "upper layer",
}

STUBS = {
    "floorf": "floor",
    "_ZN12PlayerObject13toggleFlyModeEb": "flight",
    "_ZN9PlayLayer13toggleGlitterEb": "glitter",
    "_ZN9PlayLayer11cameraMoveYEfff": "camera move",
    "_ZN7cocos2d10CCDirector14sharedDirectorEv": "director",
    "_ZN7cocos2d10CCDirector10getWinSizeEv": "window size",
    "_ZN7cocos2d6CCSizeD1Ev": "drop window size",
    "_ZN7cocos2d7CCPointC1Eff": "new point",
    "_ZN7cocos2d7CCPointC1ERKS0_": "copy point",
    "_ZN7cocos2d7CCPointD1Ev": "drop point",
    "_ZN7cocos2d6CCNode14stopAllActionsEv": "stop",
    "_ZN7cocos2d6CCNode9runActionEPNS_8CCActionE": "run",
    "_ZN7cocos2d8CCMoveTo6createEfRKNS_7CCPointE": "new move",
    "_ZN7cocos2d11CCEaseInOut6createEPNS_16CCActionIntervalEf": "new ease",
    "_ZN7cocos2d8CCFadeIn6createEf": "new fade",
}


def f32(f):
    return struct.unpack("<f", struct.pack("<f", f))[0]


def unpack_float(bits):
    return struct.unpack("<f", struct.pack("<I", bits))[0]


class Trial(FrameTrial):
    def __init__(self, ref, fixture, *, portal_y=337.0, active=False, real_flight=False,
                 flying=False, inverted=False, resetting=False):
        super().__init__(ref)
        self.uc.mem_map(BASE, 0x10000)
        self.entry = {s: self.ref[s][1] for s in (SWITCH, ANIMATE, TOGGLE)}
        if fixture is not None:
            syms = {s[0]:s for s in fixture.symbols(".symtab")}
            for name, addr in self.entry.items():
                sym = syms[name]
                assert sym[1] == addr, f"Fixture address drift: {name}"
                self.uc.mem_write(addr & ~1, fixture.body(sym))
        self.calls = {self.ref[s][1] & ~1: name for s, name in STUBS.items()}
        if real_flight:
            del self.calls[self.ref[TOGGLE][1] & ~1]
            self.calls.update({self.ref[s][1] & ~1: name for s, name in TOGGLE_STUBS.items()})
        for i, (vtable, slot, name) in enumerate((
            (PLAYER_VT, 0x2b4, "portal point"), (PLAYER_VT, 0x2dc, "portal object"),
            (PORTAL_VT, 0x48, "portal position"), (NODE_VT, 0x4c, "set position"),
            (NODE_VT, 0x74, "visible"), (NODE_VT, 0x12c, "opacity"),
            (NODE_VT, 0x150, "scale"), (PLAYER_VT, 0x34, "rotation"),
            (PLAYER_VT, 0x44, "vertical scale"),
        )):
            address = VIRTUAL + i*4
            self.w(vtable + slot, address | 1)
            self.calls[address] = name
        self.w(LAYER+0x1ec, PLAYER)
        self.w(PLAYER, PLAYER_VT)
        self.w(PORTAL, PORTAL_VT)
        self.write_floats(LAYER+0x1ac, -6.5, 315.0)
        self.write_floats(LAYER+0x13c, -777.0, -888.0, -999.0)
        self.write_floats(LAYER+0x210, 42.25)
        self.uc.mem_write(LAYER+0x184, bytes([int(active)]))
        self.uc.mem_write(LAYER+0x1b7, b"\x00")
        self.nodes = {}
        for i, (offset, name) in enumerate(NODES.items()):
            address = BASE+0x7000+i*0x100
            self.w(address, NODE_VT)
            self.w(LAYER+offset, address)
            self.nodes[address] = name
        for i, (offset, name) in enumerate(PLAYER_NODES.items()):
            address = BASE+0x8000+i*0x100
            self.w(address,NODE_VT)
            self.w(PLAYER+offset,address)
            self.nodes[address] = name
        self.uc.mem_write(PLAYER+0x3cc,bytes((int(flying),int(inverted))))
        self.uc.mem_write(PLAYER+0x350,bytes((int(resetting),)))
        self.uc.mem_write(PLAYER+0x368,struct.pack("<d",-7.25))
        for offset in (0x352,0x355,0x35a,0x414):
            self.uc.mem_write(PLAYER+offset,b"")
        self.events = []
        self.actions = {}
        self.portal_y = portal_y
        self.portal_reads = 0

    def write_floats(self, address, *values):
        self.uc.mem_write(address, struct.pack("<"+len(values)*"f", *values))

    def floats(self, address, count):
        return struct.unpack("<"+count*"f", self.uc.mem_read(address, count*4))

    def point(self, address):
        return self.floats(address+0x18, 2)

    def action(self, name, *params):
        n = len(self.actions)+1
        pointer = ACTIONS + n*4
        key = (name, n)
        self.actions[pointer] = key
        self.events.append((name, key, *params))
        return pointer

    def call(self, uc, pc, _size, _):
        if pc == STOP:
            uc.emu_stop()
            return
        name = self.calls.get(pc)
        if name is None:
            return
        a,b,c,d = (uc.reg_read(r) for r in REGS)
        ret = 0
        if name == "floor":
            ret = int.from_bytes(struct.pack("<f", math.floor(unpack_float(a))), "little")
        elif name == "portal position":
            assert a == PORTAL
            position = (150.25, self.portal_y if self.portal_reads else 173.0)
            self.write_floats(PORTAL_POINT+0x18, *position)
            self.portal_reads += 1
            self.events.append((name, position))
            ret = PORTAL_POINT
        elif name == "portal point":
            assert a == PLAYER
            self.events.append((name, self.point(b)))
        elif name == "portal object":
            assert a == PLAYER and b == PORTAL
            self.events.append((name,))
        elif name in ("flight", "glitter"):
            assert a == (PLAYER if name == "flight" else LAYER)
            self.events.append((name,b))
        elif name == "camera move":
            assert a == LAYER
            self.events.append((name,*map(unpack_float,(b,c,d))))
        elif name == "director":
            self.events.append((name,))
            ret = DIRECTOR
        elif name == "window size":
            assert b == DIRECTOR
            self.write_floats(a+0x18, 625.0, 301.0)
            self.events.append((name,))
        elif name == "drop window size":
            self.events.append((name,self.floats(a+0x18,2)))
        elif name == "new point":
            self.w(a+0x18,b)
            self.w(a+0x1c,c)
        elif name == "copy point":
            self.uc.mem_write(a, bytes(self.uc.mem_read(b, 0x20)))
        elif name == "drop point":
            self.events.append((name,self.point(a)))
        elif name == "stop":
            self.events.append((name,self.nodes[a]))
        elif name == "set position":
            self.events.append((name,self.nodes[a],self.point(b)))
        elif name in ("rotation","vertical scale"):
            assert a == PLAYER
            self.events.append((name,unpack_float(b)))
        elif name == "scale":
            self.events.append((name,self.nodes[a],unpack_float(b)))
        elif name in ("stop rotation","drop checkpoint","activate streak",
                      "deactivate streak","deactivate particle","run rotation"):
            assert a == PLAYER
            self.events.append((name,))
        elif name in ("stop particle","reset particle"):
            self.events.append((name,self.nodes[a]))
        elif name == "portal circle":
            assert a == PLAYER
            self.events.append((name, tuple(b.to_bytes(4,"little")[:3]), unpack_float(c)))
        elif name in ("visible","opacity"):
            self.events.append((name,self.nodes[a],b))
        elif name == "run":
            self.events.append((name,self.nodes[a],self.actions[b]))
            ret = b
        elif name == "new move":
            ret = self.action(name,unpack_float(a),self.point(b))
        elif name == "new ease":
            ret = self.action(name,self.actions[a],unpack_float(b))
        elif name == "new fade":
            ret = self.action(name,unpack_float(a))
        else:
            raise AssertionError(name)
        uc.reg_write(REGS[0],ret)
        uc.reg_write(UC_ARM_REG_PC,uc.reg_read(UC_ARM_REG_LR))

    def run(self, name, immediate):
        if name == SWITCH:
            args = LAYER,PORTAL,int(immediate),0
        else:
            args = PLAYER if name == TOGGLE else LAYER,int(immediate),0,0
        for reg, value in zip(REGS,args):
            self.uc.reg_write(reg,value)
        self.uc.reg_write(UC_ARM_REG_SP,STACK)
        self.uc.reg_write(UC_ARM_REG_LR,STOP|1)
        self.uc.emu_start(self.entry[name], STOP, count=50000)
        assert self.uc.reg_read(UC_ARM_REG_PC) == STOP, "Function did not return"
        if name == TOGGLE:
            fields = [self.uc.mem_read(PLAYER+off,1)[0] for off in
                      (0x3cc,0x414,0x352,0x355,0x35a)]
            vel, = struct.unpack("<d",self.uc.mem_read(PLAYER+0x368,8))
            return self.events, fields, vel
        enabled = self.uc.mem_read(LAYER+0x184,1)[0]
        camera_control = self.uc.mem_read(LAYER+0x1b7,1)[0]
        return self.events, self.floats(LAYER+0x13c,3), enabled, camera_control, self.floats(LAYER+0x210,1)[0]


def ground_events(immediate):
    layers = ("lower layer","upper layer")
    sprites = tuple(NODES[i] for i in (0x160,0x164,0x168,0x16c))
    points = ((0.0,-6.5),(0.0,315.0))
    events = [("stop",n) for n in layers]+[("visible",n,1) for n in layers]
    if immediate:
        for n,point in zip(layers,points):
            events.extend([("set position",n,point),("drop point",point)])
        events.extend(("opacity",n,255) for n in sprites)
    else:
        for j,point in enumerate(points):
            index = j*2+1
            events.extend([
                ("new move",("new move",index),0.5,point),("drop point",point),
                ("new ease",("new ease",index+1),("new move",index),2.0)])
        events.extend([("run",layers[0],("new ease",2)),("run",layers[1],("new ease",4))])
        events.extend(("opacity",n,0) for n in sprites)
        for i,n in enumerate(sprites,5):
            events.extend([("new fade",("new fade",i),0.5),("run",n,("new fade",i))])
    return events


def check_case(reference, fixture, *, label, symbol, immediate, active=False, portal_y=337.0, bottom=None):
    pre = Trial(reference,None,portal_y=portal_y,active=active).run(symbol,immediate)
    post = Trial(reference,fixture,portal_y=portal_y,active=active).run(symbol,immediate)
    assert pre == post, (label, pre, post)
    events, band, enabled, camera_flag, camera_y = post
    assert enabled == 1
    ground = [] if active else ground_events(immediate)
    if symbol == ANIMATE:
        assert events == ground and band == (-777.0,-888.0,-999.0), (label,post)
        assert (camera_flag,camera_y) == (0,42.25), (label,post)
    else:
        assert band == (bottom+150.0,bottom,bottom+300.0), (label,post)
        expected = [
            ("portal position",(150.25,173.0)),("drop point",(150.25,173.0)),
        ]
        # ABI order: setter consumes the copied point before its destructor.
        expected.insert(1,("portal point",(150.25,173.0)))
        expected += [("portal object",),("flight",1),("glitter",1),("director",),
                     ("window size",),("portal position",(150.25,portal_y))]
        target_y = bottom+150.0-150.5
        expected.extend(ground)
        if not immediate:
            expected.append(("camera move",target_y,0.5,f32(1.4)))
        expected.append(("drop window size",(625.0,301.0)))
        assert events == expected, (label,events,expected)
        assert (camera_flag,camera_y) == ((1,target_y) if immediate else (0,42.25)), (label,post)
    print("PASS", label)


def flight_events(*, enable, inverted, resetting):
    events = [("stop rotation",),("rotation",0.0),("drop checkpoint",)]
    if enable:
        events.extend([
            ("scale","primary icon",f32(0.55)),
            ("set position","primary icon",(0.0,5.0)),("drop point",(0.0,5.0)),
            ("visible","ship icon",1),("set position","ship icon",(0.0,-5.0)),
            ("drop point",(0.0,-5.0)),("reset particle","exhaust"),
            ("reset particle","thrust"),("stop particle","thrust"),
            ("deactivate particle",),("portal circle",(255,0,255),50.0),
            ("activate streak",),("vertical scale",-1.0 if inverted else 1.0),
        ])
    else:
        events.extend([
            ("run rotation",),("scale","primary icon",1.0),
            ("set position","primary icon",(0.0,0.0)),("visible","ship icon",0),
            ("stop particle","exhaust"),("stop particle","thrust"),
            ("stop particle","trail particle"),
        ])
        if not resetting:
            events.append(("portal circle",(0,255,100),50.0))
        events.extend([("deactivate streak",),("vertical scale",1.0)])
    return events


def check_toggle(reference, fixture, *, label, enable, flying, inverted=False, resetting=False):
    kwargs = dict(real_flight=True,flying=flying,inverted=inverted,resetting=resetting)
    pre = Trial(reference,None,**kwargs).run(TOGGLE,enable)
    post = Trial(reference,fixture,**kwargs).run(TOGGLE,enable)
    assert pre == post, (label,pre,post)
    if enable == flying:
        assert post == ([],[int(flying),1,1,1,1],-7.25), (label,post)
    else:
        assert post == (flight_events(enable=enable,inverted=inverted,resetting=resetting),
                        [int(enable),0,0,0,0 if enable else 1],-3.625), (label,post)
    print("PASS", label)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("apk",type=Path)
    parser.add_argument("fixture",type=Path)
    args = parser.parse_args()
    ref = Elf(apk_lib(args.apk))
    fixture = Elf(args.fixture.read_bytes())
    cases = [
        dict(label="ground: animated move, ease and four fades",symbol=ANIMATE,immediate=False),
        dict(label="ground: immediate positioning and opacity",symbol=ANIMATE,immediate=True),
        dict(label="ground: active latch skips repeated actions",symbol=ANIMATE,immediate=False,active=True),
        dict(label="ship: animated camera and floored portal track",symbol=SWITCH,immediate=False,bottom=180.0),
        dict(label="ship: direct camera and bottom-floor clamp",symbol=SWITCH,immediate=True,portal_y=80.0,bottom=90.0),
        dict(label="ship: already active mask still retargets camera",symbol=SWITCH,immediate=True,active=True,portal_y=270.0,bottom=120.0),
        dict(label="ship: just below the next 30-unit tile",symbol=SWITCH,immediate=False,active=True,portal_y=269.75,bottom=90.0),
    ]
    for case in cases:
        check_case(ref,fixture,**case)
    toggles = [
        dict(label="player: enter ship at normal gravity",enable=True,flying=False),
        dict(label="player: enter ship with inverted scale",enable=True,flying=False,inverted=True),
        dict(label="player: leave ship and emit green ring",enable=False,flying=True,inverted=True),
        dict(label="player: reset exit suppresses portal ring",enable=False,flying=True,resetting=True),
        dict(label="player: duplicate fly request leaves state untouched",enable=True,flying=True),
        dict(label="player: duplicate cube request leaves state untouched",enable=False,flying=False),
    ]
    for case in toggles:
        check_toggle(ref,fixture,**case)
    compound = dict(real_flight=True,portal_y=337.0)
    pre = Trial(ref,None,**compound).run(SWITCH,False)
    post = Trial(ref,fixture,**compound).run(SWITCH,False)
    assert pre == post, ("ship: linked player and ground transition",pre,post)
    assert pre[0][4:4+len(flight_events(enable=True,inverted=False,resetting=False))] == flight_events(
        enable=True,inverted=False,resetting=False)
    print("PASS ship: linked player and ground transition")
    print(f"PASS {len(cases)+len(toggles)+1} ship transition differential cases (controlled Cocos/math collaborators)")


if __name__ == "__main__":
    main()
