cmake_minimum_required(VERSION 3.16)
if(CMAKE_SOURCE_DIR STREQUAL CMAKE_CURRENT_SOURCE_DIR)
    project(gd_apk_resources LANGUAGES CXX)
endif()

find_package(OpenSSL REQUIRED COMPONENTS Crypto)
find_package(ZLIB REQUIRED)
add_library(gd_native_resources STATIC gd_resources.cpp)
target_include_directories(gd_native_resources PUBLIC "${CMAKE_CURRENT_SOURCE_DIR}")
target_compile_features(gd_native_resources PUBLIC cxx_std_17)
target_link_libraries(gd_native_resources PRIVATE OpenSSL::Crypto ZLIB::ZLIB)

add_executable(gd_asset_probe probe.cpp)
target_link_libraries(gd_asset_probe PRIVATE gd_native_resources)
