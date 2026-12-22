#!/bin/bash
# 見本を作り直して検査する。SKILL は hig-design-skill のフォルダ
set -e
SKILL="${SKILL:-/root/.claude/plugins/synced/e3f392d0-5319-40a3-9c37-06cbdd420223_809c2baf-845d-4214-8e19-be0d7b580558/hig-design-skill/skills/hig-design-skill}"
cd "$(dirname "$0")/.."
python3 design/build.py
python3 "$SKILL/scripts/export_png.py" design/mocks
python3 "$SKILL/scripts/check_mocks.py" design/mocks
