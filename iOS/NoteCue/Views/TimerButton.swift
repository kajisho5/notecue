import SwiftUI
import NoteCueCore

/// 時間の表示とボタン。始める前は押すとすぐ始まる。動いている・止めているときはメニューが出る。
/// 色だけに頼らず、記号と言葉でも状態を出す。
struct TimerButton: View {
    @Environment(PrompterModel.self) private var model
    @State private var lastPhase: TalkTimer.Phase?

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
        return HStack(spacing: 6) {
            if display.phase == .ready {
                Image(systemName: "play.fill").font(.footnote)
            } else if display.phase == .warning || display.phase == .over {
                Image(systemName: "exclamationmark.triangle")
            }
            Text(L.timerText(display))
                .monospacedDigit()
                .lineLimit(1)
        }
        .font(.headline.weight(.bold))
        .foregroundStyle(colors.text)
        .padding(.horizontal, 16)
        .frame(minHeight: 44)
        .background(colors.face, in: Capsule())
        .contentShape(Capsule())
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
