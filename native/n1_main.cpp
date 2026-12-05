#include "gd_resources.hpp"
#include "gd10/native_gameplay.hpp"
#ifdef GD_NATIVE_GRAPHICS
#include "window_smoke.h"
#endif

#include <png.h>
#include <algorithm>
#include <charconv>
#include <cstdint>
#include <filesystem>
#include <iostream>
#include <stdexcept>
#include <string>
#include <string_view>
#include <vector>

namespace {
struct Options {
    std::filesystem::path apk;
    bool headless = false;
    unsigned frames = 0;
};

constexpr std::string_view usage =
    "Usage: gd_native_n1 --apk PATH [--headless | --frames COUNT]\n"
    "N1 diagnostics only; no game scene or playable level is started.\n"
    "Without --frames the window stays open until Escape or close.\n";

Options parse(int argc, char** argv) {
    Options opt;
    bool specified_frames = false;
    for (int i = 1; i < argc; ++i) {
        const std::string_view arg = argv[i];
        if (arg == "--apk" && opt.apk.empty() && i + 1 < argc) {
            opt.apk = argv[++i];
        } else if (arg == "--headless" && !opt.headless) {
            opt.headless = true;
        } else if (arg == "--frames" && !specified_frames && i + 1 < argc) {
            specified_frames = true;
            const std::string_view count = argv[++i];
            const auto result = std::from_chars(count.begin(), count.end(), opt.frames);
            if (result.ec != std::errc() || result.ptr != count.end() ||
                opt.frames < 1 || opt.frames > 30000) {
                throw std::runtime_error("frame count must be an integer from 1 to 30000");
            }
        } else {
            throw std::runtime_error("unexpected or incomplete option: " + std::string(arg));
        }
    }
    if (opt.apk.empty()) throw std::runtime_error("--apk is required");
    if (opt.headless && specified_frames) throw std::runtime_error("--headless and --frames are exclusive");
    return opt;
}

struct Image {
    unsigned width, height;
    std::vector<unsigned char> rgba;
};

Image decode_atlas(const std::vector<std::uint8_t>& bytes) {
    struct Png {
        png_image state{};
        ~Png() { png_image_free(&state); }
    } png;
    png.state.version = PNG_IMAGE_VERSION;
    if (!png_image_begin_read_from_memory(&png.state,bytes.data(),bytes.size())) {
        throw std::runtime_error("cannot read atlas header: " + std::string(png.state.message));
    }
    if (png.state.width == 0 || png.state.height == 0 ||
        png.state.width > 4096 || png.state.height > 4096) {
        throw std::runtime_error("atlas dimensions out of range");
    }
    png.state.format = PNG_FORMAT_RGBA;
    Image result{png.state.width,png.state.height,
                 std::vector<unsigned char>(PNG_IMAGE_SIZE(png.state))};
    if (!png_image_finish_read(&png.state,nullptr,result.rgba.data(),0,nullptr)) {
        throw std::runtime_error("cannot decode atlas: " + std::string(png.state.message));
    }
    return result;
}

void require(bool condition, const char* message) {
    if (!condition) throw std::runtime_error(message);
}

Image diagnostics(const gd::resources::ApkAssets& apk) {
    using namespace gd10::native_gameplay;
    const auto frame = frameForKey("1");
    const auto track = audioFileName(0);
    const int bpm = audioBpm(0);
    require(frame == "square_01_001.png" && keyForFrame(frame) == "1",
            "compiled matching frame lookup did not reproduce the original mapping");
    require(track == "StereoMadness.mp3" && bpm == 160,
            "compiled matching audio lookup did not reproduce the original mapping");
    const auto atlas_metadata = apk.read("GJ_GameSheet.plist");
    require(std::search(atlas_metadata.begin(),atlas_metadata.end(),frame.begin(),frame.end()) !=
            atlas_metadata.end(),"compiled frame mapping is absent from the verified atlas");
    const auto audio = apk.read(track);
    require(!audio.empty(),"the original soundtrack resource is empty");
    const auto image = decode_atlas(apk.read("GJ_GameSheet.png"));
    require(image.width == 1020 && image.height == 723,"unexpected pinned atlas dimensions");

    std::cout << "Verified resources: " << apk.entries().size()
              << " entries; decoded original atlas " << image.width << "x" << image.height << " RGBA\n"
              << "Native reconstructed lookups: object 1 = " << frame
              << "; track 0 = " << track << " at " << bpm << " BPM\n"
              << "Verified soundtrack read: " << audio.size() << " bytes (no playback)\n";
    return image;
}
}

int main(int argc,char** argv) {
    if (argc == 2 && std::string_view(argv[1]) == "--help") {
        std::cout << usage;
        return 0;
    }
    try {
        const auto opt = parse(argc,argv);
#ifndef GD_NATIVE_GRAPHICS
        require(opt.headless,"this build has no graphics support; use --headless or enable GD_NATIVE_GRAPHICS");
#endif
        const gd::resources::ApkAssets apk(opt.apk);
        const auto image = diagnostics(apk);
        if (opt.headless) {
            std::cout << "N1 headless smoke passed\n";
            return 0;
        }
#ifdef GD_NATIVE_GRAPHICS
        const gd1::graphics::RgbaImage atlas{image.width,image.height,image.rgba.data(),image.rgba.size()};
        return gd1::graphics::run_smoke(opt.frames,std::cout,std::cerr,&atlas);
#else
        return 1;
#endif
    } catch (const std::exception& e) {
        std::cerr << "gd_native_n1: " << e.what() << '\n';
        return 1;
    }
}
