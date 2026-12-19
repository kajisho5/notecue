#!/usr/bin/env python3
"""同梱のサンプル資料と、テスト用の pptx を作る。中身はすべて架空。

使い方:  pip install python-pptx pillow && python3 iOS/tools/make_samples.py
"""
import io
import zipfile
from pathlib import Path

from PIL import Image, ImageDraw
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Emu, Inches, Pt

HERE = Path(__file__).resolve().parent.parent
RESOURCES = HERE / "NoteCue" / "Resources"
FIXTURES = HERE / "Core" / "Tests" / "NoteCueCoreTests" / "Fixtures"

BLACK = RGBColor(0x00, 0x00, 0x00)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
GRAY = RGBColor(0x5C, 0x5C, 0x61)


def picture(kind):
    """スライドに置く絵（単純な図形だけ）。"""
    img = Image.new("RGB", (960, 540), "#EBEBEE")
    d = ImageDraw.Draw(img)
    if kind == "lines":
        for i, w in enumerate((760, 700, 520)):
            d.rounded_rectangle((100, 130 + i * 110, 100 + w, 190 + i * 110), 30, fill="#000000")
    elif kind == "timer":
        d.rounded_rectangle((250, 190, 710, 350), 80, fill="#FF9500")
        d.polygon([(360, 230), (360, 310), (430, 270)], fill="#000000")
        d.rounded_rectangle((470, 250, 640, 290), 20, fill="#000000")
    else:
        d.rounded_rectangle((330, 120, 630, 420), 40, fill="#000000")
        d.rectangle((455, 200, 505, 340), fill="#FFFFFF")
        d.rectangle((410, 245, 550, 295), fill="#FFFFFF")
    out = io.BytesIO()
    img.save(out, "PNG")
    out.seek(0)
    return out


def add_slide(prs, title, subtitle=None, notes=None, hidden=False, pic=None, dark=False):
    slide = prs.slides.add_slide(prs.slide_layouts[5])  # タイトルのみ
    bg = slide.background.fill
    bg.solid()
    bg.fore_color.rgb = BLACK if dark else WHITE
    t = slide.shapes.title
    t.text = title
    run = t.text_frame.paragraphs[0].runs[0]
    run.font.size = Pt(44)
    run.font.bold = True
    run.font.color.rgb = WHITE if dark else BLACK
    if subtitle:
        box = slide.shapes.add_textbox(Inches(0.9), Inches(5.6), Inches(11.5), Inches(1.0))
        box.text_frame.text = subtitle
        r = box.text_frame.paragraphs[0].runs[0]
        r.font.size = Pt(24)
        r.font.color.rgb = WHITE if dark else GRAY
    if pic:
        slide.shapes.add_picture(picture(pic), Inches(3.67), Inches(1.9), width=Inches(6.0))
    if notes:
        frame = slide.notes_slide.notes_text_frame
        frame.clear()
        first = True
        for text, bold in notes:
            p = frame.paragraphs[0] if first else frame.add_paragraph()
            first = False
            r = p.add_run()
            r.text = text  # "\v" は段落の中の改行になる
            r.font.bold = bold
    if hidden:
        slide._element.set("show", "0")
    return slide


def new_presentation():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    return prs


SAMPLE = {
    "ja": [
        dict(title="NoteCue へようこそ", subtitle="サンプルの資料", dark=True, notes=[
            ("これはサンプルの資料です。", False),
            ("パワポの「ノート」の欄に書いた文が、このように大きく出ます。", False),
            ("「次へ」を押すか、画面を左へ払うと、次のスライドに進みます。", False)]),
        dict(title="話すことを、大きく", pic="lines", notes=[
            ("演台に置いて、話しながら目を落とすだけで読めます。", False),
            ("大事なところは、太字のまま出ます。", True),
            ("上の「文字と時間」で、文字の大きさと行の間隔を変えられます。", False)]),
        dict(title="時間を見ながら話す", pic="timer", notes=[
            ("「文字と時間」で持ち時間を入れると、残りの時間が出ます。", False),
            ("残り2分を切るとオレンジに、過ぎると赤に変わります。", False),
            ("時間は「開始」を押すと動きます。\v押し忘れても、最初に「次へ」を押したときに動きます。", False)]),
        dict(title="非表示のスライド", hidden=True, notes=[
            ("このスライドは、パワポで「非表示」にしてあります。", False),
            ("「次へ」では飛ばします。一覧から選べば表示できます。", False)]),
        dict(title="ノートのないスライド", subtitle="ノートを書いていないスライドは、題名だけが出ます"),
        dict(title="自分のパワポを入れる", pic="plus", notes=[
            ("× で閉じて、「パワポを選ぶ」から自分の資料を選んでください。", False),
            ("資料はこの端末の中だけに保存されます。どこにも送りません。", True)]),
    ],
    "en": [
        dict(title="Welcome to NoteCue", subtitle="Sample slides", dark=True, notes=[
            ("These are sample slides.", False),
            ("Whatever you write in PowerPoint's Notes pane shows up here in large text.", False),
            ("Tap Next, or swipe left, to go to the next slide.", False)]),
        dict(title="Your words, in large text", pic="lines", notes=[
            ("Leave it on the lectern and glance down while you talk.", False),
            ("Bold paragraphs stay bold.", True),
            ("Use Text & Time at the top to change the text size and line spacing.", False)]),
        dict(title="Keep an eye on the time", pic="timer", notes=[
            ("Set a talk time in Text & Time to see how much time is left.", False),
            ("It turns orange under two minutes, and red when you run over.", False),
            ("The timer starts when you tap Start.\vIf you forget, it starts the first time you tap Next.", False)]),
        dict(title="A hidden slide", hidden=True, notes=[
            ("This slide is marked as hidden in PowerPoint.", False),
            ("Next skips it. You can still open it from the list.", False)]),
        dict(title="A slide without notes", subtitle="Slides with no notes show just the title"),
        dict(title="Bring your own slides", pic="plus", notes=[
            ("Tap × to close, then tap Choose PowerPoint File to pick your own slides.", False),
            ("Your slides stay on this device. Nothing is sent anywhere.", True)]),
    ],
}


