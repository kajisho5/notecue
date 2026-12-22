import UIKit
import NoteCueCore

/// 「画面に合わせる」：短いノートを、スクロールしないで入る範囲でいちばん大きくする。
@MainActor
enum NoteFit {
    /// 段落の間（文字の大きさに対する割合）。
    static let paragraphGap: CGFloat = 0.75
    /// ひとことだけのノートが大きくなりすぎないようにする。
    private static let maxScale: CGFloat = 2

    /// 行と行の間に足すすき間。書体そのものの行の高さ（およそ 1.2 倍）との差を足す。
    static func lineGap(fontSize: CGFloat, lineHeight: CGFloat) -> CGFloat {
        max(0, fontSize * (lineHeight - 1.2))
    }

    static func fontSize(for notes: [NoteParagraph], chosen: CGFloat, lineHeight: CGFloat, in space: CGSize) -> CGFloat {
        guard !notes.isEmpty, space.width > 0, space.height > 0 else { return chosen }
        var scale = maxScale
        // 選んだ大きさで1行に収まっている行は、大きくしても折り返さない（言葉の途中で切れると読みにくい）。
        for paragraph in notes {
            let face = font(paragraph, chosen)
            for line in paragraph.text.split(whereSeparator: \.isNewline) {
                let width = (String(line) as NSString).size(withAttributes: [.font: face]).width
                if width > 0, width <= space.width { scale = min(scale, space.width * 0.98 / width) }
            }
        }
        while scale > 1 {
            if height(of: notes, fontSize: chosen * scale, lineHeight: lineHeight, width: space.width) <= space.height {
                return chosen * scale
            }
            scale -= 0.04
        }
        return chosen
    }

    private static func font(_ paragraph: NoteParagraph, _ size: CGFloat) -> UIFont {
        .systemFont(ofSize: size, weight: paragraph.isBold ? .bold : .medium)
    }

    private static func height(of notes: [NoteParagraph], fontSize: CGFloat, lineHeight: CGFloat, width: CGFloat) -> CGFloat {
        let style = NSMutableParagraphStyle()
        style.lineSpacing = lineGap(fontSize: fontSize, lineHeight: lineHeight)
        let texts = notes.reduce(CGFloat(0)) { total, paragraph in
            let box = (paragraph.text as NSString).boundingRect(
                with: CGSize(width: width, height: .greatestFiniteMagnitude),
                options: [.usesLineFragmentOrigin, .usesFontLeading],
                attributes: [.font: font(paragraph, fontSize), .paragraphStyle: style], context: nil)
            return total + box.height.rounded(.up)
        }
        return texts + fontSize * paragraphGap * CGFloat(notes.count - 1)
    }
}
