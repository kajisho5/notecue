#!/usr/bin/env python3
"""NoteCue の画面見本（SVG）を作る。A案「めくる」。見本のデータはすべて架空。

使い方:
  python3 design/build.py
  python3 <hig-design-skill>/scripts/export_png.py design/mocks
  python3 <hig-design-skill>/scripts/check_mocks.py design/mocks

色は DESIGN.md の値。システムUI（カメラ・時刻・折り目）の位置は近似。
"""
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent / "mocks"
OUT.mkdir(exist_ok=True)
FONT = "-apple-system, 'SF Pro Text', 'Hiragino Sans', 'Noto Sans JP', 'Noto Sans CJK JP', sans-serif"

THEMES = {
    "light": dict(bg="#FFFFFF", fg="#000000", sub="#5C5C61", sep="#D4D4D9", face="#EBEBEE", gstroke="#DADADF",
                  thumb="#F0F0F3", bar="#C4C4CA", inv="#FFFFFF", off="#7A7A80",
                  warn="#FF9500", warn_fg="#000000", over="#D70015", over_fg="#FFFFFF",
                  gbg="#F2F2F7", cell="#FFFFFF", sheet="#F2F2F7", group="#FFFFFF", pane="#F4F4F6", sel="#E2E2E6",
                  alert="#FFFFFF", abtn="#E9E9EC", dim=0.28),
    "dark": dict(bg="#000000", fg="#FFFFFF", sub="#A9A9B0", sep="#3A3A3D", face="#262629", gstroke="#3A3A3D",
                 thumb="#1C1C1E", bar="#4A4A50", inv="#000000", off="#808086",
                 warn="#FF9F0A", warn_fg="#000000", over="#FF4245", over_fg="#000000",
                 gbg="#000000", cell="#1C1C1E", sheet="#1C1C1E", group="#2C2C2E", pane="#151517", sel="#303034",
                 alert="#2C2C2E", abtn="#3F3F43", dim=0.55),
}

# ---- 架空の見本データ -------------------------------------------------------------
DECK = "春の新作発表会"
TITLES = {1: "表紙", 2: "今日お話しすること", 3: "これまでの歩み", 4: "新しい文字盤", 5: "3つの特長",
          6: "使ってみた声", 7: "価格と発売日", 8: "予約の受け付け", 9: "よくある質問", 10: "お店の一覧",
          11: "保証について", 12: "色は全部で5色", 13: "付属品", 14: "お手入れ", 15: "修理の受け付け", 22: "まとめ",
          23: "質問の時間", 24: "おわりに"}
TOTAL = 24
# (行のリスト, 太字か)
NOTES = {
    1: [(["みなさん、こんにちは。", "本日はお集まりいただき", "ありがとうございます。"], False),
        (["話す前にマイクを確認。"], False)],
    7: [(["ここで価格を発表。", "少し間をとってから。"], False),
        (["税込み 4,800円。", "発売は 4月12日。"], True),
        (["会場の反応を見てから", "予約の話へ進む。"], False),
        (["先行予約は18時から。", "必ず言うこと。"], False)],
    9: [],
    22: [(["今日のまとめ。", "3つの特長をもう一度。"], False),
         (["価格は 4,800円。", "発売は 4月12日。"], True)],
    23: [(["質問を受け付ける。"], False),
         (["時間がなければ", "「あとで個別にどうぞ」", "と案内する。"], False)],
}
PEEK = {2: "今日は3つのことをお話しします。", 8: "ご予約は本日18時から。特設ページで…",
        10: "お近くのお店でも手に取れます。", 23: "ここからは質問の時間です。", 24: "本日はありがとうございました。"}
HIDDEN = {6}
NO_NOTE = {9, 13}
DECKS = [("春の新作発表会", "24枚", "きょう・7枚目から", 0),
         ("はじめての家庭菜園 講座", "12枚", "きのう", 1),
         ("新人研修 1日目", "38枚", "12月3日", 2),
         ("サンプル：NoteCue の使い方", "6枚", "まだ開いていません", 0)]


# ---- 基本の部品 -------------------------------------------------------------------
def tw(s, size):
    return sum(size if ord(c) > 0x2E7F else size * 0.56 for c in s)


def fit(s, size, maxw):
    if tw(s, size) <= maxw:
        return s
    while s and tw(s + "…", size) > maxw:
        s = s[:-1]
    return s + "…"


def T(x, y, s, size, fill, weight=400, anchor="start", bg=None, extra=""):
    b = f' data-bg="{bg}"' if bg else ""
    return (f'<text x="{x:g}" y="{y:g}" font-family="{FONT}" font-size="{size:g}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}"{b}{extra}>{escape(s)}</text>')


def svg(w, h, bg, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'data-bg="{bg}"><rect width="100%" height="100%" fill="{bg}"/>{body}</svg>\n')


def icon(kind, cx, cy, c, sw=2.2):
    s = f'fill="none" stroke="{c}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"'
    if kind == "xmark":
        return f'<path d="M{cx-7} {cy-7}l14 14M{cx+7} {cy-7}l-14 14" {s}/>'
    if kind == "prev":
        return f'<path d="M{cx+4} {cy-8}l-8 8 8 8" {s}/>'
    if kind == "next":
        return f'<path d="M{cx-4} {cy-8}l8 8-8 8" {s}/>'
    if kind == "plus":
        return f'<path d="M{cx-8} {cy}h16M{cx} {cy-8}v16" {s}/>'
    if kind == "more":
        return "".join(f'<circle cx="{cx+d}" cy="{cy}" r="2.2" fill="{c}"/>' for d in (-7, 0, 7))
    if kind == "gear":
        return (f'<circle cx="{cx}" cy="{cy}" r="3.5" {s}/>'
                f'<circle cx="{cx}" cy="{cy}" r="8.5" {s} stroke-dasharray="3.4 3.3"/>')
    if kind == "list":
        return "".join(f'<circle cx="{cx-8}" cy="{cy+d}" r="1.4" fill="{c}"/><path d="M{cx-3} {cy+d}h12" {s}/>'
                       for d in (-6, 0, 6))
    if kind == "play":
        return f'<path d="M{cx-5} {cy-7}l11 7-11 7z" fill="{c}"/>'
    if kind == "warn":
        return (f'<path d="M{cx} {cy-8}l9 16h-18z" {s}/><path d="M{cx} {cy-2}v4" {s}/>'
                f'<circle cx="{cx}" cy="{cy+5.2}" r="0.6" fill="{c}" stroke="{c}"/>')
    if kind == "out":
        return f'<path d="M{cx-6} {cy+6}l12-12M{cx-3} {cy-6}h9v9" {s}/>'
    if kind == "chev":
        return f'<path d="M{cx-3} {cy-6}l6 6-6 6" {s}/>'
    if kind == "size":   # 文字の大きさ（小さい「あ」と大きい「あ」）
        return ""
    if kind == "doc":
        return (f'<path d="M{cx-9} {cy-12}h12l6 6v18h-18z" {s}/><path d="M{cx+3} {cy-12}v6h6" {s}/>'
                f'<path d="M{cx-4} {cy+1}h8M{cx-4} {cy+6}h8" {s}/>')
    return ""


