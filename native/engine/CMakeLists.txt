# Optional Cocos2d-x 2.0.4 Linux comparison backend, not the Android 2.0.1 engine.
set(GD_COCOS_SOURCE "" CACHE PATH "Local clean cocos2d-x 2.0.4 source checkout")
if(NOT GD_COCOS_SOURCE)
    message(FATAL_ERROR "Set GD_COCOS_SOURCE: see native/engine/README.md")
endif()
find_package(Git REQUIRED)
execute_process(COMMAND "${GIT_EXECUTABLE}" -C "${GD_COCOS_SOURCE}" rev-parse HEAD
                OUTPUT_VARIABLE revision OUTPUT_STRIP_TRAILING_WHITESPACE
                RESULT_VARIABLE git_result)
if(NOT git_result EQUAL 0 OR NOT revision STREQUAL "d064947c168ba8afbab1a6c99546d61cc8c916b7")
    message(FATAL_ERROR "Expected pinned official Cocos2d-x 2.0.4 commit d064947c168ba8afbab1a6c99546d61cc8c916b7")
endif()
execute_process(COMMAND "${GIT_EXECUTABLE}" -C "${GD_COCOS_SOURCE}" diff --quiet HEAD -- cocos2dx
                RESULT_VARIABLE git_result)
if(NOT git_result EQUAL 0)
    message(FATAL_ERROR "Expected unmodified Cocos2d-x sources")
endif()

enable_language(C)
find_package(Threads REQUIRED)
find_package(SDL2 CONFIG REQUIRED)
find_package(OpenGL REQUIRED)
find_package(GLEW REQUIRED)
find_package(Fontconfig REQUIRED)
find_package(Freetype REQUIRED)
find_package(LibXml2 REQUIRED)
find_package(JPEG REQUIRED)
find_package(PNG REQUIRED)
find_package(TIFF REQUIRED)
find_package(ZLIB REQUIRED)

set(cocos "${GD_COCOS_SOURCE}/cocos2dx")
# Use the pinned project's Linux manifest. Exclude extensions, its obsolete
# GLFW2 boundary, and that Makefile's bundled/prebuilt dependency assumptions.
file(READ "${cocos}/proj.linux/Makefile" makefile)
string(REGEX MATCHALL "[.][.]/[A-Za-z0-9_+/.-]+[.]o" objects "${makefile}")
set(sources)
foreach(obj IN LISTS objects)
    if(obj MATCHES "[.][.]/[.][.]/")
        continue()
    endif()
    string(REGEX REPLACE "^[.][.]/(.*)[.]o$" "\\1" stem "${obj}")
    if(stem STREQUAL "platform/linux/CCEGLView")
        continue()
    endif()
    if(EXISTS "${cocos}/${stem}.cpp")
        list(APPEND sources "${cocos}/${stem}.cpp")
    elseif(EXISTS "${cocos}/${stem}.c")
        list(APPEND sources "${cocos}/${stem}.c")
    else()
        message(FATAL_ERROR "Missing named upstream source ${stem}")
    endif()
endforeach()
list(REMOVE_DUPLICATES sources)
list(LENGTH sources number)
if(number LESS 90)
    message(FATAL_ERROR "Unexpected upstream Linux source list: ${number} sources")
endif()

add_library(gd1_cocos_upstream OBJECT ${sources})
set_target_properties(gd1_cocos_upstream PROPERTIES CXX_STANDARD 17 CXX_STANDARD_REQUIRED YES)
target_compile_definitions(gd1_cocos_upstream PUBLIC LINUX GLEW_NO_GLU)
target_include_directories(gd1_cocos_upstream SYSTEM PUBLIC
    "${cocos}" "${cocos}/include" "${cocos}/cocoa" "${cocos}/platform"
    "${cocos}/platform/linux" "${cocos}/kazmath/include")
target_link_libraries(gd1_cocos_upstream PUBLIC OpenGL::GL GLEW::GLEW
    Threads::Threads Fontconfig::Fontconfig Freetype::Freetype LibXml2::LibXml2
    JPEG::JPEG PNG::PNG TIFF::TIFF ZLIB::ZLIB)

add_library(gd1_cocos STATIC cocos_linux.cpp)
target_compile_features(gd1_cocos PUBLIC cxx_std_17)
target_include_directories(gd1_cocos PUBLIC "${CMAKE_CURRENT_SOURCE_DIR}")
target_link_libraries(gd1_cocos PUBLIC gd1_cocos_upstream PRIVATE SDL2::SDL2)

add_executable(gd_cocos_scene_smoke cocos_scene_smoke.cpp)
target_link_libraries(gd_cocos_scene_smoke PRIVATE gd1_cocos)

if(BUILD_TESTING AND GD_NATIVE_TEST_GRAPHICS)
    add_test(NAME native_cocos_engine_scene COMMAND gd_cocos_scene_smoke)
    set_tests_properties(native_cocos_engine_scene PROPERTIES TIMEOUT 30)
endif()
