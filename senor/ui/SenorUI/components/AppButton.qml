import QtQuick
import QtQuick.Controls
import SenorUI 1.0

// Кнопка дизайн-системы: primary / secondary / ghost / danger.
// Поддерживает фокус с клавиатуры и геймпада.
Item {
    id: root
    property string text: ""
    property string icon: ""
    property string variant: "secondary"
    property bool compact: false
    property bool selected: false
    signal clicked()

    implicitHeight: compact ? 34 : 42
    implicitWidth: row.implicitWidth + (compact ? 24 : 34)
    activeFocusOnTab: true
    Accessible.role: Accessible.Button
    Accessible.name: text
    Accessible.onPressAction: clicked()
    opacity: enabled ? 1.0 : 0.45

    readonly property bool hot: mouse.containsMouse || activeFocus
    readonly property color bgColor: {
        if (variant === "primary") return hot ? Theme.accentHi : Theme.accent
        if (variant === "danger")  return hot ? "#FF7A73" : Theme.danger
        if (variant === "ghost")   return hot ? Theme.surfaceHi : "transparent"
        return selected || hot ? Theme.surfaceHi : Theme.surfaceAlt
    }
    readonly property color fgColor: {
        if (variant === "primary" || variant === "danger") return "#FFFFFF"
        return hot || selected ? Theme.text : Theme.textDim
    }

    Rectangle {
        anchors.fill: parent
        radius: Theme.radiusSm
        color: root.bgColor
        border.width: 1
        border.color: {
            if (root.activeFocus) return Theme.accent
            if (root.variant === "primary" || root.variant === "danger") return "transparent"
            return root.hot ? Theme.stroke : Theme.strokeSoft
        }
        Behavior on color { ColorAnimation { duration: Theme.durFast } }

        Row {
            id: row
            anchors.centerIn: parent
            spacing: 8
            Icon {
                visible: root.icon !== ""
                name: root.icon
                size: root.compact ? 16 : 18
                color: root.fgColor
                anchors.verticalCenter: parent.verticalCenter
            }
            Text {
                text: root.text
                color: root.fgColor
                font.pixelSize: root.compact ? Theme.sizeSmall + 1 : Theme.sizeBody
                font.weight: root.variant === "primary" ? Font.DemiBold : Font.Medium
                anchors.verticalCenter: parent.verticalCenter
            }
        }
    }

    HoverHandler { id: mouse }
    TapHandler { onTapped: if (root.enabled) root.clicked() }

    Keys.onReturnPressed: if (root.enabled) root.clicked()
    Keys.onEnterPressed: if (root.enabled) root.clicked()
    Keys.onSpacePressed: if (root.enabled) root.clicked()
}
