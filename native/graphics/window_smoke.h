#pragma once
#include <cstddef>
#include <iosfwd>

namespace gd1::graphics {
// Caller-owned, tightly packed straight-alpha RGBA8 rows, top to bottom.
struct RgbaImage {
    unsigned width;
    unsigned height;
    const unsigned char* data;
    std::size_t size;
};
// Render and check a procedural pattern or supplied image in a native window.
// Nonzero frames makes a bounded run; zero runs until Escape or window close.
// This exercises SDL2/OpenGL infrastructure, not Cocos or game rendering.
int run_smoke(unsigned frames, std::ostream& out, std::ostream& err,
              const RgbaImage* image = nullptr);
}
