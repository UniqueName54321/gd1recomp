#include "gd_levels.hpp"

#include <algorithm>
#include <array>
#include <stdexcept>
#include <string_view>

#include <openssl/evp.h>

namespace gd::levels {
std::string stereo_madness(const gd::resources::ApkAssets& apk) {
    constexpr std::size_t offset = 0x45bee8;
    constexpr std::size_t length = 35007;
    constexpr std::uint32_t member_size = 5551628;
    constexpr std::array<unsigned char, 32> digest = {
        0xa5, 0x76, 0x1d, 0x14, 0x12, 0x53, 0xab, 0x4b, 0x01, 0xd5, 0x69, 0xc2, 0x4e, 0xc4, 0x4c, 0x4c,
        0xa0, 0x8b, 0xc8, 0xb0, 0xef, 0xf2, 0xed, 0xcd, 0x38, 0x8d, 0xac, 0xf8, 0x85, 0x82, 0x85, 0x9b,
    };
    static_assert(offset + length < member_size);
    if (!apk.builtin_member_.compressed)
        throw std::runtime_error("Missing built-in level ZIP container");
    const auto bytes = apk.decode(apk.builtin_member_, member_size);
    const auto* data = bytes.data() + offset;
    if (data[length] != 0)
        throw std::runtime_error("Missing Stereo Madness data terminator");
    unsigned char actual[EVP_MAX_MD_SIZE]{};
    unsigned size = 0;
    if (EVP_Digest(data, length, actual, &size, EVP_sha256(), nullptr) != 1 ||
        size != digest.size() || !std::equal(digest.begin(), digest.end(), actual))
        throw std::runtime_error("Stereo Madness data fingerprint mismatch");
    return {reinterpret_cast<const char*>(data), length};
}
}
