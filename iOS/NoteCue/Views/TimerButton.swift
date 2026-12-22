import SwiftUI
import NoteCueCore

/// 時間の表示とボタン。始める前は押すとすぐ始まる。動いている・止めているときはメニューが出る。
/// 色だけに頼らず、記号と言葉でも状態を出す。
struct TimerButton: View {
    @Environment(PrompterModel.self) private var model
    @State private var lastPhase: TalkTimer.Phase?
    /// 縦の列（iPhone Duo）に置くときは、2行に積む。
    var stacked = false

    var body: some View {
        TimelineView(.periodic(from: .now, by: 1)) { context in
            let display = model.timer.display(now: context.date)
            Group {
                if model.timer.isReady {
                    Button { model.startTimer() } label: { face(display) }
                } else {
                    Menu {
                        if model.timer.isPaused {
                            Button(L.timerResume, systemImage: "play") { model.resumeTimer() }
                        } else {
                            Button(L.timerPause, systemImage: "pause") { model.pauseTimer() }
                        }
                        Button(L.timerStartOver, systemImage: "arrow.counterclockwise") { model.resetTimer() }
                    } label: {
                        face(display)
                    }
                }
            }
            .buttonStyle(.plain)
            .accessibilityLabel(L.timerSpoken(display))
            // 秒が進むたびには読ませない。
            .accessibilityRemoveTraits(.updatesFrequently)
            .onChange(of: display.phase) { _, phase in
                announce(phase)
            }
        }
    }

    private func face(_ display: TalkTimer.Display) -> some View {
        let colors = TimerButton.colors(display.phase)
        let shape = RoundedRectangle(cornerRadius: stacked ? 16 : 22, style: .continuous)
        return Group {
            if stacked {
                stackedFace(display)
            } else {
                HStack(spacing: 6) {
                    symbol(display.phase)
                    Text(L.timerText(display))
                        .monospacedDigit()
                        .lineLimit(1)
                }
            }
        }
        .font(stacked ? .subheadline.weight(.bold) : .headline.weight(.bold))
        .foregroundStyle(colors.text)
        .padding(.horizontal, stacked ? 6 : 16)
        .frame(width: stacked ? 72 : nil)
        .frame(minHeight: 44)
        .background(colors.face, in: shape)
        .contentShape(shape)
    }

    /// 縦の列（iPhone Duo）用。バーの高さに収まるよう、必ず2段にする（上：記号と言葉、下：時間など）。
    private func stackedFace(_ display: TalkTimer.Display) -> some View {
        let parts = L.timerText(display).split(separator: " ", maxSplits: 1).map(String.init)
        return VStack(spacing: 0) {
            HStack(spacing: 3) {
                symbol(display.phase)
                    .font(.caption.weight(.bold))
                Text(parts.first ?? "")
            }
            if parts.count > 1 {
                Text(parts[1])
            }
        }
        .monospacedDigit()
        .lineLimit(1)
        .minimumScaleFactor(0.6)
    }

    @ViewBuilder
    private func symbol(_ phase: TalkTimer.Phase) -> some View {
        if phase == .ready {
            Image(systemName: "play.fill").font(.footnote)
        } else if phase == .warning || phase == .over {
            Image(systemName: "exclamationmark.triangle")
        }
    }

    static func colors(_ phase: TalkTimer.Phase) -> (face: Color, text: Color) {
        switch phase {
        case .warning: (Color.warn, Color.black)
        case .over: (Color.over, Color.overText)
        default: (Color.buttonFace, Color.primary)
        }
    }

    /// 残りわずか・超過に変わった瞬間に、1回だけ読み上げる。
    private func announce(_ phase: TalkTimer.Phase) {
        defer { lastPhase = phase }
        guard lastPhase != phase else { return }
        switch phase {
        case .warning: AccessibilityNotification.Announcement(L.announceWarning).post()
        case .over: AccessibilityNotification.Announcement(L.announceOver).post()
        default: break
        }
    }
}
