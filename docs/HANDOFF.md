# 引き継ぎ（Claude Code 向け）

2026-12-17 更新。持ち主は iPhone だけで作業している（Mac・Windows なし）。

## 今の状態

- **2026-12-17 に持ち主の「GO」が出た。実装中。**（iPhone Duo の縦の列の案は指定がなかったので、見本どおりの案B＝記号の下に言葉、で進めている）
- できているもの：
  - 画面を持たない部分（`iOS/Core`）：pptx の読み取り、保存、めくり、タイマー。テスト 24件が Linux と CI で通る
  - アプリ本体（`iOS/NoteCue`）：S-01〜S-05 の画面、日英の文面、色、サンプルの資料。**まだ Mac でビルドが通ったことを確かめていない**（CI の Mac ランナーが順番待ちのまま）
  - CI（`.github/workflows/ci.yml`）：取り込みのテスト（Linux）と、シミュレータでのビルド・画面写真（Mac）
  - TestFlight の手順（`.github/workflows/testflight.yml`）。まだ動かしていない
  - アイコン3案（`design/icon/`）。仮に B案を入れてある
  - App Store の文面とプライバシーポリシーの下書き（`docs/appstore/`）
- 小さな絵は「スライドの中のいちばん大きい画像」で作る形にした（設計書4章）。iOS 標準の表示機能で描けるかは、CI の試作テストで確かめる途中

## 次にやること（順番どおり）

1. CI の Mac のビルドを通す（`gh api repos/kajisho5/notecue/actions/runs` で結果を見る。エラーは1つずつ直す）
2. CI が撮った画面写真（artifact `screens-…`）を、見本（`design/mocks/`）と見比べて直す。ライトとダーク、最大の文字サイズ、英語も見る
3. iPhone Duo：Xcode 27 のランナー（`xcode-27`）で撮った画面写真で、縦の列を確かめる。独自の見た目のボタンは `ToolbarItem { … }.axisBehavior(.verticalPreferred)`（iOS 27.1 以降）で縦の列に入れられる（Apple の資料で確認。まだ試していない）。いま縦の列がありうるかは `@Environment(\.toolbarVerticalEdge)`
4. runway につなぐ（下の「runway につなぐ」）→ TestFlight に送る
5. swiftui-pro のスキルでコードを見直す。design-check-skill で実物の画面写真を監査する
6. App Store の準備（`docs/appstore/listing-draft.md` を runway の `templates/appstore/` の形にする）。審査に出すボタンだけ持ち主が押す

## runway につなぐ（済み・2026-12-17）

- runway の `repos.txt` に `kajisho5/notecue` を足した（鍵の配布 sync-secrets は成功）
- Actions「apple-bundle-id」で Bundle ID `io.github.kajisho5.notecue` を登録した（成功）
- App Store Connect のアプリ記録は、持ち主が作ったと連絡あり（名前 NoteCue、SKU `notecue`）。Claude 側ではまだ確かめていない。最初の TestFlight 送信で分かる
- TestFlight に送るには `iOS/testflight-request.txt` を足して push する（まだ送っていない。Mac でのビルドが通ってから）

## 持ち主が決めたこと（2026-12-17）

- アイコン：B案（「おまかせ」と言われたため。変えたければ `design/icon/` の A・C に差し替え）
- 価格：500円（買い切り）。配る国：EU の27か国を外す
- 著作権の表示：「2026 SEVENTHWELL」（個人の名前は出さない）
- サポートとプライバシーポリシーのページ：`https://seventh-well.com/notecue/`（英語は `/notecue/en/`）。問い合わせ先は info@seventh-well.com
- 設計書2章「Claude が補った点」と、16章の末尾「監査で足した動き」は、違っていれば直す

## App Store の準備の道具

- 入れる中身：`docs/appstore/listing.json`（文面のもとは `listing-draft.md`）。検査は `python3 scripts/asc_appstore.py --check`
- 入れる仕組み：`.github/workflows/appstore-prepare.yml`。`iOS/appstore-request.txt` を書き換えて push すると動く。審査には出さない
- ページ：`python3 site/build.py` で `site/public/notecue/` を作る。公開は `.github/workflows/deploy-site.yml`（tower の鍵が要る。作業ブランチからは `site/deploy-request.txt` を書き換えて push）
- 画面写真：CI の画面写真を材料に `python3 design/appstore/shots.py <フォルダ>` で作る（黒い背景・短い見出し）

## 守ること

- 審査に出すボタンは持ち主が押す。main へのマージは、持ち主が TestFlight で確かめてから
- 着手前に、設計書3章のバージョン表を公式ページで確かめ直す（2026-12-17 に確認済み。GitHub のランナーに Xcode 27.3 が入ったかを見る）
- 事実・推測・未確認を分けて報告する。設計書15章の未確認事項を1つずつ片付ける
- 頼まれていない機能を足さない。Keynote 対応はバージョン 1.0 に入れない
- 見本・テストのデータは明らかに架空の名前にする。自宅や地元が分かる情報を入れない
- 報告は短い日本語で。「版」は使わず「バージョン」と書く
- 持ち主に操作を頼むときは、画面の URL と押す場所をセットで書く
- git コミットの作者メールは `info@seventh-well.com`
- Cloudflare を使うとき（プライバシーポリシーのページなど）は `kajisho5/tower` を見る。ページを公開するには、tower の `projects/notecue.toml`（repo・`permissions = ["workers", "workers_routes"]`・`zones = ["seventh-well.com"]`）が要る
- TestFlight の仕組みを呼ぶときは `runner: xcode-27`・`xcode: "27"` を指定する（runway の既定は `macos-15`・Xcode 26 で、iPhone Duo に必要な iOS 27.1 SDK がない）

## 持ち主に Apple 側で頼むこと

- Bundle ID の登録とアプリ記録の作成は済み
- Apple ID（数字）は、登録の仕組みが Bundle ID から自動で見つける（聞かなくてよい）
- 審査の前に持ち主が手でやること：App Privacy の申告（データを集めない）、有料アプリの契約・税・銀行、DSA の申告（This is not a trader account）、最後に「審査用に追加」→「審査へ提出」

## 見本の作り直し方

hig-design-skill（`scripts/export_png.py`・`check_mocks.py`）が要る。日本語の書体 Noto Sans CJK JP も要る。

```bash
pip install cairosvg pillow
SKILL=<hig-design-skill のフォルダ> bash design/make.sh   # SVG → PNG → 機械チェック
python3 design/sheet.py design/overview/01-iphone-kanpe.png 1300 design/mocks/iphone-S-02-light.png …   # まとめ画像
```

3案の比較の下書きは `python3 design/archive/build_plans.py`。
