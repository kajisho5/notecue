import Foundation
import Testing
@testable import NoteCueCore

private func fixture(_ name: String) -> URL {
    Bundle.module.resourceURL!.appendingPathComponent("Fixtures").appendingPathComponent(name)
}

@Suite struct PptxReaderTests {
    @Test func readsOrderTitlesAndNotes() throws {
        let reader = try PptxReader(url: fixture("basic.pptx"))
        #expect(reader.slideCount == 4)
        #expect(abs(reader.slideAspect - 16.0 / 9.0) < 0.01)

        let first = try reader.readSlide(at: 0)
        #expect(first.slide.id == 0)
        #expect(first.slide.title == "みどり町 朝市のご案内")
        #expect(first.slide.isHidden == false)
        #expect(first.slide.notes == [
            NoteParagraph(text: "みなさん、おはようございます。", isBold: false),
            NoteParagraph(text: "今日は朝市の新しい決まりを\n3つお話しします。", isBold: false),
        ])
        #expect(first.picturePath == nil)
    }

    @Test func keepsBoldPerParagraphAndFindsPicture() throws {
        let reader = try PptxReader(url: fixture("basic.pptx"))
        let second = try reader.readSlide(at: 1)
        #expect(second.slide.title == "出店の受け付け")
        #expect(second.slide.notes.map(\.isBold) == [true, false])
        let path = try #require(second.picturePath)
        #expect(path.hasPrefix("ppt/media/"))
        let data = try #require(reader.data(at: path))
        #expect(data.starts(with: [0x89, 0x50, 0x4E, 0x47]))  // PNG
    }

    @Test func readsHiddenAndEmptyNotes() throws {
        let reader = try PptxReader(url: fixture("basic.pptx"))
        let third = try reader.readSlide(at: 2)
        #expect(third.slide.isHidden)
        #expect(third.slide.notes.map(\.text) == ["去年の様子です。"])
        let fourth = try reader.readSlide(at: 3)
        #expect(fourth.slide.title == "質問の時間")
        #expect(fourth.slide.notes.isEmpty)
        #expect(fourth.slide.hasNotes == false)
    }

    @Test func readsFourByThree() throws {
        let reader = try PptxReader(url: fixture("all-hidden-4x3.pptx"))
        #expect(reader.slideCount == 2)
        #expect(abs(reader.slideAspect - 4.0 / 3.0) < 0.01)
        #expect(try reader.readSlide(at: 0).slide.isHidden)
    }

    @Test func readsBundledSample() throws {
        let reader = try PptxReader(url: fixture("Sample-ja.pptx"))
        #expect(reader.slideCount == 6)
        let slides = try (0 ..< 6).map { try reader.readSlide(at: $0).slide }
        #expect(slides[0].title == "NoteCue へようこそ")
        #expect(slides[3].isHidden)
        #expect(slides[4].notes.isEmpty)
        #expect(slides[2].notes.last?.text.contains("\n") == true)
        #expect(slides.filter(\.hasNotes).count == 5)
    }

    @Test(arguments: [
        ("password.pptx", ImportError.passwordProtected),
        ("old-format.ppt", ImportError.oldFormat),
        ("plain-text.pptx", ImportError.notPptx),
        ("not-presentation.pptx", ImportError.notPptx),
        ("no-slides.pptx", ImportError.noSlides),
        ("does-not-exist.pptx", ImportError.notPptx),
    ])
    func reportsWhyAFileCannotBeOpened(name: String, expected: ImportError) {
        #expect(throws: expected) { _ = try PptxReader(url: fixture(name)) }
    }

    @Test func resolvesRelationshipTargets() {
        #expect(PptxReader.resolve("slides/slide1.xml", base: "ppt/") == "ppt/slides/slide1.xml")
        #expect(PptxReader.resolve("../media/image1.png", base: "ppt/slides/") == "ppt/media/image1.png")
        #expect(PptxReader.resolve("/ppt/notesSlides/notesSlide2.xml", base: "ppt/slides/") == "ppt/notesSlides/notesSlide2.xml")
        #expect(PptxReader.relsPath(for: "ppt/slides/slide3.xml") == "ppt/slides/_rels/slide3.xml.rels")
    }

    @Test func parsesRunsBreaksAndFields() throws {
        let xml = """
        <p:txBody xmlns:p="p" xmlns:a="a"><a:bodyPr/>
          <a:p><a:r><a:rPr b="1"/><a:t>太字の</a:t></a:r><a:r><a:rPr b="1"/><a:t>段落</a:t></a:r></a:p>
          <a:p><a:r><a:rPr b="1"/><a:t>一部だけ</a:t></a:r><a:r><a:t>太字</a:t></a:r></a:p>
          <a:p><a:endParaRPr/></a:p>
          <a:p><a:r><a:t>1行目</a:t></a:r><a:br/><a:r><a:t>2行目 </a:t></a:r><a:fld type="slidenum"><a:t>7</a:t></a:fld></a:p>
          <a:p><a:r><a:t>   </a:t></a:r></a:p>
        </p:txBody>
        """
        let root = try #require(MiniXML.parse(Data(xml.utf8)))
        #expect(PptxReader.paragraphs(in: root) == [
            NoteParagraph(text: "太字の段落", isBold: true),
            NoteParagraph(text: "一部だけ太字", isBold: false),
            NoteParagraph(text: "1行目\n2行目 7", isBold: false),
        ])
    }
}
