#!/usr/bin/env python3
"""NoteCue の紹介・サポート・プライバシーポリシーのページを作る（notecue.seventh-well.com 用）。

使い方: python3 site/build.py   → site/public/ に書き出す（書き出した結果もコミットする）。
外部のファイル（書体・画像・スクリプト）は読み込まない。
画面とアイコンは site/assets/ にある。App Store で買えるバージョンのものを置く（新しいバージョンが出たら差し替える）。
デザインは design/site-2026-12/ の B案（小さなノートが、手元で大きくなる）。
"""
from pathlib import Path
import hashlib, html, json, shutil
from PIL import Image

OUT = Path(__file__).parent / "public"
BASE = ""
ROOT = Path(__file__).parent.parent
SITE = "https://notecue.seventh-well.com"
APP_ID = "6848601480"
STORE = {"ja": f"https://apps.apple.com/jp/app/id{APP_ID}", "en": f"https://apps.apple.com/app/id{APP_ID}"}
CONTACT = "info@seventh-well.com"
UPDATED = {"ja": "2026年12月22日", "en": "December 22, 2026"}

ASSETS = Path(__file__).parent / "assets"

CSS = """
:root{color-scheme:light;--fg:#000;--sub:#55555b;--line:#d4d4d9;--face:#edeff2;--orange:#f2571c;--pale:#ffd2b8;--wash:#ffe9dc}
*{box-sizing:border-box;margin:0}
html{-webkit-text-size-adjust:100%}
body{background:#fff;color:var(--fg);font-family:-apple-system,BlinkMacSystemFont,"Hiragino Sans","Noto Sans JP","Noto Sans CJK JP","Segoe UI",sans-serif;font-size:17px;line-height:1.8;line-break:strict;text-wrap:pretty}
img,svg{display:block;max-width:100%;height:auto}
a{color:inherit;text-underline-offset:4px}
a:focus-visible{outline:3px solid var(--fg);outline-offset:4px;border-radius:4px}
h1,h2,h3{line-height:1.35;word-break:auto-phrase;text-wrap:balance}
.in{max-width:1240px;margin:0 auto;padding-left:32px;padding-right:32px}
.top{display:flex;justify-content:space-between;align-items:center;padding-top:16px;padding-bottom:16px}
.top a{display:flex;align-items:center;min-height:44px}
.brand{gap:11px;font-weight:700;font-size:19px;text-decoration:none}
.brand img{width:36px;height:36px;border-radius:8.5px}
.store{display:inline-flex;align-items:center;min-height:56px;padding:0 30px;border-radius:28px;background:#000;color:#fff;font-weight:700;font-size:18px;text-decoration:none;white-space:nowrap}
.store:focus-visible{border-radius:28px}
.buy{display:flex;flex-wrap:wrap;align-items:center;gap:12px 20px}
.buy span{color:var(--sub);font-size:16px}
.phone{border:9px solid #000;border-radius:46px;overflow:hidden;background:#fff}
.phone img{width:100%}
.hero{position:relative;display:grid;grid-template-columns:minmax(0,600px) 330px;grid-template-rows:auto 1fr;justify-content:space-between;column-gap:60px;padding-top:26px;padding-bottom:76px}
.hero h1{font-size:clamp(35px,4.7vw,60px);font-weight:800;letter-spacing:-.02em;line-height:1.28}
.hero .lead{font-size:19px;margin:16px 0 26px;max-width:28em}
.hero .phone{grid-column:2;grid-row:1/3;position:relative;z-index:1;align-self:start}
.pc{position:relative;z-index:1;width:100%;max-width:540px;align-self:end;margin-top:44px}
.beam{position:absolute;inset:0;width:100%;height:100%}
.row{border-top:1px solid var(--line)}
.row>.in{display:grid;grid-template-columns:1fr 1fr;gap:64px;align-items:center;padding-top:76px;padding-bottom:76px}
.row h2,.wide h2{font-size:clamp(27px,3.3vw,42px);font-weight:800;letter-spacing:-.01em}
.row p,.wide p{font-size:18px;margin-top:16px;max-width:31em}
.crop{height:400px;overflow:hidden;background:var(--face);display:flex;justify-content:center;align-items:flex-start;padding-top:44px}
.crop .phone{width:326px;flex:none}
.wide{background:var(--face)}
.wide>.in{padding-top:76px}
.tablet{margin-top:44px;height:min(46vw,560px);overflow:hidden}
.tablet>div{border:12px solid #000;border-radius:34px;overflow:hidden}
.tablet img{width:100%}
.steps{list-style:none;padding:0;display:grid;gap:20px;font-size:18px;counter-reset:s}
.steps li{display:grid;grid-template-columns:2em 1fr;counter-increment:s}
.steps li:before{content:counter(s);font-weight:800;color:#c23a06}
.row .note{font-size:16px;color:var(--sub);margin-top:26px}
.end{background:var(--wash)}
.foot{display:flex;flex-wrap:wrap;gap:4px 28px;align-items:center;padding-top:22px;padding-bottom:40px;font-size:15px}
.foot a{display:flex;align-items:center;min-height:44px}
.foot span{color:var(--sub)}
.text{max-width:744px;padding-top:36px;padding-bottom:84px}
.text h1{font-size:clamp(31px,4.4vw,46px);font-weight:800;letter-spacing:-.01em}
.text .lead{font-size:20px;margin-top:16px}
.text h2{font-size:25px;font-weight:800;margin-top:60px}
.text h3{font-size:19px;margin-top:34px}
.text p{margin-top:10px}
.text ul{padding-left:1.3em;margin-top:22px}
.text li{margin-top:12px}
.text .sub{color:var(--sub);font-size:16px}
.line{border-top:1px solid var(--line)}
@media(max-width:1020px){
.hero{grid-template-columns:minmax(0,1fr);justify-items:center;padding-bottom:60px}
.hero>div:first-of-type{justify-self:start}
.pc{align-self:auto;margin-top:40px}
.hero .phone{grid-column:1;grid-row:auto;width:290px;margin-top:84px}
.row>.in{grid-template-columns:1fr;gap:32px;padding-top:56px;padding-bottom:56px}
.wide>.in{padding-top:56px}
.crop{height:350px;padding-top:34px}.crop .phone{width:276px}
.tablet{height:auto;margin-top:32px;padding-bottom:56px}.tablet>div{border-width:8px;border-radius:20px}}
@media(max-width:600px){.in{padding-left:20px;padding-right:20px}.hero{padding-top:14px}.hero .lead,.row p,.wide p,.steps{font-size:17px}.text{padding-top:20px}}
@media(max-width:360px){.hero h1{font-size:29px}.hero .phone{width:270px}.crop .phone{width:250px}}
"""

