import SwiftUI
import UIKit

/// iPad に外付けのキーボードをつないだときの、→・スペースで「次へ」、← で「前へ」。
/// メニューの割り当てだけだと、iPad では矢印を画面の部品の移動に先に取られるので、カンペが先に受け取る。
struct TurnKeys: UIViewRepresentable {
    let next: () -> Void
    let previous: () -> Void

    func makeUIView(context: Context) -> KeyView { KeyView() }

    func updateUIView(_ view: KeyView, context: Context) {
        view.next = next
        view.previous = previous
    }

    final class KeyView: UIView {
        var next: () -> Void = {}
        var previous: () -> Void = {}

        override var canBecomeFirstResponder: Bool { true }

        override func didMoveToWindow() {
            super.didMoveToWindow()
            if window != nil { becomeFirstResponder() }
        }

        override var keyCommands: [UIKeyCommand]? {
            [
                command(UIKeyCommand.inputRightArrow, #selector(goNext)),
                command(" ", #selector(goNext)),
                command(UIKeyCommand.inputLeftArrow, #selector(goPrevious)),
            ]
        }

        private func command(_ input: String, _ action: Selector) -> UIKeyCommand {
            let command = UIKeyCommand(input: input, modifierFlags: [], action: action)
            command.wantsPriorityOverSystemBehavior = true
            return command
        }

        @objc private func goNext() { next() }
        @objc private func goPrevious() { previous() }
    }
}
