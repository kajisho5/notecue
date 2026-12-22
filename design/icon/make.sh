#!/bin/bash
# アプリのアイコンを作る。fresnel（https://github.com/kajisho5/fresnel）の場所を渡す。
# 使い方: design/icon/make.sh /path/to/fresnel
set -euo pipefail
cd "$(dirname "$0")"
F() { "$FRESNEL/node_modules/.bin/tsx" "$FRESNEL/packages/cli/src/cli.ts" "$@"; }
FRESNEL="$1"; OUT=../../iOS/NoteCue/Resources/AppIcon.icon
rm -rf "$OUT"
F build icon.spec.json -o "$OUT"
# 色つき・透明のホーム画面用（単色）。行は塗らず、カードに開けた穴から背景を見せる（白いカードの上でも読める）。
F set "$OUT" --target Text/Lines --appearance tinted --props '{"opacity":0}' >/dev/null
F set "$OUT" --target Text/Fold --appearance tinted --props '{"fill":{"solid":"srgb:0.45000,0.45000,0.45000,1.00000"}}' >/dev/null
F validate "$OUT"
F render "$OUT" --sheet -o icon-sheet.png
F render "$OUT" -s 1024 -o icon.png
F render "$OUT" -a dark -s 1024 -o icon-dark.png
