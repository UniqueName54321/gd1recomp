cmake_minimum_required(VERSION 3.16)
if(CMAKE_SOURCE_DIR STREQUAL CMAKE_CURRENT_SOURCE_DIR)
  project(gd10_native_gameplay LANGUAGES CXX)
  include(CTest)
endif()
find_package(Python3 REQUIRED COMPONENTS Interpreter)

get_filename_component(GD10_MATCHING_SRC "${CMAKE_CURRENT_SOURCE_DIR}/../../src" ABSOLUTE)
add_custom_command(
  OUTPUT "${CMAKE_CURRENT_BINARY_DIR}/selected_sources.inc"
  COMMAND "${Python3_EXECUTABLE}" "${CMAKE_CURRENT_SOURCE_DIR}/select_sources.py"
          "${GD10_MATCHING_SRC}" "${CMAKE_CURRENT_BINARY_DIR}/selected_sources.inc"
  DEPENDS select_sources.py
          "${GD10_MATCHING_SRC}/logic.cpp"
          "${GD10_MATCHING_SRC}/init_audio.cpp"
          "${GD10_MATCHING_SRC}/frames.cpp"
          "${GD10_MATCHING_SRC}/level.cpp"
          "${GD10_MATCHING_SRC}/gameplay.cpp"
  VERBATIM)
add_library(gd10_native_gameplay STATIC native_gameplay.cpp
    "${CMAKE_CURRENT_BINARY_DIR}/selected_sources.inc")
target_compile_features(gd10_native_gameplay PUBLIC cxx_std_17)
target_include_directories(gd10_native_gameplay PUBLIC "${CMAKE_CURRENT_SOURCE_DIR}/include"
    PRIVATE "${CMAKE_CURRENT_BINARY_DIR}" "${GD10_MATCHING_SRC}")

if(BUILD_TESTING)
  add_executable(gd10_native_gameplay_test test.cpp)
  target_link_libraries(gd10_native_gameplay_test PRIVATE gd10_native_gameplay)
  add_test(NAME native_gameplay COMMAND gd10_native_gameplay_test)
endif()
