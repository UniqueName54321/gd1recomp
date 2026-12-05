"""Select unchanged function bodies and literals from the ARM-matching sources."""
import argparse
from pathlib import Path

# Each selector is (source file, first line, exclusive last line).
# Anchors must each occur exactly once. Nothing from the ARM ABI class
# declarations is copied. Each fragment retains original diagnostics via #line.
BLOCKS = (
    ("logic.cpp", "int LevelTools::getAudioBPM(int track) {", None),
    ("init_audio.cpp", "#define GD10_AUDIO_FILE(name,text)", "// Track effect data come"),
    ("init_audio.cpp", "const char* LevelTools::getAudioFileName(int track) {",
     "std::string LevelTools::getAudioString(int track) {"),
    ("frames.cpp", 'extern "C" bool gd10_scene_string_equal', None),
    ("level.cpp", "static const char fieldSeparator", "static const char ringFrame"),
    ("level.cpp", "static const char ballFrameFormat", "cocos2d::CCDictionary* GameObject::stringSetupToDict"),
    ("level.cpp", "cocos2d::CCDictionary* GameObject::stringSetupToDict", "GameObject* GameObject::createObject"),
    ("level.cpp", "const char* GameObject::getBallFrame", "bool LevelSettingsObject::init"),
    ("gameplay.cpp", "bool PlayerObject::playerIsFalling() {", "void PlayerObject::gravityUp"),
    ("gameplay.cpp", "int PlayLayer::sectionForPos", "CheckpointObject* PlayLayer::getLastCheckpoint"),
    ("gameplay.cpp", "namespace cocos2d {\nfloat CCRect::CCRectGetMinX", "cocos2d::CCRect GameObject::getObjectRect(float scaleX,float scaleY) {"),
    ("gameplay.cpp", "bool cocos2d::CCRect::CCRectContainsPoint", 'extern "C" cocos2d::CCPoint gd10_collision_point_add'),
)

def unique(source, anchor):
    first = source.find(anchor)
    if first < 0 or source.find(anchor, first + 1) >= 0:
        raise SystemExit("Missing or ambiguous source anchor: " + anchor)
    if first and source[first - 1] != "\n":
        raise SystemExit("Source anchor is not at a line boundary: " + anchor)
    return first

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("src", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    out = ["// Generated from unmodified reconstructed source. See select_sources.py.\n"]
    for file, start, stop in BLOCKS:
        source = (args.src / file).read_text(encoding="utf-8")
        i = unique(source, start)
        j = unique(source, stop) if stop else len(source)
        if i >= j:
            raise SystemExit("Reversed source anchors in " + file)
        line = source.count("\n", 0, i) + 1
        out += [f'#line {line} "src/{file}"\n', source[i:j].rstrip() + "\n\n"]
    args.output.write_text("".join(out), encoding="utf-8")

if __name__ == "__main__":
    main()
