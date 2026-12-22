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

    /// 開いているシート。同時に出せるのは1つなので、1つの値で持つ。
    enum Sheet: String, Identifiable {
        case slideList, display
        var id: String { rawValue }
    }

    var sheet: Sheet?
    /// 今のシートが閉じ終わったら開くシート。
    @ObservationIgnored private var pendingSheet: Sheet?

    /// シートを開く。別のシートが出ているときは、それを閉じ終えてから開く（そのまま差し替えても、新しいシートは出ない）。
    func present(_ next: Sheet) {
        if sheet == nil {
            sheet = next
        } else if sheet != next {
            pendingSheet = next
            sheet = nil
        }
    }

    /// シートが閉じ終わったとき。
    func sheetDidDismiss() {
        guard let next = pendingSheet else { return }
        pendingSheet = nil
        sheet = next
    }

    /// 本文のいちばん上に見えている段落。向きを変えたり iPhone Duo を開閉したりしても、同じ所から読めるようにする。
    @ObservationIgnored var topParagraph: Int?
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
        case "list": sheet = .slideList
        case "display": sheet = .display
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
        movedForward = true
        guard navigator.goNext() else { return }
        // 「開始」を押し忘れても、最初の「次へ」で時間が動き出す。最後のスライドで押しただけでは動かさない。
        if timer.isReady { timer.start(now: Date()) }
        savePosition()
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
        topParagraph = nil
        deck.lastSlideIndex = navigator.index
        store.update(deck)
    }

    // MARK: - 時間

    func startTimer() {
        timer.start(now: Date())
        store.noteUse()
    }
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

    /// Esc。シートが開いていれば、まずシートだけを閉じる。
    func escape() {
        if sheet != nil { sheet = nil } else { close() }
    }

    func close() {
        // 自分の資料で、時間を動かして最後まで進めたら「発表を1回終えた」と数える。
        if !deck.isSample, !timer.isReady, !canGoNext { store.noteFinishedTalk() }
        store.closePrompter()
    }
}
