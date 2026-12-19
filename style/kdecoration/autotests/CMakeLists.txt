# SPDX-FileCopyrightText: 2026 techoraye
# SPDX-License-Identifier: GPL-2.0-or-later

find_package(Qt6 ${QT_MIN_VERSION} REQUIRED COMPONENTS Test)

add_executable(tst_slatedecorationmetrics tst_slatedecorationmetrics.cpp ../slatedecorationmetrics.cpp)
target_include_directories(tst_slatedecorationmetrics PRIVATE ..)
target_link_libraries(tst_slatedecorationmetrics Qt6::Test Qt6::Gui)
add_test(NAME slatedecorationmetrics COMMAND tst_slatedecorationmetrics)

# the built plugin, painted through a stand-in for KWin
add_executable(tst_slatedecorationrender tst_slatedecorationrender.cpp)
target_link_libraries(tst_slatedecorationrender Qt6::Test Qt6::Widgets KF6::CoreAddons KDecoration3::KDecoration KDecoration3::KDecoration3Private)
add_dependencies(tst_slatedecorationrender slatedecoration)
target_compile_definitions(tst_slatedecorationrender PRIVATE DECORATION_PLUGIN="$<TARGET_FILE:slatedecoration>")
add_test(NAME slatedecorationrender COMMAND tst_slatedecorationrender)
set_tests_properties(slatedecorationrender PROPERTIES ENVIRONMENT
    "QT_QPA_PLATFORM=offscreen;XDG_CONFIG_HOME=${CMAKE_CURRENT_BINARY_DIR}/config;XDG_CONFIG_DIRS=${CMAKE_CURRENT_BINARY_DIR}/config")
