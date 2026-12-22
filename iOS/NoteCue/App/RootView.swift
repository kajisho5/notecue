import SwiftUI
import NoteCueCore

/// 一覧（S-01）とカンペ表示（S-02）を切り替える。カンペ表示はシートではなく画面全体の切り替え。
struct RootView: View {
    @Environment(LibraryStore.self) private var store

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
        .task {
            DemoMode.applyIfRequested(store: store)
        }
    }
}
