#!/usr/bin/env python3
"""カンペアプリ デザイン3案（iPhone・カンペ表示画面）のSVGを作る。見本のデータはすべて架空。"""
import os, cairosvg

W, H = 402, 874
FONT = "-apple-system, 'SF Pro Text', 'Hiragino Sans', 'Noto Sans CJK JP', 'Noto Sans JP', sans-serif"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mocks")
os.makedirs(OUT, exist_ok=True)

TOK = {
    "light": dict(bg="#FFFFFF", fg="#000000", sub="#5C5C61", sep="#D4D4D9", thumb="#F0F0F3", bar="#C4C4CA",
                  glass="#EBEBEE", inv="#FFFFFF", done="#8A8A90"),
    "dark": dict(bg="#000000", fg="#FFFFFF", sub="#A9A9B0", sep="#3A3A3D", thumb="#1C1C1E", bar="#4A4A50",
                 glass="#262629", inv="#000000", done="#77777D"),
}
NOTE = ["ここで価格を発表。", "少し間をとってから。", "", "税込み 4,800円。", "発売は 4月12日。", "",
        "会場の反応を見てから", "予約の話へ進む。", "", "先行予約は18時から。", "必ず言うこと。"]


def T(x, y, s, size, fill, weight=400, anchor="start", op=1, bg=None):
    b = f' data-bg="{bg}"' if bg else ""
    return (f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}" opacity="{op}"{b}>{s}</text>')


def status(t):
    f = t["fg"]
    return (f'<rect x="138" y="14" width="126" height="37" rx="18.5" fill="#000000"/>'
            + T(58, 39, "9:41", 17, f, 600, "middle")
            + f'<g fill="{f}"><rect x="318" y="31" width="3" height="5" rx="1"/><rect x="323" y="28" width="3" height="8" rx="1"/>'
              f'<rect x="328" y="25" width="3" height="11" rx="1"/><rect x="333" y="22" width="3" height="14" rx="1"/>'
              f'<rect x="346" y="23" width="26" height="13" rx="4"/></g>')


def home(t):
    return f'<rect x="131" y="861" width="140" height="5" rx="2.5" fill="{t["fg"]}"/>'


def btn(cx, cy, t, icon, primary=False):
    fill = t["fg"] if primary else t["glass"]
    c = t["inv"] if primary else t["fg"]
    g = f'<circle cx="{cx}" cy="{cy}" r="22" fill="{fill}"/>'
    s = f'stroke="{c}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" fill="none"'
    if icon == "x":
        g += f'<path d="M{cx-7} {cy-7} L{cx+7} {cy+7} M{cx+7} {cy-7} L{cx-7} {cy+7}" {s}/>'
    elif icon == "prev":
        g += f'<path d="M{cx+4} {cy-8} L{cx-4} {cy} L{cx+4} {cy+8}" {s}/>'
    elif icon == "next":
        g += f'<path d="M{cx-4} {cy-8} L{cx+4} {cy} L{cx-4} {cy+8}" {s}/>'
    elif icon == "down":
        g += f'<path d="M{cx-8} {cy-4} L{cx} {cy+4} L{cx+8} {cy-4}" {s}/>'
    elif icon == "size":
        g += T(cx - 6, cy + 5, "あ", 11, c, 600, "middle", bg=fill) + T(cx + 6, cy + 7, "あ", 17, c, 600, "middle", bg=fill)
    return g


