import QtQuick
import SenorUI 1.0

Rectangle {
    id: root
    property string text: ""
    width: Math.min(560, textItem.implicitWidth + 40)
    height: 44
    radius: Theme.radiusMd
    color: Theme.surfaceHi
    border.width: 1
    border.color: Theme.stroke
    opacity: 0
    visible: opacity > 0
    z: 100

    Behavior on opacity { NumberAnimation { duration: Theme.durBase } }

    Text {
        id: textItem
        anchors.centerIn: parent
        text: root.text
        color: Theme.text
        font.pixelSize: Theme.sizeSmall + 1
        elide: Text.ElideRight
        width: Math.min(implicitWidth, 500)
    }

    Timer {
        id: hideTimer
        interval: 3200
        onTriggered: root.opacity = 0
    }

    function show(message) {
        root.text = message;
        root.opacity = 1;
        hideTimer.restart();
    }
}
