import SwiftUI
import UniformTypeIdentifiers
import NoteCueCore

/// S-01 資料の一覧。
struct LibraryView: View {
    @Environment(LibraryStore.self) private var store
    @Environment(\.horizontalSizeClass) private var widthClass
    @Environment(\.dynamicTypeSize) private var typeSize

    @State private var deckToDelete: Deck?
    @State private var deckToRename: Deck?
    @State private var newName = ""

    private static let fileTypes: [UTType] = [
        UTType("org.openxmlformats.presentationml.presentation"),
        UTType("com.microsoft.powerpoint.ppt"),
    ].compactMap { $0 }

    var body: some View {
        VerticalBarReader { verticalBar in
            page(verticalBar: verticalBar)
        }
    }

    private func page(verticalBar: Bool) -> some View {
        @Bindable var store = store
        return content
            .navigationTitle(L.libraryTitle)
            .navigationBarTitleDisplayMode(.large)
            .toolbar {
                ToolbarItem(placement: .topBarLeading) {
                    NavigationLink {
                        SettingsView()
                    } label: {
                        BarLabel(title: L.settings, systemImage: "gearshape", vertical: verticalBar)
                    }
                    .plainButton(verticalBar)
                }
                .sharedBackgroundVisibility(verticalBar ? .hidden : .automatic)
                .verticalPreferred()
                ToolbarItem(placement: .topBarTrailing) {
                    if verticalBar {
                        Button {
                            store.isPickerPresented = true
                        } label: {
                            BarLabel(title: L.choosePowerPoint, systemImage: "plus", vertical: true,
                                     prominent: store.importing == nil)
                        }
                        .buttonStyle(.plain)
                        .disabled(store.importing != nil)
                    } else {
                        Button {
                            store.isPickerPresented = true
                        } label: {
                            BarLabel(title: L.choosePowerPoint, systemImage: "plus")
                        }
                        .buttonStyle(.glassProminent)
                        .disabled(store.importing != nil)
                    }
                }
                .sharedBackgroundVisibility(verticalBar ? .hidden : .automatic)
                .verticalPreferred()
            }
            .fileImporter(isPresented: $store.isPickerPresented, allowedContentTypes: Self.fileTypes) { result in
                if case .success(let url) = result { store.enqueue(url) }
            }
            .dropDestination(for: URL.self) { urls, _ in
                let files = urls.filter(\.isFileURL)
                for file in files { store.enqueue(file) }
                return !files.isEmpty
            }
            .alert(L.cannotOpenTitle, isPresented: errorBinding, presenting: store.importError) { _ in
                Button(L.chooseAnotherFile) { store.isPickerPresented = true }
                    .keyboardShortcut(.defaultAction)
                Button(L.close, role: .cancel) {}
            } message: { error in
                Text(L.importErrorMessage(error))
            }
            .alert(L.noNotesTitle, isPresented: noNotesBinding, presenting: store.noNotesDeckID) { id in
                Button(L.openAnyway) { store.open(id) }
                    .keyboardShortcut(.defaultAction)
                Button(L.close, role: .cancel) {}
            } message: { _ in
                Text(L.noNotesMessage)
            }
            .alert(deckToDelete.map { L.deleteTitle($0.title) } ?? "",
                   isPresented: Binding(get: { deckToDelete != nil }, set: { if !$0 { deckToDelete = nil } }),
                   presenting: deckToDelete) { deck in
                Button(L.delete, role: .destructive) { store.delete(deck.id) }
                Button(L.cancel, role: .cancel) {}
            } message: { _ in
                Text(L.deleteMessage)
            }
            .alert(L.renameTitle,
                   isPresented: Binding(get: { deckToRename != nil }, set: { if !$0 { deckToRename = nil } }),
                   presenting: deckToRename) { deck in
                TextField(L.renameTitle, text: $newName)
                    .submitLabel(.done)
                Button(L.change) { store.rename(deck.id, to: newName) }
                    .keyboardShortcut(.defaultAction)
                    .disabled(newName.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty)
                Button(L.cancel, role: .cancel) {}
            } message: { _ in
                Text(L.renameMessage)
            }
    }

