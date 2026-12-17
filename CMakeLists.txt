cmake_minimum_required(VERSION 3.20)
project(codebreaker LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

find_package(Threads REQUIRED)

add_executable(codebreaker
    engine/src/main.cpp
    engine/src/selftest.cpp
)

target_include_directories(codebreaker PRIVATE engine/include)
target_link_libraries(codebreaker PRIVATE Threads::Threads)

if(CMAKE_CXX_COMPILER_ID MATCHES "Clang|GNU")
    target_compile_options(codebreaker PRIVATE
        -Wall -Wextra -Wpedantic
        $<$<CONFIG:Release>:-O3 -mcpu=native -flto>
        $<$<CONFIG:Debug>:-O1 -g -fsanitize=address,undefined -fno-omit-frame-pointer>
    )
    target_link_options(codebreaker PRIVATE
        $<$<CONFIG:Release>:-flto>
        $<$<CONFIG:Debug>:-fsanitize=address,undefined>
    )
endif()
