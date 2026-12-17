#!/usr/bin/env python3
"""App Store の「ヘッダーと検索結果」に入れる画像と動画を作る（黒い背景・短い大きな見出し・実際の画面）。

Apple の決まり（2026-12-17 に確認）:
https://developer.apple.com/help/app-store-connect/reference/app-information/creative-assets-specifications/
  ヘッダー   21:9  3840×1646  大事な絵は中央の 1646×661 に（画像は PNG）
  検索結果   3:2   最大 3840×2560  大事な絵は中央の 2168×1030 に
  動画       30 か 60 fps、5〜30 秒、mp4。音なしでくり返し流れる
値段・URL・©・ほかのストアのロゴは入れない。

材料は CI が撮った画面写真（shots.py と同じフォルダ）。アプリの見た目が変わったら作り直す。

  python3 design/appstore/creative.py <CI の画面写真のフォルダ> [--stills-only]

出力：docs/appstore/creative/<言語>/header.png・header.mp4・search.png・search.mp4
"""
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "docs", "appstore", "creative")
ICON = os.path.join(ROOT, "design", "icon", "icon-B.png")
FONT_JA = ("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", 0)
FONT_EN = ("/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf", 0)
FPS = 30
SCENE = 2.6   # 1場面の長さ（秒）
FADE = 0.45   # 場面の切り替え（秒）

# (材料の画面, 見た目, 日本語の見出し, 英語の見出し)
SCENES = [
    ("S-02", "light", "ノートを、\n大きく。", "Your notes.\nBig."),
    ("S-01", "light", "パワポを\n選ぶだけ。", "Just pick your\nPowerPoint."),
    ("S-02-warn", "light", "残り時間が、\nひと目で。", "Time left,\nat a glance."),
    ("S-05", "light", "どのスライド\nへも、すぐ。", "Jump to\nany slide."),
    ("S-02", "dark", "暗い会場\nでも。", "Made for\ndark rooms."),
]
FOLDERS = {("ja", "light"): "iphone-light", ("ja", "dark"): "iphone-dark",
           ("en-US", "light"): "iphone-en", ("en-US", "dark"): "iphone-en-dark"}

# 置き方。safe は Apple の「大事な絵の範囲」。見出しと、画面のいちばん大事な所（ノートの本文）をこの中に置く。
LAYOUTS = {
    "header": {"size": (3840, 1646), "safe": (1097, 493, 1646, 661),
               "phone_w": 700, "phone_x": 2010, "phone_y": 250, "text_x": 1130, "font": 150, "brand": 62,
               "side_w": 600, "side_left": 300, "side_right": 2940},
    "search": {"size": (3840, 2560), "safe": (836, 765, 2168, 1030),
               "phone_w": 900, "phone_x": 2060, "phone_y": 500, "text_x": 880, "font": 190, "brand": 78,
               "side_w": 640, "side_left": 70, "side_right": 3130},
}


def rounded(image, radius):
    mask = Image.new("L", image.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, image.width - 1, image.height - 1], radius, fill=255)
    out = image.convert("RGBA")
    out.putalpha(mask)
    return out


