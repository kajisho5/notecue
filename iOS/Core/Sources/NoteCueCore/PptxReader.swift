import Foundation
import ZIPFoundation

/// 取り込みに失敗した理由。画面の文面は設計書5章の表に対応する。
public enum ImportError: Error, Equatable, Sendable {
    case passwordProtected
    case oldFormat
    case notPptx
    case noSlides
    case diskFull
    case cancelled
}

/// 1枚ぶんの読み取り結果。
public struct ParsedSlide: Equatable, Sendable {
    public var slide: Slide
    /// スライドの中でいちばん大きい画像の、zip の中の場所。なければ nil。
    public var picturePath: String?
}

/// pptx（zip＋XML）を開いて、スライドを1枚ずつ読む。
/// 枚数は開いた直後に分かるので、進み具合を確定的に出せる。
public final class PptxReader {
    public let slideCount: Int
    /// スライドの横÷縦。
    public let slideAspect: Double

    private let archive: Archive
    private let slidePaths: [String]

    /// XML 1つの大きさの上限（壊れた・悪意のあるファイルへの備え）。
    private static let maxXMLBytes: UInt64 = 64 * 1024 * 1024
    /// 画像1つの大きさの上限。
    public static let maxPictureBytes: UInt64 = 48 * 1024 * 1024

    public init(url: URL) throws {
        let kind = PptxReader.sniff(url: url)
        switch kind {
        case .ole(let reason): throw reason
        case .unreadable: throw ImportError.notPptx
        case .zip: break
        }
        let archive: Archive
        do {
            archive = try Archive(url: url, accessMode: .read, pathEncoding: nil)
        } catch {
            throw ImportError.notPptx
        }
        self.archive = archive

        guard let presentation = PptxReader.xml(archive, "ppt/presentation.xml"),
              let rels = PptxReader.xml(archive, "ppt/_rels/presentation.xml.rels") else {
            throw ImportError.notPptx
        }
        let targets = PptxReader.relationships(rels, base: "ppt/")
        var paths: [String] = []
        for sldId in presentation.child("sldIdLst")?.children(named: "sldId") ?? [] {
            guard let rid = sldId.prefixedAttr("id"), let rel = targets[rid], !rel.external else { continue }
            if archive[rel.path] != nil { paths.append(rel.path) }
        }
        guard !paths.isEmpty else { throw ImportError.noSlides }
        self.slidePaths = paths
        self.slideCount = paths.count

        if let size = presentation.child("sldSz"),
           let cx = Double(size.attr("cx") ?? ""), let cy = Double(size.attr("cy") ?? ""), cx > 0, cy > 0 {
            self.slideAspect = min(max(cx / cy, 0.5), 3.0)
        } else {
            self.slideAspect = 4.0 / 3.0
        }
    }

    /// `index` は 0 始まり。
    public func readSlide(at index: Int) throws -> ParsedSlide {
        let path = slidePaths[index]
        guard let root = PptxReader.xml(archive, path) else { throw ImportError.notPptx }

        let show = root.attr("show")
        let isHidden = show == "0" || show == "false"
        let rels = PptxReader.xml(archive, PptxReader.relsPath(for: path))
            .map { PptxReader.relationships($0, base: PptxReader.directory(of: path)) } ?? [:]

        var notes: [NoteParagraph] = []
        if let notesRel = rels.values.first(where: { $0.type.hasSuffix("/notesSlide") && !$0.external }),
           let notesRoot = PptxReader.xml(archive, notesRel.path) {
            notes = PptxReader.notes(in: notesRoot)
        }

        let slide = Slide(id: index, title: PptxReader.title(in: root), isHidden: isHidden, notes: notes)
        return ParsedSlide(slide: slide, picturePath: largestPicture(in: root, rels: rels))
    }

    /// zip の中の1つを取り出す。上限を超えるもの・ないものは nil。
    public func data(at path: String, limit: UInt64 = PptxReader.maxPictureBytes) -> Data? {
        PptxReader.data(archive, path, limit: limit)
    }

