import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import VelaUI 1.0

Item {
    id: root

    function expiryText() {
        if (!App.psn.hasToken)
            return "";
        const at = App.psn.expiresAt;
        if (!at)
            return qsTr("срок неизвестен");
        const left = at - Date.now() / 1000;
        if (left <= 0)
            return qsTr("токен истёк");
        if (left < 3600)
            return qsTr("истекает через %1 мин").arg(Math.max(1, Math.round(left / 60)));
        if (left < 86400)
            return qsTr("истекает через %1 ч").arg(Math.round(left / 3600));
        return qsTr("истекает через %1 дн").arg(Math.round(left / 86400));
    }

    function expiryTone() {
        const at = App.psn.expiresAt;
        if (!at)
            return "muted";
        return (at - Date.now() / 1000) < 3600 ? "warn" : "muted";
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: Theme.spaceXl
        spacing: Theme.spaceLg

        Text {
            text: qsTr("Аккаунт PlayStation Network")
            color: Theme.text
            font.pixelSize: Theme.sizeDisplay
            font.weight: Font.DemiBold
        }
        Text {
            text: qsTr("Нужен для автоматической регистрации консоли и игры вне домашней сети.")
            color: Theme.textDim
            font.pixelSize: Theme.sizeBody
        }

        RowLayout {
            Layout.fillWidth: true
            Layout.alignment: Qt.AlignTop
            spacing: Theme.spaceLg

            Card {
                Layout.fillWidth: true
                Layout.preferredWidth: 520
                padding: Theme.spaceLg

                ColumnLayout {
                    width: parent.width
                    spacing: Theme.spaceMd

                    RowLayout {
                        spacing: 14
                        Rectangle {
                            width: 56; height: 56; radius: 28
                            gradient: Gradient {
                                GradientStop { position: 0.0; color: Theme.psBlue }
                                GradientStop { position: 1.0; color: "#0A4C8F" }
                            }
                            Text {
                                anchors.centerIn: parent
                                text: "PS"
                                color: "#FFFFFF"
                                font.pixelSize: 18
                                font.weight: Font.Bold
                            }
                        }
                        Column {
                            spacing: 3
                            Text {
                                text: App.psn.hasToken ? qsTr("Аккаунт подключён") : qsTr("Аккаунт не подключён")
                                color: Theme.text
                                font.pixelSize: Theme.sizeH2
                                font.weight: Font.Medium
                            }
                            Text {
                                text: App.psn.statusLabel
                                color: Theme.textFaint
                                font.pixelSize: Theme.sizeSmall
                            }
                        }
                        Item { Layout.fillWidth: true }
                        StatusChip {
                            text: App.psn.hasToken ? qsTr("Активен") : qsTr("Нет токена")
                            tone: App.psn.hasToken ? "success" : "muted"
                        }
                    }

                    Rectangle { Layout.fillWidth: true; height: 1; color: Theme.strokeSoft }

                    RowLayout {
                        Layout.fillWidth: true
                        Text { text: qsTr("Токен доступа"); color: Theme.textDim; font.pixelSize: Theme.sizeSmall }
                        Item { Layout.fillWidth: true }
                        Text { text: App.psn.tokenPreview; color: Theme.textFaint; font.pixelSize: Theme.sizeSmall }
                    }
                    RowLayout {
                        Layout.fillWidth: true
                        Text { text: qsTr("Account ID"); color: Theme.textDim; font.pixelSize: Theme.sizeSmall }
                        Item { Layout.fillWidth: true }
                        Text { text: App.psn.accountId; color: Theme.textFaint; font.pixelSize: Theme.sizeSmall }
                    }

                    Text {
                        Layout.fillWidth: true
                        Layout.topMargin: Theme.spaceXs
                        text: qsTr("Токен действует ограниченное время. Чтобы продлить доступ, создайте новый токен в chiaki-ng и сохраните его здесь.")
                        color: Theme.textFaint
                        font.pixelSize: Theme.sizeCaption
                        wrapMode: Text.WordWrap
                        lineHeight: 1.3
                    }

                    Row {
                        Layout.topMargin: Theme.spaceSm
                        spacing: Theme.spaceSm
                        AppButton {
                            text: qsTr("Войти в PSN")
                            icon: "user"
                            variant: "primary"
                            onClicked: App.openPsnLogin()
                        }
                        AppButton {
                            text: qsTr("Обновить токен")
                            icon: "refresh"
                            enabled: App.psn.hasToken && !App.psnRefreshing
                            onClicked: App.refreshPsn()
                        }
                        AppButton {
                            text: qsTr("Добавить токен")
                            icon: "plus"
                            onClicked: tokenDialog.open()
                        }
                        AppButton {
                            text: qsTr("Импорт из chiaki-ng")
                            icon: "plus"
                            onClicked: App.importPsnFromChiaki()
                        }
                        AppButton {
                            text: qsTr("Выйти")
                            icon: "exit"
                            variant: "ghost"
                            enabled: App.psn.hasToken
                            onClicked: App.clearPsn()
                        }
                    }
                }
            }

            Card {
                Layout.preferredWidth: 340
                padding: Theme.spaceLg
                ColumnLayout {
                    width: parent.width
                    spacing: Theme.spaceSm

                    Text {
                        text: qsTr("Зачем это нужно")
                        color: Theme.text
                        font.pixelSize: Theme.sizeH2
                        font.weight: Font.DemiBold
                    }
                    Repeater {
                        model: [
                            qsTr("Автоматическая регистрация консоли по аккаунту PSN"),
                            qsTr("Подключение из любой сети без проброса портов"),
                            qsTr("Список ваших консолей PS5 и PS4")
                        ]
                        delegate: Row {
                            required property string modelData
                            Layout.fillWidth: true
                            spacing: 10
                            Icon { name: "check"; size: 14; color: Theme.success; anchors.verticalCenter: parent.verticalCenter }
                            Text {
                                width: 260
                                text: modelData
                                color: Theme.textDim
                                font.pixelSize: Theme.sizeSmall
                                wrapMode: Text.WordWrap
                                lineHeight: 1.3
                            }
                        }
                    }
                    Item { Layout.fillHeight: true }
                    Text {
                        Layout.fillWidth: true
                        text: qsTr("Токен хранится только на этом устройстве.")
                        color: Theme.textFaint
                        font.pixelSize: Theme.sizeCaption
                        wrapMode: Text.WordWrap
                    }
                }
            }
        }
        Item { Layout.fillHeight: true }
    }

    Dialog {
        id: tokenDialog
        title: qsTr("Токен PSN")
        modal: true
        anchors.centerIn: parent
        width: 560
        padding: Theme.spaceLg
        background: Rectangle {
            color: Theme.surface
            radius: Theme.radiusLg
            border.width: 1
            border.color: Theme.stroke
        }

        property alias token: tokenField.text
        property alias account: accountField.text

        contentItem: ColumnLayout {
            spacing: Theme.spaceMd

            Text {
                text: qsTr("Вставьте токен Remote Play из chiaki-ng")
                color: Theme.text
                font.pixelSize: Theme.sizeH2
                font.weight: Font.DemiBold
            }
            Text {
                Layout.fillWidth: true
                wrapMode: Text.WordWrap
                text: qsTr("Где взять: chiaki-ng → Settings → Config → «Login to PSN» → «Create PSN Automatic Remote Connection Token». Скопируйте токен и вставьте сюда.")
                color: Theme.textDim
                font.pixelSize: Theme.sizeSmall
            }
            Text {
                Layout.fillWidth: true
                wrapMode: Text.WordWrap
                text: qsTr("Токен не отправляется никуда, кроме консоли, и хранится только на этом устройстве.")
                color: Theme.textFaint
                font.pixelSize: Theme.sizeCaption
            }

            TextField {
                id: tokenField
                Layout.fillWidth: true
                placeholderText: qsTr("Токен")
                color: Theme.text
                placeholderTextColor: Theme.textFaint
                font.pixelSize: Theme.sizeBody
                background: Rectangle {
                    radius: Theme.radiusSm
                    color: Theme.surfaceAlt
                    border.width: 1
                    border.color: tokenField.activeFocus ? Theme.accent : Theme.strokeSoft
                }
            }
            TextField {
                id: accountField
                Layout.fillWidth: true
                placeholderText: qsTr("Account ID (необязательно, base64)")
                color: Theme.text
                placeholderTextColor: Theme.textFaint
                font.pixelSize: Theme.sizeBody
                background: Rectangle {
                    radius: Theme.radiusSm
                    color: Theme.surfaceAlt
                    border.width: 1
                    border.color: accountField.activeFocus ? Theme.accent : Theme.strokeSoft
                }
            }

            RowLayout {
                Layout.fillWidth: true
                Item { Layout.fillWidth: true }
                AppButton { text: qsTr("Отмена"); variant: "ghost"; onClicked: tokenDialog.close() }
                AppButton {
                    text: qsTr("Сохранить")
                    variant: "primary"
                    onClicked: {
                        App.setPsnToken(tokenDialog.token, tokenDialog.account);
                        tokenDialog.close();
                    }
                }
            }
        }
    }
}
