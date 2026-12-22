import Foundation
import UIKit
import NoteCueCore

/// 画面の文字はすべてここを通す。中身は `Localizable.xcstrings`（`iOS/tools/strings.py` から作る）。
@MainActor
enum L {
    private static func tr(_ key: String) -> String {
        Bundle.main.localizedString(forKey: key, value: nil, table: nil)
    }

    private static func tr(_ key: String, _ arguments: CVarArg...) -> String {
        String(format: tr(key), locale: .current, arguments: arguments)
    }

    /// 文の中の端末の名前（iPad では「iPad」）。
    private static var device: String {
        UIDevice.current.userInterfaceIdiom == .pad ? "iPad" : "iPhone"
    }

    // MARK: 一覧（S-01）
    static var libraryTitle: String { tr("library.title") }
    static var settings: String { tr("settings.title") }
    static var choosePowerPoint: String { tr("library.choose") }
    static var trySample: String { tr("library.trySample") }
    static var emptyTitle: String { tr("library.empty.title") }
    static var emptyMessage: String { tr("library.empty.message") }
    static var stopImport: String { tr("import.stop") }
    static var rename: String { tr("deck.rename") }
    static var delete: String { tr("deck.delete") }
    static var cancel: String { tr("common.cancel") }
    static var close: String { tr("common.close") }
    static var change: String { tr("rename.change") }
    static var renameTitle: String { tr("rename.title") }
    static var renameMessage: String { tr("rename.message") }
    static var deleteMessage: String { tr("delete.message") }
    static var cannotOpenTitle: String { tr("error.title") }
    static var chooseAnotherFile: String { tr("error.chooseAnother") }
    static var noNotesTitle: String { tr("noNotes.title") }
    static var noNotesMessage: String { tr("noNotes.message") }
    static var openAnyway: String { tr("noNotes.open") }
    static var sampleDeckTitle: String { tr("sample.title") }

    static func deleteTitle(_ name: String) -> String { tr("delete.title", name) }
    static func moreActions(_ name: String) -> String { tr("deck.more", name) }

    static func importProgress(done: Int, total: Int) -> String {
        total == 0 ? tr("import.opening") : tr("import.progress", done, total)
    }

    static func slideCount(_ count: Int) -> String {
        count == 1 ? tr("deck.slides.one") : tr("deck.slides", count)
    }

    /// 「24枚・きょう・7枚目から」「6枚・まだ開いていません」
    static func deckSubtitle(_ deck: Deck, now: Date = Date()) -> String {
        var parts = [slideCount(deck.slides.count)]
        if let opened = deck.lastOpenedAt {
            parts.append(dayText(opened, now: now))
            if deck.lastSlideIndex > 0 { parts.append(tr("deck.resume", deck.lastSlideIndex + 1)) }
        } else {
            parts.append(tr("deck.notOpened"))
        }
        return parts.joined(separator: tr("deck.separator"))
    }

    /// 「きょう」「きのう」、それより前は「12月3日」、年が違えば「2025年12月3日」。
    static func dayText(_ date: Date, now: Date = Date(), calendar: Calendar = .current) -> String {
        if calendar.isDate(date, inSameDayAs: now) { return tr("date.today") }
        if let yesterday = calendar.date(byAdding: .day, value: -1, to: now),
           calendar.isDate(date, inSameDayAs: yesterday) { return tr("date.yesterday") }
        let sameYear = calendar.component(.year, from: date) == calendar.component(.year, from: now)
        return date.formatted(sameYear ? .dateTime.month().day() : .dateTime.year().month().day())
    }

    static func importErrorMessage(_ error: ImportError) -> String {
        switch error {
        case .passwordProtected: tr("error.password")
        case .oldFormat: tr("error.oldFormat")
        case .noSlides: tr("error.noSlides")
        case .diskFull: tr("error.diskFull", device)
        case .notPptx, .cancelled: tr("error.notPptx")
        }
    }

    // MARK: カンペ表示（S-02）
    static var next: String { tr("prompter.next") }
    static var previous: String { tr("prompter.previous") }
    static var list: String { tr("prompter.list") }
    static var slideList: String { tr("slideList.title") }
    static var textAndTime: String { tr("display.title") }
    static var nextLabel: String { tr("prompter.nextLabel") }
    static var lastSlide: String { tr("prompter.lastSlide") }
    static var noNotesOnSlide: String { tr("prompter.noNotes") }
    static var noNotesShort: String { tr("slide.noNotes") }
    static var moreBelow: String { tr("prompter.moreBelow") }
    static var nowShowing: String { tr("slide.now") }
    static var hidden: String { tr("slide.hidden") }
    static var hiddenSkipped: String { tr("slide.hiddenSkipped") }