# 小さなノートの枠から手元の画面へ広がる帯を、実際の位置に合わせて描く。
BEAM = """<script>
(function(){var h=document.querySelector(".hero"),v=h.querySelector(".beam"),q=v.firstElementChild;
function draw(){var r=h.getBoundingClientRect(),n=h.querySelector(".np").getBoundingClientRect(),p=h.querySelector(".phone").getBoundingClientRect();
function at(x,y){return (x-r.left)+","+(y-r.top)}
v.setAttribute("viewBox","0 0 "+r.width+" "+r.height);
q.setAttribute("points",(p.left>n.right?[at(n.right-4,n.top),at(p.left+30,p.top+24),at(p.left+30,p.bottom-24),at(n.right-4,n.bottom)]:[at(n.left,n.bottom-4),at(p.left+10,p.top+30),at(p.right-10,p.top+30),at(n.right,n.bottom-4)]).join(" "))}
draw();addEventListener("load",draw);addEventListener("resize",draw)})();
</script>"""

VERSION = hashlib.sha256(CSS.encode()).hexdigest()[:8]

T = {
    "ja": {
        "home": "NoteCue", "support": "サポート", "privacy": "プライバシーポリシー", "other": "English",
        "desc": "NoteCue は、パワポ（.pptx）の発表者ノートを iPhone や iPad に大きく表示するカンペアプリです。残り時間も同じ画面で分かります。",
    },
    "en": {
        "home": "NoteCue", "support": "Support", "privacy": "Privacy Policy", "other": "日本語",
        "desc": "NoteCue shows the speaker notes from your PowerPoint (.pptx) file in large text on iPhone and iPad, with the time you have left on the same screen.",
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
            "author": {"@type": "Organization", "name": "SEVENTHWELL", "url": "https://seventh-well.com/"},
            "offers": {"@type": "Offer", "price": "500", "priceCurrency": "JPY"}}
    return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False) + "</script>\n"


