set(slatedecoration_config_SRCS
    ../slateexceptionlist.cpp
    slateconfigwidget.cpp
    slatedetectwidget.cpp
    slateexceptiondialog.cpp
    slateexceptionlistwidget.cpp
    slateexceptionmodel.cpp
    slateitemmodel.cpp
)
ki18n_wrap_ui(slatedecoration_config_SRCS
   ui/slateconfigurationui.ui
   ui/slateexceptiondialog.ui
   ui/slateexceptionlistwidget.ui
)

kcoreaddons_add_plugin(kcm_slatedecoration SOURCES kcm_slatedecoration.cpp ${slatedecoration_config_SRCS} INSTALL_NAMESPACE "${KDECORATION_KCM_PLUGIN_DIR}")
kconfig_add_kcfg_files(kcm_slatedecoration ../slatesettings.kcfgc)
target_include_directories(kcm_slatedecoration PRIVATE ${CMAKE_SOURCE_DIR}/kdecoration ${CMAKE_BINARY_DIR}/kdecoration/)
target_link_libraries(kcm_slatedecoration
    PUBLIC
        Qt6::Core
        Qt6::Gui
        Qt6::DBus
    PRIVATE
        KF6::ConfigCore
        KF6::CoreAddons
        KF6::GuiAddons
        KF6::I18n
        KF6::IconThemes
        KF6::KCMUtils
)
kcmutils_generate_desktop_file(kcm_slatedecoration)
