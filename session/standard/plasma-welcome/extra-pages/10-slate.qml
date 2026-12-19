import QtQuick
import QtQuick.Controls as QQC2
import QtQuick.Layouts

import org.kde.kirigami as Kirigami
import org.kde.kcmutils as KCMUtils

Kirigami.Page {
    id: root

    readonly property color slateAccent: "#666B77"
    readonly property color slateAccentHover: "#707682"

    title: i18n("SlateOS")

    ColumnLayout {
        id: column

        anchors.horizontalCenter: parent.horizontalCenter
        width: Math.min(parent.width, Kirigami.Units.gridUnit * 30)
        spacing: Kirigami.Units.largeSpacing

        Image {
            Layout.alignment: Qt.AlignHCenter
            Layout.preferredHeight: Kirigami.Units.gridUnit * 6
            Layout.preferredWidth: Kirigami.Units.gridUnit * 7
            fillMode: Image.PreserveAspectFit
            mipmap: true
            source: "file:/usr/share/slate/slate-logo.png"
        }

        QQC2.Label {
            Layout.fillWidth: true
            horizontalAlignment: Text.AlignHCenter
            wrapMode: Text.WordWrap
            text: i18n("You are on SlateOS, in KDE Plasma as KDE ships it. Here is where Slate lives.")
        }

        Repeater {
            model: [
                { label: i18n("Website"), url: "https://slateos.invalid" },
                { label: i18n("Discord"), url: "https://www.slateos.invalid/discord" },
                { label: i18n("Slate Community"), url: "https://community.slateos.invalid" }
            ]

            QQC2.Button {
                id: link

                required property var modelData

                Layout.alignment: Qt.AlignHCenter
                Layout.preferredWidth: Kirigami.Units.gridUnit * 14
                text: modelData.label
                onClicked: Qt.openUrlExternally(modelData.url)

                background: Rectangle {
                    radius: Kirigami.Units.cornerRadius
                    color: link.hovered || link.visualFocus ? root.slateAccentHover : root.slateAccent
                }
                contentItem: QQC2.Label {
                    horizontalAlignment: Text.AlignHCenter
                    verticalAlignment: Text.AlignVCenter
                    text: link.text
                    color: "white"
                }
            }
        }

        QQC2.Button {
            Layout.alignment: Qt.AlignHCenter
            text: i18n("Open System Settings")
            icon.name: "systemsettings"
            onClicked: KCMUtils.KCMLauncher.openSystemSettings("kcm_about-distro")
        }
    }
}
