import QtQuick
import VelaUI 1.0

// Плейсхолдер загрузки: мягкая пульсация вместо пустого места.
Rectangle {
    id: root
    property bool animated: true
    color: Theme.surfaceAlt
    radius: Theme.radiusMd
    opacity: 0.55

    SequentialAnimation on opacity {
        running: root.animated && App.settings.animations
        loops: Animation.Infinite
        NumberAnimation { to: 0.9; duration: 700; easing.type: Easing.InOutQuad }
        NumberAnimation { to: 0.45; duration: 700; easing.type: Easing.InOutQuad }
    }

    Rectangle {
        anchors.left: parent.left
        anchors.top: parent.top
        anchors.bottom: parent.bottom
        width: parent.width * 0.35
        radius: parent.radius
        gradient: Gradient {
            orientation: Gradient.Horizontal
            GradientStop { position: 0.0; color: "transparent" }
            GradientStop { position: 0.5; color: Theme.alpha(Theme.accent, 0.10) }
            GradientStop { position: 1.0; color: "transparent" }
        }
        visible: root.animated && App.settings.animations
        x: -width
        NumberAnimation on x {
            running: root.animated && App.settings.animations
            loops: Animation.Infinite
            from: -root.width * 0.35
            to: root.width
            duration: 1200
            easing.type: Easing.InOutQuad
        }
    }
}
