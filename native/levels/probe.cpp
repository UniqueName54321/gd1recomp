#include "gd_levels.hpp"

#include <algorithm>
#include <cstddef>
#include <iostream>
#include <stdexcept>
#include <string_view>

int main(int argc, char** argv) {
    if (argc != 2) {
        std::cerr << "Usage: gd_level_probe /path/to/Geometry-Dash-1.0.apk\n";
        return 2;
    }
    try {
        const gd::resources::ApkAssets apk(argv[1]);
        const auto setup = gd::levels::stereo_madness(apk);
        const auto settings_end = setup.find(';');
        if (settings_end == std::string::npos || setup.back() != ';')
            throw std::runtime_error("Invalid level record structure");

        const auto settings = std::string_view(setup).substr(0, settings_end);
        if (settings.substr(settings.rfind(',') + 1) != "0")
            throw std::runtime_error("Unexpected built-in level audio setting");
        const auto objects = std::count(setup.begin() + settings_end + 1, setup.end(), ';');
        std::cout << "Stereo Madness: " << setup.size() << " setup bytes, "
                  << objects << " object records, 1 settings record\n";
        return 0;
    } catch (const std::exception& e) {
        std::cerr << e.what() << '\n';
        return 1;
    }
}