def laptop(lang):
    """パソコンの PowerPoint の画面。スライドの下に、読みにくいほど小さなノートがある。"""
    c = {"ja": {"alt": "パソコンのパワポの画面。スライドの下に、小さな文字のノートがある", "t": ("新しい置き時計", "4,800円", "4月12日 発売"),
                "n": ("ここで価格を発表。少し間をとってから。", "税込み4,800円。発売は4月12日。", "会場の反応を見てから予約の話へ進む。", "先行予約は18時から。必ず言うこと。")},
         "en": {"alt": "PowerPoint on a computer, with the notes in tiny text under the slide", "t": ("The new desk clock", "$48", "On sale April 12"),
                "n": ("Announce the price here. Pause for a moment first.", "$48, tax included. On sale April 12.", "Watch the room, then move on to pre-orders.", "Pre-orders open at 6 p.m. Don’t forget to say it.")}}[lang]
    notes = "".join(f'<text x="112" y="{318 + i * 13}" font-size="8.5"{" font-weight=" + chr(34) + "700" + chr(34) if i == 1 else ""}>{x}</text>' for i, x in enumerate(c["n"]))
    thumbs = "".join(f'<rect x="26" y="{38 + i * 56}" width="62" height="38" rx="3" fill="#fff" stroke="{"#000" if i == 2 else "#c9cdd2"}" stroke-width="{2 if i == 2 else 1}"/>' for i in range(6))
    return f"""<svg class="pc" viewBox="0 0 600 418" role="img" aria-label="{c['alt']}"><rect x="2" y="2" width="596" height="386" rx="18"/><rect x="14" y="14" width="572" height="362" rx="6" fill="#e4e7eb"/>{thumbs}<rect x="104" y="30" width="466" height="262" rx="3" fill="#fff"/><text x="136" y="92" font-size="{30 if lang == 'ja' else 25}" font-weight="800">{c['t'][0]}</text><text x="136" y="150" font-size="44" font-weight="800">{c['t'][1]}</text><text x="136" y="184" font-size="18">{c['t'][2]}</text><circle cx="452" cy="162" r="66" fill="#fff" stroke="#f2571c" stroke-width="16"/><path d="M452 122v40l26 16" fill="none" stroke="#000" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/><rect class="np" x="104" y="302" width="466" height="66" rx="3" fill="#fff" stroke="#f2571c" stroke-width="2.5"/>{notes}<path d="M0 388h600l-18 22a20 20 0 0 1-15 7H33a20 20 0 0 1-15-7z" fill="#b9bec5"/></svg>"""


def phone(lang, name, alt, lazy=True):
    w, h = Image.open(ASSETS / f"{lang}-{name}.webp").size
    return f'<div class="phone"><img src="{BASE}/img/{lang}-{name}.webp" width="{w}" height="{h}" alt="{alt}"{" loading=" + chr(34) + "lazy" + chr(34) if lazy else ""}></div>'


