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

    private static let fileTypes: [UTType] = [DroppedFile.pptx, DroppedFile.ppt]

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
                // 資料がないときは、真ん中の案内に同じボタンがあるので出さない。
                if !isEmpty {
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
            }
            .fileImporter(isPresented: $store.isPickerPresented, allowedContentTypes: Self.fileTypes) { result in
                if case .success(let url) = result { store.enqueue(url) }
            }
            .dropDestination(for: DroppedFile.self) { dropped, _ in
                let files = dropped.filter(\.url.isFileURL)
                for file in files {
                    store.enqueue(file.url)
                    file.removeCopy()
                }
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

    private var isEmpty: Bool { store.decks.isEmpty && store.importing == nil }

    /// 区切り線の始まり。題名の頭にそろえる。
    private var separatorInset: CGFloat {
        guard !typeSize.isAccessibilitySize else { return 0 }
        return (widthClass == .regular ? DeckTile.wideSize : DeckTile.compactSize).width + DeckTile.gap
    }

    /// 2列の一覧で、いちばん下の段には線を引かない。
    private func gridDivider(at position: Int) -> some View {
        let count = store.decks.count + (store.importing == nil ? 0 : 1)
        return Divider()
            .overlay(Color.hairline)
            .padding(.leading, separatorInset)
            .opacity(position / 2 < (count - 1) / 2 ? 1 : 0)
    }

    @ViewBuilder
    private var content: some View {
        if isEmpty {
            EmptyLibraryView()
        } else if widthClass == .regular {
            ScrollView {
                LazyVGrid(columns: [GridItem(.flexible(), spacing: 40), GridItem(.flexible(), spacing: 40)],
                          alignment: .leading, spacing: 0) {
                    if let importing = store.importing {
                        VStack(spacing: 0) {
                            ImportingRow(importing: importing, large: true)
                            gridDivider(at: 0)
                        }
                    }
                    ForEach(Array(store.decks.enumerated()), id: \.element.id) { index, deck in
                        VStack(spacing: 0) {
                            row(deck)
                            gridDivider(at: index + (store.importing == nil ? 0 : 1))
                        }
                    }
                }
                .scenePadding(.horizontal)
                .padding(.top, 8)
            }
        } else {
            List {
                if let importing = store.importing {
                    ImportingRow(importing: importing, large: false)
                        .alignmentGuide(.listRowSeparatorLeading) { $0[.leading] + separatorInset }
                        .listRowSeparatorTint(Color.hairline)
                        .listRowSeparator(.hidden, edges: .top)
                        .listRowSeparator(store.decks.isEmpty ? .hidden : .visible, edges: .bottom)
                        .listRowInsets(EdgeInsets(top: 0, leading: 16, bottom: 0, trailing: 12))
                }
                ForEach(store.decks) { deck in
                    row(deck)
                        .alignmentGuide(.listRowSeparatorLeading) { $0[.leading] + separatorInset }
                        .listRowSeparatorTint(Color.hairline)
                        .listRowSeparator(.hidden, edges: .top)
                        .listRowSeparator(deck.id == store.decks.last?.id ? .hidden : .visible, edges: .bottom)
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
                HStack(spacing: DeckTile.gap) {
                    if !typeSize.isAccessibilitySize {
                        DeckTile(url: thumbnail, title: deck.title, size: large ? DeckTile.wideSize : DeckTile.compactSize)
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
                    // 枠の大きさが決まっているので、記号の拡大はここまでにする（画面の端に寄りすぎるのを防ぐ）。
                    .dynamicTypeSize(...DynamicTypeSize.accessibility1)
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
    let large: Bool
    @Environment(\.dynamicTypeSize) private var typeSize

    var body: some View {
        let tile = large ? DeckTile.wideSize : DeckTile.compactSize
        HStack(spacing: DeckTile.gap) {
            if !typeSize.isAccessibilitySize {
                // まだ絵がないので、空の枠だけ出す。
                RoundedRectangle(cornerRadius: 6, style: .continuous)
                    .fill(Color.buttonFace)
                    .frame(width: tile.width, height: tile.height)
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
