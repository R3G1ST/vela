import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import VelaUI 1.0

ApplicationWindow {
    id: app
    width: 1280
    height: 800
    minimumWidth: 1024
    minimumHeight: 640
    visible: true
    title: qsTr("Vela — Remote Play для PlayStation")
    color: Theme.bg

    background: Rectangle {
        gradient: Gradient {
            GradientStop { position: 0.0; color: Theme.appTop }
            GradientStop { position: 0.45; color: Theme.bg }
            GradientStop { position: 1.0; color: Theme.appBottom }
        }
    }

    property string page: "home"           // home | stream | psn | settings | onboarding
    readonly property var pageOrder: ["home", "stream", "psn", "settings", "onboarding", "logs", "controllers"]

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
        Qt.callLater(app.focusFirst);
    }

    function goBack() {
        if (page !== "home")
            app.show("home");
    }

    function textFocused() {
        const item = app.activeFocusItem;
        return !!(item && item.hasOwnProperty("cursorPosition"));
    }

    // Собираем видимые фокусируемые элементы в порядке дерева.
    // QQuickItem.nextItemInFocusChain из TextField возвращает сам себя,
    // поэтому используем собственный обход.
    function focusables() {
        const list = [];
        function walk(item) {
            if (!item || !item.visible || !item.enabled)
                return;
            if (item.activeFocusOnTab)
                list.push(item);
            const kids = item.children || [];
            for (let i = 0; i < kids.length; ++i)
                walk(kids[i]);
        }
        walk(app.contentItem);
        return list;
    }

    function focusedIndex(items) {
        let item = app.activeFocusItem;
        while (item) {
            const idx = items.indexOf(item);
            if (idx >= 0)
                return idx;
            item = item.parent;
        }
        return -1;
    }

    function moveFocus(direction) {
        const items = app.focusables();
        if (items.length === 0)
            return;
        let idx = app.focusedIndex(items);
        if (idx < 0)
            idx = 0;
        const next = items[(idx + direction + items.length) % items.length];
        next.forceActiveFocus(Qt.TabFocusReason);
    }

    function focusFirst() {
        const items = app.focusables();
        if (items.length > 0)
            items[0].forceActiveFocus(Qt.TabFocusReason);
    }

    property int onboardingStep: 0
    property real pageOpacity: 1
    property real pageOffset: 0
    property var overflowResult: []

    function analyzeOverflow() {
        const result = [];
        function walk(item) {
            if (!item || !item.visible)
                return;
            if (item.wrapMode !== undefined && item.elide !== undefined
                    && item.text !== undefined && item.text !== "") {
                if (item.implicitWidth > item.width + 1
                        && item.elide === Text.ElideNone
                        && item.wrapMode === Text.NoWrap) {
                    result.push(item.text + " (" + Math.round(item.implicitWidth)
                                + " > " + Math.round(item.width) + ")");
                }
            }
            const kids = item.children || [];
            for (let i = 0; i < kids.length; ++i)
                walk(kids[i]);
        }
        walk(app.contentItem);
        app.overflowResult = result;
    }

    onPageChanged: {
        if (!App.settings.animations)
            return;
        app.pageOpacity = 0;
        app.pageOffset = 8;
        pageFade.restart();
        pageRise.restart();
    }

    NumberAnimation {
        id: pageFade
        target: app
        property: "pageOpacity"
        to: 1
        duration: 200
        easing.type: Easing.OutCubic
    }

    NumberAnimation {
        id: pageRise
        target: app
        property: "pageOffset"
        to: 0
        duration: 220
        easing.type: Easing.OutCubic
    }

    Component.onCompleted: {
        Theme.mode = App.settings.theme;
        Qt.callLater(app.focusFirst);
    }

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
        function onStreamStarted() { /* окно стрима само перекрывает Vela */ }
        function onStreamFinished(code) {
            app.visible = true;
            app.raise();
            app.requestActivate();
            app.show("home");
        }
        function onNetworkReported(report) {
            app.show("home");
            homePage.showNetworkReport(report);
        }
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

            Item {
                id: pageHost
                Layout.fillWidth: true
                Layout.fillHeight: true
                opacity: app.pageOpacity
                transform: Translate { y: app.pageOffset }

                StackLayout {
                    anchors.fill: parent
                    currentIndex: app.pageOrder.indexOf(app.page)

                HomePage {
                    id: homePage
                    onConnectClicked: App.play()
                    onSettingsClicked: app.show("settings")
                    onAddClicked: addConsoleDialog.open()
                    onPsnClicked: app.show("psn")
                    onLogsClicked: app.show("logs")
                    onControllersClicked: app.show("controllers")
                    onEditClicked: editConsoleDialog.open()
                }
                StreamPage {
                    onExitClicked: app.show("home")
                    onSettingsClicked: app.show("settings")
                }
                PsnPage { }
                SettingsPage {
                    onDone: app.show("home")
                    onLogsRequested: app.show("logs")
                    onControllersRequested: app.show("controllers")
                }
                OnboardingPage {
                    step: app.onboardingStep
                    onFinished: app.show("home")
                    onScanRequested: App.scan()
                }
                LogsPage {
                    onBackRequested: app.show("home")
                }
                ControllersPage {
                    onBackRequested: app.show("home")
                }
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
    EditConsoleDialog {
        id: editConsoleDialog
        onOpened: load()
    }

    Shortcut { sequence: "Ctrl+1"; onActivated: app.show("home") }
    Shortcut { sequence: "Ctrl+2"; onActivated: app.show("settings") }
    Shortcut { sequence: "Ctrl+3"; onActivated: app.show("stream") }
    Shortcut { sequence: "Ctrl+4"; onActivated: app.show("psn") }
    Shortcut { sequence: "Ctrl+0"; onActivated: app.show("onboarding") }

}
