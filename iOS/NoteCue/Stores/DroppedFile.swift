import CoreTransferable
import Foundation
import UniformTypeIdentifiers

/// ドラッグ＆ドロップで届いたファイル。
/// ファイルアプリは「場所」ではなくパワポの中身を渡してくることがあるので、両方を受ける。
struct DroppedFile: Transferable {
    let url: URL
    /// こちらで作った写しなら true（使い終わったら消す）。
    let isCopy: Bool

    static let pptx = UTType("org.openxmlformats.presentationml.presentation") ?? UTType(importedAs: "org.openxmlformats.presentationml.presentation")
    static let ppt = UTType("com.microsoft.powerpoint.ppt") ?? UTType(importedAs: "com.microsoft.powerpoint.ppt")

    static var transferRepresentation: some TransferRepresentation {
        FileRepresentation(importedContentType: pptx) { try copy($0) }
        FileRepresentation(importedContentType: ppt) { try copy($0) }
        ProxyRepresentation(importing: { (url: URL) in DroppedFile(url: url, isCopy: false) })
    }

    /// 受け取ったファイルはこの処理の間しか読めないので、名前を保ったまま写しを取る。
    private static func copy(_ received: ReceivedTransferredFile) throws -> DroppedFile {
        let folder = URL.temporaryDirectory
            .appendingPathComponent("Dropped", isDirectory: true)
            .appendingPathComponent(UUID().uuidString, isDirectory: true)
        try FileManager.default.createDirectory(at: folder, withIntermediateDirectories: true)
        let copy = folder.appendingPathComponent(received.file.lastPathComponent)
        try FileManager.default.copyItem(at: received.file, to: copy)
        return DroppedFile(url: copy, isCopy: true)
    }

    func removeCopy() {
        if isCopy { try? FileManager.default.removeItem(at: url.deletingLastPathComponent()) }
    }
}
