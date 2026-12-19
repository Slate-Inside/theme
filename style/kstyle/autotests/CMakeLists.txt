# SPDX-FileCopyrightText: 2026 techoraye
# SPDX-License-Identifier: GPL-2.0-or-later

find_package(Qt6 ${QT_MIN_VERSION} REQUIRED COMPONENTS Test)

# the colour roles are plain functions of a palette: built straight from
# the source, no plugin needed
add_executable(tst_slatetokens tst_slatetokens.cpp ../slatetokens.cpp)
target_include_directories(tst_slatetokens PRIVATE ..)
target_link_libraries(tst_slatetokens Qt6::Test Qt6::Gui)
add_test(NAME slatetokens COMMAND tst_slatetokens)

# sizes and pictures of the built style
add_executable(tst_slatestyle tst_slatestyle.cpp)
target_link_libraries(tst_slatestyle Qt6::Test Qt6::Widgets)
add_dependencies(tst_slatestyle slate6)
set(SLATE_STYLE_TEST_PLUGIN_PATH ${CMAKE_CURRENT_BINARY_DIR}/plugins)
add_custom_command(TARGET tst_slatestyle POST_BUILD
    COMMAND ${CMAKE_COMMAND} -E make_directory ${SLATE_STYLE_TEST_PLUGIN_PATH}/styles
    COMMAND ${CMAKE_COMMAND} -E copy_if_different $<TARGET_FILE:slate6> ${SLATE_STYLE_TEST_PLUGIN_PATH}/styles/)
add_test(NAME slatestyle COMMAND tst_slatestyle)
# an empty configuration folder: the user's slaterc never changes the result
set_tests_properties(slatestyle PROPERTIES ENVIRONMENT
    "QT_QPA_PLATFORM=offscreen;QT_PLUGIN_PATH=${SLATE_STYLE_TEST_PLUGIN_PATH};XDG_CONFIG_HOME=${CMAKE_CURRENT_BINARY_DIR}/config;XDG_CONFIG_DIRS=${CMAKE_CURRENT_BINARY_DIR}/config")
