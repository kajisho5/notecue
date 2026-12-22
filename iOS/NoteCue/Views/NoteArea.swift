import SwiftUI
import NoteCueCore

/// ノートの本文。主役。本文だけが縦に動き、「前へ」「次へ」は常に見えている。
struct NoteArea: View {
    @Environment(PrompterModel.self) private var model
    @Environment(\.accessibilityReduceMotion) private var reduceMotion
    let wide: Bool

    var body: some View {
        let slide = model.current
        NoteText(slide: slide, wide: wide)
            .id(slide.id)
            .transition(reduceMotion ? .identity : .push(from: model.movedForward ? .trailing : .leading))
            .animation(reduceMotion ? nil : .easeOut(duration: 0.18), value: slide.id)
            .clipped()
            // 左へ払うと「次へ」、右へ払うと「前へ」。縦に払うと本文が動く。
            .simultaneousGesture(
                DragGesture(minimumDistance: 30).onEnded { value in
                    let dx = value.translation.width, dy = value.translation.height
                    guard abs(dx) > 60, abs(dx) > abs(dy) * 2 else { return }
                    if dx < 0 { model.goNext() } else { model.goPrevious() }
                }
            )
    }
}

/// スライド1枚ぶんの本文。「続きは下へ」の目印と読んでいる位置は、スライドごとに持つ（前のスライドの分を引きずらない）。
private struct NoteText: View {
    @Environment(PrompterModel.self) private var model
    @AppStorage(DisplayKeys.textScaleIndex) private var textScaleIndex = DisplayOptions.defaultTextScaleIndex
    @AppStorage(DisplayKeys.lineSpacingIndex) private var lineSpacingIndex = DisplayOptions.defaultLineSpacingIndex
    /// iPhone の文字サイズ設定（Dynamic Type）に合わせて伸び縮みする基準。
    @ScaledMetric(relativeTo: .title) private var compactBase: CGFloat = 28
    @ScaledMetric(relativeTo: .title) private var wideBase: CGFloat = 44
    @AppStorage(DisplayKeys.fitToScreen) private var fitToScreen = true
    @State private var hasMoreBelow = false
    @State private var paragraphs = ParagraphEdges()
    let slide: Slide
    let wide: Bool

    /// 「文字の大きさ」で選んだ大きさ。「画面に合わせる」のときは、これより小さくはしない。
    private var chosenSize: CGFloat {
        let index = min(max(textScaleIndex, 0), DisplayOptions.textScales.count - 1)
        return (wide ? wideBase : compactBase) * DisplayOptions.textScales[index]
    }

    private var lineHeight: CGFloat {
        let index = min(max(lineSpacingIndex, 0), DisplayOptions.lineSpacings.count - 1)
        return DisplayOptions.lineSpacings[index]
    }

    var body: some View {
        GeometryReader { proxy in
            let size = fitToScreen
                ? NoteFit.fontSize(for: slide.notes, chosen: chosenSize, lineHeight: lineHeight,
                                   in: CGSize(width: proxy.size.width, height: proxy.size.height - Self.margins))
                : chosenSize
            scroll(fontSize: size)
        }
    }

    /// 本文の上と下の余白の合計。
    private static let margins: CGFloat = 6 + 28

    private func scroll(fontSize: CGFloat) -> some View {
        ScrollViewReader { reader in
            scrollView(fontSize: fontSize)
                .onAppear { restorePosition(reader) }
                // 向きを変える・iPhone Duo を開閉する・文字の大きさを変えると行の折り返しが変わるので、読んでいた段落へ戻す。
                .onScrollGeometryChange(for: [CGSize].self) { geometry in
                    [geometry.containerSize, geometry.contentSize]
                } action: { _, _ in
                    restorePosition(reader)
                }
        }
    }

    private func restorePosition(_ reader: ScrollViewProxy) {
        guard slide.id == model.index, let top = model.topParagraph else { return }
        reader.scrollTo(top, anchor: .top)
    }

    /// 指で動かし終えたときに、いちばん上に見えている段落を覚える。
    private func rememberPosition(_ geometry: ScrollGeometry) {
        guard slide.id == model.index else { return }
        let top = paragraphs.firstVisible(below: geometry.visibleRect.minY + geometry.contentInsets.top)
        model.topParagraph = top == 0 ? nil : top
    }

    private func scrollView(fontSize: CGFloat) -> some View {
        ScrollView {
            VStack(alignment: .leading, spacing: fontSize * NoteFit.paragraphGap) {
                if slide.notes.isEmpty {
                    emptyNote
                } else {
                    ForEach(Array(slide.notes.enumerated()), id: \.offset) { index, paragraph in
                        Text(paragraph.text)
                            .font(.system(size: fontSize, weight: paragraph.isBold ? .bold : .medium))
                            .lineSpacing(NoteFit.lineGap(fontSize: fontSize, lineHeight: lineHeight))
                            .fixedSize(horizontal: false, vertical: true)
                            .id(index)
                            .onGeometryChange(for: CGFloat.self) { proxy in
                                proxy.frame(in: .named("note")).maxY
                            } action: { paragraphs.bottoms[index] = $0 }
                    }
                }
            }
            .frame(maxWidth: .infinity, alignment: .leading)
            .padding(.top, 6)
            .padding(.bottom, 28)
            .coordinateSpace(.named("note"))
        }
        .onScrollPhaseChange { old, new, context in
            if new == .idle, old != .animating { rememberPosition(context.geometry) }
        }
        .onScrollGeometryChange(for: Bool.self) { geometry in
            geometry.contentSize.height - geometry.contentOffset.y - geometry.containerSize.height > 12
        } action: { _, newValue in
            hasMoreBelow = newValue
        }
        .overlay(alignment: .bottom) {
            if hasMoreBelow { moreBelow }
        }
    }

    /// 題名は上に出ているので、ここではくり返さない。
    private var emptyNote: some View {
        Text(L.noNotesOnSlide)
            .font(.title2.weight(.medium))
            .foregroundStyle(Color.subText)
            .fixedSize(horizontal: false, vertical: true)
            .padding(.top, 8)
    }

    /// 続きがあるときの目印（下端をぼかし、「続きは下へ」と出す）。
    private var moreBelow: some View {
        ZStack(alignment: .bottomTrailing) {
            LinearGradient(colors: [Color(.systemBackground).opacity(0), Color(.systemBackground)],
                           startPoint: .top, endPoint: .bottom)
                .frame(height: 56)
            Label(L.moreBelow, systemImage: "chevron.down")
                .font(.footnote.weight(.semibold))
                .foregroundStyle(Color.subText)
                .padding(.bottom, 4)
                // 目印なので、文字の拡大はここまでにして本文に重ならないようにする。
                .dynamicTypeSize(...DynamicTypeSize.xxxLarge)
        }
        .allowsHitTesting(false)
        .accessibilityHidden(true)
    }
}