    private var errorBinding: Binding<Bool> {
        Binding(get: { store.importError != nil }, set: { if !$0 { store.importError = nil } })
    }

    private var noNotesBinding: Binding<Bool> {
        Binding(get: { store.noNotesDeckID != nil }, set: { if !$0 { store.noNotesDeckID = nil } })
    }

    @ViewBuilder
    private var content: some View {
        if store.decks.isEmpty && store.importing == nil {
            EmptyLibraryView()
        } else if widthClass == .regular {
            ScrollView {
                LazyVGrid(columns: [GridItem(.flexible(), spacing: 40), GridItem(.flexible(), spacing: 40)],
                          alignment: .leading, spacing: 0) {
                    if let importing = store.importing {
                        VStack(spacing: 0) {
                            ImportingRow(importing: importing)
                            Divider().overlay(Color.hairline)
                        }
                    }
                    ForEach(store.decks) { deck in
                        VStack(spacing: 0) {
                            row(deck)
                            Divider().overlay(Color.hairline)
                        }
                    }
                }
                .scenePadding(.horizontal)
                .padding(.top, 8)
            }
        } else {
            List {
                if let importing = store.importing {
                    ImportingRow(importing: importing)
                        .listRowSeparatorTint(Color.hairline)
                        .listRowSeparator(.hidden, edges: .top)
                        .listRowInsets(EdgeInsets(top: 0, leading: 16, bottom: 0, trailing: 12))
                }
                ForEach(store.decks) { deck in
                    row(deck)
                        .listRowSeparatorTint(Color.hairline)
                        .listRowSeparator(.hidden, edges: .top)
                        .listRowInsets(EdgeInsets(top: 0, leading: 16, bottom: 0, trailing: 8))
                        .swipeActions(edge: .trailing, allowsFullSwipe: false) {
                            // 確かめてから消すので、行がすぐ消える動きは付けない。
                            Button(L.delete) { deckToDelete = deck }
                                .tint(Color.destructive)
                        }
                }
            }
            .listStyle(.plain)
        }
    }

    private func row(_ deck: Deck) -> some View {
        DeckRow(deck: deck, large: widthClass == .regular,
                thumbnail: deck.slides.first.flatMap { store.thumbnailURL(deck: deck, slide: $0) },
                open: { store.open(deck.id) },
                rename: {
                    newName = deck.title
                    deckToRename = deck
                },
                delete: { deckToDelete = deck })
    }
}

/// 資料の1行。行を押すと開く。「…」・長押しで「名前を変える」「削除」。
struct DeckRow: View {
    let deck: Deck
    let large: Bool
    let thumbnail: URL?
    let open: () -> Void
    let rename: () -> Void
    let delete: () -> Void

    @Environment(\.dynamicTypeSize) private var typeSize

    var body: some View {
        HStack(spacing: 4) {
            Button(action: open) {
                HStack(spacing: 14) {
                    if !typeSize.isAccessibilitySize {
                        SlideThumbnail(url: thumbnail, number: 1, aspect: deck.slideAspect, height: large ? 56 : 45)
                    }
                    VStack(alignment: .leading, spacing: 4) {
                        Text(deck.title)
                            .font(.headline)
                            .foregroundStyle(.primary)
                            .lineLimit(typeSize.isAccessibilitySize ? 2 : 1)
                        Text(L.deckSubtitle(deck))
                            .font(.subheadline)
                            .foregroundStyle(Color.subText)
                            .lineLimit(typeSize.isAccessibilitySize ? 3 : 1)
                    }
                    Spacer(minLength: 0)
                }
                .frame(minHeight: 68)
                .contentShape(Rectangle())
            }
            .buttonStyle(.plain)
            .hoverEffect(.highlight)

            Menu {
                menuItems
            } label: {
                Image(systemName: "ellipsis")
                    .font(.headline)
                    .frame(width: 44, height: 44)
                    .contentShape(Rectangle())
            }
            .buttonStyle(.plain)
            .accessibilityLabel(L.moreActions(deck.title))
        }
        .padding(.vertical, 6)
        .contextMenu { menuItems }
    }