    // MARK: - ファイルの種類

    private enum Kind {
        case zip
        case ole(ImportError)
        case unreadable
    }

    /// 先頭の数バイトで種類を見分ける。パスワード付きの pptx と古い .ppt は、
    /// どちらも zip ではなく OLE という入れ物になっている。
    private static func sniff(url: URL) -> Kind {
        guard let handle = try? FileHandle(forReadingFrom: url) else { return .unreadable }
        defer { try? handle.close() }
        guard let head = try? handle.read(upToCount: 8), head.count >= 4 else { return .unreadable }
        if head.starts(with: [0x50, 0x4B]) { return .zip }
        guard head.starts(with: [0xD0, 0xCF, 0x11, 0xE0]) else { return .unreadable }

        // OLE の目次の名前は UTF-16LE。ファイル全体（大きければ前後 8MB ずつ）から探す。
        let window = 8 * 1024 * 1024
        var bytes = Data()
        if let size = try? handle.seekToEnd(), size > UInt64(window * 2) {
            try? handle.seek(toOffset: 0)
            bytes.append((try? handle.read(upToCount: window)) ?? Data())
            try? handle.seek(toOffset: size - UInt64(window))
            bytes.append((try? handle.read(upToCount: window)) ?? Data())
        } else {
            try? handle.seek(toOffset: 0)
            bytes = (try? handle.readToEnd()) ?? Data()
        }
        func contains(_ name: String) -> Bool {
            guard let needle = name.data(using: .utf16LittleEndian) else { return false }
            return bytes.range(of: needle) != nil
        }
        if contains("EncryptedPackage") { return .ole(.passwordProtected) }
        let ext = url.pathExtension.lowercased()
        if contains("PowerPoint Document") || ["ppt", "pps", "pot"].contains(ext) { return .ole(.oldFormat) }
        return .ole(.notPptx)
    }

    // MARK: - zip と関係ファイル

    private static func data(_ archive: Archive, _ path: String, limit: UInt64) -> Data? {
        guard let entry = archive[path], entry.type == .file, entry.uncompressedSize <= limit else { return nil }
        var data = Data()
        data.reserveCapacity(Int(entry.uncompressedSize))
        do {
            _ = try archive.extract(entry, skipCRC32: true) { chunk in
                data.append(chunk)
            }
        } catch {
            return nil
        }
        return data
    }

    private static func xml(_ archive: Archive, _ path: String) -> XMLNode? {
        data(archive, path, limit: maxXMLBytes).flatMap(MiniXML.parse)
    }

    struct Relationship {
        var type: String
        var path: String
        var external: Bool
    }

    static func relationships(_ root: XMLNode, base: String) -> [String: Relationship] {
        var result: [String: Relationship] = [:]
        for rel in root.children(named: "Relationship") {
            guard let id = rel.attr("Id"), let target = rel.attr("Target") else { continue }
            let external = rel.attr("TargetMode") == "External"
            result[id] = Relationship(type: rel.attr("Type") ?? "",
                                      path: external ? target : resolve(target, base: base),
                                      external: external)
        }
        return result
    }

    /// `ppt/slides/slide1.xml` → `ppt/slides/`
    static func directory(of path: String) -> String {
        guard let slash = path.lastIndex(of: "/") else { return "" }
        return String(path[...slash])
    }

    /// `ppt/slides/slide1.xml` → `ppt/slides/_rels/slide1.xml.rels`
    static func relsPath(for path: String) -> String {
        let dir = directory(of: path)
        return dir + "_rels/" + path.dropFirst(dir.count) + ".rels"
    }

    /// 関係ファイルの Target を zip の中の場所に直す（`../media/a.png`、`/ppt/media/a.png` など）。
    static func resolve(_ target: String, base: String) -> String {
        var parts: [Substring]
        if target.hasPrefix("/") {
            parts = []
        } else {
            parts = base.split(separator: "/")
        }
        for piece in target.split(separator: "/") {
            switch piece {
            case ".": continue
            case "..": if !parts.isEmpty { parts.removeLast() }
            default: parts.append(piece)
            }
        }
        return parts.joined(separator: "/")
    }

