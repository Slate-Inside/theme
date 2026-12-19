# org.slate.shell: what every part of the shell builds on. The options
# (ShellSettings over slateshellrc), the shell's tokens and easing curves,
# global shortcuts, starting apps and Settings pages, Slate Update's state,
# "Recently added", the unread counts applications publish about
# themselves (com.canonical.Unity.LauncherEntry, the taskbar badges), and
# the QML pieces drawn the Slate way (acrylic surfaces, panel buttons,
# menus, tooltips, sliders, toggle tiles).
# Colours and type come from org.slate.ui (theme/qml, in slate-style).

find_package(PlasmaActivities ${PLASMA_MIN_VERSION} REQUIRED)
find_package(KF6 ${KF6_MIN_VERSION} REQUIRED COMPONENTS JobWidgets)

# The C++ part. The plugin and the tests each build it: Qt cannot make
# a shared plugin out of a static library, and the tests need the classes
# without loading a plugin.
set(_slate_shell_lib_sources
    src/shellsettings.cpp
    src/updatestate.cpp
    src/recentlyadded.cpp
    src/launcher.cpp
    src/globalshortcut.cpp
    src/motion.cpp
    src/blurbehind.cpp
    src/appjumplist.cpp
    src/activeoutput.cpp
    src/launcherentry.cpp
    src/volumechime.cpp)
set(_slate_shell_lib_libs
    Qt6::Core Qt6::Gui Qt6::Qml Qt6::Quick Qt6::DBus
    KF6::ConfigCore KF6::GlobalAccel KF6::KIOGui KF6::JobWidgets KF6::Service KF6::WindowSystem
    Plasma::Activities Plasma::ActivitiesStats)

# Every file sits at the root of the module.
set(_slate_shell_lib_qml
    ShellTokens.qml
    AcrylicSurface.qml
    PanelButton.qml
    EdgeReach.qml
    SlateMenu.qml
    SlateMenuItem.qml
    SlateMenuSeparator.qml
    SlateSlider.qml
    SlateToggleTile.qml
    SlateTooltip.qml
    TooltipWarmth.qml
    PanelMenu.qml
    BarEdge.js)
set(_slate_shell_lib_qml_files "")
foreach(_file IN LISTS _slate_shell_lib_qml)
    set_source_files_properties(qml/${_file} PROPERTIES QT_RESOURCE_ALIAS ${_file})
    list(APPEND _slate_shell_lib_qml_files qml/${_file})
endforeach()
set_source_files_properties(qml/ShellTokens.qml qml/TooltipWarmth.qml PROPERTIES QT_QML_SINGLETON_TYPE TRUE)

qt_add_library(slateshellplugin MODULE)
# QML looks for lib<name>.so; KDE's settings drop the prefix of modules
set_target_properties(slateshellplugin PROPERTIES PREFIX "lib")
target_include_directories(slateshellplugin PRIVATE ${CMAKE_CURRENT_SOURCE_DIR}/src)
target_link_libraries(slateshellplugin PRIVATE ${_slate_shell_lib_libs})

qt_add_qml_module(slateshellplugin
    URI org.slate.shell
    VERSION 1.0
    PLUGIN_TARGET slateshellplugin
    CLASS_NAME SlateShellPlugin
    DEPENDENCIES QtQuick
    OPTIONAL_IMPORTS org.slate.ui org.kde.kirigami
    SOURCES ${_slate_shell_lib_sources}
    QML_FILES ${_slate_shell_lib_qml_files})

install(TARGETS slateshellplugin DESTINATION ${KDE_INSTALL_QMLDIR}/org/slate/shell)
install(FILES
    ${CMAKE_BINARY_DIR}/qml/org/slate/shell/qmldir
    ${CMAKE_BINARY_DIR}/qml/org/slate/shell/slateshellplugin.qmltypes
    DESTINATION ${KDE_INSTALL_QMLDIR}/org/slate/shell)

install(FILES slateshellrc DESTINATION ${KDE_INSTALL_CONFDIR})
# once per user: pin Slate Community next to Settings after the update
install(FILES data/slate-taskbar-community-pin.upd DESTINATION ${KDE_INSTALL_KCONFUPDATEDIR})
install(PROGRAMS data/slate-taskbar-community-pin.sh DESTINATION ${KDE_INSTALL_KCONFUPDATEDIR})

if(BUILD_TESTING)
    add_library(slateshell_logic STATIC ${_slate_shell_lib_sources})
    set_target_properties(slateshell_logic PROPERTIES AUTOMOC ON)
    target_include_directories(slateshell_logic PUBLIC ${CMAKE_CURRENT_SOURCE_DIR}/src)
    target_link_libraries(slateshell_logic PUBLIC ${_slate_shell_lib_libs})
    add_subdirectory(tests)
endif()
