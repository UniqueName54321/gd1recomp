"""Select the original PlayerObject sprite-layering slice, not its initializer ABI."""
from pathlib import Path
import sys


def select(text, start, stop):
    if text.count(start) != 1 or text.count(stop) != 1:
        raise SystemExit("PlayerObject source anchors changed; review the native adapter")
    lo = text.index(start)
    hi = text.index(stop)
    if hi <= lo:
        raise SystemExit("PlayerObject source anchors are out of order")
    line = text.count("\n", 0, lo) + 1
    return f'#line {line} "src/player_init.cpp"\n' + text[lo:hi]


source = Path(sys.argv[1]).read_text(encoding="utf-8")
out = Path(sys.argv[2])
out.write_text(
    select(source, "static const char primaryFormat", "static const char dragEffect")
    + "\nnamespace {\nvoid makeIconLayers(int frame, cocos2d::CCNode* parent) {\n"
    + "    using namespace cocos2d;\n"
    + "    CCSprite *primaryIcon=nullptr, *secondaryIcon=nullptr, *shipIcon=nullptr;\n"
    + "    const CCPoint gd10_player_point_zero(0,0);\n"
    + "    auto addChild=[parent](CCSprite* child,int z) { parent->addChild(child,z); };\n"
    + select(source, "    frame=frame>0", "    if (!GameObject::init(primary))")
    + select(source, "    primaryIcon=CCSprite::createWithSpriteFrameName(primary);", "    yVelocity=0.0;")
    + "}\n}\n",
    encoding="utf-8",
)
