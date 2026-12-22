#!/usr/bin/env python3
"""画面の文字（英語・日本語）から Localizable.xcstrings を作る。

使い方:  python3 iOS/tools/strings.py
Swift 側（NoteCue/App/Strings.swift）で使っている鍵と、この表の鍵が合わなければ失敗する。
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent

HOWTO_EN = """1. In PowerPoint, write what you want to say in the Notes pane under each slide.

2. In NoteCue, tap Choose PowerPoint File and pick the .pptx file. You can also share a file to NoteCue from another app.

3. Your notes appear in large text. Tap Next, swipe left, or press the right arrow or space bar on a keyboard, or the forward button on a clicker, to move on.

4. Tap Text & Time to change the text size and line spacing, and to set a talk time. The timer starts when you tap Start, or the first time you tap Next.

5. Under two minutes the timer turns orange. When you run over, it turns red.

NoteCue does not change your PowerPoint file, and does not control the slides on your computer. Turn the pages on this device yourself as you talk.

The small picture next to the slide number is only a marker. It shows the largest picture on the slide, or the slide number."""

HOWTO_JA = """1. パワポで、スライドの下の「ノート」の欄に、話すことを書いておきます。

2. NoteCue で「パワポを選ぶ」を押し、.pptx のファイルを選びます。ほかのアプリの共有メニューから NoteCue に送ることもできます。

3. ノートが大きな文字で出ます。「次へ」を押すか、左へ払うか、キーボードの右矢印キー・スペースキーか、クリッカーの「進む」ボタンを押すと、次に進みます。

4. 「文字と時間」で、文字の大きさと行の間隔を変えたり、持ち時間を入れたりできます。時間は「開始」を押すと動きます。押し忘れても、最初に「次へ」を押したときに動きます。

5. 残り2分を切ると時間がオレンジに、過ぎると赤に変わります。

NoteCue は、パワポのファイルを書き換えません。パソコン側のスライドも動かしません。話しながら、この端末を自分の手でめくってください。

