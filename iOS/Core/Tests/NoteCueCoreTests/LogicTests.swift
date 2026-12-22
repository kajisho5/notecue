import Foundation
import Testing
@testable import NoteCueCore

private func slides(hidden: Set<Int>, count: Int) -> [Slide] {
    (0 ..< count).map { Slide(id: $0, isHidden: hidden.contains($0)) }
}

@Suite struct SlideNavigatorTests {
    @Test func skipsHiddenSlidesWithButtons() {
        var nav = SlideNavigator(slides: slides(hidden: [1, 2], count: 5), skipHidden: true, index: 0)
        #expect(nav.previousIndex == nil)
        let moved1 = nav.goNext()
        #expect(moved1)
        #expect(nav.index == 3)
        let moved2 = nav.goPrevious()
        #expect(moved2)
        #expect(nav.index == 0)
        let moved3 = nav.goPrevious()
        #expect(moved3 == false)
    }

    @Test func showsHiddenSlidesWhenNotSkipping() {
        var nav = SlideNavigator(slides: slides(hidden: [1], count: 3), skipHidden: false, index: 0)
        nav.goNext()
        #expect(nav.index == 1)
    }

    @Test func canJumpToHiddenSlideFromList() {
        var nav = SlideNavigator(slides: slides(hidden: [2], count: 5), skipHidden: true, index: 0)
        nav.jump(to: 2)
        #expect(nav.index == 2)
        #expect(nav.nextIndex == 3)
        #expect(nav.previousIndex == 1)
        nav.jump(to: 99)
        #expect(nav.index == 2)
    }

    @Test func stopsAtTheEnds() {
        var nav = SlideNavigator(slides: slides(hidden: [4], count: 5), skipHidden: true, index: 3)
        #expect(nav.nextIndex == nil)
        let moved4 = nav.goNext()
        #expect(moved4 == false)
        #expect(nav.index == 3)
    }

    @Test func showsEverythingWhenAllSlidesAreHidden() {
        var nav = SlideNavigator(slides: slides(hidden: [0, 1, 2], count: 3), skipHidden: true, index: 0)
        let moved5 = nav.goNext()
        #expect(moved5)
        #expect(nav.index == 1)
    }

    @Test func clampsTheStartingIndex() {
        #expect(SlideNavigator(slides: slides(hidden: [], count: 3), skipHidden: true, index: 10).index == 2)
        #expect(SlideNavigator(slides: slides(hidden: [], count: 3), skipHidden: true, index: -4).index == 0)
    }

    @Test func startsAtFirstVisibleSlide() {
        #expect(SlideNavigator.startIndex(slides: slides(hidden: [0, 1], count: 4), skipHidden: true) == 2)
        #expect(SlideNavigator.startIndex(slides: slides(hidden: [0, 1], count: 4), skipHidden: false) == 0)
        #expect(SlideNavigator.startIndex(slides: slides(hidden: [0, 1], count: 2), skipHidden: true) == 0)
    }
}

@Suite struct TalkTimerTests {
    let t0 = Date(timeIntervalSince1970: 1_000_000)

    @Test func countsDownWithATarget() {
        var timer = TalkTimer(target: 20 * 60)
        #expect(timer.display(now: t0) == .init(phase: .ready, seconds: 1200, countsDown: true, isOver: false))
        timer.start(now: t0)
        #expect(timer.display(now: t0 + 760) == .init(phase: .running, seconds: 440, countsDown: true, isOver: false))
        #expect(timer.display(now: t0 + 1080).phase == .running)       // ちょうど残り2分
        #expect(timer.display(now: t0 + 1088) == .init(phase: .warning, seconds: 112, countsDown: true, isOver: false))
        #expect(timer.display(now: t0 + 1235) == .init(phase: .over, seconds: 35, countsDown: true, isOver: true))
    }

    @Test func countsUpWithoutATarget() {
        var timer = TalkTimer()
        #expect(timer.display(now: t0).phase == .ready)
        timer.start(now: t0)
        #expect(timer.display(now: t0 + 760) == .init(phase: .running, seconds: 760, countsDown: false, isOver: false))
    }

