import QtQuick
import SenorUI 1.0

Item {
    id: root
    property string icon: "home"
    property string tip: ""
    property bool selected: false
    property bool showBadge: false
    signal clicked()

    implicitWidth: 48
    implicitHeight: 48
    activeFocusOnTab: true
    Accessible.role: Accessible.Button
    Accessible.name: tip !== "" ? tip : icon
    Accessible.onPressAction: clicked()

    Rectangle {
        anchors.fill: parent
        radius: Theme.radiusMd
        color: root.selected ? Theme.accentSoft
                             : (mouse.containsMouse || root.activeFocus ? Theme.surfaceAlt : "transparent")
        border.width: root.activeFocus ? 1 : 0
        border.color: Theme.accent
        Behavior on color { ColorAnimation { duration: Theme.durFast } }

        Icon {
            anchors.centerIn: parent
            name: root.icon
            size: 21
            color: root.selected ? Theme.accentHi : (mouse.containsMouse ? Theme.text : Theme.textDim)
        }

        Rectangle {
            visible: root.showBadge
            width: 7; height: 7; radius: 4
            color: Theme.success
            anchors.right: parent.right
            anchors.top: parent.top
            anchors.margins: 11
        }
    }

    HoverHandler { id: mouse }
    TapHandler { onTapped: root.clicked() }
    Keys.onReturnPressed: root.clicked()
    Keys.onEnterPressed: root.clicked()
    Keys.onSpacePressed: root.clicked()

    Rectangle {
        id: tipBubble
        visible: opacity > 0
        opacity: mouse.hovered && root.tip !== "" ? 1 : 0
        Behavior on opacity { NumberAnimation { duration: Theme.durFast } }
        x: root.width + 10
        y: (root.height - height) / 2
        width: tipText.implicitWidth + 18
        height: 28
        radius: 8
        color: Theme.surfaceHi
        border.width: 1
        border.color: Theme.stroke
        z: 10
        Text {
            id: tipText
            anchors.centerIn: parent
            text: root.tip
            color: Theme.text
            font.pixelSize: Theme.sizeSmall
        }
    }
}
