#!/usr/bin/env python3
"""NoteCue の紹介・サポート・プライバシーポリシーのページを作る（seventh-well.com/notecue/ 用）。

使い方: python3 site/build.py   → site/public/notecue/ に書き出す（書き出した結果もコミットする）。
外部のファイル（書体・画像・スクリプト）は読み込まない。
"""
from pathlib import Path
import html, json, shutil
from PIL import Image

OUT = Path(__file__).parent / "public" / "notecue"
BASE = "/notecue"
ROOT = Path(__file__).parent.parent
SITE = "https://seventh-well.com"
APP_ID = "6848601480"
STORE = {"ja": f"https://apps.apple.com/jp/app/id{APP_ID}", "en": f"https://apps.apple.com/app/id{APP_ID}"}
CONTACT = "info@seventh-well.com"
UPDATED = {"ja": "2026年12月22日", "en": "December 22, 2026"}

CSS = """
:root{color-scheme:light dark;--bg:#fff;--fg:#111;--sub:#5c5c62;--line:#d9d9de;--face:#ededf0}
@media (prefers-color-scheme:dark){:root{--bg:#000;--fg:#f5f5f7;--sub:#a1a1a8;--line:#333338;--face:#1c1c1f}}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--fg);font:17px/1.8 -apple-system,BlinkMacSystemFont,"Hiragino Sans","Noto Sans JP","Segoe UI",sans-serif}
main,header,footer{max-width:680px;margin:0 auto;padding:0 22px}
header{display:flex;justify-content:space-between;align-items:center;padding-top:22px;padding-bottom:22px;border-bottom:1px solid var(--line)}
header a.brand{font-weight:800;font-size:19px;letter-spacing:.01em;color:inherit;text-decoration:none}
header a.lang{font-size:15px;color:var(--fg);padding:8px 14px;border-radius:999px;background:var(--face);text-decoration:none}
h1{font-size:34px;line-height:1.3;margin:44px 0 10px;letter-spacing:-.01em}
h2{font-size:21px;line-height:1.4;margin:40px 0 8px}
p,li{margin:0 0 12px}
ul{padding-left:1.2em;margin:0 0 12px}
.lead{font-size:19px;color:var(--sub);margin-bottom:26px}
.sub{color:var(--sub);font-size:15px}
a{color:inherit;text-underline-offset:3px}
a:focus-visible{outline:3px solid var(--fg);outline-offset:3px;border-radius:6px}
nav.links{display:flex;flex-wrap:wrap;gap:10px;margin:26px 0 8px}
nav.links a{display:inline-block;padding:11px 20px;border-radius:999px;background:var(--face);text-decoration:none;font-weight:600;font-size:16px}
a.store{display:inline-block;padding:14px 26px;border-radius:999px;background:var(--fg);color:var(--bg);text-decoration:none;font-weight:700;font-size:17px}
.shots{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin:30px 0 8px}
.shots img{display:block;width:100%;height:auto;border-radius:14px;border:1px solid var(--line)}
ol{padding-left:1.4em;margin:0 0 12px}
footer{margin-top:64px;padding-top:20px;padding-bottom:44px;border-top:1px solid var(--line);color:var(--sub);font-size:14px}
footer a{margin-right:16px}
"""

T = {
    "ja": {
        "home": "NoteCue", "support": "サポート", "privacy": "プライバシーポリシー", "other": "English",
        "tagline": "パワポのノートを大きく読むカンペ",
        "desc": "NoteCue は、パワポ（.pptx）の発表者ノートを iPhone・iPad で大きく読むためのカンペアプリです。",
    },
    "en": {
        "home": "NoteCue", "support": "Support", "privacy": "Privacy Policy", "other": "日本語",
        "tagline": "Speaker notes in large text",
        "desc": "NoteCue shows the speaker notes from your PowerPoint (.pptx) slides in large text on iPhone and iPad.",
    },
}


def url(lang, page=""):
    prefix = BASE + ("/en" if lang == "en" else "")
    return f"{prefix}/{page}/" if page else f"{prefix}/"


