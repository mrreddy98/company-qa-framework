cmake_minimum_required(VERSION 3.24)
project(orders LANGUAGES C CXX)

set(CMAKE_C_STANDARD 11)
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

option(SANITIZE "Stop on memory errors and undefined behaviour" OFF)
option(COVERAGE "Record which lines the tests run" OFF)

if(SANITIZE)
  add_compile_options(-fsanitize=address,undefined -fno-sanitize-recover=all -fno-omit-frame-pointer)
  add_link_options(-fsanitize=address,undefined)
endif()

add_library(orders src/order_total.c)
target_include_directories(orders PUBLIC src)
target_compile_options(orders PRIVATE -Wall -Wextra -Wconversion -Werror)
if(COVERAGE)
  target_compile_options(orders PRIVATE --coverage -O0)
  target_link_options(orders PUBLIC --coverage)
endif()

include(FetchContent)
FetchContent_Declare(
  googletest
  URL https://github.com/google/googletest/releases/download/v1.18.0/googletest-1.18.0.tar.gz
  URL_HASH SHA256=6e3191c1455468b3fc35a417fb565c1c5071aee1b7e7f85e30cf48a98d37d8b5
)
FetchContent_MakeAvailable(googletest)

enable_testing()
include(GoogleTest)
add_executable(order_tests tests/order_total_test.cpp)
target_link_libraries(order_tests PRIVATE orders GTest::gtest_main)

gtest_discover_tests(order_tests TEST_FILTER "P0_*" TEST_PREFIX "[P0] " TEST_LIST p0_tests)
gtest_discover_tests(order_tests TEST_FILTER "P1_*" TEST_PREFIX "[P1] " TEST_LIST p1_tests)
gtest_discover_tests(order_tests TEST_FILTER "-P0_*:P1_*" TEST_LIST other_tests)
