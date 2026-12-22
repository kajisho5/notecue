#!/usr/bin/env python3
"""公式ページの新デザイン3案（日本語のトップだけ）。使い方: python3 build.py <CIの画面写真のフォルダ>"""
import sys
from pathlib import Path
from PIL import Image
HERE = Path(__file__).parent
SRC = Path(sys.argv[1])
for name, src in {"note": "iphone-light/S-02", "list": "iphone-light/S-01", "warn": "iphone-light/S-02-warn",
                  "ipad": "ipad-light/S-02", "duo": "duo-light/S-02"}.items():
    im = Image.open(SRC / f"{src}.png").convert("RGB")
    im.resize((720, round(im.height * 720 / im.width)), Image.LANCZOS).save(HERE / f"img/{name}.webp", quality=84)
Image.open(HERE.parent / "icon/icon.png").convert("RGBA").resize((160, 160), Image.LANCZOS).save(HERE / "img/icon.png")

BASE = """*{box-sizing:border-box;margin:0}html{-webkit-text-size-adjust:100%}
body{font-family:"Hiragino Sans","Noto Sans CJK JP",system-ui,sans-serif;line-height:1.75;color:#000;word-break:auto-phrase;line-break:strict}
img,svg{display:block;max-width:100%}a{color:inherit}ol,ul{padding:0;list-style:none}
h1,h2,h3{line-height:1.3;text-wrap:balance}p{text-wrap:pretty}
a:focus-visible{outline:3px solid currentColor;outline-offset:3px}
.phone{border:9px solid #000;border-radius:46px;overflow:hidden;background:#fff}
.store{display:inline-flex;align-items:center;min-height:56px;padding:0 30px;border-radius:28px;background:#000;color:#fff;font-weight:700;font-size:18px;text-decoration:none;white-space:nowrap}
.brand{display:flex;align-items:center;gap:10px;font-weight:700;font-size:19px;text-decoration:none}.brand img{width:36px;height:36px}
header{display:flex;justify-content:space-between;align-items:center}header>a:last-child{min-height:44px;display:flex;align-items:center}
footer{display:flex;flex-wrap:wrap;gap:8px 26px;align-items:center;font-size:15px}footer a{min-height:44px;display:flex;align-items:center}
"""
HEAD = '<header><a class="brand" href="#"><img src="img/icon.png" alt="">NoteCue</a><a href="#">English</a></header>'
FOOT = '<footer><a href="#">サポート</a><a href="#">プライバシーポリシー</a><span>© 2026 SEVENTHWELL</span></footer>'
STORE = '<a class="store" href="#">App Store で見る</a>'
STEPS = ["PowerPoint の「ノート」欄に話すことを書き、.pptx で保存します", "ファイルを iPhone の「ファイル」アプリか iCloud Drive に入れます",
         "NoteCue で「パワポを選ぶ」を押して、そのファイルを選びます", "1枚目のノートが大きく出ます。「次へ」でめくります"]
def steps(): return "<ol class='steps'>" + "".join(f"<li><b>{i}</b><span>{s}</span></li>" for i, s in enumerate(STEPS, 1)) + "</ol>"
def img(n, alt, cls="phone"): return f'<div class="{cls}"><img src="img/{n}.webp" alt="{alt}"></div>'
NOTE = img("note", "発表者ノートを大きな文字で表示した画面")
LIST = img("list", "取り込んだパワポの一覧")
WARN = img("warn", "残り時間がオレンジ色で出ている画面")

def write(k, title, css, body):
    (HERE / f"{k}.html").write_text(f'<!doctype html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title><style>{BASE}{css}</style><body>{body}</body></html>', encoding="utf-8")

