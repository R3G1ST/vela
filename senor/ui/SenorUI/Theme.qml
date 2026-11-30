pragma Singleton
import QtQuick

// Дизайн-токены Senor.
// Тема переключается свойством mode: "dark" | "light" | "oled".
QtObject {
    id: theme

    property string mode: "dark"   // dark | light | oled

    readonly property bool isLight: mode === "light"

    // --- Палитра -----------------------------------------------------------
    readonly property color bg:          isLight ? "#F3F6FB" : (mode === "oled" ? "#000000" : "#0A0D12")
    readonly property color bgSoft:      isLight ? "#EAEFF6" : (mode === "oled" ? "#050505" : "#0E1319")
    readonly property color surface:     isLight ? "#FFFFFF"  : (mode === "oled" ? "#0A0A0A" : "#121822")
    readonly property color surfaceAlt:  isLight ? "#F6F8FC"  : (mode === "oled" ? "#121212" : "#171F2B")
    readonly property color surfaceHi:   isLight ? "#E9EEF6"  : (mode === "oled" ? "#1C1C1C" : "#1D2635")
    readonly property color stroke:      isLight ? "#D5DEEA"  : (mode === "oled" ? "#2A2A2A" : "#26303F")
    readonly property color strokeSoft:  isLight ? "#E3E9F2"  : (mode === "oled" ? "#1E1E1E" : "#1C2431")

    readonly property color text:        isLight ? "#101722"  : "#F3F6FB"
    readonly property color textDim:     isLight ? "#55627A"  : "#9AA7BA"
    readonly property color textFaint:   isLight ? "#6B7789"  : "#6B788C"

    readonly property color accent:      isLight ? "#1F7FE0"  : "#3B9CFF"
    readonly property color accentHi:    isLight ? "#1668B8"  : "#63B4FF"
    readonly property color accentSoft:  isLight ? "#D8E9FB"  : "#1B3A5C"
    readonly property color psBlue:      "#0070D1"

    readonly property color success:     isLight ? "#188A57"  : "#3DD68C"
    readonly property color successSoft: isLight ? "#DCF3E6"  : "#12351F"
    readonly property color warn:        isLight ? "#A96400"  : "#FFB020"
    readonly property color warnSoft:    isLight ? "#FCEFD8"  : "#3A2A0C"
    readonly property color danger:      isLight ? "#C43C35"  : "#FF5F57"

    // --- Крупные поверхности ----------------------------------------------
    readonly property color appTop:      isLight ? "#FFFFFF"  : (mode === "oled" ? "#000000" : "#0C1219")
    readonly property color appBottom:   isLight ? "#EDF1F7"  : (mode === "oled" ? "#000000" : "#080B10")

    readonly property color heroTop:     isLight ? "#E7F0FB"  : (mode === "oled" ? "#0A0A0A" : "#111C2C")
    readonly property color heroMid:     isLight ? "#DFEAF7"  : (mode === "oled" ? "#070707" : "#0E1520")
    readonly property color heroBottom:  isLight ? "#D6E4F5"  : (mode === "oled" ? "#000000" : "#0B1017")
    readonly property color heroBase:    isLight ? "#E3EDF9"  : (mode === "oled" ? "#070707" : "#0E1520")

    readonly property color logBg:       isLight ? "#FBFCFE"  : (mode === "oled" ? "#050505" : "#0B1017")

    // --- Поверх видео (всегда тёмные) -------------------------------------
    readonly property color videoTop:    "#0C1A2B"
    readonly property color videoMid:    "#12283F"
    readonly property color videoBottom: "#0A1119"
    readonly property color videoPanel:  "#0F2237"
    readonly property color videoText:   "#F3F6FB"
    readonly property color videoTextDim:"#9AA7BA"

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
