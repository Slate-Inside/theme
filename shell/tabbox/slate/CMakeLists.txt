# The Slate window switcher (Alt+Tab): a KWin tabbox package, installed to
# share/kwin-wayland/tabbox/slate and picked by [TabBox] LayoutName=slate.

install(DIRECTORY package/
    DESTINATION ${KDE_INSTALL_DATADIR}/kwin-wayland/tabbox/slate)

if(BUILD_TESTING)
    add_subdirectory(tests)
endif()