# ───────── A：ページそのものがカンペの束
A_CSS = """body{background:#F2571C}
header{max-width:1160px;margin:auto;padding:18px 24px}main{max-width:1160px;margin:auto;padding:26px 24px 0}
.card{position:relative;background:#fff;border-radius:34px;padding:44px 118px 48px 56px;margin-bottom:62px;display:grid;grid-template-columns:1fr 300px;gap:56px;align-items:center;clip-path:polygon(0 0,100% 0,100% calc(100% - 92px),calc(100% - 92px) 100%,0 100%)}
.wrap{position:relative}.wrap:before{content:"";position:absolute;left:5%;right:5%;top:-20px;height:80px;border-radius:30px;background:#FFC9A6}
.wrap:after{content:"";position:absolute;right:0;bottom:0;width:92px;height:92px;background:#FFC9A6;border-top-left-radius:26px;clip-path:polygon(0 0,100% 0,0 100%)}
.no{font-weight:700;font-size:17px;font-variant-numeric:tabular-nums;margin-bottom:20px}.no span{color:#5C5C61;font-weight:400;margin-left:12px}
h1,h2{font-size:clamp(38px,5.6vw,76px);font-weight:900;letter-spacing:-.02em;line-height:1.24}h2{font-size:clamp(32px,4.4vw,58px)}
.card p{font-size:clamp(19px,2vw,25px);margin:26px 0 32px;max-width:26em}.phone{max-width:300px}
.steps{display:grid;gap:18px;margin-top:30px;font-size:clamp(18px,1.8vw,22px)}.steps li{display:grid;grid-template-columns:1.6em 1fr}.steps b{font-weight:900}
.wide{grid-template-columns:1fr}footer{max-width:1160px;margin:auto;padding:0 24px 40px}
@media(max-width:760px){.card{grid-template-columns:1fr;padding:30px 24px 60px;gap:34px;border-radius:28px;margin-bottom:54px}.phone{max-width:232px}main,header{padding-left:16px;padding-right:16px}.no{margin-bottom:12px}}"""
def card(i, name, h, body, pic="", tag="h2"):
    return f'<div class="wrap"><section class="card {"" if pic else "wide"}"><div><div class="no">{i} / 5</div><{tag}>{h}</{tag}>{body}</div>{pic}</section></div>'
write("a", "A カンペの束", A_CSS, HEAD.replace('<img src="img/icon.png" alt="">', "") + "<main>" +
  card(1, "NoteCue とは", "パワポのノートを、大きな文字で。", f"<p>iPhone と iPad を、発表のカンペに。演台に置いて、話しながら目を落とすだけです。</p>{STORE}", NOTE, "h1") +
  card(2, "はじめ方", "パワポを選ぶ。それだけ。", "<p>スライドごとのノートを、自動で取り出します。パソコンとつなぐ必要はありません。</p>", LIST) +
  card(3, "時間", "あと少し、が目に入る。", "<p>持ち時間を入れておくと、残り2分で色が変わります。時計を探さずに話せます。</p>", WARN) +
  card(4, "使い方", "ノートを iPhone で見るには", steps()) +
  card(5, "資料のこと", "資料は、どこにも送りません。", f"<p>取り込んだパワポは、お使いの端末の中だけに保存します。登録も広告もありません。500円の買い切りです。</p>{STORE}") + "</main>" + FOOT)

