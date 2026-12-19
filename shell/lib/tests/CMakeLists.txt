# Tests of org.slate.shell, run by ctest (and so by the package build).
#
#   shellsettings   slateshellrc: defaults, checks, writes, live changes
#   updatestate     Slate Update's state file and "Update and restart"
#   recentlyadded   which apps are new, and for how long
#   components      the QML pieces load cleanly; tokens, curves, helpers
#   appjumplist     a taskbar app's tasks and recent files
#   volumechime     when the volume sound plays: once, never a burst
#   stdioguard      apps start with 0, 1 and 2 open, from a shell that has none
#   launcherentry   the counts applications publish about themselves,
#                   and the badge a gone application must not leave behind
#
# gallery.qml is not a test: it shows every piece, to look at under Xvfb.

set(_slate_lib_test_env
    "QT_QPA_PLATFORM=offscreen"
    "QT_QUICK_BACKEND=software"
    "HOME=${CMAKE_CURRENT_BINARY_DIR}/home"
    "XDG_CONFIG_HOME=${CMAKE_CURRENT_BINARY_DIR}/home/.config"
    "XDG_DATA_HOME=${CMAKE_CURRENT_BINARY_DIR}/home/.local/share"
    "XDG_CACHE_HOME=${CMAKE_CURRENT_BINARY_DIR}/home/.cache")

find_program(SLATE_DBUS_RUN_SESSION dbus-run-session)

foreach(_test shellsettings updatestate recentlyadded components appjumplist launcherentry volumechime stdioguard)
    add_executable(tst_lib_${_test} tst_${_test}.cpp)
    target_link_libraries(tst_lib_${_test} PRIVATE slateshell_logic Qt6::Test)
    target_compile_definitions(tst_lib_${_test} PRIVATE
        SLATE_SHELLRC="${CMAKE_CURRENT_SOURCE_DIR}/../slateshellrc"
        SLATE_STATE_FIXTURES="${CMAKE_CURRENT_SOURCE_DIR}/fixtures/state"
        SLATE_SHELL_QML_DIR="${CMAKE_BINARY_DIR}/qml"
        SLATE_THEME_QML_DIR="${SLATE_THEME_QML_DIR}")
    # the live change of slateshellrc travels on D-Bus: give it a private bus
    if(SLATE_DBUS_RUN_SESSION)
        add_test(NAME lib-${_test} COMMAND ${SLATE_DBUS_RUN_SESSION} -- $<TARGET_FILE:tst_lib_${_test}>)
    else()
        add_test(NAME lib-${_test} COMMAND tst_lib_${_test})
    endif()
    set_tests_properties(lib-${_test} PROPERTIES ENVIRONMENT "${_slate_lib_test_env}" TIMEOUT 120)
endforeach()
# the QML tests need the module built first
add_dependencies(tst_lib_components slateshellplugin)

# where flyouts, toasts and displays go against a bar on any edge
find_program(SLATE_QMLTESTRUNNER NAMES qmltestrunner
    HINTS ${QT6_INSTALL_PREFIX}/${QT6_INSTALL_BINS} /usr/lib/qt6/bin REQUIRED)
add_test(NAME lib-baredge COMMAND ${SLATE_QMLTESTRUNNER} -input ${CMAKE_CURRENT_SOURCE_DIR}/tst_baredge.qml)
add_test(NAME lib-panelmenu-placement COMMAND sh ${CMAKE_CURRENT_SOURCE_DIR}/tst_panelmenu_placement.sh ${CMAKE_CURRENT_SOURCE_DIR}/..)
set_tests_properties(lib-baredge PROPERTIES ENVIRONMENT "QT_QPA_PLATFORM=offscreen")

# once-per-user migration pinning Slate Community next to Settings
add_test(NAME lib-community-pin-update COMMAND sh ${CMAKE_CURRENT_SOURCE_DIR}/tst_community_pin_update.sh
         ${CMAKE_CURRENT_SOURCE_DIR}/../data/slate-taskbar-community-pin.sh)
set_tests_properties(lib-community-pin-update PROPERTIES SKIP_RETURN_CODE 77)
