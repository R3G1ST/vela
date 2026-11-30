import QtQuick
import SenorUI 1.0

Item {
    id: root
    property real from: 0
    property real to: 100
    property real value: 50
    property real stepSize: 1
    signal moved(real value)

    implicitWidth: 220
    implicitHeight: 30

    readonly property real ratio: Math.max(0, Math.min(1, (value - from) / (to - from)))

    Rectangle {
        id: track
        anchors.verticalCenter: parent.verticalCenter
        width: parent.width
        height: 6
        radius: 3
        color: Theme.surfaceHi

        Rectangle {
            width: track.width * root.ratio
            height: parent.height
            radius: parent.radius
            color: Theme.accent
            Behavior on width { NumberAnimation { duration: Theme.durFast } }
        }
    }

    Rectangle {
        id: knob
        width: 18; height: 18; radius: 9
        x: track.width * root.ratio - width / 2
        anchors.verticalCenter: parent.verticalCenter
        color: "#FFFFFF"
        border.width: root.activeFocus ? 3 : 1
        border.color: root.activeFocus ? Theme.accent : Theme.stroke
        Behavior on x { NumberAnimation { duration: Theme.durFast } }
    }

    MouseArea {
        anchors.fill: parent
        cursorShape: Qt.PointingHandCursor
        onPositionChanged: (m) => root.applyAt(m.x)
        onPressed: (m) => root.applyAt(m.x)
    }

    function applyAt(x) {
        const r = Math.max(0, Math.min(1, x / track.width));
        let v = root.from + r * (root.to - root.from);
        if (root.stepSize > 0) v = Math.round(v / root.stepSize) * root.stepSize;
        root.value = v;
        root.moved(v);
    }

    Keys.onLeftPressed: { root.value = Math.max(root.from, root.value - root.stepSize); root.moved(root.value) }
    Keys.onRightPressed: { root.value = Math.min(root.to, root.value + root.stepSize); root.moved(root.value) }
}
