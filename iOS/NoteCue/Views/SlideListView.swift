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
        return Button {
            model.jump(to: slide.id)
            model.isSlideListPresented = false
        } label: {
            HStack(spacing: 12) {
                if !typeSize.isAccessibilitySize {
                    SlideThumbnail(url: model.thumbnailURL(for: slide), number: slide.id + 1,
                                   aspect: model.deck.slideAspect, height: 36)
                        .opacity(slide.isHidden && !isCurrent ? 0.5 : 1)
                }
                VStack(alignment: .leading, spacing: 2) {
                    HStack(alignment: .firstTextBaseline, spacing: 8) {
                        Text(verbatim: "\(slide.id + 1)")
                            .fontWeight(.bold)
                            .monospacedDigit()
                        if let title = slide.title {
                            Text(title)
                                .fontWeight(isCurrent ? .bold : .regular)
                                .lineLimit(typeSize.isAccessibilitySize ? 2 : 1)
                        }
                    }
                    .font(.body)
                    .foregroundStyle(slide.isHidden && !isCurrent ? Color.subText : Color.primary)
                    if let status {
                        Text(status)
                            .font(.footnote.weight(isCurrent ? .bold : .regular))
                            .foregroundStyle(isCurrent ? Color.primary : Color.subText)
                    }
                }
                Spacer(minLength: 0)
            }
            .frame(minHeight: 48)
            .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
        .hoverEffect(.highlight)
        .accessibilityElement(children: .ignore)
        .accessibilityLabel(L.slideRowSpoken(number: slide.id + 1, title: slide.title, status: status))
        .accessibilityAddTraits(isCurrent ? [.isButton, .isSelected] : .isButton)
    }
}
