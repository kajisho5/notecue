#!/usr/bin/env python3
"""1.0.1 の見直し案（アイコン3案と、画面の今／直したあと）を HTML で描く。shot.js が PNG にする。"""
import base64, pathlib, sys
HERE = pathlib.Path(__file__).parent
SHOTS = pathlib.Path(sys.argv[1])  # CI の画面写真（iphone-light）のフォルダ

def svg(inner, defs=""):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024"><defs>{defs}</defs>{inner}</svg>'
def grad(i, a, b):
    return f'<linearGradient id="{i}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>'
BG = '<rect width="1024" height="1024" fill="url(#%s)"/>'

ICONS = {
 # めくるカード：カンペの束。右下の角がめくれかけている
 "A": svg(BG % "a" +
   '<rect x="272" y="222" width="480" height="300" rx="56" fill="#FFD2B0"/>'
   '<path d="M260 290H764a56 56 0 0 1 56 56V640L660 800H260a56 56 0 0 1-56-56V346a56 56 0 0 1 56-56Z" fill="#FFFFFF"/>'
   '<path d="M820 640H716a56 56 0 0 0-56 56V800Z" fill="#FFB98A"/>'
   '<rect x="292" y="396" width="440" height="76" rx="38" fill="#3A1505"/>'
   '<rect x="292" y="532" width="300" height="76" rx="38" fill="#3A1505"/>', grad("a", "#FF8B3E", "#EE4F16")),
 # 読む行の目印：プロンプターで「いま読む行」を指す三角
 "B": svg(BG % "b" +
   '<rect x="372" y="282" width="400" height="80" rx="40" fill="#6FA3BF"/>'
   '<rect x="372" y="430" width="480" height="164" rx="82" fill="#FFFFFF"/>'
   '<rect x="372" y="662" width="300" height="80" rx="40" fill="#6FA3BF"/>'
   '<path d="M186 436L304 512L186 588Z" fill="#FFC93C" stroke="#FFC93C" stroke-width="44" stroke-linejoin="round"/>', grad("b", "#1C6286", "#0B3148")),
 # 演台と明かり：暗い会場で、手元のカンペだけが明るい
 "C": svg(BG % "c" +
   '<path d="M452 150H572L800 596H224Z" fill="#FFD95A" opacity=".30"/>'
   '<rect x="296" y="330" width="432" height="266" rx="44" fill="#FFF6D6"/>'
   '<rect x="360" y="396" width="304" height="52" rx="26" fill="#17352B"/>'
   '<rect x="360" y="486" width="200" height="52" rx="26" fill="#17352B"/>'
   '<rect x="212" y="596" width="600" height="92" rx="40" fill="#FFC93C"/>'
   '<path d="M356 688H668L628 872H396Z" fill="#D99A1E"/>', grad("c", "#2B6350", "#12291F")),
}
for k, s in ICONS.items():
    (HERE / f"icon-{k}.svg").write_text(s, encoding="utf-8")
NOW = (HERE.parent / "icon/icon-B.svg").read_text(encoding="utf-8")
CSS = """*{box-sizing:border-box;margin:0}body{font-family:'Noto Sans CJK JP',sans-serif;color:#111;background:#ECECEF;width:max-content}
h2{font-size:30px;font-weight:700}p{font-size:21px;line-height:1.55;color:#444}svg{display:block;width:100%;height:100%}"""
def ic(s, px): return f'<div style="width:{px}px;height:{px}px;border-radius:{px*.225}px;overflow:hidden;flex:none">{s}</div>'
rows = [("今", "のっぺりした黒地に、アプリのボタンの写し。<br>リストのアプリに見え、記号も小さい", NOW),
 ("A案：めくるカード", "カンペの束。右下の角がめくれかけている。<br>何のアプリかがいちばん伝わる", ICONS["A"]),
 ("B案：いま読む行", "プロンプターで「ここを読む」と指す三角。<br>小さくしても形がはっきり残る", ICONS["B"]),
 ("C案：演台と明かり", "暗い会場で、手元のカンペだけが明るい。<br>情景はあるが、小さいと細かい", ICONS["C"])]
