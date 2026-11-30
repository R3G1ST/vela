import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import SenorUI 1.0

ApplicationWindow {
    id: app
    width: 1280
    height: 800
    minimumWidth: 1024
    minimumHeight: 640
    visible: true
    title: qsTr("Senor — Remote Play для PlayStation")
    color: Theme.bg

    background: Rectangle {
        gradient: Gradient {
            GradientStop { position: 0.0; color: Theme.appTop }
            GradientStop { position: 0.45; color: Theme.bg }
            GradientStop { position: 1.0; color: Theme.appBottom }
        }
    }

    property string page: "home"           // home | stream | psn | settings | onboarding
    readonly property var pageOrder: ["home", "stream", "psn", "settings", "onboarding", "logs"]

    // Для инструментов и скриншотов
    property string shotPath: ""
    property bool shotDone: false
    onShotPathChanged: {
        if (shotPath === "") return;
        shotDone = false;
        const p = shotPath;
        captureRoot.grabToImage((result) => {
            result.saveToFile(p);
            shotDone = true;
        });
    }

    function show(p) {
        page = p;
        if (p === "onboarding") onboardingStep = 0;
    }

    property int onboardingStep: 0

    Component.onCompleted: Theme.mode = App.settings.theme

    Connections {
        target: App.settings
        function onChanged(key) {
            if (key === "theme") {
                Theme.mode = App.settings.theme;
                app.update();
            }
        }
    }

    Connections {
        target: App
        function onStreamRequested() { app.show("stream"); }
        function onToast(message) { toast.show(message); }
    }

    Item {
        id: captureRoot
        anchors.fill: parent

        Rectangle {
            anchors.fill: parent
            gradient: Gradient {
                GradientStop { position: 0.0; color: Theme.appTop }
                GradientStop { position: 0.45; color: Theme.bg }
                GradientStop { position: 1.0; color: Theme.appBottom }
            }
        }

        RowLayout {
            anchors.fill: parent
            spacing: 0

            NavRail {
                visible: app.page !== "stream" && app.page !== "onboarding"
                Layout.fillHeight: true
                currentIndex: app.page === "home" ? 0
                            : app.page === "stream" ? 1
                            : app.page === "psn" ? 2 : 3
                onActivated: (index) => app.show(["home", "stream", "psn", "settings"][index])
            }

            StackLayout {
                Layout.fillWidth: true
                Layout.fillHeight: true
                currentIndex: app.pageOrder.indexOf(app.page)

                HomePage {
                    onConnectClicked: App.play()
                    onSettingsClicked: app.show("settings")
                    onAddClicked: addConsoleDialog.open()
                    onPsnClicked: app.show("psn")
                    onLogsClicked: app.show("logs")
                }
                StreamPage {
                    onExitClicked: app.show("home")
                    onSettingsClicked: app.show("settings")
                }
                PsnPage { }
                SettingsPage {
                    onDone: app.show("home")
                    onLogsRequested: app.show("logs")
                }
                OnboardingPage {
                    step: app.onboardingStep
                    onFinished: app.show("home")
                    onScanRequested: App.scan()
                }
                LogsPage {
                    onBackRequested: app.show("home")
                }
            }
        }

        Toast {
            id: toast
            anchors.horizontalCenter: parent.horizontalCenter
            anchors.bottom: parent.bottom
            anchors.bottomMargin: 96
        }
    }

    AddConsoleDialog { }

    Shortcut { sequence: "Ctrl+1"; onActivated: app.show("home") }
    Shortcut { sequence: "Ctrl+2"; onActivated: app.show("settings") }
    Shortcut { sequence: "Ctrl+3"; onActivated: app.show("stream") }
    Shortcut { sequence: "Ctrl+4"; onActivated: app.show("psn") }
    Shortcut { sequence: "Ctrl+0"; onActivated: app.show("onboarding") }
}