def make_sample(lang):
    prs = new_presentation()
    for spec in SAMPLE[lang]:
        add_slide(prs, **spec)
    RESOURCES.mkdir(parents=True, exist_ok=True)
    prs.save(RESOURCES / f"Sample-{lang}.pptx")


def make_fixtures():
    FIXTURES.mkdir(parents=True, exist_ok=True)

    # ふつうの資料（架空の「みどり町 朝市」の案内）
    prs = new_presentation()
    add_slide(prs, "みどり町 朝市のご案内", notes=[
        ("みなさん、おはようございます。", False),
        ("今日は朝市の新しい決まりを\v3つお話しします。", False)])
    add_slide(prs, "出店の受け付け", pic="lines", notes=[
        ("受け付けは朝6時から。", True),
        ("場所はくじで決めます。", False)])
    add_slide(prs, "去年の写真", hidden=True, notes=[("去年の様子です。", False)])
    add_slide(prs, "質問の時間")
    prs.save(FIXTURES / "basic.pptx")

    # 4:3、全部が非表示、ノートなし
    prs = Presentation()
    add_slide(prs, "ひとつめ", hidden=True)
    add_slide(prs, "ふたつめ", hidden=True)
    prs.save(FIXTURES / "all-hidden-4x3.pptx")

    # スライドが1枚もない
    Presentation().save(FIXTURES / "no-slides.pptx")

    # zip だが pptx ではない
    with zipfile.ZipFile(FIXTURES / "not-presentation.pptx", "w") as z:
        z.writestr("hello.txt", "これはパワポではありません")

    # zip でも OLE でもない
    (FIXTURES / "plain-text.pptx").write_bytes("ただの文字のファイル".encode("utf-8"))

    # OLE の入れ物（先頭の印と、目次に出る名前だけをまねた作り物）
    ole = bytes([0xD0, 0xCF, 0x11, 0xE0, 0xA1, 0xB1, 0x1A, 0xE1]) + bytes(504)
    (FIXTURES / "password.pptx").write_bytes(
        ole + "EncryptionInfo".encode("utf-16-le") + bytes(64) + "EncryptedPackage".encode("utf-16-le") + bytes(64))
    (FIXTURES / "old-format.ppt").write_bytes(
        ole + "PowerPoint Document".encode("utf-16-le") + bytes(64))