def aa(cx, cy, c, bg):
    """『文字と時間』の記号: 小さい「あ」と大きい「あ」。"""
    return T(cx - 7, cy + 4, "あ", 11, c, 600, "middle", bg) + T(cx + 6, cy + 6, "あ", 17, c, 600, "middle", bg)


def circle_btn(cx, cy, t, kind, primary=False, r=22):
    fill = t["fg"] if primary else t["face"]
    c = t["inv"] if primary else t["fg"]
    st = "" if primary else f' stroke="{t["gstroke"]}"'
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}"{st}/>' + icon(kind, cx, cy, c)


def pill(x, y, w, h, t, label, kind=None, primary=False, size=17, weight=600, fill=None, fg=None,
         disabled=False, trail=None):
    fill = fill or (t["fg"] if primary else t["face"])
    fg = fg or (t["inv"] if primary else t["fg"])
    if disabled:
        fg = t["off"]
    st = "" if (primary or fill not in (t["face"],)) else f' stroke="{t["gstroke"]}"'
    g = f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{h/2:g}" fill="{fill}"{st}/>'
    lw = tw(label, size)
    iw = 26 if kind else 0
    tr = 18 if trail else 0
    start = x + (w - (lw + iw + tr)) / 2
    cy = y + h / 2
    if kind == "aa":
        g += aa(start + 9, cy, fg, fill)
    elif kind:
        g += icon(kind, start + 8, cy, fg)
    g += T(start + iw, cy + size * 0.36, label, size, fg, weight, bg=fill)
    if trail:
        g += icon(trail, start + iw + lw + 12, cy, fg)
    return g


def thumb(x, y, w, h, t, kind=0, cur=False, dim=False):
    k = w / 96
    op = ' opacity="0.45"' if dim else ""
    g = (f'<g{op}><rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{3*k+2:.1f}" fill="{t["thumb"]}" '
         f'stroke="{t["sep"]}"/>')
    b = t["bar"]
    if kind % 3 == 0:
        g += f'<rect x="{x+8*k:g}" y="{y+8*k:g}" width="{34*k:g}" height="{5*k:g}" rx="{2*k:g}" fill="{b}"/>'
        g += f'<rect x="{x+8*k:g}" y="{y+22*k:g}" width="{56*k:g}" height="{16*k:g}" rx="{3*k:g}" fill="{b}"/>'
    elif kind % 3 == 1:
        g += f'<rect x="{x+8*k:g}" y="{y+8*k:g}" width="{36*k:g}" height="{38*k:g}" rx="{3*k:g}" fill="{b}"/>'
        for i in range(3):
            g += (f'<rect x="{x+52*k:g}" y="{y+(12+i*11)*k:g}" width="{(34-i*6)*k:g}" height="{4*k:g}" '
                  f'rx="{2*k:g}" fill="{b}"/>')
    else:
        for i, hh in enumerate([14, 22, 18, 30]):
            g += (f'<rect x="{x+(14+i*19)*k:g}" y="{y+(46-hh)*k:g}" width="{11*k:g}" height="{hh*k:g}" '
                  f'rx="{2*k:g}" fill="{b}"/>')
    g += "</g>"
    if cur:
        g += (f'<rect x="{x-3:g}" y="{y-3:g}" width="{w+6:g}" height="{h+6:g}" rx="{3*k+5:.1f}" fill="none" '
              f'stroke="{t["fg"]}" stroke-width="2.5"/>')
    return g


def status_iphone(w, t):
    f = t["fg"]
    return (f'<rect x="{w/2-63:g}" y="14" width="126" height="37" rx="18.5" fill="#000000"/>'
            + T(58, 39, "9:41", 17, f, 600, "middle")
            + f'<g fill="{f}"><rect x="{w-84}" y="31" width="3" height="5" rx="1"/><rect x="{w-79}" y="28" width="3" '
              f'height="8" rx="1"/><rect x="{w-74}" y="25" width="3" height="11" rx="1"/><rect x="{w-69}" y="22" '
              f'width="3" height="14" rx="1"/><rect x="{w-56}" y="23" width="26" height="13" rx="4"/></g>')


def status_wide(w, t, x0=32):
    f = t["fg"]
    return (T(x0, 34, "9:41", 15, f, 600) + T(x0 + 50, 34, "12月17日（木）", 15, f, 600)
            + f'<rect x="{w-58}" y="22" width="26" height="13" rx="4" fill="{f}"/>')


def home(w, h, t):
    return f'<rect x="{w/2-70:g}" y="{h-13}" width="140" height="5" rx="2.5" fill="{t["fg"]}"/>'


# ---- タイマー ---------------------------------------------------------------------
def timer_spec(t, state):
    """(記号, 文字, 面の色, 文字の色)"""
    if state == "ready":
        return "play", "開始 20:00", t["face"], t["fg"]
    if state == "warn":
        return "warn", "あと少し 1:52", t["warn"], t["warn_fg"]
    if state == "over":
        return "warn", "＋0:35 超過", t["over"], t["over_fg"]
    return None, "残り 7:20", t["face"], t["fg"]


def timer_pill(cx, cy, t, state, h=44, size=17, right=None):
    kind, label, fill, fg = timer_spec(t, state)
    w = tw(label, size) + (26 if kind else 0) + 28
    x = (right - w) if right is not None else cx - w / 2
    return pill(x, cy - h / 2, w, h, t, label, kind, size=size, weight=700, fill=fill, fg=fg), w


