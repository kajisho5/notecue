# 引き継ぎ（Claude Code 向け）

2026-12-17 更新。持ち主は iPhone だけで作業している（Mac・Windows なし）。

## 今の状態（2026-12-17 の夜）

- **2026-12-17 に持ち主の「GO」が出た。実装中。**（iPhone Duo の縦の列の案は指定がなかったので、見本どおりの案B＝記号の下に言葉、で進めている）
- 確かめたこと：
  - `iOS/Core`：テスト 24件が Linux と CI で通る
  - アプリ本体：Xcode 27.3 と 26.6 の両方でビルドが通る。画面写真のテストは Xcode 26（iPhone・iPad）で全部成功
  - TestFlight：最初の送信が成功し、持ち主の iPhone で動いた（runway の仕組みを `runner: xcode-27` で呼ぶ）
  - 小さな絵：WKWebView では pptx を描けない（試作で確認）。「スライドの中のいちばん大きい画像」を目印にする形に決定
  - ページ：https://seventh-well.com/notecue/ （日英の紹介・サポート・プライバシーポリシー）を公開済み。tower の `projects/notecue.toml` で鍵を配っている
- iPhone Duo の縦の列（案B）は、Xcode 27 のシミュレータの画面写真で確かめた（ビルド 4）。タイマーは縦の列では必ず2段にしている（3段だとバーの高さで切れる）
- 見直しの指摘の直しも、画面写真で確かめた。持ち主が実機（TestFlight）でダークのスイッチを確認済み
- まだ確かめていないこと：実機の iPhone Duo と iPad での動き、取り込みの「やめる」、外付けキーボードの操作（シミュレータの画面写真では見られない）
- CI の Mac は順番待ちが 20〜75分ある。PR のブランチに push すると ci がやり直しになるので、push はまとめる

## 審査の状況（2026-12-19）

- 2026-12-18：バージョン 1.0.0（ビルド 4）を審査に提出 → 同日「Guideline 2.1 - Information Needed」（新しいアプリへの問い合わせ。不具合の指摘ではない）
- 答えは審査メモ（`docs/appstore/listing.json` の review.notes）に入れて反映済み。返信文は `docs/appstore/review-reply.md`
- 2026-12-19：持ち主が、実機の画面収録を添えて返信を送った。Apple の返事待ち
- 返事が来たら、持ち主に文面を見せてもらう（審査のやり取りはこちらから読めない）

## 次にやること（順番どおり）

1. CI の画面写真（artifact `screens-…`）で、iPhone Duo の縦の列と、上の「まだ確かめていないこと」を見る。ずれは直す
2. design-check-skill で実物の画面写真を監査する
3. App Store 用の画面写真を作る：`python3 design/appstore/shots.py <CI の画面写真のフォルダ>` → `docs/appstore/listing.json` の `screenshots.sets` に書く（言語ごとの組は `"locale"` を付ける）
4. `docs/appstore/prepare-request.txt` を書いて push → App Store Connect に文面・価格・配る国・画面写真・ビルドが入る（審査には出さない）
5. 持ち主に、審査の前の手作業（下の「持ち主に Apple 側で頼むこと」）を頼む。審査に出すボタンは持ち主が押す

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
- 入れる仕組み：`.github/workflows/appstore-prepare.yml`。`docs/appstore/prepare-request.txt` を書き換えて push すると動く。審査には出さない
- ページ：`python3 site/build.py` で `site/public/notecue/` を作る。公開は `.github/workflows/deploy-site.yml`（tower の鍵が要る。作業ブランチからは `site/deploy-request.txt` を書き換えて push）
- 画面写真：CI の画面写真を材料に `python3 design/appstore/shots.py <フォルダ>` で作る（黒い背景・短い見出し）
- ヘッダーと検索結果の画像・動画：`python3 design/appstore/creative.py <フォルダ>` → `docs/appstore/creative/<言語>/`（header・search の png と mp4）。App Store Connect に入れるのは持ち主（バージョンのページ →「Header and Search Results」。言語ごとに入れる）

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
- Apple ID（数字）は 6848601480（登録の仕組みが Bundle ID から自動で見つける）
- 2026-12-17：バージョン 1.0.0・ビルド 4 で、文面・価格 500円・配る国（EU を外す）・画面写真・ビルドを App Store Connect に入れた（審査には出していない）
- 審査の前に持ち主が手でやること：App Privacy の申告（データを集めない）、有料アプリの契約・税・銀行、DSA の申告（This is not a trader account）、最後に「審査用に追加」→「審査へ提出」

## 見本の作り直し方

hig-design-skill（`scripts/export_png.py`・`check_mocks.py`）が要る。日本語の書体 Noto Sans CJK JP も要る。

```bash
pip install cairosvg pillow
SKILL=<hig-design-skill のフォルダ> bash design/make.sh   # SVG → PNG → 機械チェック
python3 design/sheet.py design/overview/01-iphone-kanpe.png 1300 design/mocks/iphone-S-02-light.png …   # まとめ画像
```

3案の比較の下書きは `python3 design/archive/build_plans.py`。
