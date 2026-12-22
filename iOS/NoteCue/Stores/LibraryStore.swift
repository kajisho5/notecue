import Foundation
import NoteCueCore
import Observation

/// 資料の一覧。取り込み・削除・名前の変更・保存を受け持つ。
@MainActor
@Observable
final class LibraryStore {
    struct Importing: Equatable {
        var name: String
        var done: Int
        var total: Int
    }

    /// 最後に開いた日時（まだなら取り込んだ日時）の新しい順。
    var decks: [Deck] = []
    /// 取り込み中の1件。
    var importing: Importing?
    /// カンペ表示で開いている資料。nil なら一覧。
    var openDeckID: UUID? {
        didSet { rememberOpenDeck() }
    }
    /// 前回の続きとして起動時に開いた資料。操作を始めるまでの間だけ入っている。
    @ObservationIgnored private var restoredDeckID: UUID?
    /// 取り込みのエラー（一覧でアラートにする）。
    var importError: ImportError?
    /// ノートが1つもない資料を取り込んだ直後の知らせ。
    var noNotesDeckID: UUID?
    /// いま開いているカンペ表示（メニューバーと外付けキーボードの操作先）。
    weak var activePrompter: PrompterModel?
    /// ファイルを選ぶ画面を出す。
    var isPickerPresented = false

    /// 画面写真用に開く画面（-demoScreen）。ふだんは nil。
    var demoScreen: String?

    let storage: DeckStorage
    private var queue: [(url: URL, name: String)] = []
    private var task: Task<Void, Never>?
    private var isOpeningSample = false
    private let inbox: URL

    init(root: URL? = nil) {
        let base = root ?? DemoMode.storageRoot ?? URL.applicationSupportDirectory.appendingPathComponent("Decks", isDirectory: true)
        try? FileManager.default.createDirectory(at: base, withIntermediateDirectories: true)
        storage = DeckStorage(root: base)
        inbox = URL.temporaryDirectory.appendingPathComponent("Incoming", isDirectory: true)
        try? FileManager.default.removeItem(at: inbox)
        try? FileManager.default.createDirectory(at: inbox, withIntermediateDirectories: true)
        storage.removeIncomplete()
        decks = storage.loadAll()
        sort()
        restoreOpenDeck()
    }

    // MARK: - 続きから開く

    /// 裏にいる間に iOS がアプリを終わらせても、次に開いたときに同じ資料の同じスライドに戻す。
    private func restoreOpenDeck() {
        guard !DemoMode.isRequested,
              let text = UserDefaults.standard.string(forKey: DisplayKeys.openDeck),
              let id = UUID(uuidString: text), deck(id) != nil else { return }
        restoredDeckID = id
        openDeckID = id
    }

    private func rememberOpenDeck() {
        guard !DemoMode.isRequested else { return }
        UserDefaults.standard.set(openDeckID?.uuidString, forKey: DisplayKeys.openDeck)
    }

    /// カンペ表示で操作を始めた。ここからは、ファイルが届いても閉じない。
    func noteUse() {
        restoredDeckID = nil
    }

    /// ほかのアプリの「NoteCue で開く」。起動時に前回の続きを開いただけなら、それを閉じて届いた資料を優先する。
    func openFromOutside(_ url: URL) {
        if let restoredDeckID, restoredDeckID == openDeckID { closePrompter() }
        restoredDeckID = nil
        enqueue(url)
    }

    func deck(_ id: UUID?) -> Deck? {
        guard let id else { return nil }
        return decks.first { $0.id == id }
    }

    func thumbnailURL(deck: Deck, slide: Slide) -> URL? {
        slide.thumbnailFile.map { storage.fileURL(deck: deck.id, file: $0) }
    }

    func sort() {
        decks.sort { $0.sortDate > $1.sortDate }
    }

    // MARK: - 取り込み

    /// ファイルアプリ・共有メニュー・ドラッグ＆ドロップのどれから来ても、ここを通る。
    /// 手元に写しを作ってから順番に取り込む（元のファイルには触らない）。
    func enqueue(_ url: URL) {
        let scoped = url.startAccessingSecurityScopedResource()
        defer { if scoped { url.stopAccessingSecurityScopedResource() } }
        let name = url.deletingPathExtension().lastPathComponent
        let copy = inbox.appendingPathComponent(UUID().uuidString + "." + url.pathExtension)
        do {
            try FileManager.default.copyItem(at: url, to: copy)
        } catch let error as CocoaError where error.code == .fileWriteOutOfSpace {
            report(.diskFull)
            return
        } catch {
            report(.notPptx)
            return
        }
        // 共有メニューから届いた分は、iOS がアプリの中の Inbox に写しを置く。使い終わったので消す。
        let source = url.resolvingSymlinksInPath()
        if source.isFileURL, source.deletingLastPathComponent().lastPathComponent == "Inbox",
           source.path.hasPrefix(URL.documentsDirectory.resolvingSymlinksInPath().path) {
            try? FileManager.default.removeItem(at: url)
        }
        queue.append((copy, name))
        startNextIfIdle()
    }

