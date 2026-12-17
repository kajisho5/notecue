# 引き継ぎ（Claude Code 向け）

2026-12-17 更新。持ち主は iPhone だけで作業している（Mac・Windows なし）。

## 今の状態

- **コードは1行も書いていない。実装はまだ承認されていない。**
- できているもの：
  - 設計書（`docs/design-spec.md`）
  - デザインの決まり（`DESIGN.md`）
  - A案（めくる）の全画面の見本（`design/mocks/`、まとめ画像は `design/overview/`）
  - 3案の比較の下書き（`design/archive/`）
- **今は持ち主の「GO」を待っている。** 設計書と見本を見せた段階で止まっている
- 持ち主に確認を頼んでいる点：設計書 2章「Claude が補った点」（タイマーの始め方、「文字と時間」という名前、記号だけのボタンの例外 など）
- A案にしたのは Claude の選択（持ち主は「おまかせ」と言っただけで、明示の選択ではない）

## 次にやること（順番どおり）

1. 持ち主の返事を読む。直しがあれば、`design/build.py` と設計書を直して `bash design/make.sh`、design-check-skill の監査をやり直して、もう一度見せる
2. 「GO」が出たら、`kajisho5/runway` の `docs/playbook.md` を全部読む
3. 最初の試作で確かめる：pptx のスライドの小さな絵を作れるか（設計書4章）。だめなら題名と主な画像だけの目印にする
4. アプリのアイコンを3案出して選んでもらう（TestFlight の前）
5. 設計書どおりに実装 → テスト → runway で TestFlight → App Store の準備まで、確認を挟まずやり切る。審査に出すボタンだけ持ち主が押す

## 守ること

- 「GO」が出るまで、実装・main への実装の push・リリースをしない
- 着手前に、設計書3章のバージョン表を公式ページで確かめ直す（2026-12-17 に確認済み。GitHub のランナーに Xcode 27.3 が入ったかを見る）
- 事実・推測・未確認を分けて報告する。設計書15章の未確認事項を1つずつ片付ける
- 頼まれていない機能を足さない。Keynote 対応はバージョン 1.0 に入れない
- 見本・テストのデータは明らかに架空の名前にする。自宅や地元が分かる情報を入れない
- 報告は短い日本語で。「版」は使わず「バージョン」と書く
- 持ち主に操作を頼むときは、画面の URL と押す場所をセットで書く
- git コミットの作者メールは `info@seventh-well.com`
- Cloudflare を使うとき（プライバシーポリシーのページなど）は `kajisho5/tower` を見る。seventh-well.com への置き方は未確認なので、持ち主に確かめる
- TestFlight の仕組みを呼ぶときは `runner: xcode-27`・`xcode: "27"` を指定する（runway の既定は `macos-15`・Xcode 26 で、iPhone Duo に必要な iOS 27.1 SDK がない）

## 持ち主に Apple 側で頼むこと（「GO」のあと）

playbook の 3-1 のとおり。Bundle ID は `io.github.kajisho5.notecue`。

1. https://developer.apple.com/account/resources/identifiers/list → 「＋」→「App IDs」→「App」→ Bundle ID を入れて「Register」
2. https://appstoreconnect.apple.com/apps → 「＋」→「新規 App」→ 名前「NoteCue」・主な言語 English (U.S.)・Bundle ID・SKU →「作成」
3. 出てきた Apple ID（数字）を Claude に伝える

## 見本の作り直し方

hig-design-skill（`scripts/export_png.py`・`check_mocks.py`）が要る。日本語の書体 Noto Sans CJK JP も要る。

```bash
pip install cairosvg pillow
SKILL=<hig-design-skill のフォルダ> bash design/make.sh   # SVG → PNG → 機械チェック
python3 design/sheet.py design/overview/01-iphone-kanpe.png 1300 design/mocks/iphone-S-02-light.png …   # まとめ画像
```

3案の比較の下書きは `python3 design/archive/build_plans.py`。
