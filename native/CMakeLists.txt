cmake_minimum_required(VERSION 3.18)
project(gd1recomp_native_n1 LANGUAGES CXX)
if(NOT CMAKE_SYSTEM_NAME STREQUAL "Linux" OR NOT CMAKE_SIZEOF_VOID_P EQUAL 8
   OR NOT CMAKE_SYSTEM_PROCESSOR MATCHES "^(x86_64|amd64|AMD64)$")
    message(FATAL_ERROR "Native N1 is verified only for Linux x86-64.")
endif()

include(CTest)
option(GD_NATIVE_GRAPHICS "Build the N1 SDL2/OpenGL window" ON)
option(GD_NATIVE_TEST_GRAPHICS "Register the real window test (requires a display)" OFF)
set(GD_NATIVE_TEST_APK "" CACHE FILEPATH "Optional local pinned APK used only for CTest")

add_subdirectory(resources)
add_subdirectory(levels)
add_subdirectory(gameplay)
add_subdirectory(scene)
find_package(PNG REQUIRED)
add_executable(gd_native_n1 n1_main.cpp)
target_compile_features(gd_native_n1 PRIVATE cxx_std_17)
target_link_libraries(gd_native_n1 PRIVATE gd_native_resources gd10_native_gameplay PNG::PNG)

if(GD_NATIVE_GRAPHICS)
    add_subdirectory(graphics)
    target_link_libraries(gd_native_n1 PRIVATE gd1_graphics)
    target_compile_definitions(gd_native_n1 PRIVATE GD_NATIVE_GRAPHICS=1)
endif()

if(BUILD_TESTING)
    find_package(Python3 REQUIRED COMPONENTS Interpreter)
    add_test(NAME native_abi_audit_tests
        COMMAND "${Python3_EXECUTABLE}" -m unittest discover -s "${CMAKE_CURRENT_SOURCE_DIR}/audit")
    set_tests_properties(native_abi_audit_tests PROPERTIES
        ENVIRONMENT "PYTHONDONTWRITEBYTECODE=1" TIMEOUT 30)
endif()

if(BUILD_TESTING AND GD_NATIVE_TEST_APK)
    add_test(NAME native_verified_apk
        COMMAND "${Python3_EXECUTABLE}" "${CMAKE_CURRENT_SOURCE_DIR}/resources/check_apk.py"
                $<TARGET_FILE:gd_asset_probe> "${GD_NATIVE_TEST_APK}")
    add_test(NAME native_stereo_madness_data
        COMMAND "${Python3_EXECUTABLE}" "${CMAKE_CURRENT_SOURCE_DIR}/levels/check_level.py"
                $<TARGET_FILE:gd_level_probe> "${GD_NATIVE_TEST_APK}")
    set_tests_properties(native_stereo_madness_data PROPERTIES TIMEOUT 30)
    add_test(NAME native_n1_headless
        COMMAND gd_native_n1 --apk "${GD_NATIVE_TEST_APK}" --headless)
    set_tests_properties(native_n1_headless PROPERTIES
        PASS_REGULAR_EXPRESSION "N1 headless smoke passed" TIMEOUT 30)
    if(GD_NATIVE_TEST_GRAPHICS AND GD_NATIVE_GRAPHICS)
        add_test(NAME native_n1_graphics
            COMMAND gd_native_n1 --apk "${GD_NATIVE_TEST_APK}" --frames 3)
        set_tests_properties(native_n1_graphics PROPERTIES TIMEOUT 30)
    endif()
endif()

# Cocos is a separate source-only comparison backend; N1 still builds without it.
set(GD_COCOS_SOURCE "" CACHE PATH "Local checkout of the pinned Cocos2d-x 2.0.4 source")
if(GD_COCOS_SOURCE)
    add_subdirectory(engine)
    add_subdirectory(render)
endif()
