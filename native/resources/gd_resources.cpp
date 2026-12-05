#include "gd_resources.hpp"

#include <algorithm>
#include <fstream>
#include <stdexcept>

#include <openssl/evp.h>
#include <zlib.h>

namespace gd::resources {
namespace {
using Bytes = std::vector<std::uint8_t>;
constexpr std::size_t max_apk = 64 * 1024 * 1024;
constexpr std::uint32_t max_asset = 16 * 1024 * 1024;
constexpr std::uint64_t max_assets_total = 64 * 1024 * 1024;
constexpr char fingerprint[] =
    "3d9ed380bdb4750213d87a397288849b9cd8e57b9eb73a86698940a7d3ac9d99";

void require(bool ok, const char* error) {
    if (!ok)
        throw std::runtime_error(error);
}

void span(std::size_t at, std::size_t n, std::size_t limit) {
    require(at <= limit && n <= limit - at, "Invalid APK ZIP bounds");
}

std::uint16_t u16(const Bytes& b, std::size_t i) {
    span(i, 2, b.size());
    return b[i] | (std::uint16_t(b[i + 1]) << 8);
}

std::uint32_t u32(const Bytes& b, std::size_t i) {
    return u16(b, i) | (std::uint32_t(u16(b, i + 2)) << 16);
}

bool asset_name(std::string_view name) {
    if (name.empty() || name == "." || name == "..")
        return false;
    if (!std::all_of(name.begin(), name.end(), [](char c) {
        return (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') ||
               (c >= '0' && c <= '9') || c == '-' || c == '_' || c == '.';
    }))
        return false;
    const auto dot = name.rfind('.');
    if (dot == std::string_view::npos || dot == 0)
        return false;
    const auto extension = name.substr(dot);
    return extension == ".png" || extension == ".plist" || extension == ".fnt" ||
           extension == ".mp3" || extension == ".ogg";
}

std::size_t footer(const Bytes& b) {
    require(b.size() >= 22, "APK ZIP footer missing");
    const auto last = b.size() - 22;
    for (std::size_t i = last;; --i) {
        if (u32(b, i) == 0x06054b50 && u16(b, i + 20) == last - i)
            return i;
        if (i == 0 || last - i == 65535)
            throw std::runtime_error("APK ZIP footer missing");
    }
}

std::string sha256(const Bytes& bytes) {
    unsigned char hash[EVP_MAX_MD_SIZE]{};
    unsigned len = 0;
    require(EVP_Digest(bytes.data(), bytes.size(), hash, &len, EVP_sha256(), nullptr) == 1
            && len == 32, "Could not compute APK SHA-256");
    constexpr char hex[] = "0123456789abcdef";
    std::string result;
    for (unsigned i = 0; i < len; ++i) {
        result += hex[hash[i] >> 4];
        result += hex[hash[i] & 15];
    }
    return result;
}
}

ApkAssets::ApkAssets(const std::filesystem::path& file) {
    std::ifstream input(file, std::ios::binary | std::ios::ate);
    require(bool(input), "Could not open local reference APK");
    const auto n = static_cast<std::streamoff>(input.tellg());
    require(n > 0 && n <= static_cast<std::streamoff>(max_apk), "Invalid reference APK size");
    apk_.resize(static_cast<std::size_t>(n));
    input.seekg(0);
    require(bool(input.read(reinterpret_cast<char*>(apk_.data()), n)),
            "Could not read local reference APK");
    require(input.peek() == std::char_traits<char>::eof(), "Reference APK changed while reading");
    require(sha256(apk_) == fingerprint, "Local APK does not match the Geometry Dash 1.0 SHA-256");

    const std::size_t end = footer(apk_);
    const auto count = u16(apk_, end + 10);
    require(u16(apk_, end + 4) == 0 && u16(apk_, end + 6) == 0 &&
            u16(apk_, end + 8) == count && count <= 4096,
            "Unsupported ZIP layout");
    const std::size_t central = u32(apk_, end + 16);
    const std::size_t central_size = u32(apk_, end + 12);
    span(central, central_size, end);
    require(central + central_size == end, "Unexpected ZIP directory size");

    std::size_t pos = central;
    std::uint64_t total = 0;
    for (std::uint16_t i = 0; i < count; ++i) {
        span(pos, 46, end);
        require(u32(apk_, pos) == 0x02014b50, "Invalid ZIP directory entry");
        const auto name_len = u16(apk_, pos + 28);
        const auto extra = u16(apk_, pos + 30);
        const auto comment = u16(apk_, pos + 32);
        const auto header = pos;
        span(pos + 46, std::size_t(name_len) + extra + comment, end);
        pos += 46 + name_len + extra + comment;

        std::string_view name(reinterpret_cast<const char*>(apk_.data() + header + 46), name_len);
        const bool builtin_member = name == "lib/armeabi/libgame.so";
        const bool asset = name.substr(0, 7) == "assets/" && name != "assets/";
        if (!builtin_member && !asset)
            continue;
        const auto relative_name = asset ? name.substr(7) : std::string_view{};
        if (asset)
            require(asset_name(relative_name) && !contains(relative_name),
                    "Unsupported or duplicate asset entry");

        const auto flags = u16(apk_, header + 8);
        const auto method = u16(apk_, header + 10);
        const auto crc = u32(apk_, header + 16);
        const auto compressed = u32(apk_, header + 20);
        const auto size = u32(apk_, header + 24);
        const std::size_t local = u32(apk_, header + 42);
        require((flags & ~0x080e) == 0 && (method == 0 || method == 8) &&
                u16(apk_, header + 34) == 0, "Unsupported asset compression");
        total += size;
        require(size > 0 && size <= max_asset && compressed > 0 && compressed <= max_asset &&
                total <= max_assets_total && (method != 0 || size == compressed),
                "Asset exceeds bounds");
        span(local, 30, central);
        require(u32(apk_, local) == 0x04034b50 && u16(apk_, local + 6) == flags &&
                u16(apk_, local + 8) == method && u16(apk_, local + 26) == name_len,
                "Invalid local ZIP header");
        const auto skip = std::size_t(name_len) + u16(apk_, local + 28);
        span(local + 30, skip, central);
        require(std::equal(apk_.begin() + header + 46, apk_.begin() + header + 46 + name_len,
                           apk_.begin() + local + 30), "ZIP local/directory asset name mismatch");
        const auto offset = local + 30 + skip;
        span(offset, compressed, central);
        const Entry entry{static_cast<std::uint32_t>(offset), compressed, crc, method};
        if (builtin_member) {
            require(builtin_member_.compressed == 0 && size == 5551628 && crc == 0x60fa62f4,
                    "Unexpected built-in level ZIP container");
            builtin_member_ = entry;
        } else {
            assets_.push_back({std::string(relative_name), size});
            data_.push_back(entry);
        }
    }
    require(pos == end && !assets_.empty(), "Incomplete APK asset directory");
}

bool ApkAssets::contains(std::string_view name) const noexcept {
    return std::any_of(assets_.begin(), assets_.end(),
                       [name](const auto& entry) { return entry.name == name; });
}

Bytes ApkAssets::read(std::string_view name) const {
    const auto it = std::find_if(assets_.begin(), assets_.end(),
                                 [name](const auto& entry) { return entry.name == name; });
    if (it == assets_.end())
        throw std::runtime_error("Asset not available in the reference APK");
    return decode(data_[static_cast<std::size_t>(it - assets_.begin())], it->size);
}

Bytes ApkAssets::decode(const Entry& entry, std::uint32_t size) const {
    span(entry.offset, entry.compressed, apk_.size());
    const auto* source = apk_.data() + entry.offset;
    Bytes result(size);
    if (entry.method == 0) {
        std::copy_n(source, entry.compressed, result.data());
    } else {
        z_stream zs{};
        zs.next_in = const_cast<Bytef*>(source);  // zlib does not modify the input
        zs.avail_in = entry.compressed;
        zs.next_out = result.data();
        zs.avail_out = size;
        require(inflateInit2(&zs, -MAX_WBITS) == Z_OK, "Could not start asset decompression");
        const auto rc = inflate(&zs, Z_FINISH);
        const auto used = zs.total_in, written = zs.total_out;
        inflateEnd(&zs);
        require(rc == Z_STREAM_END && used == entry.compressed && written == size,
                "Invalid compressed asset");
    }
    require(crc32(0, result.data(), size) == entry.crc, "Asset CRC mismatch");
    return result;
}
}
