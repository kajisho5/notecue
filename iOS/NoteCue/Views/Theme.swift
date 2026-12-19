import SwiftUI

/// 色は白黒が基本。色を使うのは「残りわずか」「超過」「削除」だけ（DESIGN.md）。
extension Color {
    static let subText = Color("SubText")
    static let hairline = Color("Hairline")
    static let buttonFace = Color("ButtonFace")
    static let warn = Color("Warn")
    static let over = Color("Over")
    static let overText = Color("OverText")
    static let destructive = Color("Destructive")
    static let disabledText = Color("Disabled")
    static let pane = Color("Pane")
    static let selectedRow = Color("Selected")
}

/// 塗りのボタン（どの画面でも1つだけ）。地と反対の色で塗る。
struct FilledCapsuleStyle: ButtonStyle {
    @Environment(\.isEnabled) private var isEnabled

    func makeBody(configuration: Configuration) -> some View {
        configuration.label
            .foregroundStyle(isEnabled ? Color(.systemBackground) : Color.disabledText)
            .frame(maxWidth: .infinity)
            .background(isEnabled ? Color.primary : Color.buttonFace, in: Capsule())
            .opacity(configuration.isPressed ? 0.7 : 1)
            .contentShape(Capsule())
    }
}

/// 通常のボタン（灰色の面）。
struct FaceCapsuleStyle: ButtonStyle {
    @Environment(\.isEnabled) private var isEnabled
    var isDestructive = false

    func makeBody(configuration: Configuration) -> some View {
        configuration.label
            .foregroundStyle(isEnabled ? (isDestructive ? Color.destructive : Color.primary) : Color.disabledText)
            .background(Color.buttonFace, in: Capsule())
            .overlay(Capsule().fill(Color.primary.opacity(configuration.isPressed ? 0.12 : 0)))
            .contentShape(Capsule())
    }
}

/// 小さな絵を何度も読み直さないための置き場。足りなくなれば iOS が自動で捨てる。
@MainActor
enum ThumbnailCache {
    private static let cache = NSCache<NSURL, UIImage>()

    static func image(at url: URL) -> UIImage? {
        if let hit = cache.object(forKey: url as NSURL) { return hit }
        guard let image = UIImage(contentsOfFile: url.path) else { return nil }
        cache.setObject(image, forKey: url as NSURL)
        return image
    }
}

/// スライドの小さな絵。飾りなので読み上げない。絵がなければ番号を出す。
struct SlideThumbnail: View {
    let url: URL?
    let number: Int
    let aspect: Double
    let height: CGFloat

    var body: some View {
        ZStack {
            RoundedRectangle(cornerRadius: 6, style: .continuous)
                .fill(Color.buttonFace)
            if let url, let image = ThumbnailCache.image(at: url) {
                Image(uiImage: image)
                    .resizable()
                    .scaledToFit()
                    .padding(3)
            } else {
                Text(verbatim: "\(number)")
                    .font(.system(size: height * 0.4, weight: .semibold, design: .rounded))
                    .monospacedDigit()
                    .foregroundStyle(Color.subText)
            }
        }
        .frame(width: height * aspect, height: height)
        .overlay(RoundedRectangle(cornerRadius: 6, style: .continuous).stroke(Color.hairline, lineWidth: 1))
        .accessibilityHidden(true)
    }
}
