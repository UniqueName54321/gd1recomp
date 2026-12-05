"""Compare the original and rebuilt HUD and pause/resume ARM entry points."""
import argparse
from pathlib import Path
from struct import pack, unpack

from check_frames import Trial, PAGE, REGS, STOP, STACK
from elf32 import Elf, apk_lib
from unicorn.arm_const import UC_ARM_REG_PC, UC_ARM_REG_LR, UC_ARM_REG_SP

UI, PLAY, PLAYER, LEVEL, APP, MANAGER, SOUND, CHECKS, MENU, PARENT, OVERLAY, POS, SONG = (
    PAGE+i*0x500 for i in range(13))
HUD = "_ZN7UILayer"
PLAY_PREFIX = "_ZN9PlayLayer"
AUDIO = "_ZN13CocosDenshion17SimpleAudioEngine"
HUD_SYMS = {HUD+s for s in ("21toggleCheckpointsMenuEb","7onPauseEv","7onCheckEv",
                             "13onDeleteCheckEv","11disableMenuEv","10enableMenuEv","14keyBackClickedEv")}
PAUSE_SYMS = {PLAY_PREFIX+s for s in ("9pauseGameEv","6resumeEv")}
IMPORTS = {
    "_ZN11AppDelegate3getEv":"app",
    "_ZN11GameManager11sharedStateEv":"manager",
    "_ZN10PauseLayer6createEv":"createPause",
    "_ZN10LevelTools16getAudioFileNameEi":"song",
    "_ZN12PlayerObject23removePendingCheckpointEv":"clearPending",
    PLAY_PREFIX+"14markCheckpointEv":"mark",
    PLAY_PREFIX+"20removeLastCheckpointEv":"pop",
    AUDIO+"12sharedEngineEv":"audio",
    AUDIO+"15pauseAllEffectsEv":"pauseFx",
    AUDIO+"20pauseBackgroundMusicEv":"pauseMusic",
    AUDIO+"16resumeAllEffectsEv":"resumeFx",
    AUDIO+"21resumeBackgroundMusicEv":"resumeMusic",
    AUDIO+"24isBackgroundMusicPlayingEv":"musicPlaying",
    AUDIO+"19playBackgroundMusicEPKcb":"playSong",
    AUDIO+"22setBackgroundMusicTimeEf":"seek",
}
SLOTS = {
    APP:{0x28:"paused",0x2c:"setPaused"},
    MANAGER:{0x138:"getPlay"},
    PLAYER:{0x48:"getPosition"},
    LEVEL:{0x160:"getTrack"},
    PLAY:{0x158:"getPlayer",0x8c:"getParent",0xd4:"onEnter",0xdc:"onExit"},
    PARENT:{0xf0:"addPause"},
    CHECKS:{0x74:"visible"},
    MENU:{0x138:"enabled"},
}


def float_bits(x):
    return unpack("<I",pack("<f",x))[0]


