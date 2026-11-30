import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import VelaUI 1.0

Dialog {
    id: root
    title: qsTr("Добавить консоль")
    modal: true
    anchors.centerIn: parent
    width: 460
    padding: Theme.spaceLg
    closePolicy: Popup.CloseOnEscape

    property string modelName: "PS5"

    background: Rectangle {
        color: Theme.surface
        radius: Theme.radiusLg
        border.width: 1
        border.color: Theme.stroke
    }

    contentItem: ColumnLayout {
        spacing: Theme.spaceMd
        Text {
            text: qsTr("Новая консоль")
            color: Theme.text
            font.pixelSize: Theme.sizeH2
            font.weight: Font.DemiBold
        }

        Text {
            text: qsTr("Введите название и адрес консоли. Адрес можно узнать в настройках PlayStation: «Система → Сведения о системе».")
            color: Theme.textDim
            font.pixelSize: Theme.sizeSmall
            wrapMode: Text.WordWrap
            Layout.fillWidth: true
        }

        TextField {
            id: nameField
            Layout.fillWidth: true
            placeholderText: qsTr("Название, например «Гостиная»")
            color: Theme.text
            placeholderTextColor: Theme.textFaint
            font.pixelSize: Theme.sizeBody
            background: Rectangle {
                radius: Theme.radiusSm
                color: Theme.surfaceAlt
                border.width: 1
                border.color: nameField.activeFocus ? Theme.accent : Theme.strokeSoft
            }
        }

        RowLayout {
            Layout.fillWidth: true
            spacing: Theme.spaceSm
            Repeater {
                model: [
                    { label: "PlayStation 5", value: "PS5" },
                    { label: "PlayStation 4", value: "PS4" }
                ]
                delegate: Rectangle {
                    required property var modelData
                    Layout.fillWidth: true
                    height: 38
                    radius: Theme.radiusSm
                    color: root.modelName === modelData.value ? Theme.accentSoft : Theme.surfaceAlt
                    border.width: 1
                    border.color: root.modelName === modelData.value ? Theme.accent : Theme.strokeSoft
                    Text {
                        anchors.centerIn: parent
                        text: modelData.label
                        color: Theme.text
                        font.pixelSize: Theme.sizeSmall + 1
                    }
                    TapHandler { onTapped: root.modelName = modelData.value }
                }
            }
        }

        TextField {
            id: chiakiField
            Layout.fillWidth: true
            placeholderText: qsTr("Имя консоли в chiaki-ng (если уже зарегистрирована)")
            color: Theme.text
            placeholderTextColor: Theme.textFaint
            font.pixelSize: Theme.sizeBody
            background: Rectangle {
                radius: Theme.radiusSm
                color: Theme.surfaceAlt
                border.width: 1
                border.color: chiakiField.activeFocus ? Theme.accent : Theme.strokeSoft
            }
        }

        TextField {
            id: addressField
            Layout.fillWidth: true
            placeholderText: qsTr("192.168.1.42")
            color: Theme.text
            placeholderTextColor: Theme.textFaint
            font.pixelSize: Theme.sizeBody
            background: Rectangle {
                radius: Theme.radiusSm
                color: Theme.surfaceAlt
                border.width: 1
                border.color: addressField.activeFocus ? Theme.accent : Theme.strokeSoft
            }
        }

        RowLayout {
            Layout.fillWidth: true
            Layout.topMargin: Theme.spaceSm
            Item { Layout.fillWidth: true }
            AppButton {
                text: qsTr("Отмена")
                variant: "ghost"
                onClicked: root.close()
            }
            AppButton {
                text: qsTr("Добавить")
                variant: "primary"
                onClicked: {
                    if (App.addConsole(nameField.text, root.modelName, addressField.text, chiakiField.text)) {
                        nameField.text = "";
                        addressField.text = "";
                        chiakiField.text = "";
                        root.close();
                    }
                }
            }
        }
    }
}
