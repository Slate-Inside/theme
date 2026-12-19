# Slate taskbars on every screen: slate-taskbar-sync applies
# ~/.config/slate-taskbarrc to the panels (sync.js, a Plasma desktop
# script) and copies the main Start button's pinned apps to the others
# (slate-taskbar-pins); a KWin script starts it as a user service when
# screens change, and an env script gives every account the taskbar's
# Slate right-click menu. slate-taskbar-switch (switch.js) moves a stock
# taskbar over to Slate's own applets. No compiled code; the tests run
# sync.js and switch.js against a stand-in of Plasma's scripting API, and
# the pins helper's logic.

install(PROGRAMS slate-taskbar-sync slate-taskbar-pins slate-taskbar-switch DESTINATION ${CMAKE_INSTALL_PREFIX}/libexec)
install(FILES sync.js switch.js DESTINATION ${KDE_INSTALL_DATADIR}/slate/taskbar)
install(FILES slate-taskbar-sync.service DESTINATION ${KDE_INSTALL_SYSTEMDUSERUNITDIR})
install(DIRECTORY kwin/
    DESTINATION ${KDE_INSTALL_DATADIR}/kwin-wayland/scripts/org.slate.taskbarsync)

if(BUILD_TESTING)
    add_subdirectory(tests)
endif()
