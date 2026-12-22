import UIKit
import WebKit
import XCTest

/// 試作：iOS 標準の表示機能（WKWebView）で pptx を描かせて、スライドごとの絵を取れるかを確かめる。
/// 結果の画像と、ページの作り（要素の数）を結果のファイルに残す。アプリ本体には入らない。
@MainActor
final class ThumbnailProbeTests: XCTestCase, WKNavigationDelegate {
    private var finished: XCTestExpectation?
    private var failure: String?

    func testRenderPptxInWebView() async throws {
        let url = try XCTUnwrap(Bundle(for: ThumbnailProbeTests.self).url(forResource: "Probe", withExtension: "pptx"))
        let webView = WKWebView(frame: CGRect(x: 0, y: 0, width: 960, height: 540))
        webView.navigationDelegate = self
        finished = expectation(description: "loaded")
        webView.loadFileURL(url, allowingReadAccessTo: url.deletingLastPathComponent())
        await fulfillment(of: [finished!], timeout: 40)

        var report = "failure: \(failure ?? "none")\n"
        let script = """
        JSON.stringify({
          height: document.body ? document.body.scrollHeight : -1,
          width: document.body ? document.body.scrollWidth : -1,
          divs: document.querySelectorAll('div').length,
          slides: document.querySelectorAll('.slide').length,
          images: document.querySelectorAll('img').length,
          classes: Array.from(new Set(Array.from(document.querySelectorAll('[class]')).map(e => e.className))).slice(0, 30),
          text: document.body ? document.body.innerText.slice(0, 300) : ''
        })
        """
        if let result = try? await webView.evaluateJavaScript(script) as? String {
            report += result
        }
        let text = XCTAttachment(string: report)
        text.name = "probe-report"
        text.lifetime = .keepAlways
        add(text)
        print("PROBE-REPORT \(report)")

        let configuration = WKSnapshotConfiguration()
        configuration.rect = CGRect(x: 0, y: 0, width: 960, height: 540)
        if let image = try? await webView.takeSnapshot(configuration: configuration) {
            let attachment = XCTAttachment(image: image)
            attachment.name = "probe-webview"
            attachment.lifetime = .keepAlways
            add(attachment)
        }
    }

    func webView(_ webView: WKWebView, didFinish navigation: WKNavigation!) {
        finished?.fulfill()
    }

    func webView(_ webView: WKWebView, didFail navigation: WKNavigation!, withError error: Error) {
        failure = error.localizedDescription
        finished?.fulfill()
    }

    func webView(_ webView: WKWebView, didFailProvisionalNavigation navigation: WKNavigation!, withError error: Error) {
        failure = error.localizedDescription
        finished?.fulfill()
    }
}