def structured(lang):
    """検索エンジンに、アプリの名前・対応する端末・価格を伝える（schema.org）。評価はまだ無いので書かない。"""
    data = {"@context": "https://schema.org", "@type": "SoftwareApplication", "name": "NoteCue",
            "description": T[lang]["desc"], "applicationCategory": "BusinessApplication",
            "operatingSystem": "iOS 26, iPadOS 26", "url": SITE + url(lang), "downloadUrl": STORE[lang],
            "image": f"{SITE}{BASE}/img/og-{lang}.png", "inLanguage": ["ja", "en"],
            "author": {"@type": "Organization", "name": "SEVENTHWELL", "url": SITE + "/"},
            "offers": {"@type": "Offer", "price": "500", "priceCurrency": "JPY"}}
    return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False) + "</script>\n"


def shots(lang):
    alts = {"ja": ["発表者ノートを大きな文字で表示した画面", "取り込んだパワポの一覧", "残り時間がオレンジ色で出ている画面"],
            "en": ["Speaker notes shown in large text", "The list of imported PowerPoint files", "The time left, shown in orange"]}[lang]
    return '<div class="shots">' + "".join(
        f'<img src="{BASE}/img/{lang}-{i}.webp" width="600" height="1304" alt="{a}">' for i, a in enumerate(alts, 1)) + "</div>"


def images():
    out = OUT / "img"
    out.mkdir()
    for lang, loc in (("ja", "ja"), ("en", "en-US")):
        folder = ROOT / "docs/appstore/screenshots" / loc / "iphone"
        for i, name in enumerate(("01-notes", "02-pick", "03-time"), 1):
            im = Image.open(folder / f"{name}.png").convert("RGB")
            im.resize((600, round(im.height * 600 / im.width)), Image.LANCZOS).save(out / f"{lang}-{i}.webp", quality=82)
        head = Image.open(ROOT / "docs/appstore/creative" / loc / "header.png").convert("RGB")
        w = round(head.height * 1200 / 630)
        x = (head.width - w) // 2
        head.crop((x, 0, x + w, head.height)).resize((1200, 630), Image.LANCZOS).save(out / f"og-{lang}.png", optimize=True)


def sitemap():
    rows = "".join(f"  <url><loc>{SITE}{url(lang, name)}</loc></url>\n" for lang, name in PAGES)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + rows + "</urlset>\n")


def page(lang, name, title, body):
    t = T[lang]
    other = "ja" if lang == "en" else "en"
    full = title if name == "" else f"{title} | NoteCue"
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(full)}</title>
<meta name="description" content="{html.escape(t['desc'])}">
<link rel="canonical" href="{SITE}{url(lang, name)}">
<link rel="alternate" hreflang="ja" href="{SITE}{url('ja', name)}">
<link rel="alternate" hreflang="en" href="{SITE}{url('en', name)}">
<link rel="alternate" hreflang="x-default" href="{SITE}{url('en', name)}">
<meta name="apple-itunes-app" content="app-id={APP_ID}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="NoteCue">
<meta property="og:title" content="{html.escape(full)}">
<meta property="og:description" content="{html.escape(t['desc'])}">
<meta property="og:url" content="{SITE}{url(lang, name)}">
<meta property="og:image" content="{SITE}{BASE}/img/og-{lang}.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
{structured(lang) if name == "" else ""}<link rel="stylesheet" href="{BASE}/style.css">
</head>
<body>
<header>
<a class="brand" href="{url(lang)}">NoteCue</a>
<a class="lang" href="{url(other, name)}" lang="{other}">{T[lang]['other']}</a>
</header>
<main>
{body}
</main>
<footer>
<p><a href="{url(lang)}">{t['home']}</a><a href="{url(lang, 'support')}">{t['support']}</a><a href="{url(lang, 'privacy')}">{t['privacy']}</a></p>
<p>© 2026 SEVENTHWELL</p>
</footer>
</body>
</html>
"""


MAIL = f'<a href="mailto:{CONTACT}">{CONTACT}</a>'

PAGES = {
    ("ja", ""): ("NoteCue：パワポの発表者ノートを iPhone で見るカンペアプリ", f"""
