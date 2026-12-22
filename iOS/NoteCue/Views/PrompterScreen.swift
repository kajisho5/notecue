import SwiftUI
import NoteCueCore

/// S-02 カンペ表示。使える幅と高さ（サイズクラス）で構成を決める。
///  - 広い × ふつう：左にスライド一覧、右にカンペ
///  - せまい × ふつう：1列
///  - 高さが低い：2列（左に目印と「前へ」、右に本文と「次へ」）
struct PrompterScreen: View {
    @Environment(LibraryStore.self) private var store
    @Environment(\.horizontalSizeClass) private var widthClass
    @Environment(\.verticalSizeClass) private var heightClass
    @AppStorage(DisplayKeys.skipHidden) private var skipHidden = true

    @State private var model: PrompterModel?
    let deck: Deck

    var body: some View {
        Group {
            if let model {
                layout(model)
                    .environment(model)
            } else {
                Color(.systemBackground)
            }
        }
        .onAppear {
            if model == nil {
                let created = PrompterModel(deck: deck, store: store, skipHidden: skipHidden)
                model = created
            }
            store.activePrompter = model
            // カンペ表示中は自動ロックを止める。
            UIApplication.shared.isIdleTimerDisabled = true
        }
        .onDisappear {
            // 別のカンペ表示に入れ替わったときは、そちらの分を消さない。
            guard store.activePrompter === model else { return }
            store.activePrompter = nil
            UIApplication.shared.isIdleTimerDisabled = false
        }
        .onChange(of: skipHidden) { _, newValue in
            model?.skipHidden = newValue
        }
    }

    @ViewBuilder
    private func layout(_ model: PrompterModel) -> some View {
        let wide = widthClass == .regular && heightClass == .regular
        Group {
            if wide {
                NavigationSplitView(columnVisibility: .constant(.all)) {
                    SlideListView(showsCurrent: true)
                        .navigationTitle(model.deck.title)
                        .navigationBarTitleDisplayMode(.inline)
                        .toolbar {
                            ToolbarItem(placement: .cancellationAction) { CloseButton { model.close() } }
                        }
                        // 一覧は常に出しておくので、畳むボタンは出さない。
                        .toolbar(removing: .sidebarToggle)
                        .navigationSplitViewColumnWidth(min: 260, ideal: 320, max: 380)
                } detail: {
                    NavigationStack {
                        VerticalBarReader { PrompterPage(wide: true, verticalBar: $0) }
                    }
                }
                .navigationSplitViewStyle(.balanced)
            } else {
                NavigationStack {
                    VerticalBarReader { PrompterPage(wide: false, verticalBar: $0) }
                }
            }
        }
        .onAppear { model.showsListColumn = wide }
        .onChange(of: wide) { _, newValue in
            model.showsListColumn = newValue
            if newValue, model.sheet == .slideList { model.sheet = nil }
        }
    }
}

/// 閉じる（×）。記号だけでよい3つのうちの1つ。
struct CloseButton: View {
    let action: () -> Void

    var body: some View {
        Button(action: action) {
            Label(L.close, systemImage: "xmark")
                .labelStyle(.iconOnly)
        }
    }
}

/// カンペの本体（上のバー、進み具合、番号・題名・絵、本文、次の出だし、「前へ」「次へ」）。
struct PrompterPage: View {
    @Environment(PrompterModel.self) private var model
    @Environment(\.verticalSizeClass) private var heightClass
    @Environment(\.dynamicTypeSize) private var typeSize
    let wide: Bool
    /// 上のバーの項目が、画面の端の縦の列に並ぶ配置（iPhone Duo）。
    let verticalBar: Bool

