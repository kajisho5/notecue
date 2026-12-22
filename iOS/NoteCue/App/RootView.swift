import StoreKit
import SwiftUI
import NoteCueCore

/// 一覧（S-01）とカンペ表示（S-02）を切り替える。カンペ表示はシートではなく画面全体の切り替え。
struct RootView: View {
    @Environment(LibraryStore.self) private var store
    @Environment(\.requestReview) private var requestReview

    var body: some View {
        Group {
            if let deck = store.deck(store.openDeckID) {
                PrompterScreen(deck: deck)
                    .id(deck.id)
                    .transition(.opacity)
            } else {
                NavigationStack {
                    LibraryView()
                }
                .transition(.opacity)
            }
        }
        .animation(.easeInOut(duration: 0.2), value: store.openDeckID)
        .tint(.primary)
        .onOpenURL { url in
            store.openFromOutside(url)
        }
        // 発表を終えて一覧に戻ったところで、App Store の評価をお願いする（発表の途中や起動の直後には出さない）。
        .task(id: store.openDeckID) {
            guard store.openDeckID == nil else { return }
            try? await Task.sleep(for: .seconds(1.5))
            if !Task.isCancelled, store.takeReviewRequest() { requestReview() }
        }
        .task {
            DemoMode.applyIfRequested(store: store)
        }
    }
}
