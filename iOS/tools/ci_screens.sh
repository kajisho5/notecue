#!/bin/bash
# CI 用：シミュレータを1台選び、画面写真のテストを回して PNG を取り出す。
# 使い方: ci_screens.sh <端末名の正規表現> <出力フォルダ名> <light|dark> <ja|en> [文字サイズ] [テストのクラス名]
set -uo pipefail
PATTERN="$1"; OUT="$2"; APPEARANCE="$3"; LANG_CODE="$4"; SIZE="${5:-large}"; ONLY="${6:-ScreenshotTests}"

UDID=$(xcrun simctl list devices available -j | python3 -c '
import json, re, sys
pattern = re.compile(sys.argv[1])
best = None
for runtime, devices in json.load(sys.stdin)["devices"].items():
    if "iOS" not in runtime:
        continue
    for d in devices:
        if pattern.fullmatch(d["name"]):
            key = [int(x) for x in re.findall(r"\d+", runtime.split("iOS")[-1])]
            if best is None or key > best[0]:
                best = (key, d["udid"], d["name"], runtime)
if best:
    sys.stderr.write(f"device: {best[2]} / {best[3]}\n")
    print(best[1])
' "$PATTERN")
if [ -z "$UDID" ]; then
  echo "::warning::シミュレータが見つからない: $PATTERN"
  xcrun simctl list devices available | head -80
  exit 0
fi

xcrun simctl boot "$UDID" 2>/dev/null || true
xcrun simctl bootstatus "$UDID" -b >/dev/null
xcrun simctl ui "$UDID" appearance "$APPEARANCE"
xcrun simctl ui "$UDID" content_size "$SIZE"
xcrun simctl status_bar "$UDID" override --time "9:41" --batteryState charged --batteryLevel 100 --cellularBars 4 --wifiBars 3 2>/dev/null || true

RESULT="$RUNNER_TEMP/$OUT.xcresult"
rm -rf "$RESULT"
TEST_RUNNER_DEMO_LANG="$LANG_CODE" xcodebuild test-without-building \
  -project iOS/NoteCue.xcodeproj -scheme NoteCue \
  -destination "id=$UDID" -derivedDataPath "$RUNNER_TEMP/dd" \
  -only-testing:"NoteCueUITests/$ONLY" \
  -resultBundlePath "$RESULT" -parallel-testing-enabled NO > "$RUNNER_TEMP/$OUT.log" 2>&1
STATUS=$?
# 落ちた理由と、テストごとの結果を必ず残す。
grep -E "error: |Test Case .*(passed|failed|skipped)" "$RUNNER_TEMP/$OUT.log" || true
tail -15 "$RUNNER_TEMP/$OUT.log"

mkdir -p "screens/$OUT"
xcrun xcresulttool export attachments --path "$RESULT" --output-path "$RUNNER_TEMP/$OUT-raw" || true
python3 - "$RUNNER_TEMP/$OUT-raw" "screens/$OUT" <<'PY'
import json, re, shutil, sys
from pathlib import Path
raw, out = Path(sys.argv[1]), Path(sys.argv[2])
manifest = raw / "manifest.json"
if manifest.exists():
    for test in json.loads(manifest.read_text()):
        for a in test.get("attachments", []):
            name = a.get("suggestedHumanReadableName") or a.get("exportedFileName")
            stem = re.sub(r'[^\w .-]', "", name.split("_0_")[0].rsplit(".", 1)[0])  # 保存できない記号を除く
            src = raw / a["exportedFileName"]
            if src.exists() and src.suffix.lower() in (".png", ".txt"):
                shutil.copy(src, out / f"{stem}{src.suffix.lower()}")
print(sorted(p.name for p in out.glob("*.png")))
PY
xcrun simctl shutdown "$UDID" 2>/dev/null || true
exit "$STATUS"
