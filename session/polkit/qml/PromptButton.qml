// Yes and No: 200 x 32, radius 4; Yes is filled with the accent.
import QtQuick
import QtQuick.Templates as T
import org.slate.signin

T.Button {
    id: button

    property bool accent: false
    // PAM is checking: a spinner in place of the word
    property bool busy: false

    implicitWidth: 200
    implicitHeight: 32
    focusPolicy: Qt.StrongFocus
    hoverEnabled: true

    Accessible.role: Accessible.Button
    Accessible.name: text

    Keys.onSpacePressed: clicked()

    contentItem: Text {
        text: button.busy ? "" : button.text
        horizontalAlignment: Text.AlignHCenter
        verticalAlignment: Text.AlignVCenter
        color: button.accent ? SlatePalette.textOnAccent : SlatePalette.text
        opacity: button.enabled ? 1 : 0.5
        font.family: SlatePalette.family
        font.pixelSize: Math.round(14 * SlatePalette.textScale)
        font.weight: button.accent ? Font.DemiBold : Font.Normal
    }

    Spinner {
        anchors.centerIn: parent
        size: 18
        visible: button.busy
    }

    background: Rectangle {
        radius: SlatePalette.controlRadius
        // busy: a quiet fill, so the violet spinner shows
        color: button.busy ? "#1af0f1f1"
               : button.accent
               ? (button.pressed ? SlatePalette.accentPressed
                                 : button.hovered ? SlatePalette.accentHover : SlatePalette.accent)
               : (button.pressed ? SlatePalette.pressFill
                                 : button.hovered ? "#24f0f1f1" : "#1af0f1f1")
        opacity: button.enabled || button.busy ? 1 : 0.5
        border.width: button.visualFocus ? SlatePalette.focusWidth : (button.accent ? 0 : 1)
        border.color: button.visualFocus ? SlatePalette.focus : "#14f0f1f1"
    }
}