    func cancelImport() {
        task?.cancel()
    }

    private func report(_ error: ImportError) {
        if error != .cancelled { importError = error }
    }

    private func startNextIfIdle() {
        guard task == nil, !queue.isEmpty else { return }
        let (url, name) = queue.removeFirst()
        importing = Importing(name: name, done: 0, total: 0)
        let storage = storage
        let id = UUID()
        let report: @Sendable (Int, Int) async -> Void = { [weak self] done, total in
            await self?.progress(done: done, total: total)
        }
        task = Task { [weak self] in
            // 画面と切り離して動かす。「やめる」が中まで届くように、取り消しを手で伝える。
            let worker = Task.detached(priority: .userInitiated) {
                await LibraryStore.importDeck(url: url, name: name, id: id, storage: storage, progress: report)
            }
            let result = await withTaskCancellationHandler {
                await worker.value
            } onCancel: {
                worker.cancel()
            }
            try? FileManager.default.removeItem(at: url)
            self?.finish(result)
        }
    }

    private func progress(done: Int, total: Int) {
        importing?.done = done
        importing?.total = total
    }

    private func finish(_ result: Result<Deck, ImportError>) {
        task = nil
        importing = nil
        switch result {
        case .success(let deck):
            decks.append(deck)
            sort()
            // カンペ表示中に届いた分は、一覧に足すだけにする。
            if openDeckID == nil {
                if deck.hasAnyNotes { open(deck.id) } else { noNotesDeckID = deck.id }
            }
        case .failure(let error):
            report(error)
        }
        startNextIfIdle()
    }

    /// 画面と切り離した取り込みの本体。途中でやめたら、取り出した分を捨てる。
    nonisolated static func importDeck(
        url: URL, name: String, id: UUID, storage: DeckStorage,
        progress: @Sendable (Int, Int) async -> Void
    ) async -> Result<Deck, ImportError> {
        do {
            let reader = try PptxReader(url: url)
            await progress(0, reader.slideCount)
            var slides: [Slide] = []
            for index in 0 ..< reader.slideCount {
                if Task.isCancelled { throw ImportError.cancelled }
                let parsed = try reader.readSlide(at: index)
                var slide = parsed.slide
                if let path = parsed.picturePath, let data = reader.data(at: path),
                   let jpeg = Thumbnailer.jpeg(from: data) {
                    let file = "thumb-\(index).jpg"
                    try storage.write(jpeg, deck: id, file: file)
                    slide.thumbnailFile = file
                }
                slides.append(slide)
                await progress(index + 1, reader.slideCount)
            }
            if Task.isCancelled { throw ImportError.cancelled }
            let skipHidden = UserDefaults.standard.object(forKey: DisplayKeys.skipHidden) as? Bool ?? true
            let deck = Deck(id: id, title: name, importedAt: Date(),
                            lastSlideIndex: SlideNavigator.startIndex(slides: slides, skipHidden: skipHidden),
                            slideAspect: reader.slideAspect, slides: slides)
            try storage.save(deck)
            return .success(deck)
        } catch let error as ImportError {
            try? storage.delete(id)
            return .failure(error)
        } catch let error as CocoaError where error.code == .fileWriteOutOfSpace {
            try? storage.delete(id)
            return .failure(.diskFull)
        } catch {
            try? storage.delete(id)
            return .failure(.notPptx)
        }
    }

    // MARK: - 一覧の操作

    func open(_ id: UUID) {
        guard var deck = deck(id) else { return }
        deck.lastOpenedAt = Date()
        update(deck)
        openDeckID = id
    }

    func closePrompter() {
        openDeckID = nil
        sort()
    }

    /// 位置や持ち時間の変更を保存する。並びは一覧に戻ったときに直す。
    func update(_ deck: Deck) {
        noteUse()
        guard let index = decks.firstIndex(where: { $0.id == deck.id }) else { return }
        decks[index] = deck
        try? storage.save(deck)
    }

