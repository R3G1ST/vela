import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import VelaUI 1.0

Item {
    id: root
    signal connectClicked()
    signal wakeClicked()
    signal settingsClicked()
    signal addClicked()
    signal psnClicked()
    signal logsClicked()
    signal controllersClicked()
    signal editClicked()

    readonly property var current: App.consoles.current
    property string networkInfo: ""

    function showNetworkReport(text) {
        networkInfo = text;
        diagnosticsDialog.open();
    }

    function statusText(status) {
        if (status === "online") return qsTr("В сети");
        if (status === "standby") return qsTr("Спящий режим");
        if (status === "offline") return qsTr("Не в сети");
        return qsTr("Неизвестно");
    }
    readonly property bool hasCurrent: App.consoles.currentIndex >= 0

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: Theme.spaceXl
        spacing: Theme.spaceLg

        // --- Заголовок -----------------------------------------------------
        RowLayout {
            Layout.fillWidth: true
            spacing: Theme.spaceMd

            Column {
                spacing: 4
                Text {
                    text: qsTr("Мои консоли")
                    color: Theme.text
                    font.pixelSize: Theme.sizeDisplay
                    font.weight: Font.DemiBold
                }
                Text {
                    text: qsTr("Remote Play для PlayStation 5 и PlayStation 4")
                    color: Theme.textDim
                    font.pixelSize: Theme.sizeBody
                }
            }

            Item { Layout.fillWidth: true }

            SearchField {
                Layout.preferredWidth: 220
                placeholderText: qsTr("Найти консоль")
            }

            AppButton {
                text: qsTr("Добавить консоль")
                icon: "plus"
                variant: "primary"
                onClicked: root.addClicked()
            }
        }

        // --- Переключатель консолей ---------------------------------------
        RowLayout {
            Layout.fillWidth: true
            spacing: Theme.spaceSm
            visible: App.consoles.count > 0

            Repeater {
                model: App.consoles
                delegate: Rectangle {
                    id: chip
                    required property var entry
                    required property int index
                    readonly property bool active: App.consoles.currentIndex === index
                    Layout.preferredWidth: chipRow.implicitWidth + 28
                    height: 40
                    radius: 20
                    color: active ? Theme.accentSoft
                         : hover.containsMouse ? Theme.surfaceAlt : Theme.surface
                    border.width: 1
                    border.color: activeFocus ? Theme.accent : (active ? Theme.accent : Theme.strokeSoft)
                    activeFocusOnTab: true
                    Accessible.role: Accessible.Button
                    Accessible.name: entry.name
                    Accessible.onPressAction: App.selectConsole(index)

                    Row {
                        id: chipRow
                        anchors.centerIn: parent
                        spacing: 8
                        Rectangle {
                            width: 7; height: 7; radius: 4
                            anchors.verticalCenter: parent.verticalCenter
                            color: entry.status === "online" ? Theme.success
                                 : entry.status === "standby" ? Theme.warn : Theme.textFaint
                        }
                        Text {
                            text: entry.name
                            color: active ? Theme.text : Theme.textDim
                            font.pixelSize: Theme.sizeSmall + 1
                            anchors.verticalCenter: parent.verticalCenter
                        }
                    }
                    HoverHandler { id: hover }
                    TapHandler { onTapped: App.selectConsole(index) }
                    Keys.onReturnPressed: App.selectConsole(index)
                    Keys.onEnterPressed: App.selectConsole(index)
                    Keys.onSpacePressed: App.selectConsole(index)
                }
            }

            Item { Layout.fillWidth: true }

            AppButton {
                text: App.discovery.busy ? qsTr("Отменить") : qsTr("Найти консоли")
                icon: App.discovery.busy ? "exit" : "wifi"
                compact: true
                onClicked: App.discovery.busy ? App.cancelScan() : App.scan()
            }
        }

        // --- Основная зона --------------------------------------------------
        RowLayout {
            Layout.fillWidth: true
            Layout.fillHeight: true
            spacing: Theme.spaceLg

            // Hero-карточка выбранной консоли
            Rectangle {
                Layout.fillWidth: true
                Layout.preferredWidth: 640
                Layout.fillHeight: true
                radius: Theme.radiusLg
                color: Theme.heroBase
                border.width: 1
                border.color: Theme.strokeSoft
                clip: true

                Rectangle {
                    anchors.fill: parent
                    radius: Theme.radiusLg
                    gradient: Gradient {
                        GradientStop { position: 0.0; color: Theme.heroTop }
                        GradientStop { position: 0.55; color: Theme.heroBase }
                        GradientStop { position: 1.0; color: Theme.heroBottom }
                    }
                    clip: true

                    Rectangle {
                        width: 420; height: 420; radius: 210
                        x: parent.width - 210
                        y: -160
                        color: Theme.alpha(Theme.accent, 0.16)
                    }
                    Rectangle {
                        width: 240; height: 240; radius: 120
                        x: parent.width - 330
                        y: 120
                        color: Theme.alpha(Theme.psBlue, 0.10)
                    }

                    Icon {
                        name: "monitor"
                        size: 300
                        color: Theme.alpha(Theme.text, 0.05)
                        x: parent.width * 0.58
                        y: parent.height * 0.16
                    }

                    Row {
                        anchors.left: parent.left
                        anchors.top: parent.top
                        anchors.margins: Theme.spaceXl
                        spacing: 8
                        Repeater {
                            model: ["Zero-copy", "HDR", "Vulkan"]
                            delegate: Rectangle {
                                required property string modelData
                                width: chipLabel.implicitWidth + 20
                                height: 26
                                radius: 13
                                color: Theme.alpha(Theme.text, 0.05)
                                border.width: 1
                                border.color: Theme.alpha(Theme.text, 0.10)
                                Text {
                                    id: chipLabel
                                    anchors.centerIn: parent
                                    text: modelData
                                    color: Theme.alpha(Theme.text, 0.62)
                                    font.pixelSize: Theme.sizeCaption
                                }
                            }
                        }
                    }

                    Column {
                        anchors.left: parent.left
                        anchors.bottom: parent.bottom
                        anchors.margins: Theme.spaceXl
                        spacing: Theme.spaceSm
                        visible: root.hasCurrent

                        StatusChip {
                            readonly property bool hasAddress: root.current && root.current.address !== ""
                            text: !root.current ? ""
                                : hasAddress ? root.statusText(root.current.status)
                                : qsTr("Адрес не указан")
                            tone: !hasAddress ? "muted"
                                : root.current.status === "online" ? "success"
                                : root.current.status === "standby" ? "warn" : "muted"
                        }

                        Text {
                            text: root.current ? root.current.name : ""
                            color: Theme.text
                            font.pixelSize: 40
                            font.weight: Font.DemiBold
                        }

                        Text {
                            text: root.current
                                ? (root.current.modelName + " · " + (root.current.address || qsTr("адрес не указан")))
                                : ""
                            color: Theme.textDim
                            font.pixelSize: Theme.sizeBody
                        }

                        Row {
                            spacing: Theme.spaceSm
                            AppButton {
                                text: qsTr("Играть")
                                icon: "play"
                                variant: "primary"
                                onClicked: root.connectClicked()
                            }
                            AppButton {
                                text: qsTr("Разбудить")
                                icon: "power"
                                visible: !root.current || root.current.status !== "online"
                                onClicked: App.wakeConsole(App.consoles.currentIndex)
                            }
                            AppButton {
                                text: qsTr("Настройки стрима")
                                icon: "sliders"
                                onClicked: root.settingsClicked()
                            }
                            IconButton {
                                icon: "keyboard"
                                tip: qsTr("Изменить консоль")
                                implicitWidth: 38
                                implicitHeight: 38
                                onClicked: root.editClicked()
                            }
                        }
                    }

                    // Пустое состояние
                    Column {
                        anchors.centerIn: parent
                        spacing: Theme.spaceMd
                        visible: !root.hasCurrent
                        width: 420

                        Text {
                            anchors.horizontalCenter: parent.horizontalCenter
                            text: qsTr("Пока нет консолей")
                            color: Theme.text
                            font.pixelSize: Theme.sizeTitle
                            font.weight: Font.DemiBold
                        }
                        Text {
                            width: parent.width
                            horizontalAlignment: Text.AlignHCenter
                            wrapMode: Text.WordWrap
                            text: qsTr("Добавьте PlayStation вручную или найдите её в локальной сети.")
                            color: Theme.textDim
                            font.pixelSize: Theme.sizeBody
                        }
                        Row {
                            anchors.horizontalCenter: parent.horizontalCenter
                            spacing: Theme.spaceSm
                            AppButton {
                                text: App.discovery.busy ? qsTr("Отменить поиск") : qsTr("Найти консоль")
                                icon: App.discovery.busy ? "exit" : "wifi"
                                variant: "primary"
                                onClicked: App.discovery.busy ? App.cancelScan() : App.scan()
                            }
                            AppButton {
                                text: qsTr("Добавить вручную")
                                icon: "plus"
                                onClicked: root.addClicked()
                            }
                        }
                    }

                    // Статистика последней сессии
                    Rectangle {
                        visible: root.hasCurrent
                        anchors.right: parent.right
                        anchors.top: parent.top
                        anchors.margins: Theme.spaceLg
                        width: 168; height: 84
                        radius: Theme.radiusMd
                        color: Theme.alpha(Theme.bg, 0.6)
                        border.width: 1
                        border.color: Theme.strokeSoft

                        Column {
                            anchors.centerIn: parent
                            spacing: 2
                            Text {
                                anchors.horizontalCenter: parent.horizontalCenter
                                text: qsTr("Настройки стрима")
                                color: Theme.textFaint
                                font.pixelSize: Theme.sizeCaption
                            }
                            Text {
                                anchors.horizontalCenter: parent.horizontalCenter
                                text: App.settings.resolution.replace("x", " × ") + " · " + App.settings.fps + " FPS"
                                color: Theme.text
                                font.pixelSize: Theme.sizeSmall + 2
                                font.weight: Font.DemiBold
                            }
                            Text {
                                anchors.horizontalCenter: parent.horizontalCenter
                                text: App.settings.bitrate + qsTr(" Мбит/с")
                                color: Theme.success
                                font.pixelSize: Theme.sizeCaption
                            }
                        }
                    }
                }
            }

            // Правая колонка
            ColumnLayout {
                Layout.preferredWidth: 330
                spacing: Theme.spaceLg

                Card {
                    Layout.fillWidth: true
                    padding: Theme.spaceLg
                    ColumnLayout {
                        width: parent.width
                        spacing: Theme.spaceSm

                        RowLayout {
                            Layout.fillWidth: true
                            Text {
                                text: qsTr("Аккаунт PSN")
                                color: Theme.text
                                font.pixelSize: Theme.sizeH2
                                font.weight: Font.DemiBold
                            }
                            Item { Layout.fillWidth: true }
                            IconButton {
                                icon: "plus"
                                tip: qsTr("Импорт из chiaki-ng")
                                implicitWidth: 34
                                implicitHeight: 34
                                onClicked: App.importPsnFromChiaki()
                            }
                        }

                        Row {
                            spacing: 8
                            StatusChip {
                                text: App.psn.hasToken ? qsTr("Подключено") : qsTr("Не подключено")
                                tone: App.psn.hasToken ? "success" : "muted"
                            }
                            StatusChip {
                                text: App.psn.hasToken ? App.psn.statusLabel : qsTr("Добавьте токен")
                                tone: "muted"
                            }
                        }

                        Text {
                            Layout.fillWidth: true
                            text: qsTr("Автоматическая регистрация и игра вне домашней сети без проброса портов.")
                            color: Theme.textDim
                            font.pixelSize: Theme.sizeSmall
                            wrapMode: Text.WordWrap
                            lineHeight: 1.3
                        }

                        AppButton {
                            Layout.fillWidth: true
                            text: qsTr("Управление аккаунтом")
                            icon: "user"
                            onClicked: root.psnClicked()
                        }
                    }
                }

                Card {
                    Layout.fillWidth: true
                    padding: Theme.spaceLg
                    ColumnLayout {
                        width: parent.width
                        spacing: 10

                        Text {
                            text: qsTr("Быстрые действия")
                            color: Theme.text
                            font.pixelSize: Theme.sizeH2
                            font.weight: Font.DemiBold
                        }

                        Repeater {
                            model: [
                                { icon: "wifi",  label: qsTr("Проверить сеть"),     hint: qsTr("NAT, PSN, задержка") },
                                { icon: "shield", label: qsTr("Диагностика"),        hint: qsTr("Среда и конфигурация") },
                                { icon: "gamepad", label: qsTr("Раскладка контроллера"), hint: qsTr("Кнопки и сенсор") },
                                { icon: "info", label: qsTr("Логи"), hint: qsTr("Ошибки и диагностика") }
                            ]
                            delegate: Rectangle {
                                required property var modelData
                                required property int index
                                Layout.fillWidth: true
                                height: 52
                                radius: Theme.radiusMd
                                color: activeFocus ? Theme.accentSoft
                                     : hover.containsMouse ? Theme.surfaceAlt : "transparent"
                                activeFocusOnTab: true
                                Accessible.role: Accessible.Button
                                Accessible.name: modelData.label
                                Accessible.onPressAction: triggerAction()

                                Row {
                                    anchors.left: parent.left
                                    anchors.leftMargin: 10
                                    anchors.verticalCenter: parent.verticalCenter
                                    spacing: 12
                                    Rectangle {
                                        width: 32; height: 32; radius: 10
                                        color: Theme.surfaceHi
                                        Icon {
                                            anchors.centerIn: parent
                                            name: modelData.icon
                                            size: 17
                                            color: Theme.accentHi
                                        }
                                    }
                                    Column {
                                        anchors.verticalCenter: parent.verticalCenter
                                        spacing: 1
                                        Text { text: modelData.label; color: Theme.text; font.pixelSize: Theme.sizeSmall + 1 }
                                        Text { text: modelData.hint; color: Theme.textFaint; font.pixelSize: Theme.sizeCaption }
                                    }
                                }
                                HoverHandler { id: hover }
                                Keys.onReturnPressed: triggerAction()
                                Keys.onEnterPressed: triggerAction()
                                Keys.onSpacePressed: triggerAction()
                                function triggerAction() {
                                    if (index === 0) {
                                        root.networkInfo = App.networkReport();
                                        diagnosticsDialog.open();
                                    } else if (index === 1) {
                                        root.networkInfo = "";
                                        diagnosticsDialog.open();
                                    } else if (index === 3) {
                                        root.logsClicked();
                                    }
                                }
                                TapHandler {
                                    onTapped: {
                                        if (index === 0) {
                                            root.networkInfo = App.networkReport();
                                            diagnosticsDialog.open();
                                        } else if (index === 1) {
                                            root.networkInfo = "";
                                            diagnosticsDialog.open();
                                        } else if (index === 2) {
                                            root.controllersClicked();
                                        } else if (index === 3) {
                                            root.logsClicked();
                                        }
                                    }
                                }
                            }
                        }
                    }
                }

                Item { Layout.fillHeight: true }
            }
        }

        // --- Нижняя строка --------------------------------------------------
        RowLayout {
            Layout.fillWidth: true
            GamepadHints { }
            Item { Layout.fillWidth: true }
            Text {
                text: qsTr("Vela %1 · Remote Play").arg(App.version)
                color: Theme.textFaint
                font.pixelSize: Theme.sizeCaption
            }
        }
    }

    Dialog {
        id: diagnosticsDialog
        title: qsTr("Диагностика")
        modal: true
        anchors.centerIn: parent
        width: 620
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
                text: qsTr("Сведения о среде")
                color: Theme.text
                font.pixelSize: Theme.sizeH2
                font.weight: Font.DemiBold
            }
            TextArea {
                text: root.networkInfo !== "" ? root.networkInfo : App.diagnostics.report
                readOnly: true
                color: Theme.textDim
                font.pixelSize: Theme.sizeSmall
                wrapMode: TextEdit.WrapAnywhere
                Layout.fillWidth: true
                Layout.preferredHeight: 240
                background: Rectangle {
                    color: Theme.surfaceAlt
                    radius: Theme.radiusSm
                    border.width: 1
                    border.color: Theme.strokeSoft
                }
            }
            RowLayout {
                Layout.fillWidth: true
                Item { Layout.fillWidth: true }
                AppButton { text: qsTr("Логи"); icon: "info"; variant: "ghost"; onClicked: { diagnosticsDialog.close(); root.logsClicked(); } }
                AppButton {
                    text: qsTr("Проверить сеть")
                    icon: "wifi"
                    variant: "ghost"
                    onClicked: root.networkInfo = App.networkReport()
                }
                AppButton {
                    text: qsTr("Настройки сети")
                    icon: "wifi"
                    variant: "ghost"
                    onClicked: { App.openLocalNetworkSettings(); diagnosticsDialog.close(); }
                }
                AppButton {
                    text: qsTr("Экспорт отчёта")
                    icon: "exit"
                    variant: "primary"
                    onClicked: { App.exportDiagnostics(); diagnosticsDialog.close(); }
                }
                AppButton { text: qsTr("Закрыть"); variant: "ghost"; onClicked: diagnosticsDialog.close() }
            }
        }
    }
}