# ───────── B：小さなノートが、手元で大きくなる
LINES = ["ここで価格を発表。少し間をとってから。", "税込み4,800円。発売は4月12日。", "会場の反応を見てから予約の話へ進む。", "先行予約は18時から。必ず言うこと。"]
def pc():
    notes = "".join(f'<text x="112" y="{318+i*13}" font-size="8.5" {"font-weight=700" if i==1 else ""}>{l}</text>' for i, l in enumerate(LINES))
    thumbs = "".join(f'<rect x="26" y="{38+i*56}" width="62" height="38" rx="3" fill="#fff" stroke="{"#000" if i==2 else "#C9CDD2"}" stroke-width="{2 if i==2 else 1}"/>' for i in range(6))
    return f'''<svg class="pc" viewBox="0 0 600 420" role="img" aria-label="パソコンのパワポの画面。スライドの下に小さな文字のノートがある"><rect x="2" y="2" width="596" height="386" rx="18" fill="#000"/><rect x="14" y="14" width="572" height="362" rx="6" fill="#E4E7EB"/>{thumbs}
<rect x="104" y="30" width="466" height="262" rx="3" fill="#fff"/><text x="136" y="92" font-size="30" font-weight="800">新しい置き時計</text><text x="136" y="150" font-size="44" font-weight="900">4,800円</text><text x="136" y="184" font-size="18">4月12日 発売</text>
<circle cx="452" cy="162" r="74" fill="#F2571C"/><circle cx="452" cy="162" r="58" fill="#fff"/><path d="M452 122v40l26 16" fill="none" stroke="#000" stroke-width="7" stroke-linecap="round"/>
<rect class="np" x="104" y="302" width="466" height="66" rx="3" fill="#fff" stroke="#F2571C" stroke-width="2.5"/>{notes}<path d="M0 388h600l-20 22a20 20 0 0 1-14 6H34a20 20 0 0 1-14-6z" fill="#B9BEC5"/></svg>'''
B_CSS = """body{background:#fff}header{max-width:1240px;margin:auto;padding:18px 32px}
.hero{max-width:1240px;margin:auto;padding:26px 32px 0}h1{font-size:clamp(36px,5vw,66px);font-weight:800;letter-spacing:-.02em}
.top{display:flex;justify-content:space-between;align-items:end;gap:40px;margin-bottom:34px}.top p{font-size:19px;max-width:25em;margin-top:14px}
.stage{position:relative;display:grid;grid-template-columns:600px 330px;justify-content:space-between;align-items:center;padding-bottom:70px}.pc{width:600px;position:relative;z-index:1}
.beam{position:absolute;inset:0;width:100%;height:100%;z-index:0}.stage .phone{position:relative;z-index:1}
.stage .phone img{width:100%}
.row{border-top:1px solid #D4D4D9}.row>div{max-width:1240px;margin:auto;padding:72px 32px;display:grid;grid-template-columns:1fr 1fr;gap:64px;align-items:center}
h2{font-size:clamp(28px,3.4vw,44px);font-weight:800;letter-spacing:-.01em}.row p{font-size:18px;margin-top:18px;max-width:30em}
.crop{overflow:hidden;height:380px;background:#EDEFF2;border-radius:0;display:flex;justify-content:center;align-items:flex-start;padding-top:44px}.crop .phone{width:320px;flex:none;border-bottom:0}.crop.low{align-items:flex-start}
.steps{display:grid;gap:18px;font-size:18px}.steps li{display:grid;grid-template-columns:2em 1fr}.steps b{color:#C23A06}
.end{background:#FFE3D3}footer{max-width:1240px;margin:auto;padding:26px 32px 40px}
@media(max-width:1100px){.top{display:block}.top .store{margin-top:24px}.stage{grid-template-columns:1fr;justify-items:center;gap:90px;padding-bottom:56px}.pc{width:100%;max-width:560px}.stage .phone{width:290px}.beam{display:none}.mbeam{display:block!important}.row>div{grid-template-columns:1fr;gap:32px;padding:52px 20px}.crop{height:330px;padding-top:32px}.crop .phone{width:270px}header,.hero{padding-left:20px;padding-right:20px}footer{padding:20px}}
.mbeam{display:none;position:absolute;z-index:0;inset:0;width:100%;height:100%}"""
B_JS = """<script>
// 小さなノートの枠から、手元の画面へ広がる帯を描く
function beam(){const s=document.querySelector('.stage'),r=s.getBoundingClientRect(),n=s.querySelector('.np').getBoundingClientRect(),p=s.querySelector('.phone').getBoundingClientRect(),v=s.querySelector('.beamp');
const wide=getComputedStyle(s).gridTemplateColumns.split(' ').length>1,x=a=>a-r.left,y=a=>a-r.top;
v.parentNode.setAttribute('viewBox',`0 0 ${r.width} ${r.height}`);
v.setAttribute('points',wide?`${x(n.right)-4},${y(n.top)} ${x(p.left)+30},${y(p.top)+20} ${x(p.left)+30},${y(p.bottom)-20} ${x(n.right)-4},${y(n.bottom)}`:`${x(n.left)},${y(n.bottom)-4} ${x(p.left)+10},${y(p.top)+30} ${x(p.right)-10},${y(p.top)+30} ${x(n.right)},${y(n.bottom)-4}`)}
addEventListener('load',beam);addEventListener('resize',beam)</script>"""
write("b", "B 小さなノートが大きくなる", B_CSS, HEAD + f"""<main><section class="hero"><div class="top"><div><h1>パワポのノートを、<br>手元で大きく。</h1><p>スライドの下の小さなノートを、iPhone と iPad で読むカンペアプリです。</p></div>{STORE}</div>
<div class="stage"><svg class="beam" style="display:block" preserveAspectRatio="none"><polygon class="beamp" fill="#FFD2B8"/></svg>{pc()}{NOTE}</div></section>
<section class="row"><div><div><h2>パワポを選ぶだけ</h2><p>スライドごとのノートを自動で取り出します。パソコンとつなぐ必要はありません。前に使った資料も、続きから開けます。</p></div><div class="crop">{LIST}</div></div></section>
<section class="row"><div><div><h2>残り時間が、ひと目で</h2><p>持ち時間を入れておくと、残り2分でオレンジに変わります。過ぎたときは赤くなり、何分過ぎたかも出ます。</p></div><div class="crop">{WARN}</div></div></section>
<section class="row"><div><h2>ノートを iPhone で見るには</h2>{steps()}</div></section>
<section class="end"><div class="row" style="border:0"><div><div><h2>資料は、どこにも送りません</h2><p>取り込んだパワポは、お使いの端末の中だけに保存します。登録も広告もありません。500円の買い切りです。</p></div><div>{STORE}</div></div></div></section></main>""" + FOOT + B_JS)