def home(lang):
    c = HOME[lang]
    buy = f'<div class="buy"><a class="store" href="{STORE[lang]}">{c["store"]}</a><span>{c["price"]}</span></div>'
    rows = "".join(f'<section class="row"><div class="in"><div><h2>{h}</h2><p>{p}</p></div><div class="crop">{phone(lang, n, a)}</div></div></section>\n' for h, p, n, a in c["rows"])
    w, h = Image.open(ASSETS / f"{lang}-ipad.webp").size
    return f"""<section class="hero in"><svg class="beam" aria-hidden="true" preserveAspectRatio="none"><polygon fill="#ffd2b8"/></svg>
<div><h1>{c['h1']}</h1><p class="lead">{c['lead']}</p>{buy}</div>
{laptop(lang)}
{phone(lang, 'note', c['alt'], lazy=False)}</section>
{rows}<section class="wide"><div class="in"><h2>{c['ipad'][0]}</h2><p>{c['ipad'][1]}</p><div class="tablet"><div><img src="{BASE}/img/{lang}-ipad.webp" width="{w}" height="{h}" alt="{c['ipad'][2]}" loading="lazy"></div></div></div></section>
<section class="row" style="border:0"><div class="in"><h2>{c['how']}</h2><div><ol class="steps">{"".join(f"<li><span>{x}</span></li>" for x in c['steps'])}</ol><p class="note">{c['note']}</p></div></div></section>
<section class="row end"><div class="in"><div><h2>{c['end'][0]}</h2><p>{c['end'][1]}</p></div><div>{buy}</div></div></section>
{BEAM}"""


HOME = {
    "ja": {
        "h1": "パワポのノートを、<br>手元で大きく。",
        "lead": "パワポの発表者ノートを、iPhone や iPad に大きく表示するカンペアプリです。演台に置いて、話しながら読めます。",
        "store": "App Store で見る", "price": "500円（買い切り）",
        "alt": "発表者ノートを大きな文字で表示した iPhone の画面",
        "rows": [
            ("パワポを選べば、準備完了", "スライドごとに、ノートを自動で取り出します。パソコンにつなぐ必要はありません。次に開いたときは、前回のスライドから始められます。", "list", "取り込んだパワポの一覧"),
            ("残り時間が、ひと目でわかる", "持ち時間を決めておくと、残り2分でオレンジに、過ぎると赤に変わります。色だけでなく「あと少し」「超過」の文字でも知らせます。", "warn", "残り時間がオレンジ色で「あと少し 1:49」と出ている画面"),
        ],
        "ipad": ("iPad なら、一覧も見える", "左にスライドの一覧、右にノートが並びます。質問が出たときも、話したいスライドのノートをすぐに開けます。", "左にスライドの一覧、右に大きな文字のノートが並ぶ iPad の画面"),
        "how": "パワポの発表者ノートを iPhone で見る方法",
        "steps": ["PowerPoint の「ノート」欄に話すことを書き、.pptx 形式で保存します。",
                  "保存したファイルを、iCloud Drive など、iPhone の「ファイル」アプリで開ける場所に入れます。",
                  "NoteCue で「パワポを選ぶ」を押し、ファイルを選びます。",
                  "1枚目のノートが表示されます。「次へ」を押すか、左にスワイプしてめくります。"],
        "note": "パソコンのスライドとは連動しません。スライドはパソコンで、ノートは手元でめくってください。",
        "end": ("資料は、端末の外へ送りません", "取り込んだ資料は、お使いの iPhone や iPad の中だけに保存します。会員登録も広告もありません。iOS 26・iPadOS 26 以降で使えます。"),
    },
    "en": {
        "h1": "PowerPoint notes,<br>big in your hand.",
        "lead": "NoteCue shows your PowerPoint speaker notes in large text on iPhone and iPad. Leave it on the lectern and read as you talk.",
        "store": "View on the App Store", "price": "One-time purchase",
        "alt": "Speaker notes in large text on an iPhone",
        "rows": [
            ("Choose a file and you’re ready", "NoteCue pulls out the notes for each slide. There is nothing to connect to your computer. Close it, and next time you can start from the slide you left.", "list", "The list of imported PowerPoint files"),
            ("See how much time is left", "Set a talk time and it counts down as you speak. It turns orange with two minutes to go, and red when you run over.", "warn", "The time left, 1:49, shown in orange"),
        ],
        "ipad": ("On iPad, the slide list stays in view", "Slides on the left, notes on the right. When a question comes up, go straight to the notes for that slide.", "The slide list on the left and large notes on the right on an iPad"),
        "how": "How to read PowerPoint speaker notes on iPhone",
        "steps": ["Write what you want to say in the Notes area in PowerPoint, and save the file as .pptx.",
                  "Put the file somewhere the Files app on your iPhone can open, such as iCloud Drive.",
                  "In NoteCue, tap Choose PowerPoint File and pick the file.",
                  "The notes for the first slide appear. Tap Next or swipe left to move on."],
        "note": "NoteCue does not control the slides on your computer. Change slides there, and turn your notes on this device.",
        "end": ("Your slides stay on your device", "Everything you import is stored only on your iPhone or iPad. No account and no ads. Requires iOS 26 or iPadOS 26."),
    },
}


