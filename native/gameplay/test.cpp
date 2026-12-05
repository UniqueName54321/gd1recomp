#include "gd10/native_gameplay.hpp"

#include <limits>
#include <stdexcept>
#include <string>
#include <vector>

namespace gp = gd10::native_gameplay;

void check(bool correct, const char* label) {
    if (!correct) throw std::runtime_error(label);
}

template<class Error, class F>
void checkThrows(F run, const char* label) {
    try { run(); }
    catch (const Error&) { return; }
    throw std::runtime_error(label);
}

int main() {
    check(gp::audioBpm(0) == 160 && gp::audioBpm(6) == 178, "known BPM");
    check(gp::audioBpm(-1) == 130 && gp::audioBpm(7) == 130, "BPM fallback");
    check(gp::audioFileName(0) == "StereoMadness.mp3" &&
          gp::audioFileName(-1) == "BackOnTrack.mp3" &&
          gp::audioFileName(9) == "xStep.mp3", "music filenames");
    check(gp::frameForKey("36") == "ring_01_001.png" &&
          gp::frameForKey("  +8rest") == "spike_01_001.png", "frame lookup");
    check(gp::frameForKey("9999999999999999999999") == "9999999999999999999999", "key overflow");
    check(gp::frameForKey("999") == "999" && gp::frameForKey("not a key") == "not a key", "frame passthrough");
    check(gp::keyForFrame("portal_02_front_001.png") == "11" &&
          gp::keyForFrame("not a frame") == "not a frame", "reverse frame lookup");
    check(gp::ballFrame(-1) == "rod_ball_00_001.png" &&
          gp::ballFrame(2) == "rod_ball_02_001.png" &&
          gp::ballFrame(4) == "rod_ball_03_001.png", "ball frame clamp");
    check(gp::splitSceneRecords("head;1,8;;1,2;") ==
          std::vector<std::string>({"head", "1,8", "", "1,2"}), "scene splitter");
    check(gp::splitSceneRecords("").empty(), "empty scene");
    check(gp::parseObjectFields("1,36,2,150,1,8,").at("1") == "8" &&
          gp::parseObjectFields("1,36,2,150,1,8,").at("2") == "150", "object fields");
    check(gp::parseObjectFields("").empty(), "empty setup");
    checkThrows<std::invalid_argument>([] { gp::parseObjectFields("1,36,2,"); }, "unpaired key");
    checkThrows<std::invalid_argument>([] { gp::splitSceneRecords(std::string("a\0b",3)); }, "embedded nul");
    check(gp::sectionForX(-0.01f) == -1 && gp::sectionForX(0) == 0 &&
          gp::sectionForX(99.99f) == 0 && gp::sectionForX(100) == 1, "scene section boundaries");
    checkThrows<std::out_of_range>([] { gp::sectionForX(std::numeric_limits<float>::infinity()); }, "section infinity");
    checkThrows<std::out_of_range>([] { gp::sectionForX(std::numeric_limits<float>::quiet_NaN()); }, "section NaN");
    checkThrows<std::out_of_range>([] { gp::sectionForX(std::numeric_limits<float>::max()); }, "section overflow");
    check(gp::isFalling(false, -1, 0.2f) && !gp::isFalling(true, -1, 0.2f) &&
          gp::isFalling(true, 1, 0.2f) && !gp::isFalling(false, 1, 0.2f), "falling with gravity polarity");
    check(!gp::isFalling(true, 0.5f, 0.25f) && !gp::isFalling(false, 0.5f, 0.25f), "falling equality");
    check(gp::isFalling(false, 0.5 - 1e-12, 0.25) &&
          gp::isFalling(true, 0.5 + 1e-12, 0.25), "falling keeps original double precision");
    const gp::Rect box{{1,2}, 4,5};
    check(gp::rectContains(box, {5,7}) && !gp::rectContains(box, {5,7.01f}), "contains inclusive edges");
    check(gp::rectIntersects(box, {{5,7}, 2,2}) &&
          !gp::rectIntersects(box, {{5,7.01f}, 2,2}), "overlap inclusive edges");
}
