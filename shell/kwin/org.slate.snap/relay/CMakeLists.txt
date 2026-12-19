# slate-snap-relay and its D-Bus activation file: org.slate.Snap for the
# window decoration, relayed to Slate Snap's shortcut.
#
# Always built; installed only with SLATE_SHELL_SNAP_RELAY=ON, which the
# package turns on together with its install lines for
# usr/lib/*/libexec/slate-snap-relay and usr/share/dbus-1/services/org.slate.Snap.service.
# Without it, Win+Z works, resting on Maximize does nothing and Win+arrows
# stay with KWin's quick tiling.

option(SLATE_SHELL_SNAP_RELAY "Install the org.slate.Snap relay of Slate Snap" OFF)

add_executable(slate-snap-relay main.cpp)
target_link_libraries(slate-snap-relay PRIVATE Qt6::Core Qt6::DBus)

if(SLATE_SHELL_SNAP_RELAY)
    install(TARGETS slate-snap-relay DESTINATION ${KDE_INSTALL_LIBEXECDIR})
    set(SLATE_SNAP_RELAY "${KDE_INSTALL_FULL_LIBEXECDIR}/slate-snap-relay")
    configure_file(org.slate.Snap.service.in ${CMAKE_CURRENT_BINARY_DIR}/org.slate.Snap.service @ONLY)
    install(FILES ${CMAKE_CURRENT_BINARY_DIR}/org.slate.Snap.service DESTINATION ${KDE_INSTALL_DBUSSERVICEDIR})
endif()
