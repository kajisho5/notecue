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
        let layout = stacked ? AnyLayout(VStackLayout(spacing: 2)) : AnyLayout(HStackLayout(spacing: 6))
        let shape = RoundedRectangle(cornerRadius: stacked ? 16 : 22, style: .continuous)
        return layout {
            if display.phase == .ready {
                Image(systemName: "play.fill").font(.footnote)
            } else if display.phase == .warning || display.phase == .over {
                Image(systemName: "exclamationmark.triangle")
            }
            // 縦の列では、言葉と時間を別の行にする（1行だと時間が切れて見えなくなる）。
            Text(stacked ? L.timerText(display).replacing(" ", with: "\n") : L.timerText(display))
                .monospacedDigit()
                .lineLimit(stacked ? 2 : 1)
                .multilineTextAlignment(.center)
                .minimumScaleFactor(stacked ? 0.6 : 1)
                .fixedSize(horizontal: false, vertical: true)
        }
        .font(stacked ? .subheadline.weight(.bold) : .headline.weight(.bold))
        .foregroundStyle(colors.text)
        .padding(.horizontal, stacked ? 6 : 16)
        .padding(.vertical, stacked ? 8 : 0)
        .frame(width: stacked ? 72 : nil)
        .frame(minHeight: 44)
        .background(colors.face, in: shape)
        .contentShape(shape)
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