def images():
    out = OUT / "img"
    out.mkdir()
    for f in ASSETS.glob("*.webp"):
        shutil.copy(f, out / f.name)
    icon = Image.open(ASSETS / "icon.png").convert("RGB")
    icon.resize((180, 180), Image.LANCZOS).save(out / "icon.png", optimize=True)
    for lang, loc in (("ja", "ja"), ("en", "en-US")):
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
{structured(lang) if name == "" else ""}<link rel="icon" href="{BASE}/img/icon.png">
<link rel="apple-touch-icon" href="{BASE}/img/icon.png">
<link rel="stylesheet" href="{BASE}/style.css?v={VERSION}">
</head>
<body>
<header class="top in"><a class="brand" href="{url(lang)}"><img src="{BASE}/img/icon.png" width="36" height="36" alt="">NoteCue</a><a href="{url(other, name)}" lang="{other}">{t['other']}</a></header>
<main{' class="in text"' if name else ''}>
{body}
</main>
<footer class="line"><div class="foot in">{'' if name == '' else f'<a href="{url(lang)}">{t["home"]}</a>'}<a href="{url(lang, 'support')}">{t['support']}</a><a href="{url(lang, 'privacy')}">{t['privacy']}</a><span>© 2026 SEVENTHWELL</span></div></footer>
</body>
</html>
"""


MAIL = f'<a href="mailto:{CONTACT}">{CONTACT}</a>'

PAGES = {
    ("ja", ""): ("NoteCue：パワポの発表者ノートを iPhone で見るカンペアプリ", home("ja")),
    ("en", ""): ("NoteCue: Read PowerPoint speaker notes on iPhone and iPad", home("en")),
    ("ja", "support"): ("サポート", f"""
<h1>サポート</h1>
<h2>よくある質問</h2>
<h3>ファイルを開けません</h3>
<p>開けるのは、PowerPoint の .pptx ファイルです。古い形式（.ppt）は、PowerPoint で開いて .pptx 形式で保存し直してください。パスワード付きのファイルは、パスワードを外してから選んでください。Keynote のファイルには対応していません。</p>
<h3>ノートが表示されません</h3>
<p>表示するのは、PowerPoint の「ノート」欄に書いた文章です。スライドの上に書いた文字は表示しません。</p>
<h3>番号の横の小さな絵が、スライドと違います</h3>
<p>スライドの中でいちばん大きい画像を、目印として表示しています。スライド全体の縮小画像ではありません。</p>
<h3>パソコンのスライドも一緒に切り替わりますか</h3>
<p>切り替わりません。スライドはパソコンで、ノートは手元で、それぞれめくってください。</p>
<h3>取り込んだ資料は、どこに保存されますか</h3>
<p>お使いの端末の中だけに保存します。NoteCue の一覧から削除すると、端末からも消えます。元のパワポのファイルは、変更も削除もしません。</p>
<h2>お問い合わせ</h2>
<p>{MAIL}</p>
<p class="sub">端末の種類（iPhone・iPad など）、iOS のバージョン、困っている内容を書いてお送りください。資料のファイルは添付しないでください。</p>
"""),
    ("en", "support"): ("Support", f"""
