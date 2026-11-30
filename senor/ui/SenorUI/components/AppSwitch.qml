import QtQuick
import SenorUI 1.0

Item {
    id: root
    property bool checked: false
    property bool enabled: true
    signal toggled()

    implicitWidth: 46
    implicitHeight: 26
    activeFocusOnTab: true
    Accessible.role: Accessible.CheckBox
    Accessible.name: qsTr("Переключатель")
    Accessible.checked: checked
    Accessible.onToggleAction: { checked = !checked; toggled() }

    Rectangle {
        anchors.fill: parent
        radius: height / 2
        color: root.checked ? Theme.accent : Theme.surfaceHi
        border.width: 1
        border.color: root.activeFocus ? Theme.accentHi
                    : root.checked ? Theme.alpha(Theme.accent, 0.5) : Theme.stroke
        Behavior on color { ColorAnimation { duration: Theme.durFast } }

        Rectangle {
            width: 18; height: 18; radius: 9
            y: 3
            x: root.checked ? parent.width - width - 4 : 4
            color: root.checked ? "#FFFFFF" : Theme.textDim
            Behavior on x { NumberAnimation { duration: Theme.durBase; easing.type: Easing.OutCubic } }
        }
    }

    TapHandler { enabled: root.enabled; onTapped: { root.checked = !root.checked; root.toggled() } }
    Keys.onSpacePressed: { root.checked = !root.checked; root.toggled() }
    Keys.onReturnPressed: { root.checked = !root.checked; root.toggled() }
    opacity: enabled ? 1 : 0.4
}
