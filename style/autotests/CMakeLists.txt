# SPDX-FileCopyrightText: 2026 techoraye
# SPDX-License-Identifier: GPL-2.0-or-later

find_package(Qt6 ${QT_MIN_VERSION} REQUIRED COMPONENTS Test)

add_executable(tst_slateplugins tst_slateplugins.cpp)
target_link_libraries(tst_slateplugins Qt6::Test Qt6::Widgets KF6::CoreAddons)
# the test loads the plugins straight from the build tree
add_dependencies(tst_slateplugins slate6 slatedecoration kcm_slatedecoration slatestyleconfig)
target_compile_definitions(tst_slateplugins PRIVATE
    STYLE_PLUGIN="$<TARGET_FILE:slate6>"
    DECORATION_PLUGIN="$<TARGET_FILE:slatedecoration>"
    DECORATION_KCM="$<TARGET_FILE:kcm_slatedecoration>"
    STYLE_KCM="$<TARGET_FILE:slatestyleconfig>")
# Qt looks for widget styles in <plugin path>/styles/, so the test gets a
# plugin path of its own holding the style that was just built.
set(SLATE_TEST_PLUGIN_PATH ${CMAKE_CURRENT_BINARY_DIR}/plugins)
add_custom_command(TARGET tst_slateplugins POST_BUILD
    COMMAND ${CMAKE_COMMAND} -E make_directory ${SLATE_TEST_PLUGIN_PATH}/styles
    COMMAND ${CMAKE_COMMAND} -E copy_if_different $<TARGET_FILE:slate6> ${SLATE_TEST_PLUGIN_PATH}/styles/)

add_test(NAME slateplugins COMMAND tst_slateplugins)
set_tests_properties(slateplugins PROPERTIES ENVIRONMENT
    "QT_QPA_PLATFORM=offscreen;QT_PLUGIN_PATH=${SLATE_TEST_PLUGIN_PATH}")
