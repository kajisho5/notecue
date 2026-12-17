import Foundation

/// 資料の保存。資料ごとにフォルダを1つ作り、`deck.json` と小さな絵を入れる。
/// 元の pptx は保存しない。
public struct DeckStorage: Sendable {
    public let root: URL

    public init(root: URL) {
        self.root = root
    }

    public func directory(for id: UUID) -> URL {
        root.appendingPathComponent(id.uuidString, isDirectory: true)
    }

    public func fileURL(deck id: UUID, file: String) -> URL {
        directory(for: id).appendingPathComponent(file)
    }

    private static func encoder() -> JSONEncoder {
        let encoder = JSONEncoder()
        encoder.dateEncodingStrategy = .secondsSince1970
        return encoder
    }

    private static func decoder() -> JSONDecoder {
        let decoder = JSONDecoder()
        decoder.dateDecodingStrategy = .secondsSince1970
        return decoder
    }

    /// 保存済みの資料を全部読む。読めないフォルダは飛ばす。
    public func loadAll() -> [Deck] {
        let manager = FileManager.default
        guard let folders = try? manager.contentsOfDirectory(at: root, includingPropertiesForKeys: nil) else {
            return []
        }
        var decks: [Deck] = []
        for folder in folders {
            let file = folder.appendingPathComponent("deck.json")
            guard let data = try? Data(contentsOf: file),
                  let deck = try? DeckStorage.decoder().decode(Deck.self, from: data) else { continue }
            decks.append(deck)
        }
        return decks
    }

    public func save(_ deck: Deck) throws {
        let folder = directory(for: deck.id)
        try FileManager.default.createDirectory(at: folder, withIntermediateDirectories: true)
        let data = try DeckStorage.encoder().encode(deck)
        try data.write(to: folder.appendingPathComponent("deck.json"), options: .atomic)
    }

    public func write(_ data: Data, deck id: UUID, file: String) throws {
        let folder = directory(for: id)
        try FileManager.default.createDirectory(at: folder, withIntermediateDirectories: true)
        try data.write(to: folder.appendingPathComponent(file), options: .atomic)
    }

    public func delete(_ id: UUID) throws {
        let folder = directory(for: id)
        if FileManager.default.fileExists(atPath: folder.path) {
            try FileManager.default.removeItem(at: folder)
        }
    }

    /// 取り込みの途中でやめたときなど、`deck.json` のないフォルダを片付ける。
    public func removeIncomplete() {
        let manager = FileManager.default
        guard let folders = try? manager.contentsOfDirectory(at: root, includingPropertiesForKeys: nil) else { return }
        for folder in folders
        where !manager.fileExists(atPath: folder.appendingPathComponent("deck.json").path) {
            try? manager.removeItem(at: folder)
        }
    }
}
