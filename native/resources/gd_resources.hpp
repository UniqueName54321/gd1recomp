#pragma once

#include <cstdint>
#include <filesystem>
#include <string>
#include <string_view>
#include <vector>

namespace gd::resources {
struct AssetInfo {
    std::string name;
    std::uint32_t size;
};

// Opens only the known Geometry Dash 1.0 APK; never extracts files to disk.
class ApkAssets {
public:
    explicit ApkAssets(const std::filesystem::path& apk);
    const std::vector<AssetInfo>& entries() const noexcept { return assets_; }
    bool contains(std::string_view name) const noexcept;
    std::vector<std::uint8_t> read(std::string_view name) const;
private:
    struct Entry {
        std::uint32_t offset, compressed, crc;
        std::uint16_t method;
    };
    std::vector<std::uint8_t> apk_;
    std::vector<AssetInfo> assets_;
    std::vector<Entry> data_;
};
}
