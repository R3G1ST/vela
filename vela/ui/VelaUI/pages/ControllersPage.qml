import QtQuick
import QtQuick.Layouts
import VelaUI 1.0

Item {
    id: root
    signal backRequested()

    readonly property var buttons: [
        { key: "✕", name: qsTr("Крест"), action: qsTr("Подтверждение") },
        { key: "○", name: qsTr("Круг"), action: qsTr("Отмена, назад") },
        { key: "□", name: qsTr("Квадрат"), action: qsTr("Действие в игре") },
        { key: "△", name: qsTr("Треугольник"), action: qsTr("Меню") },
        { key: "L1", name: "L1", action: qsTr("Верхний левый триггер") },
        { key: "R1", name: "R1", action: qsTr("Верхний правый триггер") },
        { key: "L2", name: "L2", action: qsTr("Нижний левый триггер") },
        { key: "R2", name: "R2", action: qsTr("Нижний правый триггер") },
        { key: "L3", name: "L3", action: qsTr("Нажатие левого стика") },
        { key: "R3", name: "R3", action: qsTr("Нажатие правого стика") },
        { key: "≡", name: "Options", action: qsTr("Пауза, меню игры") },
        { key: "▣", name: "Touchpad", action: qsTr("Тачпад") }
    ]

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: Theme.spaceXl
        spacing: Theme.spaceLg

        RowLayout {
            Layout.fillWidth: true
            Column {
                spacing: 4
                Text {
                    text: qsTr("Контроллеры")
                    color: Theme.text
                    font.pixelSize: Theme.sizeDisplay
                    font.weight: Font.DemiBold
                }
                Text {
                    text: qsTr("Раскладка берётся из chiaki-ng и профиля ядра")
                    color: Theme.textDim
                    font.pixelSize: Theme.sizeBody
                }
            }
            Item { Layout.fillWidth: true }
            AppButton {
                text: qsTr("Назад")
                icon: "chevronLeft"
                compact: true
                variant: "ghost"
                onClicked: root.backRequested()
            }
        }

        RowLayout {
            Layout.fillWidth: true
            Layout.fillHeight: true
            Layout.alignment: Qt.AlignTop
            spacing: Theme.spaceLg

            Card {
                Layout.fillWidth: true
                Layout.preferredWidth: 460
                padding: Theme.spaceLg
                ColumnLayout {
                    width: parent.width
                    spacing: Theme.spaceMd

                    Text {
                        text: qsTr("Раскладка из chiaki-ng")
                        color: Theme.text
                        font.pixelSize: Theme.sizeH2
                        font.weight: Font.DemiBold
                    }
                    Text {
                        Layout.fillWidth: true
                        text: App.controllers.summary
                        color: Theme.textDim
                        font.pixelSize: Theme.sizeSmall
                        wrapMode: Text.WordWrap
                    }
                    Text {
                        visible: App.controllers.ids !== ""
                        Layout.fillWidth: true
                        text: App.controllers.ids
                        color: Theme.textFaint
                        font.pixelSize: Theme.sizeSmall
                        wrapMode: Text.WordWrap
                    }

                    Row {
                        spacing: Theme.spaceSm
                        AppButton {
                            text: qsTr("Обновить")
                            icon: "refresh"
                            compact: true
                            onClicked: App.controllers.refresh()
                        }
                        AppButton {
                            text: qsTr("Открыть конфигурацию")
                            icon: "exit"
                            compact: true
                            enabled: App.controllers.hasConfig
                            onClicked: App.controllers.openConfigFolder()
                        }
                    }

                    Rectangle { Layout.fillWidth: true; height: 1; color: Theme.strokeSoft }

                    Text {
                        Layout.fillWidth: true
                        text: qsTr("Изменить назначение кнопок можно в chiaki-ng (Settings → Controllers) или через Steam Input. Vela запускает ядро с вашим профилем.")
                        color: Theme.textFaint
                        font.pixelSize: Theme.sizeSmall
                        wrapMode: Text.WordWrap
                        lineHeight: 1.3
                    }
                }
            }

            Card {
                Layout.fillWidth: true
                padding: Theme.spaceLg
                ColumnLayout {
                    width: parent.width
                    spacing: 6

                    Text {
                        text: qsTr("Кнопки по умолчанию")
                        color: Theme.text
                        font.pixelSize: Theme.sizeH2
                        font.weight: Font.DemiBold
                        Layout.bottomMargin: Theme.spaceXs
                    }

                    Repeater {
                        model: root.buttons
                        delegate: RowLayout {
                            required property var modelData
                            Layout.fillWidth: true
                            spacing: Theme.spaceMd

                            Text {
                                text: modelData.key
                                color: Theme.accentHi
                                font.pixelSize: Theme.sizeSmall
                                font.weight: Font.DemiBold
                                Layout.preferredWidth: 54
                            }
                            Text {
                                text: modelData.name
                                color: Theme.text
                                font.pixelSize: Theme.sizeSmall
                                Layout.preferredWidth: 120
                            }
                            Text {
                                text: modelData.action
                                color: Theme.textDim
                                font.pixelSize: Theme.sizeSmall
                                Layout.fillWidth: true
                                elide: Text.ElideRight
                            }
                        }
                    }
                }
            }
        }
    }
}
