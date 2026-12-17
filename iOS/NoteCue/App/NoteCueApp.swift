import SwiftUI
import NoteCueCore

@main
struct NoteCueApp: App {
    @State private var store = LibraryStore()

    var body: some Scene {
        WindowGroup {
            RootView()
                .environment(store)
        }
        .commands {
            AppCommands(store: store)
        }
    }
}

/// メニューバー（iPad）と外付けキーボードの操作。メニューにしかない機能は作らない。
@MainActor
struct AppCommands: Commands {
    let store: LibraryStore
    @AppStorage(DisplayKeys.textScaleIndex) private var textScaleIndex = DisplayOptions.defaultTextScaleIndex

    private var prompter: PrompterModel? { store.activePrompter }

    var body: some Commands {
        CommandGroup(replacing: .newItem) {
            Button(L.menuChooseFile) { store.isPickerPresented = true }
                .keyboardShortcut("o", modifiers: .command)
                .disabled(store.openDeckID != nil || store.importing != nil)
        }
        CommandGroup(after: .toolbar) {
            Button(L.menuNextSlide) { prompter?.goNext() }
                .keyboardShortcut(.rightArrow, modifiers: [])
                .disabled(prompter?.canGoNext != true)
            Button(L.menuPreviousSlide) { prompter?.goPrevious() }
                .keyboardShortcut(.leftArrow, modifiers: [])
                .disabled(prompter?.canGoPrevious != true)
            Button(L.slideList) { prompter?.isSlideListPresented = true }
                .keyboardShortcut("l", modifiers: .command)
                .disabled(prompter == nil || prompter?.showsListColumn == true)
            Divider()
            Button(L.menuLargerText) { textScaleIndex = min(textScaleIndex + 1, DisplayOptions.textScales.count - 1) }
                .keyboardShortcut("+", modifiers: .command)
                .disabled(prompter == nil || textScaleIndex >= DisplayOptions.textScales.count - 1)
            Button(L.menuSmallerText) { textScaleIndex = max(textScaleIndex - 1, 0) }
                .keyboardShortcut("-", modifiers: .command)
                .disabled(prompter == nil || textScaleIndex <= 0)
            Button(L.menuTextAndTime) { prompter?.isDisplaySheetPresented = true }
                .disabled(prompter == nil)
            Divider()
            Button(L.menuClosePrompter) { prompter?.close() }
                .keyboardShortcut(.escape, modifiers: [])
                .disabled(prompter == nil)
        }
    }
}
