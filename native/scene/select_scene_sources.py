"""Select original reconstructed setup functions; do not import the ARM layouts."""
import argparse
import importlib.util
from pathlib import Path

SELECTOR = Path(__file__).resolve().parents[1] / "gameplay" / "select_sources.py"
SPEC = importlib.util.spec_from_file_location("select_gameplay_sources", SELECTOR)
SELECT = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(SELECT)

BLOCKS = (
    ("frames.cpp", 'extern "C" bool gd10_object_string_equal', "static const char decimalFormat"),
    ("frames.cpp", "const char* GameObject::keyToFrame", "const char* GameObject::frameToKey"),
    ("frames.cpp", "static const char sceneEmpty", None),
    ("level.cpp", "static const char fieldSeparator", "const char* GameObject::getBallFrame"),
    ("level.cpp", "bool LevelSettingsObject::init() {", "GameObject* GameObject::create(const char* frame) {"),
    ("level.cpp", "GameObject* GameObject::create(const char* frame) {", "PlayLayer* PlayLayer::create"),
    ("level.cpp", "static const char ks1", None),
    ("gameplay.cpp", "int PlayLayer::sectionForPos", "CheckpointObject* PlayLayer::getLastCheckpoint"),
    ("object_init.cpp", "GameObject::GameObject() {}", "bool GameObject::init"),
    ("object_setup.cpp", "static const char bumpEffect", "static const char decorativeSpikes"),
)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("src", type=Path)
    p.add_argument("out", type=Path)
    args = p.parse_args()
    out = ["// Unchanged reconstructed source fragments; see select_scene_sources.py.\n"]
    for filename, start, stop in BLOCKS:
        source = (args.src / filename).read_text(encoding="utf-8")
        i = SELECT.unique(source, start)
        j = SELECT.unique(source, stop) if stop else len(source)
        if not i < j:
            raise SystemExit(f"Reversed source anchors: {filename}")
        if filename == "object_setup.cpp":
            out.append("#define std legacy_std\n")
        out += [f'#line {source.count(chr(10), 0, i) + 1} "src/{filename}"\n', source[i:j]]
        if filename == "object_setup.cpp":
            out.append("#undef std\n")
    args.out.write_text("".join(out), encoding="utf-8")

if __name__ == "__main__":
    main()