<h1>パワポのノートを、<br>大きな文字で。</h1>
<p class="lead">NoteCue は、パワポ（.pptx）の発表者ノートを iPhone・iPad で大きく読むためのカンペアプリです。演台に置いて、話しながら目を落とすだけ。</p>
<p><a class="store" href="{STORE['ja']}">App Store で見る</a></p>
{shots("ja")}
<h2>できること</h2>
<ul>
<li>パワポのファイルを選ぶだけで、スライドごとのノートを取り出します</li>
<li>「次へ」「前へ」の大きなボタンか、左右のスワイプでめくれます</li>
<li>持ち時間を入れると、残り時間を色と文字で知らせます</li>
<li>資料は端末の中だけに保存します。どこにも送りません</li>
</ul>
<h2>パワポの発表者ノートを iPhone で見るには</h2>
<ol>
<li>PowerPoint の「ノート」欄に、話す内容を書いて .pptx で保存します</li>
<li>ファイルを iPhone の「ファイル」アプリか iCloud Drive に入れます</li>
<li>NoteCue で「パワポを選ぶ」を押して、そのファイルを選びます</li>
<li>1枚目のノートが大きな文字で出ます。「次へ」でめくります</li>
</ol>
<p>パソコンとつなぐ必要はありません。パソコンのスライドは動きません。カンペは手元でめくります。</p>
<nav class="links"><a href="{BASE}/support/">サポート</a><a href="{BASE}/privacy/">プライバシーポリシー</a></nav>
<p class="sub">iPhone・iPad・iPhone Duo 用（iOS 26 以降）。App Store で買い切り。</p>
"""),
    ("en", ""): ("NoteCue: Read PowerPoint speaker notes on iPhone and iPad", f"""
<h1>Your speaker notes,<br>in large text.</h1>
<p class="lead">NoteCue shows the speaker notes from your PowerPoint (.pptx) slides in large text on iPhone and iPad. Leave it on the lectern and glance down as you talk.</p>
<p><a class="store" href="{STORE['en']}">View on the App Store</a></p>
{shots("en")}
<h2>What it does</h2>
<ul>
<li>Choose a PowerPoint file and NoteCue pulls out the notes for each slide</li>
<li>Turn pages with big Next and Back buttons or a swipe</li>
<li>Set a talk time and see how much is left, in color and in words</li>
<li>Your slides stay on your device. Nothing is sent anywhere</li>
</ul>
<h2>How to read PowerPoint speaker notes on iPhone</h2>
<ol>
<li>Write what you will say in the Notes area in PowerPoint and save the file as .pptx</li>
<li>Put the file in the Files app or iCloud Drive on your iPhone</li>
<li>In NoteCue, choose the file</li>
<li>The notes for the first slide appear in large text. Tap Next to turn the page</li>
</ol>
<p>There is nothing to connect to your computer. NoteCue does not move the slides there, so you turn your notes by hand.</p>
<nav class="links"><a href="{BASE}/en/support/">Support</a><a href="{BASE}/en/privacy/">Privacy Policy</a></nav>
<p class="sub">For iPhone, iPad and iPhone Duo (iOS 26 or later). A one-time purchase on the App Store.</p>
"""),
    ("ja", "support"): ("サポート", f"""
<h1>サポート</h1>
<p class="lead">困ったときは、まず下の「よくある質問」をご覧ください。</p>
<h2>よくある質問</h2>
<h2 style="font-size:18px;margin-top:26px">ファイルが開けません</h2>
<p>読み込めるのは PowerPoint の .pptx ファイルです。古い形式（.ppt）は、PowerPoint で開いて「名前を付けて保存」で .pptx にしてください。パスワード付きのファイルは、パスワードを外してから選んでください。Keynote のファイルは読めません。</p>
<h2 style="font-size:18px;margin-top:26px">ノートが出てきません</h2>
<p>NoteCue が表示するのは、PowerPoint の「ノート」欄に書いた文章です。スライドの上に置いた文字は表示しません。ノートのないスライドでは、題名だけを表示します。</p>
<h2 style="font-size:18px;margin-top:26px">小さな絵がスライドと違います</h2>
<p>番号の横の小さな絵は、スライドの中でいちばん大きい画像を使った目印です。スライドの見た目そのものではありません。画像のないスライドでは、番号を表示します。</p>
<h2 style="font-size:18px;margin-top:26px">パソコンのスライドも一緒に動きますか</h2>
<p>動きません。NoteCue は手元のカンペだけをめくります。</p>
<h2 style="font-size:18px;margin-top:26px">資料はどこに保存されますか</h2>
<p>お使いの端末の中だけです。一覧から削除すると、端末の中の保存分も消えます。元のパワポのファイルは書き換えません。</p>
<h2>お問い合わせ</h2>
<p>{MAIL}</p>
<p class="sub">お使いの端末（iPhone・iPad など）と iOS のバージョン、起きたことを書いていただけると、早くお答えできます。資料のファイルは送らないでください。</p>
"""),
    ("en", "support"): ("Support", f"""
