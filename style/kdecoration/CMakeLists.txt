add_definitions(-DTRANSLATION_DOMAIN="slate_decoration")

################# includes #################
include_directories(${CMAKE_SOURCE_DIR}/libslate-common)
include_directories(${CMAKE_BINARY_DIR}/libslate-common)

################# newt target #################
### plugin classes
set(slatedecoration_SRCS
    slatebutton.cpp
    slatedecoration.cpp
    slatesettingsprovider.cpp
    slateexceptionlist.cpp
    slatedecorationmetrics.cpp
)

### build library
kconfig_add_kcfg_files(slatedecoration_SRCS slatesettings.kcfgc)
add_library(slatedecoration MODULE
    ${slatedecoration_SRCS}
    ${slatedecoration_config_PART_FORMS_HEADERS})

set_target_properties(slatedecoration PROPERTIES
    OUTPUT_NAME org.slate.decoration
)

target_link_libraries(slatedecoration
    PRIVATE
        slatecommon6
        Qt6::DBus
        KF6::CoreAddons
        KF6::ConfigGui
        KF6::GuiAddons
        KF6::I18n
        KF6::IconThemes
        KDecoration3::KDecoration
        KF6::ColorScheme
)

install(TARGETS slatedecoration DESTINATION ${KDE_INSTALL_PLUGINDIR}/${KDECORATION_PLUGIN_DIR})

add_subdirectory(config)

if(BUILD_TESTING)
    add_subdirectory(autotests)
endif()

