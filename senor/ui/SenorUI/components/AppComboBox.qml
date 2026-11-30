import QtQuick
import QtQuick.Controls
import SenorUI 1.0

ComboBox {
    id: root
    implicitHeight: 40
    implicitWidth: 200
    font.pixelSize: Theme.sizeBody

    contentItem: Text {
        leftPadding: 14
        rightPadding: 34
        text: root.displayText
        color: Theme.text
        font.pixelSize: Theme.sizeBody
        verticalAlignment: Text.AlignVCenter
        elide: Text.ElideRight
    }

    indicator: Icon {
        x: root.width - width - 12
        y: (root.height - height) / 2
        name: "down"
        size: 14
        color: root.hovered ? Theme.text : Theme.textDim
    }

    background: Rectangle {
        radius: Theme.radiusSm
        color: root.hovered ? Theme.surfaceHi : Theme.surfaceAlt
        border.width: 1
        border.color: root.activeFocus ? Theme.accent : Theme.strokeSoft
        Behavior on color { ColorAnimation { duration: Theme.durFast } }
    }

    popup: Popup {
        y: root.height + 4
        width: root.width
        padding: 6
        background: Rectangle {
            color: Theme.surfaceAlt
            radius: Theme.radiusMd
            border.width: 1
            border.color: Theme.stroke
        }
        contentItem: ListView {
            implicitHeight: contentHeight
            model: root.popup.visible ? root.delegateModel : null
            clip: true
        }
    }

    delegate: ItemDelegate {
        width: root.width - 12
        height: 36
        contentItem: Text {
            text: modelData
            color: highlighted ? Theme.text : Theme.textDim
            font.pixelSize: Theme.sizeBody
            verticalAlignment: Text.AlignVCenter
            leftPadding: 8
        }
        background: Rectangle {
            radius: Theme.radiusSm
            color: highlighted ? Theme.surfaceHi : "transparent"
        }
    }
}
