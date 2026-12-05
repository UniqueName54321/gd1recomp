#include "gd_resources.hpp"

#include <algorithm>
#include <array>
#include <iostream>
#include <stdexcept>

int main(int argc, char** argv) {
    if (argc != 2) {
        std::cerr << "Usage: gd_asset_probe /path/to/Geometry-Dash-1.0.apk\n";
        return 2;
    }
    try {
        gd::resources::ApkAssets apk(argv[1]);
        std::uint64_t total = 0;
        for (const auto& asset : apk.entries()) {
            total += apk.read(asset.name).size(); // verifies each decoded member's CRC
        }
        constexpr std::array<std::uint8_t, 8> png{137, 80, 78, 71, 13, 10, 26, 10};
        const auto sheet = apk.read("GJ_GameSheet.png");
        if (sheet.size() < 24 || !std::equal(png.begin(), png.end(), sheet.begin()) ||
            std::string_view(reinterpret_cast<const char*>(sheet.data() + 12), 4) != "IHDR")
            throw std::runtime_error("Missing atlas PNG IHDR");
        auto dim = [&sheet](unsigned offset) {
            return (std::uint32_t(sheet[offset]) << 24) |
                   (std::uint32_t(sheet[offset + 1]) << 16) |
                   (std::uint32_t(sheet[offset + 2]) << 8) | sheet[offset + 3];
        };
        const auto plist = apk.read("GJ_GameSheet.plist");
        if (std::string_view(reinterpret_cast<const char*>(plist.data()), plist.size())
                .find("<plist") == std::string_view::npos)
            throw std::runtime_error("Missing atlas plist header");
        for (const auto* path : {"../classes.dex", "classes.dex", "lib/armeabi/libgame.so",
                                 "assets/GJ_GameSheet.png", "not-a-real-file.png"}) {
            if (apk.contains(path))
                throw std::runtime_error("Unexpected asset namespace member");
            bool rejected = false;
            try { apk.read(path); } catch (const std::runtime_error&) { rejected = true; }
            if (!rejected)
                throw std::runtime_error("Unexpected read outside asset namespace");
        }
        std::cout << apk.entries().size() << " assets, " << total << " decoded bytes (CRC-checked)\n"
                  << "GJ_GameSheet.png: " << dim(16) << "x" << dim(20) << " (PNG header)\n"
                  << "GJ_GameSheet.plist: " << plist.size() << " decoded bytes\n";
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
