import QtQuick
import QtQuick.Layouts
import VelaUI 1.0

Item {
    id: root
    property int step: 0
    signal finished()
    signal scanRequested()

    ColumnLayout {
        anchors.centerIn: parent
        width: 760
        spacing: Theme.spaceLg

        RowLayout {
            Layout.alignment: Qt.AlignHCenter
            spacing: 8
            Repeater {
                model: 3
                delegate: Rectangle {
                    required property int index
                    width: index === root.step ? 28 : 8
                    height: 8
                    radius: 4
                    color: index === root.step ? Theme.accent
                         : index < root.step ? Theme.alpha(Theme.accent, 0.5) : Theme.surfaceHi
                }
            }
        }

        Card {
            Layout.fillWidth: true
            padding: 40
            ColumnLayout {
                width: parent.width
                spacing: Theme.spaceMd

                Item {
                    Layout.alignment: Qt.AlignHCenter
                    Layout.preferredWidth: 180
                    Layout.preferredHeight: 180

                    Rectangle {
                        anchors.centerIn: parent
                        width: 160; height: 160; radius: 80
                        gradient: Gradient {
                            GradientStop { position: 0.0; color: Theme.alpha(Theme.accent, 0.22) }
                            GradientStop { position: 1.0; color: Theme.alpha(Theme.psBlue, 0.05) }
                        }
                        border.width: 1
                        border.color: Theme.alpha(Theme.accent, 0.25)
                    }
                    Rectangle {
                        anchors.centerIn: parent
                        width: 104; height: 104; radius: 34
                        gradient: Gradient {
                            GradientStop { position: 0.0; color: Theme.accent }
                            GradientStop { position: 1.0; color: Theme.psBlue }
                        }
                        Icon {
                            anchors.centerIn: parent
                            name: root.step === 0 ? "gamepad" : root.step === 1 ? "wifi" : "check"
                            size: 44
                            color: "#FFFFFF"
                        }
                    }
                }

                Text {
                    Layout.alignment: Qt.AlignHCenter
                    Layout.topMargin: Theme.spaceSm
                    text: root.step === 0 ? qsTr("Добро пожаловать в Vela")
                        : root.step === 1 ? qsTr("Найдите свою консоль")
                        : qsTr("Всё готово")
                    color: Theme.text
                    font.pixelSize: 30
                    font.weight: Font.DemiBold
                }

                Text {
                    Layout.alignment: Qt.AlignHCenter
                    Layout.preferredWidth: 520
                    horizontalAlignment: Text.AlignHCenter
                    wrapMode: Text.WordWrap
                    lineHeight: 1.35
                    text: root.step === 0
                        ? qsTr("Remote Play для PlayStation 5 и PlayStation 4. Подключение по локальной сети или через PSN — без проводов и лишних настроек.")
                        : root.step === 1
                        ? qsTr("Убедитесь, что консоль включена и находится в той же сети. Мы найдём её автоматически — или добавьте адрес вручную.")
                        : qsTr("Консоль добавлена. Можно запускать стрим: качество и задержку всегда можно изменить в настройках.")
                    color: Theme.textDim
                    font.pixelSize: Theme.sizeBody
                }

                // Результаты поиска
                ColumnLayout {
                    Layout.fillWidth: true
                    Layout.topMargin: Theme.spaceSm
                    visible: root.step === 1
                    spacing: 8

                    ColumnLayout {
                        Layout.fillWidth: true
                        spacing: 8
                        visible: App.discovery.busy
                        Repeater {
                            model: 2
                            delegate: Skeleton {
                                Layout.fillWidth: true
                                height: 62
                            }
                        }
                    }

                    Repeater {
                        model: App.consoles
                        delegate: Rectangle {
                            required property var entry
                            Layout.fillWidth: true
                            height: 62
                            radius: Theme.radiusMd
                            color: Theme.surfaceAlt
                            border.width: 1
                            border.color: Theme.strokeSoft
                            RowLayout {
                                anchors.fill: parent
                                anchors.margins: 12
                                spacing: 12
                                Rectangle {
                                    width: 38; height: 38; radius: 11
                                    color: Theme.accentSoft
                                    Icon { anchors.centerIn: parent; name: "monitor"; size: 19; color: Theme.accentHi }
                                }
                                Column {
                                    Layout.fillWidth: true
                                    spacing: 2
                                    Text { text: entry.name; color: Theme.text; font.pixelSize: Theme.sizeBody; font.weight: Font.Medium }
                                    Text {
                                        text: entry.modelName + " · " + (entry.address || qsTr("адрес не указан"))
                                        color: Theme.textFaint
                                        font.pixelSize: Theme.sizeCaption
                                    }
                                }
                                StatusChip {
                                    text: entry.demo ? qsTr("Демо") : (entry.status === "online" ? qsTr("В сети") : entry.status === "standby" ? qsTr("Спящий режим") : qsTr("Неизвестно"))
                                    tone: entry.demo ? "warn" : "success"
                                }
                            }
                        }
                    }

                    Rectangle {
                        Layout.fillWidth: true
                        height: 54
                        radius: Theme.radiusMd
                        color: activeFocus ? Theme.accentSoft : "transparent"
                        border.width: 1
                        border.color: activeFocus ? Theme.accent : Theme.stroke
                        activeFocusOnTab: true
                        Accessible.role: Accessible.Button
                        Accessible.name: qsTr("Найти консоли в сети")
                        Text {
                            anchors.centerIn: parent
                            text: App.discovery.busy ? qsTr("Отменить поиск") : qsTr("Найти консоли в сети")
                            color: App.discovery.busy ? Theme.accentHi : Theme.textDim
                            font.pixelSize: Theme.sizeSmall
                        }
                        TapHandler {
                            onTapped: App.discovery.busy ? App.cancelScan() : root.scanRequested()
                        }
                        Keys.onReturnPressed: App.discovery.busy ? App.cancelScan() : root.scanRequested()
                        Keys.onEnterPressed: App.discovery.busy ? App.cancelScan() : root.scanRequested()
                    }
                }

                Text {
                    Layout.fillWidth: true
                    visible: root.step === 1
                    text: App.discovery.status
                    color: Theme.textFaint
                    font.pixelSize: Theme.sizeCaption
                    horizontalAlignment: Text.AlignHCenter
                }

                Item { Layout.fillHeight: true; Layout.minimumHeight: 4 }

                RowLayout {
                    Layout.fillWidth: true
                    Layout.topMargin: Theme.spaceSm
                    AppButton {
                        visible: root.step > 0
                        text: qsTr("Назад")
                        icon: "chevronLeft"
                        variant: "ghost"
                        onClicked: root.step--
                    }
                    Item { Layout.fillWidth: true }
                    AppButton {
                        text: qsTr("Пропустить")
                        variant: "ghost"
                        onClicked: root.finished()
                    }
                    AppButton {
                        text: root.step === 2 ? qsTr("Перейти к консолям") : qsTr("Продолжить")
                        icon: root.step === 2 ? "check" : ""
                        variant: "primary"
                        onClicked: root.step === 2 ? root.finished() : root.step++
                    }
                }
            }
        }
    }
}
