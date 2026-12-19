add_library(slatecommon${QT_MAJOR_VERSION} OBJECT slateboxshadowrenderer.cpp)

set_target_properties(slatecommon${QT_MAJOR_VERSION} PROPERTIES POSITION_INDEPENDENT_CODE TRUE)

target_link_libraries(slatecommon${QT_MAJOR_VERSION}
    PUBLIC
        Qt${QT_MAJOR_VERSION}::Core
        Qt${QT_MAJOR_VERSION}::Gui)