body = "".join(f'<div style="display:flex;gap:36px;align-items:center;padding:30px 40px;{"border-top:2px solid #D2D2D8" if i else ""}">'
  f'{ic(s,250)}<div style="width:520px"><h2>{t}</h2><p style="margin:8px 0 20px">{d}</p><div style="display:flex;gap:16px">'
  f'<div style="background:#fff;padding:16px;display:flex;gap:18px;align-items:center;border-radius:12px">{ic(s,96)}{ic(s,58)}{ic(s,36)}</div>'
  f'<div style="background:#101014;padding:16px;display:flex;gap:18px;align-items:center;border-radius:12px">{ic(s,96)}{ic(s,58)}</div></div></div></div>'
  for i, (t, d, s) in enumerate(rows))
(HERE / "icons.html").write_text(f"<!doctype html><meta charset=utf-8><style>{CSS}</style><body>{body}", encoding="utf-8")

# ---- 画面 ----
W, H = 402, 874
def now(name):
    b = base64.b64encode((SHOTS / f"{name}.png").read_bytes()).decode()
    return f'<img src="data:image/png;base64,{b}" style="width:{W}px;height:{H}px;display:block">'
def el(x, y, w, h, inner="", st=""): return f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;{st}">{inner}</div>'
def cover(x, y, w, h, c="#fff"): return el(x, y, w, h, "", f"background:{c}")
T = "white-space:nowrap;line-height:1.3;"
def screen(base, extra): return f'<div style="position:relative;width:{W}px;height:{H}px;overflow:hidden;background:#fff">{now(base)}{extra}</div>'

decks = [("春", "春の新作発表会", "24枚・きょう・7枚目から"), ("は", "はじめての家庭菜園 講座", "12枚・きのう"), ("新", "新人研修 1日目", "38枚・12月3日"), ("サ", "サンプル：NoteCue の使い方", "6枚・まだ開いていません")]
lib = cover(0, 178, W, 330)
for i, (m, t, d) in enumerate(decks):
    y = 186 + i * 80
    lib += el(16, y, 80, 45, m, "background:#EBEBEE;border:1px solid #D4D4D9;border-radius:6px;display:flex;align-items:center;justify-content:center;font-weight:700;font-size:20px;color:#5C5C61")
    lib += el(110, y, 240, 24, t, T + "font-weight:700;font-size:16px") + el(110, y + 24, 240, 20, d, T + "font-size:14px;color:#5C5C61")
    lib += el(364, y + 10, 24, 24, "•••", T + "font-size:11px;letter-spacing:1px")
    if i < 3: lib += el(110, y + 62, 276, 1, "", "background:#D4D4D9")
