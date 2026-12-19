#!/usr/bin/env python3
"""アプリのアイコン3案を描く（SVG → PNG 1024）。使い方: python3 design/icon.py"""
from pathlib import Path

import cairosvg

OUT = Path(__file__).resolve().parent / "icon"


def svg(body, bg):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="1024" viewBox="0 0 1024 1024">'
            f'<rect width="1024" height="1024" fill="{bg}"/>{body}</svg>')


def bar(x, y, w, h, fill):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h / 2}" fill="{fill}"/>'


def chevron(cx, cy, size, stroke, width):
    return (f'<path d="M{cx - size * 0.28} {cy - size * 0.5} L{cx + size * 0.28} {cy} L{cx - size * 0.28} {cy + size * 0.5}" '
            f'fill="none" stroke="{stroke}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"/>')


# A「ノートの行」：黒地に、読んでいる行だけ白く太い。
A = svg(bar(176, 262, 560, 96, "#FFFFFF") + bar(176, 432, 672, 96, "#FFFFFF")
        + bar(176, 602, 440, 96, "#6E6E73") + bar(176, 730, 300, 40, "#3A3A3D"), "#000000")

# B「読んで、次へ」：上にノートの行、下に大きな「次へ」のボタン（アプリの画面そのもの）。
B = svg(bar(176, 226, 600, 84, "#FFFFFF") + bar(176, 366, 440, 84, "#FFFFFF")
        + bar(176, 600, 672, 216, "#FFFFFF") + chevron(512, 708, 120, "#000000", 40), "#000000")

# C「合図の点」：白地に黒の N。右上のオレンジの点は、時間を知らせる合図。
C = svg('<path d="M286 760 V292 L738 760 V292" fill="none" stroke="#000000" stroke-width="112" '
        'stroke-linecap="round" stroke-linejoin="round"/>'
        '<circle cx="738" cy="292" r="0" fill="#FF9500"/>'
        + '<circle cx="512" cy="184" r="0" fill="#FF9500"/>', "#FFFFFF")
C = C.replace('</svg>', '<circle cx="836" cy="200" r="64" fill="#FF9500"/></svg>')


def main():
    OUT.mkdir(exist_ok=True)
    for name, source in (("A", A), ("B", B), ("C", C)):
        (OUT / f"icon-{name}.svg").write_text(source)
        cairosvg.svg2png(bytestring=source.encode(), write_to=str(OUT / f"icon-{name}.png"),
                         output_width=1024, output_height=1024)
    # 並べて見る画像（角を丸めた見え方、白と黒の背景の上）
    inner = {n: src.split(">", 1)[1].rsplit("</svg>", 1)[0] for n, src in (("A", A), ("B", B), ("C", C))}
    cells = []
    for i, name in enumerate("ABC"):
        x = 60 + i * 360
        for j, back in enumerate(("#F2F2F7", "#1C1C1E")):
            y = 60 + j * 420
            cells.append(f'<rect x="{x - 30}" y="{y - 30}" width="360" height="420" fill="{back}"/>'
                         f'<clipPath id="c{name}{j}"><rect x="{x}" y="{y}" width="300" height="300" rx="68"/></clipPath>'
                         f'<g clip-path="url(#c{name}{j})"><svg x="{x}" y="{y}" width="300" height="300" viewBox="0 0 1024 1024">{inner[name]}</svg></g>'
                         f'<rect x="{x}" y="{y}" width="300" height="300" rx="68" fill="none" stroke="#8E8E93" stroke-opacity="0.35"/>'
                         f'<text x="{x + 150}" y="{y + 350}" font-family="Noto Sans CJK JP" font-size="30" font-weight="700" '
                         f'text-anchor="middle" fill="{"#000000" if j == 0 else "#FFFFFF"}">{name}案</text>')
    sheet = (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1140" height="900">'
             f'<rect width="1140" height="900" fill="#8E8E93"/>{"".join(cells)}</svg>')
    cairosvg.svg2png(bytestring=sheet.encode(), write_to=str(OUT / "icon-overview.png"), url=str(OUT) + "/")
    print("ok")


if __name__ == "__main__":
    main()
