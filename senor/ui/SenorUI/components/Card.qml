import QtQuick
import SenorUI 1.0

Rectangle {
    id: root
    property int padding: Theme.spaceLg
    property bool interactive: false
    property bool highlight: false
    default property alias content: inner.data

    color: interactive && (mouse.containsMouse || activeFocus) ? Theme.surfaceAlt
         : highlight ? Theme.surfaceAlt : Theme.surface
    radius: Theme.radiusLg
    border.width: 1
    border.color: activeFocus ? Theme.accent : (mouse.containsMouse ? Theme.stroke : Theme.strokeSoft)
    Behavior on color { ColorAnimation { duration: Theme.durFast } }
    Behavior on border.color { ColorAnimation { duration: Theme.durFast } }

    implicitWidth: 320
    implicitHeight: inner.height + padding * 2

    Item {
        id: inner
        x: root.padding
        y: root.padding
        width: root.width - root.padding * 2
        height: childrenRect.height
    }

    HoverHandler { id: mouse }
}
