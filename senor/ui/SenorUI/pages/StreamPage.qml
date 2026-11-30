import QtQuick
import QtQuick.Layouts
import SenorUI 1.0

Item {
    id: root
    signal exitClicked()
    signal settingsClicked()

    readonly property var current: App.consoles.current

    Rectangle {
        anchors.fill: parent
        gradient: Gradient {
            GradientStop { position: 0.0; color: Theme.videoTop }
            GradientStop { position: 0.5; color: Theme.videoMid }
            GradientStop { position: 1.0; color: Theme.videoBottom }
        }

        Rectangle {
            anchors.centerIn: parent
            width: parent.width * 0.68
            height: parent.height * 0.52
            radius: 8
            color: Theme.videoPanel
            border.width: 1
            border.color: Theme.alpha(Theme.accent, 0.18)

            Column {
                anchors.centerIn: parent
                spacing: 10
                Text {
                    anchors.horizontalCenter: parent.horizontalCenter
                    text: root.current ? root.current.modelName : "PLAYSTATION"
                    color: Theme.alpha(Theme.videoText, 0.9)
                    font.pixelSize: 12
                    font.letterSpacing: 6
                }
                Text {
                    anchors.horizontalCenter: parent.horizontalCenter
                    text: App.launcher.available ? qsTr("Изображение игры") : qsTr("Демонстрационный режим")
                    color: Theme.alpha(Theme.videoText, 0.72)
                    font.pixelSize: Theme.sizeTitle
                    font.weight: Font.DemiBold
                }
                Text {
                    anchors.horizontalCenter: parent.horizontalCenter
                    text: App.settings.resolution.replace("x", " × ") + " · " + App.settings.fps + " FPS"
                    color: Theme.alpha(Theme.videoText, 0.42)
                    font.pixelSize: Theme.sizeSmall
                }
                Text {
                    anchors.horizontalCenter: parent.horizontalCenter
                    visible: !App.launcher.available
                    text: qsTr("Ядро chiaki-ng не найдено — интерфейс работает без видео")
                    color: Theme.alpha(Theme.warn, 0.9)
                    font.pixelSize: Theme.sizeCaption
                }
            }
        }
    }

    RowLayout {
        anchors.top: parent.top
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.margins: Theme.spaceLg
        spacing: Theme.spaceSm

        Rectangle {
            width: 220; height: 40
            radius: Theme.radiusMd
            color: Theme.alpha("#0B1017", 0.72)
            border.width: 1
            border.color: Theme.strokeSoft
            Row {
                anchors.centerIn: parent
                spacing: 9
                Icon { name: "play"; size: 14; color: Theme.success; anchors.verticalCenter: parent.verticalCenter }
                Text {
                    text: qsTr("Идёт стрим · %1").arg(root.current ? root.current.name : "—")
                    color: Theme.videoText
                    font.pixelSize: Theme.sizeSmall
                    anchors.verticalCenter: parent.verticalCenter
                }
            }
        }

        Rectangle {
            width: 250; height: 40
            radius: Theme.radiusMd
            color: Theme.alpha("#0B1017", 0.72)
            border.width: 1
            border.color: Theme.strokeSoft
            Row {
                anchors.centerIn: parent
                spacing: 16
                Text { text: App.settings.fps + " FPS"; color: Theme.success; font.pixelSize: Theme.sizeSmall; font.weight: Font.DemiBold; anchors.verticalCenter: parent.verticalCenter }
                Text { text: App.settings.bitrate + qsTr(" Мбит/с"); color: Theme.videoTextDim; font.pixelSize: Theme.sizeSmall; anchors.verticalCenter: parent.verticalCenter }
                Text { text: "— мс"; color: Theme.accentHi; font.pixelSize: Theme.sizeSmall; anchors.verticalCenter: parent.verticalCenter }
            }
        }

        Item { Layout.fillWidth: true }

        Rectangle {
            width: 120; height: 40
            radius: Theme.radiusMd
            color: Theme.alpha("#0B1017", 0.72)
            border.width: 1
            border.color: Theme.strokeSoft
            Text {
                anchors.centerIn: parent
                text: App.settings.hdr ? "HDR · 10 bit" : "SDR · 8 bit"
                color: Theme.videoTextDim
                font.pixelSize: Theme.sizeSmall
            }
        }
    }

    Rectangle {
        anchors.bottom: parent.bottom
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottomMargin: Theme.spaceLg
        width: 620
        height: 76
        radius: Theme.radiusLg
        color: Theme.alpha("#0B1017", 0.82)
        border.width: 1
        border.color: Theme.stroke

        RowLayout {
            anchors.fill: parent
            anchors.margins: 10
            spacing: 6

            Repeater {
                model: [
                    { icon: "sliders",  label: qsTr("Настройки стрима") },
                    { icon: "gamepad",  label: qsTr("Контроллер") },
                    { icon: "keyboard", label: qsTr("Клавиатура") },
                    { icon: "exit",     label: qsTr("Выход") }
                ]
                delegate: Rectangle {
                    required property var modelData
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    radius: Theme.radiusMd
                    color: hover.containsMouse ? Theme.surfaceHi : "transparent"

                    Column {
                        anchors.centerIn: parent
                        spacing: 4
                        Icon {
                            anchors.horizontalCenter: parent.horizontalCenter
                            name: modelData.icon
                            size: 18
                            color: hover.containsMouse ? Theme.text : Theme.textDim
                        }
                        Text {
                            anchors.horizontalCenter: parent.horizontalCenter
                            text: modelData.label
                            color: Theme.videoTextDim
                            font.pixelSize: Theme.sizeCaption
                        }
                    }
                    HoverHandler { id: hover }
                    TapHandler {
                        onTapped: {
                            if (modelData.icon === "exit") root.exitClicked();
                            else if (modelData.icon === "sliders") root.settingsClicked();
                        }
                    }
                }
            }
        }
    }

    Text {
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.bottom
        anchors.bottomMargin: 104
        text: qsTr("Меню стрима: L1 + R1 + L3 + R3")
        color: Theme.alpha(Theme.videoText, 0.5)
        font.pixelSize: Theme.sizeCaption
    }
}