def timer_block(cx, y, t, state, bw=56):
    """縦の列に置くタイマー（2行）。"""
    lab, val = {"ready": ("開始", "20:00"), "warn": ("あと少し", "1:52"),
                "over": ("超過", "＋0:35")}.get(state, ("残り", "7:20"))
    _, _, fill, fg = timer_spec(t, state)
    g = f'<rect x="{cx-bw/2:g}" y="{y}" width="{bw}" height="50" rx="14" fill="{fill}"'
    g += f' stroke="{t["gstroke"]}"/>' if fill == t["face"] else "/>"
    g += T(cx, y + 19, lab, 11, fg, 600, "middle", fill) + T(cx, y + 40, val, 15, fg, 700, "middle", fill)
    return g


# ---- カンペ表示の本体（1列） -------------------------------------------------------
def wrap_lines(paras, size, maxw):
    out = []
    for lines, bold in paras:
        chunk = []
        for ln in lines:
            toks, run = [], ""
            for ch in ln:
                if ord(ch) > 0x2E7F or ch == " ":
                    if run:
                        toks.append(run)
                        run = ""
                    toks.append(ch)
                else:
                    run += ch
            if run:
                toks.append(run)
            # 句読点と「円」などの単位は前の語から離さない
            merged = []
            for tk_ in toks:
                if merged and (tk_ in "。、」）" or (tk_ in "円分時日月枚" and merged[-1][-1].isdigit())):
                    merged[-1] += tk_
                else:
                    merged.append(tk_)
            cur = ""
            for tk_ in merged:
                if cur and tw(cur + tk_, size) > maxw:
                    chunk.append(cur.rstrip())
                    cur = tk_.lstrip()
                else:
                    cur += tk_
            chunk.append(cur)
        out.append((chunk, bold))
    return out


_gid = [0]


def notes_block(x, y, maxw, size, lh, t, paras, maxy, gap=None, bg=None):
    """本文を描く。maxy を超える分は描かず、下端をぼかして「続きがある」ことを示す。"""
    gap = lh * 0.48 if gap is None else gap
    bg = bg or t["bg"]
    g, cut = '<g data-fold-ok="1">', False
    for chunk, bold in wrap_lines(paras, size, maxw):
        for ln in chunk:
            if y > maxy:
                cut = True
                break
            g += T(x, y, ln, size, t["fg"], 700 if bold else 500, bg=bg)
            y += lh
        if cut:
            break
        y += gap
    g += "</g>"
    if cut:
        _gid[0] += 1
        gid = f"fade{_gid[0]}"
        g += (f'<linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{bg}" '
              f'stop-opacity="0"/><stop offset="1" stop-color="{bg}"/></linearGradient>'
              f'<path d="M{x-4:g} {maxy-lh*1.2:g}h{maxw+8:g}v{lh*1.5:g}h-{maxw+8:g}z" fill="url(#{gid})"/>')
        hy = maxy + lh * 0.3 - 4
        g += T(x + maxw, hy, "続きは下へ", 13, t["sub"], 600, "end", bg=bg)
        g += (f'<path d="M{x+maxw-78:g} {hy-8:g}l4 4 4-4" fill="none" stroke="{t["sub"]}" stroke-width="1.8" '
              f'stroke-linecap="round" stroke-linejoin="round"/>')
    return g


def badge(x, y, w, t, n, *, tk=1.0, list_btn=False, right_w=0, bg=None):
    """今のスライドの目印: 小さな絵・番号・題名。"""
    bg = bg or t["bg"]
    tw_, th_ = 96 * tk, 54 * tk
    g = thumb(x, y, tw_, th_, t, n)
    tx = x + tw_ + 14
    avail = w - tw_ - 14 - right_w - (88 if list_btn else 0)
    g += T(tx, y + 21 * tk, f"{n} / {TOTAL}", 20 * tk, t["fg"], 700, bg=bg)
    g += T(tx, y + 21 * tk + 25 * tk, fit(TITLES[n], 17 * tk, avail), 17 * tk, t["fg"], 600, bg=bg)
    if list_btn:
        g += pill(x + w - 80, y + (th_ - 44) / 2, 80, 44, t, "一覧", "list", size=15)
    return g


def progress(x, y, w, t, n):
    return (f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="3" rx="1.5" fill="{t["sep"]}"/>'
            f'<rect x="{x:g}" y="{y:g}" width="{w*n/TOTAL:g}" height="3" rx="1.5" fill="{t["fg"]}"/>')


def peek(x, y, w, t, n, bg=None):
    """次のスライドの出だし。最後のスライドでは「これが最後のスライドです」。"""
    bg = bg or t["bg"]
    if n >= TOTAL:
        return T(x, y + 14, "これが最後のスライドです", 15, t["sub"], 600, bg=bg)
    nx = n + 1
    return (T(x, y + 4, fit(f"次　{nx} {TITLES[nx]}", 15, w), 15, t["fg"], 600, bg=bg)
            + T(x, y + 26, fit(PEEK.get(nx, ""), 15, w), 15, t["sub"], 400, bg=bg))


def turn_buttons(x, y, w, h, t, n, prev_w=112, size=20, gap=12):
    g = pill(x, y, prev_w, h, t, "前へ", "prev", size=size, disabled=(n == 1))
    if n == 1:
        g = g.replace(f'stroke="{t["fg"]}" stroke-width="2.2"', f'stroke="{t["off"]}" stroke-width="2.2"')
    g += pill(x + prev_w + gap, y, w - prev_w - gap, h, t, "次へ", primary=True, size=size, trail="next")
    return g


def note_area(x, y, w, maxy, t, n, size, lh, bg=None):
    bg = bg or t["bg"]
    if not NOTES.get(n):
        g = T(x, y, fit(TITLES[n], size, w), size, t["fg"], 700, bg=bg)
        msg = "このスライドにノートはありません"
        ms = 17 if tw(msg, 17) <= w else 15
        g += T(x, y + lh, msg, ms, t["sub"], 500, bg=bg)
        g += T(x, y + lh + 26, "題名だけを表示しています。", ms, t["sub"], 400, bg=bg)
        return g
    return notes_block(x, y, w, size, lh, t, NOTES[n], maxy, bg=bg)


def prompter_col(x, w, top, bottom, t, n, *, size=28, lh=42, list_btn=True, tk=1.0, btn_h=56, right_w=0):
    """1列のカンペ表示。top から bottom の間に、進み具合・目印・本文・次・ボタンを置く。"""
    g = progress(x, top, w, t, n)
    g += badge(x, top + 18, w, t, n, tk=tk, list_btn=list_btn, right_w=right_w)
    by = bottom - btn_h
    sep_y = by - 66
    g += note_area(x, top + 18 + 54 * tk + size + 32, w, sep_y - 22, t, n, size, lh)
    g += f'<rect x="{x:g}" y="{sep_y:g}" width="{w:g}" height="1" fill="{t["sep"]}"/>'
    g += peek(x, sep_y + 22, w, t, n)
    g += turn_buttons(x, by, w, btn_h, t, n)
    return g


