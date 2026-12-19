// Fixture: the smallest applet that passes every check of the load test.
import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid

PlasmoidItem {
    id: root

    preferredRepresentation: fullRepresentation

    fullRepresentation: Rectangle {
        Layout.minimumWidth: 420
        Layout.minimumHeight: 160
        Layout.preferredWidth: 420
        Layout.preferredHeight: 160
        color: "#141516"
        radius: 8
        border.color: "#26272a"

        Rectangle {
            id: bar
            anchors { left: parent.left; top: parent.top; bottom: parent.bottom; margins: 16 }
            width: 4
            radius: 2
            color: "#666b77"
        }

        Column {
            anchors { left: bar.right; leftMargin: 16; verticalCenter: parent.verticalCenter }
            spacing: 6

            Text {
                text: i18nd("slate_shell_fixture", "Load test passed")
                color: "#edeeef"
                font { family: "Inter"; pixelSize: 20; weight: Font.DemiBold }
            }
            Text {
                text: i18ndp("slate_shell_fixture", "%1 check ran", "%1 checks ran", Plasmoid.configuration.checks)
                color: "#aeb0b5"
                font { family: "Inter"; pixelSize: 14 }
            }
            Text {
                text: i18ndc("slate_shell_fixture", "button that closes the test", "Close")
                color: "#7c828e"
                font { family: "Inter"; pixelSize: 14 }
            }
        }
    }
}
