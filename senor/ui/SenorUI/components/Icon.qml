import QtQuick
import QtQuick.Shapes
import SenorUI 1.0

// Минималистичный набор иконок (24×24, stroke), чтобы прототип
// не зависел от внешних font-иконочных пакетов.
Item {
    id: root
    property string name: "home"
    property color color: Theme.textDim
    property real size: 22
    property real stroke: 1.8
    property bool filled: false

    implicitWidth: size
    implicitHeight: size

    readonly property var paths: ({
        home:    "M4 10.5 L12 3.5 L20 10.5 V20 H14.5 V14 H9.5 V20 H4 Z",
        sliders: "M4 7 H20 M4 12 H20 M4 17 H20 M8 7 m-2 0 a2 2 0 1 0 4 0 a2 2 0 1 0 -4 0 M16 12 m-2 0 a2 2 0 1 0 4 0 a2 2 0 1 0 -4 0 M9 17 m-2 0 a2 2 0 1 0 4 0 a2 2 0 1 0 -4 0",
        play:    "M8 4.5 L19.5 12 L8 19.5 Z",
        plus:    "M12 4.5 V19.5 M4.5 12 H19.5",
        power:   "M12 2.5 V11 M6.2 6.2 A8.2 8.2 0 1 0 17.8 6.2",
        user:    "M12 11.5 a3.9 3.9 0 1 0 0-7.8 a3.9 3.9 0 0 0 0 7.8 Z M4.2 21 c0-4.2 3.9-6.4 7.8-6.4 s7.8 2.2 7.8 6.4",
        wifi:    "M2.2 8.4 a14 14 0 0 1 19.6 0 M5.7 11.9 a9 9 0 0 1 12.6 0 M9.2 15.4 a4 4 0 0 1 5.6 0 M12 19 h.01",
        chevron: "M9 5.5 L15.5 12 L9 18.5",
        chevronLeft: "M15 5.5 L8.5 12 L15 18.5",
        down:    "M5.5 9 L12 15.5 L18.5 9",
        refresh: "M19.5 12 a7.5 7.5 0 1 1-2.2-5.3 M19.5 3.5 V9 H14",
        search:  "M11 17.5 a6.5 6.5 0 1 0 0-13 a6.5 6.5 0 0 0 0 13 Z M15.8 15.8 L21 21",
        gamepad: "M7 9 h10 a5 5 0 0 1 4.4 7.3 l-1 1.9 A3 3 0 0 1 15.7 19 l-1.5-1.5 h-4.4 L8.3 19 A3 3 0 0 1 3.6 18.2 l-1-1.9 A5 5 0 0 1 7 9 Z M8.8 11.6 v3.2 M7.2 13.2 h3.2 M15 12.4 h.01 M17 14.4 h.01",
        monitor: "M3 4.5 h18 v11.5 H3 Z M9 20.5 h6 M12 16 v4.5",
        volume:  "M4 9.5 v5 h3.8 L13 18.5 V5.5 L7.8 9.5 Z M16.5 9 a4 4 0 0 1 0 6",
        keyboard:"M2.5 6.5 h19 v11 H2.5 Z M6 10 h.01 M9.5 10 h.01 M13 10 h.01 M16.5 10 h.01 M7 13.5 h10",
        exit:    "M14.5 4 H4.5 v16 h10 M14 12 h7.5 M18.5 8.5 L22 12 l-3.5 3.5",
        info:    "M12 21 a9 9 0 1 0 0-18 a9 9 0 0 0 0 18 Z M12 10.5 V17 M12 7 h.01",
        check:   "M4.5 12 L9.5 17 L19.5 6",
        alert:   "M12 3 L21.5 20 H2.5 Z M12 9 V14 M12 17 h.01",
        trash:   "M4 7 h16 M9 7 V4 h6 v3 M6.2 7 l1 13 h9.6 l1-13",
        clock:   "M12 21 a9 9 0 1 0 0-18 a9 9 0 0 0 0 18 Z M12 7 V12.5 L16 15",
        shield:  "M12 3 L19.5 6 V12 c0 4.6-3.2 7.8-7.5 9 c-4.3-1.2-7.5-4.4-7.5-9 V6 Z"
    })

    Shape {
        anchors.fill: parent
        preferredRendererType: Shape.CurveRenderer
        transform: Scale { origin.x: 0; origin.y: 0; xScale: root.size / 24; yScale: root.size / 24 }
        ShapePath {
            strokeColor: root.filled ? "transparent" : root.color
            fillColor: root.filled ? root.color : "transparent"
            strokeWidth: root.stroke
            capStyle: ShapePath.RoundCap
            joinStyle: ShapePath.RoundJoin
            PathSvg { path: root.paths[root.name] || root.paths.info }
        }
    }
}
