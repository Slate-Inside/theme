### configuration plugin
add_definitions(-DTRANSLATION_DOMAIN=\"slate_style_config\")
set(kstyle_slate_config_PART_SRCS slatestyleconfig.cpp)

set(kstyle_slate_config_PART_SRCS ${kstyle_slate_config_PART_SRCS} slatestyleconfigmodule.cpp)

kconfig_add_kcfg_files(kstyle_slate_config_PART_SRCS ../slatestyleconfigdata.kcfgc)
set(kstyle_slate_config_PART_FORMS ui/slatestyleconfig.ui)
ki18n_wrap_ui(kstyle_slate_config_PART_FORMS_HEADERS ${kstyle_slate_config_PART_FORMS})

kcoreaddons_add_plugin(slatestyleconfig SOURCES
    ${kstyle_slate_config_PART_SRCS}
    ${kstyle_slate_config_PART_FORMS_HEADERS}
    INSTALL_NAMESPACE "kstyle_config"
)

target_link_libraries(slatestyleconfig
    PUBLIC
        Qt6::Core
        Qt6::Gui
        Qt6::Widgets
)

if(HAVE_QTDBUS)
    target_link_libraries(slatestyleconfig
        PUBLIC
            Qt6::DBus
    )
endif()

target_link_libraries(slatestyleconfig
    PUBLIC
        KF6::CoreAddons
        KF6::ConfigCore
        KF6::ConfigWidgets
        KF6::I18n
)
if(QT_MAJOR_VERSION STREQUAL "6")
    target_link_libraries(slatestyleconfig
        PUBLIC
    KF6::KCMUtils
)
endif()
kcmutils_generate_desktop_file(slatestyleconfig)

set(slate_settings_SOURCES main.cpp)
add_executable(slate-style-settings ${slate_settings_SOURCES} )
target_link_libraries(slate-style-settings Qt6::Core Qt6::Gui Qt6::Widgets )
target_link_libraries(slate-style-settings KF6::I18n KF6::KCMUtils KF6::CoreAddons)

set_target_properties(slate-style-settings PROPERTIES OUTPUT_NAME slate-style-settings)

install(TARGETS slate-style-settings ${KDE_INSTALL_TARGETS_DEFAULT_ARGS})

# icon
ecm_install_icons(ICONS sc-apps-slate-style-settings.svgz
    DESTINATION ${KDE_INSTALL_ICONDIR}
    THEME hicolor )
