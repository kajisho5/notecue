# 引き継ぎ（Claude Code 向け）

2026-12-17、チャットの Claude から。持ち主は iPhone だけで作業している（Mac・Windows なし）。

## 今の状態

- **コードは1行も書いていない。実装はまだ承認されていない。**
- できているもの：設計書（`docs/design-spec.md`）、デザインの決まり（`DESIGN.md`）、カンペ表示の3案の見本（`design/mocks/`）
- 持ち主の最後の指示：「最初から iPhone Duo の設計も入れておいて。おまかせで一般の人がわかりやすいように」→ そのあと「Claude Code から作ってもらうから引き継ぎしといて」
- 3案のうちどれにするかは、持ち主は明示していない。「おまかせ」なので **A（めくる）を軸にする**と Claude が決めた

## 次にやること（順番どおり）

1. `kajisho5/runway` をセッションに足して `docs/playbook.md` を全部読む（Apple アプリの作り方・出し方の決まり）
2. **デザインを仕上げる（まだ実装しない）**
   - hig-design-skill を使い、A 案で全画面を描く：S-01〜S-05、空・読み込み中・エラー・ノートなし・時間超過・最大文字サイズ
   - 端末：iPhone、**iPhone Duo（外側／内側の横向きで開いた状態と半分折った状態）**、iPad。ライトとダーク
   - 「一般の人に分かりやすく」：専門用語を使わない。ボタンは記号だけにせず言葉を添える（例：「次へ」）。最初の画面で何をすればよいか分かるようにする（「パワポを選ぶ」「サンプルで試す」）
   - `design/build.py` は3案比較用の下書き。hig-design-skill の `examples/hitokoto/build.py` の形に作り直してよい
   - PNG に書き出して目で確認し、`check_mocks.py` と design-check-skill の監査（新規の抜けゼロが3回連続）まで行う
3. **設計書と見本を持ち主に見せて止まる。**「GO」が出るまで実装・main への実装の push・リリースをしない
4. 「GO」のあと：設計書どおりに実装 → テスト → runway で TestFlight → App Store の準備まで、確認を挟まずやり切る。審査に出すボタンだけ持ち主が押す

## 守ること

- 着手前に、設計書3章のバージョン表を公式ページで確かめ直す（Xcode・Swift・ZIPFoundation）
- 事実・推測・未確認を分けて報告する。設計書12章の未確認事項を1つずつ片付ける
- 最初の試作で確かめること：pptx のスライドの小さな絵を作れるか（設計書4章）。だめなら題名と主な画像だけの目印にする
- 頼まれていない機能を足さない。Keynote 対応はバージョン 1.0 に入れない
- 見本・テストのデータは明らかに架空の名前にする。自宅や地元が分かる情報を入れない
- 報告は短い日本語で。「版」は使わず「バージョン」と書く
- 持ち主に操作を頼むときは、画面の URL と押す場所をセットで書く
- git コミットの作者メールは `info@seventh-well.com`
- Cloudflare を使うとき（プライバシーポリシーのページなど）は `kajisho5/tower` を見る。seventh-well.com への置き方は未確認なので、持ち主に確かめる

## 持ち主に Apple 側で頼むこと（「GO」のあと）

playbook の 3-1 のとおり。Bundle ID は `io.github.kajisho5.notecue`。

1. https://developer.apple.com/account/resources/identifiers/list → 「＋」→「App IDs」→「App」→ Bundle ID を入れて「Register」
2. https://appstoreconnect.apple.com/apps → 「＋」→「新規 App」→ 名前「NoteCue」・主な言語 English (U.S.)・Bundle ID・SKU →「作成」
3. 出てきた Apple ID（数字）を Claude に伝える

## 見本の作り直し方

```bash
pip install cairosvg   # 日本語の書体 Noto Sans CJK JP が要る
python3 design/build.py
```
