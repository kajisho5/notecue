# 引き継ぎ（Claude Code 向け）

2026-12-22 更新。持ち主は iPhone だけで作業している（Mac・Windows なし）。

## 今の状態（2026-12-22）

- **バージョン 1.0.0（ビルド 4）は審査を通過し、2026-12-19 に公開済み**（¥500。Apple ID 6848601480）
- 審査の経過：12-18 に提出 → 同日「Guideline 2.1 - Information Needed」（新しいアプリへの問い合わせ）→ 実機の画面収録を添えて返信 → 通過。返信文は `docs/appstore/review-reply.md`
- App Store Connect に 1.0.1 の枠がある（12-20 に作られた。Claude が作ったものではない）
- 全体を見直し、1.0.1 に入れる直しを作業ブランチに入れた（下の一覧）。CI の結果は Actions の「ci」を見る
- 審査の状態は `docs/appstore/status-request.txt` を書き換えて push すると読める（`appstore-status`、読むだけ。メッセージの本文は読めない）
- まだ確かめていないこと：実機の iPhone Duo と iPad での動き、ファイルアプリからのドラッグ＆ドロップ、取り込みの「やめる」
- CI の Mac は順番待ちが 20〜75分ある。`iOS/` を push すると ci がやり直しになるので、push はまとめる

## 1.0.1 の直し

- 説明文・使い方・ページから、クリッカーとキーボードの話を消した。**操作は指だけ**（持ち主、2026-12-22）。クリッカーは Claude が勝手に足したもので、対応しない。iPad のキーボードの矢印・スペースは 1.0.0 のまま残しているが、宣伝しない
- アプリが終了されても、開いていた資料から始まる（設計書5章「状態の保存」どおり）。本文の縦の位置と開いていたシートは、終了のあとは戻さない
- 向きの変更・iPhone Duo の開閉で、読んでいた段落を保つ
- 「文字と時間」を出したまま「一覧」を押すと、一覧に入れ替わる。Esc はシートが開いていればシートだけを閉じる
- 最後のスライドで払う・スペースを押すだけでタイマーが動き出すのを止めた
- サンプルを続けて押しても2つ作らない。サンプルを開けなかったときはエラーを出す
- 「続きは下へ」の目印を、前のスライドから引きずらない作りにした
- ドラッグ＆ドロップは、ファイルの場所だけでなく中身で届いた場合も受ける
- プライバシーの申告ファイル（`PrivacyInfo.xcprivacy`、UserDefaults の理由 CA92.1）を入れた
- 動きのテスト `FlowTests` を足した
- 評価のお願い（持ち主が 2026-12-22 に「いいよ」）：自分の資料で時間を動かし、最後のスライドまで進めて閉じた回数が3回たまったら、一覧に戻って1.5秒後に Apple の標準の画面を出す。次は90日以上あけて、また3回から。決まりは `ReviewTiming`。TestFlight では出ない（Apple の仕様）。設定に「レビューを書く」
- 検索からの見つけやすさ（持ち主が 2026-12-22 に「全部やって」）
  - App Store の名前を「NoteCue：発表者ノートのカンペ」「NoteCue: Speaker Notes」に。ホーム画面の名前は NoteCue のまま。サブタイトルとキーワードも変えた（`listing.json`。1.0.1 で出る）
  - キーワードは100バイトまで（日本語は1文字3バイト）、1語は3文字以上、名前・サブタイトルと同じ言葉は入れない、ほかのアプリの名前（PowerPoint など）は入れられない（Apple の Platform version information）
  - 公式ページに App Store へのボタン、画面、使い方の手順、Smart App Banner、共有用の画像、構造化データ、`/sitemap.xml` を足した。画面と共有用の画像は `docs/appstore/` から作るので、画像を作り直したら `python3 site/build.py` も動かす
  - 直す前の順位（2026-12-22、iTunes の検索）：日本「発表者ノート」8位/8件、「パワポ カンペ」4位/4件、「パワポ ノート」19位、「カンペ」「プロンプター」「プレゼン」は圏外
- デザインの見直し（持ち主が 2026-12-22 に「おすすめで」。見本は `design/review-1.0.1/`）
  - アイコンを A案「めくるカード」に変えた。`.icon` 形式。元は `design/icon/icon.spec.json` と `src/`、作り直しは `design/icon/make.sh <fresnel の場所>`
  - 資料の一覧：絵がなければ題名の頭の1文字。区切り線は題名の頭から、最後の線はなし。資料がないときは右上の「パワポを選ぶ」を出さない
  - スライド一覧：番号は1回、絵はあるスライドにだけ右に出す。ノートがないときは題名をくり返さない
  - 「画面に合わせる」（最初からオン）：短いノートを入る範囲で大きくする。「文字の大きさ」で選んだ大きさより小さくはせず、2倍まで。1行に収まる行は折り返さない

## 次にやること（順番どおり）

1. CI の結果を見て、失敗を直す
2. `iOS/testflight-request.txt` に1行足して push → TestFlight に送る → 持ち主が実機で確かめる
3. `docs/appstore/listing.json` の `build` を新しい番号にして、`docs/appstore/prepare-request.txt` を書き換えて push（文面・画面写真・ビルドが 1.0.1 に入る。審査には出さない）
4. 持ち主が「審査用に追加」→「審査へ提出」。通過後の公開も手動（releaseType MANUAL）
5. main へのマージは、持ち主の「マージして」を待つ

## runway につなぐ（済み・2026-12-17）

- runway の `repos.txt` に `kajisho5/notecue` を足した（鍵の配布 sync-secrets は成功）
- Actions「apple-bundle-id」で Bundle ID `io.github.kajisho5.notecue` を登録した（成功）
- App Store Connect のアプリ記録は持ち主が作った（名前 NoteCue、SKU `notecue`）
- TestFlight に送るには `iOS/testflight-request.txt` に1行足して push する

## 持ち主が決めたこと（2026-12-17）

- アイコン：B案（「おまかせ」と言われたため。変えたければ `design/icon/` の A・C に差し替え）
- 価格：500円（買い切り）。配る国：EU の27か国を外す
- 著作権の表示：「2026 SEVENTHWELL」（個人の名前は出さない）
- 公式ページのデザイン（持ち主が 2026-12-22 に「お任せで」→ B案「小さなノートが、手元で大きくなる」）：`site/build.py`。見本は `design/site-2026-12/`。画面とアイコンは `site/assets/` で、**今は 1.0.0 のもの。1.0.1 が App Store に出たら、新しい画面・新しいアイコン・共有用の画像に差し替えて公開し直す**
- サポートとプライバシーポリシーのページ：`https://notecue.seventh-well.com/`（英語は `/en/`。2026-12-22 に引っ越し。前の `seventh-well.com/notecue/` は、公開中の 1.0.0 と App Store が使っているので、`site/worker.js` で新しいアドレスへ転送し続ける。会社のトップページには載せない）。問い合わせ先は info@seventh-well.com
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
