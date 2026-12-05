find_package(SDL2 CONFIG REQUIRED)
find_package(OpenGL REQUIRED)

add_library(gd1_graphics STATIC window_smoke.cpp)
target_compile_features(gd1_graphics PUBLIC cxx_std_17)
target_include_directories(gd1_graphics PUBLIC ${CMAKE_CURRENT_SOURCE_DIR})
target_link_libraries(gd1_graphics PRIVATE SDL2::SDL2 OpenGL::GL)
