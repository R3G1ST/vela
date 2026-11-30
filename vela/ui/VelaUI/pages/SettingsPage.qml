import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import VelaUI 1.0

Item {
    id: root
    property int categoryIndex: 0
    property string query: ""
    signal done()
    signal logsRequested()
    signal controllersRequested()

    readonly property var searchIndex: [
        { cat: 0, title: qsTr("Язык интерфейса"), hint: qsTr("Общие") },
        { cat: 0, title: qsTr("Оформление"), hint: qsTr("Общие") },
        { cat: 0, title: qsTr("Профиль настроек"), hint: qsTr("Общие") },
        { cat: 0, title: qsTr("Анимации интерфейса"), hint: qsTr("Общие") },
        { cat: 0, title: qsTr("Проверить обновления"), hint: qsTr("Общие") },
        { cat: 0, title: qsTr("Документация"), hint: qsTr("Общие") },
        { cat: 0, title: qsTr("Качество стрима"), hint: qsTr("Общие") },
        { cat: 1, title: qsTr("Битрейт"), hint: qsTr("Видео") },
        { cat: 1, title: qsTr("Разрешение"), hint: qsTr("Видео") },
        { cat: 1, title: qsTr("Частота кадров"), hint: qsTr("Видео") },
        { cat: 1, title: qsTr("HDR"), hint: qsTr("Видео") },
        { cat: 1, title: qsTr("Кодек видео"), hint: qsTr("Видео") },
        { cat: 2, title: qsTr("Zero-copy"), hint: qsTr("Поток") },
        { cat: 2, title: qsTr("Графический бэкенд"), hint: qsTr("Поток") },
        { cat: 2, title: qsTr("Вертикальная синхронизация"), hint: qsTr("Поток") },
        { cat: 2, title: qsTr("Статистика во время игры"), hint: qsTr("Поток") },
        { cat: 2, title: qsTr("Ядро chiaki-ng"), hint: qsTr("Поток") },
        { cat: 2, title: qsTr("Версия chiaki-ng"), hint: qsTr("Поток") },
        { cat: 2, title: qsTr("Профиль chiaki-ng"), hint: qsTr("Поток") },
        { cat: 2, title: qsTr("Полный экран при стриме"), hint: qsTr("Поток") },
        { cat: 2, title: qsTr("Импорт из chiaki-ng"), hint: qsTr("Поток") },
        { cat: 4, title: qsTr("Консоли"), hint: qsTr("Раздел") },
        { cat: 5, title: qsTr("Клавиши"), hint: qsTr("Раздел") },
        { cat: 6, title: qsTr("Контроллеры"), hint: qsTr("Раздел") },
        { cat: 7, title: qsTr("Удалённая игра"), hint: qsTr("Раздел") },
        { cat: 8, title: qsTr("Логи"), hint: qsTr("Раздел") }
    ]

    function filtered() {
        const q = root.query.trim().toLowerCase();
        if (q === "") return [];
        return root.searchIndex.filter((item) =>
            item.title.toLowerCase().indexOf(q) >= 0 ||
            item.hint.toLowerCase().indexOf(q) >= 0);
    }

    function openResult(cat) {
        root.categoryIndex = cat;
        root.query = "";
        searchField.text = "";
    }

    readonly property var categories: [
        { icon: "sliders", name: qsTr("Общие") },
        { icon: "monitor", name: qsTr("Видео") },
        { icon: "play",    name: qsTr("Поток") },
        { icon: "volume",  name: qsTr("Аудио и Wi-Fi") },
        { icon: "gamepad", name: qsTr("Консоли") },
        { icon: "keyboard",name: qsTr("Клавиши") },
        { icon: "gamepad", name: qsTr("Контроллеры") },
        { icon: "wifi",    name: qsTr("Удалённая игра") },
        { icon: "info",    name: qsTr("Дополнительно") }
    ]

    readonly property var presets: [
        { key: "quality",  title: qsTr("Качество"), sub: qsTr("1080p · 60 FPS · 60 Мбит/с"), bitrate: 60, resolution: "1920x1080", fps: 60 },
        { key: "balanced", title: qsTr("Баланс"),   sub: qsTr("1080p · 60 FPS · 35 Мбит/с"), bitrate: 35, resolution: "1920x1080", fps: 60 },
        { key: "latency",  title: qsTr("Задержка"), sub: qsTr("720p · 60 FPS · 20 Мбит/с"),  bitrate: 20, resolution: "1280x720",  fps: 60 }
    ]

    function applyPreset(index) {
        const p = presets[index];
        App.settings.preset = p.key;
        App.settings.bitrate = p.bitrate;
        App.settings.resolution = p.resolution;
        App.settings.fps = p.fps;
    }

    function presetIndexOf(key) {
        for (let i = 0; i < presets.length; ++i)
            if (presets[i].key === key) return i;
        return 1;
    }

    RowLayout {
        anchors.fill: parent
        spacing: 0

        // --- Sidebar --------------------------------------------------------
        Rectangle {
            Layout.preferredWidth: 250
            Layout.fillHeight: true
            color: Theme.bgSoft

            Rectangle {
                width: 1; height: parent.height
                anchors.right: parent.right
                color: Theme.strokeSoft
            }

            ColumnLayout {
                anchors.fill: parent
                anchors.margins: Theme.spaceLg
                spacing: 4

                Text {
                    text: qsTr("Настройки")
                    color: Theme.text
                    font.pixelSize: Theme.sizeTitle
                    font.weight: Font.DemiBold
                    Layout.bottomMargin: Theme.spaceSm
                }

                Repeater {
                    model: root.categories
                    delegate: Rectangle {
                        required property var modelData
                        required property int index
                        Layout.fillWidth: true
                        height: 40
                        radius: Theme.radiusSm
                        color: root.categoryIndex === index ? Theme.accentSoft
                               : (catHover.containsMouse ? Theme.surfaceAlt : "transparent")

                        Row {
                            anchors.left: parent.left
                            anchors.leftMargin: 12
                            anchors.verticalCenter: parent.verticalCenter
                            spacing: 10
                            Icon {
                                name: modelData.icon
                                size: 16
                                color: root.categoryIndex === index ? Theme.accentHi : Theme.textDim
                                anchors.verticalCenter: parent.verticalCenter
                            }
                            Text {
                                text: modelData.name
                                color: root.categoryIndex === index ? Theme.text : Theme.textDim
                                font.pixelSize: Theme.sizeBody
                                anchors.verticalCenter: parent.verticalCenter
                            }
                        }

                        HoverHandler { id: catHover }
                        TapHandler { onTapped: root.categoryIndex = index }
                    }
                }

                Item { Layout.fillHeight: true }

                Rectangle {
                    Layout.fillWidth: true
                    height: 56
                    radius: Theme.radiusMd
                    color: Theme.surface
                    border.width: 1
                    border.color: Theme.strokeSoft
                    Row {
                        anchors.centerIn: parent
                        spacing: 8
                        Icon { name: "info"; size: 15; color: Theme.textFaint; anchors.verticalCenter: parent.verticalCenter }
                        Text {
                            text: qsTr("Версия %1").arg(App.version)
                            color: Theme.textFaint
                            font.pixelSize: Theme.sizeCaption
                            anchors.verticalCenter: parent.verticalCenter
                        }
                    }
                }
            }
        }

        // --- Content --------------------------------------------------------
        ColumnLayout {
            Layout.fillWidth: true
            Layout.fillHeight: true
            spacing: 0

            Rectangle {
                Layout.fillWidth: true
                Layout.preferredHeight: 76
                color: "transparent"
                Rectangle {
                    width: parent.width; height: 1
                    anchors.bottom: parent.bottom
                    color: Theme.strokeSoft
                }
                RowLayout {
                    anchors.fill: parent
                    anchors.leftMargin: Theme.spaceXl
                    anchors.rightMargin: Theme.spaceXl
                    spacing: Theme.spaceMd

                    SearchField {
                        id: searchField
                        objectName: "settingsSearch"
                        Layout.preferredWidth: 320
                        placeholderText: qsTr("Поиск настроек")
                        onTextChanged: root.query = text
                    }
                    StatusChip { text: qsTr("Изменения сохраняются автоматически"); tone: "success" }
                    Item { Layout.fillWidth: true }
                    AppButton {
                        text: qsTr("Сбросить")
                        icon: "refresh"
                        variant: "ghost"
                        onClicked: resetDialog.open()
                    }
                    AppButton {
                        text: qsTr("Готово")
                        variant: "primary"
                        onClicked: root.done()
                    }
                }
            }

            Flickable {
                Layout.fillWidth: true
                Layout.fillHeight: true
                contentHeight: content.implicitHeight + Theme.spaceXl * 2
                clip: true
                boundsBehavior: Flickable.StopAtBounds
                ScrollBar.vertical: ScrollBar { policy: ScrollBar.AsNeeded }

                ColumnLayout {
                    id: content
                    width: Math.min(parent.width - Theme.spaceXl * 2, 820)
                    x: Math.max(Theme.spaceXl, (parent.width - width) / 2)
                    y: Theme.spaceXl
                    spacing: Theme.spaceLg

                    // --- Язык ------------------------------------------------
                    Card {
                        Layout.fillWidth: true
                        visible: root.query === "" && root.categoryIndex === 0
                        padding: Theme.spaceLg
                        ColumnLayout {
                            width: parent.width
                            spacing: Theme.spaceSm

                            Text {
                                text: qsTr("Язык интерфейса")
                                color: Theme.text
                                font.pixelSize: Theme.sizeH2
                                font.weight: Font.DemiBold
                            }
                            Text {
                                text: qsTr("Применяется сразу, без перезапуска")
                                color: Theme.textDim
                                font.pixelSize: Theme.sizeSmall
                            }
                            AppComboBox {
                                width: 240
                                model: [qsTr("Системный"), qsTr("Русский"), "English"]
                                currentIndex: App.settings.language === "ru" ? 1
                                            : App.settings.language === "en" ? 2 : 0
                                onActivated: (i) => App.setLanguage(["system", "ru", "en"][i])
                            }
                        }
                    }

                    // --- Результаты поиска ------------------------------------
                    Card {
                        Layout.fillWidth: true
                        visible: root.query !== ""
                        padding: Theme.spaceLg
                        ColumnLayout {
                            width: parent.width
                            spacing: Theme.spaceXs

                            Text {
                                text: qsTr("Результаты поиска")
                                color: Theme.text
                                font.pixelSize: Theme.sizeH2
                                font.weight: Font.DemiBold
                                Layout.bottomMargin: Theme.spaceXs
                            }

                            Repeater {
                                model: root.filtered()
                                delegate: Rectangle {
                                    required property var modelData
                                    Layout.fillWidth: true
                                    height: 46
                                    radius: Theme.radiusSm
                                    color: hover.containsMouse ? Theme.surfaceAlt : "transparent"

                                    Row {
                                        anchors.left: parent.left
                                        anchors.leftMargin: 10
                                        anchors.verticalCenter: parent.verticalCenter
                                        spacing: 10
                                        Icon { name: "sliders"; size: 15; color: Theme.accentHi; anchors.verticalCenter: parent.verticalCenter }
                                        Text {
                                            text: modelData.title
                                            color: Theme.text
                                            font.pixelSize: Theme.sizeBody
                                            anchors.verticalCenter: parent.verticalCenter
                                        }
                                        Text {
                                            text: modelData.hint
                                            color: Theme.textFaint
                                            font.pixelSize: Theme.sizeCaption
                                            anchors.verticalCenter: parent.verticalCenter
                                        }
                                    }
                                    HoverHandler { id: hover }
                                    TapHandler { onTapped: root.openResult(modelData.cat) }
                                }
                            }

                            Text {
                                visible: root.filtered().length === 0
                                text: qsTr("Ничего не найдено")
                                color: Theme.textFaint
                                font.pixelSize: Theme.sizeSmall
                                Layout.topMargin: Theme.spaceSm
                            }
                        }
                    }

                    // --- Оформление -------------------------------------------
                    Card {
                        Layout.fillWidth: true
                        visible: root.query === "" && root.categoryIndex === 0
                        padding: Theme.spaceLg
                        ColumnLayout {
                            width: parent.width
                            spacing: Theme.spaceSm

                            Text {
                                text: qsTr("Оформление")
                                color: Theme.text
                                font.pixelSize: Theme.sizeH2
                                font.weight: Font.DemiBold
                            }
                            Text {
                                text: qsTr("Тема применяется сразу")
                                color: Theme.textDim
                                font.pixelSize: Theme.sizeSmall
                            }
                            AppComboBox {
                                width: 240
                                model: [qsTr("Тёмная"), qsTr("Светлая"), "OLED"]
                                currentIndex: App.settings.theme === "light" ? 1
                                            : App.settings.theme === "oled" ? 2 : 0
                                onActivated: (i) => App.settings.theme = ["dark", "light", "oled"][i]
                            }

                            Rectangle { Layout.fillWidth: true; height: 1; color: Theme.strokeSoft; Layout.topMargin: Theme.spaceXs }

                            SettingRow {
                                Layout.fillWidth: true
                                title: qsTr("Анимации интерфейса")
                                subtitle: qsTr("Плавные переходы и подсветка загрузки")
                                AppSwitch {
                                    checked: App.settings.animations
                                    onToggled: App.settings.animations = checked
                                }
                            }
                        }
                    }

                    // --- Профили ----------------------------------------------
                    Card {
                        Layout.fillWidth: true
                        visible: root.query === "" && root.categoryIndex === 0
                        padding: Theme.spaceLg
                        ColumnLayout {
                            width: parent.width
                            spacing: Theme.spaceSm

                            Text {
                                text: qsTr("Профиль настроек")
                                color: Theme.text
                                font.pixelSize: Theme.sizeH2
                                font.weight: Font.DemiBold
                            }
                            Text {
                                text: qsTr("Разные наборы параметров для разных телевизоров и сценариев")
                                color: Theme.textDim
                                font.pixelSize: Theme.sizeSmall
                            }

                            RowLayout {
                                spacing: Theme.spaceSm
                                AppComboBox {
                                    width: 220
                                    model: App.settings.profiles
                                    currentIndex: Math.max(0, model.indexOf(App.settings.currentProfile))
                                    onActivated: (i) => App.settings.switchProfile(model[i])
                                }
                                TextField {
                                    id: newProfileField
                                    Layout.preferredWidth: 220
                                    placeholderText: qsTr("Новый профиль")
                                    color: Theme.text
                                    placeholderTextColor: Theme.textFaint
                                    font.pixelSize: Theme.sizeSmall
                                    background: Rectangle {
                                        radius: Theme.radiusSm
                                        color: Theme.surfaceAlt
                                        border.width: 1
                                        border.color: newProfileField.activeFocus ? Theme.accent : Theme.strokeSoft
                                    }
                                }
                                AppButton {
                                    text: qsTr("Создать")
                                    icon: "plus"
                                    compact: true
                                    onClicked: {
                                        if (App.settings.createProfile(newProfileField.text))
                                            newProfileField.text = "";
                                    }
                                }
                            }
                        }
                    }

                    // --- О программе ------------------------------------------
                    Card {
                        Layout.fillWidth: true
                        visible: root.query === "" && root.categoryIndex === 0
                        padding: Theme.spaceLg
                        ColumnLayout {
                            width: parent.width
                            spacing: Theme.spaceSm

                            Text {
                                text: qsTr("О программе")
                                color: Theme.text
                                font.pixelSize: Theme.sizeH2
                                font.weight: Font.DemiBold
                            }
                            Text {
                                text: qsTr("Версия %1").arg(App.version)
                                color: Theme.textDim
                                font.pixelSize: Theme.sizeSmall
                            }

                            RowLayout {
                                spacing: Theme.spaceSm
                                AppButton {
                                    text: qsTr("Проверить обновления")
                                    icon: "refresh"
                                    compact: true
                                    enabled: App.updates.status !== "checking"
                                    onClicked: App.updates.check()
                                }
                                StatusChip {
                                    visible: App.updates.status === "available"
                                    text: App.updates.statusText
                                    tone: "success"
                                }
                                Text {
                                    visible: App.updates.status !== "idle" && App.updates.status !== "available"
                                    text: App.updates.statusText
                                    color: App.updates.status === "error" ? Theme.warn : Theme.textFaint
                                    font.pixelSize: Theme.sizeSmall
                                }
                                Item { Layout.fillWidth: true }
                                AppButton {
                                    text: qsTr("Документация")
                                    icon: "info"
                                    compact: true
                                    variant: "ghost"
                                    onClicked: Qt.openUrlExternally("https://github.com/R3G1ST/vela/blob/main/docs/USER-GUIDE.md")
                                }
                                AppButton {
                                    visible: App.updates.status === "available"
                                    text: qsTr("Скачать")
                                    icon: "exit"
                                    compact: true
                                    variant: "primary"
                                    onClicked: Qt.openUrlExternally(App.updates.releaseUrl)
                                }
                            }
                        }
                    }

                    // --- Пресеты ---------------------------------------------
                    Card {
                        Layout.fillWidth: true
                        visible: root.query === ""
                        padding: Theme.spaceLg
                        ColumnLayout {
                            width: parent.width
                            spacing: Theme.spaceMd

                            Text {
                                text: qsTr("Качество стрима")
                                color: Theme.text
                                font.pixelSize: Theme.sizeH2
                                font.weight: Font.DemiBold
                            }
                            Text {
                                text: qsTr("Выберите готовый профиль — остальные параметры подстроятся автоматически.")
                                color: Theme.textDim
                                font.pixelSize: Theme.sizeSmall
                            }

                            RowLayout {
                                Layout.fillWidth: true
                                spacing: Theme.spaceSm
                                Repeater {
                                    model: root.presets
                                    delegate: Rectangle {
                                        required property var modelData
                                        required property int index
                                        Layout.fillWidth: true
                                        height: 76
                                        radius: Theme.radiusMd
                                        color: App.settings.preset === modelData.key ? Theme.accentSoft : Theme.surfaceAlt
                                        border.width: 1
                                        border.color: activeFocus ? Theme.accentHi
                                                    : App.settings.preset === modelData.key ? Theme.accent : Theme.strokeSoft
                                        activeFocusOnTab: true
                                        Accessible.role: Accessible.RadioButton
                                        Accessible.name: modelData.title
                                        Accessible.checked: App.settings.preset === modelData.key
                                        Accessible.onPressAction: root.applyPreset(index)

                                        Column {
                                            anchors.left: parent.left
                                            anchors.leftMargin: 14
                                            anchors.verticalCenter: parent.verticalCenter
                                            spacing: 4
                                            Row {
                                                spacing: 8
                                                Rectangle {
                                                    width: 14; height: 14; radius: 7
                                                    anchors.verticalCenter: parent.verticalCenter
                                                    color: "transparent"
                                                    border.width: 2
                                                    border.color: App.settings.preset === modelData.key ? Theme.accent : Theme.stroke
                                                    Rectangle {
                                                        anchors.centerIn: parent
                                                        width: 6; height: 6; radius: 3
                                                        visible: App.settings.preset === modelData.key
                                                        color: Theme.accent
                                                    }
                                                }
                                                Text {
                                                    text: modelData.title
                                                    color: Theme.text
                                                    font.pixelSize: Theme.sizeBody
                                                    font.weight: Font.Medium
                                                    anchors.verticalCenter: parent.verticalCenter
                                                }
                                            }
                                            Text {
                                                text: modelData.sub
                                                color: Theme.textFaint
                                                font.pixelSize: Theme.sizeCaption
                                            }
                                        }
                                        TapHandler { onTapped: root.applyPreset(index) }
                                        Keys.onReturnPressed: root.applyPreset(index)
                                        Keys.onEnterPressed: root.applyPreset(index)
                                        Keys.onSpacePressed: root.applyPreset(index)
                                    }
                                }
                            }
                        }
                    }

                    // --- Видео ------------------------------------------------
                    Card {
                        Layout.fillWidth: true
                        padding: Theme.spaceLg
                        visible: root.query === "" && (root.categoryIndex === 0 || root.categoryIndex === 1)
                        ColumnLayout {
                            width: parent.width
                            spacing: 0

                            Text {
                                text: qsTr("Видео")
                                color: Theme.text
                                font.pixelSize: Theme.sizeH2
                                font.weight: Font.DemiBold
                                Layout.bottomMargin: Theme.spaceSm
                            }

                            SettingRow {
                                Layout.fillWidth: true
                                title: qsTr("Битрейт")
                                subtitle: qsTr("Больше — лучше картинка, но выше требования к сети")
                                Row {
                                    spacing: 10
                                    Text {
                                        text: App.settings.bitrate + qsTr(" Мбит/с")
                                        color: Theme.text
                                        font.pixelSize: Theme.sizeSmall
                                        anchors.verticalCenter: parent.verticalCenter
                                    }
                                    AppSlider {
                                        width: 170
                                        from: 5; to: 100; stepSize: 5
                                        value: App.settings.bitrate
                                        onMoved: (v) => App.settings.bitrate = v
                                    }
                                }
                            }
                            Rectangle { Layout.fillWidth: true; height: 1; color: Theme.strokeSoft }

                            SettingRow {
                                Layout.fillWidth: true
                                title: qsTr("Разрешение")
                                subtitle: qsTr("Родное разрешение консоли")
                                AppComboBox {
                                    width: 160
                                    model: ["1920x1080", "1280x720", "2560x1440"]
                                    currentIndex: Math.max(0, model.indexOf(App.settings.resolution))
                                    onActivated: (i) => App.settings.resolution = model[i]
                                }
                            }
                            Rectangle { Layout.fillWidth: true; height: 1; color: Theme.strokeSoft }

                            SettingRow {
                                Layout.fillWidth: true
                                title: qsTr("Частота кадров")
                                subtitle: qsTr("60 FPS рекомендуется для большинства игр")
                                AppComboBox {
                                    width: 160
                                    model: ["60 FPS", "30 FPS"]
                                    currentIndex: App.settings.fps === 30 ? 1 : 0
                                    onActivated: (i) => App.settings.fps = (i === 1 ? 30 : 60)
                                }
                            }
                            Rectangle { Layout.fillWidth: true; height: 1; color: Theme.strokeSoft }

                            SettingRow {
                                Layout.fillWidth: true
                                title: qsTr("HDR")
                                subtitle: qsTr("Требуется HDR-дисплей и поддержка со стороны консоли")
                                AppSwitch {
                                    checked: App.settings.hdr
                                    onToggled: App.settings.hdr = checked
                                }
                            }
                            Rectangle { Layout.fillWidth: true; height: 1; color: Theme.strokeSoft }

                            SettingRow {
                                Layout.fillWidth: true
                                title: qsTr("Кодек видео")
                                subtitle: qsTr("HEVC эффективнее, H.264 совместимее")
                                AppComboBox {
                                    width: 160
                                    model: ["HEVC (H.265)", "H.264"]
                                    currentIndex: 0
                                }
                            }
                        }
                    }

                    // --- Поток ------------------------------------------------
                    Card {
                        Layout.fillWidth: true
                        padding: Theme.spaceLg
                        visible: root.query === "" && (root.categoryIndex === 0 || root.categoryIndex === 2)
                        ColumnLayout {
                            width: parent.width
                            spacing: 0

                            Text {
                                text: qsTr("Поток и рендеринг")
                                color: Theme.text
                                font.pixelSize: Theme.sizeH2
                                font.weight: Font.DemiBold
                                Layout.bottomMargin: Theme.spaceSm
                            }

                            SettingRow {
                                Layout.fillWidth: true
                                title: qsTr("Ядро chiaki-ng")
                                subtitle: qsTr("Путь к исполняемому файлу. Пусто — автоопределение")
                                TextField {
                                    id: binaryField
                                    width: 260
                                    text: App.settings.binaryPath
                                    placeholderText: qsTr("авто")
                                    color: Theme.text
                                    placeholderTextColor: Theme.textFaint
                                    font.pixelSize: Theme.sizeSmall
                                    onEditingFinished: App.settings.binaryPath = text
                                    background: Rectangle {
                                        radius: Theme.radiusSm
                                        color: Theme.surfaceAlt
                                        border.width: 1
                                        border.color: binaryField.activeFocus ? Theme.accent : Theme.strokeSoft
                                    }
                                }
                            }
                            Rectangle { Layout.fillWidth: true; height: 1; color: Theme.strokeSoft }

                            SettingRow {
                                Layout.fillWidth: true
                                title: qsTr("Профиль chiaki-ng")
                                subtitle: qsTr("Имя профиля настроек. Пусто — профиль по умолчанию")
                                TextField {
                                    id: profileField
                                    width: 220
                                    text: App.settings.streamProfile
                                    placeholderText: qsTr("по умолчанию")
                                    color: Theme.text
                                    placeholderTextColor: Theme.textFaint
                                    font.pixelSize: Theme.sizeSmall
                                    onEditingFinished: App.settings.streamProfile = text
                                    background: Rectangle {
                                        radius: Theme.radiusSm
                                        color: Theme.surfaceAlt
                                        border.width: 1
                                        border.color: profileField.activeFocus ? Theme.accent : Theme.strokeSoft
                                    }
                                }
                            }
                            Rectangle { Layout.fillWidth: true; height: 1; color: Theme.strokeSoft }

                            SettingRow {
                                Layout.fillWidth: true
                                title: qsTr("Аппаратный декодер")
                                subtitle: qsTr("VideoToolbox на macOS может падать — по умолчанию программный")
                                AppComboBox {
                                    width: 220
                                    model: [qsTr("Программный (стабильно)"), "VideoToolbox", qsTr("Авто")]
                                    currentIndex: App.settings.hwDecoder === "videotoolbox" ? 1
                                                : App.settings.hwDecoder === "auto" ? 2 : 0
                                    onActivated: (i) => App.settings.hwDecoder =
                                        ["none", "videotoolbox", "auto"][i]
                                }
                            }

                            SettingRow {
                                Layout.fillWidth: true
                                title: qsTr("Режим окна стрима")
                                subtitle: qsTr("Как вписывать картинку в экран Mac")
                                AppComboBox {
                                    width: 220
                                    model: [
                                        qsTr("Полный экран (с полосами)"),
                                        qsTr("Заполнить экран (обрезать)"),
                                        qsTr("Растянуть на весь экран"),
                                        qsTr("В окне")
                                    ]
                                    currentIndex: App.settings.windowMode === "zoom" ? 1
                                                : App.settings.windowMode === "stretch" ? 2
                                                : App.settings.windowMode === "windowed" ? 3 : 0
                                    onActivated: (i) => App.settings.windowMode =
                                        ["fullscreen", "zoom", "stretch", "windowed"][i]
                                }
                            }
                            Rectangle { Layout.fillWidth: true; height: 1; color: Theme.strokeSoft }

                            SettingRow {
                                Layout.fillWidth: true
                                title: qsTr("Версия chiaki-ng")
                                subtitle: App.launcher.coreVersion === ""
                                    ? qsTr("Ядро не найдено или версия не определена")
                                    : (App.launcher.compatible ? qsTr("Совместимо") : App.launcher.compatibilityNote)
                                StatusChip {
                                    text: App.launcher.coreVersion === "" ? qsTr("неизвестна") : App.launcher.coreVersion
                                    tone: App.launcher.coreVersion === "" ? "muted"
                                        : (App.launcher.compatible ? "success" : "warn")
                                }
                            }
                            Rectangle { Layout.fillWidth: true; height: 1; color: Theme.strokeSoft }

                            Text {
                                Layout.fillWidth: true
                                text: qsTr("Ядро chiaki-ng встроено в Vela — устанавливать отдельно не нужно. Регистрация консоли выполняется один раз.")
                                color: Theme.textFaint
                                font.pixelSize: Theme.sizeCaption
                                wrapMode: Text.WordWrap
                            }

                            SettingRow {
                                Layout.fillWidth: true
                                title: qsTr("Импорт из chiaki-ng")
                                subtitle: qsTr("Добавить консоли из конфигурации chiaki-ng")
                                AppButton {
                                    text: qsTr("Импортировать")
                                    icon: "plus"
                                    compact: true
                                    onClicked: App.importFromChiaki()
                                }
                                AppButton {
                                    text: qsTr("Регистрация консоли")
                                    icon: "gamepad"
                                    compact: true
                                    variant: "ghost"
                                    onClicked: App.openChiaki()
                                }
                            }
                            Rectangle { Layout.fillWidth: true; height: 1; color: Theme.strokeSoft }

                            SettingRow {
                                Layout.fillWidth: true
                                title: qsTr("Zero-copy")
                                subtitle: qsTr("Кадр минует лишние копии — минимальная задержка")
                                AppSwitch {
                                    checked: App.settings.zeroCopy
                                    onToggled: App.settings.zeroCopy = checked
                                }
                            }
                            Rectangle { Layout.fillWidth: true; height: 1; color: Theme.strokeSoft }

                            SettingRow {
                                Layout.fillWidth: true
                                title: qsTr("Графический бэкенд")
                                subtitle: qsTr("Vulkan быстрее, OpenGL совместимее")
                                AppComboBox {
                                    width: 160
                                    model: ["Vulkan", "OpenGL", qsTr("Авто")]
                                    currentIndex: App.settings.renderer === "opengl" ? 1
                                                : App.settings.renderer === "auto" ? 2 : 0
                                    onActivated: (i) => App.settings.renderer = ["vulkan", "opengl", "auto"][i]
                                }
                            }
                            Rectangle { Layout.fillWidth: true; height: 1; color: Theme.strokeSoft }

                            SettingRow {
                                Layout.fillWidth: true
                                title: qsTr("Вертикальная синхронизация")
                                subtitle: qsTr("Убирает разрывы, но может добавить кадр задержки")
                                AppSwitch {
                                    checked: App.settings.vsync
                                    onToggled: App.settings.vsync = checked
                                }
                            }
                            Rectangle { Layout.fillWidth: true; height: 1; color: Theme.strokeSoft }

                            SettingRow {
                                Layout.fillWidth: true
                                title: qsTr("Статистика во время игры")
                                subtitle: qsTr("Показывать FPS, битрейт и задержку поверх видео")
                                AppSwitch {
                                    checked: App.settings.showStats
                                    onToggled: App.settings.showStats = checked
                                }
                            }
                        }
                    }

                    // --- Заглушка для остальных разделов ----------------------
                    Card {
                        Layout.fillWidth: true
                        padding: Theme.spaceLg
                        visible: root.query === "" && root.categoryIndex > 2
                        ColumnLayout {
                            width: parent.width
                            spacing: Theme.spaceSm
                            Text {
                                text: qsTr("Раздел в разработке")
                                color: Theme.text
                                font.pixelSize: Theme.sizeH2
                                font.weight: Font.DemiBold
                            }
                            Text {
                                text: qsTr("Этот раздел появится в следующих версиях. Приоритеты и сроки — в BACKLOG.md студии.")
                                color: Theme.textDim
                                font.pixelSize: Theme.sizeSmall
                                wrapMode: Text.WordWrap
                                Layout.fillWidth: true
                            }
                            AppButton {
                                text: qsTr("Открыть логи")
                                icon: "info"
                                compact: true
                                onClicked: root.logsRequested()
                            }
                            AppButton {
                                visible: root.categoryIndex === 6
                                text: qsTr("Открыть экран контроллеров")
                                icon: "gamepad"
                                compact: true
                                onClicked: root.controllersRequested()
                            }
                        }
                    }
                }
            }
        }
    }
}
