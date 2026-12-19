#!/usr/bin/env python3
"""NoteCue の紹介・サポート・プライバシーポリシーのページを作る（seventh-well.com/notecue/ 用）。

使い方: python3 site/build.py   → site/public/notecue/ に書き出す（書き出した結果もコミットする）。
外部のファイル（書体・画像・スクリプト）は読み込まない。
"""
from pathlib import Path
import html, shutil

OUT = Path(__file__).parent / "public" / "notecue"
BASE = "/notecue"
CONTACT = "info@seventh-well.com"
UPDATED = {"ja": "2026年12月17日", "en": "December 17, 2026"}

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
<link rel="canonical" href="https://seventh-well.com{url(lang, name)}">
<link rel="alternate" hreflang="ja" href="https://seventh-well.com{url('ja', name)}">
<link rel="alternate" hreflang="en" href="https://seventh-well.com{url('en', name)}">
<link rel="stylesheet" href="{BASE}/style.css">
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
    ("ja", ""): ("NoteCue：パワポのノートを大きく読むカンペ", f"""
<h1>パワポのノートを、<br>大きな文字で。</h1>
<p class="lead">NoteCue は、パワポ（.pptx）の発表者ノートを iPhone・iPad で大きく読むためのカンペアプリです。演台に置いて、話しながら目を落とすだけ。</p>
<ul>
<li>パワポのファイルを選ぶだけで、スライドごとのノートを取り出します</li>
<li>「次へ」「前へ」の大きなボタン、スワイプ、キーボードやクリッカーでめくれます</li>
<li>持ち時間を入れると、残り時間を色と文字で知らせます</li>
<li>資料は端末の中だけに保存します。どこにも送りません</li>
</ul>
<nav class="links"><a href="{BASE}/support/">サポート</a><a href="{BASE}/privacy/">プライバシーポリシー</a></nav>
<p class="sub">iPhone・iPad・iPhone Duo 用（iOS 26 以降）。App Store で買い切り。</p>
"""),
    ("en", ""): ("NoteCue: Speaker notes in large text", f"""
<h1>Your speaker notes,<br>in large text.</h1>
<p class="lead">NoteCue shows the speaker notes from your PowerPoint (.pptx) slides in large text on iPhone and iPad. Leave it on the lectern and glance down as you talk.</p>
<ul>
<li>Choose a PowerPoint file and NoteCue pulls out the notes for each slide</li>
<li>Turn pages with big Next and Back buttons, a swipe, a keyboard or a clicker</li>
<li>Set a talk time and see how much is left, in color and in words</li>
<li>Your slides stay on your device. Nothing is sent anywhere</li>
</ul>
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
<li>インターネットへの通信は行いません。アプリの中の「プライバシーポリシー」を押したときだけ、このページを Safari で開きます</li>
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
<li>The app makes no network requests. The only exception is the Privacy Policy link in the app, which opens this page in Safari</li>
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
    print("wrote", sorted(str(p.relative_to(OUT)) for p in OUT.rglob("*") if p.is_file()))


if __name__ == "__main__":
    main()
