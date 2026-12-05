find_package(OpenSSL REQUIRED COMPONENTS Crypto)

add_library(gd_native_levels STATIC gd_levels.cpp)
target_include_directories(gd_native_levels PUBLIC "${CMAKE_CURRENT_SOURCE_DIR}")
target_compile_features(gd_native_levels PUBLIC cxx_std_17)
target_link_libraries(gd_native_levels PUBLIC gd_native_resources PRIVATE OpenSSL::Crypto)

add_executable(gd_level_probe probe.cpp)
target_link_libraries(gd_level_probe PRIVATE gd_native_levels)