# 画面写真用の架空の資料（起動引数 -demo のときだけ使う）。番号は1始まり。
DEMO = {
    "ja": [
        ("表紙", [("みなさん、こんにちは。\v本日はお集まりいただき\vありがとうございます。", False), ("話す前にマイクを確認。", False)]),
        ("今日お話しすること", [("今日は3つのことをお話しします。", False), ("新しい文字盤、価格、予約の方法。", False)]),
        ("これまでの歩み", [("最初の時計を出してから5年。", False), ("使ってくださった方の声で、ここまで来ました。", False)]),
        ("新しい文字盤", [("文字盤を一から作り直しました。", False), ("暗い場所でも数字がはっきり読めます。", True)]),
        ("3つの特長", [("軽い。読みやすい。長持ち。", True), ("1つずつ、ゆっくり話す。", False)]),
        ("使ってみた声", [("試してくださった方の感想を紹介。", False)]),
        ("価格と発売日", [("ここで価格を発表。\v少し間をとってから。", False), ("税込み 4,800円。\v発売は 4月12日。", True),
                    ("会場の反応を見てから\v予約の話へ進む。", False), ("先行予約は18時から。\v必ず言うこと。", False)]),
        ("予約の受け付け", [("ご予約は本日18時から。特設ページで受け付けます。", False), ("お一人さま2つまで。", False)]),
        ("よくある質問", []),
        ("お店の一覧", [("お近くのお店でも手に取れます。", False), ("一覧はお手元の紙にもあります。", False)]),
        ("保証について", [("保証は2年。", True), ("電池の交換は何度でも無料です。", False)]),
        ("色は全部で5色", [("白、黒、紺、若草、あかね。", False), ("いちばん人気は紺の見込み。", False)]),
        ("付属品", []),
        ("お手入れ", [("やわらかい布で、からぶきを。", False)]),
        ("修理の受け付け", [("修理はお店でも、郵送でも受け付けます。", False)]),
        ("箱と説明書", [("箱は紙だけで作りました。", False)]),
        ("作っている工場", [("組み立ては、これまでと同じ工場です。", False)]),
        ("これからの予定", [("夏に、バンドの色を増やします。", False)]),
        ("お知らせの受け取り方", [("お知らせは、お店の掲示とメールで届けます。", False)]),
        ("ご協力いただいた方々", [("お名前を読み上げて、お礼を言う。", False)]),
        ("もう一度、3つの特長", [("軽い。読みやすい。長持ち。", True)]),
        ("まとめ", [("今日のまとめ。\v3つの特長をもう一度。", False), ("価格は 4,800円。\v発売は 4月12日。", True)]),
        ("質問の時間", [("ここからは質問の時間です。", False), ("時間がなければ\v「あとで個別にどうぞ」\vと案内する。", False)]),
        ("おわりに", [("本日はありがとうございました。", False), ("出口でパンフレットをお渡しします。", False)]),
    ],
    "en": [
        ("Cover", [("Hello, everyone.\vThank you all for coming today.", False), ("Check the mic before you start.", False)]),
        ("Today's Topics", [("Today I'll cover three things.", False), ("The new dial, the price, and how to pre-order.", False)]),
        ("Our Story So Far", [("Five years since our first watch.", False), ("Your feedback brought us here.", False)]),
        ("The New Dial", [("We redesigned the dial from scratch.", False), ("The numbers stay clear even in the dark.", True)]),
        ("Three Highlights", [("Light. Easy to read. Long-lasting.", True), ("Take them one at a time, slowly.", False)]),
        ("What Testers Said", [("Share a few comments from early testers.", False)]),
        ("Price and Release Date", [("Announce the price here.\vPause for a moment first.", False), ("$48, tax included.\vOn sale April 12.", True),
                                     ("Watch the room,\vthen move on to pre-orders.", False), ("Pre-orders open at 6 p.m.\vDon't forget to say it.", False)]),
        ("Pre-orders", [("Pre-orders open today at 6 p.m. on the special page.", False), ("Up to two per person.", False)]),
        ("Common Questions", []),
        ("Where to Buy", [("You can also try it at a shop near you.", False), ("The list is on your handout too.", False)]),
        ("Warranty", [("Two-year warranty.", True), ("Battery replacement is always free.", False)]),
        ("Five Colors", [("White, black, navy, spring green, and madder red.", False), ("We expect navy to be the favorite.", False)]),
        ("In the Box", []),
        ("Care", [("Wipe with a soft, dry cloth.", False)]),
        ("Repairs", [("Repairs are accepted in shops and by mail.", False)]),
        ("Box and Manual", [("The box is made only of paper.", False)]),
        ("Our Factory", [("Assembled in the same factory as before.", False)]),
        ("What's Next", [("More band colors arrive this summer.", False)]),
        ("Getting Updates", [("Updates go out by shop notice and email.", False)]),
        ("With Thanks", [("Read out the names and say thank you.", False)]),
        ("Three Highlights Again", [("Light. Easy to read. Long-lasting.", True)]),
        ("Summary", [("Sum up the day.\vThe three highlights once more.", False), ("$48, tax included.\vOn sale April 12.", True)]),
        ("Questions", [("Now it's time for questions.", False), ("If time runs short, say\v\"Please find me afterwards.\"", False)]),
        ("Closing", [("Thank you all for coming today.", False), ("Brochures are available at the exit.", False)]),
    ],
}


def make_demo(lang):
    prs = new_presentation()
    pics = {1: None, 4: "lines", 7: "timer", 10: "plus", 12: "lines"}
    for number, (title, notes) in enumerate(DEMO[lang], start=1):
        add_slide(prs, title, notes=notes, hidden=(number == 6), pic=pics.get(number), dark=(number == 1))
    out = RESOURCES / "Demo"
    out.mkdir(parents=True, exist_ok=True)
    prs.save(out / f"Demo-{lang}.pptx")


if __name__ == "__main__":
    make_sample("ja")
    make_sample("en")
    make_fixtures()
    make_demo("ja")
    make_demo("en")
    print("ok")
