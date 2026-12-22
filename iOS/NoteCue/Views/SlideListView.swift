import SwiftUI
import NoteCueCore

/// S-05 スライド一覧。細い画面ではシート、広い画面では左の列に常に出る。
struct SlideListView: View {
    @Environment(PrompterModel.self) private var model
    @Environment(\.dynamicTypeSize) private var typeSize
    let showsCurrent: Bool

    var body: some View {
        ScrollViewReader { proxy in
            List {
                ForEach(model.deck.slides) { slide in
                    row(slide)
                        .id(slide.id)
                        .listRowSeparator(.hidden)
                        // iPhone Duo でも、絵が選択中の印からはみ出さないように余白を決めておく。
                        .listRowInsets(EdgeInsets(top: 6, leading: 20, bottom: 6, trailing: 20))
                        .listRowBackground(
                            RoundedRectangle(cornerRadius: 14, style: .continuous)
                                .fill(slide.id == model.index ? Color.selectedRow : Color.clear)
                                .padding(.horizontal, 8)
                        )
                }
            }
            .listStyle(.plain)
            .scrollContentBackground(.hidden)
            .onAppear { proxy.scrollTo(model.index, anchor: .center) }
            .onChange(of: model.index) { _, index in
                withAnimation(.easeOut(duration: 0.2)) { proxy.scrollTo(index, anchor: .center) }
            }
        }
    }

    private func status(_ slide: Slide) -> String? {
        if slide.id == model.index { return L.nowShowing }
        if slide.isHidden { return model.skipHidden ? L.hiddenSkipped : L.hidden }
        if !slide.hasNotes { return L.noNotesShort }
        return nil
    }

    private func row(_ slide: Slide) -> some View {
        let isCurrent = slide.id == model.index
        let status = status(slide)
        let titleColor = slide.isHidden && !isCurrent ? Color.subText : Color.primary
        return Button {
            model.jump(to: slide.id)
            if model.sheet == .slideList { model.sheet = nil }
        } label: {
            HStack(spacing: 12) {
                HStack(alignment: .firstTextBaseline, spacing: 12) {
                    // 番号の列は、いちばん大きい番号の幅にそろえる。
                    ZStack(alignment: .trailing) {
                        Text(verbatim: "\(model.count)").hidden()
                        Text(verbatim: "\(slide.id + 1)")
                    }
                    .font(.body.weight(.bold))
                    .monospacedDigit()
                    .foregroundStyle(titleColor)
                    VStack(alignment: .leading, spacing: 2) {
                        if let title = slide.title {
                            Text(title)
                                .font(.body.weight(isCurrent ? .bold : .regular))
                                .foregroundStyle(titleColor)
                                .lineLimit(typeSize.isAccessibilitySize ? 2 : 1)
                        }
                        if let status {
                            Text(status)
                                .font(.footnote.weight(isCurrent ? .bold : .regular))
                                .foregroundStyle(isCurrent ? Color.primary : Color.subText)
                        }
                    }
                }
                Spacer(minLength: 0)
                // 絵は目印なので、あるスライドにだけ出す。
                if !typeSize.isAccessibilitySize, let url = model.thumbnailURL(for: slide) {
                    SlideThumbnail(url: url, number: slide.id + 1, aspect: model.deck.slideAspect, height: 40)
                        .opacity(slide.isHidden && !isCurrent ? 0.5 : 1)
                }
            }
            .frame(minHeight: 48)
            .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
        .hoverEffect(.highlight)
        .accessibilityLabel(L.slideRowSpoken(number: slide.id + 1, title: slide.title, status: status))
        .accessibilityAddTraits(isCurrent ? [.isButton, .isSelected] : .isButton)
    }
}
