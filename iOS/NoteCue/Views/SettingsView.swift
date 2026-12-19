import SwiftUI

/// S-04 設定。iPhone の設定にあるもの（外観・文字サイズ）は複製しない。
struct SettingsView: View {
    @Environment(LibraryStore.self) private var store
    @Environment(\.dismiss) private var dismiss

    var body: some View {
        Form {
            Section {
                NavigationLink(L.howToUse) {
                    TextPage(title: L.howToUse, text: L.howToUseBody)
                }
                Button(L.openSample) {
                    dismiss()
                    store.openSample()
                }
                .foregroundStyle(.primary)
            }
            Section {
                Link(destination: AppInfo.privacyPolicyURL) {
                    HStack {
                        Text(L.privacyPolicy)
                        Spacer()
                        Image(systemName: "arrow.up.right")
                            .foregroundStyle(Color.subText)
                            .accessibilityHidden(true)
                    }
                }
                .foregroundStyle(.primary)
                NavigationLink(L.licenses) {
                    TextPage(title: L.licenses, text: AppInfo.licenseText)
                }
                LabeledContent(L.version, value: AppInfo.version)
            } footer: {
                Text(L.privacyNote)
            }
        }
        .navigationTitle(L.settings)
        .navigationBarTitleDisplayMode(.large)
    }
}

/// 題名と本文だけの画面（使い方、ライセンス表示）。
struct TextPage: View {
    let title: String
    let text: String

    var body: some View {
        ScrollView {
            Text(text)
                .font(.body)
                .frame(maxWidth: 700, alignment: .leading)
                .frame(maxWidth: .infinity, alignment: .leading)
                .scenePadding()
        }
        .navigationTitle(title)
        .navigationBarTitleDisplayMode(.inline)
    }
}

enum AppInfo {
    /// プライバシーポリシーの置き場所（言語ごとのページ）。
    @MainActor static var privacyPolicyURL: URL {
        URL(string: L.privacyPolicyURL) ?? URL(string: "https://seventh-well.com/notecue/privacy/")!
    }

    static var version: String {
        Bundle.main.object(forInfoDictionaryKey: "CFBundleShortVersionString") as? String ?? ""
    }

    static var licenseText: String {
        guard let url = Bundle.main.url(forResource: "Licenses", withExtension: "txt"),
              let text = try? String(contentsOf: url, encoding: .utf8) else { return "" }
        return text
    }
}
