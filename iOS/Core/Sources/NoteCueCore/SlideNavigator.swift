import Foundation

/// めくりの決まり。非表示のスライドを飛ばす設定のとき、「前へ」「次へ」では非表示を通らない。
/// 一覧から選べば非表示のスライドも表示できる。全部が非表示の資料は飛ばさずに全部出す。
public struct SlideNavigator: Equatable, Sendable {
    public private(set) var index: Int
    public var skipHidden: Bool
    private let hidden: [Bool]

    public init(slides: [Slide], skipHidden: Bool, index: Int) {
        self.hidden = slides.map(\.isHidden)
        self.skipHidden = skipHidden
        self.index = min(max(index, 0), max(slides.count - 1, 0))
    }

    public var count: Int { hidden.count }

    private var skips: Bool { skipHidden && hidden.contains(false) }

    private func passes(_ i: Int) -> Bool { !(skips && hidden[i]) }

    public var nextIndex: Int? {
        guard index + 1 < count else { return nil }
        return (index + 1 ..< count).first(where: passes)
    }

    public var previousIndex: Int? {
        guard index > 0 else { return nil }
        return (0 ..< index).last(where: passes)
    }

    @discardableResult
    public mutating func goNext() -> Bool {
        guard let next = nextIndex else { return false }
        index = next
        return true
    }

    @discardableResult
    public mutating func goPrevious() -> Bool {
        guard let previous = previousIndex else { return false }
        index = previous
        return true
    }

    public mutating func jump(to target: Int) {
        guard target >= 0, target < count else { return }
        index = target
    }

    /// 取り込んだ直後に開く位置（非表示を飛ばす設定なら、非表示でない最初のスライド）。
    public static func startIndex(slides: [Slide], skipHidden: Bool) -> Int {
        guard skipHidden, let first = slides.firstIndex(where: { !$0.isHidden }) else { return 0 }
        return first
    }
}
