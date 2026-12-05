#pragma once
#include <string>

namespace gd1::cocos_linux {
// Own one Cocos director window on the main thread. This is the Linux
// adapter for the pinned 2.0.4 comparison engine, not Android compatibility.
bool open(unsigned width, unsigned height, std::string& error);
bool pump_events();
void tick();
void read_pixel(int x, int y, unsigned char rgba[4]);
void present();
void close();
}
