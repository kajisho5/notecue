import Foundation

/// ノートの1段落。pptx で段落全体が太字なら `isBold` が立つ。
public struct NoteParagraph: Codable, Equatable, Sendable {
    public var text: String
    public var isBold: Bool

    public init(text: String, isBold: Bool = false) {
        self.text = text
        self.isBold = isBold
    }
}

/// pptx の1枚。
public struct Slide: Codable, Identifiable, Equatable, Sendable {
    /// 並び順（0 始まり）。画面に出す番号は `id + 1`。
    public var id: Int
    public var title: String?
    public var isHidden: Bool
    /// 空ならノートなし。
    public var notes: [NoteParagraph]
    /// 小さな絵のファイル名（資料のフォルダの中）。なければ nil。
    public var thumbnailFile: String?

    public init(id: Int, title: String? = nil, isHidden: Bool = false,
                notes: [NoteParagraph] = [], thumbnailFile: String? = nil) {
        self.id = id
        self.title = title
        self.isHidden = isHidden
        self.notes = notes
        self.thumbnailFile = thumbnailFile
    }

    public var hasNotes: Bool { !notes.isEmpty }

    /// 「次」の出だしに使う1行（改行は空白にする）。
    public var notesLead: String? {
        guard let first = notes.first else { return nil }
        let joined = ([first.text] + notes.dropFirst().prefix(2).map(\.text)).joined(separator: " ")
        return joined.replacingOccurrences(of: "\n", with: " ")
    }
}

/// 取り込んだ pptx 1つ（画面では「資料」と呼ぶ）。
public struct Deck: Codable, Identifiable, Equatable, Sendable {
    public var id: UUID
    public var title: String
    public var importedAt: Date
    public var lastOpenedAt: Date?
    /// 続きから開く位置（0 始まり）。
    public var lastSlideIndex: Int
    /// 持ち時間（秒）。nil は「なし」。
    public var targetSeconds: Int?
    /// スライドの横÷縦。
    public var slideAspect: Double
    /// 同梱のサンプルから作った資料。
    public var isSample: Bool
    public var slides: [Slide]

    public init(id: UUID = UUID(), title: String, importedAt: Date, lastOpenedAt: Date? = nil,
                lastSlideIndex: Int = 0, targetSeconds: Int? = nil, slideAspect: Double = 16.0 / 9.0,
                isSample: Bool = false, slides: [Slide]) {
        self.id = id
        self.title = title
        self.importedAt = importedAt
        self.lastOpenedAt = lastOpenedAt
        self.lastSlideIndex = lastSlideIndex
        self.targetSeconds = targetSeconds
        self.slideAspect = slideAspect
        self.isSample = isSample
        self.slides = slides
    }

    /// 一覧の並びに使う日時（最後に開いた日時、まだなら取り込んだ日時）。
    public var sortDate: Date { lastOpenedAt ?? importedAt }

    public var hasAnyNotes: Bool { slides.contains(where: \.hasNotes) }
}

/// 文字の大きさと行の間隔の段。
public enum DisplayOptions {
    /// 文字の大きさの倍率（6段階）。
    public static let textScales: [Double] = [0.8, 0.9, 1.0, 1.25, 1.5, 2.0]
    public static let defaultTextScaleIndex = 2
    /// 行の間隔（文字の大きさに対する行送り）。せまい／ふつう／ひろい。
    public static let lineSpacings: [Double] = [1.3, 1.5, 1.8]
    public static let defaultLineSpacingIndex = 1
    /// 持ち時間の上限（分）。
    public static let maxTargetMinutes = 180
    /// 「あと少し」に切り替える残り秒数。
    public static let warningSeconds = 120
}
