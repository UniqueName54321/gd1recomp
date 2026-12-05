#include "gd10/native_scene.hpp"

#include <stdexcept>
#include <string>

namespace scene = gd10::native_scene;

void check(bool correct, const char* description) {
    if (!correct) throw std::runtime_error(description);
}

int main() {
    const auto empty = scene::parseSetup(" ");
    check(empty.objects.empty() && empty.settings.track == 0 &&
          empty.settings.background.r == 40 && empty.settings.ground.b == 255,
          "empty setup and original defaults");
    const auto plan = scene::parseSetup(
        "kS1,1,kS2,2,kS3,3,kS4,4,kS5,5,kS6,6,kA1,7;"
        "1,9,2,100,3,3,4,false,5,yes,6,90;"
        "1,36,2,-1,3,2;"
        "1,29,2,32,3,20,7,127,8,300,9,14,10,1.5;");
    const auto bg = plan.settings.background;
    const auto ground = plan.settings.ground;
    check(bg.r == 1 && bg.g == 2 && bg.b == 3 &&
          ground.r == 4 && ground.g == 5 && ground.b == 6 && plan.settings.track == 7,
          "parsed level settings");
    check(plan.objects.size() == 3, "record count");
    const auto& pit = plan.objects[0];
    check(pit.key == 9 && pit.frame == "pit_01_001.png" && pit.objectZ == 2 &&
          pit.x == 100.0f && pit.y == 93.0f && pit.section == 1 && pit.flipY &&
          !pit.flipX && pit.objectType == 2 && !pit.invisible && pit.rotation == 90 && pit.startRotation == 90 && !pit.ringFactory,
          "pit placement and override");
    const auto& ring = plan.objects[1];
    check(ring.ringFactory && ring.frame == "ring_01_001.png" && ring.section == -1 &&
          !ring.objectZ && !ring.tint && !ring.flipX && !ring.flipY && ring.y == 92.0f,
          "ring factory descriptor");
    const auto& tint = plan.objects[2];
    check(tint.frame == "edit_eTintBGBtn_001.png" &&
          tint.tint && tint.tint->r == 127 && tint.tint->g == 44 && tint.tint->b == 14 &&
          tint.tintDuration == 1.5f && tint.invisible && tint.editorOnly && tint.shouldSpawn, "tint record");
    const auto layers = scene::parseSetup(";1,12,2,20;1,20,2,120;1,16,2,320;");
    check(layers.objects[0].objectType == 6 && layers.objects[0].objectZ == 10 &&
          layers.objects[1].blendAdditive && layers.objects[1].usePlayerColor &&
          layers.objects[1].objectZ == 0 && layers.objects[2].objectZ == -1 &&
          !layers.objects[2].editorOnly && !layers.objects[2].invisible,
          "portal, additive decorations and rod classifications");
    const auto missing = scene::parseSetup("kA1,7;1,36,1,8;");
    check(missing.settings.track == 0 && missing.objects.at(0).key == 8,
          "settings presence gate and dictionary replacement");
    for (const std::string malformed : {";1,0,2;", ";1,99999999999999999999;"}) {
        bool rejected = false;
        try { scene::parseSetup(malformed); }
        catch (const std::invalid_argument&) { rejected = true; }
        catch (const std::out_of_range&) { rejected = true; }
        check(rejected, "malformed input refused");
    }
}