# ---- iPhone ----------------------------------------------------------------------
W, H = 402, 874


def top_bar_prompter(w, t, state, x0=16):
    g = circle_btn(x0 + 22, 84, t, "xmark")
    rx = w - 16 - 126
    pg, _ = timer_pill((x0 + 44 + rx) / 2, 84, t, state)   # ×と右のボタンの間の中央
    g += pg
    g += pill(rx, 62, 126, 44, t, "文字と時間", "aa", size=15)
    return g


def iphone_prompter(theme, n=7, state="run"):
    t = THEMES[theme]
    g = status_iphone(W, t) + top_bar_prompter(W, t, state)
    g += prompter_col(24, W - 48, 118, H - 36, t, n)
    return svg(W, H, t["bg"], g + home(W, H, t))


def iphone_ax5(theme):
    """最大の文字サイズ（AX5）: Title 1 58pt・Headline 53pt・Subhead 49pt（HIG の表）。
    絵と「次」の出だしは消し、番号・題名・本文を縦に積む。上のバーは大きくしない。"""
    t = THEMES[theme]
    g = status_iphone(W, t) + top_bar_prompter(W, t, "run")
    g += progress(24, 118, W - 48, t, 7)
    g += T(24, 182, "7 / 24", 53, t["fg"], 700)
    g += pill(W - 24 - 80, 142, 80, 44, t, "一覧", "list", size=15)
    g += T(24, 246, "価格と発売日", 53, t["fg"], 600)
    g += notes_block(24, 336, W - 48, 58, 70, t, NOTES[7], 720, gap=24)
    g += turn_buttons(24, 752, W - 48, 86, t, 7, prev_w=150, size=40, gap=10)
    return svg(W, H, t["bg"], g + home(W, H, t))


def lib_top(w, t, x0=16, right=None, y=62, busy=False):
    """busy: 取り込み中。「パワポを選ぶ」は押せない見た目（灰色の面と文字）にする。"""
    right = w - 16 if right is None else right
    g = pill(x0, y, 92, 44, t, "設定", "gear", size=15)
    g += pill(right - 164, y, 164, 44, t, "パワポを選ぶ", "plus", primary=not busy, size=15, disabled=busy)
    return g


def deck_row(x, y, w, t, d, bg=None, tk=1.0):
    bg = bg or t["bg"]
    name, count, when, kind = d
    th = 45 * tk
    g = thumb(x, y + (84 * tk - th) / 2, 80 * tk, th, t, kind)
    tx = x + 80 * tk + 14
    g += T(tx, y + 36 * tk, fit(name, 17, w - (tx - x) - 48), 17, t["fg"], 600, bg=bg)
    g += T(tx, y + 36 * tk + 23, fit(f"{count}・{when}", 15, w - (tx - x) - 48), 15, t["sub"], 400, bg=bg)
    g += icon("more", x + w - 20, y + 42 * tk, t["fg"])
    return g


def iphone_library(theme, state=None):
    t = THEMES[theme]
    g = status_iphone(W, t) + lib_top(W, t, busy=(state == "loading")) + T(20, 152, "資料", 34, t["fg"], 700)
    y = 176
    if state == "loading":
        g += (f'<rect x="20" y="{y+19.5}" width="80" height="45" rx="5" fill="{t["thumb"]}" stroke="{t["sep"]}"/>'
              + T(114, y + 30, fit("秋の文化祭 説明会.pptx", 17, 160), 17, t["fg"], 600)
              + T(114, y + 52, "12 / 30枚を取り出し中", 13, t["sub"], 400)
              + f'<rect x="114" y="{y+62}" width="160" height="4" rx="2" fill="{t["sep"]}"/>'
              + f'<rect x="114" y="{y+62}" width="64" height="4" rx="2" fill="{t["fg"]}"/>'
              + pill(W - 20 - 92, y + 20, 92, 44, t, "やめる", size=15)
              + f'<rect x="20" y="{y+83.5}" width="{W-40}" height="0.5" fill="{t["sep"]}"/>')
        y += 84
    for i, d in enumerate(DECKS):
        g += deck_row(20, y, W - 40, t, d)
        if i < len(DECKS) - 1:
            g += f'<rect x="114" y="{y+83.5}" width="{W-134}" height="0.5" fill="{t["sep"]}"/>'
        y += 84
    g += home(W, H, t)
    if state == "error":
        g += alert(W, H, t, "このファイルは開けません",
                   ["パスワードで保護されています。", "パワポでパスワードを外して", "保存し直してから、もう一度", "選んでください。"],
                   [("別のファイルを選ぶ", "primary"), ("閉じる", "normal")])
    if state == "delete":
        g += alert(W, H, t, ["「新人研修 1日目」を", "削除しますか？"],
                   ["NoteCue の中の資料だけを消します。", "元のパワポのファイルは消えません。"],
                   [("削除", "destructive"), ("キャンセル", "normal")])
    if state == "rename":   # キーボードが出ても、入力欄とボタンが隠れない位置に出る
        g += alert(W, H, t, "資料の名前", ["一覧に出る名前を変えます。"],
                   [("変更", "primary"), ("キャンセル", "normal")], field="新人研修 1日目", cy=300)
        kb = "#D1D3D9" if t["bg"] == "#FFFFFF" else "#2C2C2E"
        g += f'<rect x="0" y="{H-320}" width="{W}" height="320" fill="{kb}"/>'
        g += T(W / 2, H - 170, "（システムのキーボード）", 15, t["fg"], 400, "middle", bg=kb)
    return svg(W, H, t["bg"], g)


