import SwiftUI
import NoteCueCore

/// S-03 文字と時間。変えた瞬間に反映するので「完了」はなく、閉じる（×）だけ。
struct DisplaySheet: View {
    @Environment(PrompterModel.self) private var model
    @Environment(\.dynamicTypeSize) private var typeSize
    @Environment(\.colorScheme) private var colorScheme
    @AppStorage(DisplayKeys.textScaleIndex) private var textScaleIndex = DisplayOptions.defaultTextScaleIndex
    @AppStorage(DisplayKeys.lineSpacingIndex) private var lineSpacingIndex = DisplayOptions.defaultLineSpacingIndex
    @AppStorage(DisplayKeys.fitToScreen) private var fitToScreen = true
    @AppStorage(DisplayKeys.skipHidden) private var skipHidden = true
    @State private var lastStep = Date.distantPast
    @State private var streak = 0

    var body: some View {
        NavigationStack {
            Form {
                Section {
                    VStack(alignment: .leading, spacing: 10) {
                        HStack {
                            Text(L.textSize)
                            Spacer()
                            Text(L.textScaleName(textScaleIndex))
                                .foregroundStyle(Color.subText)
                        }
                        HStack(spacing: 12) {
                            Text(verbatim: L.sizeGlyph).font(.footnote.weight(.semibold)).accessibilityHidden(true)
                            Slider(value: Binding(get: { Double(textScaleIndex) },
                                                  set: { textScaleIndex = Int($0.rounded()) }),
                                   in: 0 ... Double(DisplayOptions.textScales.count - 1), step: 1)
                                .tint(.primary)
                                .accessibilityLabel(L.textSize)
                                .accessibilityValue(L.textScaleName(textScaleIndex))
                            Text(verbatim: L.sizeGlyph).font(.title2.weight(.semibold)).accessibilityHidden(true)
                        }
                        .accessibilityElement(children: .contain)
                    }
                    Toggle(L.fitToScreen, isOn: $fitToScreen)
                        .tint(switchTint)
                    rowLayout {
                        Text(L.lineSpacing)
                        Picker(L.lineSpacing, selection: $lineSpacingIndex) {
                            Text(L.spacingNarrow).tag(0)
                            Text(L.spacingNormal).tag(1)
                            Text(L.spacingWide).tag(2)
                        }
                        .pickerStyle(.segmented)
                        .labelsHidden()
                        .frame(maxWidth: typeSize.isAccessibilitySize ? .infinity : 220)
                        .accessibilityLabel(L.lineSpacing)
                    }
                } footer: {
                    Text(L.dynamicTypeNote)
                }
                Section {
                    rowLayout {
                        Text(L.talkTime)
                        HStack {
                            Text(L.minutesText(model.targetMinutes))
                                .fontWeight(.semibold)
                                .monospacedDigit()
                                .lineLimit(1)
                                .fixedSize()
                            HStack(spacing: 0) {
                                stepButton("minus", L.shorter, delta: -1)
                                    .disabled(model.targetMinutes <= 0)
                                Divider().frame(height: 20)
                                stepButton("plus", L.longer, delta: 1)
                                    .disabled(model.targetMinutes >= DisplayOptions.maxTargetMinutes)
                            }
                            .background(Color.buttonFace, in: Capsule())
                        }
                    }
                    .accessibilityElement(children: .ignore)
                    .accessibilityLabel(L.talkTime)
                    .accessibilityValue(L.minutesText(model.targetMinutes))
                    .accessibilityAdjustableAction { direction in
                        switch direction {
                        case .increment: model.targetMinutes += 1
                        case .decrement: model.targetMinutes -= 1
                        @unknown default: break
                        }
                    }
                    Toggle(L.skipHiddenSlides, isOn: $skipHidden)
                        .tint(switchTint)
                }
            }
            .contentMargins(.top, 8, for: .scrollContent)
            .navigationTitle(L.textAndTime)
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .cancellationAction) {
                    CloseButton { model.sheet = nil }
                }
            }
        }
        // 文字が大きい設定で中身が中間の高さに収まらないときは、全体の高さで開く。
        .presentationDetents(typeSize.isAccessibilitySize ? [.large] : [.medium, .large])
        .presentationDragIndicator(.visible)
        // 後ろの本文が透けて読みにくくならないよう、地を塗る。
        .presentationBackground(Color(.systemGroupedBackground))
        .presentationBackgroundInteraction(.enabled(upThrough: .medium))
    }

    /// ダークで白い面にすると白いつまみが見えなくなるので、灰色にする。
    private var switchTint: Color {
        colorScheme == .dark ? Color(white: 0.56) : Color.primary
    }

    /// ふつうは「名前 ─ 操作」を横に並べる。文字が大きいときは縦に積む。
    private func rowLayout<Content: View>(@ViewBuilder _ content: () -> Content) -> some View {
        Group {
            if typeSize.isAccessibilitySize {
                VStack(alignment: .leading, spacing: 10) { content() }
            } else {
                HStack(spacing: 12) {
                    let parts = content()
                    Group(subviews: parts) { subviews in
                        if let first = subviews.first {
                            first
                            Spacer(minLength: 8)
                            ForEach(subviews.dropFirst()) { $0 }
                        }
                    }
                }
            }
        }
    }

    /// 1分ずつ。押し続けると5分ずつ変わる。
    private func stepButton(_ symbol: String, _ label: String, delta: Int) -> some View {
        Button {
            let now = Date()
            streak = now.timeIntervalSince(lastStep) < 0.6 ? streak + 1 : 0
            lastStep = now
            let step = streak >= 4 ? 5 : 1
            model.targetMinutes += delta * step
        } label: {
            Image(systemName: symbol)
                .font(.body.weight(.semibold))
                .frame(width: 48, height: 44)
                .contentShape(Rectangle())
                // 枠の大きさが決まっているので、記号の拡大はここまでにする（重なりを防ぐ）。
                .dynamicTypeSize(...DynamicTypeSize.accessibility1)
        }
        .buttonStyle(.plain)
        .buttonRepeatBehavior(.enabled)
        .accessibilityLabel(label)
    }
}
