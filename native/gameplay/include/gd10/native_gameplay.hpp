#ifndef GD10_NATIVE_GAMEPLAY_HPP
#define GD10_NATIVE_GAMEPLAY_HPP

#include <map>
#include <string>
#include <string_view>
#include <vector>

namespace gd10::native_gameplay {
struct Point { float x, y; };
struct Rect { Point origin; float width, height; };

int audioBpm(int track);
std::string audioFileName(int track);
std::string frameForKey(std::string_view key);
std::string keyForFrame(std::string_view frame);
std::string ballFrame(int index);
std::vector<std::string> splitSceneRecords(std::string_view setup);
std::map<std::string, std::string> parseObjectFields(std::string_view setup);
int sectionForX(float x);
bool isFalling(bool gravityFlipped, double yVelocity, double gravity);
bool rectContains(Rect rect, Point point);
bool rectIntersects(Rect left, Rect right);
}
#endif