def alert(w, h, t, title, body, buttons, aw=310, field=None, cy=None):
    bg = t["alert"]
    tl = [title] if isinstance(title, str) else title
    ah = 30 + 24 * len(tl) + len(body) * 22 + 20 + len(buttons) * 56 + 14 + (58 if field else 0)
    x, y = (w - aw) / 2, ((cy or h / 2) - ah / 2)
    g = f'<rect width="{w}" height="{h}" fill="#000000" fill-opacity="{t["dim"]}"/>'
    g += f'<rect x="{x:g}" y="{y:g}" width="{aw}" height="{ah}" rx="34" fill="{bg}"/>'
    for i, ln in enumerate(tl):
        g += T(x + 24, y + 44 + i * 24, ln, 17, t["fg"], 700, bg=bg)
    yy = y + 50 + 24 * len(tl)
    for ln in body:
        g += T(x + 24, yy, ln, 15, t["fg"], 400, bg=bg)
        yy += 22
    yy += 8
    if field:   # 入力欄（名前の変更）。枠の中に今の名前とカーソル
        g += f'<rect x="{x+16:g}" y="{yy-6:g}" width="{aw-32}" height="46" rx="14" fill="{t["abtn"]}"/>'
        g += T(x + 30, yy + 23, field, 17, t["fg"], 400, bg=t["abtn"])
        g += f'<rect x="{x+32+tw(field,17):g}" y="{yy+6:g}" width="2" height="22" fill="{t["fg"]}"/>'
        yy += 58
    for label, role in buttons:
        if role == "primary":
            g += pill(x + 16, yy, aw - 32, 48, t, label, primary=True)
        elif role == "destructive":
            red = "#D70015" if t["bg"] == "#FFFFFF" else "#FF6961"
            g += pill(x + 16, yy, aw - 32, 48, t, label, fill=t["abtn"], fg=red)
        else:
            g += pill(x + 16, yy, aw - 32, 48, t, label, fill=t["abtn"], fg=t["fg"])
        yy += 56
    return g


def iphone_empty(theme):
    t = THEMES[theme]
    g = status_iphone(W, t) + lib_top(W, t) + T(20, 152, "資料", 34, t["fg"], 700)
    cx = W / 2
    g += f'<g transform="translate({cx},330) scale(2.2)">{icon("doc", 0, 0, t["sub"], 1.6)}</g>'
    g += T(cx, 420, "まだ資料がありません", 22, t["fg"], 700, "middle")
    g += T(cx, 454, "パワポ（.pptx）のファイルを選ぶと、", 15, t["sub"], 400, "middle")
    g += T(cx, 476, "発表者ノートを大きな文字で読めます。", 15, t["sub"], 400, "middle")
    g += pill(cx - 130, 512, 260, 54, t, "パワポを選ぶ", "plus", primary=True)
    g += pill(cx - 130, 578, 260, 54, t, "サンプルで試す")
    return svg(W, H, t["bg"], g + home(W, H, t))


def sheet_frame(w, h, t, sy, title, floating=False):
    bg = t["sheet"]
    if floating:
        g = (f'<rect x="8" y="{sy}" width="{w-16}" height="{h-sy-8}" rx="38" fill="{bg}" stroke="{t["gstroke"]}"/>'
             f'<rect x="{w/2-18:g}" y="{sy+7}" width="36" height="5" rx="2.5" fill="{t["bar"]}"/>')
        x0 = 8
    else:
        g = f'<path d="M0 {sy+38}a38 38 0 0 1 38 -38h{w-76}a38 38 0 0 1 38 38v{h-sy-38}h-{w}z" fill="{bg}"/>'
        x0 = 0
    cy = sy + (50 if floating else 46)
    g += f'<circle cx="{x0+38}" cy="{cy}" r="22" fill="{t["group"]}"/>' + icon("xmark", x0 + 38, cy, t["fg"])
    g += T(w / 2, cy + 6, title, 17, t["fg"], 600, "middle", bg=bg)
    return g, cy


def iphone_display_sheet(theme):
    """S-03 文字と時間: 中間の高さのシート。後ろのカンペが見えたまま、変えた結果をすぐ確かめられる。"""
    t = THEMES[theme]
    g = status_iphone(W, t) + top_bar_prompter(W, t, "run")
    g += progress(24, 118, W - 48, t, 7) + badge(24, 136, W - 48, t, 7, list_btn=True)
    sy = 436
    g += notes_block(24, 250, W - 48, 28, 42, t, NOTES[7], sy - 34)
    sg, cy = sheet_frame(W, H, t, sy, "文字と時間", floating=True)
    g += sg
    gb, sb = t["group"], t["sheet"]
    x, w = 24, W - 48
    # 文字の大きさ
    y = cy + 40
    g += f'<rect x="{x}" y="{y}" width="{w}" height="176" rx="22" fill="{gb}"/>'
    g += T(x + 18, y + 32, "文字の大きさ", 17, t["fg"], 400, bg=gb)
    g += T(x + w - 18, y + 32, "ふつう", 17, t["sub"], 400, "end", bg=gb)
    sx0, sx1, sy_ = x + 50, x + w - 56, y + 62
    g += T(x + 26, sy_ + 5, "あ", 13, t["fg"], 600, "middle", gb) + T(x + w - 30, sy_ + 9, "あ", 24, t["fg"], 600, "middle", gb)
    g += f'<rect x="{sx0}" y="{sy_-2}" width="{sx1-sx0}" height="4" rx="2" fill="{t["sep"]}"/>'
    kx = sx0 + (sx1 - sx0) * 0.4
    g += f'<rect x="{sx0}" y="{sy_-2}" width="{kx-sx0:g}" height="4" rx="2" fill="{t["fg"]}"/>'
    g += f'<circle cx="{kx:g}" cy="{sy_}" r="13" fill="#FFFFFF" stroke="{t["bar"]}"/>'
    g += f'<rect x="{x+18}" y="{y+88}" width="{w-18}" height="0.5" fill="{t["sep"]}"/>'
    # 行間
    g += T(x + 18, y + 120, "行の間隔", 17, t["fg"], 400, bg=gb)
    segx, segw = x + w - 18 - 204, 204
    g += f'<rect x="{segx}" y="{y+97}" width="{segw}" height="36" rx="18" fill="{sb}"/>'
    for i, lab in enumerate(("せまい", "ふつう", "ひろい")):
        cxs = segx + segw * (i + 0.5) / 3
        on = i == 1
        sbg = t["fg"] if on else sb
        if on:
            g += f'<rect x="{segx+segw/3+2:g}" y="{y+99}" width="{segw/3-4:g}" height="32" rx="16" fill="{sbg}"/>'
        g += T(cxs, y + 120, lab, 15, t["inv"] if on else t["fg"], 600, "middle", bg=sbg)
    g += f'<rect x="{x+18}" y="{y+141}" width="{w-18}" height="0.5" fill="{t["sep"]}"/>'
    g += T(x + 18, y + 165, "iPhone の文字サイズ設定にも合わせます", 13, t["sub"], 400, bg=gb)
    # 持ち時間・非表示
    y2 = y + 190
    g += f'<rect x="{x}" y="{y2}" width="{w}" height="112" rx="22" fill="{gb}"/>'
    g += T(x + 18, y2 + 35, "持ち時間", 17, t["fg"], 400, bg=gb)
    stx = x + w - 14 - 96
    g += T(stx - 12, y2 + 35, "20分", 17, t["fg"], 600, "end", bg=gb)
    g += f'<rect x="{stx}" y="{y2+10}" width="96" height="36" rx="18" fill="{sb}"/>'
    g += f'<path d="M{stx+17} {y2+28}h14M{stx+65} {y2+28}h14M{stx+72} {y2+21}v14" stroke="{t["fg"]}" stroke-width="2.2" stroke-linecap="round"/>'
    g += f'<rect x="{stx+47.5}" y="{y2+18}" width="1" height="20" fill="{t["bar"]}"/>'
    g += f'<rect x="{x+18}" y="{y2+56}" width="{w-18}" height="0.5" fill="{t["sep"]}"/>'
    g += T(x + 18, y2 + 91, "非表示のスライドを飛ばす", 17, t["fg"], 400, bg=gb)
    swx = x + w - 14 - 52
    g += f'<rect x="{swx}" y="{y2+69}" width="52" height="31" rx="15.5" fill="{t["fg"]}"/>'
    g += f'<circle cx="{swx+36.5}" cy="{y2+84.5}" r="13" fill="{t["inv"]}"/>'
    g += f'<path d="M{swx+12} {y2+79}v11" stroke="{t["inv"]}" stroke-width="2" stroke-linecap="round"/>'
    return svg(W, H, t["bg"], g + home(W, H, t))


