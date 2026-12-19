#!/usr/bin/env python3
"""色をアセットカタログに書き出す（設計書11章の表と同じ値）。

使い方:  python3 iOS/tools/assets.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "NoteCue" / "Resources" / "Assets.xcassets"

# 名前: (ライト, ダーク, コントラストを上げる・ライト, コントラストを上げる・ダーク)
COLORS = {
    "AccentColor": ("#000000", "#FFFFFF", None, None),
    "SubText": ("#5C5C61", "#A9A9B0", "#000000", "#FFFFFF"),
    "Hairline": ("#D4D4D9", "#3A3A3D", "#8E8E93", "#8E8E93"),
    "ButtonFace": ("#EBEBEE", "#262629", None, None),
    "Warn": ("#FF9500", "#FF9F0A", None, None),
    "Over": ("#D70015", "#FF4245", "#A1000F", "#FF6B6E"),
    "OverText": ("#FFFFFF", "#000000", None, None),
    "Destructive": ("#D70015", "#FF6961", None, None),
    "Disabled": ("#7A7A80", "#808086", None, None),
    "Pane": ("#F4F4F6", "#151517", None, None),
    "Selected": ("#E2E2E6", "#303034", None, None),
}


def entry(hex_color, dark=False, high=False):
    r, g, b = (int(hex_color[i:i + 2], 16) for i in (1, 3, 5))
    item = {
        "idiom": "universal",
        "color": {"color-space": "srgb",
                  "components": {"red": f"0x{r:02X}", "green": f"0x{g:02X}", "blue": f"0x{b:02X}", "alpha": "1.000"}},
    }
    appearances = []
    if dark:
        appearances.append({"appearance": "luminosity", "value": "dark"})
    if high:
        appearances.append({"appearance": "contrast", "value": "high"})
    if appearances:
        item["appearances"] = appearances
    return item


def main():
    ROOT.mkdir(parents=True, exist_ok=True)
    info = {"info": {"author": "xcode", "version": 1}}
    (ROOT / "Contents.json").write_text(json.dumps(info, indent=2) + "\n")
    for name, (light, dark, high_light, high_dark) in COLORS.items():
        folder = ROOT / f"{name}.colorset"
        folder.mkdir(exist_ok=True)
        colors = [entry(light), entry(dark, dark=True)]
        if high_light:
            colors += [entry(high_light, high=True), entry(high_dark, dark=True, high=True)]
        (folder / "Contents.json").write_text(json.dumps({"colors": colors, **info}, indent=2) + "\n")
    print("ok")


if __name__ == "__main__":
    main()