番号の横の小さな絵は、目印です。スライドの中のいちばん大きい画像か、スライドの番号を出します。"""

# 鍵: (英語, 日本語)
STRINGS = {
    # 一覧
    "library.title": ("Slides", "資料"),
    "library.choose": ("Choose PowerPoint File", "パワポを選ぶ"),
    "library.trySample": ("Try the Sample", "サンプルで試す"),
    "library.empty.title": ("No Slides Yet", "まだ資料がありません"),
    "library.empty.message": ("Choose a PowerPoint (.pptx) file to read\nyour speaker notes in large text.",
                              "パワポ（.pptx）のファイルを選ぶと、\n発表者ノートを大きな文字で読めます。"),
    "import.stop": ("Stop", "やめる"),
    "import.opening": ("Opening…", "開いています…"),
    "import.progress": ("Reading slide %1$lld of %2$lld", "%1$lld / %2$lld枚を取り出し中"),
    "deck.rename": ("Rename", "名前を変える"),
    "deck.delete": ("Delete", "削除"),
    "deck.more": ("More actions for %@", "%@のその他の操作"),
    "deck.slides": ("%lld slides", "%lld枚"),
    "deck.slides.one": ("1 slide", "1枚"),
    "deck.resume": ("From slide %lld", "%lld枚目から"),
    "deck.notOpened": ("Not opened yet", "まだ開いていません"),
    "deck.separator": (" · ", "・"),
    "date.today": ("Today", "きょう"),
    "date.yesterday": ("Yesterday", "きのう"),
    "common.cancel": ("Cancel", "キャンセル"),
    "common.close": ("Close", "閉じる"),
    "rename.title": ("Name", "資料の名前"),
    "rename.message": ("Change the name shown in the list.", "一覧に出る名前を変えます。"),
    "rename.change": ("Rename", "変更"),
    "delete.title": ("Delete “%@”?", "「%@」を削除しますか？"),
    "delete.message": ("This only removes the slides from NoteCue. Your PowerPoint file is not deleted.",
                       "NoteCue の中の資料だけを消します。元のパワポのファイルは消えません。"),
    "error.title": ("This File Can’t Be Opened", "このファイルは開けません"),
    "error.chooseAnother": ("Choose Another File", "別のファイルを選ぶ"),
    "error.password": ("This file is protected with a password. Remove the password in PowerPoint, save it again, then choose it once more.",
                       "パスワードで保護されています。パワポでパスワードを外して保存し直してから、もう一度選んでください。"),
    "error.oldFormat": ("This is an older file format (.ppt). Open it in PowerPoint, save it as .pptx, then choose that file.",
                        "古い形式（.ppt）のファイルです。パワポで開き、「.pptx」で保存し直してから選んでください。"),
    "error.notPptx": ("This couldn’t be read as a PowerPoint (.pptx) file. Try another file, or save it again in PowerPoint.",
                      "パワポ（.pptx）のファイルとして読めませんでした。別のファイルで試すか、パワポで保存し直してください。"),
    "error.diskFull": ("There isn’t enough free space on this %@. Remove some photos or apps, then choose the file again.",
                       "%@ の空き容量が足りません。写真やアプリを減らしてから、もう一度選んでください。"),
    "error.noSlides": ("This file has no slides. Choose another file.",
                       "この資料にはスライドがありません。別のファイルを選んでください。"),
    "noNotes.title": ("These Slides Have No Notes", "この資料にはノートがありません"),
    "noNotes.message": ("Text you write in PowerPoint’s Notes pane appears here. For now, only the slide titles are shown.",
                        "パワポの「ノート」の欄に書いた文が、ここに出ます。今は題名だけを表示します。"),
    "noNotes.open": ("Open Anyway", "このまま開く"),
    "sample.title": ("Sample: How to Use NoteCue", "サンプル：NoteCue の使い方"),
    # カンペ表示
    "prompter.next": ("Next", "次へ"),
    "prompter.previous": ("Back", "前へ"),
    "prompter.list": ("List", "一覧"),
    "prompter.nextLabel": ("Next", "次"),
    "prompter.lastSlide": ("This is the last slide", "これが最後のスライドです"),
    "prompter.noNotes": ("This slide has no notes.\nOnly the title is shown.",
                         "このスライドにノートはありません\n題名だけを表示しています。"),
    "prompter.noNotesNoTitle": ("This slide has no notes.", "このスライドにノートはありません"),
    "prompter.moreBelow": ("More below", "続きは下へ"),
    "slideList.title": ("Slide List", "スライド一覧"),
    "slide.now": ("Showing now", "いま表示中"),
    "slide.hidden": ("Hidden", "非表示"),
    "slide.hiddenSkipped": ("Hidden (skipped)", "非表示（飛ばします）"),
    "slide.noNotes": ("No notes", "ノートなし"),
    "a11y.position": ("Slide %1$lld of %2$lld", "%2$lld枚中%1$lld枚目"),
    "a11y.next": ("Next is slide %lld", "次は%lld枚目"),
    "a11y.slideNumber": ("Slide %lld", "%lld枚目"),
    "a11y.separator": (", ", "、"),
    # 時間
    "timer.ready": ("Start %@", "開始 %@"),
    "timer.readyNoTarget": ("Start", "開始"),
    "timer.left": ("%@ left", "残り %@"),
    "timer.elapsed": ("Elapsed %@", "経過 %@"),
    "timer.warning": ("%@ left", "あと少し %@"),
    "timer.over": ("+%@ over", "＋%@ 超過"),
    "timer.plus": ("+%@", "＋%@"),
    "timer.paused": ("Paused %@", "止めています %@"),
    "timer.pause": ("Pause", "一時停止"),
    "timer.resume": ("Resume", "再開"),
    "timer.startOver": ("Start Over", "最初から"),
    "timer.announce.warning": ("Two minutes left", "残り2分です"),
    "timer.announce.over": ("You are over your talk time", "持ち時間を過ぎました"),
    "timer.spoken.ready": ("Start, talk time %@", "開始、持ち時間%@"),
    "timer.spoken.left": ("%@ left", "残り%@"),
    "timer.spoken.elapsed": ("%@ elapsed", "経過%@"),
    "timer.spoken.warning": ("Almost out of time, %@ left", "残りわずか、%@"),
    "timer.spoken.over": ("%@ over", "%@超過"),
    "timer.spoken.pausedLeft": ("Paused, %@ left", "一時停止中、残り%@"),
    "timer.spoken.pausedOver": ("Paused, %@ over", "一時停止中、%@超過"),
    "timer.spoken.pausedElapsed": ("Paused, %@ elapsed", "一時停止中、経過%@"),
    # 文字と時間
    "display.title": ("Text & Time", "文字と時間"),
    "display.textSize": ("Text Size", "文字の大きさ"),
    "display.sizeGlyph": ("A", "あ"),
    "display.scale.normal": ("Normal", "ふつう"),
    "display.scale": ("%@×", "%@倍"),
    "display.lineSpacing": ("Line Spacing", "行の間隔"),
    "display.spacing.narrow": ("Tight", "せまい"),
    "display.spacing.normal": ("Normal", "ふつう"),
    "display.spacing.wide": ("Loose", "ひろい"),
    "display.dynamicTypeNote": ("Also follows the text size setting on your %@.", "%@ の文字サイズ設定にも合わせます"),
    "display.talkTime": ("Talk Time", "持ち時間"),
    "display.minutes": ("%lld min", "%lld分"),
    "display.noTime": ("None", "なし"),
    "display.shorter": ("One minute less", "1分へらす"),
    "display.longer": ("One minute more", "1分ふやす"),
    "display.skipHidden": ("Skip Hidden Slides", "非表示のスライドを飛ばす"),
    # 設定
    "settings.title": ("Settings", "設定"),
    "settings.howTo": ("How to Use", "使い方"),
    "settings.howTo.body": (HOWTO_EN, HOWTO_JA),
    "settings.openSample": ("Open the Sample Slides", "サンプルの資料を開く"),
    "settings.privacy": ("Privacy Policy", "プライバシーポリシー"),
    "settings.privacyURL": ("https://seventh-well.com/notecue/en/privacy/", "https://seventh-well.com/notecue/privacy/"),
    "settings.licenses": ("Licenses", "ライセンス表示"),
    "settings.version": ("Version", "バージョン"),
    "settings.privacyNote": ("NoteCue never sends your slides off this %@.", "NoteCue は、取り込んだ資料をこの %@ の外へ送りません。"),
    # メニューバー
    "menu.choose": ("Choose PowerPoint File…", "パワポを選ぶ…"),
    "menu.next": ("Next Slide", "次のスライド"),
    "menu.previous": ("Previous Slide", "前のスライド"),
    "menu.larger": ("Larger Text", "文字を大きく"),
    "menu.smaller": ("Smaller Text", "文字を小さく"),
    "menu.textAndTime": ("Text & Time…", "文字と時間…"),
    "menu.close": ("Close Notes View", "カンペ表示を閉じる"),
}


def main():
    swift = (HERE / "NoteCue" / "App" / "Strings.swift").read_text(encoding="utf-8")
    used = set(re.findall(r'tr\("([^"]+)"', swift))
    missing = sorted(used - set(STRINGS))
    unused = sorted(set(STRINGS) - used)
    if missing or unused:
        print("Strings.swift にあって表にない鍵:", missing)
        print("表にあって Strings.swift にない鍵:", unused)
        sys.exit(1)
    for key, (en, ja) in STRINGS.items():
        if sorted(re.findall(r"%(?:\d\$)?(?:lld|@)", en)) != sorted(re.findall(r"%(?:\d\$)?(?:lld|@)", ja)):
            print("差し込みの数が合わない:", key)
            sys.exit(1)
        if "版" in ja:
            print("「版」は使わない:", key)
            sys.exit(1)
    catalog = {"sourceLanguage": "en", "version": "1.0", "strings": {}}
    for key in sorted(STRINGS):
        en, ja = STRINGS[key]
        catalog["strings"][key] = {
            "extractionState": "manual",
            "localizations": {
                "en": {"stringUnit": {"state": "translated", "value": en}},
                "ja": {"stringUnit": {"state": "translated", "value": ja}},
            },
        }
    out = HERE / "NoteCue" / "Resources" / "Localizable.xcstrings"
    out.write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"ok: {len(STRINGS)} strings")


if __name__ == "__main__":
    main()
