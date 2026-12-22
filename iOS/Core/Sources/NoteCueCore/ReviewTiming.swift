import Foundation

/// 評価のお願い（App Store の標準の画面）を出す時期を決める。
/// 発表を何度か終えた人にだけ、間をあけて出す。実際に出るかどうかは iOS が決める（1年に3回まで）。
public struct ReviewTiming: Codable, Equatable, Sendable {
    /// お願いを出すまでに終える発表の回数。
    public static let talksNeeded = 3
    /// 次のお願いまであける日数。
    public static let daysBetween = 90

    /// 前回のお願いのあとに終えた発表の回数。
    public private(set) var finishedTalks = 0
    public private(set) var lastAskedAt: Date?

    public init() {}

    public mutating func talkFinished() {
        finishedTalks += 1
    }

    public func shouldAsk(now: Date) -> Bool {
        guard finishedTalks >= Self.talksNeeded else { return false }
        guard let lastAskedAt else { return true }
        return now.timeIntervalSince(lastAskedAt) >= Double(Self.daysBetween) * 24 * 60 * 60
    }

    public mutating func asked(now: Date) {
        lastAskedAt = now
        finishedTalks = 0
    }
}
