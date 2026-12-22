#!/usr/bin/env python3
"""App Store の画面写真を作る（黒い背景・短い大きな見出し・アプリの実際の画面）。

材料は CI が撮った画面写真（Actions の artifact「screens-…」を広げたフォルダ）。
アプリの見た目が変わったら、CI の画面写真を取り直してから作り直す。

  python3 design/appstore/shots.py <CI の画面写真のフォルダ>

出力：docs/appstore/screenshots/<言語>/<iphone|ipad>/NN-….png
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "docs", "appstore", "screenshots")

FONT_JA = ("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", 0)
FONT_EN = ("/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf", 0)

# (ファイル名, 材料の画面, 見た目, 日本語の見出し, 英語の見出し)
SCENES = [
    ("01-notes", "S-02", "light", "パワポのノートを、\n大きく。", "PowerPoint\nnotes. Big."),
    ("02-pick", "S-01", "light", "パワポを\n選ぶだけ。", "Just pick your\nPowerPoint."),
    ("03-time", "S-02-warn", "light", "残り時間が、\nひと目で。", "Time left,\nat a glance."),
    ("04-size", "S-03", "light", "文字の大きさは、\n好みで。", "Text size,\nyour way."),
    ("05-list", "S-05", "light", "どのスライドへも、\nすぐ。", "Jump to\nany slide."),
    ("06-dark", "S-02", "dark", "暗い会場でも。", "Made for\ndark rooms."),
]

# 端末ごとの材料のフォルダ名（言語, 見た目）→ フォルダ
SOURCES = {
    "iphone": {("ja", "light"): "iphone-light", ("ja", "dark"): "iphone-dark",
               ("en-US", "light"): "iphone-en", ("en-US", "dark"): "iphone-en-dark"},
    "ipad": {("ja", "light"): "ipad-light", ("ja", "dark"): "ipad-dark",
             ("en-US", "light"): "ipad-en", ("en-US", "dark"): "ipad-en-dark"},
}


def rounded(image, radius):
    mask = Image.new("L", image.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, image.width - 1, image.height - 1], radius, fill=255)
    out = Image.new("RGBA", image.size)
    out.paste(image, (0, 0), mask)
    return out


def compose(shot, headline, locale, device):
    w, h = shot.size
    canvas = Image.new("RGB", (w, h), "#000000")
    draw = ImageDraw.Draw(canvas)
    lines = headline.split("\n")

    path, index = FONT_JA if locale == "ja" else FONT_EN
    margin = round(w * 0.075)
    # 見出し：幅に収まるいちばん大きい字（上限つき）。
    size = round(w * (0.105 if device == "iphone" else 0.075))
    while True:
        font = ImageFont.truetype(path, size, index=index)
        if max(draw.textlength(line, font=font) for line in lines) <= w - margin * 2:
            break
        size -= 4
    line_h = round(size * 1.22)
    top = round(h * (0.055 if device == "iphone" else 0.05))
    for i, line in enumerate(lines):
        draw.text((margin, top + i * line_h), line, font=font, fill="#FFFFFF")
    text_bottom = top + 2 * line_h  # 1行でも2行でも、画面の位置をそろえる

    # アプリの画面：大きく置き、下は画面の外へはみ出させる。
    scale = 0.84 if device == "iphone" else 0.80
    sw = round(w * scale)
    sh = round(shot.height * sw / shot.width)
    screen = rounded(shot.convert("RGB").resize((sw, sh), Image.LANCZOS), round(sw * (0.085 if device == "iphone" else 0.03)))
    x = (w - sw) // 2
    y = text_bottom + round(h * 0.035)
    canvas.paste(screen, (x, y), screen)
    # 暗い画面は黒い背景に溶けるので、細い縁を付ける。
    ImageDraw.Draw(canvas).rounded_rectangle([x, y, x + sw - 1, y + sh - 1], round(sw * (0.085 if device == "iphone" else 0.03)),
                                             outline="#3A3A3D", width=max(2, w // 400))
    return canvas


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    src = sys.argv[1]
    missing = []
    for device, folders in SOURCES.items():
        for locale in ("ja", "en-US"):
            for name, screen, look, ja, en in SCENES:
                path = os.path.join(src, folders[(locale, look)], screen + ".png")
                if not os.path.isfile(path):
                    missing.append(path)
                    continue
                out_dir = os.path.join(OUT, locale, device)
                os.makedirs(out_dir, exist_ok=True)
                image = compose(Image.open(path), ja if locale == "ja" else en, locale, device)
                image.save(os.path.join(out_dir, name + ".png"), optimize=True)
    if missing:
        sys.exit("材料が足りません：\n  " + "\n  ".join(missing))
    print("ok")


if __name__ == "__main__":
    main()
