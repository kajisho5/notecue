import Foundation
import NoteCueCore
import Observation

/// カンペ表示1回ぶんの状態（今の位置、めくり、タイマー、持ち時間）。
@MainActor
@Observable
final class PrompterModel {
    private(set) var deck: Deck
    private(set) var navigator: SlideNavigator
    private(set) var timer: TalkTimer
    /// めくった向き（切り替えの動きに使う）。
    private(set) var movedForward = true

    var isDisplaySheetPresented = false
    var isSlideListPresented = false
    /// 広い画面で、左の列にスライド一覧が出ている。
    var showsListColumn = false

    private let store: LibraryStore

    init(deck: Deck, store: LibraryStore, skipHidden: Bool) {
        self.deck = deck
        self.store = store
        navigator = SlideNavigator(slides: deck.slides, skipHidden: skipHidden, index: deck.lastSlideIndex)
        timer = TalkTimer(target: deck.targetSeconds)
        if DemoMode.isRequested { applyDemo() }
    }

    /// 画面写真用に、時間とシートの状態を作る。
    private func applyDemo() {
        let elapsed: TimeInterval? = switch DemoMode.timerState {
        case "running": 12 * 60 + 40
        case "warn": 18 * 60 + 8
        case "over": 20 * 60 + 35
        default: nil
        }
        if let elapsed { timer.start(now: Date() - elapsed) }
        switch store.demoScreen {
        case "list": isSlideListPresented = true
        case "display": isDisplaySheetPresented = true
        default: break
        }
    }

    var index: Int { navigator.index }
    var count: Int { deck.slides.count }
    var current: Slide { deck.slides[navigator.index] }
    var nextSlide: Slide? { navigator.nextIndex.map { deck.slides[$0] } }
    var canGoNext: Bool { navigator.nextIndex != nil }
    var canGoPrevious: Bool { navigator.previousIndex != nil }

    var skipHidden: Bool {
        get { navigator.skipHidden }
        set { navigator.skipHidden = newValue }
    }

    func thumbnailURL(for slide: Slide) -> URL? {
        store.thumbnailURL(deck: deck, slide: slide)
    }

    func goNext() {
        // 「開始」を押し忘れても、最初の「次へ」で時間が動き出す。
        if timer.isReady { timer.start(now: Date()) }
        movedForward = true
        if navigator.goNext() { savePosition() }
    }

    func goPrevious() {
        movedForward = false
        if navigator.goPrevious() { savePosition() }
    }

    func jump(to index: Int) {
        movedForward = index >= navigator.index
        navigator.jump(to: index)
        savePosition()
    }

    private func savePosition() {
        deck.lastSlideIndex = navigator.index
        store.update(deck)
    }

    // MARK: - 時間

    func startTimer() { timer.start(now: Date()) }
    func pauseTimer() { timer.pause(now: Date()) }
    func resumeTimer() { timer.resume(now: Date()) }
    func resetTimer() { timer.reset() }

    /// 持ち時間（分）。0 は「なし」。
    var targetMinutes: Int {
        get { (deck.targetSeconds ?? 0) / 60 }
        set {
            let minutes = min(max(newValue, 0), DisplayOptions.maxTargetMinutes)
            deck.targetSeconds = minutes == 0 ? nil : minutes * 60
            timer.target = deck.targetSeconds
            store.update(deck)
        }
    }

    func close() {
        store.closePrompter()
    }
}