<h1>Support</h1>
<h2>Common questions</h2>
<h3>My file will not open</h3>
<p>NoteCue opens PowerPoint .pptx files. For an older .ppt file, open it in PowerPoint and save it as .pptx. For a password-protected file, remove the password first. Keynote files are not supported.</p>
<h3>My notes do not appear</h3>
<p>NoteCue shows the text you typed in the Notes area in PowerPoint. It does not show text placed on the slide itself.</p>
<h3>The small picture does not look like my slide</h3>
<p>It is a marker made from the largest image on the slide, not a picture of the whole slide.</p>
<h3>Does it change the slides on my computer?</h3>
<p>No. Change slides on your computer, and turn your notes on your iPhone or iPad.</p>
<h3>Where are my slides stored?</h3>
<p>Only on your device. Deleting slides from the list in NoteCue removes them from your device. Your original PowerPoint file is never changed or deleted.</p>
<h2>Contact</h2>
<p>{MAIL}</p>
<p class="sub">Please tell us your device (iPhone, iPad and so on), your iOS version and what happened. Please do not attach your slides.</p>
"""),
    ("ja", "privacy"): ("プライバシーポリシー", f"""
<h1>プライバシーポリシー</h1>
<p class="sub">最終更新日：{UPDATED['ja']}</p>
<p class="lead">NoteCue は、個人情報を収集しません。</p>
<ul>
<li>取り込んだ資料（ノート、題名、スライドの画像から作った小さな絵）は、お使いの端末の中だけに保存します。端末の外へは送りません。</li>
<li>会員登録はありません。</li>
<li>広告の表示、利用状況の解析、行動の追跡は行いません。</li>
<li>アプリがインターネットと通信することはありません。設定の「プライバシーポリシー」を押すとこのページを Safari で、「レビューを書く」を押すと App Store を開きます。</li>
<li>評価をお願いする画面は、Apple が用意しているものです。入力した評価は Apple に送られます。</li>
<li>資料を一覧から削除すると、端末からも消えます。アプリを削除すると、保存した資料はすべて消えます。</li>
</ul>
<h2>このウェブサイトについて</h2>
<p>このサイト（notecue.seventh-well.com）は、Cloudflare を通して配信しています。ページを開くと、IP アドレスなどの接続の記録が Cloudflare に残ることがあります。Cookie やアクセス解析は使っていません。</p>
<h2>お問い合わせ</h2>
<p>SEVENTHWELL<br>{MAIL}</p>
"""),
    ("en", "privacy"): ("Privacy Policy", f"""
<h1>Privacy Policy</h1>
<p class="sub">Last updated: {UPDATED['en']}</p>
<p class="lead">NoteCue does not collect personal information.</p>
<ul>
<li>The slides you import (notes, titles, and small pictures made from images on your slides) are stored only on your device. They are never sent off your device.</li>
<li>There is no account or sign-in.</li>
<li>There are no ads, analytics or tracking.</li>
<li>The app makes no network requests. In Settings, Privacy Policy opens this page in Safari, and Write a Review opens the App Store.</li>
<li>Rating requests use Apple’s standard prompt. Your rating goes to Apple.</li>
<li>Deleting slides from the list removes them from your device. Deleting the app removes everything it stored.</li>
</ul>
<h2>About this website</h2>
<p>This site (notecue.seventh-well.com) is delivered through Cloudflare. Opening a page may leave connection records, such as your IP address, with Cloudflare. We use no cookies and no analytics.</p>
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