    static func slidePosition(number: Int, count: Int, title: String?) -> String {
        [tr("a11y.position", number, count), title].compactMap { $0 }.joined(separator: tr("a11y.separator"))
    }

    static func nextSlideSpoken(number: Int, title: String?) -> String {
        [tr("a11y.next", number), title].compactMap { $0 }.joined(separator: tr("a11y.separator"))
    }

    static func slideRowSpoken(number: Int, title: String?, status: String?) -> String {
        [tr("a11y.slideNumber", number), title, status].compactMap { $0 }.joined(separator: tr("a11y.separator"))
    }

    // MARK: 時間
    static var timerPause: String { tr("timer.pause") }
    static var timerResume: String { tr("timer.resume") }
    static var timerStartOver: String { tr("timer.startOver") }
    static var announceWarning: String { tr("timer.announce.warning") }
    static var announceOver: String { tr("timer.announce.over") }

    /// 「開始 20:00」「残り 7:20」「経過 12:40」「あと少し 1:52」「＋0:35 超過」「止めています 7:20」
    static func timerText(_ display: TalkTimer.Display) -> String {
        let clock = TalkTimer.clock(display.seconds)
        switch display.phase {
        case .ready: return display.countsDown ? tr("timer.ready", clock) : tr("timer.readyNoTarget")
        case .running: return display.countsDown ? tr("timer.left", clock) : tr("timer.elapsed", clock)
        case .warning: return tr("timer.warning", clock)
        case .over: return tr("timer.over", clock)
        case .paused: return tr("timer.paused", display.isOver ? tr("timer.plus", clock) : clock)
        }
    }

    /// 読み上げ用（「残り7分20秒」など）。
    static func timerSpoken(_ display: TalkTimer.Display) -> String {
        let time = Duration.seconds(display.seconds)
            .formatted(.units(allowed: [.hours, .minutes, .seconds], width: .wide))
        switch display.phase {
        case .ready: return display.countsDown ? tr("timer.spoken.ready", time) : tr("timer.readyNoTarget")
        case .running: return display.countsDown ? tr("timer.spoken.left", time) : tr("timer.spoken.elapsed", time)
        case .warning: return tr("timer.spoken.warning", time)
        case .over: return tr("timer.spoken.over", time)
        case .paused:
            if !display.countsDown { return tr("timer.spoken.pausedElapsed", time) }
            return display.isOver ? tr("timer.spoken.pausedOver", time) : tr("timer.spoken.pausedLeft", time)
        }
    }

    // MARK: 文字と時間（S-03）
    static var textSize: String { tr("display.textSize") }
    static var fitToScreen: String { tr("display.fitToScreen") }
    static var sizeGlyph: String { tr("display.sizeGlyph") }
    static var lineSpacing: String { tr("display.lineSpacing") }
    static var spacingNarrow: String { tr("display.spacing.narrow") }
    static var spacingNormal: String { tr("display.spacing.normal") }
    static var spacingWide: String { tr("display.spacing.wide") }
    static var dynamicTypeNote: String { tr("display.dynamicTypeNote", device) }
    static var talkTime: String { tr("display.talkTime") }
    static var shorter: String { tr("display.shorter") }
    static var longer: String { tr("display.longer") }
    static var skipHiddenSlides: String { tr("display.skipHidden") }

    static func textScaleName(_ index: Int) -> String {
        let clamped = min(max(index, 0), DisplayOptions.textScales.count - 1)
        if clamped == DisplayOptions.defaultTextScaleIndex { return tr("display.scale.normal") }
        let scale = DisplayOptions.textScales[clamped]
        return tr("display.scale", scale.formatted(.number.precision(.fractionLength(0 ... 2))))
    }

    static func minutesText(_ minutes: Int) -> String {
        minutes == 0 ? tr("display.noTime") : tr("display.minutes", minutes)
    }

    // MARK: 設定（S-04）
    static var howToUse: String { tr("settings.howTo") }
    static var howToUseBody: String { tr("settings.howTo.body") }
    static var openSample: String { tr("settings.openSample") }
    static var writeReview: String { tr("settings.writeReview") }
    static var privacyPolicy: String { tr("settings.privacy") }
    static var privacyPolicyURL: String { tr("settings.privacyURL") }
    static var licenses: String { tr("settings.licenses") }
    static var version: String { tr("settings.version") }
    static var privacyNote: String { tr("settings.privacyNote", device) }

    // MARK: メニューバー
    static var menuChooseFile: String { tr("menu.choose") }
    static var menuNextSlide: String { tr("menu.next") }
    static var menuPreviousSlide: String { tr("menu.previous") }
    static var menuLargerText: String { tr("menu.larger") }
    static var menuSmallerText: String { tr("menu.smaller") }
    static var menuTextAndTime: String { tr("menu.textAndTime") }
    static var menuClosePrompter: String { tr("menu.close") }
}