def slide_rows(x, y, w, t, bg, rows, cur, rh=64, maxy=10**6, tk=1.0):
    g = '<g data-fold-ok="1">'
    for n in rows:
        if y + rh > maxy:
            break
        rbg = t["sel"] if n == cur else bg
        if n == cur:
            g += f'<rect x="{x:g}" y="{y+3:g}" width="{w:g}" height="{rh-6:g}" rx="16" fill="{rbg}"/>'
        hid = n in HIDDEN
        g += thumb(x + 12, y + (rh - 36 * tk) / 2, 64 * tk, 36 * tk, t, n, dim=hid)
        tx = x + 12 + 64 * tk + 12
        col = t["sub"] if hid else t["fg"]
        g += T(tx, y + rh / 2 - 3, str(n), 17, col, 700, bg=rbg)
        nx = tx + (30 if n >= 10 else 20)
        g += T(nx, y + rh / 2 - 3, fit(TITLES.get(n, f"スライド {n}"), 17, x + w - nx - 10), 17, col, 600 if n == cur else 400, bg=rbg)
        tag = "いま表示中" if n == cur else "非表示（飛ばします）" if hid else "ノートなし" if n in NO_NOTE else ""
        if tag:
            g += T(tx, y + rh / 2 + 17, fit(tag, 13, x + w - tx - 8), 13, t["fg"] if n == cur else t["sub"], 600 if n == cur else 400, bg=rbg)
        y += rh
    return g + "</g>"


def iphone_slide_list(theme):
    t = THEMES[theme]
    g = status_iphone(W, t) + f'<rect width="{W}" height="{H}" fill="#000000" fill-opacity="{t["dim"]}"/>'
    sg, cy = sheet_frame(W, H, t, 56, "スライド一覧")
    g += sg
    g += slide_rows(12, cy + 34, W - 24, t, t["sheet"], range(1, 13), 7, maxy=H - 20)
    return svg(W, H, t["bg"], g + home(W, H, t))


def iphone_settings(theme):
    t = THEMES[theme]
    bg, cell = t["gbg"], t["cell"]
    g = status_iphone(W, t)
    g += f'<circle cx="38" cy="84" r="22" fill="{cell}" stroke="{t["gstroke"]}"/>' + icon("prev", 37, 84, t["fg"])
    g += T(20, 152, "設定", 34, t["fg"], 700)
    rows1 = [("使い方", "chev", None), ("サンプルの資料を開く", None, None)]
    rows2 = [("プライバシーポリシー", "out", None), ("ライセンス表示", "chev", None), ("バージョン", None, "1.0.0")]
    y = 180
    for rows in (rows1, rows2):
        g += f'<rect x="16" y="{y}" width="{W-32}" height="{len(rows)*52}" rx="24" fill="{cell}"/>'
        for i, (lab, ic, val) in enumerate(rows):
            ry = y + i * 52
            g += T(36, ry + 32, lab, 17, t["fg"], 400, bg=cell)
            if ic:
                g += icon(ic, W - 40, ry + 26, t["sub"], 2)
            if val:
                g += T(W - 36, ry + 32, val, 17, t["sub"], 400, "end", bg=cell)
            if i < len(rows) - 1:
                g += f'<rect x="36" y="{ry+51.5}" width="{W-52}" height="0.5" fill="{t["sep"]}"/>'
        y += len(rows) * 52 + 28
    g += T(36, y, "NoteCue は、取り込んだ資料を", 13, t["sub"], 400)
    g += T(36, y + 19, "この iPhone の外へ送りません。", 13, t["sub"], 400)
    return svg(W, H, bg, g + home(W, H, t))


# ---- iPhone Duo 外側 -------------------------------------------------------------
COL = 72  # 後端の縦の列（カメラ・時刻・操作）。幅は近似


def col_btn(cx, cy, t, kind, label, primary=False):
    g = circle_btn(cx, cy, t, kind if kind != "aa" else "none", primary)
    if kind == "aa":
        g += aa(cx, cy, t["fg"], t["face"])
    return g + T(cx, cy + 37, label, 11, t["fg"], 600, "middle")


def duo_col_system(w, t):
    cx = w - COL / 2
    return f'<circle cx="{cx}" cy="34" r="16" fill="#000000"/>' + T(cx, 76, "9:41", 13, t["fg"], 600, "middle")


def duo_outer_prompter(theme, n=7, state="run"):
    t = THEMES[theme]
    w, h = 466, 678
    cx = w - COL / 2
    g = duo_col_system(w, t)
    g += col_btn(cx, 118, t, "xmark", "閉じる") + col_btn(cx, 194, t, "list", "一覧")
    g += col_btn(cx, 270, t, "aa", "文字と時間") + timer_block(cx, 330, t, state)
    g += prompter_col(24, w - COL - 36, 28, h - 30, t, n, list_btn=False)
    return svg(w, h, t["bg"], g + home(w - COL, h, t))