    @ViewBuilder
    private var menuItems: some View {
        Button(action: rename) { Label(L.rename, systemImage: "pencil") }
        Button(role: .destructive, action: delete) { Label(L.delete, systemImage: "trash") }
    }
}

/// 取り込み中の仮の行。枚数が分かるので、進み具合は確定的に出す。
struct ImportingRow: View {
    @Environment(LibraryStore.self) private var store
    let importing: LibraryStore.Importing
    @Environment(\.dynamicTypeSize) private var typeSize

    var body: some View {
        HStack(spacing: 14) {
            if !typeSize.isAccessibilitySize {
                // まだ絵がないので、空の枠だけ出す。
                RoundedRectangle(cornerRadius: 6, style: .continuous)
                    .fill(Color.buttonFace)
                    .frame(width: 80, height: 45)
                    .accessibilityHidden(true)
            }
            VStack(alignment: .leading, spacing: 6) {
                Text(importing.name)
                    .font(.headline)
                    .lineLimit(1)
                Text(L.importProgress(done: importing.done, total: importing.total))
                    .font(.subheadline)
                    .monospacedDigit()
                    .foregroundStyle(Color.subText)
                ProgressView(value: Double(importing.done), total: Double(max(importing.total, 1)))
                    .tint(.primary)
            }
            Spacer(minLength: 0)
            Button {
                store.cancelImport()
            } label: {
                Text(L.stopImport)
                    .font(.subheadline.weight(.semibold))
                    .padding(.horizontal, 18)
                    .frame(minHeight: 44)
            }
            .buttonStyle(FaceCapsuleStyle())
        }
        .frame(minHeight: 68)
        .padding(.vertical, 6)
        .accessibilityElement(children: .contain)
    }
}

/// 空の一覧。最初の案内を兼ねる。
struct EmptyLibraryView: View {
    @Environment(LibraryStore.self) private var store
    @Environment(\.dynamicTypeSize) private var typeSize

    var body: some View {
        // 収まるときは中央に置く。文字が大きくて収まらないときは縦に動かせるようにする。
        ViewThatFits(in: .vertical) {
            guide
                .frame(maxWidth: .infinity, maxHeight: .infinity)
            ScrollView {
                guide
                    .frame(maxWidth: .infinity)
                    .padding(.vertical, 16)
            }
        }
    }

    private var guide: some View {
        VStack(spacing: 14) {
            Image(systemName: "doc.text")
                .font(.system(size: 56, weight: .light))
                .foregroundStyle(Color.subText)
                .padding(.bottom, 14)
                .accessibilityHidden(true)
            Text(L.emptyTitle)
                .font(.title2.weight(.bold))
                .multilineTextAlignment(.center)
                .fixedSize(horizontal: false, vertical: true)
            Text(L.emptyMessage)
                .font(.subheadline)
                .foregroundStyle(Color.subText)
                .multilineTextAlignment(.center)
                .fixedSize(horizontal: false, vertical: true)
            VStack(spacing: 12) {
                Button {
                    store.isPickerPresented = true
                } label: {
                    Label(L.choosePowerPoint, systemImage: "plus")
                        .font(.headline)
                        .multilineTextAlignment(.center)
                        .padding(.horizontal, 20)
                        .padding(.vertical, 10)
                        .frame(minHeight: 52)
                }
                .buttonStyle(FilledCapsuleStyle())
                Button {
                    store.openSample()
                } label: {
                    Text(L.trySample)
                        .font(.headline)
                        .multilineTextAlignment(.center)
                        .padding(.horizontal, 20)
                        .padding(.vertical, 10)
                        .frame(maxWidth: .infinity, minHeight: 52)
                }
                .buttonStyle(FaceCapsuleStyle())
            }
            .frame(maxWidth: typeSize.isAccessibilitySize ? .infinity : 300)
            .padding(.top, 22)
        }
        .padding(.horizontal, typeSize.isAccessibilitySize ? 16 : 32)
    }
}
