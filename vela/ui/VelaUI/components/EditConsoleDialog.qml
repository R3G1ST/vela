import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import VelaUI 1.0

Dialog {
    id: root
    title: qsTr("Изменить консоль")
    modal: true
    anchors.centerIn: parent
    width: 460
    padding: Theme.spaceLg
    closePolicy: Popup.CloseOnEscape

    background: Rectangle {
        color: Theme.surface
        radius: Theme.radiusLg
        border.width: 1
        border.color: Theme.stroke
    }

    function load() {
        const item = App.consoles.current;
        if (!item)
            return;
        nameField.text = item.name;
        addressField.text = item.address;
        chiakiField.text = item.chiakiName;
    }

    contentItem: ColumnLayout {
        spacing: Theme.spaceMd

        Text {
            text: qsTr("Параметры консоли")
            color: Theme.text
            font.pixelSize: Theme.sizeH2
            font.weight: Font.DemiBold
        }

        Text {
            Layout.fillWidth: true
            wrapMode: Text.WordWrap
            text: qsTr("Адрес можно оставить пустым — Vela подставит его после поиска по MAC.")
            color: Theme.textDim
            font.pixelSize: Theme.sizeSmall
        }

        TextField {
            id: nameField
            Layout.fillWidth: true
            placeholderText: qsTr("Название")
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

        TextField {
            id: addressField
            Layout.fillWidth: true
            placeholderText: qsTr("IP-адрес, например 192.168.1.42")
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

        TextField {
            id: chiakiField
            Layout.fillWidth: true
            placeholderText: qsTr("Имя в chiaki-ng")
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
                text: qsTr("Сохранить")
                variant: "primary"
                onClicked: {
                    if (App.editConsole(App.consoles.currentIndex, nameField.text, addressField.text, chiakiField.text))
                        root.close();
                }
            }
        }
    }
}
