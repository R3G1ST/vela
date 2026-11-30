pragma Singleton
import QtQuick

// Дизайн-токены прототипа.
// В реальном chiaki-ng этот файл заменяет жёстко заданные цвета/размеры
// и подключается как singleton QML-модуля.
QtObject {
    id: theme

    // --- Палитра -----------------------------------------------------------
    readonly property color bg:          "#0A0D12"
    readonly property color bgSoft:      "#0E1319"
    readonly property color surface:     "#121822"
    readonly property color surfaceAlt:  "#171F2B"
    readonly property color surfaceHi:   "#1D2635"
    readonly property color stroke:      "#26303F"
    readonly property color strokeSoft:  "#1C2431"

    readonly property color text:        "#F3F6FB"
    readonly property color textDim:     "#9AA7BA"
    readonly property color textFaint:   "#6B788C"

    readonly property color accent:      "#3B9CFF"
    readonly property color accentHi:    "#63B4FF"
    readonly property color accentSoft:  "#1B3A5C"
    readonly property color psBlue:      "#0070D1"

    readonly property color success:     "#3DD68C"
    readonly property color successSoft: "#12351F"
    readonly property color warn:        "#FFB020"
    readonly property color warnSoft:    "#3A2A0C"
    readonly property color danger:      "#FF5F57"

    // --- Типографика -------------------------------------------------------
    readonly property int sizeDisplay: 34
    readonly property int sizeTitle:   24
    readonly property int sizeH2:      18
    readonly property int sizeBody:    14
    readonly property int sizeSmall:   12
    readonly property int sizeCaption: 11

    // --- Геометрия ---------------------------------------------------------
    readonly property int radiusSm: 10
    readonly property int radiusMd: 14
    readonly property int radiusLg: 20
    readonly property int radiusXl: 26

    readonly property int spaceXs: 6
    readonly property int spaceSm: 10
    readonly property int spaceMd: 16
    readonly property int spaceLg: 24
    readonly property int spaceXl: 32

    // --- Анимация ----------------------------------------------------------
    readonly property int durFast: 110
    readonly property int durBase: 170

    function alpha(c, a) { return Qt.rgba(c.r, c.g, c.b, a) }
}
