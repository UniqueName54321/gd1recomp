get_filename_component(MATCHING_PLAYER "${CMAKE_CURRENT_SOURCE_DIR}/../../src/player_init.cpp" ABSOLUTE)
find_package(Python3 REQUIRED COMPONENTS Interpreter)
set(PLAYER_LAYERS "${CMAKE_CURRENT_BINARY_DIR}/selected_player_presentation.inc")
add_custom_command(OUTPUT "${PLAYER_LAYERS}"
    COMMAND "${Python3_EXECUTABLE}" "${CMAKE_CURRENT_SOURCE_DIR}/select_player_presentation.py"
        "${MATCHING_PLAYER}" "${PLAYER_LAYERS}"
    DEPENDS select_player_presentation.py "${MATCHING_PLAYER}"
    VERBATIM)
add_executable(gd_native_n2 scene_preview.cpp "${PLAYER_LAYERS}")
target_include_directories(gd_native_n2 PRIVATE "${CMAKE_CURRENT_BINARY_DIR}")
target_compile_features(gd_native_n2 PRIVATE cxx_std_17)
target_link_libraries(gd_native_n2 PRIVATE gd1_cocos gd_native_levels gd10_native_scene PNG::PNG)
if(BUILD_TESTING AND GD_NATIVE_TEST_APK AND GD_NATIVE_TEST_GRAPHICS)
    add_test(NAME native_n2_original_scene
        COMMAND gd_native_n2 --apk "${GD_NATIVE_TEST_APK}" --frames 3)
    set_tests_properties(native_n2_original_scene PROPERTIES TIMEOUT 30
        PASS_REGULAR_EXPRESSION "N2 original scene: 1958 records")
    add_test(NAME native_n2_original_scene_later
        COMMAND gd_native_n2 --apk "${GD_NATIVE_TEST_APK}" --frames 2 --camera-x 10000)
    set_tests_properties(native_n2_original_scene_later PROPERTIES TIMEOUT 30
        PASS_REGULAR_EXPRESSION "[1-9][0-9]* sprite centers in view")
endif()