def thumb(x, y, w, h, t, kind=0, op=1, cur=False):
    k = w / 96
    g = f'<g opacity="{op}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{4*k+1:.1f}" fill="{t["thumb"]}" stroke="{t["sep"]}" stroke-width="1"/>'
    b = t["bar"]
    if kind % 3 == 0:   # 見出し＋大きな数字
        g += f'<rect x="{x+8*k}" y="{y+8*k}" width="{34*k}" height="{5*k}" rx="{2*k}" fill="{b}"/>'
        g += f'<rect x="{x+8*k}" y="{y+22*k}" width="{56*k}" height="{16*k}" rx="{3*k}" fill="{b}"/>'
    elif kind % 3 == 1:  # 写真＋箇条書き
        g += f'<rect x="{x+8*k}" y="{y+8*k}" width="{36*k}" height="{38*k}" rx="{3*k}" fill="{b}"/>'
        for i in range(3):
            g += f'<rect x="{x+52*k}" y="{y+(12+i*11)*k}" width="{(34-i*6)*k}" height="{4*k}" rx="{2*k}" fill="{b}"/>'
    else:               # グラフ
        for i, hh in enumerate([14, 22, 18, 30]):
            g += f'<rect x="{x+(14+i*19)*k}" y="{y+(46-hh)*k}" width="{11*k}" height="{hh*k}" rx="{2*k}" fill="{b}"/>'
    g += "</g>"
    if cur:
        g += f'<rect x="{x-3}" y="{y-3}" width="{w+6}" height="{h+6}" rx="{4*k+4:.1f}" fill="none" stroke="{t["fg"]}" stroke-width="2.5"/>'
    return g


def notes(x, y, size, lh, t, lines=NOTE):
    g = ""
    for ln in lines:
        if ln == "":
            y += lh / 2
            continue
        g += T(x, y, ln, size, t["fg"], 500)
        y += lh
    return g


def wrap(body, t):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" data-bg="{t["bg"]}">'
            f'<rect width="{W}" height="{H}" fill="{t["bg"]}"/>{body}{status(t)}{home(t)}</svg>')


def plan_a(t):
    """めくる：1スライド＝1枚。"""
    g = btn(38, 84, t, "x") + btn(364, 84, t, "size")
    g += T(201, 92, "7 / 24", 22, t["fg"], 700, "middle")
    g += f'<rect x="24" y="118" width="354" height="3" rx="1.5" fill="{t["sep"]}"/><rect x="24" y="118" width="103" height="3" rx="1.5" fill="{t["fg"]}"/>'
    g += thumb(24, 138, 96, 54, t, 0)
    g += T(134, 161, "価格と発売日", 17, t["fg"], 600) + T(134, 183, "経過 12:40", 15, t["sub"], 400)
    g += notes(24, 250, 28, 44, t)
    g += f'<rect x="24" y="762" width="354" height="1" fill="{t["sep"]}"/>'
    g += btn(46, 808, t, "prev") + btn(356, 808, t, "next", True)
    g += T(82, 802, "次　8 予約の受け付け", 15, t["fg"], 600) + T(82, 823, "ご予約は本日18時から。特設…", 15, t["sub"])
    return wrap(g, t)


def plan_b(t):
    """巻物：全スライドのノートが1本につながる。"""
    g = ""
    g += T(24, 150, "以上が新しい文字盤です。", 26, t["done"], 500)
    g += f'<rect x="24" y="178" width="344" height="1" fill="{t["sep"]}"/>'
    g += thumb(24, 196, 64, 36, t, 0) + T(102, 223, "7", 22, t["fg"], 700) + T(124, 222, "価格と発売日", 17, t["fg"], 600)
    g += notes(24, 284, 26, 40, t)
    g += f'<rect x="24" y="652" width="344" height="1" fill="{t["sep"]}"/>'
    g += thumb(24, 670, 64, 36, t, 1) + T(102, 697, "8", 22, t["sub"], 700) + T(124, 696, "予約の受け付け", 17, t["sub"], 600)
    g += T(24, 758, "ご予約は本日18時から。", 26, t["sub"], 500)
    g += T(24, 798, "特設ページで受け付けます。", 26, t["sub"], 500)
    # 位置の目盛り（右端）
    for i in range(24):
        y = 150 + i * 25
        cur = i == 6
        g += f'<rect x="{384 if cur else 388}" y="{y}" width="{12 if cur else 8}" height="{3 if cur else 2}" rx="1" fill="{t["fg"] if cur else t["bar"]}"/>'
    # 上の浮いたバー
    g += f'<rect x="0" y="0" width="{W}" height="112" fill="{t["bg"]}" opacity="0.92"/>'
    g += btn(38, 84, t, "x") + btn(364, 84, t, "size") + T(201, 90, "春の新作発表会", 15, t["fg"], 600, "middle")
    # 下の浮いた部品
    g += f'<linearGradient id="fd{t["inv"][1:]}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{t["bg"]}" stop-opacity="0"/><stop offset="0.45" stop-color="{t["bg"]}"/></linearGradient><rect x="0" y="760" width="{W}" height="114" fill="url(#fd{t["inv"][1:]})"/>'
    g += f'<rect x="24" y="800" width="92" height="44" rx="22" fill="{t["glass"]}"/>' + T(70, 829, "12:40", 17, t["fg"], 600, "middle", bg=t["glass"])
    g += f'<rect x="258" y="800" width="120" height="44" rx="22" fill="{t["fg"]}"/>' + T(305, 828, "次の 8 へ", 15, t["inv"], 600, "middle", bg=t["fg"])
    g += f'<path d="M352 818 L358 824 L364 818" stroke="{t["inv"]}" stroke-width="2.2" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
    return wrap(g, t)


