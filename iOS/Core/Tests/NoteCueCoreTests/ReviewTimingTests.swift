import Foundation
import Testing
@testable import NoteCueCore

@Suite struct ReviewTimingTests {
    private let now = Date(timeIntervalSince1970: 1_800_000_000)
    private let day: TimeInterval = 24 * 60 * 60

    @Test func asksOnlyAfterThreeTalks() {
        var timing = ReviewTiming()
        for _ in 0 ..< 2 { timing.talkFinished() }
        #expect(!timing.shouldAsk(now: now))
        timing.talkFinished()
        #expect(timing.shouldAsk(now: now))
    }

    @Test func waitsNinetyDaysBeforeAskingAgain() {
        var timing = ReviewTiming()
        for _ in 0 ..< 3 { timing.talkFinished() }
        timing.asked(now: now)
        #expect(!timing.shouldAsk(now: now + 100 * day), "お願いのあとは、また3回終えるまで出さない")
        for _ in 0 ..< 3 { timing.talkFinished() }
        #expect(!timing.shouldAsk(now: now + 89 * day))
        #expect(timing.shouldAsk(now: now + 90 * day))
    }
}