empty = el(226, 64, 176, 60, "", "background:#fff;box-shadow:0 0 10px 10px #fff")
nonote = cover(16, 214, 370, 100) + el(20, 224, 360, 30, "このスライドにノートはありません", T + "font-size:22px;font-weight:500;color:#5C5C61")
sl = cover(0, 124, W, 750) + el(70, 74, 250, 40, "", "background:#fff;box-shadow:0 0 6px 6px #fff") + el(70, 88, 262, 26, "スライド一覧", T + "font-size:17px;font-weight:700;text-align:center")
items = [(1, "表紙", "", 0), (2, "今日お話しすること", "", 0), (3, "これまでの歩み", "", 0), (4, "新しい文字盤", "", 1), (5, "3つの特長", "", 0), (6, "使ってみた声", "非表示（飛ばします）", 0), (7, "価格と発売日", "いま表示中", 2), (8, "予約の受け付け", "", 0), (9, "よくある質問", "ノートなし", 0), (10, "お店の一覧", "", 3)]
for i, (n, t, s, pic) in enumerate(items):
    y = 134 + i * 66; dim = "color:#7A7A80;" if n == 6 else ""
    if n == 7: sl += el(8, y, W - 16, 66, "", "background:#E1E1E6;border-radius:12px")
    sl += el(16, y + (12 if s else 20), 32, 26, str(n), T + dim + "font-weight:700;font-size:18px;text-align:right")
    sl += el(62, y + (12 if s else 20), 220, 26, t, T + dim + f"font-size:18px;{'font-weight:700' if n == 7 else ''}")
    if s: sl += el(62, y + 37, 220, 18, s, T + "font-size:12.5px;" + ("font-weight:700" if n == 7 else "color:#5C5C61"))
    if pic:
        g = {1: '<div style="width:44px"><i></i><i></i><i style="width:30px"></i></div>', 2: '<b style="background:#FF9500;width:34px;height:13px;border-radius:7px"></b>', 3: '<b style="background:#111;width:18px;height:18px;border-radius:3px"></b>'}[pic]
        sl += el(306, y + 10, 80, 46, g, "background:#F3F3F6;border:1px solid #D4D4D9;border-radius:6px;display:flex;align-items:center;justify-content:center")
fit = cover(16, 214, 370, 480)
ps = [("ここで価格を発表。<br>少し間をとってから。", 500), ("税込み 4,800円。<br>発売は 4月12日。", 700), ("会場の反応を見てから<br>予約の話へ進む。", 500), ("先行予約は18時から。<br>必ず言うこと。", 500)]
fit += el(20, 218, 366, 470, "".join(f'<div style="font-weight:{w};margin-bottom:17px">{t}</div>' for t, w in ps), "font-size:35px;line-height:1.4;letter-spacing:-.2px;white-space:nowrap")
pairs = {
 "screens-1": [("S-01", lib, "資料の一覧", "どれも「1」の灰色の箱で見分けにくい。<br>区切り線が箱の途中から始まっている", "頭の1文字を出す（絵があれば絵）。<br>線を文字の頭にそろえ、最後の線は消す"),
               ("S-01-empty", empty, "資料がないとき", "同じ黒いボタンが2つ出ている", "右上を消して、真ん中の1つだけにする")],
 "screens-2": [("S-05", sl, "スライド一覧", "番号が箱と文字で2回出ている。<br>意味のない灰色の箱が並ぶ", "番号は左に1回だけ。<br>絵は、あるスライドにだけ右に出す"),
               ("S-02-nonote", nonote, "ノートがないとき", "題名が2回出ている", "上の題名だけにする")],
 "screens-3": [("S-02", fit, "本文の大きさ（追加の提案）", "いつも同じ大きさなので、下が空く", "「画面に合わせる」を足し、入る範囲で<br>いちばん大きくする")],
}
for name, ps_ in pairs.items():
    h = ""
    for i, (base, ex, title, a, b) in enumerate(ps_):
        phone = lambda s: f'<div style="border-radius:34px;overflow:hidden;border:2px solid #C4C4CB">{s}</div>'
        h += (f'<div style="padding:30px 36px 36px;{"border-left:2px solid #D2D2D8" if i else ""}"><h2 style="margin-bottom:16px">{title}</h2><div style="display:flex;gap:28px">'
              f'<div style="width:406px"><p style="min-height:104px"><strong>今</strong><br>{a}</p>{phone(screen(base, ""))}</div>'
              f'<div style="width:406px"><p style="min-height:104px;color:#111"><strong>直したあと</strong><br>{b}</p>{phone(screen(base, ex))}</div></div></div>')
    (HERE / f"{name}.html").write_text(f'<!doctype html><meta charset=utf-8><style>{CSS}i{{display:block;height:4px;background:#111;margin:4px 0;border-radius:2px}}b{{display:block}}strong{{font-size:23px}}</style><body><div style="display:flex">{h}</div>', encoding="utf-8")