    func rename(_ id: UUID, to title: String) {
        let trimmed = title.trimmingCharacters(in: .whitespacesAndNewlines)
        guard !trimmed.isEmpty, var deck = deck(id) else { return }
        deck.title = trimmed
        update(deck)
    }

    func delete(_ id: UUID) {
        decks.removeAll { $0.id == id }
        try? storage.delete(id)
    }

    // MARK: - 評価のお願い

    private var reviewTiming: ReviewTiming {
        get {
            UserDefaults.standard.data(forKey: DisplayKeys.reviewTiming)
                .flatMap { try? JSONDecoder().decode(ReviewTiming.self, from: $0) } ?? ReviewTiming()
        }
        set { UserDefaults.standard.set(try? JSONEncoder().encode(newValue), forKey: DisplayKeys.reviewTiming) }
    }

    func noteFinishedTalk() {
        guard !DemoMode.isRequested else { return }
        reviewTiming.talkFinished()
    }

    /// 一覧に戻って落ち着いたところで、いま頼んでよければ true（頼んだことを記録する）。
    func takeReviewRequest() -> Bool {
        guard !DemoMode.isRequested, openDeckID == nil, importing == nil, importError == nil, !isPickerPresented,
              reviewTiming.shouldAsk(now: Date()) else { return false }
        reviewTiming.asked(now: Date())
        return true
    }

    // MARK: - サンプル

    /// 一覧にサンプルがあればそれを開き、消してあれば足し直してから開く。
    func openSample() {
        if let sample = decks.first(where: \.isSample) {
            open(sample.id)
            return
        }
        // 続けて2回押しても、サンプルを2つ作らない。
        guard !isOpeningSample else { return }
        let language = Bundle.main.preferredLocalizations.first ?? "en"
        let file = language.hasPrefix("ja") ? "Sample-ja" : "Sample-en"
        guard let url = Bundle.main.url(forResource: file, withExtension: "pptx") else { return }
        let id = UUID()
        let storage = storage
        let title = L.sampleDeckTitle
        isOpeningSample = true
        Task {
            defer { isOpeningSample = false }
            let result = await Task.detached {
                await LibraryStore.importDeck(url: url, name: title, id: id, storage: storage) { _, _ in }
            }.value
            guard case .success(var deck) = result else {
                if case .failure(let error) = result { report(error) }
                return
            }
            deck.isSample = true
            try? storage.save(deck)
            decks.append(deck)
            sort()
            open(deck.id)
        }
    }
}

// MARK: - 画面写真用（起動引数 -demo のときだけ呼ばれる）

extension LibraryStore {
    func addDemoDeck(_ deck: Deck) {
        try? storage.save(deck)
        decks.append(deck)
        sort()
    }

    /// 同梱の架空の pptx を、ふだんと同じ取り込みの処理で読む。
    func addDemoDeck(url: URL, title: String, adjust: (inout Deck) -> Void) {
        guard let reader = try? PptxReader(url: url) else { return }
        let id = UUID()
        var slides: [Slide] = []
        for index in 0 ..< reader.slideCount {
            guard let parsed = try? reader.readSlide(at: index) else { continue }
            var slide = parsed.slide
            if let path = parsed.picturePath, let data = reader.data(at: path),
               let jpeg = Thumbnailer.jpeg(from: data) {
                let file = "thumb-\(index).jpg"
                try? storage.write(jpeg, deck: id, file: file)
                slide.thumbnailFile = file
            }
            slides.append(slide)
        }
        var deck = Deck(id: id, title: title, importedAt: Date(), slideAspect: reader.slideAspect, slides: slides)
        adjust(&deck)
        addDemoDeck(deck)
    }

    func showDemoImport(name: String, done: Int, total: Int) {
        importing = Importing(name: name, done: done, total: total)
    }
}

/// 全資料で共通の表示の設定（UserDefaults の鍵）。
enum DisplayKeys {
    static let textScaleIndex = "textScaleIndex"
    static let lineSpacingIndex = "lineSpacingIndex"
    static let skipHidden = "skipHidden"
    static let fitToScreen = "fitToScreen"
    /// カンペ表示で開いている資料（設定ではなく、続きから開くための控え）。
    static let openDeck = "openDeckID"
    /// 評価のお願いを出す時期の控え（端末の中だけ）。
    static let reviewTiming = "reviewTiming"
}
