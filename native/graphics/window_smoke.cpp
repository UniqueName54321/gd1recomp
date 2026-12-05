#include "window_smoke.h"

#include <SDL.h>
#include <SDL_opengl.h>

#include <algorithm>
#include <array>
#include <cstring>
#include <cstdlib>
#include <memory>
#include <ostream>
#include <vector>

namespace gd1::graphics {
namespace {

using Pixel = std::array<GLubyte, 3>;

const char* gl_text(GLenum key) {
    const auto* value = glGetString(key);
    return value ? reinterpret_cast<const char*>(value) : "unknown";
}

bool close_rgb(const Pixel& actual, const Pixel& expected) {
    for (std::size_t i = 0; i < actual.size(); ++i) {
        if (std::abs(int(actual[i]) - int(expected[i])) > 3)
            return false;
    }
    return true;
}

void clear_rgb(const Pixel& rgb) {
    glClearColor(rgb[0] / 255.f, rgb[1] / 255.f, rgb[2] / 255.f, 1.f);
    glClear(GL_COLOR_BUFFER_BIT);
}

Pixel read_rgb(GLint x, GLint y) {
    Pixel pixel{};
    glPixelStorei(GL_PACK_ALIGNMENT, 1);
    glReadPixels(x, y, 1, 1, GL_RGB, GL_UNSIGNED_BYTE, pixel.data());
    return pixel;
}

struct Texture {
    GLuint name{};
    ~Texture() { if (name) glDeleteTextures(1, &name); }
};

struct Rect { int left, bottom, width, height; };

Rect fit(int width, int height, const RgbaImage& image) {
    const double scale = std::min((width * 0.75) / image.width,
                                  (height * 0.75) / image.height);
    const int w = std::max(1, int(image.width * scale));
    const int h = std::max(1, int(image.height * scale));
    return {(width - w) / 2, (height - h) / 2, w, h};
}

bool upload(Texture& texture, const RgbaImage& image, std::ostream& err) {
    // Smoke is not a general texture loader. Bound capacity before allocating
    // the independent readback, even when given parameters by another caller.
    constexpr std::size_t max_bytes = 64 * 1024 * 1024;
    GLint max_texture_size = 0;
    glGetIntegerv(GL_MAX_TEXTURE_SIZE, &max_texture_size);
    if (!image.data || !image.width || !image.height ||
        max_texture_size <= 0 || image.width > unsigned(max_texture_size) ||
        image.height > unsigned(max_texture_size) ||
        image.width > max_bytes / 4 / image.height ||
        image.size != std::size_t(image.width) * image.height * 4) {
        err << "Invalid or oversized RGBA8 smoke-test image.\n";
        return false;
    }

    glGenTextures(1, &texture.name);
    glBindTexture(GL_TEXTURE_2D, texture.name);
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_NEAREST);
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_NEAREST);
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_CLAMP_TO_EDGE);
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE);
    glPixelStorei(GL_UNPACK_ALIGNMENT, 1);
    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA8, image.width, image.height, 0,
                 GL_RGBA, GL_UNSIGNED_BYTE, image.data);

    std::vector<unsigned char> readback(image.size);
    glPixelStorei(GL_PACK_ALIGNMENT, 1);
    glGetTexImage(GL_TEXTURE_2D, 0, GL_RGBA, GL_UNSIGNED_BYTE, readback.data());
    if (glGetError() != GL_NO_ERROR || !texture.name ||
        std::memcmp(readback.data(), image.data, image.size) != 0) {
        err << "OpenGL RGBA8 upload/readback did not reproduce the input image.\n";
        return false;
    }
    return true;
}

void draw_image(GLuint texture, const Rect& rect) {
    const int right = rect.left + rect.width;
    const int top = rect.bottom + rect.height;
    glBindTexture(GL_TEXTURE_2D, texture);
    glEnable(GL_TEXTURE_2D);
    glTexEnvi(GL_TEXTURE_ENV, GL_TEXTURE_ENV_MODE, GL_REPLACE);
    glEnable(GL_BLEND);
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA);
    glBegin(GL_TRIANGLE_STRIP);
    glTexCoord2f(0.f, 1.f); glVertex2i(rect.left, rect.bottom);
    glTexCoord2f(1.f, 1.f); glVertex2i(right, rect.bottom);
    glTexCoord2f(0.f, 0.f); glVertex2i(rect.left, top);
    glTexCoord2f(1.f, 0.f); glVertex2i(right, top);
    glEnd();
    glDisable(GL_BLEND);
    glDisable(GL_TEXTURE_2D);
}

bool check_image_pixel(const RgbaImage& image, const Rect& rect, const Pixel& background,
                       int x, int y) {
    const Pixel actual = read_rgb(rect.left + x, rect.bottom + y);
    const double tx = (x + 0.5) * image.width / rect.width;
    const double ty = (rect.height - y - 0.5) * image.height / rect.height;
    // At exact boundaries, floating-point interpolation can pick either
    // adjacent texel. Allow that only when within a small sub-texel tolerance.
    for (int yy : {int(ty - 0.001), int(ty + 0.001)}) {
        for (int xx : {int(tx - 0.001), int(tx + 0.001)}) {
            const auto py = std::clamp(yy, 0, int(image.height) - 1);
            const auto px = std::clamp(xx, 0, int(image.width) - 1);
            const auto* rgba = image.data + (std::size_t(py) * image.width + px) * 4;
            Pixel expected{};
            for (std::size_t i = 0; i < expected.size(); ++i)
                expected[i] = (rgba[i] * rgba[3] + background[i] * (255 - rgba[3]) + 127) / 255;
            if (close_rgb(actual, expected))
                return true;
        }
    }
    return false;
}

} // namespace

