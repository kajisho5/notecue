import Foundation

/// カンペ表示の時間。時刻の差で数えるので、ほかのアプリに切り替えて戻っても実際の時間どおりに進む。
public struct TalkTimer: Equatable, Sendable {
    public enum Run: Equatable, Sendable {
        case ready
        case running(since: Date, carried: TimeInterval)
        case paused(elapsed: TimeInterval)
    }

    public enum Phase: Equatable, Sendable {
        case ready      // 始める前
        case running    // 動いている
        case warning    // 残り2分を切った
        case over       // 超過
        case paused     // 一時停止
    }

    /// 画面に出す中身。
    public struct Display: Equatable, Sendable {
        public var phase: Phase
        /// 出す秒数（残り・経過・超過のどれか。0 以上）。
        public var seconds: Int
        /// 持ち時間があり、残りを数えている。
        public var countsDown: Bool
        /// 持ち時間を過ぎている（一時停止中でも分かるように）。
        public var isOver: Bool
    }

    public private(set) var run: Run = .ready
    /// 持ち時間（秒）。nil は「なし」。
    public var target: Int?

    public init(target: Int? = nil) {
        self.target = target
    }

    public var isReady: Bool { run == .ready }
    public var isRunning: Bool { if case .running = run { true } else { false } }
    public var isPaused: Bool { if case .paused = run { true } else { false } }

    public mutating func start(now: Date) {
        if case .ready = run { run = .running(since: now, carried: 0) }
    }

    public mutating func pause(now: Date) {
        if case .running = run { run = .paused(elapsed: elapsedInterval(now: now)) }
    }

    public mutating func resume(now: Date) {
        if case .paused(let elapsed) = run { run = .running(since: now, carried: elapsed) }
    }

    /// 「最初から」。時間を戻して「始める前」にする。
    public mutating func reset() {
        run = .ready
    }

    private func elapsedInterval(now: Date) -> TimeInterval {
        switch run {
        case .ready: 0
        case .running(let since, let carried): max(0, carried + now.timeIntervalSince(since))
        case .paused(let elapsed): elapsed
        }
    }

    /// 経過した秒（切り捨て）。
    public func elapsed(now: Date) -> Int {
        Int(elapsedInterval(now: now))
    }

    public func display(now: Date) -> Display {
        let elapsed = elapsed(now: now)
        guard let target, target > 0 else {
            let phase: Phase = switch run {
            case .ready: .ready
            case .running: .running
            case .paused: .paused
            }
            return Display(phase: phase, seconds: elapsed, countsDown: false, isOver: false)
        }
        let remaining = target - elapsed
        switch run {
        case .ready:
            return Display(phase: .ready, seconds: target, countsDown: true, isOver: false)
        case .paused:
            return Display(phase: .paused, seconds: abs(remaining), countsDown: true, isOver: remaining <= 0)
        case .running:
            if remaining <= 0 {
                return Display(phase: .over, seconds: -remaining, countsDown: true, isOver: true)
            }
            let phase: Phase = remaining < DisplayOptions.warningSeconds ? .warning : .running
            return Display(phase: phase, seconds: remaining, countsDown: true, isOver: false)
        }
    }

    /// 「7:20」「1:05:20」の形。
    public static func clock(_ seconds: Int) -> String {
        let s = max(0, seconds)
        let h = s / 3600, m = (s % 3600) / 60, sec = s % 60
        func two(_ n: Int) -> String { n < 10 ? "0\(n)" : "\(n)" }
        return h > 0 ? "\(h):\(two(m)):\(two(sec))" : "\(m):\(two(sec))"
    }
}