    // MARK: - 中身の取り出し

    private static func placeholderType(_ shape: XMLNode) -> (type: String?, exists: Bool) {
        guard let ph = shape.path(["nvSpPr", "nvPr", "ph"]) else { return (nil, false) }
        return (ph.attr("type"), true)
    }

    static func title(in slideRoot: XMLNode) -> String? {
        for shape in slideRoot.descendants(named: "sp") {
            let type = placeholderType(shape).type
            guard type == "title" || type == "ctrTitle", let body = shape.child("txBody") else { continue }
            let text = paragraphs(in: body).map(\.text).joined(separator: " ")
                .replacingOccurrences(of: "\n", with: " ")
                .trimmingCharacters(in: .whitespacesAndNewlines)
            if !text.isEmpty { return text }
        }
        return nil
    }

    static func notes(in notesRoot: XMLNode) -> [NoteParagraph] {
        let shapes = notesRoot.descendants(named: "sp")
        // ふつうは type="body" の枠。ない作りのファイルでは、スライドの絵・番号・日付・ヘッダー・フッター
        // 以外のプレースホルダーを本文として読む。
        let body = shapes.first { placeholderType($0).type == "body" }
            ?? shapes.first { shape in
                let ph = placeholderType(shape)
                guard ph.exists else { return false }
                return !["sldImg", "sldNum", "dt", "hdr", "ftr"].contains(ph.type ?? "")
            }
        guard let txBody = body?.child("txBody") else { return [] }
        return paragraphs(in: txBody)
    }

    /// 段落（`a:p`）ごとに、文字（`a:t`）と改行（`a:br`）をつなぐ。空の段落は捨てる。
    static func paragraphs(in txBody: XMLNode) -> [NoteParagraph] {
        var result: [NoteParagraph] = []
        for p in txBody.children(named: "p") {
            var text = ""
            var sawRun = false
            var allBold = true
            for child in p.children {
                switch child.localName {
                case "r", "fld":
                    let piece = child.child("t")?.text ?? ""
                    text += piece
                    if !piece.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty {
                        sawRun = true
                        let bold = child.child("rPr")?.attr("b")
                        if !(bold == "1" || bold == "true") { allBold = false }
                    }
                case "br":
                    text += "\n"
                default:
                    continue
                }
            }
            // パワポは段落内の改行を「_x000B_」と書くことがある。
            text = text.replacingOccurrences(of: "_x000B_", with: "\n")
                .replacingOccurrences(of: "\u{000B}", with: "\n")
                .trimmingCharacters(in: .whitespacesAndNewlines)
            if !text.isEmpty {
                result.append(NoteParagraph(text: text, isBold: sawRun && allBold))
            }
        }
        return result
    }

    private static let rasterExtensions: Set<String> =
        ["png", "jpg", "jpeg", "gif", "bmp", "tif", "tiff", "heic", "webp"]

    private func largestPicture(in slideRoot: XMLNode, rels: [String: Relationship]) -> String? {
        var best: (area: Double, path: String)?
        for pic in slideRoot.descendants(named: "pic") {
            guard let embed = pic.path(["blipFill", "blip"])?.prefixedAttr("embed"),
                  let rel = rels[embed], !rel.external,
                  PptxReader.rasterExtensions.contains((rel.path as NSString).pathExtension.lowercased()),
                  archive[rel.path] != nil else { continue }
            let ext = pic.path(["spPr", "xfrm", "ext"])
            let area = (Double(ext?.attr("cx") ?? "") ?? 0) * (Double(ext?.attr("cy") ?? "") ?? 0)
            if best == nil || area > best!.area { best = (area, rel.path) }
        }
        return best?.path
    }
}
