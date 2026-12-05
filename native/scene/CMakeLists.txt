cmake_minimum_required(VERSION 3.16)
if(CMAKE_SOURCE_DIR STREQUAL CMAKE_CURRENT_SOURCE_DIR)
  project(gd10_native_scene LANGUAGES CXX)
  include(CTest)
endif()
find_package(Python3 REQUIRED COMPONENTS Interpreter)
get_filename_component(GD10_SCENE_SRC "${CMAKE_CURRENT_SOURCE_DIR}/../../src" ABSOLUTE)
set(GD10_SCENE_GENERATED "${CMAKE_CURRENT_BINARY_DIR}/selected_scene_sources.inc")
add_custom_command(
  OUTPUT "${GD10_SCENE_GENERATED}"
  COMMAND "${Python3_EXECUTABLE}" -B "${CMAKE_CURRENT_SOURCE_DIR}/select_scene_sources.py"
          "${GD10_SCENE_SRC}" "${GD10_SCENE_GENERATED}"
  DEPENDS select_scene_sources.py ../gameplay/select_sources.py
          "${GD10_SCENE_SRC}/frames.cpp" "${GD10_SCENE_SRC}/level.cpp"
          "${GD10_SCENE_SRC}/gameplay.cpp" "${GD10_SCENE_SRC}/object_init.cpp"
          "${GD10_SCENE_SRC}/object_setup.cpp"
  VERBATIM)
add_library(gd10_native_scene STATIC native_scene.cpp "${GD10_SCENE_GENERATED}")
target_compile_features(gd10_native_scene PUBLIC cxx_std_17)
target_include_directories(gd10_native_scene PUBLIC "${CMAKE_CURRENT_SOURCE_DIR}/include"
    PRIVATE "${CMAKE_CURRENT_BINARY_DIR}" "${GD10_SCENE_SRC}")
if(BUILD_TESTING)
  add_executable(gd10_native_scene_test test.cpp)
  target_link_libraries(gd10_native_scene_test PRIVATE gd10_native_scene)
  add_test(NAME native_scene COMMAND gd10_native_scene_test)
endif()
