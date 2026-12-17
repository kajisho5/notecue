import Foundation
import NoteCueCore

/// 画面写真と見た目の確認のための仕組み。起動引数 `-demo` を付けたときだけ動く。
/// 架空の資料を入れ、指定の画面と状態で開く。
///   -demo                  架空の資料4つを入れた一覧
///   -demoScreen <名前>      empty / library / importing / prompter / list / display / nonote / first
///   -demoTimer <名前>       ready / running / warn / over
enum DemoMode {
    static var isRequested: Bool { ProcessInfo.processInfo.arguments.contains("-demo") }

    private static func value(_ name: String) -> String? {
        let arguments = ProcessInfo.processInfo.arguments
        guard let index = arguments.firstIndex(of: name), index + 1 < arguments.count else { return nil }
        return arguments[index + 1]
    }

    /// 画面写真用の保存先（ふだんの保存先とは別。起動のたびに作り直す）。
    static var storageRoot: URL? {
        guard isRequested else { return nil }
        let root = URL.temporaryDirectory.appendingPathComponent("DemoDecks", isDirectory: true)
        try? FileManager.default.removeItem(at: root)
        return root
    }

    static var timerState: String { value("-demoTimer") ?? "ready" }

    @MainActor
    static func applyIfRequested(store: LibraryStore) {
        guard isRequested else { return }
        let screen = value("-demoScreen") ?? "library"
        guard screen != "empty" else { return }

        let japanese = (Bundle.main.preferredLocalizations.first ?? "en").hasPrefix("ja")
        let now = Date()
        let day: TimeInterval = 24 * 60 * 60
        func filler(_ count: Int) -> [Slide] {
            (0 ..< count).map { Slide(id: $0, title: nil, notes: [NoteParagraph(text: "…")]) }
        }

        if let url = Bundle.main.url(forResource: japanese ? "Demo-ja" : "Demo-en", withExtension: "pptx") {
            store.addDemoDeck(url: url, title: japanese ? "春の新作発表会" : "Spring Product Launch") { deck in
                deck.lastOpenedAt = now
                deck.targetSeconds = 20 * 60
                deck.lastSlideIndex = switch screen {
                case "first": 0
                case "nonote": 8
                default: timerState == "over" ? 22 : (timerState == "warn" ? 21 : 6)
                }
            }
        }
        store.addDemoDeck(Deck(title: japanese ? "はじめての家庭菜園 講座" : "Kitchen Garden Basics",
                               importedAt: now - 3 * day, lastOpenedAt: now - day, slides: filler(12)))
        store.addDemoDeck(Deck(title: japanese ? "新人研修 1日目" : "New Staff Training, Day 1",
                               importedAt: now - 20 * day, lastOpenedAt: now - 14 * day, slides: filler(38)))
        store.addDemoDeck(Deck(title: L.sampleDeckTitle, importedAt: now - 30 * day, isSample: true, slides: filler(6)))

        switch screen {
        case "importing":
            store.showDemoImport(name: japanese ? "秋の文化祭 説明会" : "Autumn Festival Briefing", done: 12, total: 30)
        case "prompter", "list", "display", "nonote", "first":
            if let deck = store.decks.first(where: { $0.targetSeconds != nil }) {
                store.demoScreen = screen
                store.openDeckID = deck.id
            }
        default:
            break
        }
    }
}