class HudTrial(Trial):
    def __init__(self,ref,fixtures):
        super().__init__(ref)
        self.events=[]
        self.paused=False
        self.playing=False
        for name,tag in IMPORTS.items():self.calls[self.ref[name][1]&~1]="hud:"+tag
        stub=PAGE+0x8000
        for obj,slots in SLOTS.items():
            self.w(obj,obj+0x300)
            for offset,tag in slots.items():
                self.w(obj+0x300+offset,stub|1)
                self.uc.mem_write(stub,b"\x70\x47")
                self.calls[stub]="hud:"+tag
                stub+=4
        for obj,offset,val in ((UI,0x1b4,CHECKS),(UI,0x1b8,MENU),
                               (PLAY,0x1ec,PLAYER),(PLAY,0x1f0,LEVEL)):
            self.w(obj+offset,val)
        for fixture,expected in zip(fixtures,(HUD_SYMS,PAUSE_SYMS)):
            found=set()
            for s in fixture.symbols(".symtab"):
                if s[0] in expected:
                    assert s[1]==self.ref[s[0]][1] and s[2]==self.ref[s[0]][2]
                    self.uc.mem_write(s[1]&~1,fixture.body(s))
                    found.add(s[0])
            assert found==expected,expected-found

    def call(self,uc,pc,size,ctx):
        tag=self.calls.get(pc,"")
        if not tag.startswith("hud:"):return super().call(uc,pc,size,ctx)
        tag=tag[4:]
        a,b,c,d=(uc.reg_read(r) for r in REGS)
        ret=a
        if tag in ("app","manager","createPause","audio"):
            ret={"app":APP,"manager":MANAGER,"createPause":OVERLAY,"audio":SOUND}[tag]
        elif tag in ("getPlay","getPlayer","getPosition","getTrack","getParent","paused","musicPlaying"):
            receiver,ret={"getPlay":(MANAGER,PLAY),"getPlayer":(PLAY,PLAYER),
                          "getPosition":(PLAYER,POS),"getTrack":(LEVEL,3),
                          "getParent":(PLAY,PARENT),"paused":(APP,self.paused),
                          "musicPlaying":(SOUND,self.playing)}[tag]
            assert a==receiver
        elif tag=="setPaused":
            assert a==APP and b==0
            self.paused=False
        elif tag=="song":
            assert a==3
            ret=SONG
        elif tag=="playSong":
            assert (a,b,c)==(SOUND,SONG,0)
        elif tag=="addPause":
            assert (a,b,c)==(PARENT,OVERLAY,10)
        elif tag in ("pauseFx","pauseMusic","resumeFx","resumeMusic","seek"):
            assert a==SOUND
        elif tag in ("mark","pop","onEnter","onExit"):
            assert a==PLAY
        elif tag=="clearPending":assert a==PLAYER
        elif tag=="visible":assert a==CHECKS and b in (0,1)
        elif tag=="enabled":assert a==MENU and b in (0,1)
        else:raise AssertionError(tag)
        if tag not in ("app","manager","audio","getPlay","getPlayer","getParent"):
            self.events.append((tag,b) if tag in ("visible","enabled","seek") else tag)
        uc.reg_write(REGS[0],ret)
        uc.reg_write(UC_ARM_REG_PC,uc.reg_read(UC_ARM_REG_LR))

    def invoke(self,symbol,*args):
        for reg,arg in zip(REGS,args):self.uc.reg_write(reg,arg)
        self.uc.reg_write(UC_ARM_REG_SP,STACK)
        self.uc.reg_write(UC_ARM_REG_LR,STOP|1)
        self.uc.emu_start(self.ref[symbol][1],STOP,count=15000)
        assert self.uc.reg_read(UC_ARM_REG_PC)==STOP,(symbol,hex(self.uc.reg_read(UC_ARM_REG_PC)),self.events)


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    for param in ("apk","hud","pause"):ap.add_argument(param,type=Path)
    a=ap.parse_args()
    ref=Elf(apk_lib(a.apk))
    fixtures=[Elf(f.read_bytes()) for f in (a.hud,a.pause)]
    cases=(
        ("toggle",0,0,0,False,False,False,[("visible",True),("visible",False)]),
        ("menus",0,0,0,False,False,False,[("enabled",True),("enabled",False)]),
        ("place",0,0,0,False,False,False,["mark","clearPending"]),
        ("pop",0,0,0,False,False,False,["pop"]),
        ("pause",0,0,0,False,False,False,["paused","pauseFx","pauseMusic","createPause","addPause","onExit"]),
        ("back",0,0,0,False,False,False,["paused","pauseFx","pauseMusic","createPause","addPause","onExit"]),
        ("pause",0,0,0,False,False,True,[]),
        ("pause",0,0,0,True,False,False,["paused"]),
        ("resume",0,0,30,False,False,False,["paused"]),
        ("resume",1,0,30,True,False,False,["paused","setPaused","onEnter","resumeFx","resumeMusic"]),
        ("resume",0,0,0,True,False,False,["paused","setPaused","onEnter","resumeFx","getPosition"]),
        ("resume",0,0,100,True,False,False,["paused","setPaused","onEnter","resumeFx","getPosition",
          "musicPlaying","getTrack","song","playSong","getPosition",("seek",float_bits(100/311.580108642578125)),"resumeMusic"]),
        ("resume",1,1,100,True,True,False,["paused","setPaused","onEnter","resumeFx","getPosition",
          "musicPlaying","getPosition",("seek",float_bits(100/311.580108642578125)),"resumeMusic"]),
    )
    for kind,practice,marker,x,paused,playing,complete,expected in cases:
        results=[]
        for overlays in ([],fixtures):
            t=HudTrial(ref,overlays)
            t.paused=paused
            t.playing=playing
            t.w(POS+24,float_bits(x))
            t.uc.mem_write(PLAY+0x214,bytes([marker,practice]))
            t.uc.mem_write(PLAY+0x1e0,bytes([complete]))
            actions={
                "toggle":((HUD+"21toggleCheckpointsMenuEb",UI,1),(HUD+"21toggleCheckpointsMenuEb",UI,0)),
                "menus":((HUD+"10enableMenuEv",UI),(HUD+"11disableMenuEv",UI)),
                "place":((HUD+"7onCheckEv",UI),), "pop":((HUD+"13onDeleteCheckEv",UI),),
                "pause":((HUD+"7onPauseEv",UI),), "back":((HUD+"14keyBackClickedEv",UI),),
                "resume":((PLAY_PREFIX+"6resumeEv",PLAY),),
            }
            for action in actions[kind]:t.invoke(*action)
            results.append(t.events)
        assert results[0]==results[1]==expected,(kind,results,expected)
    print(f"PASS {len(cases)} ARM practice HUD and pause/resume differential cases")


if __name__=="__main__":
    main()
