#pragma once

#include "gd_resources.hpp"

namespace gd::levels {
// Returns the exact semicolon-delimited setup string from the pinned local
// APK. The ARM library is handled only as an inert ZIP member, never loaded.
std::string stereo_madness(const gd::resources::ApkAssets& apk);
}