<h1>Support</h1>
<p class="lead">If something is not working, the questions below may help.</p>
<h2>Common questions</h2>
<h2 style="font-size:18px;margin-top:26px">My file will not open</h2>
<p>NoteCue reads PowerPoint .pptx files. For an older .ppt file, open it in PowerPoint and save it as .pptx. For a password-protected file, remove the password first. Keynote files are not supported.</p>
<h2 style="font-size:18px;margin-top:26px">My notes do not appear</h2>
<p>NoteCue shows the text you typed in the Notes area in PowerPoint. It does not show text placed on the slide itself. For a slide without notes, only the title is shown.</p>
<h2 style="font-size:18px;margin-top:26px">The small picture does not look like my slide</h2>
<p>The small picture next to the slide number is a marker made from the largest image on the slide. It is not a picture of the whole slide. Slides without an image show their number.</p>
<h2 style="font-size:18px;margin-top:26px">Does it move the slides on my computer?</h2>
<p>No. NoteCue only turns the notes on your device.</p>
<h2 style="font-size:18px;margin-top:26px">Where are my slides stored?</h2>
<p>Only on your device. Deleting slides from the list removes them from your device. Your PowerPoint file is never changed.</p>
<h2>Contact</h2>
<p>{MAIL}</p>
<p class="sub">Please tell us your device (iPhone, iPad and so on), your iOS version and what happened. Please do not send your slide files.</p>
"""),
    ("ja", "privacy"): ("プライバシーポリシー", f"""
<h1>NoteCue プライバシーポリシー</h1>
<p class="sub">最終更新日：{UPDATED['ja']}</p>
<p class="lead">NoteCue は、個人の情報を集めません。</p>
<ul>
<li>取り込んだパワポの資料（ノート、題名、スライドの中の画像から作った小さな絵）は、お使いの端末の中だけに保存します。端末の外へは送りません</li>
<li>アカウントの登録はありません</li>
<li>広告、利用状況の解析、追跡はありません</li>
<li>インターネットへの通信は行いません。アプリの中の「プライバシーポリシー」を押すとこのページを Safari で、「レビューを書く」を押すと App Store を開きます。評価のお願いは Apple の標準の画面で、評価は Apple に送られます</li>
<li>資料を一覧から削除すると、端末の中の保存分も消えます。アプリを削除すると、すべて消えます</li>
</ul>
<h2>このページについて</h2>
<p>このページ（seventh-well.com）は Cloudflare を通して配信しています。ページを開くと、ほかのウェブサイトと同じように、IP アドレスなどの接続の記録が Cloudflare に残ることがあります。このページでは、Cookie や解析の仕組みを使っていません。</p>
<h2>お問い合わせ</h2>
<p>SEVENTHWELL<br>{MAIL}</p>
"""),
    ("en", "privacy"): ("Privacy Policy", f"""
<h1>NoteCue Privacy Policy</h1>
<p class="sub">Last updated: {UPDATED['en']}</p>
<p class="lead">NoteCue does not collect personal information.</p>
<ul>
<li>The slides you import (notes, titles, and small pictures made from images on your slides) are stored only on your device. They are never sent off your device</li>
<li>There is no account or sign-in</li>
<li>There are no ads, analytics or tracking</li>
<li>The app makes no network requests. The Privacy Policy link opens this page in Safari, and Write a Review opens the App Store. Rating requests use Apple’s standard prompt, and ratings go to Apple</li>
<li>Deleting slides from the list removes them from your device. Deleting the app removes everything</li>
</ul>
<h2>About this page</h2>
<p>This page (seventh-well.com) is delivered through Cloudflare. As with any website, opening it may leave connection records such as your IP address with Cloudflare. This page uses no cookies and no analytics.</p>
<h2>Contact</h2>
<p>SEVENTHWELL<br>{MAIL}</p>
"""),
}


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    (OUT / "style.css").write_text(CSS.strip() + "\n", encoding="utf-8")
    for (lang, name), (title, body) in PAGES.items():
        folder = OUT / ("en" if lang == "en" else "") / name
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "index.html").write_text(page(lang, name, title, body.strip()), encoding="utf-8")
    images()
    (OUT / "sitemap.xml").write_text(sitemap(), encoding="utf-8")
    print("wrote", sorted(str(p.relative_to(OUT)) for p in OUT.rglob("*") if p.is_file()))


if __name__ == "__main__":
    main()