int run_smoke(unsigned frames, std::ostream& out, std::ostream& err,
              const RgbaImage* image) {
    if (SDL_InitSubSystem(SDL_INIT_VIDEO) != 0) {
        err << "SDL video initialization failed: " << SDL_GetError() << '\n';
        return 1;
    }
    struct Video {
        ~Video() { SDL_QuitSubSystem(SDL_INIT_VIDEO); }
    } video;
    if (SDL_GL_SetAttribute(SDL_GL_CONTEXT_MAJOR_VERSION, 2) != 0 ||
        SDL_GL_SetAttribute(SDL_GL_CONTEXT_MINOR_VERSION, 1) != 0 ||
        SDL_GL_SetAttribute(SDL_GL_CONTEXT_PROFILE_MASK, 0) != 0 ||
        SDL_GL_SetAttribute(SDL_GL_DOUBLEBUFFER, 1) != 0 ||
        SDL_GL_SetAttribute(SDL_GL_RED_SIZE, 8) != 0 ||
        SDL_GL_SetAttribute(SDL_GL_GREEN_SIZE, 8) != 0 ||
        SDL_GL_SetAttribute(SDL_GL_BLUE_SIZE, 8) != 0) {
        err << "SDL OpenGL attributes failed: " << SDL_GetError() << '\n';
        return 1;
    }

    std::unique_ptr<SDL_Window, decltype(&SDL_DestroyWindow)> window(
        SDL_CreateWindow("gd1recomp native graphics smoke",
                         SDL_WINDOWPOS_CENTERED, SDL_WINDOWPOS_CENTERED,
                         640, 360, SDL_WINDOW_OPENGL | SDL_WINDOW_ALLOW_HIGHDPI),
        SDL_DestroyWindow);
    if (!window) {
        err << "SDL window creation failed: " << SDL_GetError() << '\n';
        return 1;
    }

    std::unique_ptr<void, decltype(&SDL_GL_DeleteContext)> context(
        SDL_GL_CreateContext(window.get()), SDL_GL_DeleteContext);
    if (!context) {
        err << "OpenGL context creation failed: " << SDL_GetError() << '\n';
        return 1;
    }

    int width = 0, height = 0;
    SDL_GL_GetDrawableSize(window.get(), &width, &height);
    if (width < 8 || height < 8) {
        err << "OpenGL drawable too small: " << width << 'x' << height << '\n';
        return 1;
    }

    const char* driver = SDL_GetCurrentVideoDriver();
    out << "SDL video driver: " << (driver ? driver : "unknown") << '\n'
        << "OpenGL renderer: " << gl_text(GL_RENDERER) << '\n'
        << "OpenGL version: " << gl_text(GL_VERSION) << '\n';

    const Pixel background{38, 22, 70};
    const Pixel accent[2]{{167, 118, 241}, {100, 203, 222}};
    Texture texture;
    Rect image_rect{};
    if (image) {
        if (!upload(texture, *image, err))
            return 1;
        image_rect = fit(width, height, *image);
        out << "Verified exact RGBA8 texture upload: " << image->width << 'x' << image->height << '\n';
        glMatrixMode(GL_PROJECTION);
        glLoadIdentity();
        glOrtho(0, width, 0, height, -1, 1);
        glMatrixMode(GL_MODELVIEW);
        glLoadIdentity();
    }
    glViewport(0, 0, width, height);
    glDisable(GL_DITHER);
    for (unsigned i = 0; frames == 0 || i < frames; ++i) {
        SDL_Event event;
        while (SDL_PollEvent(&event)) {
            if (event.type == SDL_QUIT ||
                (event.type == SDL_KEYDOWN && event.key.keysym.sym == SDLK_ESCAPE)) {
                if (frames == 0 && i != 0) {
                    out << "Interactive OpenGL smoke closed normally.\n";
                    return 0;
                }
                err << "Graphics smoke closed before a complete run.\n";
                return 1;
            }
        }
        glDisable(GL_SCISSOR_TEST);
        clear_rgb(background);
        bool inside = false;
        if (image) {
            draw_image(texture.name, image_rect);
            inside = true;
            for (int y : {image_rect.height / 6, image_rect.height / 2, image_rect.height * 5 / 6})
                for (int x : {image_rect.width / 6, image_rect.width / 2, image_rect.width * 5 / 6})
                    inside = check_image_pixel(*image, image_rect, background, x, y) && inside;
        } else {
            glEnable(GL_SCISSOR_TEST);
            glScissor(width / 4, height / 4, width / 2, height / 2);
            clear_rgb(accent[i % 2]);
            glDisable(GL_SCISSOR_TEST);
            inside = close_rgb(read_rgb(width / 2, height / 2), accent[i % 2]);
        }

        const Pixel corner = read_rgb(0, 0);
        if (glGetError() != GL_NO_ERROR || !inside || !close_rgb(corner, background)) {
            err << "OpenGL pixel readback failed on frame " << i + 1 << ".\n";
            return 1;
        }
        SDL_GL_SwapWindow(window.get());
        if (frames == 0)
            SDL_Delay(16);
    }
    out << "Verified " << frames << " OpenGL frame(s) with pixel readback.\n";
    return 0;
}

} // namespace gd1::graphics