# ───────── C：演台から見た会場
def hall():
    rows = ""
    for r, (y, s, n, c) in enumerate([(420, .56, 27, "#1D4A45"), (462, .76, 21, "#17403C"), (520, 1.02, 16, "#113431")]):
        w = 1600 / n
        for i in range(-1, n + 1):
            x = (i + .5 + (r % 2) * .5) * w
            dy = [0, 5, -4, 3, -6][(i * 7 + r) % 5]
            rows += f'<g transform="translate({x:.0f} {y+dy}) scale({s})" fill="{c}"><circle r="21"/><path d="M-41 82c0-34 14-54 41-54s41 20 41 54v260h-82z"/></g>'
    return f'''<svg class="hall" viewBox="0 0 1600 620" preserveAspectRatio="xMidYMax slice" aria-hidden="true"><path d="M0 0h1600v620H0z" fill="#26605A"/><path d="M700 0h200l330 620H370z" fill="#3B7A72"/>{rows}</svg>'''
C_CSS = """body{background:#26605A;color:#FFF6E4}header{position:absolute;z-index:3;left:0;right:0;max-width:1240px;margin:auto;padding:18px 32px}
.hero{position:relative;height:940px;overflow:hidden}.hall{position:absolute;inset:0 0 260px;width:100%;height:calc(100% - 260px)}
.desk{position:absolute;left:0;right:0;bottom:0;height:300px;background:#B9793F;clip-path:polygon(9% 0,91% 0,100% 100%,0 100%)}.desk:before{content:"";position:absolute;inset:0 0 auto;height:14px;background:#D9995B}
h1{font-family:"Hiragino Mincho ProN","Noto Serif CJK JP",serif;font-weight:700;font-size:clamp(36px,4.8vw,64px);letter-spacing:.01em}
.say{position:absolute;z-index:2;left:max(32px,calc(50% - 588px));top:96px;width:560px}.say p{font-size:19px;margin:18px 0 26px;max-width:24em}.say .store,.c .store{background:#FFF6E4;color:#000}
.hero .phone{position:absolute;z-index:2;right:max(60px,calc(50% - 520px));top:110px;width:366px;box-shadow:0 34px 30px -12px rgba(60,28,4,.55)}
.c{max-width:1240px;margin:auto;padding:84px 32px;display:grid;grid-template-columns:1fr 1fr 1fr;gap:56px}h2{font-family:"Hiragino Mincho ProN","Noto Serif CJK JP",serif;font-size:clamp(25px,2.4vw,32px)}.c p{font-size:17px;margin-top:14px}
.how{background:#FFF6E4;color:#000}.how .c{grid-template-columns:1fr 1.4fr}.steps{display:grid;gap:16px;font-size:18px}.steps li{display:grid;grid-template-columns:2em 1fr}
footer{max-width:1240px;margin:auto;padding:30px 32px 44px}
@media(max-width:900px){.hero{height:1180px}.hall{inset:0 0 380px;height:calc(100% - 380px)}.desk{height:420px;clip-path:polygon(3% 0,97% 0,100% 100%,0 100%)}.say{left:20px;right:20px;width:auto;top:92px}.hero .phone{left:50%;right:auto;margin-left:-145px;width:290px;top:500px}.c,.how .c{grid-template-columns:1fr;gap:40px;padding:56px 20px}header{padding:14px 20px}footer{padding:24px 20px}}"""
write("c", "C 演台から見た会場", C_CSS, HEAD + f"""<main><section class="hero">{hall()}<div class="desk"></div><div class="say"><h1>演台に置く、<br>大きなカンペ。</h1><p>パワポの発表者ノートを、iPhone と iPad で大きく読めます。目を落とせば、次に話すことが見えます。</p>{STORE}</div>{NOTE}</section>
<section class="c"><div><h2>パワポを選ぶだけ</h2><p>スライドごとのノートを自動で取り出します。パソコンとつなぐ必要はありません。</p></div><div><h2>残り時間が、ひと目で</h2><p>持ち時間を入れておくと、残り2分でオレンジに変わります。</p></div><div><h2>どこにも送りません</h2><p>資料は端末の中だけに保存します。登録も広告もなく、500円の買い切りです。</p></div></section>
<section class="how"><div class="c"><h2>ノートを iPhone で見るには</h2>{steps()}</div></section></main>""" + FOOT)
