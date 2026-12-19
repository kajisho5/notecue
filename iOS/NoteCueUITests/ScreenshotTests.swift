import XCTest

/// 全画面を架空の資料で開いて画面写真を撮る（見本との見比べと、App Store 用）。
/// 撮った画像は結果のファイル（.xcresult）に入り、CI が取り出す。
@MainActor
final class ScreenshotTests: XCTestCase {
    private func launch(_ arguments: [String]) -> XCUIApplication {
        let app = XCUIApplication()
        app.launchArguments = ["-demo"] + arguments
        // 言語は CI から渡す（TEST_RUNNER_DEMO_LANG=ja など）。
        if let language = ProcessInfo.processInfo.environment["DEMO_LANG"], !language.isEmpty {
            app.launchArguments += ["-AppleLanguages", "(\(language))", "-AppleLocale", language == "ja" ? "ja_JP" : "en_US"]
        }
        app.launch()
        return app
    }

    private func shoot(_ name: String) {
        Thread.sleep(forTimeInterval: 1.2)
        let attachment = XCTAttachment(screenshot: XCUIScreen.main.screenshot())
        attachment.name = name
        attachment.lifetime = .keepAlways
        add(attachment)
    }

    func testScreens() {
        let screens: [(String, [String])] = [
            ("S-01", ["-demoScreen", "library"]),
            ("S-01-empty", ["-demoScreen", "empty"]),
            ("S-01-loading", ["-demoScreen", "importing"]),
            ("S-02", ["-demoScreen", "prompter", "-demoTimer", "running"]),
            ("S-02-ready", ["-demoScreen", "first"]),
            ("S-02-nonote", ["-demoScreen", "nonote", "-demoTimer", "running"]),
            ("S-02-warn", ["-demoScreen", "prompter", "-demoTimer", "warn"]),
            ("S-02-over", ["-demoScreen", "prompter", "-demoTimer", "over"]),
            ("S-03", ["-demoScreen", "display", "-demoTimer", "running"]),
            ("S-05", ["-demoScreen", "list", "-demoTimer", "running"]),
        ]
        for (name, arguments) in screens {
            let app = launch(arguments)
            shoot(name)
            app.terminate()
        }
    }

    /// 横向き（iPhone は高さが低い2列、iPhone Duo は開いた横向き）。
    func testLandscape() {
        XCUIDevice.shared.orientation = .landscapeLeft
        defer { XCUIDevice.shared.orientation = .portrait }
        for (name, arguments) in [
            ("S-01-landscape", ["-demoScreen", "library"]),
            ("S-02-landscape", ["-demoScreen", "prompter", "-demoTimer", "running"]),
        ] {
            let app = launch(arguments)
            shoot(name)
            app.terminate()
        }
    }

    func testSettingsAndDialogs() {
        let app = launch(["-demoScreen", "library"])
        let more = app.buttons.matching(NSPredicate(format: "label CONTAINS %@ OR label CONTAINS %@", "その他の操作", "More actions")).firstMatch
        if more.waitForExistence(timeout: 5) {
            more.tap()
            shoot("S-01-menu")
            let delete = app.buttons.matching(NSPredicate(format: "label == %@ OR label == %@", "削除", "Delete")).firstMatch
            if delete.waitForExistence(timeout: 3) {
                delete.tap()
                shoot("S-01-delete")
                let cancel = app.buttons.matching(NSPredicate(format: "label == %@ OR label == %@", "キャンセル", "Cancel")).firstMatch
                if cancel.waitForExistence(timeout: 3) { cancel.tap() }
            }
        }
        let settings = app.buttons.matching(NSPredicate(format: "label == %@ OR label == %@", "設定", "Settings")).firstMatch
        if settings.waitForExistence(timeout: 5) {
            settings.tap()
            shoot("S-04")
        }
    }

    /// めくり・タイマー・閉じるの一連の動きが実際に働くことを確かめる。
    func testTurningPages() {
        let app = launch(["-demoScreen", "first"])
        let next = app.buttons.matching(NSPredicate(format: "label == %@ OR label == %@", "次へ", "Next")).firstMatch
        XCTAssertTrue(next.waitForExistence(timeout: 8))
        let back = app.buttons.matching(NSPredicate(format: "label == %@ OR label == %@", "前へ", "Back")).firstMatch
        XCTAssertFalse(back.isEnabled, "最初のスライドでは「前へ」を押せない")
        next.tap()
        XCTAssertTrue(app.staticTexts["2 / 24"].waitForExistence(timeout: 3) ||
                      app.otherElements.matching(NSPredicate(format: "label CONTAINS %@ OR label CONTAINS %@", "24枚中2枚目", "Slide 2 of 24")).firstMatch.waitForExistence(timeout: 3))
        XCTAssertTrue(back.isEnabled)
        // 最初の「次へ」で時間が動き出す（「開始」の表示が消える）
        let start = app.buttons.matching(NSPredicate(format: "label BEGINSWITH %@ OR label BEGINSWITH %@", "開始", "Start")).firstMatch
        XCTAssertFalse(start.exists, "最初の「次へ」で時間が動き出す")
        // 5枚目の次は、非表示の6枚目を飛ばして7枚目
        next.tap(); next.tap(); next.tap(); next.tap()
        XCTAssertTrue(app.descendants(matching: .any).matching(NSPredicate(format: "label CONTAINS %@ OR label CONTAINS %@", "24枚中7枚目", "Slide 7 of 24")).firstMatch.waitForExistence(timeout: 3))
        shoot("flow-after-next")
        let close = app.buttons.matching(NSPredicate(format: "label == %@ OR label == %@", "閉じる", "Close")).firstMatch
        XCTAssertTrue(close.waitForExistence(timeout: 3))
        close.tap()
        let title = app.staticTexts.matching(NSPredicate(format: "label == %@ OR label == %@", "資料", "Slides")).firstMatch
        XCTAssertTrue(title.waitForExistence(timeout: 5))
    }
}