def plan_c(t):
    """進行表：左に全体の流れ、右に今のノート。"""
    g = btn(38, 84, t, "x") + btn(364, 84, t, "size")
    g += T(196, 93, "12:40", 24, t["fg"], 700, "end") + T(202, 92, "/ 20:00", 15, t["sub"], 400)
    g += f'<rect x="24" y="118" width="354" height="3" rx="1.5" fill="{t["sep"]}"/><rect x="24" y="118" width="224" height="3" rx="1.5" fill="{t["fg"]}"/>'
    # 左の流れ
    for i, n in enumerate(range(4, 15)):
        y = 136 + i * 64
        cur = n == 7
        done = n < 7
        c = t["fg"] if cur else (t["done"] if done else t["sub"])
        g += T(46, y + 10, str(n), 12, c, 700 if cur else 500, "middle")
        g += thumb(18, y + 21, 56, 32, t, n, 0.45 if done else 1, cur)
    g += f'<rect x="91" y="132" width="1" height="742" fill="{t["sep"]}"/>'
    # 右のノート
    g += T(108, 164, "7", 22, t["fg"], 700) + T(130, 163, "価格と発売日", 17, t["fg"], 600)
    g += notes(108, 216, 24, 38, t)
    g += f'<rect x="108" y="742" width="270" height="1" fill="{t["sep"]}"/>'
    g += T(108, 770, "次　8 予約の受け付け", 15, t["sub"], 600)
    g += btn(300, 812, t, "prev") + btn(356, 812, t, "next", True)
    return wrap(g, t)


PLANS = [("A", "めくる", "1スライド＝1枚。押してめくる", plan_a),
         ("B", "巻物", "全部のノートが1本につながる", plan_b),
         ("C", "進行表", "左に全体の流れ、右に今のノート", plan_c)]


def board(key, name, desc, fn):
    bw, bh = 402 * 2 + 120, 874 + 170
    g = (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{bw}" height="{bh}" viewBox="0 0 {bw} {bh}">'
         f'<rect width="{bw}" height="{bh}" fill="#E6E6EA"/>'
         + T(40, 62, f"案{key}　{name}", 34, "#000000", 700) + T(40, 98, desc, 20, "#3C3C43", 400))
    for i, m in enumerate(("light", "dark")):
        x = 40 + i * 442
        inner = fn(TOK[m]).replace("<svg ", f'<svg x="{x}" y="130" ', 1)
        g += (f'<clipPath id="c{i}"><rect x="{x}" y="130" width="402" height="874" rx="52"/></clipPath>'
              f'<g clip-path="url(#c{i})">{inner}</g>'
              f'<rect x="{x}" y="130" width="402" height="874" rx="52" fill="none" stroke="#1C1C1E" stroke-width="3"/>')
    return g + "</svg>"


for key, name, desc, fn in PLANS:
    for m in ("light", "dark"):
        p = os.path.join(OUT, f"iphone-S-02-plan{key}-{m}.svg")
        open(p, "w", encoding="utf-8").write(fn(TOK[m]))
    bp = os.path.join(OUT, f"framed-plan{key}.svg")
    open(bp, "w", encoding="utf-8").write(board(key, name, desc, fn))
    cairosvg.svg2png(bytestring=open(bp,encoding='utf-8').read().replace(FONT,'Noto Sans CJK JP').encode(), write_to=os.path.join(OUT, f"plan{key}.png"), scale=2)
print("ok")