def duo_outer_library(theme):
    t = THEMES[theme]
    w, h = 466, 678
    cw = w - COL
    g = duo_col_system(w, t)
    g += lib_top(cw, t, right=cw - 4, y=20)
    g += T(20, 112, "資料", 34, t["fg"], 700)
    y = 136
    for i, d in enumerate(DECKS):
        g += deck_row(20, y, cw - 20, t, d)
        if i < len(DECKS) - 1:
            g += f'<rect x="114" y="{y+83.5}" width="{cw-114}" height="0.5" fill="{t["sep"]}"/>'
        y += 84
    return svg(w, h, t["bg"], g + home(cw, h, t))


def duo_outer_landscape(theme, n=7, state="run"):
    """外側の横向き（縦が短い）: 左に目印と「前へ」、右に本文と「次へ」。"""
    t = THEMES[theme]
    w, h = 678, 466
    cx = w - COL / 2
    cw = w - COL
    g = duo_col_system(w, t)
    g += col_btn(cx, 118, t, "xmark", "閉じる") + col_btn(cx, 194, t, "list", "一覧")
    g += col_btn(cx, 270, t, "aa", "文字と時間") + timer_block(cx, 330, t, state)
    lx, lw = 24, 196
    rx = lx + lw + 24
    rw = cw - rx - 12
    g += progress(lx, 22, cw - 36, t, n)
    g += thumb(lx, 44, 96, 54, t, n)
    g += T(lx, 130, f"{n} / {TOTAL}", 20, t["fg"], 700) + T(lx, 156, fit(TITLES[n], 17, lw), 17, t["fg"], 600)
    g += f'<rect x="{lx}" y="318" width="{lw}" height="1" fill="{t["sep"]}"/>'
    g += peek(lx, 340, lw, t, n)
    g += pill(lx, 392, lw, 52, t, "前へ", "prev", size=20)
    g += notes_block(rx, 72, rw, 28, 42, t, NOTES[n], 360)
    g += pill(rx, 392, rw, 52, t, "次へ", primary=True, size=20, trail="next")
    return svg(w, h, t["bg"], g)


# ---- 2列（iPad・iPhone Duo 内側） --------------------------------------------------
def list_pane(x, y, w, h, t, cur, rows, rh=64, top_close=True, wc=False):
    bg = t["pane"]
    g = f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="26" fill="{bg}"/>'
    bx = x + 34
    if wc:  # ウィンドウの3つの丸（近似）の後ろに閉じるボタン
        for k, c in enumerate(("#FF5F57", "#FEBC2E", "#28C840")):
            g += f'<circle cx="{x+24+k*20}" cy="{y+34}" r="6" fill="{c}"/>'
        bx = x + 110
    g += f'<circle cx="{bx}" cy="{y+34}" r="22" fill="{t["sel"]}"/>' + icon("xmark", bx, y + 34, t["fg"])
    g += T(bx + 34, y + 40, fit(DECK, 17, x + w - bx - 46), 17, t["fg"], 600, bg=bg)
    g += slide_rows(x + 8, y + 68, w - 16, t, bg, rows, cur, rh=rh, maxy=y + h - 8)
    return g


def detail_pane(x, w, top, bottom, t, n, state, *, size, lh, tk, btn_h, btn_w=(150, 280), timer=True, maxw=None):
    """2列のときの右側。ボタンは右下に寄せ、左に「次」の出だしを置く。"""
    g = progress(x, top, w, t, n)
    by = top + 18
    rw = 0
    if timer:
        pg, pw = timer_pill(0, by + 27 * tk, t, state, right=x + w)
        g += pg
        rw = pw + 16
    g += badge(x, by, w, t, n, tk=tk, right_w=rw)
    yb = bottom - btn_h
    sep_y = yb - 24
    tw_ = min(w, maxw or w)
    g += note_area(x, by + 54 * tk + size + 36, tw_, sep_y - 24, t, n, size, lh)
    g += f'<rect x="{x:g}" y="{sep_y:g}" width="{w:g}" height="1" fill="{t["sep"]}"/>'
    pw_, nw_ = btn_w
    bx = x + w - pw_ - nw_ - 12
    g += peek(x, yb + btn_h / 2 - 12, bx - x - 24, t, n)
    g += pill(bx, yb, pw_, btn_h, t, "前へ", "prev", size=20, disabled=(n == 1))
    g += pill(bx + pw_ + 12, yb, nw_, btn_h, t, "次へ", primary=True, size=20, trail="next")
    return g


def duo_inner_landscape(theme, folded=False, n=7, state="run"):
    """内側の横向き。開いた状態は一覧が狭く、半分折ると折り目（中央）を境に左右均等。"""
    t = THEMES[theme]
    w, h = 951, 669
    cx = w - COL / 2
    band = 13
    lw = (w / 2 - band - 8) if folded else 300
    dx = (w / 2 + band + 12) if folded else 8 + lw + 24
    dw = w - COL - dx - 8
    g = T(cx, 34, "9:41", 13, t["fg"], 600, "middle")
    g += col_btn(cx, 84, t, "aa", "文字と時間") + timer_block(cx, 146, t, state)
    g += list_pane(8, 8, lw, h - 16, t, n, range(3, 13))
    if folded:   # 幅が半分になるので、iPhone と同じ縦積み（「次」の出だしをボタンの上に）
        g += prompter_col(dx, dw, 28, h - 26, t, n, list_btn=False)
    else:
        g += detail_pane(dx, dw, 28, h - 26, t, n, state, size=28, lh=42, tk=1.0, btn_h=56,
                         btn_w=(120, 200), timer=False)
    return svg(w, h, t["bg"], g)


def duo_inner_portrait(theme, n=7, state="run"):
    """内側の縦向き: バーは通常どおり上。左に一覧、右にカンペ。"""
    t = THEMES[theme]
    w, h = 669, 951
    g = status_wide(w, t, 28)
    g += list_pane(8, 48, 270, h - 56, t, n, range(1, 14))
    dx = 302
    dw = w - dx - 20
    g += pill(dx + dw - 126, 54, 126, 44, t, "文字と時間", "aa", size=15)
    pg, _ = timer_pill(0, 76, t, state, right=dx + dw - 138)
    g += pg
    g += prompter_col(dx, dw, 116, h - 30, t, n, list_btn=False)
    return svg(w, h, t["bg"], g)


