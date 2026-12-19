################# includes #################
include_directories(
  animations
  debug
)

include_directories(${CMAKE_SOURCE_DIR}/libslate-common)
include_directories(${CMAKE_BINARY_DIR}/libslate-common)

################# configuration #################
configure_file(config-slate.h.cmake ${CMAKE_CURRENT_BINARY_DIR}/config-slate.h )

########### next target ###############
set(slate_PART_SRCS
    animations/slateanimation.cpp
    animations/slateanimations.cpp
    animations/slateanimationdata.cpp
    animations/slatebaseengine.cpp
    animations/slatebusyindicatordata.cpp
    animations/slatebusyindicatorengine.cpp
    animations/slatedialdata.cpp
    animations/slatedialengine.cpp
    animations/slateenabledata.cpp
    animations/slategenericdata.cpp
    animations/slateheaderviewdata.cpp
    animations/slateheaderviewengine.cpp
    animations/slatescrollbardata.cpp
    animations/slatescrollbarengine.cpp
    animations/slatespinboxengine.cpp
    animations/slatespinboxdata.cpp
    animations/slatestackedwidgetdata.cpp
    animations/slatestackedwidgetengine.cpp
    animations/slatetabbarengine.cpp
    animations/slatetabbardata.cpp
    animations/slatetoolboxengine.cpp
    animations/slatetransitiondata.cpp
    animations/slatetransitionwidget.cpp
    animations/slatewidgetstateengine.cpp
    animations/slatewidgetstatedata.cpp
    debug/slatewidgetexplorer.cpp
    slateaddeventfilter.cpp
    slateblurhelper.cpp
    slateframeshadow.cpp
    slatehelper.cpp
    slatemdiwindowshadow.cpp
    slatemnemonics.cpp
    slatepropertynames.cpp
    slateshadowhelper.cpp
    slatesplitterproxy.cpp
    slatestyle.cpp
    slatestyleplugin.cpp
    slatetileset.cpp
    slatetokens.cpp
    slatewindowmanager.cpp
    slatetoolsareamanager.cpp
)

kconfig_add_kcfg_files(slate_PART_SRCS ../kdecoration/slatesettings.kcfgc)
kconfig_add_kcfg_files(slate_PART_SRCS slatestyleconfigdata.kcfgc)


add_library(slate${QT_MAJOR_VERSION} MODULE ${slate_PART_SRCS})

ecm_qt_declare_logging_category(slate${QT_MAJOR_VERSION}
    HEADER
        slate_logging.h
    IDENTIFIER
        SLATE
    CATEGORY_NAME
        slate${QT_MAJOR_VERSION}
    DEFAULT_SEVERITY
        Warning
)

target_link_libraries(slate${QT_MAJOR_VERSION}
    Qt${QT_MAJOR_VERSION}::Core
    Qt${QT_MAJOR_VERSION}::Gui
    Qt${QT_MAJOR_VERSION}::Widgets
)

if(HAVE_QTDBUS)
    target_link_libraries(slate${QT_MAJOR_VERSION}
        Qt${QT_MAJOR_VERSION}::DBus
    )
endif()

if( SLATE_HAVE_QTQUICK )
    target_link_libraries(slate${QT_MAJOR_VERSION} 
        Qt${QT_MAJOR_VERSION}::Quick
        KF${QT_MAJOR_VERSION}::CoreAddons
    )
endif()

target_link_libraries(slate${QT_MAJOR_VERSION}
    KF${QT_MAJOR_VERSION}::CoreAddons
    KF${QT_MAJOR_VERSION}::ConfigCore
    KF${QT_MAJOR_VERSION}::ConfigGui
    KF${QT_MAJOR_VERSION}::GuiAddons
    KF${QT_MAJOR_VERSION}::IconThemes
    KF${QT_MAJOR_VERSION}::WindowSystem
)

if(QT_MAJOR_VERSION STREQUAL "5")
    target_link_libraries(slate5 KF5::ConfigWidgets)
    if (SLATE_HAVE_QTQUICK)
        target_link_libraries(slate5 KF5::Kirigami2)
    endif()
else()
    target_link_libraries(slate6 KF6::ColorScheme)
    if (SLATE_HAVE_QTQUICK)
        target_link_libraries(slate6 KF6::KirigamiPlatform)
    endif()
endif()

target_link_libraries(slate${QT_MAJOR_VERSION} slatecommon${QT_MAJOR_VERSION})

if(KF${QT_MAJOR_VERSION}FrameworkIntegration_FOUND)
    target_link_libraries(slate${QT_MAJOR_VERSION}  KF${QT_MAJOR_VERSION}::Style)
endif()


if (WIN32)
    # As stated in https://docs.microsoft.com/en-us/cpp/c-runtime-library/math-constants M_PI only gets defined
    # when if _USE_MATH_DEFINES is defined
    target_compile_definitions(slate${QT_MAJOR_VERSION}  PRIVATE _USE_MATH_DEFINES _BSD_SOURCE)
endif()


########### install files ###############
install(TARGETS slate${QT_MAJOR_VERSION}  DESTINATION ${KDE_INSTALL_QTPLUGINDIR}/styles/)
install(FILES slate.themerc  DESTINATION  ${KDE_INSTALL_DATADIR}/kstyle/themes)
# system defaults of the style (and the decoration), /etc/xdg/slaterc
install(FILES slaterc DESTINATION ${KDE_INSTALL_CONFDIR})

########### subdirectories ###############

if(BUILD_TESTING)
    add_subdirectory(autotests)
endif()

if (QT_MAJOR_VERSION EQUAL "6" AND TARGET "KF6::KCMUtils")
    add_subdirectory(config)
endif()
