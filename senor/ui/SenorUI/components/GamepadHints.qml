import QtQuick
import SenorUI 1.0

// Подсказки кнопок геймпада в стиле консольных интерфейсов.
Row {
    id: root
    spacing: Theme.spaceLg

    readonly property var hints: [
        { glyph: "✕", label: "Выбрать",  color: "#7FB4FF" },
        { glyph: "○", label: "Назад",    color: "#FF8A80" },
        { glyph: "△", label: "Настройки", color: "#8FE3B0" },
        { glyph: "□", label: "Меню",      color: "#D7A8FF" }
    ]

    Repeater {
        model: root.hints
        delegate: Row {
            required property var modelData
            spacing: 7
            Rectangle {
                width: 20; height: 20; radius: 10
                color: "transparent"
                border.width: 1.4
                border.color: modelData.color
                Text {
                    anchors.centerIn: parent
                    text: modelData.glyph
                    color: modelData.color
                    font.pixelSize: 10
                }
            }
            Text {
                text: modelData.label
                color: Theme.textDim
                font.pixelSize: Theme.sizeSmall
                anchors.verticalCenter: parent.verticalCenter
            }
        }
    }
}
