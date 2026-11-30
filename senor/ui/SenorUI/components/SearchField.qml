import QtQuick
import QtQuick.Controls
import SenorUI 1.0

TextField {
    id: root
    placeholderText: qsTr("Поиск")
    implicitHeight: 40
    implicitWidth: 260
    color: Theme.text
    placeholderTextColor: Theme.textFaint
    font.pixelSize: Theme.sizeBody
    leftPadding: 38
    rightPadding: 14
    verticalAlignment: TextInput.AlignVCenter
    selectByMouse: true

    background: Rectangle {
        radius: Theme.radiusSm
        color: root.activeFocus ? Theme.surfaceHi : Theme.surfaceAlt
        border.width: 1
        border.color: root.activeFocus ? Theme.accent : Theme.strokeSoft
        Behavior on color { ColorAnimation { duration: Theme.durFast } }
    }

    Icon {
        name: "search"
        size: 16
        color: Theme.textFaint
        anchors.left: parent.left
        anchors.leftMargin: 13
        anchors.verticalCenter: parent.verticalCenter
    }
}
