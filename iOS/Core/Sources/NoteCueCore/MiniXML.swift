import Foundation
#if canImport(FoundationXML)
import FoundationXML
#endif

/// pptx の XML を読むための小さな木。名前は接頭辞つき（例 `p:sp`）で持ち、
/// 比べるときは接頭辞を外した名前（`sp`）を使う。
final class XMLNode {
    let name: String
    let attributes: [String: String]
    var children: [XMLNode] = []
    var text: String = ""

    init(name: String, attributes: [String: String]) {
        self.name = name
        self.attributes = attributes
    }

    var localName: String { XMLNode.local(name) }

    static func local(_ qualified: String) -> String {
        if let i = qualified.lastIndex(of: ":") {
            return String(qualified[qualified.index(after: i)...])
        }
        return qualified
    }

    /// 接頭辞のない属性（例 `type`）。
    func attr(_ key: String) -> String? { attributes[key] }

    /// 接頭辞つきの属性（例 `r:id`、`r:embed`）。接頭辞の名前は問わない。
    func prefixedAttr(_ localKey: String) -> String? {
        for (key, value) in attributes where key.contains(":") && XMLNode.local(key) == localKey {
            return value
        }
        return nil
    }

    func children(named local: String) -> [XMLNode] {
        children.filter { $0.localName == local }
    }

    func child(_ local: String) -> XMLNode? {
        children.first { $0.localName == local }
    }

    /// 道順どおりに子をたどる（例 `["nvSpPr", "nvPr", "ph"]`）。
    func path(_ locals: [String]) -> XMLNode? {
        var node: XMLNode? = self
        for local in locals { node = node?.child(local) }
        return node
    }

    /// 自分より下にある、その名前の要素すべて（文書の順）。
    func descendants(named local: String) -> [XMLNode] {
        var found: [XMLNode] = []
        var stack: [XMLNode] = children.reversed()
        while let node = stack.popLast() {
            if node.localName == local { found.append(node) }
            stack.append(contentsOf: node.children.reversed())
        }
        return found
    }
}

private final class TreeBuilder: NSObject, XMLParserDelegate {
    var root: XMLNode?
    private var stack: [XMLNode] = []

    func parser(_ parser: XMLParser, didStartElement elementName: String, namespaceURI: String?,
                qualifiedName qName: String?, attributes attributeDict: [String: String] = [:]) {
        let node = XMLNode(name: elementName, attributes: attributeDict)
        if let parent = stack.last { parent.children.append(node) } else { root = node }
        stack.append(node)
    }

    func parser(_ parser: XMLParser, foundCharacters string: String) {
        stack.last?.text += string
    }

    func parser(_ parser: XMLParser, didEndElement elementName: String, namespaceURI: String?,
                qualifiedName qName: String?) {
        _ = stack.popLast()
    }
}

enum MiniXML {
    /// 読めなければ nil。外部の実体は読みに行かない。
    static func parse(_ data: Data) -> XMLNode? {
        let parser = XMLParser(data: data)
        parser.shouldProcessNamespaces = false
        parser.shouldResolveExternalEntities = false
        let builder = TreeBuilder()
        parser.delegate = builder
        guard parser.parse() else { return nil }
        return builder.root
    }
}
