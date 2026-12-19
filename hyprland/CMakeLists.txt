# Slate on Hyprland (slate-hyprland): the session, Slate's Hyprland settings
# and slate-hypr-shell, the host that puts the Slate taskbar, Start, quick
# settings and notifications on Hyprland. The views themselves come from
# slate-shell's applets at run time (see shell/src/views.h).

cmake_minimum_required(VERSION 3.22)

project(slate-hyprland LANGUAGES CXX)

set(QT_MIN_VERSION "6.8.0")
set(KF6_MIN_VERSION "6.18.0")
set(PLASMA_MIN_VERSION "6.6.0")

find_package(ECM ${KF6_MIN_VERSION} REQUIRED NO_MODULE)
set(CMAKE_MODULE_PATH ${ECM_MODULE_PATH})

include(KDEInstallDirs6)
include(KDECMakeSettings)
include(KDECompilerSettings NO_POLICY_SCOPE)

find_package(Qt6 ${QT_MIN_VERSION} REQUIRED COMPONENTS Core Gui Qml Quick DBus Network Test)
# the title bar plugin uses QtWayland's private decoration API
find_package(Qt6 ${QT_MIN_VERSION} REQUIRED COMPONENTS GuiPrivate WaylandClient WaylandClientPrivate)
find_package(KF6 ${KF6_MIN_VERSION} REQUIRED COMPONENTS Config CoreAddons I18n KIO Service)
find_package(LibNotificationManager ${PLASMA_MIN_VERSION} REQUIRED)

set(QT_QML_OUTPUT_DIRECTORY "${CMAKE_BINARY_DIR}/qml")
include_directories(${CMAKE_CURRENT_SOURCE_DIR}/shell/src)

qt_add_executable(slate-hypr-shell shell/src/main.cpp)

# every QML file at the root of the module
set(_hypr_qml hyprlogic.js Shell.qml Panel.qml Wallpaper.qml Flyout.qml TaskController.qml
    StartPopup.qml QuickPopup.qml CentrePopup.qml Toasts.qml OsdPopup.qml)
set(_hypr_qml_files "")
foreach(_file IN LISTS _hypr_qml)
    set_source_files_properties(shell/qml/${_file} PROPERTIES QT_RESOURCE_ALIAS ${_file})
    list(APPEND _hypr_qml_files shell/qml/${_file})
endforeach()

qt_add_qml_module(slate-hypr-shell
    URI org.slate.hypr
    VERSION 1.0
    RESOURCE_PREFIX /qt/qml
    DEPENDENCIES QtQuick
    SOURCES
        shell/src/hyprland.cpp shell/src/hyprland.h
        shell/src/appinfo.cpp shell/src/appinfo.h
        shell/src/views.cpp shell/src/views.h
        shell/src/shellbus.h
    QML_FILES ${_hypr_qml_files})

target_link_libraries(slate-hypr-shell PRIVATE
    Qt6::Gui Qt6::Qml Qt6::Quick Qt6::DBus Qt6::Network
    KF6::ConfigCore KF6::I18n KF6::I18nQml KF6::KIOGui KF6::Service KF6::CoreAddons
    PW::LibNotificationManager)

install(TARGETS slate-hypr-shell ${KDE_INSTALL_TARGETS_DEFAULT_ARGS})

# Slate title bars for Qt apps (QT_WAYLAND_DECORATION=slate), with the
# sizes and colours of the KWin decoration
set(SLATE_METRICS ${CMAKE_CURRENT_SOURCE_DIR}/../style/kdecoration)
add_library(slatetitlebar-logic STATIC decoration/titlebar.cpp ${SLATE_METRICS}/slatedecorationmetrics.cpp)
set_target_properties(slatetitlebar-logic PROPERTIES POSITION_INDEPENDENT_CODE ON)
target_include_directories(slatetitlebar-logic PUBLIC decoration ${SLATE_METRICS})
target_link_libraries(slatetitlebar-logic PUBLIC Qt6::Gui KF6::ConfigCore)

qt_add_plugin(slatetitlebar SHARED PLUGIN_TYPE wayland-decoration-client CLASS_NAME SlateDecorationPlugin)
target_sources(slatetitlebar PRIVATE decoration/decoration.cpp)
target_link_libraries(slatetitlebar PRIVATE slatetitlebar-logic Qt6::Gui Qt6::GuiPrivate Qt6::DBus
    Qt6::WaylandClient Qt6::WaylandClientPrivate)
install(TARGETS slatetitlebar DESTINATION ${KDE_INSTALL_QTPLUGINDIR}/wayland-decoration-client)

# The views of slate-shell's COMPILED applets: their QML is built into the
# plugin, so Views.url() would find nothing under plasma/plasmoids. A copy
# of each one's contents/ui goes to slate/hyprland/views/<id>, from the same
# source tree, so the two desktops still draw the same files. Without it
# the Hyprland taskbar had no clock (tests/test_session.py checks the list).
set(SLATE_HYPR_VIEWS org.slate.clock)
foreach(_view IN LISTS SLATE_HYPR_VIEWS)
    install(DIRECTORY ${CMAKE_CURRENT_SOURCE_DIR}/../shell/plasmoids/${_view}/contents/ui/
            DESTINATION ${KDE_INSTALL_DATADIR}/slate/hyprland/views/${_view}/contents/ui
            FILES_MATCHING PATTERN "*.qml" PATTERN "*.js")
endforeach()

# The volume display's view, OsdItem.qml, from slate-shell's shell/osd. Not
# loaded from /usr/share/slate/shell/osd: the qmldir there names plasmashell's
# own module and plugin, and outside plasmashell the file then fails to load.
install(FILES ${CMAKE_CURRENT_SOURCE_DIR}/../shell/osd/OsdItem.qml
        DESTINATION ${KDE_INSTALL_DATADIR}/slate/hyprland/views/osd)

install(FILES config/hyprland.conf config/hyprlock.conf config/hypridle.conf config/dms.conf
        DESTINATION ${KDE_INSTALL_DATADIR}/slate/hyprland)
install(FILES session/slate-hyprland.desktop DESTINATION ${KDE_INSTALL_DATADIR}/wayland-sessions)
install(PROGRAMS session/slate-hyprland-session DESTINATION ${KDE_INSTALL_BINDIR})
install(PROGRAMS session/slate-hyprland-start DESTINATION libexec)
install(FILES session/slate-hyprland-session.target DESTINATION ${KDE_INSTALL_SYSTEMDUSERUNITDIR})
install(FILES session/hypridle.service.d/slate.conf DESTINATION ${KDE_INSTALL_SYSTEMDUSERUNITDIR}/hypridle.service.d)
install(PROGRAMS tools/slate-hypr-screenshot tools/slate-hyprland-config tools/slate-hypr-keyboard DESTINATION ${KDE_INSTALL_BINDIR})

if(BUILD_TESTING)
    add_subdirectory(tests)
endif()