    @Test func pausesResumesAndResets() {
        var timer = TalkTimer(target: 600)
        timer.start(now: t0)
        timer.pause(now: t0 + 100)
        #expect(timer.isPaused)
        #expect(timer.display(now: t0 + 500) == .init(phase: .paused, seconds: 500, countsDown: true, isOver: false))
        timer.resume(now: t0 + 500)
        #expect(timer.display(now: t0 + 550).seconds == 450)
        timer.reset()
        #expect(timer.isReady)
        #expect(timer.elapsed(now: t0 + 9999) == 0)
    }

    @Test func recomputesWhenTargetChangesWhileRunning() {
        var timer = TalkTimer(target: 600)
        timer.start(now: t0)
        timer.target = 900
        #expect(timer.display(now: t0 + 300).seconds == 600)
        timer.target = nil
        #expect(timer.display(now: t0 + 300) == .init(phase: .running, seconds: 300, countsDown: false, isOver: false))
    }

    @Test func startOnlyWorksFromReady() {
        var timer = TalkTimer(target: 600)
        timer.start(now: t0)
        timer.start(now: t0 + 50)
        #expect(timer.elapsed(now: t0 + 60) == 60)
    }

    @Test func formatsClock() {
        #expect(TalkTimer.clock(0) == "0:00")
        #expect(TalkTimer.clock(112) == "1:52")
        #expect(TalkTimer.clock(1200) == "20:00")
        #expect(TalkTimer.clock(3920) == "1:05:20")
    }
}

@Suite struct DeckStorageTests {
    @Test func savesLoadsAndDeletes() throws {
        let root = FileManager.default.temporaryDirectory.appendingPathComponent("notecue-\(UUID().uuidString)")
        defer { try? FileManager.default.removeItem(at: root) }
        let storage = DeckStorage(root: root)
        #expect(storage.loadAll().isEmpty)

        var deck = Deck(title: "みどり町 朝市のご案内", importedAt: Date(timeIntervalSince1970: 1_700_000_000),
                        targetSeconds: 1200,
                        slides: [Slide(id: 0, title: "はじめに", notes: [NoteParagraph(text: "おはようございます。", isBold: true)],
                                       thumbnailFile: "thumb-0.jpg"),
                                 Slide(id: 1, isHidden: true)])
        try storage.save(deck)
        try storage.write(Data([1, 2, 3]), deck: deck.id, file: "thumb-0.jpg")
        #expect(storage.loadAll() == [deck])
        #expect(try Data(contentsOf: storage.fileURL(deck: deck.id, file: "thumb-0.jpg")) == Data([1, 2, 3]))

        deck.lastSlideIndex = 1
        deck.title = "朝市"
        try storage.save(deck)
        #expect(storage.loadAll() == [deck])

        // 途中でやめた取り込みのフォルダは片付ける
        let orphan = UUID()
        try storage.write(Data([9]), deck: orphan, file: "thumb-0.jpg")
        storage.removeIncomplete()
        #expect(FileManager.default.fileExists(atPath: storage.directory(for: orphan).path) == false)
        #expect(storage.loadAll().count == 1)

        try storage.delete(deck.id)
        #expect(storage.loadAll().isEmpty)
    }

    @Test func sortsByLastOpenedThenImported() {
        let a = Deck(title: "A", importedAt: Date(timeIntervalSince1970: 100), slides: [])
        let b = Deck(title: "B", importedAt: Date(timeIntervalSince1970: 50), lastOpenedAt: Date(timeIntervalSince1970: 200), slides: [])
        #expect([a, b].sorted { $0.sortDate > $1.sortDate }.map(\.title) == ["B", "A"])
    }

    @Test func leadJoinsParagraphsOnOneLine() {
        let slide = Slide(id: 0, notes: [NoteParagraph(text: "ご予約は\n本日18時から。"), NoteParagraph(text: "特設ページで。")])
        #expect(slide.notesLead == "ご予約は 本日18時から。 特設ページで。")
        #expect(Slide(id: 1).notesLead == nil)
    }
}