class Maker:
    def __init__(self, src, locale, kind):
        self.locale, self.kind, self.lay = locale, kind, LAYOUTS[kind]
        lay = self.lay
        path, index = FONT_JA if locale == "ja" else FONT_EN
        self.brand_font = ImageFont.truetype(FONT_EN[0], lay["brand"], index=0)
        self.phones, self.texts = [], []
        probe = ImageDraw.Draw(Image.new("RGB", (8, 8)))
        safe_x, _, safe_w, _ = lay["safe"]
        room = lay["phone_x"] - 70 - lay["text_x"]  # 見出しに使える幅
        assert lay["text_x"] >= safe_x and lay["phone_x"] + lay["phone_w"] <= safe_x + safe_w, "安全な範囲からはみ出す"
        for screen, look, ja, en in SCENES:
            file = os.path.join(src, FOLDERS[(locale, look)], screen + ".png")
            shot = Image.open(file).convert("RGB")
            w = lay["phone_w"]
            h = round(shot.height * w / shot.width)
            phone = rounded(shot.resize((w, h), Image.LANCZOS), round(w * 0.085))
            ImageDraw.Draw(phone).rounded_rectangle([0, 0, w - 1, h - 1], round(w * 0.085), outline="#3A3A3D", width=4)
            self.phones.append(phone)
            lines = (ja if locale == "ja" else en).split("\n")
            size = lay["font"]
            while True:
                font = ImageFont.truetype(path, size, index=index)
                if max(probe.textlength(line, font=font) for line in lines) <= room:
                    break
                size -= 4
            self.texts.append((lines, font, size))
        # 両わきの飾り（安全な範囲の外。切れても困らない、うすく見せる別の画面）
        self.sides = []
        for screen, x in (("S-02-ready", lay["side_left"]), ("S-02-over", lay["side_right"])):
            shot = Image.open(os.path.join(src, FOLDERS[(locale, "light")], screen + ".png")).convert("RGB")
            w = lay["side_w"]
            side = rounded(shot.resize((w, round(shot.height * w / shot.width)), Image.LANCZOS), round(w * 0.085))
            side.putalpha(side.getchannel("A").point(lambda a: round(a * 0.26)))
            self.sides.append((side, x))
        icon_size = round(lay["brand"] * 1.5)
        self.icon = rounded(Image.open(ICON).convert("RGB").resize((icon_size, icon_size), Image.LANCZOS), round(icon_size * 0.225))

    def frame(self, index, appear=1.0):
        """index 番目の場面。appear は 0→1 で現れる度合い（1 が止まった絵）。"""
        lay = self.lay
        w, h = lay["size"]
        _, safe_y, _, safe_h = lay["safe"]
        canvas = Image.new("RGB", (w, h), "#000000")
        for side, x in self.sides:
            canvas.paste(side, (x, lay["phone_y"] + 130), side)
        draw = ImageDraw.Draw(canvas)
        # アプリの名前（いつも出す）
        lines, font, size = self.texts[index]
        line_h = round(size * 1.2)
        block = self.icon.height + round(size * 0.45) + line_h * len(lines)
        top = safe_y + (safe_h - block) // 2
        canvas.paste(self.icon, (lay["text_x"], top), self.icon)
        draw.text((lay["text_x"] + self.icon.width + round(lay["brand"] * 0.4), top + self.icon.height // 2),
                  "NoteCue", font=self.brand_font, fill="#FFFFFF", anchor="lm")
        if appear <= 0:
            return canvas
        # 見出しと画面は、少し下から浮かび上がる
        layer = canvas.copy()
        ldraw = ImageDraw.Draw(layer)
        shift = round((1 - appear) * 60)
        y = top + self.icon.height + round(size * 0.45) + shift
        for i, line in enumerate(lines):
            ldraw.text((lay["text_x"], y + i * line_h), line, font=font, fill="#FFFFFF")
        phone = self.phones[index]
        layer.paste(phone, (lay["phone_x"], lay["phone_y"] + shift * 2), phone)
        mask = Image.new("L", (w, h), round(255 * appear))
        canvas.paste(layer, (0, 0), mask)
        return canvas

    def video(self, path):
        w, h = self.lay["size"]
        ff = subprocess.Popen(
            ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(FPS),
             "-i", "-", "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=48000", "-shortest",
             "-c:v", "libx264", "-preset", "slow", "-crf", "20", "-pix_fmt", "yuv420p", "-profile:v", "high",
             "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", path], stdin=subprocess.PIPE)
        per, fade = round(SCENE * FPS), round(FADE * FPS)
        for index in range(len(SCENES)):
            still = self.frame(index).tobytes()
            for f in range(per):
                if f < fade:                      # 現れる
                    data = self.frame(index, (f + 1) / fade).tobytes()
                elif f >= per - fade:             # 消える（最後の場面は最初の場面へつながる）
                    data = self.frame(index, (per - f - 1) / fade).tobytes()
                else:
                    data = still
                ff.stdin.write(data)
        ff.stdin.close()
        if ff.wait() != 0:
            sys.exit("ffmpeg が失敗しました")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 1:
        sys.exit(__doc__)
    for locale in ("ja", "en-US"):
        out = os.path.join(OUT, locale)
        os.makedirs(out, exist_ok=True)
        for kind in LAYOUTS:
            maker = Maker(args[0], locale, kind)
            maker.frame(0).save(os.path.join(out, kind + ".png"), optimize=True)
            if "--stills-only" not in sys.argv:
                maker.video(os.path.join(out, kind + ".mp4"))
            print("ok", locale, kind)


if __name__ == "__main__":
    main()
