import SwiftUI

// iPhone Duo では、上のバーの項目が画面の右端（または左端）の縦の列に並ぶことがある（iOS 27.1 以降）。
// 縦の列では、記号の下に言葉を添える。Xcode 26 でもビルドできるよう、新しい API は compiler で分ける。

/// いま縦の列がある配置かどうかを中身に渡す。
struct VerticalBarReader<Content: View>: View {
    @ViewBuilder let content: (Bool) -> Content

    var body: some View {
        #if compiler(>=6.4)
        if #available(iOS 27.1, *) {
            VerticalBarProbe(content: content)
        } else {
            content(false)
        }
        #else
        content(false)
        #endif
    }
}

#if compiler(>=6.4)
@available(iOS 27.1, *)
private struct VerticalBarProbe<Content: View>: View {
    @Environment(\.toolbarVerticalEdge) private var verticalEdge
    let content: (Bool) -> Content

    var body: some View {
        content(verticalEdge != nil)
    }
}
#endif

extension ToolbarContent {
    /// 縦の列があるときは、そこに入れる。
    @ToolbarContentBuilder
    func verticalPreferred() -> some ToolbarContent {
        #if compiler(>=6.4)
        if #available(iOS 27.1, *) {
            axisBehavior(.verticalPreferred)
        } else {
            self
        }
        #else
        self
        #endif
    }
}

/// バーのボタンの見た目。横のバーでは「記号＋言葉」、縦の列では丸い記号の下に言葉。
/// 記号だけでよいのは ×・‹・… の3つだけ（showsTitleInRow が false）。
struct BarLabel: View {
    let title: String
    let systemImage: String
    var vertical = false
    var showsTitleInRow = true
    var prominent = false

    var body: some View {
        if vertical {
            VStack(spacing: 4) {
                Image(systemName: systemImage)
                    .font(.body.weight(.semibold))
                    .foregroundStyle(prominent ? Color(.systemBackground) : Color.primary)
                    .frame(width: 46, height: 46)
                    .background(prominent ? Color.primary : Color.buttonFace, in: Circle())
                Text(title)
                    .font(.caption2.weight(.semibold))
                    .foregroundStyle(Color.primary)
                    .lineLimit(2)
                    .multilineTextAlignment(.center)
                    .frame(maxWidth: 64)
            }
            .contentShape(Rectangle())
            .accessibilityElement(children: .ignore)
            .accessibilityLabel(title)
        } else if showsTitleInRow {
            HStack(spacing: 6) {
                Image(systemName: systemImage)
                Text(title).lineLimit(1)
            }
            .font(.subheadline.weight(.semibold))
            .padding(.horizontal, 6)
            .accessibilityElement(children: .ignore)
            .accessibilityLabel(title)
        } else {
            Label(title, systemImage: systemImage)
                .labelStyle(.iconOnly)
        }
    }
}

extension View {
    /// 縦の列では自前の丸い見た目で描くので、システムの飾りを外す。
    @ViewBuilder
    func plainButton(_ plain: Bool) -> some View {
        if plain {
            buttonStyle(.plain)
        } else {
            self
        }
    }
}
