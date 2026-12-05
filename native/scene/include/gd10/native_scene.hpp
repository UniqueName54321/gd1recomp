#ifndef GD10_NATIVE_SCENE_HPP
#define GD10_NATIVE_SCENE_HPP
#include <cstdint>
#include <optional>
#include <string>
#include <string_view>
#include <vector>

namespace gd10::native_scene {
struct Color { std::uint8_t r, g, b; };
struct LevelSettings { Color background, ground; int track; };
struct Object {
    int key;
    std::string frame;
    float x, y;
    int section, rotation, startRotation;
    bool flipX, flipY;
    bool ringFactory;
    int objectType;
    bool blendAdditive, usePlayerColor, shouldSpawn, editorOnly, invisible;
    // Only an explicit parser override, not an inferred render order.
    std::optional<int> objectZ;
    std::optional<Color> tint;
    std::optional<float> tintDuration;
};
struct ScenePlan {
    LevelSettings settings;
    std::vector<Object> objects;
};

// Source-driven placement records only. Does not create sprites or a scene graph.
ScenePlan parseSetup(std::string_view);
}
#endif
