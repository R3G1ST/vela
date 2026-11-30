import QtQuick
import SenorUI 1.0

// Левая навигационная рейка: логотип, разделы, статус аккаунта.
Item {
    id: root
    property int currentIndex: 0
    signal activated(int index)

    readonly property var model: [
        { icon: "home",    tip: qsTr("Консоли") },
        { icon: "play",    tip: qsTr("Стрим") },
        { icon: "user",    tip: qsTr("PSN") },
        { icon: "sliders", tip: qsTr("Настройки") }
    ]

    implicitWidth: 88

    Rectangle {
        anchors.fill: parent
        color: Theme.bgSoft
        Rectangle {
            width: 1; height: parent.height
            anchors.right: parent.right
            color: Theme.strokeSoft
        }
    }

    Column {
        anchors.top: parent.top
        anchors.topMargin: Theme.spaceLg
        anchors.horizontalCenter: parent.horizontalCenter
        spacing: Theme.spaceSm

        // Логотип-марка
        Rectangle {
            width: 44; height: 44; radius: 14
            anchors.horizontalCenter: parent.horizontalCenter
            gradient: Gradient {
                GradientStop { position: 0.0; color: Theme.accent }
                GradientStop { position: 1.0; color: Theme.psBlue }
            }
            Icon {
                anchors.centerIn: parent
                name: "gamepad"
                size: 24
                color: "#FFFFFF"
            }
            Rectangle {
                anchors.right: parent.right
                anchors.bottom: parent.bottom
                anchors.margins: -2
                width: 12; height: 12; radius: 6
                color: Theme.success
                border.width: 2
                border.color: Theme.bgSoft
            }
        }

        Item { width: 1; height: Theme.spaceMd }

        Repeater {
            model: root.model
            delegate: IconButton {
                required property var modelData
                required property int index
                icon: modelData.icon
                tip: modelData.tip
                selected: root.currentIndex === index
                anchors.horizontalCenter: parent.horizontalCenter
                onClicked: root.activated(index)
            }
        }
    }

    Column {
        anchors.bottom: parent.bottom
        anchors.bottomMargin: Theme.spaceLg
        anchors.horizontalCenter: parent.horizontalCenter
        spacing: Theme.spaceSm

        Rectangle {
            width: 34; height: 34; radius: 17
            anchors.horizontalCenter: parent.horizontalCenter
            color: Theme.surfaceHi
            border.width: 1
            border.color: Theme.stroke
            Text {
                anchors.centerIn: parent
                text: "SP"
                color: Theme.text
                font.pixelSize: 12
                font.weight: Font.DemiBold
            }
        }
        Text {
            anchors.horizontalCenter: parent.horizontalCenter
            text: "v" + App.version
            color: Theme.textFaint
            font.pixelSize: Theme.sizeCaption
        }
    }
}
