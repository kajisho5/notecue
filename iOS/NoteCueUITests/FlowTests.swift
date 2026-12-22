import XCTest

/// 操作の流れを確かめる（見た目ではなく動き）。文字は日本語で動かす。
@MainActor
final class FlowTests: XCTestCase {
    private let japanese = ["-AppleLanguages", "(ja)", "-AppleLocale", "ja_JP"]

    override func setUp() async throws {
        continueAfterFailure = false
        // 前のテストが途中で落ちても、向きを引きずらない。
        XCUIDevice.shared.orientation = .portrait
    }

    private func launch(_ arguments: [String]) -> XCUIApplication {
        let app = XCUIApplication()
        app.launchArguments = arguments + japanese
        app.launch()
        return app
    }

    private func button(_ app: XCUIApplication, _ label: String) -> XCUIElement {
        app.buttons.matching(NSPredicate(format: "label == %@", label)).firstMatch
    }

    private func isAt(_ app: XCUIApplication, _ number: Int, timeout: TimeInterval = 5) -> Bool {
        app.descendants(matching: .any)
            .matching(NSPredicate(format: "label CONTAINS %@", "24枚中\(number)枚目"))
            .firstMatch.waitForExistence(timeout: timeout)
    }

    private func shoot(_ name: String) {
        let attachment = XCTAttachment(screenshot: XCUIScreen.main.screenshot())
        attachment.name = name
        attachment.lifetime = .keepAlways
        add(attachment)
    }

    /// iPad に外付けのキーボードをつないだときの、矢印とスペース。
    func testKeys() {
        let app = launch(["-demo", "-demoScreen", "first"])
        XCTAssertTrue(isAt(app, 1, timeout: 15))
        app.typeKey(.rightArrow, modifierFlags: [])
        Thread.sleep(forTimeInterval: 1)
        shoot("flow-keys-right")
        XCTAssertTrue(isAt(app, 2), "→ で次へ")
        app.typeKey(.leftArrow, modifierFlags: [])
        XCTAssertTrue(isAt(app, 1), "← で前へ")
        app.typeKey(.space, modifierFlags: [])
        XCTAssertTrue(isAt(app, 2), "スペースで次へ")
        // 1回押したら1枚だけ進む（メニューの割り当てと二重に効かない）。
        Thread.sleep(forTimeInterval: 1)
        XCTAssertTrue(isAt(app, 2), "1枚だけ進む")
    }

    /// 「文字と時間」を出したまま後ろの「一覧」を押すと、一覧に入れ替わる（せまい画面だけ）。
    func testListWhileDisplaySheetIsOpen() throws {
        let app = launch(["-demo", "-demoScreen", "first"])
        let list = button(app, "一覧")
        guard list.waitForExistence(timeout: 15) else { throw XCTSkip("広い画面では一覧が常に出ている") }
        button(app, "文字と時間").tap()
        XCTAssertTrue(app.navigationBars["文字と時間"].waitForExistence(timeout: 5))
        list.tap()
        Thread.sleep(forTimeInterval: 2)
        shoot("flow-list-after-tap")
        XCTAssertTrue(app.navigationBars["スライド一覧"].waitForExistence(timeout: 5))
        shoot("flow-list-over-display")
    }

    /// 「画面に合わせる」を切ると、短いノートの文字が小さくなる。最後に元へ戻す。
    func testFitToScreen() {
        let app = launch(["-demo", "-demoScreen", "prompter"])
        XCTAssertTrue(isAt(app, 7, timeout: 15))
        let first = app.staticTexts.matching(NSPredicate(format: "label BEGINSWITH %@", "ここで価格を発表")).firstMatch
        XCTAssertTrue(first.waitForExistence(timeout: 5))
        shoot("flow-fit-on")
        let fitted = first.frame.height
        func flip() {
            button(app, "文字と時間").tap()
            let toggle = app.switches["画面に合わせる"].firstMatch
            XCTAssertTrue(toggle.waitForExistence(timeout: 5))
            // 行の右端のつまみを押す。
            toggle.coordinate(withNormalizedOffset: CGVector(dx: 0.93, dy: 0.5)).tap()
            app.navigationBars["文字と時間"].buttons.firstMatch.tap()
            Thread.sleep(forTimeInterval: 1)
        }
        flip()
        shoot("flow-fit-off")
        XCTAssertLessThan(first.frame.height, fitted, "切ると、選んだ大きさに戻る")
        flip()
        XCTAssertEqual(first.frame.height, fitted, accuracy: 1)
    }

    /// 向きを変えても、読んでいた段落のまま。
    func testKeepsReadingPositionAcrossRotation() throws {
        XCUIDevice.shared.orientation = .portrait
        defer { XCUIDevice.shared.orientation = .portrait }
        let app = launch(["-demo", "-demoScreen", "prompter", "-textScaleIndex", "<integer>5</integer>"])
        XCTAssertTrue(isAt(app, 7, timeout: 15))
        let first = app.staticTexts.matching(NSPredicate(format: "label BEGINSWITH %@", "ここで価格を発表")).firstMatch
        XCTAssertTrue(first.waitForExistence(timeout: 5))
        shoot("flow-rotate-0")
        app.scrollViews.firstMatch.swipeUp()
        app.scrollViews.firstMatch.swipeUp()
        Thread.sleep(forTimeInterval: 1)
        shoot("flow-rotate-1")
        let before = first.exists && first.isHittable
        if before, UIDevice.current.userInterfaceIdiom == .pad { throw XCTSkip("全部入っていて、動かす必要がない") }
        XCTAssertFalse(before, "払ったあとは最初の段落が見えない")
        XCUIDevice.shared.orientation = .landscapeLeft
        Thread.sleep(forTimeInterval: 2)
        shoot("flow-rotate-2")
        XCTAssertFalse(first.exists && first.isHittable, "向きを変えても最初の段落に戻らない")
    }

    /// ホーム画面のアイコンを写真に残す（見た目は人が確かめる）。
    func testHomeScreenIcon() {
        let app = launch(["-demo", "-demoScreen", "library"])
        XCTAssertTrue(app.staticTexts["資料"].waitForExistence(timeout: 15))
        XCUIDevice.shared.press(.home)
        Thread.sleep(forTimeInterval: 2)
        shoot("flow-home-icon")
    }

    /// サンプルを取り込んで開き、アプリが終わっても次は続きから開く。
    func testReopensWhereItWas() {
        var app = launch([])
        let sample = button(app, "サンプルで試す")
        if sample.waitForExistence(timeout: 10) { sample.tap() }
        let next = button(app, "次へ")
        XCTAssertTrue(next.waitForExistence(timeout: 15), "サンプルのカンペ表示が開く")
        next.tap()
        let second = app.descendants(matching: .any).matching(NSPredicate(format: "label CONTAINS %@", "6枚中2枚目")).firstMatch
        XCTAssertTrue(second.waitForExistence(timeout: 5))
        app.terminate()
        app = launch([])
        XCTAssertTrue(app.descendants(matching: .any).matching(NSPredicate(format: "label CONTAINS %@", "6枚中2枚目")).firstMatch
            .waitForExistence(timeout: 15), "同じ資料の同じスライドに戻る")
        button(app, "閉じる").tap()
        XCTAssertTrue(app.staticTexts["資料"].waitForExistence(timeout: 5))
        app.terminate()
        app = launch([])
        XCTAssertTrue(app.staticTexts["資料"].waitForExistence(timeout: 10), "閉じたあとは一覧から始まる")
    }
}