def grid_library(w, h, t, x0, x1, top, mid_gap, tk=1.0, right=None, wide_status=True):
    """広い画面の資料の一覧: 2列。左右の列は画面の中央で分ける（半分折っても同じ）。"""
    colw = (x1 - x0 - mid_gap) / 2
    g = ""
    rh = 84 * tk
    for i, d in enumerate(DECKS):
        cx_ = x0 + (i % 2) * (colw + mid_gap)
        y = top + (i // 2) * rh
        g += deck_row(cx_, y, colw, t, d, tk=tk)
        g += f'<rect x="{cx_:g}" y="{y+rh-0.5:g}" width="{colw:g}" height="0.5" fill="{t["sep"]}"/>'
    return g


def duo_inner_library(theme, folded=False):
    t = THEMES[theme]
    w, h = 951, 669
    cx = w - COL / 2
    cw = w - COL
    g = T(cx, 34, "9:41", 13, t["fg"], 600, "middle")
    g += lib_top(cw, t, x0=20, right=cw - 4, y=20)
    g += T(24, 112, "資料", 34, t["fg"], 700)
    # 左右の列を画面の中央（x = w/2）で分ける。折り目の帯（±13pt）には何も置かない
    half = w / 2
    colw = half - 24 - 20
    for i, d in enumerate(DECKS):
        x = 24 if i % 2 == 0 else half + 20
        cwid = colw if i % 2 == 0 else cw - (half + 20) - 8
        y = 136 + (i // 2) * 84
        g += deck_row(x, y, cwid, t, d)
        g += f'<rect x="{x:g}" y="{y+83.5}" width="{cwid:g}" height="0.5" fill="{t["sep"]}"/>'
    return svg(w, h, t["bg"], g)


def ipad_prompter(theme, portrait=False, n=7, state="run"):
    t = THEMES[theme]
    w, h = (1032, 1376) if portrait else (1376, 1032)
    lw = 300 if portrait else 320
    g = status_wide(w, t)
    g += list_pane(12, 52, lw, h - 64, t, n, range(1, 16), rh=64)
    dx = 12 + lw + 36
    dw = w - dx - 36
    g += pill(dx + dw - 126, 58, 126, 44, t, "文字と時間", "aa", size=15)
    pg, _ = timer_pill(0, 80, t, state, right=dx + dw - 138)
    g += pg
    g += detail_pane(dx, dw, 122, h - 40, t, n, state, size=44, lh=64, tk=1.5, btn_h=64,
                     btn_w=(150, 240) if portrait else (160, 300), maxw=900, timer=False)
    return svg(w, h, t["bg"], g)


def ipad_library(theme):
    t = THEMES[theme]
    w, h = 1376, 1032
    g = status_wide(w, t)
    g += pill(32, 58, 92, 44, t, "設定", "gear", size=15)
    g += pill(w - 32 - 164, 58, 164, 44, t, "パワポを選ぶ", "plus", primary=True, size=15)
    g += T(36, 160, "資料", 34, t["fg"], 700)
    g += grid_library(w, h, t, 36, w - 36, 188, 48, tk=1.3)
    return svg(w, h, t["bg"], g)


def ipad_narrow(theme, n=7, state="run"):
    """iPad の細いウィンドウ: iPhone と同じ1列。先頭にウィンドウの3つの丸（近似）が出るのでボタンをずらす。"""
    t = THEMES[theme]
    w, h = 600, 1032
    g = T(24, 34, "9:41", 15, t["fg"], 600)
    for k, c in enumerate(("#FF5F57", "#FEBC2E", "#28C840")):
        g += f'<circle cx="{30+k*20}" cy="84" r="6" fill="{c}"/>'
    g += circle_btn(122, 84, t, "xmark")
    pg, _ = timer_pill(w / 2 + 10, 84, t, state)
    g += pg
    g += pill(w - 24 - 126, 62, 126, 44, t, "文字と時間", "aa", size=15)
    g += prompter_col(32, w - 64, 122, h - 32, t, n, size=34, lh=52, tk=1.25, btn_h=64)
    return svg(w, h, t["bg"], g)


# ---- 書き出し ---------------------------------------------------------------------
SCREENS = {
    "iphone-S-01": lambda m: iphone_library(m),
    "iphone-S-01-empty": iphone_empty,
    "iphone-S-01-loading": lambda m: iphone_library(m, "loading"),
    "iphone-S-01-error": lambda m: iphone_library(m, "error"),
    "iphone-S-01-delete": lambda m: iphone_library(m, "delete"),
    "iphone-S-01-rename": lambda m: iphone_library(m, "rename"),
    "iphone-S-02": lambda m: iphone_prompter(m),
    "iphone-S-02-ready": lambda m: iphone_prompter(m, 1, "ready"),
    "iphone-S-02-nonote": lambda m: iphone_prompter(m, 9),
    "iphone-S-02-warn": lambda m: iphone_prompter(m, 22, "warn"),
    "iphone-S-02-over": lambda m: iphone_prompter(m, 23, "over"),
    "iphone-S-02-ax5": iphone_ax5,
    "iphone-S-03": iphone_display_sheet,
    "iphone-S-04": iphone_settings,
    "iphone-S-05": iphone_slide_list,
    "iphone-duo-outer-S-01": duo_outer_library,
    "iphone-duo-outer-S-02": lambda m: duo_outer_prompter(m),
    "iphone-duo-outer-S-02-over": lambda m: duo_outer_prompter(m, 23, "over"),
    "iphone-duo-outer-landscape-S-02": lambda m: duo_outer_landscape(m),
    "iphone-duo-inner-landscape-S-01": lambda m: duo_inner_library(m),
    "iphone-duo-inner-landscape-S-01-folded": lambda m: duo_inner_library(m, True),
    "iphone-duo-inner-landscape-S-02": lambda m: duo_inner_landscape(m),
    "iphone-duo-inner-landscape-S-02-folded": lambda m: duo_inner_landscape(m, True),
    "iphone-duo-inner-S-02": lambda m: duo_inner_portrait(m),
    "ipad-landscape-S-01": ipad_library,
    "ipad-landscape-S-02": lambda m: ipad_prompter(m),
    "ipad-portrait-S-02": lambda m: ipad_prompter(m, True),
    "ipad-narrow-S-02": lambda m: ipad_narrow(m),
}

if __name__ == "__main__":
    for old in OUT.glob("*.svg"):
        old.unlink()
    for name, fn in SCREENS.items():
        for mode in ("light", "dark"):
            (OUT / f"{name}-{mode}.svg").write_text(fn(mode), encoding="utf-8")
    print(f"wrote {len(SCREENS) * 2} SVGs to {OUT}")
