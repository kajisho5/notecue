import CoreGraphics

/// 段落それぞれの下端の位置。読んでいる段落を割り出すのに使う。
/// 動くたびに画面を描き直さないよう、画面の状態としては見張らせない。
@MainActor
final class ParagraphEdges {
    var bottoms: [Int: CGFloat] = [:]

    /// その高さより下に、文字が少しでも残っている最初の段落。
    func firstVisible(below y: CGFloat) -> Int? {
        bottoms.filter { $0.value > y + 1 }.keys.min()
    }
}
