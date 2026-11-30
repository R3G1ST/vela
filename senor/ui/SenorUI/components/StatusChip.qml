import QtQuick
import SenorUI 1.0

Rectangle {
    id: root
    property string text: ""
    property string tone: "muted" // success | warn | muted | accent | danger
    property bool dot: true

    readonly property color fg: tone === "success" ? Theme.success
                             : tone === "warn"    ? Theme.warn
                             : tone === "danger"  ? Theme.danger
                             : tone === "accent"  ? Theme.accentHi
                             : Theme.textDim
    readonly property color bg: tone === "success" ? Theme.successSoft
                             : tone === "warn"    ? Theme.warnSoft
                             : tone === "danger"  ? "#3A1514"
                             : tone === "accent"  ? Theme.accentSoft
                             : Theme.surfaceAlt

    implicitWidth: row.implicitWidth + 18
    implicitHeight: 26
    radius: 13
    color: bg
    border.width: 1
    border.color: Theme.alpha(fg, 0.18)

    Row {
        id: row
        anchors.centerIn: parent
        spacing: 6
        Rectangle {
            visible: root.dot
            width: 6; height: 6; radius: 3
            color: root.fg
            anchors.verticalCenter: parent.verticalCenter
        }
        Text {
            text: root.text
            color: root.fg
            font.pixelSize: Theme.sizeSmall
            font.weight: Font.Medium
            anchors.verticalCenter: parent.verticalCenter
        }
    }
}