    var body: some View {
        @Bindable var model = model
        Group {
            if heightClass == .compact {
                lowLayout
            } else {
                tallLayout
            }
        }
        .background(Color(.systemBackground))
        .navigationBarTitleDisplayMode(.inline)
        .toolbar {
            if !wide {
                ToolbarItem(placement: .cancellationAction) {
                    Button {
                        model.close()
                    } label: {
                        BarLabel(title: L.close, systemImage: "xmark", vertical: verticalBar, showsTitleInRow: false)
                    }
                    .plainButton(verticalBar)
                }
                .sharedBackgroundVisibility(verticalBar ? .hidden : .automatic)
                .verticalPreferred()
            }
            if verticalBar && !wide {
                // 縦の列があるときは「一覧」も列に入れて、本文の場所を広く取る。
                ToolbarItem(placement: .topBarTrailing) {
                    Button {
                        model.sheet = .slideList
                    } label: {
                        BarLabel(title: L.list, systemImage: "list.bullet", vertical: true)
                    }
                    .buttonStyle(.plain)
                }
                .sharedBackgroundVisibility(.hidden)
                .verticalPreferred()
            }
            ToolbarItem(placement: .topBarTrailing) {
                Button {
                    model.sheet = .display
                } label: {
                    BarLabel(title: L.textAndTime, systemImage: "textformat.size", vertical: verticalBar)
                }
                .plainButton(verticalBar)
            }
            .sharedBackgroundVisibility(verticalBar ? .hidden : .automatic)
            .verticalPreferred()
            ToolbarItem(placement: wide || verticalBar ? .topBarTrailing : .principal) {
                TimerButton(stacked: verticalBar)
            }
            .sharedBackgroundVisibility(.hidden)
            .verticalPreferred()
        }
        // バーのボタンに付けると、広い画面でボタンが「…」に畳まれて開かないことがあったので、画面の側に付ける。
        // 「文字と時間」を出したまま後ろの「一覧」を押せるので、シートは1か所にまとめて入れ替える。
        .sheet(item: $model.sheet) { sheet in
            Group {
                switch sheet {
                case .display: DisplaySheet()
                case .slideList: slideListSheet
                }
            }
            .environment(model)
        }
        .background {
            // 外付けのキーボードのスペースキーと、クリッカーが送る Page Down / Page Up でもめくれるようにする。
            Group {
                Button("") { model.goNext() }
                    .keyboardShortcut(.space, modifiers: [])
                Button("") { model.goNext() }
                    .keyboardShortcut(.pageDown, modifiers: [])
                Button("") { model.goPrevious() }
                    .keyboardShortcut(.pageUp, modifiers: [])
            }
            .opacity(0)
            .accessibilityHidden(true)
        }
    }

    private var slideListSheet: some View {
        NavigationStack {
            SlideListView(showsCurrent: true)
                .navigationTitle(L.slideList)
                .navigationBarTitleDisplayMode(.inline)
                .toolbar {
                    ToolbarItem(placement: .cancellationAction) {
                        CloseButton { model.sheet = nil }
                    }
                }
        }
    }

    private var showsExtras: Bool { !typeSize.isAccessibilitySize }

    /// 縦に積む構成（iPhone の縦、広い画面の右の列）。
    private var tallLayout: some View {
        VStack(alignment: .leading, spacing: 0) {
            ProgressBar(index: model.index, count: model.count)
                .padding(.bottom, 12)
            SlideBadge(wide: wide, showsListButton: !wide && !verticalBar)
                .padding(.bottom, wide ? 20 : 14)
            NoteArea(wide: wide)
            if showsExtras {
                Divider().overlay(Color.hairline)
                    .padding(.bottom, 10)
            }
            if wide {
                HStack(alignment: .center, spacing: 20) {
                    if showsExtras { NextPeek() }
                    Spacer(minLength: 0)
                    TurnButtons(height: 64)
                        .frame(maxWidth: 440)
                }
            } else {
                if showsExtras {
                    NextPeek()
                        .padding(.bottom, 12)
                }
                TurnButtons(height: 56)
            }
        }
        .frame(maxWidth: wide ? 900 : .infinity, alignment: .leading)
        .frame(maxWidth: .infinity, alignment: .leading)
        .padding(.horizontal, wide ? 12 : 4)
        .scenePadding(.horizontal)
        .padding(.top, 6)
        .padding(.bottom, 8)
    }

    /// 高さが低いときの2列（iPhone の横など）。
    private var lowLayout: some View {
        HStack(alignment: .top, spacing: 20) {
            VStack(alignment: .leading, spacing: 10) {
                ProgressBar(index: model.index, count: model.count)
                SlideBadge(wide: false, showsListButton: !verticalBar, stacked: true)
                Spacer(minLength: 0)
                if showsExtras { NextPeek() }
                TurnButton(forward: false, height: 52)
            }
            .frame(maxWidth: 260)
            VStack(alignment: .leading, spacing: 8) {
                NoteArea(wide: false)
                TurnButton(forward: true, height: 52)
            }
        }
        .scenePadding(.horizontal)
        .padding(.vertical, 6)
    }
}

/// 進み具合の棒。番号と同じ内容なので読み上げない。
struct ProgressBar: View {
    let index: Int
    let count: Int

    var body: some View {
        GeometryReader { proxy in
            ZStack(alignment: .leading) {
                Capsule().fill(Color.hairline)
                Capsule().fill(Color.primary)
                    .frame(width: proxy.size.width * CGFloat(index + 1) / CGFloat(max(count, 1)))
            }
        }
        .frame(height: 3)
        .accessibilityHidden(true)
    }
}

