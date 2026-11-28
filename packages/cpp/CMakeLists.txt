cmake_minimum_required(VERSION 3.14)
project(bnspellnum VERSION 0.1.0 LANGUAGES CXX)

add_library(bnspellnum INTERFACE)
add_library(bnspellnum::bnspellnum ALIAS bnspellnum)
target_include_directories(bnspellnum INTERFACE
  $<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}/include>
  $<INSTALL_INTERFACE:include>)
target_compile_features(bnspellnum INTERFACE cxx_std_17)

set(BNSPELLNUM_TOP_LEVEL OFF)
if(CMAKE_CURRENT_SOURCE_DIR STREQUAL CMAKE_SOURCE_DIR AND EXISTS "${CMAKE_CURRENT_SOURCE_DIR}/tests")
  set(BNSPELLNUM_TOP_LEVEL ON)
endif()
option(BNSPELLNUM_BUILD_TESTS "Build bnspellnum tests" ${BNSPELLNUM_TOP_LEVEL})

if(BNSPELLNUM_BUILD_TESTS)
  enable_testing()
  set(WARN $<IF:$<CXX_COMPILER_ID:MSVC>,/W4 /utf-8,-Wall -Wextra -Wpedantic>)

  add_executable(test_vectors tests/test_vectors.cpp)
  target_link_libraries(test_vectors PRIVATE bnspellnum)
  target_compile_options(test_vectors PRIVATE ${WARN})
  target_compile_definitions(test_vectors PRIVATE
    BNSPELLNUM_VECTORS_DIR="${CMAKE_CURRENT_SOURCE_DIR}/../../spec/vectors")
  add_test(NAME vectors COMMAND test_vectors)

  add_executable(test_api tests/test_api.cpp)
  target_link_libraries(test_api PRIVATE bnspellnum)
  target_compile_options(test_api PRIVATE ${WARN})
  add_test(NAME api COMMAND test_api)

  add_executable(example examples/example.cpp)
  target_link_libraries(example PRIVATE bnspellnum)
endif()

include(GNUInstallDirs)
install(DIRECTORY include/ DESTINATION ${CMAKE_INSTALL_INCLUDEDIR})
install(TARGETS bnspellnum EXPORT bnspellnumTargets)
install(EXPORT bnspellnumTargets NAMESPACE bnspellnum:: DESTINATION ${CMAKE_INSTALL_LIBDIR}/cmake/bnspellnum)
include(CMakePackageConfigHelpers)
file(WRITE ${CMAKE_CURRENT_BINARY_DIR}/bnspellnumConfig.cmake
  "include(\"\${CMAKE_CURRENT_LIST_DIR}/bnspellnumTargets.cmake\")\n")
write_basic_package_version_file(${CMAKE_CURRENT_BINARY_DIR}/bnspellnumConfigVersion.cmake
  COMPATIBILITY SameMajorVersion ARCH_INDEPENDENT)
install(FILES ${CMAKE_CURRENT_BINARY_DIR}/bnspellnumConfig.cmake ${CMAKE_CURRENT_BINARY_DIR}/bnspellnumConfigVersion.cmake
  DESTINATION ${CMAKE_INSTALL_LIBDIR}/cmake/bnspellnum)
