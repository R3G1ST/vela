import QtQuick
import SenorUI 1.0

// Строка настройки: заголовок + пояснение + контрол справа.
Item {
    id: root
    property string title: ""
    property string subtitle: ""
    property bool stacked: false
    default property alias control: rightSlot.data

    implicitHeight: stacked
        ? textCol.implicitHeight + rightSlot.implicitHeight + 10
        : Math.max(46, Math.max(textCol.implicitHeight, rightSlot.implicitHeight))

    Column {
        id: textCol
        width: root.stacked ? parent.width : parent.width - rightSlot.width - 24
        anchors.verticalCenter: root.stacked ? undefined : parent.verticalCenter
        anchors.top: root.stacked ? parent.top : undefined
        spacing: 3
        Text {
            text: root.title
            color: Theme.text
            font.pixelSize: Theme.sizeBody
            font.weight: Font.Medium
            width: parent.width
            wrapMode: Text.WordWrap
        }
        Text {
            visible: root.subtitle !== ""
            text: root.subtitle
            color: Theme.textFaint
            font.pixelSize: Theme.sizeSmall
            width: parent.width
            wrapMode: Text.WordWrap
            lineHeight: 1.25
        }
    }

    Item {
        id: rightSlot
        anchors.right: root.stacked ? undefined : parent.right
        anchors.left: root.stacked ? parent.left : undefined
        anchors.top: root.stacked ? textCol.bottom : undefined
        anchors.topMargin: root.stacked ? 10 : 0
        anchors.verticalCenter: root.stacked ? undefined : parent.verticalCenter
        implicitWidth: childrenRect.width
        implicitHeight: childrenRect.height
    }
}