/// 番号・題名・小さな絵（と「一覧」ボタン）。
struct SlideBadge: View {
    @Environment(PrompterModel.self) private var model
    @Environment(\.dynamicTypeSize) private var typeSize
    let wide: Bool
    let showsListButton: Bool
    /// 横向きの細い列では、絵の下に番号と題を積む（横に並べると題が入らない）。
    var stacked = false

    var body: some View {
        if stacked {
            VStack(alignment: .leading, spacing: 8) {
                HStack(alignment: .center, spacing: 12) {
                    thumbnail
                    Spacer(minLength: 8)
                    listButton
                }
                labels
            }
        } else {
            HStack(alignment: .center, spacing: 12) {
                thumbnail
                labels
                Spacer(minLength: 8)
                listButton
            }
        }
    }

    @ViewBuilder
    private var thumbnail: some View {
        if !typeSize.isAccessibilitySize {
            let slide = model.current
            SlideThumbnail(url: model.thumbnailURL(for: slide), number: slide.id + 1,
                           aspect: model.deck.slideAspect, height: wide ? 81 : 54)
        }
    }

    private var labels: some View {
        let slide = model.current
        return VStack(alignment: .leading, spacing: 2) {
            Text(verbatim: "\(slide.id + 1) / \(model.count)")
                .font(.title3.weight(.bold))
                .monospacedDigit()
                .lineLimit(1)
            if let title = slide.title {
                Text(title)
                    .font(.headline)
                    .lineLimit(typeSize.isAccessibilitySize ? 2 : 1)
            }
        }
        .accessibilityElement(children: .ignore)
        .accessibilityLabel(L.slidePosition(number: slide.id + 1, count: model.count, title: slide.title))
        .accessibilityAddTraits(.isHeader)
    }

    @ViewBuilder
    private var listButton: some View {
        if showsListButton {
            Button {
                model.sheet = .slideList
            } label: {
                Label(L.list, systemImage: "list.bullet")
                    .font(.subheadline.weight(.semibold))
                    .lineLimit(1)
                    .fixedSize()
                    .padding(.horizontal, 14)
                    .frame(minHeight: 44)
            }
            .buttonStyle(FaceCapsuleStyle())
            // 補助のボタンなので、文字の拡大はここまでにして本文の場所を守る。
            .dynamicTypeSize(...DynamicTypeSize.accessibility1)
        }
    }
}

/// 次のスライドの出だし。最後のスライドでは、その旨を出す。
struct NextPeek: View {
    @Environment(PrompterModel.self) private var model

    var body: some View {
        VStack(alignment: .leading, spacing: 3) {
            if let next = model.nextSlide {
                HStack(spacing: 10) {
                    Text(L.nextLabel)
                    Text(verbatim: [String(next.id + 1), next.title].compactMap { $0 }.joined(separator: " "))
                        .lineLimit(1)
                }
                .font(.subheadline.weight(.semibold))
                Text(next.notesLead ?? L.noNotesShort)
                    .font(.subheadline)
                    .foregroundStyle(Color.subText)
                    .lineLimit(1)
            } else {
                Text(L.lastSlide)
                    .font(.subheadline.weight(.semibold))
                    .foregroundStyle(Color.subText)
            }
        }
        .frame(maxWidth: .infinity, alignment: .leading)
        .accessibilityElement(children: .ignore)
        .accessibilityLabel(model.nextSlide.map { L.nextSlideSpoken(number: $0.id + 1, title: $0.title) } ?? L.lastSlide)
    }
}

/// 「前へ」「次へ」。塗りは「次へ」だけ。
struct TurnButtons: View {
    @ScaledMetric(relativeTo: .title3) private var previousWidth: CGFloat = 116
    let height: CGFloat

    var body: some View {
        HStack(spacing: 12) {
            TurnButton(forward: false, height: height)
                .frame(maxWidth: min(previousWidth, 200))
            TurnButton(forward: true, height: height)
        }
    }
}

struct TurnButton: View {
    @Environment(PrompterModel.self) private var model
    @ScaledMetric(relativeTo: .title3) private var scale: CGFloat = 1
    let forward: Bool
    let height: CGFloat

    var body: some View {
        let label = HStack(spacing: 8) {
            if !forward { Image(systemName: "chevron.backward") }
            Text(forward ? L.next : L.previous)
            if forward { Image(systemName: "chevron.forward") }
        }
        .font(.title3.weight(.semibold))
        .frame(maxWidth: .infinity, minHeight: min(height * scale, 96))

        if forward {
            Button { model.goNext() } label: { label }
                .buttonStyle(FilledCapsuleStyle())
                .disabled(!model.canGoNext)
        } else {
            Button { model.goPrevious() } label: { label }
                .buttonStyle(FaceCapsuleStyle())
                .disabled(!model.canGoPrevious)
        }
    }
}
