import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import SenorUI 1.0

Item {
    id: root
    signal backRequested()

    readonly property var levels: [
        { key: "all", label: qsTr("Все") },
        { key: "INFO", label: "INFO" },
        { key: "WARNING", label: "WARNING" },
        { key: "ERROR", label: "ERROR" }
    ]

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: Theme.spaceXl
        spacing: Theme.spaceLg

        RowLayout {
            Layout.fillWidth: true
            spacing: Theme.spaceMd

            Column {
                spacing: 4
                Text {
                    text: qsTr("Логи")
                    color: Theme.text
                    font.pixelSize: Theme.sizeDisplay
                    font.weight: Font.DemiBold
                }
                Text {
                    text: App.logs.path
                    color: Theme.textFaint
                    font.pixelSize: Theme.sizeSmall
                    elide: Text.ElideMiddle
                    width: 620
                }
            }

            Item { Layout.fillWidth: true }

            AppButton {
                text: qsTr("Обновить")
                icon: "refresh"
                compact: true
                onClicked: App.logs.refresh()
            }
            AppButton {
                text: qsTr("Открыть папку")
                icon: "exit"
                compact: true
                onClicked: App.logs.openFolder()
            }
            AppButton {
                text: qsTr("Очистить")
                icon: "trash"
                compact: true
                variant: "ghost"
                onClicked: clearDialog.open()
            }
            AppButton {
                text: qsTr("Назад")
                icon: "chevronLeft"
                compact: true
                variant: "ghost"
                onClicked: root.backRequested()
            }
        }

        // Фильтры
        RowLayout {
            Layout.fillWidth: true
            spacing: Theme.spaceSm

            SearchField {
                Layout.preferredWidth: 320
                placeholderText: qsTr("Фильтр по тексту")
                onTextChanged: App.logs.filterText = text
            }

            Repeater {
                model: root.levels
                delegate: Rectangle {
                    required property var modelData
                    Layout.preferredWidth: levelLabel.implicitWidth + 26
                    height: 34
                    radius: 17
                    color: App.logs.level === modelData.key ? Theme.accentSoft
                         : (levelHover.containsMouse ? Theme.surfaceAlt : Theme.surface)
                    border.width: 1
                    border.color: activeFocus ? Theme.accentHi
                                : App.logs.level === modelData.key ? Theme.accent : Theme.strokeSoft
                    activeFocusOnTab: true
                    Accessible.role: Accessible.RadioButton
                    Accessible.name: modelData.label
                    Accessible.checked: App.logs.level === modelData.key
                    Accessible.onPressAction: App.logs.level = modelData.key
                    Text {
                        id: levelLabel
                        anchors.centerIn: parent
                        text: modelData.label
                        color: App.logs.level === modelData.key ? Theme.text : Theme.textDim
                        font.pixelSize: Theme.sizeSmall
                    }
                    HoverHandler { id: levelHover }
                    TapHandler { onTapped: App.logs.level = modelData.key }
                    Keys.onReturnPressed: App.logs.level = modelData.key
                    Keys.onEnterPressed: App.logs.level = modelData.key
                    Keys.onSpacePressed: App.logs.level = modelData.key
                }
            }

            Item { Layout.fillWidth: true }

            Text {
                text: qsTr("Строк: %1 из %2").arg(App.logs.lineCount).arg(App.logs.totalLines)
                color: Theme.textFaint
                font.pixelSize: Theme.sizeSmall
            }
        }

        // Содержимое лога
        Rectangle {
            Layout.fillWidth: true
            Layout.fillHeight: true
            radius: Theme.radiusLg
            color: Theme.logBg
            border.width: 1
            border.color: Theme.strokeSoft
            clip: true

            ScrollView {
                anchors.fill: parent
                anchors.margins: Theme.spaceMd
                clip: true

                TextArea {
                    id: logView
                    text: App.logs.content
                    readOnly: true
                    selectByMouse: true
                    color: Theme.textDim
                    font.pixelSize: 12
                    font.family: "Menlo"
                    wrapMode: TextEdit.WrapAnywhere
                    background: null
                }
            }
        }
    }

    Timer {
        interval: 2000
        running: true
        repeat: true
        onTriggered: App.logs.refresh()
    }

    Dialog {
        id: clearDialog
        title: qsTr("Очистить логи")
        modal: true
        anchors.centerIn: parent
        width: 420
        padding: Theme.spaceLg
        background: Rectangle {
            color: Theme.surface
            radius: Theme.radiusLg
            border.width: 1
            border.color: Theme.stroke
        }
        contentItem: ColumnLayout {
            spacing: Theme.spaceMd
            Text {
                text: qsTr("Удалить все записи лога?")
                color: Theme.text
                font.pixelSize: Theme.sizeH2
                font.weight: Font.DemiBold
            }
            Text {
                Layout.fillWidth: true
                wrapMode: Text.WordWrap
                text: qsTr("Это не повлияет на работу приложения, но затруднит диагностику прошлых проблем.")
                color: Theme.textDim
                font.pixelSize: Theme.sizeSmall
            }
            RowLayout {
                Layout.fillWidth: true
                Item { Layout.fillWidth: true }
                AppButton { text: qsTr("Отмена"); variant: "ghost"; onClicked: clearDialog.close() }
                AppButton {
                    text: qsTr("Очистить")
                    variant: "danger"
                    onClicked: {
                        App.logs.clear();
                        clearDialog.close();
                    }
                }
            }
        }
    }
}
