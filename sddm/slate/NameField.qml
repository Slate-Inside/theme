// The account name field, shown only when SDDM lists no account at all
// (every account hidden): the same look as the password field.
//
// Out: accepted() on Enter (TextField's own signal)
import QtQuick
import QtQuick.Controls.Basic as Basic
import org.slate.signin

Basic.TextField {
    id: field

    readonly property string placeholderWord: ({ fr: "Nom d'utilisateur", es: "Nombre de usuario",
                                                 de: "Benutzername", pt_BR: "Nome de usuário",
                                                 it: "Nome utente" })[Strings.language] || "User name"

    implicitWidth: Math.round(300 * SlatePalette.textScale)
    implicitHeight: Math.round(36 * SlatePalette.textScale)
    leftPadding: 12
    rightPadding: 12
    placeholderText: placeholderWord
    placeholderTextColor: SlatePalette.textSecondary
    color: SlatePalette.text
    selectionColor: SlatePalette.accent
    selectedTextColor: SlatePalette.textOnAccent
    font.family: SlatePalette.family
    font.pixelSize: Math.round(14 * SlatePalette.textScale)
    verticalAlignment: TextInput.AlignVCenter
    inputMethodHints: Qt.ImhNoAutoUppercase | Qt.ImhNoPredictiveText | Qt.ImhPreferLowercase
    maximumLength: 256
    Accessible.name: placeholderWord

    background: Rectangle {
        radius: SlatePalette.fieldRadius
        color: SlatePalette.fieldFill
        border.width: SlatePalette.highContrast && field.activeFocus ? SlatePalette.focusWidth : 1
        border.color: SlatePalette.highContrast && field.activeFocus ? SlatePalette.focus
                                                                    : SlatePalette.fieldBorder

        // the accent line when the field has focus
        Rectangle {
            anchors.bottom: parent.bottom
            anchors.left: parent.left
            anchors.right: parent.right
            anchors.leftMargin: SlatePalette.fieldRadius / 2
            anchors.rightMargin: SlatePalette.fieldRadius / 2
            height: 2
            radius: 1
            color: SlatePalette.accent
            opacity: field.activeFocus && !SlatePalette.highContrast ? 1 : 0
            Behavior on opacity {
                NumberAnimation { duration: Motion.fast }
            }
        }
    }
}
