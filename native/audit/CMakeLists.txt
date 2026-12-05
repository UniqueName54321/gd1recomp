cmake_minimum_required(VERSION 3.18)
project(gd1_native_cocos_type_audit LANGUAGES C CXX)
# Standalone diagnostic build; depends on the same real, pinned engine as N2.
add_subdirectory(../engine engine)
add_executable(gd1_cocos_type_audit cocos_type_probe.cpp)
target_compile_features(gd1_cocos_type_audit PRIVATE cxx_std_17)
target_link_libraries(gd1_cocos_type_audit PRIVATE gd1_cocos)
